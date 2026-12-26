"""Pin the public training checkpoint separately from the local Ollama cache."""
from __future__ import annotations

from hashlib import file_digest,sha1
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.parse import urlparse
from urllib.request import urlopen

MODEL="Qwen/Qwen2.5-0.5B-Instruct"
REV="7ae557604adf67be50417f59c2c2f167def9a775"
BASE=Path(".ml5/checkpoints")/REV
FILES={
    "LICENSE":(11343,"6634c8cc3133b3848ec74b9f275acaaa1ea618ab"),
    "config.json":(659,"0dbb161213629a23f0fc00ef286e6b1e366d180f"),
    "generation_config.json":(242,"dfc11073787daf1b0f9c0f1499487ab5f4c93738"),
    "tokenizer.json":(7031645,"443909a61d429dff23010e5bddd28ff530edda00"),
    "tokenizer_config.json":(7305,"07bfe0640cb5a0037f9322287fbfc682806cf672"),
    "model.safetensors":(988097824,"fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"),
}


def verify(path: Path,name: str) -> None:
    size,expected=FILES[name]
    if path.is_symlink() or path.stat().st_size!=size:
        raise ValueError("wrong file size: "+name)
    with path.open("rb") as f:
        # Small files use the repository's Git blob identity. LFS uses SHA-256.
        actual=(file_digest(f,"sha256").hexdigest() if len(expected)==64 else
                sha1(f"blob {size}\0".encode()+f.read(),usedforsecurity=False).hexdigest())
    if actual!=expected:
        raise ValueError("wrong checkpoint: "+name)


def verified(weights: bool=True) -> Path:
    for name in FILES:
        if weights or name!="model.safetensors":
            verify(BASE/name,name)
    if {p.name for p in BASE.iterdir() if p.is_file()}-set(FILES):
        raise ValueError("unexpected files in checkpoint")
    return BASE.resolve()


def fetch() -> None:
    BASE.mkdir(exist_ok=True,parents=True)
    for name,(size,_) in FILES.items():
        target=BASE/name
        if target.exists():
            verify(target,name)
            continue
        if shutil.disk_usage(BASE).free<2*size+128*2**20:
            raise OSError("disk margin")
        url=f"https://huggingface.co/{MODEL}/resolve/{REV}/{name}"
        with urlopen(url,timeout=90) as reply:
            if urlparse(reply.url).scheme!="https":
                raise ValueError("insecure redirect")
            with NamedTemporaryFile(dir=BASE.parent,delete=False) as f:
                part=Path(f.name)
                try:
                    while block:=reply.read(1024*1024):
                        if f.tell()+len(block)>size:
                            raise ValueError("unexpected response size")
                        f.write(block)
                    f.close()
                    verify(part,name)
                    part.rename(target)
                finally:
                    part.unlink(missing_ok=True)
        print(name,size,"verified",flush=True)
    verified()


if __name__=="__main__":
    fetch()
