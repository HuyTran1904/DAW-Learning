"""Immutable audio analysis results using the existing V1 DSP and labels."""
import json
from pathlib import Path

import numpy as np

from coach.audio import analyze, inspect_audio
from coach.feedback import level_check, loudness_note
from coach import history
from .classroom import Model


class Metric(Model):
    name: str
    value: float | None


class Analysis(Model):
    start: float
    duration: float
    total: float
    format: str
    metrics: list[Metric]
    title: str
    evidence: str
    limitation: str
    action: str
    loudness: str
    envelope: list[float]
    frequencies: list[float]
    db: list[float]


class Version(Model):
    id: int
    project: str
    version: str
    saved: str
    metrics: list[Metric]


def measure(data: bytes, start: float, duration: float | None, end: bool,
            path: Path, labels: tuple[str,str] | None) -> Analysis:
    info=inspect_audio(data)
    if end or (info.needs_selection and duration is None):
        duration=min(duration if duration is not None else 10.,info.seconds)
    if end and duration is not None:
        start=info.seconds-duration
    report=analyze(data,start=start,duration=duration)
    check=level_check(report)
    peak=np.abs(report.samples).max(axis=1)
    envelope=[float(block.max()) for block in np.array_split(peak,min(320,len(peak)))]
    # Partition every Welch bin exactly once. Keep the actual coordinate
    # of each maximum, including DC and Nyquist, never the band centre.
    edges=np.unique(np.geomspace(1,len(report.power)+1,241).astype(int)-1)
    edges[-1]=len(report.power)
    bins=np.array([lo+np.argmax(report.power[lo:hi]) for lo,hi in zip(edges,edges[1:])])
    power=10*np.log10(np.maximum(report.power[bins],1e-16))
    result=Analysis(start=report.source_start,duration=len(report.samples)/report.rate,
                    total=info.seconds,format=f"{info.container} · {info.subtype}",
                    metrics=[Metric(name=k,value=v) for k,v in history.snapshot(report).items()],
                    title=check.title,evidence=check.evidence,limitation=check.limitation,action=check.action,
                    loudness=loudness_note(report),envelope=envelope,
                    frequencies=report.frequencies[bins].tolist(),db=power.tolist())
    if labels is not None:
        history.save(path,*labels,report)
    return result


def versions(path: Path) -> list[Version]:
    with history.database(path) as db:
        return [Version(id=i,project=p,version=v,saved=t,
                        metrics=[Metric(name=k,value=value) for k,value in json.loads(raw).items()
                                 if value is None or type(value) in (int,float)])
                for i,p,v,t,raw in db.execute("SELECT id,project,version,saved,metrics FROM versions ORDER BY id DESC")]
