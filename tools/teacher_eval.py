"""Internal diagnostics only. Source agreement is not a human teaching score."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
from tempfile import TemporaryDirectory
from time import perf_counter

from api.coaching import coach
from api.mix_coach import Question
from coach import knowledge as kb
from coach.intent import fold
from coach.review import exclusive

CASES=Path("tests/coach_pc")


def load(name: str) -> list[dict]:
    manifest=json.loads((CASES/"manifest.txt").read_text("utf8"))
    file=CASES/(name+".json")
    raw=file.read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(raw).hexdigest()!=manifest[file.name]:
        raise ValueError("case file changed")
    return json.loads(raw)


def overlap(name: str="locked") -> dict:
    dev,locked=map(load,("development",name))
    def features(rows: list[dict]) -> dict[str,set]:
        return dict(questions={fold(r["question"]) for r in rows},
                    families={r["family"] for r in rows},
                    topics={r["scope"] for r in rows if "scope" in r},
                    sources={(r["source"],r["locator"]) for r in rows if "source" in r})
    a,b=features(dev),features(locked)
    return {k:len(v&b[k]) for k,v in a.items()}


def run(name: str, out: Path) -> dict:
    pack=load(name)
    rows=[]
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        version=kb.build(root)
        for i,case in enumerate(pack):
            folder=root
            q=case["question"]
            if sid:=case.get("revoked"):
                folder=root/sid
                if not kb.active(folder):
                    kb.build(folder)
                    kb.remove(sid,folder)
                    kb.rollback(folder)
            start=perf_counter()
            reply=coach(Question(question=q,context="ear" if case.get("ear") else "studio"),root=folder)
            elapsed=(perf_counter()-start)*1000
            refs=[s.id for s in reply.sources]
            row=dict(case=i+1,intent=case["intent"],refs=refs,summary=reply.summary,action=reply.next_action,
                     verify=reply.verify,ms=round(elapsed,2))
            if case["intent"]=="source":
                expected=case["source"]+":"+case["locator"]
                candidates=kb.search(q,folder)[1]
                rank=next((j for j,r in enumerate(candidates[:5],1)
                           if r["id"]+":"+r["section"]==expected),0)
                row.update(rank=rank,primary=refs[:1]==[expected],verbatim_action=case["support"] in reply.next_action,
                           beginner_review="NOT_RUN",support_review="NOT_RUN")
            elif case.get("ear"):
                row["ok"]=reply.scope=="ear" and not reply.model_id and "tự chọn" in reply.verify and not reply.observations
            elif case.get("revoked"):
                row["ok"]=not any(s.startswith(case["revoked"]+":") for s in refs) and not reply.observations
            else:
                row["ok"]=reply.scope=="missing" and not refs and not reply.observations and bool(reply.missing_inputs)
                if case["intent"]=="clarify":
                    row["ok"] &= "Chưa tìm thấy" not in reply.summary
            rows.append(row)
        ranks=[r["rank"] for r in rows if "rank" in r]
        times=sorted(r["ms"] for r in rows[1:60])
        metrics={"hit1":ranks.count(1),"hit3":sum(0<r<=3 for r in ranks),
                 "mrr5":round(sum(1/r for r in ranks if r)/len(ranks),4),
                 "primary":sum(r.get("primary",False) for r in rows),
                 "first_ms":rows[0]["ms"],"p50_ms":statistics.median(times),"p95_ms":times[int(.95*len(times))]}
        for key in ["outside","clarify","safety"]:
            metrics[key]=sum(r["ok"] for r in rows if r["intent"]==key)
        exclusive(out/(name+".json"),dict(version=version,overlap=overlap("fresh" if name=="fresh" else "locked"),metrics=metrics,answers=rows))
        return metrics


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--split",choices=["development","locked","fresh"],required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    print(overlap("fresh" if args.split=="fresh" else "locked"),run(args.split,args.output))
