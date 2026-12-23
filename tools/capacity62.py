"""Size a LoRA pilot using real target shapes. Disk probe writes only disposable bytes."""
from __future__ import annotations
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryFile
from time import perf_counter
from .base62 import REGISTRY,verified,metadata
from .store59 import safe,data


def statistics(lengths: list[int]) -> dict:
    a=sorted(lengths)
    return {**{f"p{q}":a[math.ceil(len(a)*q/100)-1] if a else None for q in (50,95,99,100)},
            "total":sum(a),"rows":len(a)}


def disk_probe(root: Path) -> dict:
    block=bytes(range(256))*4096
    started=perf_counter()
    with TemporaryFile(dir=root) as f:
        for _ in range(32):
            f.write(block)
        f.flush()
        os.fsync(f.fileno())
        size=f.tell()
        elapsed=perf_counter()-started
    return dict(bytes=size,seconds=elapsed,mib_s=size/2**20/elapsed)


def forecast(key: str,counts: dict[str,int],rank: int=8,accumulation: int=8) -> dict:
    if (any(type(v)!=int or v<=0 for v in (rank,accumulation,*counts.values()))
            or set(counts)!={"teaching","review","intent"}):
        raise ValueError("positive per-task counts required")
    cfg=json.loads((verified(key)/"config.json").read_bytes())
    hidden=cfg["hidden_size"]
    head=cfg.get("head_dim",hidden//cfg["num_attention_heads"])
    width={"q_proj":head*cfg["num_attention_heads"],"v_proj":head*cfg["num_key_value_heads"]}
    lora=rank*cfg["num_hidden_layers"]*sum(hidden+width[k] for k in REGISTRY[key]["modules"])
    steps={t:math.ceil(n/accumulation) for t,n in counts.items()}
    return dict(model=metadata(key),rank=rank,accumulation=accumulation,examples=counts,
                steps=steps,lora_parameters=lora,fp32_adapter_bytes=lora*4,fp32_two_moments_bytes=lora*8,
                excludes=["metadata","step","rng","filesystem","temporary copies"],projection_only=True,
                approved_tokens=None)


def main() -> None:
    root=safe(Path(os.environ["DAW_RUN"]))
    if root.parent!=Path(".local-grading/road40/6.2").resolve():
        raise ValueError("use isolated road40 6.2 folder")
    disk=disk_probe(root)
    results=[forecast(key,dict(intent=10000,teaching=30000,review=10000)) for key in REGISTRY]
    report=dict(sequential_write=disk,models=results,eligible_tokens=None)
    (root/"capacity.json").write_bytes(data(report))
    print(json.dumps(report))


if __name__=="__main__":
    main()
