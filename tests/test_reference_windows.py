import base64
import csv
import json
from io import BytesIO, StringIO
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.ab_player import loop_html, wav_loop_html
from coach.abx_ui import player_key
from coach.audio import analyze, excerpt
from coach.reference import matching_gains
from coach.reference_windows import compare_windows, ranked, window_csv


def passage(notes: list[int], rate: int = 16000, stereo: bool = False) -> bytes:
    t = np.arange(rate)/rate
    data = np.concatenate([.25*np.sin(2*np.pi*f*t) for f in notes])
    if stereo:
        data = np.column_stack([data, -data])
    buf = BytesIO()
    sf.write(buf, data, rate, format="WAV", subtype="FLOAT")
    return buf.getvalue()


def test_cues_remeasure_and_preserve_source():
    raw = analyze(passage([0, 100, 1000]))
    cut = excerpt(raw, 1, 1)
    target = analyze(passage([100]))
    assert np.shares_memory(cut.samples, raw.samples)
    assert cut.lufs == pytest.approx(target.lufs)
    assert cut.bands == target.bands and cut.peak_location == target.peak_location
    assert matching_gains(cut, target) == (0, 0)
    assert len(raw.samples) == 48000
    for start, length in [(-1, 1), (0, .49), (2.1, 1), (float("nan"), 1)]:
        with pytest.raises(ValueError):
            excerpt(raw, start, length)


def test_offset_different_rates_and_export():
    a = excerpt(analyze(passage([0, 1000, 100, 1000])), 1, 3)
    b = excerpt(analyze(passage([0, 0, 1000, 1000, 1000], 48000)), 2, 3)
    windows = compare_windows(a, b, (-6, 0), 1)
    assert ranked(windows, "bass")[0].start == 1
    assert windows[1].difference("bass") == pytest.approx(100)
    assert windows[0].difference("rms") == pytest.approx(-6, abs=.001)
    assert windows[0].a.crest == pytest.approx(3.0103, abs=.001)
    assert not ranked(windows, "side")
    data = window_csv(windows, (1, 2), (-6, 0), 8000)
    rows = list(csv.DictReader(StringIO(data.decode("utf-8-sig"))))
    assert [float(rows[1][k]) for k in ("A_start_s", "A_end_s", "B_start_s", "B_end_s")] == [2, 3, 3, 4]
    assert "kick" in rows[1]["Kiểm tra"] and rows[1]["Giới hạn"]


def test_silence_stereo_and_partial_tail():
    a = analyze(passage([0, 100, 100], stereo=True))
    b = excerpt(analyze(passage([100]*3, stereo=True)), 0, 2.6)
    windows = compare_windows(a, b, (0, 0), 1)
    assert windows[-1].end == 2.6
    assert windows[0].difference("rms") is None
    assert windows[1].a.side == pytest.approx(100)
    assert len(ranked(windows, "rms")) == 2
    assert not ranked(compare_windows(a, b, (-70, 0), .5), "rms")
    assert len(compare_windows(a, excerpt(b, 0, 2.4), (0, 0), 1)) == 2
    with pytest.raises(ValueError):
        compare_windows(a, b, (0, 0), 0)


def test_reference_ui_regions_cues_and_recovery():
    app = AppTest.from_string("from coach.reference_ui import reference_page\nreference_page()")
    first, second = passage([0, 100, 1000]), passage([0, 0, 1000, 1000])

    def run() -> None:
        with patch("streamlit.file_uploader", side_effect=[BytesIO(first), BytesIO(second)]):
            app.run(timeout=10)
        assert not app.exception

    run()
    app.radio[0].set_value("Chọn hai đoạn cùng độ dài")
    run()
    app.number_input[0].set_value(1.)
    app.number_input[1].set_value(2.)
    run()
    assert app.warning and not app.get("audio")
    app.number_input[2].set_value(2.)
    run()
    app.checkbox[0].uncheck()
    app.checkbox[1].check()
    run()
    assert len(app.get("audio")) == 2 and app.get("download_button")
    app.selectbox[0].set_value("bass")
    app.selectbox[1].set_value(1.)
    run()
    assert "A 1.000 s · B 2.000 s" in app.selectbox[2].options[0]
    assert "100.00 điểm %" in app.selectbox[2].options[0]
    app.checkbox[2].check()
    run()
    assert any("Kết quả chỉ áp dụng" in c.value for c in app.caption)
    app.selectbox[0].set_value("side")
    run()
    assert app.info and len(app.selectbox) == 2


def test_abx_shares_cued_audio_without_exposing_file_names():
    a, b = analyze(passage([100, 440])), analyze(passage([100, 880]))
    normal = loop_html(a, b, 1., (-2., 0.), 1.5)
    blind = loop_html(a, b, 1., (-2., 0.), 1.5, abx_offsets=(3., 7.))
    assert "guess-a" not in normal and "guess-a" in blind
    assert "const metadata = [4.0, 8.0, 0.5, -2.0, 0.0]" in blind
    def clips(html: str) -> list[np.ndarray]:
        encoded = json.loads(html.split("const clips = ")[1].split(";")[0])
        return [analyze(base64.b64decode(clip)).samples for clip in encoded]
    np.testing.assert_array_equal(clips(blind), clips(normal))
    assert "ABX_SETUP" not in blind and "ABX_METADATA" not in blind
    with pytest.raises(ValueError):
        wav_loop_html(b"", b"", stem_mix=True, abx_metadata=[0., 0., 1., 0., 0.])


def test_player_key_tracks_decoded_passage_and_listening_mode():
    a, b = analyze(passage([100, 440])), analyze(passage([100, 880]))
    cue = (1., 1., .5, 0., 0.)
    key = player_key(a, b, 1., 1.5, "rms", False, cue)
    assert key == player_key(analyze(passage([80, 440])), b, 1., 1.5, "rms", False, cue)
    assert key != player_key(b, a, 1., 1.5, "rms", False, cue)
    assert key != player_key(a, b, 1., 1.5, "rms", True, cue)
    assert key != player_key(a, b, 1., 1.5, "bass", False, cue)
