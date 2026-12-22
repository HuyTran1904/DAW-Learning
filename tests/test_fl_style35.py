from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_style")


@pytest.mark.parametrize(("sid", "prompts"), [
    ("fl-style-rnb-five", ["Dùng ngũ cung cho giai điệu R&B sao cho hay", "Hát RnB với năm nốt"]),
    ("fl-style-atl-trio", ["Trap Atlanta kiểu hat bộ ba làm sao", "Hi hat chia ba trong trap"]),
    ("fl-style-trap-keys", ["Đảo thế hợp âm cho trap", "Vòng chord trap bị nhảy xa"]),
    ("fl-style-pop-top", ["Làm sao viết topline pop", "Giai điệu hát trên beat pop"]),
    ("fl-style-kpop-cut", ["Cắt tiếng lead K-pop ra sao", "Stutter cho lead Kpop"]),
    ("fl-style-future-air", ["Tạo texture cho future beats", "Thêm lớp nền cho future beats"]),
    ("fl-style-jersey", ["Jersey club đặt trống thế nào", "Kick Jersey 3 3 2"]),
    ("fl-style-lofi", ["Cho hi hat lo fi lơi ra một chút", "Nhịp trống lo-fi hip hop đừng quá đều"]),
    ("fl-style-jungle", ["Kick với snare trong jungle", "Cách làm break trống jungle"]),
    ("fl-style-drill", ["Đặt snare trong drill", "Clap drill vào phách mấy"]),
    ("fl-style-dnb", ["Bass DnB làm sao cho chuyển động", "Lọc tiếng bass trong drum and bass"]),
    ("fl-style-dem", ["Viết bass reggaeton", "Bass cumbia cho reggaeton"]),
    ("fl-style-techhouse", ["Bass cho tech house có nốt lướt", "Làm techhouse bass"]),
    ("fl-style-techno", ["Viết bass cho techno", "Tiếng pluck techno chạy đều thế nào"]),
    ("fl-style-dub", ["Đảo câu bass dubstep", "Cắt ghép bass trong dubstep"]),
])
def test_style_creative_option_and_source(library: Path, sid: str, prompts: list[str]) -> None:
    row = next(r for r in kb.catalog() if r["id"] == sid)
    assert row["evidence"] == "creative-option" and row["publisher"] == "Splice"
    assert not row["rights"]["embed"] and not row["rights"]["training"]
    for text in [*prompts, row["exercise"]["question"], row["objective"]]:
        answer = coach(Question(question=text, daw="FL Studio"), root=library)
        assert answer.topic == "ref-" + sid, (text, answer.topic)
        assert answer.sources[0].id == sid + ":" + row["section"]
        assert answer.sources[0].url.startswith(row["url"] + "#:~:text=")
        assert answer.limitations and answer.practice and answer.verify
        assert not answer.observations and not answer.clips
