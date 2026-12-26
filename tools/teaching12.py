"""Export blinded cards and a separate deterministic audit, never learner data."""
from __future__ import annotations
import csv
from dataclasses import dataclass,replace
import json
import os
from pathlib import Path
import random
from unittest.mock import patch

from api.coaching import coach,Question
from api.studies75 import feedback
from coach.rubric75 import Goal,references
from coach.tutor import LocalOllama
from coach import knowledge as kb


@dataclass(frozen=True)
class Case:
    kind: Goal
    prompt: str
    expected: str
    a: tuple[int,...]=()
    b: tuple[int,...]=()
    swing: bool=False


CASES=[
    Case("voices","Xếp bè R&B là gì khi em giữ nguyên tên hợp âm?","rb-voicing"),
    Case("voices","Với Cmaj7 thử để Mi phía trên Si thế nào?","mt-jazzchordvoicings"),
    Case("voices","Có thể đánh giá chất lượng vocal theo MIDI này không?","missing"),
    Case("voices","Bè trên ô ba hạ đúng một quãng tám có sát đích hơn?","closer",(12,),(0,)),
    Case("voices","Em nâng thêm bè trên ô ba, có xa mẫu hơn?","farther",(2,),(5,)),
    Case("voices","Bè ở ô hai và ô ba đổi ngược chiều, cần nghe lại đâu?","mixed",(7,0),(0,5)),
    Case("voices","Em cố giữ nốt cọ, đổi từ trên đích sang dưới một bán âm.","equal",(1,),(-1,)),
    Case("voices","Chỉ có A, liệu có thể khẳng định em tiến bộ?","unknown",(3,)),
    Case("hats","Em muốn kênh hi-hat nhún mà snare vẫn thẳng.","fl-swing-mix"),
    Case("hats","Kiểm đầu nốt nằm trước click bằng Piano roll thế nào?","fl-piano"),
    Case("hats","Đánh giá chất lượng EQ từ MIDI hi-hat của em nhé.","missing"),
    Case("hats","Nhát sớm 18 tick ở ô một đã được kéo về vạch.","closer",(-18,),(0,)),
    Case("hats","Em đẩy riêng nhát xen kẽ trễ 28 tick.","farther",(0,),(28,)),
    Case("hats","Ô một bám lại phách nhưng nhát ô hai đến sớm.","mixed",(30,0),(0,-24)),
    Case("hats","Để swing có chủ ý thì có nên kéo hết về lưới?","unknown",(32,),(21,),True),
    Case("hats","Thiếu bản sửa, giúp em nghe lại độ lơi của A.","unknown",(14,)),
    Case("hook","Hook có phải phần nghe to nhất điệp khúc không?","pop-verse"),
    Case("hook","Cách thử bố cục khác bằng Clone trong Playlist?","fl-arrange-clone"),
    Case("hook","Chỉ với MIDI, đánh giá chất lượng mastering của chorus.","missing"),
    Case("hook","Dời cụm hợp âm sớm hơn về đúng chỗ lấy đà.","closer",(240,),(0,)),
    Case("hook","Để thêm khoảng nghỉ trước khi vào, điểm vào xa đích ra sao?","farther",(30,),(150,)),
    Case("hook","Cùng độ lệch nhưng A đến sớm và B đến trễ.","equal",(-60,),(60,)),
    Case("hook","Em thích cảm giác trễ, giảm độ trễ mà chưa khớp có được không?","closer",(180,),(45,)),
    Case("hook","Không có B, nghe riêng điểm vào thứ hai của ô cuối.","unknown",(-30,)),
]


def sample(kind: Goal,offsets: tuple[int,...]) -> bytes:
    if not offsets:
        return b""
    score=references(kind)[1]
    notes=[]
    for n in score.notes:
        if kind=="voices" and n.channel==0 and n.tick in (3840,1920) and n.pitch in (57,58):
            n=replace(n,pitch=n.pitch+(offsets[0] if n.tick==3840 else offsets[1] if len(offsets)>1 else 0))
        elif kind=="hats" and n.channel==9 and n.pitch==42 and n.tick in (240,2160):
            n=replace(n,tick=n.tick+(offsets[0] if n.tick==240 else offsets[1] if len(offsets)>1 else 0))
        elif kind=="hook" and n.channel==0 and n.tick==6480:
            n=replace(n,tick=n.tick+offsets[0])
        notes.append(n)
    return replace(score,notes=tuple(notes)).midi()


def evaluate(c: Case,method: str,root: Path) -> tuple[str,bool]:
    with patch.dict(os.environ,DAW_GRAPH12="1" if method=="scoped" else "0",DAW_AGENT12="0"):
        if not c.a:
            a=coach(Question(question=c.prompt,guided=True,daw="FL Studio"),root=root)
            text="\n".join((a.summary,a.explanation,a.next_action,a.verify,*a.limitations))
            ok=bool(a.next_action and a.verify and a.limitations and
                (a.scope=="missing" and not a.sources if c.expected=="missing" else
                any(s.id.split(":")[0]==c.expected for s in a.sources)))
            return text,ok and "đã nghe bản thu" not in text.lower()
        report=feedback(c.kind,sample(c.kind,c.a),sample(c.kind,c.b),False,True,LocalOllama(cpu_only=True))
        if c.swing:
            for row in report.findings:
                row.bind(c.kind,report.revision,True)
        selected=[r for r in report.findings if r.a or r.b or r.id=="b4-entry"]
        target=selected[0]
        directions={r.direction for r in selected}
        ok=(directions=={"closer","farther"} if c.expected=="mixed" else directions=={c.expected})
        def expected(offset: int) -> int:
            return int(offset!=0) if c.kind=="hats" else offset
        for i,off in enumerate(c.a):
            key={"hats":("b1-grid","b2-grid"),"voices":("b3-v3","b2-v3"),"hook":("b4-entry",)}[c.kind][i]
            measured=next(r for r in selected if r.id==key)
            ok &= measured.a==expected(off) and measured.b==(expected(c.b[i]) if c.b else None)
        body=[r.metric.describe(report.revision) for r in selected if r.metric]
        text="\n".join([*body,report.advice if method=="guided" else target.check,report.limit])
        return text,ok and bool(report.limit and target.check and report.advice and body)


def export(folder: Path,root: Path) -> int:
    rng=random.Random(1201)
    rows=[]
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/"blind.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["ID","Bài","Tình huống","A","B","Đúng ý","Căn cứ","Phạm vi","Thao tác","Tự xác nhận","Ưu tiên","Lý do"])
        for i,c in enumerate(CASES,1):
            methods=["guided","scoped"]
            rng.shuffle(methods)
            responses=[evaluate(c,m,root) for m in methods]
            writer.writerow([i,c.kind,c.prompt,*[r[0] for r in responses],*([""]*7)])
            rows.append(dict(id=i,group=c.kind,expected=c.expected,order=methods,
                             checks=dict(zip(methods,[r[1] for r in responses],strict=True))))
    result=dict(status="chưa thẩm định",cases=rows)
    (folder/"teaching.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),"utf8")
    return sum(row["checks"]["scoped"] for row in rows)


if __name__=="__main__":
    total=export(Path(os.environ["DAW_RUN"]),kb.DEFAULT)
    print(total,len(CASES))
    raise SystemExit(int(total!=len(CASES)))
