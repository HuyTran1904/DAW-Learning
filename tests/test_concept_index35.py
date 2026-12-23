from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.intent import fold


def test_all_declared_fts_keys_can_be_reached_from_their_label() -> None:
    rows = kb.catalog()
    missing = set()
    for row in rows:
        for name in row.get("concepts", ()):
            if fold(name) not in kb.phrases(name) and fold(name) not in kb.declared_phrases(name, rows):
                missing.add(name)
    assert not missing


def test_catalog_keys_retain_order_and_word_boundaries() -> None:
    rows = kb.catalog()
    for spelling in ("Per-Project Links", "PER–PROJECT LINKS", "per project links", "per‑project links"):
        assert "per-project links" in kb.declared_phrases(spelling, rows)
    for invalid in ("super project links", "per-project linkset", "project per links"):
        assert "per-project links" not in kb.declared_phrases(invalid, rows)
    assert "chuyen du an sang may khac" not in kb.declared_phrases("Chuyển dự án sang phần mềm khác", rows)
    # A longer future label must work without increasing a fixed n-gram cap.
    name = "one two three four five six seven eight nine ten"
    assert kb.declared_phrases(name, [{"concepts": [name]}]) == {name}


def test_literal_match_cannot_bypass_daw_or_revocation(tmp_path: Path) -> None:
    text = "Per-project links trong FL Studio"
    version, rows = kb.search(text, tmp_path)
    assert rows[0]["id"] == "fl-external"
    for other in ("Audacity", "Ableton Live"):
        assert all(r["id"] != "fl-external" for r in kb.search(text.replace("FL Studio", other), tmp_path)[1])
    kb.remove("fl-external", tmp_path)
    assert kb.rollback(tmp_path) == version
    assert not any(r["id"] == "fl-external" for r in kb.search(text, tmp_path)[1])


@pytest.mark.parametrize("query", [
    "Dấu nối hai nốt cùng cao độ trên khuông nhạc khi chép từ Piano roll",
    "Nối hai nốt cùng cao độ qua vạch nhịp trong ký âm từ MIDI",
])
def test_notation_wins_over_piano_roll_context(query: str, tmp_path: Path) -> None:
    assert kb.search(query, tmp_path, daw="FL Studio")[1][0]["id"] == "mt-dotsandties"


def test_intro_does_not_create_a_new_pattern_or_remove_a_real_edit(tmp_path: Path) -> None:
    for prefix in ("Em là người mới", "Em mới học", "Mình mới bắt đầu"):
        for prompt, expected in (
            ("xem kênh nào trong pattern trong FL", "fl-project-picker"),
            ("tạo Pattern mới trong FL", "fl-pattern"),
            ("muốn học vẽ đường cho núm cutoff tự chạy trong FL", "fl-automation"),
            ("muốn học về gán núm MIDI trong FL", "fl-external"),
        ):
            for query in (prefix + ", " + prompt, fold(prefix + ", " + prompt)):
                assert kb.search(query, tmp_path)[1][0]["id"] == expected


def test_chord_extensions_do_not_disable_time_validation() -> None:
    from coach.intent import parse

    assert not parse("Hợp âm 6 và 13 là gì?").clarify
    assert parse("Hợp âm 6 và 13 giây").clarify
    assert parse("Hợp âm 6 và 13, nghe mono tại giây 3 và giây 4").clarify
    assert parse("Hợp âm 6 và 13, nghe mono ở giây 2").time == (2.,)


def test_recalled_excerpt_has_to_be_specific_and_unambiguous() -> None:
    from coach.exercise_match import matching_passage

    snippet = "Giữ một nốt qua nhiều hợp âm"
    row = dict(id="lesson", section="first", objective=snippet, beginner="", exercise={"question": ""})
    assert matching_passage("Giúp em " + snippet + " với ạ", [row]) == ("lesson", "first")
    assert not matching_passage(snippet, [row, dict(row, section="second")])
    assert not matching_passage("Giữ một nốt", [row])
    assert not matching_passage("Không muốn " + snippet, [row])
    assert not matching_passage("Giữ một nốt qua hai hợp âm", [row])
    second = dict(row, section="second", objective="Đổi hợp âm sau mỗi phách")
    assert not matching_passage(snippet + " hay " + second["objective"], [row, second])
    explanation = "Giữ lại nét giai điệu mà không cần vẽ lại từng nốt."
    chapter = dict(row, beginner=explanation)
    assert matching_passage(explanation + " Vì sao?", [chapter]) == ("lesson", "first")
    assert not matching_passage("Không muốn " + explanation, [chapter])
    assert not matching_passage("Giữ C# qua nhiều hợp âm khác nhau", [
        dict(row, objective="Giữ C qua nhiều hợp âm khác nhau"),
    ])


def test_restated_lesson_cannot_authorize_unavailable_instructions(tmp_path: Path) -> None:
    prompt = "Muốn tạo cú dồn ngắn trước phách mạnh thì làm thế nào?"
    assert kb.search(prompt, tmp_path, daw="FL Studio")[1][0]["id"] == "fl-step-roll"
    assert not kb.search(prompt, tmp_path, daw="Audacity")[1]
    assert not kb.search(prompt + " Trong Ableton Live.", tmp_path, daw="FL Studio")[1]
    kb.remove("fl-step-roll", tmp_path)
    assert not kb.search(prompt, tmp_path, daw="FL Studio")[1]


@pytest.mark.parametrize("text", [
    "Trong 3/4 số ở phía dưới nói cho mình điều gì?",
    "Bật Smart Disable trong FL có làm thay đổi dải dưới?",
    "Trộn trống kick với sub trong trap cho bớt tranh dải dưới",
])
def test_lower_range_is_not_a_drum_tail(text: str) -> None:
    from coach.task_concepts import facets

    for query in (text, fold(text)):
        assert "ADSR & Filtering" not in facets(query + " Cho em một ví dụ dễ hiểu.")


@pytest.mark.parametrize(("query", "sid"), [
    ("Trong giọng Rê thứ, tại sao dùng hợp âm A thay cho Am?", "mt-diatonicchordsinminor"),
    ("Trong gam Mi thứ vì sao dùng B thay cho Bm?", "mt-diatonicchordsinminor"),
    ("Hợp âm C khác Cm ở đâu?", "mt-triadsintroduction"),
    ("Hợp âm Dm và D trong La thứ khác nhau nốt nào?", "mt-triadsintroduction"),
    ("Đưa nốt trên xuống một quãng tám thì quãng năm thành quãng mấy?", "mt-inversionofintervals"),
    ("Đếm ra quãng mấy khi nhìn hai nốt?", "mt-intervalsintroduction"),
    ("Muốn xếp những nốt nào để bấm D9?", "mt-howtowritejazzchords"),
    ("Khác nhau giữa Dmaj7 và Dmaj9 là gì?", "mt-jazzchordbasics"),
])
def test_harmonic_role_requires_the_right_key_or_action(tmp_path: Path, query: str, sid: str) -> None:
    assert kb.search(query, tmp_path, daw="FL Studio")[1][0]["id"] == sid


@pytest.mark.parametrize(("query", "expected"), [
    ("chuoi am roi dm roi g roi c", "The Circle of Fifths Progression"),
    ("trong do truong em nghe dm7 sang g7 roi ve c", "Shorter Progressions from the Circle of Fifths"),
    ("cho em xem vong c g am f", "The Best-Seller Progression"),
    ("em muon thu vong g d em c", "The Best-Seller Progression"),
    ("cmaj7 khac cmaj9 o not nao", "Jazz Chord Basics"),
    ("tu do len fa thang va tu do len sol giang goi ten quang giong nhau khong", "Augmented and Diminished Intervals"),
])
def test_lowercase_notation_inside_explicit_music_context(query: str, expected: str) -> None:
    from coach.chord_search import chord_topics
    assert chord_topics(query) == {expected}


@pytest.mark.parametrize("query", [
    "em co the hoc hop am gi a",
    "em muon hoc am thanh tu dau",
    "so sanh a b a trong bai hat",
    "tai sao phan a roi ve b trong bai nay",
])
def test_lowercase_pronouns_and_form_are_not_chords(query: str) -> None:
    from coach.chord_search import chord_topics
    assert not chord_topics(query)

def test_all_task_facets_can_reach_the_fts_section_index() -> None:
    from coach.music_terms import dictionary
    from coach.task_concepts import definitions

    # A valid relationship need not share any literal terms with the source.
    assert not definitions().keys() - dictionary().keys()


@pytest.mark.parametrize("text, source", [
    ("Em muốn đệm từng nốt một trong hợp âm thay vì đánh cùng lúc", "mtlab-broken"),
    ("Em muốn đệm các nốt cùng một lúc thay vì chơi lần lượt từng nốt hợp âm", "mtlab-block"),
    ("Mỗi ô đổi hợp âm mấy lần thì hợp với tempo này?", "mt-harmonicrhythm"),
    ("Giữ nguyên nốt bass suốt mấy lần đổi hợp âm là kỹ thuật gì?", "mt-pedalpoint"),
])
def test_requested_gesture_beats_incidental_chord_context(tmp_path: Path, text: str, source: str) -> None:
    for prompt in (text, fold(text)):
        assert kb.search(prompt, tmp_path, daw="FL Studio")[1][0]["id"] == source

@pytest.mark.parametrize("text,source", [
    ("Một chuỗi đi từ La qua Rê rồi Sol và Đô thì các gốc di chuyển theo quãng mấy?", "mt-circleoffifths"),
    ("Tại sao khoảng từ Mi lên Fa ngắn hơn từ Đô lên Rê trên phím trắng?", "mt-halfstepsandwholesteps"),
    ("Vì sao người đọc khó nhìn ra từng phách khi em nối đuôi các nốt xuyên qua giữa ô nhịp?", "mt-commonrhythmicnotationerrors"),
    ("Em muốn học về bộ ba tiết tấu. Em nên thử thế nào?", "mt-tuplets"),
    ("Bộ ba thứ khác bộ ba trưởng ở đâu?", "mt-triadsintroduction"),
])
def test_notation_is_not_an_edit_in_the_preferred_workstation(tmp_path: Path, text: str, source: str) -> None:
    for question in (text, fold(text)):
        assert kb.search(question, tmp_path, daw="FL Studio")[1][0]["id"] == source

@pytest.mark.parametrize("question,expected", [
    ("Time signature trong FL nằm ở đâu?", "fl-meter"),
    ("Số chỉ nhịp 4/4 trên khuông nhạc trong FL nghĩa là gì?", "mt-timesignature"),
    ("Nối hai nốt cùng cao độ ở FL như thế nào?", "fl-glue"),
    ("Trên khuông dùng gì để nối hai nốt cùng cao độ qua vạch nhịp?", "mt-dotsandties"),
    ("Ba nốt mỗi phách thì đếm ra sao?", "mt-tuplets"),
    ("Bộ ba tiết tấu là gì?", "mt-tuplets"),
    ("Reggae offbeat đánh thế nào?", "lm-get-up-stand-up"),
    ("Thang tám âm đi xen kẽ cung và nửa cung là gì?", "lm-octatonic"),
])
def test_short_requests_keep_editors_distinct_from_theory(tmp_path: Path, question: str, expected: str) -> None:
    for text in (question, fold(question)):
        hits = kb.search(text, tmp_path, daw="FL Studio")[1]
        assert hits and hits[0]["id"] == expected, [hit["id"] for hit in hits]

@pytest.mark.parametrize("question,expected", [
    ("Trong librosa muốn tìm nhịp chứ không lấy từng đầu nốt", "mir-beat"),
    ("Trong librosa cần phát hiện đầu tiếng thay vì lấy phách", "mir-onset"),
    ("Trong librosa muốn lấy mọi đầu nốt, không lấy nhịp", "mir-onset"),
])
def test_onset_and_beat_contrasts(tmp_path: Path, question: str, expected: str) -> None:
    for text in (question, fold(question)):
        assert kb.search(text, tmp_path)[1][0]["id"] == expected

@pytest.mark.parametrize("question,expected", [
    ("dem ten not giong nhau ma sao quang nay duoc goi la tang con kia la giam?", "mt-augmentedanddiminishedintervals"),
    ("Trong giọng thứ, A rồi Dm trong gam thứ tự nhiên là sao?", "mt-diatonicchordsinminor"),
    ("Trong jazz dm toi g roi ve c la vong gi?", "mt-shorterprogressionsfromthecircleoffifths"),
    ("Ky hieu d9 thi bam nhung phim nao?", "mt-howtowritejazzchords"),
    ("Đô thăng và Rê giáng có cùng phím không?", "mt-enharmonicnotes"),
])
def test_spelled_music_in_casual_questions(tmp_path: Path, question: str, expected: str) -> None:
    for text in (question, fold(question)):
        assert kb.search(text, tmp_path, daw="FL Studio")[1][0]["id"] == expected

@pytest.mark.parametrize("question,expected", [
    ("Tôi muốn ứng tác jazz theo gam trên hợp âm", "jazz-scale"),
    ("Trong jazz muốn chọn thang âm dựa vào nốt mở rộng của hợp âm khi solo", "mtlab-scales"),
    ("Trong Web Audio muốn nghe tiếng square khác sine ra sao?", "web-wave"),
    ("Thiết kế tiếng square cho synth trong FL Studio", None),
])
def test_scale_choice_and_instrument_context(tmp_path: Path, question: str, expected: str | None) -> None:
    hits = kb.search(question, tmp_path, daw="FL Studio")[1]
    if expected:
        assert hits and hits[0]["id"] == expected
    else:
        assert all(not hit["id"].startswith("web-") for hit in hits)
