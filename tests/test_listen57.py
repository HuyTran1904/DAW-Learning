"""Unit controls only. No signed rights, real participants or sound output."""
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from tools import pilot39,listen57


def wav(hz: int,rate: int=16000,gain: float=.2) -> bytes:
    stream=BytesIO()
    sf.write(stream,gain*np.sin(np.arange(rate*2)*2*np.pi*hz/rate),rate,format="WAV")
    return stream.getvalue()


def test_match_same_region_without_leaking_order_or_changing_pitch() -> None:
    source=(wav(330),wav(440,gain=.05))
    a,b=listen57.windows(source,1,1)
    clips=[sf.read(BytesIO(x))[0] for x in (a,b)]
    assert [np.abs(np.fft.rfft(x)).argmax() for x in clips]==[330,440]
    assert abs(np.std(clips[0])-np.std(clips[1]))<1e-5
    assert max(np.max(abs(x)) for x in clips)<.06
    for pair in ((source[0],wav(220,32000)),(source[0],wav(0)),(source[0],source[0])):
        with pytest.raises(ValueError):
            listen57.windows(pair,0,1)
    for start,length in ((-1,1),(1,2),(0,9),(0,0)):
        with pytest.raises(ValueError):
            listen57.windows(source,start,length)


def test_empty_pilot_never_opens_audio_or_creates_votes(tmp_path: Path) -> None:
    folder=tmp_path/"forms"
    pilot39.prepare(folder)
    assert listen57.tally(folder)["paired"]==0
    with pytest.raises(ValueError):
        listen57.select(folder,"PC-01")
    assert not list(folder.glob("*.json"))


def test_blind_choice_requires_both_and_revalidates_without_playing() -> None:
    plays=[]
    commands=iter(["x","1","x","2","y"])
    assert listen57.ask(lambda:next(commands),plays.append)==2
    assert plays==[1,2]
    with pytest.raises(PermissionError):
        listen57.ask(lambda:"1",lambda _:(_ for _ in ()).throw(PermissionError()))
    assert listen57.ask(lambda:"q",plays.append) is None

def test_corrupt_ballot_never_becomes_a_result(tmp_path: Path) -> None:
    path=tmp_path/"PC-01-teacher-revision.json"
    path.write_text('{"role":"producer","revision":"stale"}')
    with pytest.raises(ValueError):
        listen57.votes(tmp_path,"PC-01","revision")


def test_identical_material_cannot_count_twice(tmp_path: Path) -> None:
    for name in ("a.wav","renamed.wav"):
        (tmp_path/name).write_bytes(wav(330))
    with pytest.raises(ValueError):
        listen57.windows(((tmp_path/"a.wav").read_bytes(),(tmp_path/"renamed.wav").read_bytes()),0,2)
