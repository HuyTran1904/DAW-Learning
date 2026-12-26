"""Bound local PC benchmarks. Never unload a pre-existing Ollama runner."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import subprocess
import threading
from time import monotonic, sleep
from typing import Iterator

from coach.runtime40 import MODELS
from coach.tutor import LocalOllama


@dataclass(frozen=True)
class Reading:
    free_mib: int
    used_mib: int
    temperature: int
    utilization: int


def read_gpu() -> Reading:
    raw=subprocess.check_output(["nvidia-smi","--query-gpu=memory.free,memory.used,temperature.gpu,utilization.gpu",
                                 "--format=csv,noheader,nounits"],timeout=4,text=True)
    if len(raw.strip().splitlines())!=1:
        raise RuntimeError("Expected one GPU")
    return Reading(*[int(x) for x in raw.strip().split(",")])


def check(sample: Reading, required: int=1792) -> None:
    if sample.free_mib<required or sample.temperature>=78:
        raise RuntimeError("Dừng do giới hạn VRAM hoặc nhiệt độ của lượt kiểm tra")


class BenchmarkClient(LocalOllama):
    def __init__(self,tag: str):
        super().__init__()
        self.tag=tag
        self.started=False

    def _post(self,path: str,body: dict) -> dict:
        if path=="/api/chat":
            if body["model"]!=self.tag or self.cancelled:
                raise InterruptedError("Dừng đo")
            self.started=True
            body={**body,"keep_alive":"20s"}
        return super()._post(path,body)


@contextmanager
def guarded(tag: str) -> Iterator[BenchmarkClient]:
    if os.getenv("DAW_GPU_BENCHMARK")!="1":
        raise PermissionError("Benchmark GPU chưa bật cho tiến trình này")
    required=dict(zip(MODELS,(3072,5120,7680)))[tag]
    client=BenchmarkClient(tag)
    control=LocalOllama()
    if control._request("/api/ps")["models"]:
        raise RuntimeError("Ollama đang có model khác. Giữ nguyên phiên hiện tại.")
    first=read_gpu()
    check(first,required)
    start=monotonic()
    samples=[asdict(first)]
    stop=threading.Event()
    errors=[]
    def watch() -> None:
        while not stop.wait(.7):
            try:
                current=read_gpu()
                samples.append(asdict(current))
                check(current)
                if monotonic()-start>300:
                    raise TimeoutError("Benchmark time limit")
            except (OSError,RuntimeError,ValueError,subprocess.SubprocessError) as exc:
                errors.append(type(exc).__name__)
                client.cancel()
                return
    worker=threading.Thread(target=watch,daemon=True)
    worker.start()
    try:
        yield client
    finally:
        stop.set()
        worker.join(timeout=5)
        try:
            if client.started:
                def loaded() -> bool:
                    return any(x["name"]==tag for x in control._request("/api/ps")["models"])
                if loaded():
                    control._request("/api/generate",{"model":tag,"keep_alive":0,"stream":False})
                    for _ in range(20):
                        if not loaded():
                            break
                        sleep(.25)
                    else:
                        raise RuntimeError("Chưa giải phóng model")
        finally:
            with (Path(os.environ["DAW_RUN"])/("gpu-"+str(MODELS.index(tag))+".jsonl")).open("a",encoding="utf8") as f:
                f.write(json.dumps(dict(tag=tag,elapsed=monotonic()-start,samples=samples,errors=errors))+"\n")
            print("GPU samples",len(samples),"min free MiB",min(x["free_mib"] for x in samples),
                  "max C",max(x["temperature"] for x in samples),"errors",errors,flush=True)
        if errors:
            raise RuntimeError("GPU guard interrupted run")


if __name__=="__main__":
    from coach.music_request import classify
    with guarded(MODELS[0]) as local:
        action=classify(local,MODELS[0],"Viết vòng hợp âm R&B 4 ô nhịp giọng Dm",False)
        print("classification",action,"placement",local.placement,"tokens",local.timings[-1]["eval_count"])
        if not local.placement or local.placement.startswith("GPU 0%"):
            raise RuntimeError("GPU placement unverified")
