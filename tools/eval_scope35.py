"""Score abstention without relaxing the rule when no attachment is present."""
import argparse
import csv
import hashlib
from pathlib import Path
from collections import Counter
from api.coaching import Question,coach
from coach import knowledge as kb
from coach.review import exclusive


def evaluate(output: Path) -> None:
    path=Path(__file__).with_name("scope35.tsv")
    data=path.read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(data).hexdigest()!="6a4583a94beb1769c4725832b17a8353dd121d3d3e6580d04402fb9d2e5e97f0":
        raise ValueError("scope probe changed")
    rows=list(csv.DictReader(data.decode("utf8").splitlines(),delimiter="\t"))
    if len({r["query"] for r in rows})!=60 or Counter(r["scope"] for r in rows)!={"outside":30,"clarify":30}:
        raise ValueError("scope counts")
    version=kb.build()
    for row in rows:
        answer=coach(Question(question=row["query"]))
        row.update(ok=answer.scope=="missing" and not (answer.sources or answer.clips or answer.observations)
                   and bool(answer.missing_inputs),summary=answer.summary)
    print(Counter(r["scope"] for r in rows if r["ok"]))
    print([r["query"] for r in rows if not r["ok"]])
    exclusive(output,dict(index=version,answers=rows))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--output",type=Path,required=True)
    evaluate(cli.parse_args().output)
