"""Real local model check, separately from pytest and the retrieval score."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
from math import isclose
import os
from pathlib import Path
from time import perf_counter

from api.coaching import Question, coach
from coach.runtime40 import MODELS
from coach.tutor import LocalOllama
from .gpu57 import guarded


def check(client: LocalOllama|None,tag: str) -> list[dict]:
    rows=[]
    state=None
    prior=""
    for i,(question,expected) in enumerate((
        ("Hợp âm đảo là gì?",None),
        ("Hợp âm đảo là gì?",None),
        ("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM",("D",4,88)),
        ("Chuyển sang giọng Mi thứ giúp mình",("E",4,88)),
        ("Cho mình tăng lên 8 ô nhé",("E",8,88)),
        ("Đổi tempo xuống 80 BPM",("E",8,80)),
        ("Cho em nghe thử với",("E",8,80)),
    )):
        if client and client.cancelled:
            raise InterruptedError("GPU budget")
        if client:
            client.timings.clear()
        start=perf_counter()
        q=Question(question=question,daw="FL Studio",local=client is not None,model=tag,
                   goal="nghe bass" if i<2 else "",level="deep" if i==1 else "new",
                   conversation=state,previous=prior)
        answer=coach(q,client=client)
        elapsed=perf_counter()-start
        calls=len(client.timings) if client else 0
        ok=not answer.observations and calls<=1
        if expected is None:
            ok=bool(ok and answer.topic=="ref-mt-invertedtriads" and answer.sources
                    and answer.practice and answer.verify and not answer.clips)
        else:
            prior,state=answer.topic,answer.conversation
            p=state.composition if state else None
            ok=bool(ok and p and p.mode=="minor" and (p.key,p.bars,p.tempo)==expected)
            if i==6:
                ok=bool(ok and len(answer.clips)==2 and isclose(answer.demo_seconds,24,abs_tol=.01))
        verified=bool(client and calls==1 and answer.model_id==tag and not answer.fallback)
        if client and i<2:
            ok=ok and verified and "AI đọc yêu cầu" not in answer.mode
        rows.append(dict(turn=i,ok=ok,calls=calls,verified=verified,fallback=bool(answer.fallback),
                         elapsed=round(elapsed,3),placement=answer.placement))
    return rows


def main() -> int:
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--gpu4",action="store_true")
    args=cli.parse_args()
    root=Path(os.environ["DAW_RUN"]).resolve()
    if not root.is_relative_to(Path(".local-grading/road40").resolve()):
        raise ValueError("use tools.road40")
    tag=MODELS[1] if args.gpu4 else MODELS[0]
    with guarded(tag) if args.gpu4 else nullcontext(None) as client:
        rows=check(client,tag)
    with (root/"lesson.json").open("x",encoding="utf8") as f:
        json.dump(rows,f,ensure_ascii=False,indent=2)
    print("passed",sum(r["ok"] for r in rows),"of",len(rows),"verified",
          sum(r["verified"] for r in rows),"fallback",sum(r["fallback"] for r in rows))
    return 0 if all(r["ok"] for r in rows) else 1


if __name__=="__main__":
    raise SystemExit(main())
