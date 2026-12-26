from base64 import b64decode
from io import BytesIO

import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api.coaching import coach,needs_audio
from api.mix_coach import Question,measure
from test_mix_coach import wav


@pytest.mark.parametrize("words",["1.0-2.0","00:01–00:02","từ giây 1 đến giây 2","1,0s - 2,0s"])
def test_span(words):
    q=Question(question="Nghe mono ở "+words)
    assert needs_audio(q)
    result=measure(q,wav(),b"",0,None)
    assert result.listen_window==[1.,2.]
    assert sf.info(BytesIO(b64decode(result.clips[0].wav))).duration==1
    assert all((r.start,r.end)==(1.,2.) for r in result.observations)


@pytest.mark.parametrize("words",["giây 1 và 4","giây 1 và giây 4","1s hoặc 4","1 và 4 giây","00:61","1-2 và 4-5","-1.2s","1.5-1.0","1.25","giây 1.2.3","ô nhịp 3 đến 5"])
def test_clarify(words):
    q=Question(question="Mono tại "+words)
    r=measure(q,wav(),b"",0,None)
    assert r.missing_inputs and not r.clips and not needs_audio(q)


@pytest.mark.parametrize("bpm,beats,unit,first,expected",[(120,4,4,0,[4,6]),(120,3,4,.25,[3.25,4.75]),(60,2,8,1,[3,4])])
def test_bars(bpm,beats,unit,first,expected):
    q=Question(question="Mono ô nhịp 3",tempo=bpm,beats=beats,beat_unit=unit,first_beat=first)
    assert needs_audio(q)
    assert measure(q,wav(),b"",0,None).listen_window==expected
    q=q.model_copy(update={"question":"Mono ô nhịp 3 đến 5","tempo":240,"beats":4,"beat_unit":4,"first_beat":0})
    assert measure(q,wav(),b"",0,None).listen_window==[2,5]


@pytest.mark.parametrize("goal,key",[("Kiểm tra mono compatibility","mono"),("Kiểm tra loudness","level"),("Cải thiện groove","MIDI"),("Làm vocal rõ hơn","stem")])
def test_goal(goal,key,tmp_path):
    q=Question(question="Tôi nên sửa gì trước?",goal=goal)
    r=coach(q,wav(),root=tmp_path)
    if key in {"MIDI","stem"}:
        assert not r.observations and key in str(r.missing_inputs) and not needs_audio(q)
    else:
        assert r.scope==key and r.observations and needs_audio(q)
        assert coach(q,root=tmp_path).missing_inputs
    exact=q.model_copy(update={"question":"mono tại 1s"})
    assert coach(exact,wav(),root=tmp_path).listen_window==[1,1.5]


@pytest.mark.parametrize("words", ["Lọc ở 2,5 kHz", "EQ 200-400 Hz", "Nén 1.5-3 dB", "Giảm -3.5 dB", "Tempo 90-120 BPM"])
def test_units_are_not_timestamps(words: str) -> None:
    q=Question(question=words)
    assert not q.intent().time and not q.intent().clarify


@pytest.mark.parametrize("words", ["-1-2", "-00:01", "1s và 00:01", "0:90-1:30"])
def test_bad_times(words: str) -> None:
    q=Question(question="Mono ở "+words)
    assert q.intent().clarify and not needs_audio(q)


@pytest.mark.parametrize("name",["BS.1770","BS.1770-4","ITU-R BS.1770-5"])
def test_standard_id_not_a_window(name: str) -> None:
    q=Question(question=f"{name} đo loudness và true peak thế nào?")
    assert not q.intent().time and not q.intent().clarify


@pytest.mark.parametrize("text",["keyboard cho game", "bán đàn violin", "giá bán bàn phím cơ"])
def test_unrelated_requests(text: str,tmp_path) -> None:
    assert not coach(Question(question=text),root=tmp_path).sources

@pytest.mark.parametrize("meter", ["4/4", "6/8", "3 / 4", "12/8"])
def test_written_meter_is_not_the_ordinal_number_of_a_bar(meter: str) -> None:
    q = Question(question=f"Điền bao nhiêu nốt móc đơn trong một ô nhịp {meter}?")
    assert q.intent().kind == "knowledge"
    assert not q.intent().time and not q.intent().clarify and not needs_audio(q)
    comparison = Question(question=f"Đo mono ô nhịp {meter}").intent()
    assert comparison.clarify and not comparison.time
    timed = Question(question=f"Kiểm tra mono bài ở nhịp {meter} từ giây 1 đến giây 2").intent()
    assert timed.time == (1., 2.)


def test_incomplete_time_selection_still_needs_the_tempo_map() -> None:
    assert Question(question="Đo mono ô nhịp 4").intent().clarify
    assert Question(question="Đo mono ô nhịp 4", tempo=120, beats=4,
                    beat_unit=4, first_beat=0.).intent().time == (6., 8.)

def test_unaccented_keep_grid_is_distinct_from_an_unknown_problem() -> None:
    from coach.intent import parse

    assert not parse("Doi luc hi-hat ma van de thang phach trong FL").clarify
    assert parse("Em vẫn để nguyên nhịp mà có vấn đề gì vậy?").clarify
    assert parse("Bai co van de gi?").clarify
