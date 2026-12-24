from base64 import b64decode
from io import BytesIO
from pathlib import Path
import mido
import pytest
from scipy.io import wavfile
from api.coaching import coach,Question
from api.clap68 import respond,Take
from coach.style66 import pair,validate_pair
from coach.music_request import slots
from api import turn36

CASES=["Bạn đừng tăng lên 100 BPM nhé","Anh đừng chuyển sang Mi thứ nhé","Làm ơn đừng giảm 5 BPM","Bạn đừng phát thử","Không đổi giọng, chuyển sang Mi thứ","Tăng 5 BPM rồi giảm 2 BPM giúp mình","Hạ xuống 80 BPM và phát lại","Đổi từ 88 lên 95","Đừng đổi từ 88 lên 100 BPM, chỉ phát lại","Giữ 88 BPM, đừng tăng. Chuyển sang Trap giúp mình","Cho mình thử ở 92 BPM nhưng đừng lưu","Bạn tăng giúp mình 5 BPM được không?"]

@pytest.mark.parametrize("i",range(12))
def test_changes(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,i:int)->None:
    state=coach(Question(question="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"),root=tmp_path).conversation
    count=[]
    original=turn36.audition
    def spy(plan):
        count.append(plan.tempo)
        return original(plan)
    monkeypatch.setattr(turn36,"audition",spy)
    before=state.composition
    parsed=slots(CASES[i],"FL Studio",old=True,prior=before.model_dump())
    b=coach(Question(question=CASES[i],conversation=state),root=tmp_path)
    bpm=[88,88,88,88,88,91,80,95,88,88,88,93][i]
    expected=before.model_copy(update={"tempo":bpm,"style":"Trap" if i==9 else "R&B"})
    assert b.conversation and b.conversation.composition==expected
    assert (b.scope=="missing")==bool(parsed.missing)==(i==4)
    assert (b.conversation.revision==state.revision)==(expected==before)
    if i==5:
        assert b.conversation.undo==before
    demo={6:80,8:88,10:92}.get(i)
    assert count==([demo] if demo else [])
    assert len(b.clips)==(2 if demo else 0)
    for c in b.clips:
        rate,x=wavfile.read(BytesIO(b64decode(c.wav)))
        assert abs(len(x)-rate*960/demo)<2
        assert mido.MidiFile(file=BytesIO(b64decode(c.midi))).length==pytest.approx(960/demo,abs=.00002)
    assert coach(Question(question="Nghe thử",conversation=b.conversation),root=tmp_path).conversation.composition==expected


@pytest.mark.parametrize("bars,name",[(2,"B♭maj7"),(3,"Fmaj7"),(4,"C7")])
def test_seventh(bars:int,name:str)->None:
    a,b=pair("R&B",2,"D",False,88,bars,False)
    assert b.labels[-1].replace('Bb','B♭')==name and a.labels[-1]!=b.labels[-1]
    assert validate_pair(a,b,"R&B",2)
    if bars==4:
        midi=mido.MidiFile(file=BytesIO(b.midi()))
        assert [m.note for m in midi.tracks[0] if m.type=="note_on" and m.channel==0][-4:]==[48,52,55,58]


def test_multiple_errors()->None:
    a=[0.]*16
    assert "ô 1" not in respond(Take(delta=a),None,0).feedback
    b=a.copy()
    a[4]=50
    b[4]=12.5
    b[15]=125
    reply=respond(Take(delta=a),Take(delta=b),0)
    assert "37.5" in reply.feedback and "ô 8 phách 4" in reply.feedback and "125" in reply.feedback
