"""Audit a local selection through pinned templates. A count here is not a training grant."""
import argparse
from collections import Counter
import json
from .capacity62 import statistics
from pathlib import Path
from .base62 import REGISTRY,verified,metadata
from .peft57 import encode
from .store59 import safe,stream,digest


def audit(source: Path,key: str,limit: int=1024) -> dict:
    from transformers import AutoTokenizer
    folder=verified(key)
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    if not tok.chat_template or tok.pad_token_id in (None,tok.eos_token_id):
        raise ValueError("unsafe template")
    all_lengths=[]
    supervised=[]
    rejected=[]
    accepted=[]
    errors=Counter()
    tasks=Counter()
    for row in stream(source):
        try:
            ids,labels=encode(tok,row["messages"],131072)
        except (ValueError,IndexError):
            errors["template_or_label"]+=1
            rejected.append(digest(row))
            continue
        all_lengths.append(len(ids))
        if len(ids)>limit:
            errors["overflow"]+=1
            rejected.append(digest(row))
            continue
        if not any(t!=-100 for t in labels):
            raise AssertionError("missing target")
        tasks[row["task"]]+=1
        accepted.append(len(ids))
        supervised.append(sum(t!=-100 for t in labels))
    return dict(model=metadata(key),limit=limit,lengths=statistics(all_lengths),fit_lengths=statistics(accepted),
                supervised=statistics(supervised),repair_digests=rejected,
                tasks=tasks,errors=errors,pending_only=True,training_count=0)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--source",required=True,type=Path)
    parser.add_argument("--limit",type=int,choices=[256,384,1024],default=1024)
    args=parser.parse_args()
    source=safe(args.source)
    if not source.is_relative_to(Path(".local-grading/road40/6.2").resolve()) or source.name!="projections.jsonl":
        raise ValueError("use isolated projection")
    for key in REGISTRY:
        result=audit(source,key,args.limit)
        (source.parent/(key+"-"+str(args.limit)+".json")).write_text(json.dumps(result),encoding="utf8")
        print(json.dumps(result),flush=True)
