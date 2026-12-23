"""A process-scoped ML probe. CUDA is explicitly opt-in, always release on exit."""
from __future__ import annotations
from importlib.metadata import version
from pathlib import Path
import sys

from .base62 import metadata,verified,REGISTRY
from .rehearsal5 import gpu_check,guard,write

if __name__=="__main__":
    out=Path(sys.argv[1])
    device=sys.argv[2]
    if not out.resolve().is_relative_to(Path("runs5").resolve()) or device not in ("cpu","cuda"):
        raise ValueError("bad probe")
    guard(device)
    import torch
    result=dict(device=device,packages={n:version(n) for n in ("transformers","peft","accelerate","bitsandbytes",
                                                               "torch","safetensors","tokenizers")})
    if device=="cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA not detected")
        result.update(before=gpu_check(),model=torch.cuda.get_device_name(),cuda=torch.version.cuda,
                      capability=torch.cuda.get_device_capability())
        torch.cuda.set_per_process_memory_fraction(.1)
    value=torch.tensor([[1.,2.],[3.,4.]],device=device)
    if (value@value).cpu().tolist()!=[[7.,10.],[15.,22.]]:
        raise RuntimeError("matrix multiplication failed")
    result["matrix_multiply"]="PASS"
    if device=="cuda":
        result.update(after=gpu_check(),peak=torch.cuda.max_memory_allocated())
    key=sys.argv[3] if len(sys.argv)>3 else "0.5b"
    verified(key,weights=True)
    result.update(base=REGISTRY[key]["name"],revision=REGISTRY[key]["revision"],config=metadata(key))
    write(out/"doctor.json",result)
