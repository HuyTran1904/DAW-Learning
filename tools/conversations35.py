"""Measure two-turn source continuity, switching and abstention. No stored student inputs."""
import argparse
import csv
import hashlib
from pathlib import Path
from api.coaching import Question, coach
from coach import knowledge as kb
from coach.review import exclusive


def cases() -> list[dict[str,str]]:
    data=Path(__file__).with_suffix(".tsv").read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(data).hexdigest()!="c35851b381f6ad19992891317e8f6bc9a7620727973e8c4cd424c5aead2979b0":
        raise ValueError("question integrity")
    rows=list(csv.DictReader(data.decode("utf8").splitlines(),delimiter="\t"))
    if len(rows)!=50:
        raise ValueError("dialogue count")
    return rows


def evaluate(output: Path) -> None:
    rows=cases()
    version=kb.build()
    for i,r in enumerate(rows):
        first=coach(Question(question=r["first"]))
        more=coach(Question(question=r["followup"],previous=first.topic,marker=first.listen_window))
        found=[a.sources[0].id.split(":")[0] if a.sources else "-" for a in (first,more)]
        ok=found==[r["expected"],r["next"]] and not (first.observations or more.observations)
        if r["next"]=="-":
            ok=ok and more.scope=="missing" and bool(more.missing_inputs)
        if not ok:
            print(i+1,found)
        r.update(ok=ok,found=found,answer=more.summary)
    print("pass",sum(r["ok"] for r in rows),"/",len(rows))
    exclusive(output,dict(version=version,rows=rows))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    evaluate(parser.parse_args().output)
