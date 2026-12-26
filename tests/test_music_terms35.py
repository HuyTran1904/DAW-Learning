from pathlib import Path
import pytest
from coach import knowledge as kb


@pytest.mark.parametrize("query,section",[
    ("nhấn trễ kiểu laid back với bass điện","behind the beat"),
    ("đàn dây nốt son nằm dưới khi đảo hợp âm ba","Inverted Triads"),
    ("tại sao harmonic minor dùng âm dẫn?","Minor Scales"),
    ("cách chọn mix bus cho hiệu ứng gửi trong FL","Routing"),
    ("tập nghe scalar motion của passing tone","Passing Tones"),
    ("độ lớn theo tiêu chuẩn phát sóng ITU-R","Recommendation BS.1770"),
    ("cho tôi ví dụ về secondary subdivision trong compound meter","Meter"),
    ("cách phân biệt quãng nghịch tritone","Augmented and Diminished"),
    ("Cách ký âm slash chord trên lead sheet","Lead-Sheet"),
    ("stereo panner dùng trong web audio","StereoPannerNode"),
    ("trích nhịp bằng beat tracking của librosa","beat_track"),
    ("view phổ bằng Web Audio analyser node","AnalyserNode"),
])
def test_terms(query: str, section: str, tmp_path: Path) -> None:
    _,rows=kb.search(query,tmp_path)
    assert rows and section.casefold() in rows[0]["section"].casefold()
