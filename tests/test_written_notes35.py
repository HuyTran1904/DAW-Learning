"""Written pitches are an exercise, never a measurement on the learner's file."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api.coaching import coach, kb, Question


@pytest.mark.parametrize("text,label,steps", [
    ("Từ Đô lên Mi là bao nhiêu cung?", "ba trưởng", 4),
    ("Rê tới Fa là quãng gì?", "ba thứ", 3),
    ("So C với E♭ cách mấy bán âm", "ba thứ", 3),
    ("Từ C xuống G là quãng mấy?", "bốn đúng", 5),
    ("B và F là quãng tăng hay giảm", "năm giảm", 6),
    ("C tới F♯ là quãng gì?", "bốn tăng", 6),
    ("G đi lên B là quãng mấy", "ba trưởng", 4),
])
def test_interval_answer(tmp_path:Path,text:str,label:str,steps:int) -> None:
    answer=coach(Question(question=text),root=tmp_path)
    assert label in answer.explanation and f"{steps} bán âm" in answer.explanation
    assert not answer.observations and not answer.listen_window
    assert len(answer.clips)==2 and answer.demo_seconds==2
    data,rate=sf.read(BytesIO(b64decode(answer.clips[0].wav)))
    assert len(data)==2*rate and max(abs(data))<.6
    def peak(start:float) -> float:
        segment=data[round(start*rate):round((start+.5)*rate)]
        return np.argmax(abs(np.fft.rfft(segment,n=4*rate)))/4
    delta=12*np.log2(peak(1.2)/peak(.2))
    assert delta==pytest.approx(-steps if "xuống" in text else steps,abs=.04)
    assert any(c.text==answer.explanation and c.evidence==[answer.sources[0].id] for c in answer.claims)
    again=coach(Question(question="Tại sao lại như vậy?",previous=answer.topic),root=tmp_path)
    assert again.clips==answer.clips and again.topic==answer.topic


@pytest.mark.parametrize("text,chord", [
    ("Em bấm D F# A thì hợp âm gì","D trưởng"),
    ("Re Fa La la hop am gi","D thứ"),
    ("Hợp âm E♭ G B♭", "Eb trưởng"),
    ("Hợp âm B D F", "B giảm"),
    ("Hợp âm C E G♯", "C tăng"),
])
def test_written_triad(tmp_path:Path,text:str,chord:str) -> None:
    answer=coach(Question(question=text),root=tmp_path)
    assert chord in answer.explanation and len(answer.clips)==2
    if chord == "D trưởng":
        assert "Rê – Fa thăng – La (D – F# – A)" in answer.summary
    if chord == "Eb trưởng":
        assert "Mi giáng – Sol – Si giáng" in answer.summary
    kb.remove("mt-triadsintroduction",tmp_path)
    assert not coach(Question(question="Giải thích đơn giản hơn",previous=answer.topic),root=tmp_path).clips


def test_pitch_calculation_is_not_reported_as_llm_output(tmp_path:Path) -> None:
    result=coach(Question(question="Từ Đô lên Mi là bao nhiêu cung?",local=True),root=tmp_path,client=object())
    assert result.clips and result.mode=="Minh họa trên máy" and result.model_id is None


def test_no_speculative_demo(tmp_path:Path) -> None:
    for q in [
        Question(question="Hợp âm C D E"),
        Question(question="Hợp âm C D# G"),
        Question(question="Từ Đô lên Mi là bao nhiêu cung?",context="ear"),
        Question(question="Quãng ba là gì?"),
        Question(question="Khoảng cách C tới E qua hai quãng tám"),
        Question(question="Vòng Am G F rồi trở lại G có bậc nào?"),
        Question(question="Từ Đô đến Đô là quãng gì?"),
        Question(question="Từ C đến F và G là quãng mấy?"),
        Question(question="Giải thích đơn giản hơn",previous="ref-pitch-u-c-zz"),
    ]:
        assert not coach(q,root=tmp_path).clips
