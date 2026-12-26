from pathlib import Path
import pytest
from api.labs37 import workshops
from coach.lab_audio import example
from api.coaching import coach,Question


def test_ninth_and_hat(tmp_path: Path) -> None:
    pairs={i.id:i.pair for i in workshops(tmp_path)}
    a,b=[example(pairs["rnb-nine"],v) for v in (False,True)]
    assert {n.pitch for n in a.notes}=={50,53,57,60}
    assert {n.pitch for n in b.notes}=={50,53,57,60,64}
    assert pairs["rnb-double"]=="self"
    a,b=[example(pairs["rnb-groove"],v) for v in (False,True)]
    changed=[(x,y) for x,y in zip(a.notes,b.notes,strict=True) if x!=y]
    assert len(changed)==8
    assert all(x.tick==y.tick and x.pitch==y.pitch==42 and x.velocity!=y.velocity and x.tick%480==240 for x,y in changed)


@pytest.mark.parametrize("text,key,bars,bpm",[
 ("Viết vòng hợp âm R&B 4 ô nhịp giọng Dm ở 85 BPM","D",4,85),
 ("Viết vòng hợp âm Neo Soul ở giọng Dm 8 bars","D",8,120),
 ("Viết vòng hợp âm R&B 4 ô nhịp ở giọng Fa thăng thứ","F#",4,120),
 ("Gợi ý vòng hợp âm R&B 4 ô nhịp giọng Rê thứ, 90bpm","D",4,90),
 ("Viết vòng hợp âm Pop 8 ô ở Đô trưởng","C",8,120)])
def test_natural(text: str,key: str,bars: int,bpm: int,tmp_path: Path) -> None:
    a=coach(Question(question=text,daw="FL Studio"),root=tmp_path)
    assert a.conversation and (p:=a.conversation.composition)
    assert (p.key,p.bars,p.tempo)==(key,bars,bpm)

@pytest.mark.parametrize("cpu",[True,False])
def test_runtime_selection(cpu: bool,monkeypatch: pytest.MonkeyPatch) -> None:
    from coach.tutor import LocalOllama
    from coach.runtime40 import MODELS
    client=LocalOllama(cpu_only=cpu)
    def request(path: str,body: dict|None=None) -> dict:
        if path=="/api/ps":
            return {"models":[{"name":MODELS[2],"size":100,"size_vram":0 if cpu else 75}]}
        assert body and body["think"] is False
        assert body["options"]["num_ctx"]==3072
        assert body["options"].get("num_gpu")== (0 if cpu else None)
        return {"model":MODELS[2]}
    monkeypatch.setattr(client,"_request",request)
    client._post("/api/chat",{"model":MODELS[2]})
    assert ("GPU 0%" if cpu else "GPU 75%") in client.placement
    with pytest.raises(ValueError):
        Question(question="x",model="cloud")

@pytest.mark.parametrize("text,key,bars,bpm",[
    ("Chuyển sang giọng Mi thứ giúp mình","E",4,88),
    ("Cho mình tăng lên 8 ô nhé","D",8,88),
    ("đổi tempo xuống 80 BPM","D",4,80),
    ("Vì sao lại chọn những hợp âm này?","D",4,88),
    ("Đổi sang Si giáng thứ 8 ô 90bpm","Bb",8,90)])
def test_changes(text: str,key: str,bars: int,bpm: int,tmp_path: Path) -> None:
    state=None
    for turn in ("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM",text,"Cho em nghe thử với"):
        a=coach(Question(question=turn,daw="FL Studio",conversation=state),root=tmp_path)
        state=a.conversation
        assert state and state.subject=="compose"
    assert (p:=state.composition)
    assert (p.key,p.bars,p.tempo)==(key,bars,bpm)
    assert len(a.clips)==2 and a.demo_seconds==pytest.approx(bars*240/bpm)


@pytest.mark.parametrize("style",["Pop R&B","Trap","Pop Ballad","Modern Pop","Neo-Soul"])
def test_begin_song(style: str,tmp_path: Path) -> None:
    a=coach(Question(question=f"Em muốn làm bài {style} từ đầu đến cuối",daw="FL Studio"),root=tmp_path)
    assert a.first_song and style in a.summary

def test_limits_and_major(tmp_path: Path) -> None:
    from coach.music_request import signature
    assert signature("Dm7")==("",None)
    state=None
    for t in ("Viết vòng hợp âm Pop 128 ô ở Đô trưởng","Đổi sang 80 BPM","Cho em nghe thử với"):
        a=coach(Question(question=t,conversation=state),root=tmp_path)
        state=a.conversation
    assert state and state.composition and state.composition.bars==128
    assert a.demo_seconds==30 and a.clips[0].harmony[:4]==["C","G","Am","F"]
    assert "10 ô" in " ".join(a.limitations)
    for text in ("đổi sang 0 ô","đổi sang 129 ô","đổi 3/4","đổi sang 6/8","đổi 400 BPM"):
        b=coach(Question(question=text,conversation=state),root=tmp_path)
        assert b.scope=="missing" and not b.clips and b.conversation==state
    tap=coach(Question(question="Cách dùng Tap Tempo trong FL?",conversation=state),root=tmp_path)
    assert tap.sources[0].id.startswith("fl-tempo:") and not tap.clips
    assert tap.conversation and tap.conversation.composition==state.composition

def test_benchmark_is_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.bench51 import run
    monkeypatch.delenv("DAW_GPU_BENCHMARK",raising=False)
    for profile in ("2","2m","3","3m"):
        with pytest.raises(PermissionError):
            run(profile)
