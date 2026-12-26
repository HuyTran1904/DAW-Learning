"""Cross-check one isolated factory render with two independent PCM readers."""
from __future__ import annotations

from array import array
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import sys
import wave

from .corpus53 import save

ROOT=Path(".local-grading/road40/5.7").resolve()


def read_pcm(path: Path) -> dict:
    with wave.open(str(path),"rb") as stream:
        n,rate,channels=stream.getnframes(),stream.getframerate(),stream.getnchannels()
        if stream.getsampwidth()!=2 or channels!=2 or not 8000<=rate<=192000 or not rate<=n<=60*rate:
            raise ValueError("expected short stereo PCM16")
        data=array("h",stream.readframes(n))
    if len(data)!=n*channels:
        raise ValueError("truncated file")
    if sys.byteorder!="little":
        data.byteswap()
    peak=max(map(abs,data))
    rms=math.sqrt(sum(v*v for v in data)/len(data))/32768
    frame=next(i for i,v in enumerate(data) if abs(v)==peak)//channels
    return dict(rate=rate,channels=channels,frames=n,rms_fs=rms,silent=not peak,
                seconds=n/rate,peak_time=frame/rate,peak_fs=peak/32768,
                peak_dbfs=20*math.log10(peak/32768) if peak else None)


def verify(folder: Path) -> dict:
    folder=folder.resolve()
    if folder.parent!=ROOT:
        raise ValueError("only isolated factory renders")
    info=json.loads((folder/"render.json").read_text("utf-8-sig"))
    src=folder/"flkeys.flp"
    path=folder/"flkeys.wav"
    if (info.get("exit")!=0 or info.get("timeout") or src.is_symlink() or path.is_symlink()
            or info["project"] not in {"Image-Line 3OSC render test","Image-Line FL Keys render test"}
            or info["sha256"].lower()!=sha256(src.read_bytes()).hexdigest()):
        raise ValueError("missing render provenance")
    metrics=read_pcm(path)
    from api.coaching import coach,Question
    raw=path.read_bytes()
    answer=coach(Question(question="Đo đỉnh mẫu file này",daw="FL Studio"),a=raw)
    value=next(r for r in answer.observations if r.id=="A.peak")
    if not answer.limitations or not answer.verify or not answer.next_action:
        raise ValueError("no repeatable check")
    if metrics["silent"]:
        if answer.scope!="missing" or answer.clips or value.value!=0:
            raise ValueError("silent render accepted")
    elif (value.unit!="dBFS" or abs(value.value-metrics["peak_dbfs"])>1e-5 or
          not answer.listen_window or not answer.listen_window[0]<=metrics["peak_time"]<=answer.listen_window[1]):
        raise ValueError("different peak or excerpt")
    return dict(**metrics,version=info["version"],project=info["project"],wav_sha256=sha256(raw).hexdigest(),
                result="SILENT" if metrics["silent"] else "SIGNAL",coach=answer.summary)


def main() -> None:
    out=Path(os.environ["DAW_RUN"]).resolve()
    if out.parent!=ROOT:
        raise ValueError("use road40 5.7")
    rows=[verify(Path(name)) for name in sys.argv[1:]]
    save(out/"measured.json",rows)
    print(rows)
    if not any(not row["silent"] for row in rows):
        raise SystemExit(1)


if __name__=="__main__":
    main()
