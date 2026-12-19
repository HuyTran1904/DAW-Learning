from io import BytesIO
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest


@pytest.mark.parametrize("mode", ["Động học và stereo", "Bản đồ thời gian–tần số", "Nhịp và beat grid", "Cao độ đơn âm"])
def test_lab_mode_from_normal_upload(tmp_path, mode):
    entry = tmp_path / "app.py"
    copyfile(Path(__file__).resolve().parents[1] / "app.py", entry)
    buf = BytesIO()
    sf.write(buf,.25*np.sin(2*np.pi*440*np.arange(64000)/16000),16000,format="FLAC")
    with patch("streamlit.file_uploader", return_value=buf):
        app = AppTest.from_file(str(entry),default_timeout=30).run()
        app.button(key="studio-page-Audio Analyzer").click().run(timeout=30)
        next(x for x in app.selectbox if x.label=="Chọn phép đo").set_value(mode).run()
        if mode == "Cao độ đơn âm":
            next(w for w in app.text_area if "Giai điệu tham chiếu" in w.label).set_value("start_s,end_s,midi\n0,1,69").run()
            assert app.dataframe[-1].value["within_50_cents_pct"][0] == 100
        if mode == "Bản đồ thời gian–tần số":
            app.checkbox[0].check().run()
        assert not app.exception and not app.error
