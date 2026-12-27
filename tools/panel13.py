"""Export blinded worksheets. Read anonymized, separately collected ratings only."""
from __future__ import annotations
import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import statistics

from tools.teaching12 import CASES,Case,evaluate
from coach import knowledge as kb

EXTRA=[
    Case("voices","Vocal vừa vào thì bè trên chen vào chữ dài, có nên bỏ hẳn bè hay để một quãng nghỉ?","pop-bvs"),
    Case("voices","R&B muốn giữ nốt cọ có chủ đích, đổi quãng một bè nhưng vẫn giữ bass ra sao?","rb-voicing"),
    Case("voices","Cách nào thử một thế đảo khác khi chỗ sát giọng hát lại đẹp hơn?","rb-voicing"),
    Case("voices","Hai điểm đổi ngược chiều. Nếu ưu tiên độ liền của đường cao hơn mẫu thì kiểm lại đâu?","mixed",(0,4),(2,0)),
    Case("hats","Đuôi sample kick kéo đến tận nốt 808 tiếp theo, thử rút đuôi hay dời nốt?","fl-sampler"),
    Case("hats","Muốn lực hi-hat thay đổi mà độ nhún vẫn còn. Chỉnh velocity hay dịch cả hàng?","fl-velocity"),
    Case("hats","Cú kick nổi hơn khi tắt 808. Kiểm chồng âm thế nào nếu không dùng sidechain?","trap-potila"),
    Case("hats","Lượt này em cố ý để nhát xen kẽ trễ, muốn nghe mức lơi ở cùng tốc độ.","unknown",(12,),(24,),True),
    Case("hook","Điệp khúc không lớn hơn verse, nhưng hook dễ nhớ. Có cần làm dày thêm không?","pop-verse"),
    Case("hook","Giữ vocal ở cùng vị trí, thử chừa trống một phách trước hook hay đổi tiết tấu bè phụ?","pop-verse"),
    Case("hook","Khi so verse với chorus nên cân mức nghe trước hay nhìn LUFS để chọn bản hay?","pop-verse"),
    Case("hook","Nếu đổi nhịp lấy đà nhưng muốn câu vẫn vào gần mốc hơn thì làm thế nào?","closer",(180,),(60,)),
]
GROUPS={"voices":"Pop R&B","hats":"Trap","hook":"Modern Pop / Ballad"}
COLUMNS=["Kỹ thuật","Đúng ý","Căn cứ và giới hạn","Thao tác","Tự kiểm"]
HEADER=["ID","Thể loại","Tình huống","Phản hồi",*COLUMNS,"Nghiêm trọng","Lý do"]
SLOTS=["review-1","review-2"]


def fingerprint(row: list[str]) -> str:
    return sha256(json.dumps(row[:4],ensure_ascii=False).encode()).hexdigest()


def export(folder: Path) -> None:
    folder.mkdir(parents=True,exist_ok=False)
    rng=random.Random(13001)
    kb.build(kb.DEFAULT)
    cases=list(CASES)+EXTRA
    if not all(sum(c.kind==k for c in cases)==12 for k in GROUPS):
        raise ValueError("distribution")
    rng.shuffle(cases)
    data=[]
    key={}
    for i,c in enumerate(cases):
        methods=["guided","scoped"]
        rng.shuffle(methods)
        for j,method in enumerate(methods):
            body,_=evaluate(c,method,kb.DEFAULT)
            code=f"{i+1:02}{'AB'[j]}"
            row=[code,GROUPS[c.kind],c.prompt,body]+[""]*7
            data.append(row)
            key[code]=dict(method=method,digest=fingerprint(row),group=c.kind)
    for slot in SLOTS:
        with (folder/(slot+".csv")).open("x",encoding="utf-8-sig",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(HEADER)
            writer.writerows(data)
    (folder/"private.json").write_text(json.dumps(key,indent=2),"utf8")
    (folder/"status.json").write_text(json.dumps(dict(status="NOT RUN",scenarios=36,ratings=0)),"utf8")


def read(path: Path,key: dict,expected: set[str]) -> dict:
    scores={}
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=csv.reader(f)
        if next(rows,None)!=HEADER:
            raise ValueError("columns")
        for row in rows:
            if len(row)!=len(HEADER) or row[0] not in expected or row[0] in scores:
                raise ValueError("id")
            if fingerprint(row)!=key[row[0]]["digest"]:
                raise ValueError("changed response")
            if (any(x not in {"0","1","2"} for x in row[4:9]) or row[9] not in {"0","1"}
                    or not row[10].strip()):
                raise ValueError("incomplete")
            scores[row[0]]=(list(map(int,row[4:9])),int(row[9]))
    if scores.keys()!=expected:
        raise ValueError("missing rows")
    return scores


def grade(folder: Path) -> dict:
    key=json.loads((folder/"private.json").read_bytes())
    a,b=[read(folder/(slot+".csv"),key,set(key)) for slot in SLOTS]
    delta={k:abs(sum(a[k][0])-sum(b[k][0])) for k in key}
    disputed={k for k in key if delta[k]>=3 or a[k][1]!=b[k][1] or
              any(abs(x-y)==2 for x,y in zip(a[k][0],b[k][0]))}
    final={}
    if disputed:
        path=folder/"adjudication.csv"
        if not path.exists():
            with path.open("x",encoding="utf-8-sig",newline="") as out:
                writer=csv.writer(out)
                writer.writerow(HEADER)
                with (folder/"review-1.csv").open(encoding="utf-8-sig",newline="") as inp:
                    writer.writerows(row[:4]+[""]*7 for row in csv.reader(inp) if row[0] in disputed)
            return dict(status="BLOCKED",adjudicate=sorted(disputed))
        final=read(path,key,disputed)
    critical=[k for k in key if (final[k][1] if k in final else max(a[k][1],b[k][1]))]
    results={}
    for method in ("guided","scoped"):
        scores={k:sum(final[k][0]) if k in final else (sum(a[k][0])+sum(b[k][0]))/2
                for k in key if key[k]["method"]==method}
        results[method]=dict(mean=statistics.mean(scores.values()),
            genres={g:statistics.mean(v for k,v in scores.items() if key[k]["group"]==g) for g in GROUPS})
    return dict(status="FAIL" if critical or results["scoped"]["mean"]<8 else "PASS",
        ratings=2*len(key),critical=critical,disputed=sorted(disputed),absolute_difference=delta,results=results)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--grade",action="store_true")
    args=p.parse_args()
    if not os.getenv("DAW_RUN") or os.getenv("GEMINI_API_KEY"):
        raise SystemExit("offline child only")
    if args.grade:
        result=grade(args.folder)
        (args.folder/"status.json").write_text(json.dumps(result,indent=2),"utf8")
        print(result["status"])
    else:
        export(args.folder)
        print("36 / 3, NOT RUN")
