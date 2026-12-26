"""Pinned public bases. Explicit downloads only. The app never imports transformers."""
from __future__ import annotations
import argparse
from hashlib import file_digest,sha1,sha256
import json
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from urllib.parse import urlparse

from . import base57

REGISTRY=json.loads(Path(__file__).with_name("qwen62.json").read_bytes())
REGISTRY["0.5b"]=dict(name=base57.MODEL,revision=base57.REV,architecture="Qwen2ForCausalLM",
                      license="apache-2.0",modules=["q_proj","v_proj"],thinking=False,files=base57.FILES)


def folder(key: str) -> Path:
    return base57.BASE if key=="0.5b" else Path(".ml6/checkpoints")/REGISTRY[key]["revision"]


def verify(path: Path,expected: list) -> None:
    size,hash_value=expected
    if path.is_symlink() or path.stat().st_size!=size:
        raise ValueError("checkpoint length mismatch")
    with path.open("rb") as f:
        value=(file_digest(f,"sha256").hexdigest() if len(hash_value)==64
               else sha1(f"blob {size}\0".encode()+f.read(),usedforsecurity=False).hexdigest())
    if value!=hash_value:
        raise ValueError("checkpoint digest mismatch")


def selected(key: str,weights: bool) -> dict:
    return {k:v for k,v in REGISTRY[key]["files"].items() if weights or not k.endswith(".safetensors")}


def verified(key: str,weights: bool=False) -> Path:
    spec=REGISTRY[key]
    path=folder(key)
    if (any(p.is_symlink() for p in (path,*path.parents))
            or any(f.name not in spec["files"] or f.is_symlink() or not f.is_file() for f in path.iterdir())):
        raise ValueError("unexpected checkpoint files")
    for name,expected in selected(key,weights).items():
        verify(path/name,expected)
    config=json.loads((path/"config.json").read_bytes())
    if config["architectures"]!=[spec["architecture"]]:
        raise ValueError("wrong model family")
    if key!="0.5b":
        index=json.loads((path/"model.safetensors.index.json").read_bytes())
        if set(index["weight_map"].values())!={k for k in spec["files"] if k.endswith(".safetensors")}:
            raise ValueError("incomplete weight set")
    return path.resolve()


def fetch(key: str,weights: bool=False) -> None:
    spec=REGISTRY[key]
    root=folder(key)
    if any(p.is_symlink() for p in (root,*root.parents)):
        raise ValueError("linked destination")
    root.mkdir(parents=True,exist_ok=True)
    missing=sum(v[0] for k,v in selected(key,weights).items() if not (root/k).exists())
    if shutil.disk_usage(root).free<missing+2**31:
        raise OSError("disk margin")
    for name,expected in selected(key,weights).items():
        target=root/name
        if target.exists():
            verify(target,expected)
            continue
        url=f"https://huggingface.co/{spec['name']}/resolve/{spec['revision']}/{name}"
        with urlopen(url,timeout=60) as reply:
            if urlparse(reply.url).scheme!="https":
                raise ValueError("redirect")
            with NamedTemporaryFile(dir=root.parent,delete=False) as f:
                temp=Path(f.name)
                try:
                    while block:=reply.read(1024**2):
                        if f.tell()+len(block)>expected[0]:
                            raise ValueError("oversize")
                        f.write(block)
                    f.close()
                    verify(temp,expected)
                    temp.rename(target)
                finally:
                    f.close()
                    temp.unlink(missing_ok=True)


def metadata(key: str) -> dict:
    path=verified(key)
    config=json.loads((path/"config.json").read_bytes())
    spec=REGISTRY[key]
    # No model weights or remote code needed to audit tokenizer metadata.
    tokenizer=json.loads((path/"tokenizer_config.json").read_bytes())
    return dict(name=spec["name"],revision=spec["revision"],architecture=spec["architecture"],
                template_sha256=sha256(tokenizer["chat_template"].encode()).hexdigest(),
                hidden=config["hidden_size"],weights_bytes=sum(v[0] for k,v in spec["files"].items() if k.endswith(".safetensors")),
                modules=spec["modules"],thinking=False,license=spec["license"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("key",choices=list(REGISTRY))
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--weights",action="store_true")
    args=parser.parse_args()
    if args.fetch:
        fetch(args.key,args.weights)
    verified(args.key,args.weights)
    print(json.dumps(metadata(args.key)))
