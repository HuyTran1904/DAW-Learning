"""Compile original, unapproved lesson drafts. Never open a student project."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from html import escape
from io import BytesIO
import json
import os
from pathlib import Path

import mido

from coach import knowledge as kb
from coach.lab_audio import example
from .batch57 import Example,Exchange,clean_example
from .corpus53 import ROOT,build
from .prepare40 import Measurement


def lines(kind: str) -> list[list[str]]:
    if kind not in {"measure","dialogue"}:
        raise ValueError("unknown material")
    path=Path(__file__).with_name("editor_"+kind+"57.tsv")
    return [s.split("\t") for s in path.read_text("utf8").splitlines() if s.strip()]


def reading(raw: bytes,channel: str,note: str,start: int,end: int,kind: str) -> Measurement:
    song=mido.MidiFile(file=BytesIO(raw))
    if song.type!=0 or song.ticks_per_beat!=480 or not 0<=start<end:
        raise ValueError("expected workshop grid")
    active={}
    events=[]
    tempo=None
    tick=0
    for event in song.tracks[0]:
        tick+=event.time
        if event.type=="set_tempo":
            if tick or tempo is not None:
                raise ValueError("expected single tempo")
            tempo=event.tempo
        if event.type not in {"note_on","note_off"}:
            continue
        key=event.channel,event.note
        if event.type=="note_on" and event.velocity:
            if key in active:
                raise ValueError("ambiguous duration")
            active[key]=tick,event.velocity
        else:
            onset,velocity=active.pop(key)
            if (start<=onset<end and channel in ("*",str(event.channel))
                    and note in ("*",str(event.note))):
                events.append((onset,event.note,velocity,tick))
    if active or not events or not tempo or end>tick:
        raise ValueError("incomplete score")
    events.sort()
    times,pitches,forces,ends=zip(*events,strict=True)
    values={"max_pitch":("Nốt cao nhất",max(pitches),"MIDI"),
            "min_pitch":("Nốt thấp nhất",min(pitches),"MIDI"),
            "span":("Quãng giữa hai nốt ngoài cùng",max(pitches)-min(pitches),"bán âm"),
            "min_vel":("Lực thấp nhất",min(forces),"velocity"),
            "max_vel":("Lực cao nhất",max(forces),"velocity"),
            "range_vel":("Độ chênh lực",max(forces)-min(forces),"velocity"),
            "count":("Số lần vào nốt",len(times),"nốt"),
            "length":("Độ dài nốt đầu",ends[0]-times[0],"tick"),
            "first":("Điểm vào đầu tiên",times[0],"tick"),
            "last_end":("Điểm nhả cuối",max(ends),"tick"),
            "first_ms":("Điểm vào tính từ đầu",round(times[0]*tempo/480000,3),"ms")}
    if len(times)>1:
        values["gap"]=("Khoảng giữa hai lần vào đầu",times[1]-times[0],"tick")
    criterion,value,unit=values[kind]
    lane="mọi kênh" if channel=="*" else f"kênh {int(channel)+1}"
    pitch="mọi nốt" if note=="*" else f"nốt {note}"
    return Measurement(criterion=criterion,value=float(value),unit=unit,
        method=f"MIDI 480 tick mỗi phách, {round(60000000/tempo)} BPM, {lane}, {pitch}",
        window=f"Điểm vào từ tick {start} đến trước tick {end}")


def measured(row: list[str],index: int) -> Example:
    pair,version,channel,note,start,end,kind,expected,question,answer,limit,check=row
    if version not in ("A","B"):
        raise ValueError("unknown version")
    raw=example(pair,version=="B").midi()
    m=reading(raw,channel,note,int(start),int(end),kind)
    if abs(m.value-float(expected))>.001:
        raise ValueError(f"measurement mismatch {index} {kind}")
    genre={"nine":"R&B","hat":"R&B","pocket":"R&B","answer":"R&B","near":"Neo-Soul",
           "push":"Neo-Soul","lift":"Modern Pop","hook":"Modern Pop","roll":"Trap","tail":"Trap",
           "tune":"Trap","breath":"Ballad","swell":"Ballad"}[pair]
    return Example(source_set="original",task="review",lesson=f"local-measure-{index:02}",
        author="Codex",project="workshop-midi",family=pair,provenance=f"score-{pair}-{version}",
        request=question,goal="Kiểm tra MIDI của bài tự soạn trong FL Studio",readings=[m],
        proposed_answer=f"{m.criterion} · {m.value:g} {m.unit}. {answer} {limit} {check}",
        revision=kb.digest(row),recheck=check,references=[],genre=genre,level="new",limit=limit,
        origin=f"Bài tự soạn · {pair} {version}",source_revision=sha256(raw).hexdigest())


def dialogue(row: list[str],index: int) -> Example:
    genre,first,clarify,question,answer,limit,check=row
    return Example(source_set="original",task="teaching",lesson=f"local-dialogue-{index:02}",
        author="Codex",project="guided-practice",family="conversation",provenance="guided-dialogue",
        prior=[Exchange(question=first,response=clarify)],request=question,
        goal="Tiếp tục hướng dẫn trong FL Studio",readings=[],proposed_answer=" ".join([answer,limit,check]),
        revision=kb.digest(row),recheck=check,references=[],genre=genre,level="new",limit=limit,
        origin="Hội thoại giảng dạy tự soạn",source_revision=kb.digest(row))


def examples() -> list[Example]:
    return ([measured(row,i) for i,row in enumerate(lines("measure"),1)]
            +[dialogue(row,i) for i,row in enumerate(lines("dialogue"),1)])


def publish(folder: Path) -> None:
    if folder.resolve().parent!=ROOT or folder.is_symlink():
        raise ValueError("use isolated 5.3 run")
    items=examples()
    if not all(clean_example(i) and not i.approved for i in items):
        raise ValueError("sensitive content")
    review=folder/"review"
    build(review,folder/"kb")
    with (review/"incoming.jsonl").open("x",encoding="utf8") as f, (review/"original.html").open("x",encoding="utf8") as page:
        page.write("""<!doctype html><html lang="vi"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Đối chiếu bài tự soạn</title><style>body{background:#121d2c;color:#edf3fc;font:17px/1.6 system-ui;max-width:900px;margin:2em auto}
article{border-top:1px solid #54708c;padding:1em 0}h2{color:#9edfff}small{overflow-wrap:anywhere;color:#c4d0df}</style>
<h1>FL Studio · Chờ duyệt</h1><p>Đối chiếu từng câu và số đo. Chưa cấp quyền huấn luyện. Đọc riêng trước khi bỏ phiếu.</p>""")
        for item in items:
            f.write(item.model_dump_json()+"\n")
            body=[item.genre,item.origin]
            for turn in item.prior:
                body.extend([turn.question,turn.response])
            body.extend([item.request,*[f"{m.window} · {m.method} · {m.criterion} · {m.value:g} {m.unit}" for m in item.readings],
                         item.proposed_answer])
            page.write("<article><small>"+escape(item.lesson+" · "+kb.digest(item.model_dump()))+"</small><h2>"+
                       escape(item.request)+"</h2>"+"".join("<p>"+escape(s)+"</p>" for s in body if s!=item.request)+"</article>")
        page.write("</html>")
    print(json.dumps(dict(original=len(items),tasks=dict(Counter(x.task for x in items)),approved=0,used=0)))


if __name__=="__main__":
    publish(Path(os.environ["DAW_RUN"]))
