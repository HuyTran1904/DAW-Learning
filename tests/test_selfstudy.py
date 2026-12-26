from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import create_app
from coach.rubric75 import compare, decode
from tests.test_rubric75 import example


def test_shift_one() -> None:
    a = decode(example("hats"))
    n = next(n for n in a if n.pitch == 42 and n.tick == 240)
    changed = tuple(replace(x, tick=241) if x is n else x for x in a)
    row = compare("hats", changed, None)[0]
    assert row.a == 1 and "+1.04 ms" in row.detail


def test_here_not_priority(tmp_path: Path) -> None:
    raw = example("hats", -1)
    with TestClient(create_app(tmp_path/"db"),base_url="http://127.0.0.1") as client:
        def post(query: str):
            return client.post("/api/v1/studies/hats?size="+str(len(raw))+query,
                               headers={"x-classroom":"1"},content=raw)
        report = post("").json()
        assert report["priority"] == "b4-grid"
        query = "&why=true&selected=b3-grid&revision="
        reply = post(query+report["revision"]).json()
        assert "ô 3" in reply["advice"] and reply["priority"] == "b4-grid"
        assert post(query+"stale").status_code == 409
        assert post(query.replace("b3","b9")+report["revision"]).status_code == 422

@pytest.mark.parametrize("a,b,w,expected",[
    ([1],[1],60,[0]), ([1],[51],60,[50]),([51],[1],60,[-50]),
    ([1920],[1919],60,[-1]), ([1920],[1980],60,[60]),
    ([1],[62],60,[None,None]),([1,2],[2],60,[None,0]),
    ([1],[1,1],60,[0,None]), ([60,120],[1,61],60,[-59,-59]),
    ([1,3],[2],60,[1,None]), ([],[1],60,[None]), ([1],[],60,[None])])
def test_onsets(a: list[int],b: list[int],w: int,expected: list[int|None]) -> None:
    from coach.onsets import align, describe
    pairs=align(a,b,w)
    assert [m.delta for m in pairs]==expected
    if expected==[50]:
        assert "+52.08 ms" in describe(pairs,480,120)[1]
        assert describe(pairs,960,120,50)[0]==0


def test_groove_ppq() -> None:
    from coach.onsets import groove_report, align
    import mido
    from io import BytesIO
    def file(ppq: int, delay: int) -> bytes:
        song=mido.MidiFile(type=1,ticks_per_beat=ppq)
        track=song.add_track()
        track.append(mido.MetaMessage("set_tempo",tempo=500000))
        track.append(mido.MetaMessage("time_signature"))
        for channel,start in [(9,0),(1,ppq+delay)]:
            part=song.add_track()
            part.append(mido.Message("note_on",channel=channel,note=36,time=start))
            part.append(mido.Message("note_off",channel=channel,note=36,time=ppq))
        buf=BytesIO()
        song.save(file=buf)
        return buf.getvalue()
    assert "+52.08 ms" in groove_report(file(480,0),file(960,100))[1]
    with pytest.raises(ValueError):
        align([1]*513,[],60)

def test_restore_without_promoting(tmp_path: Path) -> None:
    import sqlite3
    from contextlib import closing
    from api.selfstudy import StudyLog, StudyLogWrite, history
    from api.song38 import SongRead, revisions, Notebook
    from tests.test_song38 import draft
    from api.classroom import migrate
    from api.backups import backup, recover
    from coach.progress import LessonProgress, save_progress, load_progress
    from fastapi import HTTPException

    db = tmp_path/"old.sqlite3"
    old = LessonProgress(studied=True,evidence="bằng chứng gốc")
    save_progress(db,"pulse",old)
    read = SongRead(profile="huy",project="bài 1",revision=0)
    saved = revisions(db,draft(0,1))
    key = Notebook(profile=read.profile,project=read.project)
    assert history(db,key)==[]
    for _ in range(2):
        migrate(db)
        assert revisions(db,read)==saved and load_progress(db)["pulse"]==old
    entry = StudyLog(unit="F01.01",brief=1,version=1,help=2,state="checked",marker="ô 1",
                     choice="own",reason="giữ phách",result="đếm lại",confidence="tự thử",
                     product="v1",files=[],ratings=[1]*6,context="mốc",feedback="",timing="",independent=False)
    item = StudyLogWrite(**key.model_dump(),parent=0,entry=entry)
    one = history(db,item)
    assert history(db,item)==one
    assert not history(db,Notebook(profile="khác",project=read.project))
    with pytest.raises(HTTPException):
        history(db,item.model_copy(update={"entry":entry.model_copy(update={"reason":"ghi đè"})}))
    def attempt(**fields: object) -> StudyLogWrite:
        return item.model_copy(update={"parent":1,"entry":entry.model_copy(update=fields)})
    for bad in [attempt(help=0),attempt(brief=2,independent=True),attempt(brief=2,help=0,independent=True)]:
        with pytest.raises(HTTPException):
            history(db,bad)
    full=history(db,attempt(brief=2,independent=True,product="v2",help=0))
    side = db.with_name(db.name+".songs.sqlite3")
    blob = backup(db)
    path = recover(tmp_path,blob,recover(tmp_path,blob,"").digest)
    copy = tmp_path/f"recovered-{path.identifier}.sqlite3"
    assert path.notebook and not path.legacy
    assert side.is_file()
    with closing(sqlite3.connect(str(copy)+".songs.sqlite3")) as dst:
        assert dst.execute("PRAGMA integrity_check").fetchone()==("ok",)
    assert history(copy,key)==full and revisions(copy,read)==saved and load_progress(copy)["pulse"]==old


def test_no_outbound(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    import socket
    from coach.tutor import LocalOllama
    attempted=[]
    def blocked(*args: object,**kwargs: object) -> None:
        attempted.append(True)
        raise AssertionError("unexpected network or model")
    monkeypatch.setattr(LocalOllama,"__init__",blocked)
    with TestClient(create_app(tmp_path/"db"),base_url="http://localhost") as client:
        monkeypatch.setattr(socket.socket,"connect",blocked)
        assert client.get("/api/v1/home").is_success
        assert len(client.get("/api/v1/self/units").json())==350
        assert client.post("/api/v1/self/read",headers={"x-classroom":"1"},
                           json={"profile":"local","project":"x"}).json()==[]
    assert not attempted

def test_renamed_media_and_guidance_cannot_become_independent() -> None:
    from api.selfstudy import StudyLog, WaveProof, RecordEntry, validate
    from fastapi import HTTPException
    wave=WaveProof(slot="A",digest="a"*64,seconds=1,peak=.1,rate=44100)
    base=StudyLog(unit="Z01.08",version=1,brief=1,help=3,state="checked",marker="0:01",
                  choice="A",reason="kênh",result="đầu ra",confidence="khá rõ",
                  product="gốc",files=[wave],ratings=[1]*6,context="đã thử",feedback="",timing="",independent=False)
    records=[RecordEntry(revision=1,saved="2026-01-01 00:00:00Z",entry=base)]
    new=base.model_copy(update=dict(brief=2,help=0,product="đổi tên",independent=True))
    with pytest.raises(HTTPException):
        validate(new,records)
    other=new.model_copy(update=dict(files=[wave.model_copy(update=dict(digest="b"*64))]))
    validate(other,records)
    with pytest.raises(HTTPException):
        validate(other.model_copy(update=dict(help=1)),records)
    with pytest.raises(HTTPException):
        validate(other.model_copy(update=dict(files=[wave.model_copy(update=dict(peak=0))])),records)


def test_stale_c_and_choice() -> None:
    from api.selfstudy import StudyLog, WaveProof, RecordEntry, validate
    from fastapi import HTTPException
    waves=[WaveProof(slot=k,digest=k.lower()*64,seconds=1,peak=.1,rate=44100) for k in ("A","B","C")]
    base=StudyLog(unit="A01.10",version=1,brief=1,help=0,state="submitted",marker="1 và 2",
                  choice="A",reason="độ gần",result="đã thử",confidence="rõ",
                  product="v1",files=waves[:2],ratings=[1]*6,context="đã thử",feedback="",timing="",independent=False)
    validate(base,[])
    records=[RecordEntry(revision=1,saved="2026-01-01 00:00:00Z",entry=base)]
    complete=base.model_copy(update=dict(state="checked",files=waves,feedback="so hai cách"))
    for keep in ("A","B","C","own"):
        validate(complete.model_copy(update={"choice":keep}),records)
    stale=[waves[0],waves[1].model_copy(update=dict(digest="d"*64)),waves[2]]
    for row in (complete.model_copy(update=dict(files=stale)),base.model_copy(update=dict(choice="C"))):
        with pytest.raises(HTTPException):
            validate(row,records)

def test_wave_extensible_and_duration() -> None:
    from io import BytesIO
    import numpy as np
    import soundfile as sf
    from api.selfstudy import proof
    def silence(frames: int) -> bytes:
        data=BytesIO()
        sf.write(data,np.zeros(frames,dtype=np.int16),8000,format="WAVEX",subtype="PCM_16")
        return data.getvalue()
    assert proof(silence(8000),"A").peak==0
    assert proof(silence(300*8000),"B").seconds==300
    with pytest.raises(ValueError):
        proof(silence(300*8000+1),"B")

def test_export_evidence_checks_both_channels_across_blocks() -> None:
    import numpy as np
    from tests.test_audio import wav
    from api.selfstudy import proof, WaveProof
    samples = np.zeros((140000,2))
    samples[66001,1] = 0.25
    samples[67000,0] = -0.5
    f = proof(wav(samples,"PCM_24"),"A")
    assert (f.channels,f.subtype,f.leading_zero,f.trailing_zero)==(2,"PCM_24",66001,72999)
    legacy = WaveProof.model_validate(f.model_dump(include={"slot","digest","rate","seconds","peak"}))
    assert legacy.channels is legacy.subtype is legacy.leading_zero is legacy.trailing_zero is None
    mono = proof(wav(samples[:,0]),"B")
    assert (mono.channels,mono.subtype,mono.leading_zero,mono.trailing_zero)==(1,"FLOAT",67000,72999)
    silent = proof(wav(np.zeros(8000)),"A")
    assert silent.leading_zero is None and silent.trailing_zero is None and silent.peak==0
