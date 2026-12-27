import json
from urllib.parse import quote
import pytest
from test_review130 import http,flags,ask
from tools.live14 import tones


def test_measurement_does_not_become_generic_advice(tmp_path,http,flags):
    tones(tmp_path)
    a,b=[(tmp_path/f"{slot}.wav").read_bytes() for slot in "AB"]
    q=dict(question="Đo đỉnh phổ chi tiết",guided=True,daw="FL Studio",aligned=True)
    r=http.post(f"/api/v1/mix-coach?size={len(a)}",content=a+b,
                headers={"x-question":quote(json.dumps(q))})
    assert r.status_code==200
    data=r.json()
    assert [(m["id"],m["unit"],round(m["value"])) for m in data["observations"]]==[
        ("A.peakHz1","Hz",440),("B.peakHz1","Hz",440)]
    assert data["limitations"] and data["verify"]


def test_explicit_missing_audio(http,flags):
    a=ask(http,"Chưa có WAV, đo chính xác RMS được không?")
    assert a["scope"]=="missing" and not a["observations"] and not a["sources"]
