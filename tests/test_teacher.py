import pytest
pytest.importorskip("fastapi")
from api.coaching import coach
from api.mix_coach import Question,measure
from test_mix_coach import wav
from base64 import b64decode
from io import BytesIO
import soundfile as sf
import numpy as np


@pytest.mark.parametrize("rate",[16000,44100,48000])
@pytest.mark.parametrize("point",["giây 1","1,25s","00:04.2","từ giây 4 tới 4,5","từ 4 đến 4,5 giây","4,2s","đoạn tệ nhất","giây 7,99"])
def test_marker(rate,point):
    a=wav(rate=rate)
    r=measure(Question(question=point+" gộp mono"),a,b"",0,None)
    t=7.99 if "7,99" in point else 1.25 if point=="1,25s" else 1 if point=="giây 1" else 4.2
    left,right=r.listen_window
    assert left<=t<right
    x=sf.read(BytesIO(a))[0][round(left*rate):round(right*rate)]
    for clip,expected in zip(r.clips,[x,np.repeat(x.mean(axis=1,keepdims=True),2,axis=1)],strict=True):
        np.testing.assert_allclose(sf.read(BytesIO(b64decode(clip.wav)))[0],expected,atol=1e-6)
    if "từ" in point or "nhất" in point:
        assert [left,right]==[4,4.5] and not x.mean(axis=1).any()


@pytest.mark.parametrize("point",["giây 8","giây 14","giây -1","từ 6 đến 2 giây","giây thứ nhất","giây 1 hoặc giây 4","ô nhịp 3"])
def test_invalid(point):
    r=measure(Question(question="mono "+point),wav(),b"",0,None)
    assert r.missing_inputs and not r.clips


@pytest.mark.parametrize("topic",["peak","bass","LUFS","mono"])
def test_selection(topic):
    for t in [1,4.2]:
        r=measure(Question(question=f"{topic} tại {t}s"),wav(),b"",3,3)
        if t==1:
            assert not r.clips and r.missing_inputs
        else:
            assert r.observations and all(o.start<=t<o.end and o.end-o.start<=.501 for o in r.observations)


@pytest.mark.parametrize("text,fragment",[
("Cách thêm Pattern 2","Pattern"),("Ghi nốt MIDI","Notes"),("Làm sao để lưu các nốt khi đánh MIDI?","Notes"),
("Chuot co tieng nhung MIDI khong keu","Enable"),("MIDI bị trễ một chút","ASIO"),
("Tô đen vùng trong Piano Roll","nốt"),("kéo dài nốt piano roll","cạnh"),
("Muốn đánh bass kick và hi-hat bằng MIDI","pad"),("Beat nghe chậm hơn metronome bass lệch nhịp","BPM"),
("Dùng Automation Clip như thế nào?","Create automation clip"),
("Tạo groove R&B bằng hi-hat","velocity"),("Vocal V-Pop của tôi có bị chìm không?","backing"),
("808 có che kick không?","stem"),("Tôi nên sửa gì trước?","")])
@pytest.mark.parametrize("audio",[True,False])
def test_intent(text,fragment,audio,tmp_path):
    r=coach(Question(question=text),wav() if audio else b"",root=tmp_path)
    assert fragment.lower() in r.model_dump_json().lower()
    if fragment and "808" not in text:
        assert not r.clips
    if not fragment:
        assert r.observations if audio else r.missing_inputs
