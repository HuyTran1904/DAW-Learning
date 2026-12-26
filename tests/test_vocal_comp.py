import csv
from io import BytesIO, StringIO
import json
from zipfile import ZipFile

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from coach.vocal_comp import Cut, Plan, demo, jump, load, package, preview, quiet_point, render, restore, wav


def constant(value: float, rate: int = 16000, channels: int = 1) -> bytes:
    return wav(np.full((rate, channels), value, dtype=float), rate)


@pytest.mark.parametrize("rate", (8000, 22050, 44100, 48000, 96000))
@pytest.mark.parametrize("first", ("A", "B"))
def test_linear_fades_and_timeline(rate: int, first: str) -> None:
    session = load(constant(.5, rate), constant(-.5, rate))
    plan = Plan(first, (Cut(123, 11), Cut(400, 0), Cut(502, 100), Cut(940, 23)))
    comp = render(session, plan)
    raw = render(session, plan, hard=True)
    assert comp.shape == raw.shape == (rate, 1)
    value = .5 if first == "A" else -.5
    previous = 0
    for cut in plan.cuts:
        center = session.frame(cut.ms)
        left, right = cut.bounds(session)
        assert np.all(comp[previous:left] == value)
        assert np.all(raw[previous:center] == value)
        assert jump(raw, center) == 1
        if cut.fade_ms:
            np.testing.assert_allclose(comp[left:right, 0], np.linspace(value, -value, right-left), atol=1e-14)
            assert jump(comp, center) == pytest.approx(1/(right-left-1))
        else:
            assert jump(comp, center) == 1
        value, previous = -value, right
    assert np.all(comp[previous:] == value)
    np.testing.assert_array_equal(session.a, np.full_like(comp, .5))


def test_stereo_export_and_reopen() -> None:
    rate = 44100
    x = np.tile([.5, -.25], (rate, 1))
    buf = BytesIO()
    sf.write(buf, x, rate, format="FLAC")
    a, b = buf.getvalue(), wav(-x, rate)
    session = load(a, b, constant(.9, rate))
    plan = Plan("B", (Cut(221, 37), Cut(803, 0)))
    result = package(session, plan)
    assert package(session, plan) == result
    with ZipFile(BytesIO(result)) as z:
        assert set(z.namelist()) == {"Comp.wav", "markers.csv", "comp.json", "Huong-dan.txt"}
        assert restore(load(a, b), z.read("comp.json")) == plan
        with pytest.raises(ValueError, match="sai thứ tự"):
            restore(load(b, a), z.read("comp.json"))
        rows = list(csv.DictReader(StringIO(z.read("markers.csv").decode("utf-8-sig"))))
        assert rows[0]["from_take"] == "B" and int(rows[0]["center_frame"]) == round(.221*rate)
        assert rows[1]["to_take"] == "B" and float(rows[1]["comp_jump"]) == 1
        with sf.SoundFile(BytesIO(z.read("Comp.wav"))) as f:
            assert f.samplerate == rate and f.channels == 2 and f.subtype == "PCM_24"
            np.testing.assert_allclose(f.read(), render(session, plan), atol=2**-23)


def test_preview_backing_common_gain_and_crop() -> None:
    rate = 16000
    session = load(constant(.75), constant(-.25), constant(.5, channels=2))
    plan = Plan("A", (Cut(500, 20),))
    start, a, b = preview(session, plan, 0, "takes", 0)
    assert start == 0
    x, y = [sf.read(BytesIO(item))[0] for item in (a, b)]
    assert x.shape == y.shape == (rate, 2)
    assert x[500, 1] == pytest.approx(.94, abs=.00004)
    assert y[500, 1] == pytest.approx(.94*.25/1.25, abs=.00004)
    assert not x[0].any() and not x[-1].any()
    demo_session = load(*demo())
    start, a, b = preview(demo_session, Plan("B", (Cut(4450, 0),)), 0, "fade")
    assert start == 3.45 and a == b and sf.info(BytesIO(a)).duration == 2


def test_find_shared_quiet_gap_with_constraints() -> None:
    x = np.full(16000, .5)
    y = x.copy()
    x[7000:9000] = 0
    y[8600:9000] = 0
    session = load(wav(x, 16000), wav(y, 16000))
    plan = Plan("A", (Cut(500, 20), Cut(600, 20)))
    ms, before, after = quiet_point(session, plan, 0)
    assert 548 <= ms <= 552 and after == 0 < before
    constrained = Plan("A", (Cut(500, 20), Cut(550, 20)))
    assert quiet_point(session, constrained, 0)[0] < 530


@pytest.mark.parametrize("cuts", [
    (), (Cut(0, 0),), (Cut(1000, 0),), (Cut(990, 30),), (Cut(55, 101),),
    (Cut(True, 0),), (Cut(250, -1),), (Cut(500, 20), Cut(510, 20)),
    (Cut(400, 0), Cut(200, 0)), tuple(Cut(i*100, 5) for i in range(1, 6)),
])
def test_invalid_cuts(cuts: tuple[Cut, ...]) -> None:
    with pytest.raises(ValueError):
        render(load(constant(.5), constant(-.5)), Plan("A", cuts))


def test_source_limits_and_recipe() -> None:
    a, b = constant(.25), constant(-.25)
    for invalid in (a[:-7], b"bad", constant(.5, 44100), constant(.5, channels=2),
                    wav(np.zeros(500), 16000), wav(np.zeros(16001), 16000),
                    wav(np.zeros(16000*16), 16000), wav(np.full(16000, 1.5), 16000, "FLOAT")):
        with pytest.raises(ValueError):
            load(a, invalid)
    with pytest.raises(ValueError):
        load(a, b, constant(.1, 8000))
    session = load(a, b)
    record = json.loads(Plan("A", (Cut(500, 15),)).recipe(session))
    for data in (b"not json", b" "*4097, b"[]", json.dumps(dict(record, first="C")).encode(),
                 json.dumps(dict(record, cuts=[{"ms": 900}])).encode(),
                 json.dumps(dict(record, cuts=[{"ms": 500, "fade_ms": True}])).encode()):
        with pytest.raises(ValueError):
            restore(session, data)


def test_panel_recover_and_change_cut() -> None:
    app = AppTest.from_string("from coach.vocal_comp_ui import vocal_panel\nvocal_panel()", default_timeout=20).run()
    app.checkbox[0].check().run()
    assert not app.exception and app.get("iframe") and app.number_input[1].value == 1460
    assert app.get("audio")[0].proto.url.startswith("data:audio/wav;base64,")
    app.button[1].click().run()
    assert app.number_input[1].value != 1460
    app.checkbox[1].check().run()
    assert app.slider[-1].value == -9
    app.number_input[1].set_value(4460).run()
    assert app.warning and not app.get("iframe")
    app.button[0].click().run()
    assert not app.exception and app.number_input[1].value == 1460 and app.get("iframe")


def test_export_round_trip_compares_pcm24() -> None:
    from coach.vocal_comp import recheck
    session = load(*demo())
    plan = Plan("A", (Cut(1455, 27), Cut(4540, 15)))
    with ZipFile(BytesIO(package(session, plan))) as z:
        check = recheck(session, plan, z.read("Comp.wav"))
    assert check.whole.peak == check.whole.rms == 0
    assert all(c.peak == 0 for c in check.cuts)
    start, a, b = check.clips(session, session.frame(1455))
    assert start == .455 and a == b
    rows = list(csv.DictReader(StringIO(check.csv().decode("utf-8-sig"))))
    assert len(rows) == 3 and all(not r["peak_s"] for r in rows)


def test_recheck_finds_channel_and_retains_original_time() -> None:
    from coach.vocal_comp import recheck
    session = load(constant(0, channels=2), constant(0, channels=2))
    plan = Plan("A", (Cut(50, 12), Cut(950, 12)))
    x = np.zeros((16000, 2))
    x[850, 0], x[8888, 1] = .125, -.5
    check = recheck(session, plan, wav(x, 16000))
    assert (check.whole.channel, check.whole.worst, check.whole.peak) == (1, 8888, .5)
    assert check.whole.rms == pytest.approx(np.sqrt((.125**2+.5**2)/32000))
    assert (check.cuts[0].start, check.cuts[0].stop, check.cuts[0].worst) == (0, 2400, 850)
    assert check.cuts[1].stop == 16000 and check.cuts[1].rms == 0
    _, a, b = check.clips(session, 8888)
    assert a != b
    assert "8888,0.5555,2,0.5" in check.csv().decode()
    with pytest.raises(ValueError):
        recheck(session, plan, constant(0))
    with pytest.raises(ValueError):
        check.clips(session, -1)
