from base64 import b64decode
from io import BytesIO
from pathlib import Path

import mido
import numpy as np
import pytest
from scipy.io import wavfile
from api.coaching import coach, Question
from api.turn36 import Conversation
from api.mix_coach import Advice

BASE="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"
CASES=[
 ("Em thích R&B, cho em vòng hợp âm 8 ô ở giọng Rê thứ 80 BPM","D",8,80),
 ("Viết vòng hợp âm R&B 4 ô ở giọng Rê thứ nhịp 4/4","D",4,120),
 ("Viết vòng hợp âm R&B 4 ô nhịp ở giọng em 90 bpm","E",4,90),
 ("Đổi từ Rê thứ sang Mi thứ","E",4,88),
 ("Đổi từ 88 BPM sang 95 BPM","D",4,95),
 ("Từ 4 ô lên 8 ô","D",8,88),
 ("Không đổi tempo, chỉ tăng lên 8 ô","D",8,88),
 ("Giờ đổi sang Trap, giữ nguyên 4 ô 88 bpm","D",4,88),
 ("Tăng 5 BPM","D",4,93),
 ("Giảm tempo 10 BPM","D",4,78),
 ("Không phải Rê thứ, em muốn Đô thứ","C",4,88),
 ("Chuyển sang nhịp 6/8","D",4,88),
 ("Đổi sang Đô trưởng và tăng lên 8 ô 95 bpm","C",8,95),
]


def ask(path: Path,text: str,state: Conversation|None=None) -> Advice:
    return coach(Question(question=text,daw="FL Studio",conversation=state,local=False),root=path)


@pytest.mark.parametrize("i",range(len(CASES)))
def test_revision(i: int,tmp_path: Path) -> None:
    state=ask(tmp_path,BASE).conversation if i>=3 else None
    text,key,bars,tempo=CASES[i]
    a=ask(tmp_path,text,state)
    assert a.conversation and (p:=a.conversation.composition),a.summary
    assert (p.key,p.bars,p.tempo,p.mode,p.style)==(key,bars,tempo,"major" if i==12 else "minor","Trap" if i==7 else "R&B")
    if i==11:
        assert a.scope=="missing" and not a.clips and a.conversation==state
    else:
        assert a.scope=="knowledge" and f"{tempo} BPM" in a.explanation and p.style in a.summary


def test_progression_sound(tmp_path: Path) -> None:
    state=None
    for t in (BASE,"Đổi từ Rê thứ sang Mi thứ","Từ 88 lên 95 BPM","Nghe thử"):
        a=ask(tmp_path,t,state)
        state=a.conversation
    assert state and state.composition and (state.composition.key,state.composition.tempo)==("E",95)
    assert "Mi thứ" in a.summary and "95 BPM" in a.explanation and "Em" in a.next_action
    assert len(a.clips)==2
    for clip in a.clips:
        assert clip.harmony==["Em","C","G","D"]
        rate,x=wavfile.read(BytesIO(b64decode(clip.wav)))
        assert abs(len(x)-rate*960/95)<2
        for bar in range(4):
            i=round(rate*bar*240/95)
            assert np.max(np.abs(x[i+1:i+800]))>.04
            if i:
                assert np.max(np.abs(x[i-400:i-5]))<1e-5
        freq=np.fft.rfftfreq(rate,1/rate)
        peaks=freq[np.argsort(abs(np.fft.rfft(x[:rate])))[-10:]]
        assert all(min(abs(peaks-f))<1 for f in [164.81,196,246.94])
        midi=mido.MidiFile(file=BytesIO(b64decode(clip.midi)))
        assert midi.length==pytest.approx(960/95,abs=.00002)
        assert [m.note for m in midi.tracks[0] if m.type=="note_on"][:3]==[52,55,59]

@pytest.mark.parametrize("request_text,key,bars,bpm",[
    ("Cho em vòng hợp âm Neo Soul tám ô giọng F♯m chín mươi BPM","F#",8,90),
    ("Viet vong hop am R&B  bon o giong B♭m 90bpm","Bb",4,90),
    ("90 bpm, viết vòng hợp âm Pop 8 ô A minor","A",8,90),
    ("Viết vòng hợp âm R&B giọng Em 4 ô nhịp 4 / 4","E",4,120),
])
def test_symbols(tmp_path: Path,request_text: str,key: str,bars: int,bpm: int) -> None:
    a=ask(tmp_path,request_text)
    assert a.conversation and (p:=a.conversation.composition)
    assert (p.key,p.bars,p.tempo)==(key,bars,bpm)


@pytest.mark.parametrize("change",["Tăng 200 BPM","Từ 75 lên 90 BPM","Đổi 80 BPM hoặc 95 BPM",
    "Đổi từ Mi thứ sang Đô thứ","Tăng lên 222 ô","Đổi tempo sang 80.5 BPM",
    "Đổi sang Mi thứ hoặc Fa thứ","Không đổi tempo, chuyển sang 99 BPM"])
def test_conflict_and_repair(tmp_path: Path,change: str) -> None:
    state=ask(tmp_path,BASE).conversation
    a=ask(tmp_path,change,state)
    assert a.scope=="missing" and a.conversation==state and not a.clips
    b=ask(tmp_path,"95 BPM",a.conversation)
    assert b.conversation and b.conversation.composition and b.conversation.composition.tempo==95


def test_no_guess(tmp_path: Path) -> None:
    for question in ("Tăng thêm 5 BPM","Đổi từ Rê thứ sang Mi thứ","Từ 4 ô lên 8 ô"):
        a=ask(tmp_path,question)
        assert a.scope=="missing" and not a.conversation
    for question in ("Dm7 là gì?","Tại sao phải đổi từ Dm sang Em?"):
        a=ask(tmp_path,question,ask(tmp_path,BASE).conversation)
        assert not a.clips and (not a.conversation or not a.conversation.composition or a.conversation.composition.key=="D")
