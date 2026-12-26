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


@pytest.mark.parametrize(("genre", "query", "lesson"), [
    ("Jersey Club", "Đặt kick theo nhóm 3 3 2", "jersey"),
    ("Tech House", "Viết bass có nốt lướt như thế nào", "techhouse"),
    ("Techno", "Làm sao viết bass chạy đều", "techno"),
    ("Lo-fi Hip Hop", "Cho hi hat lơi ra một chút", "lofi"),
    ("Drill", "Snare vào phách nào", "drill"),
    ("Trap", "Cho hi hat chia ba", "atl-trio"),
    ("R&B", "Hát với chỉ năm nốt", "rnb-five"),
    ("K-pop", "Lặp giật tiếng lead", "kpop-cut"),
    ("DnB", "Tạo chuyển động cho bass", "dnb"),
    ("Pop", "Muốn viết topline", "pop-top"),
    ("Reggaeton", "Cách viết bass", "dem"),
    ("Dubstep", "Cắt ghép câu bass", "dub"),
    ("Future beats", "Tạo texture từ âm nền", "future-air"),
    ("Jungle", "Kick và snare đan nhau ra sao", "jungle"),
    ("Melodic Trap", "Đảo hợp âm sao cho mượt", "trap-keys"),
])
def test_style_field_supplies_only_missing_genre(
    library: Path, genre: str, query: str, lesson: str,
) -> None:
    answer = coach(Question(question=query, daw="FL Studio", genre=genre), root=library)
    assert answer.topic == "ref-fl-style-" + lesson
    assert answer.sources[0].id.startswith("fl-style-" + lesson + ":")
    assert not answer.observations and answer.limitations


@pytest.mark.parametrize(("genre", "query"), [
    ("Techno", "Cách viết bass reggaeton"),
    ("Techno", "Bass trong nhạc jazz chơi thế nào?"),
    ("Drill", "Cách xuất WAV từng track Mixer"),
    ("Techno", "EQ bass giảm dải nào?"),
    ("K-pop", "Đọc hợp âm Đô trưởng"),
    ("Techno bass", "Cách viết bass"),
    ("Tech House", "Kick với bass che nhau làm sao?"),
    ("Jungle", "Chọn nốt trong hợp âm thế nào?"),
    ("Techno", "Cách viết bass trong Ableton Live"),
])
def test_style_never_invents_a_task_or_replaces_explicit_context(
    library: Path, genre: str, query: str,
) -> None:
    plain = coach(Question(question=query, daw="FL Studio"), root=library)
    tagged = coach(Question(question=query, daw="FL Studio", genre=genre), root=library)
    assert tagged.topic == plain.topic


@pytest.mark.parametrize("text", [
    "Hat RnB voi nam not", "Hat R&B voi 5 not", "Em muon hat RnB theo ngu cung",
])
def test_unaccented_singing_with_pitch_material_is_not_a_hat(
    library: Path, text: str,
) -> None:
    answer = coach(Question(question=text, daw="FL Studio"), root=library)
    assert answer.topic == "ref-fl-style-rnb-five"


@pytest.mark.parametrize("text", [
    "Hi hat RnB với 5 nốt", "Hat RnB thay velocity cua nam not", "Hat RnB cho chay deu",
])
def test_explicit_drum_cues_survive_pitch_words(library: Path, text: str) -> None:
    answer = coach(Question(question=text, daw="FL Studio"), root=library)
    assert answer.topic == "hat"
