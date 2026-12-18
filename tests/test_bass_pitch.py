from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze, Report


def tone(hz: float, slope: float = 0.) -> Report:
    t = np.arange(16000)/16000
    audio = BytesIO()
    sf.write(audio, .25*np.sin(2*np.pi*(hz*t + slope*t*t/2)), 16000, format="WAV")
    return analyze(audio.getvalue())


def test_bass_reference_is_independent_of_estimate() -> None:
    from coach.bass_pitch import compare_sustain

    stem = tone(55.)
    result = compare_sustain(stem, .2, 33)
    assert result.hz == pytest.approx(55., abs=.1)
    assert result.cents == pytest.approx(0, abs=3)
    assert compare_sustain(stem, .2, 34).cents == pytest.approx(-100, abs=3)
    for raw in (result.original, result.reference):
        data, rate = sf.read(BytesIO(raw))
        assert len(data) == rate//2
    for invalid in (tone(0.), tone(40., 50.), tone(440.)):
        with pytest.raises(ValueError):
            compare_sustain(invalid, .2, 33)
    with pytest.raises(ValueError):
        compare_sustain(stem, .7, 33)


def test_direct_route_and_stem_panel(isolated_app: str) -> None:
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(isolated_app, default_timeout=20).run()
    app.radio(key="page").set_value("Gia sư sản xuất nhạc").run()
    app.text_input(key="goal-question").set_value("Sao 808 nghe sai tông?").run()
    next(b for b in app.button if b.label == "Kiểm tông với stem 808").click().run()
    assert app.selectbox(key="grading_skill").value == "lowend" and not app.exception

    panel = AppTest.from_string("""
from coach.grading import Exercise
from coach.grading_ui import bass_panel
from tests.test_bass_pitch import tone
bass_panel(Exercise('lowend', ['Trap'], 'Tune', 'Mix', aligned=True, stems={'808':tone(55.)}), {'808':'demo'})
""").run()
    assert panel.info and not panel.get("iframe")
    panel.number_input[1].set_value(33).run()
    assert not panel.exception and panel.get("iframe")
    assert any("55.00 Hz" in m.value for m in panel.markdown)
    panel.number_input[0].set_value(.8).run()
    assert not panel.get("iframe") and panel.info
