import io
import numpy as np
import pytest
import soundfile as sf
from api.analyzer import measure
from api.coaching import coach, Question
from coach.audio import analyze

@pytest.mark.parametrize("sr,f,g", [(48000, 6000, 440), (48000, 12000, 0), (44100, 5000, 440)])
def test_display_peak(sr, f, g, tmp_path):
    t = np.arange(2 * sr) / sr
    x = 0.4 * np.sin(2*np.pi*f*t) + 0.04 * np.sin(2*np.pi*g*t)
    buf = io.BytesIO()
    sf.write(buf, x, sr, format="WAV", subtype="PCM_24")
    raw = buf.getvalue()
    full = analyze(raw)
    shown = measure(raw, 0, None, False, tmp_path / "test.db", None)
    expected = full.frequencies[np.argmax(full.power)]
    actual = shown.frequencies[np.argmax(shown.db)]
    assert abs(actual - expected) <= full.frequencies[1] - full.frequencies[0]
    assert abs(max(shown.db) - 10*np.log10(max(full.power))) <= 1

@pytest.mark.parametrize("prompt", [
    "Mình chưa muốn tăng lên 100 BPM",
    "Tôi chưa muốn đổi sang Mi thứ",
    "Khoan hãy chuyển sang Mi thứ",
    "Đừng tăng lên 100 BPM",
])
def test_keep_loop(prompt, tmp_path):
    from coach import knowledge as kb
    kb.build(tmp_path)
    opts = dict(daw="FL Studio", guided=True, local=False)
    a = coach(Question(question="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM", **opts), root=tmp_path)
    b = coach(Question(question=prompt, previous=a.topic, symbol=a.symbol,
                       conversation=a.conversation, **opts), root=tmp_path)
    before = a.conversation.composition
    after = b.conversation.composition
    assert (before.key, before.tempo) == ("D", 88)
    assert (after.key, after.tempo) == ("D", 88)

    assert not b.clips
    c = coach(Question(question="Tăng thêm 5 BPM", previous=b.topic,
                       conversation=b.conversation, **opts), root=tmp_path)
    assert c.conversation.composition.tempo == 93
