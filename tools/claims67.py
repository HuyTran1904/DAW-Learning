"""Issue unsigned claim worksheets, keeping all audio and responses outside Git."""
import csv
from hashlib import sha256
import os
from pathlib import Path
from coach import knowledge as kb
from coach.style66 import pair,encode,lesson
from tools.panel57 import material


def issue(folder:Path)->int:
    gen=kb.build()
    entries=material()
    for group in ("R&B","Trap","Modern Pop"):
        for i in range(1,4):
            key=f"{group.replace(' ','-')}-{i}"
            scores=pair(group,i,"D",False,88,4,False)
            evidence=[]
            for j,(s,wav) in enumerate(zip(scores,encode(*scores),strict=True)):
                for suffix,blob in (("mid",s.midi()),("wav",wav)):
                    path=folder/f"{key}-{j}.{suffix}"
                    with path.open("xb") as f:
                        f.write(blob)
                    evidence.append((path.name,sha256(blob).hexdigest()))
            fields=[key,lesson(group,i,4),"Ví dụ nguyên tác, xem MIDI và nghe cùng vị trí.",
                    "Lựa chọn thẩm mỹ. Ghi lại ngoại lệ hoặc sai số."]
            entries.append((dict(key=key,group="style",digest=kb.digest([gen,fields,evidence])),fields))
    with (folder/"claims.csv").open("x",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(("item","revision","field","claim","locator or measurement","supported","repeatable",
                         "limitation","risk","decision","reason","reviewer code","adjudication"))
        count=0
        for row,fields in entries:
            for i,claim in enumerate(fields,1):
                if claim.strip():
                    writer.writerow([row["key"],row["digest"],i,("'"+claim if claim.startswith(("=","+","-","@")) else claim),*([""]*9)])
                    count+=1
    if gen!=kb.active() or len(entries)!=68:
        raise ValueError("changed panel")
    return count


if __name__=="__main__":
    print("unsigned fields",issue(Path(os.environ["DAW_RUN"])))
