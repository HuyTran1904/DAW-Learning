from base64 import b64decode
from io import BytesIO
from pathlib import Path
import mido
import numpy as np
import pytest
from scipy.io import wavfile
from api import turn36
from api.coaching import Question,coach
from coach.decisions58 import interpret
from tools.readiness64 import decision

BASE="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"
CASES=[["Đừng tăng lên 100 BPM, chỉ chuyển sang Mi thứ","E",88],["Giữ nguyên giọng, đừng chuyển sang Mi thứ","D",88],["Đừng phát thử","D",88],["Không giảm 5 bpm","D",88],["Giảm đi 5 BPM","D",83],["Không phải 88 BPM, ý mình là 95 BPM","D",95]]
OLD=turn36.Composition(key="D",tempo=88,style="R&B",bars=4)


@pytest.mark.parametrize("text,key,bpm",CASES)
def test_parse(text: str,key: str,bpm: int) -> None:
    d=interpret(text,OLD.model_dump())
    assert d.action!="listen" and not d.ambiguous
    assert {**OLD.model_dump(),**{o.field:o.target for o in d.operations}}==dict(OLD.model_dump(),key=key,tempo=bpm)


@pytest.mark.parametrize("text,key,bpm",CASES)
def test_api(text: str,key: str,bpm: int,tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    state=coach(Question(question=BASE,daw="FL Studio"),root=tmp_path).conversation
    with monkeypatch.context() as m:
        m.setattr(turn36,"audition",lambda *_:pytest.fail("forbidden render"))
        result=coach(Question(question=text,daw="FL Studio",conversation=state),root=tmp_path)
    assert result.conversation and result.conversation.composition==OLD.model_copy(update=dict(key=key,tempo=bpm))
    assert result.conversation.subject=="compose" and not result.clips
    play=coach(Question(question="Nghe thử",daw="FL Studio",conversation=result.conversation),root=tmp_path)
    assert len(play.clips)==2 and "hòa âm chung" in play.mix_prompt
    for clip in play.clips:
        sr,x=wavfile.read(BytesIO(b64decode(clip.wav)))
        assert abs(len(x)-sr*960/bpm)<2 and np.max(np.abs(x))<1
        mid=mido.MidiFile(file=BytesIO(b64decode(clip.midi)))
        assert abs(mid.length-960/bpm)<.00002
        assert [m.note for m in mid.tracks[0] if m.type=="note_on"][0]==(52 if key=="E" else 50)


def test_skewed_training_cannot_pass() -> None:
    tasks={k:dict(train=n,dev=1,test=1) for k,n in zip(("teaching","intent","review"),[49998,1,1])}
    r=decision(dict(tasks=tasks,tokenized=50000,permissions=True,accumulation=8))
    assert r["flags"]["DATA_50000_READY"]=="BLOCKED"


def test_harmony_is_not_a_genre_example(tmp_path: Path) -> None:
    state=coach(Question(question=BASE,daw="FL Studio"),root=tmp_path).conversation
    results=[]
    for style in ("R&B","Trap","Modern Pop"):
        change=coach(Question(question="Chuyển sang "+style,conversation=state),root=tmp_path)
        play=coach(Question(question="Nghe thử",conversation=change.conversation),root=tmp_path)
        assert play.conversation.composition.style==style
        results.append(play)
    for i in (0,1):
        assert len({b64decode(x.clips[i].midi) for x in results})==1
        assert len({wavfile.read(BytesIO(b64decode(x.clips[i].wav)))[1].tobytes() for x in results})==1
    assert all("hòa âm chung" in x.mix_prompt for x in results)
