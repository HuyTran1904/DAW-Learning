"""Open development cases. Never count these as unseen queries."""
import csv
from pathlib import Path
import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb
from coach.intent import fold, parse


@pytest.mark.parametrize("name,count",[("paraphrases",106),("workflows",60),("beginner",55),("contrast",45),("basics",12),("import",12),("audacity",12),("arrange",18),("genre",20),("fab",32),("listening",40),("microphone",6),("session",50),("live",24),("relations",56),("counterpoint",42),("vocal",14),("aural",20),("hearing",22),("miditools",24),("midiactions",12),("harmony",30),("harmonytasks",16),("mastering",8),("directions",24),("wording",36),("phraselength",34),("contextwords",32),("recalled",25),("openstudio",50),("harmoniclistening",40),("composition",60),("studiolistening",57),("beginnermusic",60),("productionpractice",48),("hearform",51),("studiorequests",57)])
def test_retrieval_and_answer_agree_on_paraphrases(tmp_path: Path, name: str, count: int) -> None:
    bank = Path(__file__).with_name(f"teaching_{name}35.tsv")
    rows = list(csv.DictReader(bank.read_text("utf8").splitlines(), delimiter="\t"))
    assert len({fold(row["goal"]) for row in rows}) == len(rows) == count
    errors = []
    for row in rows:
        question = row["goal"]
        hits = kb.search(question, tmp_path)[1]
        result = coach(Question(question=question), root=tmp_path)
        expected = row["source"]
        if (not hits or hits[0]["id"] != expected or not result.sources
                or result.sources[0].id != expected + ":" + hits[0]["section"]):
            errors.append((question,expected,[hit["id"] for hit in hits],result.topic))
    assert not errors, errors


@pytest.mark.parametrize("question",["Chấm điểm nốt đen của em", "Chấm đoạn bass này /10", "Chấm nốt này cho em 8/10"])
def test_rating_is_not_a_written_dot(tmp_path: Path,question: str) -> None:
    result = coach(Question(question=question), root=tmp_path)
    assert result.scope == "missing" and not result.observations


@pytest.mark.parametrize("question",[
    "Đèn MIDI đã sáng mà phím vẫn im",
    "Vì sao tín hiệu MIDI không xuất hiện ở cổng Input?",
    "Một tiếng click xuất hiện trên file WAV",
    "Đỉnh phổ nào xuất hiện ổn định qua nhiều khung?",
    "Trong stereo thì Mid chứa những thành phần nào?",
    "Kiểm tra mức từng track WAV trong Mixer",
    "Nghe đuôi reverb trên từng insert Mixer của tệp wav",
    "Import file .mid vào Piano roll",
    "Lưu preset để tách Mid và Side trong Mixer",
])
def test_no_false_file_export(question: str,tmp_path: Path) -> None:
    results=kb.search(question,tmp_path)[1]
    assert not {s["id"] for s in results} & {"fl-midi-export","fl-export","fl-render"}


@pytest.mark.parametrize("instrument", ["snare", "clap", "phách", "backbeat"])
def test_backbeat_is_not_an_audio_range(instrument: str) -> None:
    pattern = f"Ở nhịp {instrument} 2 và 4"
    intent = parse(pattern)
    assert not intent.clarify and not intent.time
    assert parse(pattern + " giây").clarify
    assert parse("Ô nhịp 2 và 4").clarify
    assert parse("Kiểm tra snare từ 2 đến 4 giây").time == (2, 4)


@pytest.mark.parametrize("question", [
    "Có cần pedal CC64 để chơi piano không?",
    "Cách tách Mid khỏi Side trong stereo",
    "Đèn bàn phím MIDI có tín hiệu nhưng không nghe nốt",
    "Mở file .mid trong Ableton Live",
    "FL Studio xuất MIDI thành WAV",
])
def test_import_does_not_override_other_tasks(question: str, tmp_path: Path) -> None:
    assert not {"fl-cc-import", "fl-import"} & {r["id"] for r in kb.search(question, tmp_path)[1]}


@pytest.mark.parametrize("text", ["Compressor 4:1", "Tỉ lệ nén 2,5 : 1", "Audacity ratio 12:1"])
def test_compression_ratio_is_not_a_timestamp(text: str) -> None:
    intent = parse(text)
    assert not intent.time and not intent.clarify
    assert parse(text + " tại 0:42").time == (42,)
    assert parse(text + " từ 0:12 đến 1:05").time == (12,65)
    assert parse("Kiểm tra đỉnh tại 4:1").clarify


@pytest.mark.parametrize("host", ["Ableton Live", "FL Studio", "Web Audio"])
def test_do_not_use_audacity_steps_for_other_hosts(tmp_path: Path, host: str) -> None:
    for q in ("Cách dùng Noise Reduction", "Pre-delay của reverb", "Ratio 4:1"):
        hits=kb.search(q+" trong "+host,tmp_path)[1]
        assert not any(r.get("daw")=="Audacity" for r in hits)


@pytest.mark.parametrize("question,unwanted_hint", [
    ("Muốn nghe một nốt khi bấm phím", "latency buffer"),
    ("Giữ khoảng cách giữa các nốt khi dùng Snap vào lưới", "quantize timing"),
    ("Gom nhiều kênh về mono", "bus mixer routing"),
    ("Trong FFT Blackman giảm rò rỉ phổ ra sao?", "hann window"),
    ("Chọn tần số cắt để giảm âm trầm", "lowpass filter"),
    ("Giữ nguyên hợp âm khi kéo sang ô sau và đánh lại", "dấu nối"),
])
def test_expansion_needs_the_listening_context(question: str, unwanted_hint: str) -> None:
    assert unwanted_hint not in kb.expand_music(question)


def test_unaccented_vocals_do_not_hide_a_separate_hat() -> None:
    assert parse("Loi hat R&B co reverb").source != "fl-velocity"
    assert parse("Velocity hi-hat duoi loi hat R&B").source == "fl-velocity"


def test_live_cues_without_accents_and_explicit_platforms(tmp_path: Path) -> None:
    bank = Path(__file__).with_name("teaching_live35.tsv")
    cases = list(csv.DictReader(bank.read_text("utf8").splitlines(), delimiter="\t"))
    for case in cases:
        question = fold(case["goal"])
        answer = coach(Question(question=question), root=tmp_path)
        assert answer.sources and answer.sources[0].id.startswith(case["source"] + ":")
        assert answer.verify and answer.practice and answer.limitations and not answer.observations
    for host in ("FL Studio", "Audacity"):
        for term in ("Extract Groove", "Legato Mode", "Clip Quantization", "Recombine Mirror",
                     "Follow Actions", "Connect Density", "Groove Velocity", "Pattern toggles"):
            answers = kb.search(f"Cách dùng {term} trong {host}", tmp_path)[1]
            assert not any(row["id"].startswith("live-") for row in answers)


def test_chord_and_melodic_context_survives_accent_folding(tmp_path: Path) -> None:
    for row in csv.DictReader(Path(__file__).with_name("teaching_relations35.tsv").read_text("utf8").splitlines(),
                              delimiter="\t"):
        answer = coach(Question(question=fold(row["goal"])), root=tmp_path)
        assert answer.sources and answer.sources[0].id.startswith(row["source"] + ":"), row["goal"]


def test_distinct_musical_roles_do_not_share_ambiguous_words() -> None:
    from coach.task_concepts import facets
    from coach.chord_search import chord_topics

    assert "Inverted Triads" in chord_topics("Re Fa La, de Fa o duoi la dao may?")
    assert "Inverted Triads" not in chord_topics("Đô Rê Mi là đảo mấy?")
    assert "Inverted Triads" not in chord_topics("Đảo một quãng ba trưởng trên Đô")
    assert "Learning Music · Make basslines" not in facets("Bass đứng yên trong khi hòa âm đổi")
    assert "Learning Music · Make basslines" in facets("Bass đi cùng trống và hòa âm")
    assert "Anticipation" in facets("Nốt đón xuất hiện trước hợp âm mới")
    assert "Anticipation" not in facets("Nhiều hợp âm mỗi ô làm nhịp dồn hơn")
    assert "How to Write Jazz Chords" in facets("Cách viết hợp âm chín trong jazz")
    assert "Jazz Chord Voicings" not in facets("Muốn viết hợp âm bảy từ ba nốt thì sao?")


def test_counterpoint_and_form_without_accents(tmp_path: Path) -> None:
    rows = Path(__file__).with_name("teaching_counterpoint35.tsv").read_text("utf8")
    for case in csv.DictReader(rows.splitlines(), delimiter="\t"):
        question = fold(case["goal"])
        reply = coach(Question(question=question), root=tmp_path)
        assert reply.sources and reply.sources[0].id.startswith(case["source"] + ":"), question
        assert reply.practice and reply.verify and reply.limitations and not reply.observations


@pytest.mark.parametrize("name,host", [
    ("Fruity Limiter", "FL Studio"), ("Fruity Balance", "FL Studio"),
    ("Fruity Parametric EQ 2", "FL Studio"), ("Limiter trong Audacity", "Audacity"),
])
def test_explicit_product_context_is_kept(name: str, host: str) -> None:
    assert kb.platforms(kb.phrases(name)) == {host}


@pytest.mark.parametrize("question", [
    "Tính 3+3+2", "3+3+2 bằng bao nhiêu?", "3 3 2", "Mở file 3.3.2.py",
])
def test_bare_numbers_do_not_trigger_a_drum_lesson(tmp_path: Path, question: str) -> None:
    reply = coach(Question(question=question), root=tmp_path)
    assert not reply.clips and not reply.sources


@pytest.mark.parametrize("ratio,chapter", [("1:1", "voices"), ("2:1", "weak"), ("4:1", "four")])
def test_species_ratios_are_not_timecodes(tmp_path: Path, ratio: str, chapter: str) -> None:
    question = f"Đối âm {ratio} là gì?"
    reply = coach(Question(question=question), root=tmp_path)
    assert reply.sources and reply.sources[0].id.startswith(f"omt-{chapter}:")
    assert parse(f"Nghe đối âm {ratio} tại 2:01").time == (121,)
    assert parse("Nghe ở 2:1").clarify
    assert parse("Nghe đối âm tại 2:1").clarify


@pytest.mark.parametrize("prompt,source", [
    ("Khi thu vocal nhỏ trong tai nghe thì làm sao?", "sos-cue"),
    ("Giọng hát nhỏ trong tai nghe khi thu thì sửa ở đâu?", "sos-cue"),
    ("Vocal nhỏ trong bản phối", "pop-bvs"),
    ("Vocal chìm sau bass thì sao?", "pop-bvs"),
    ("Thu xong có phải cắt nhỏ từng câu khi vocal comping không?", "sos-comp"),
    ("Mất phụ âm sau khi cắt ghép giọng", "sos-consonant"),
])
def test_monitor_level_and_editing_do_not_replace_mix_advice(tmp_path: Path, prompt: str, source: str) -> None:
    result = coach(Question(question=prompt), root=tmp_path)
    assert result.topic == "ref-" + source
    assert not result.observations and not result.clips


def test_no_topic_from_homographs_or_software_name(tmp_path: Path) -> None:
    for text in ("Sóng sin là gì?", "Song sin la gi?", "Sóng vuông là gì?"):
        assert "pop-form" not in {r["id"] for r in kb.search(text, tmp_path)[1]}
    assert kb.search("How does song form work?", tmp_path)[1][0]["id"] == "pop-form"
    assert not kb.search("Audacity có bán đàn guitar không?", tmp_path)[1]


def test_named_web_audio_nodes_keep_the_correct_tool(tmp_path: Path) -> None:
    nodes = {kb.fold(r["title"]) for r in kb.catalog() if r["id"].startswith("web-")}
    for node in nodes:
        assert kb.platforms({node}) == {"Web Audio"}
    assert not kb.platforms({"node"})
    q = "So sánh màu tiếng sine và square khi nghe OscillatorNode"
    results = kb.search(q, tmp_path)[1]
    assert results and results[0]["id"] == "web-wave"
    assert not any(row["id"].startswith("aud-") for row in results)


@pytest.mark.parametrize("text", [
    "Kéo các nốt cho liền tiếng đến nốt tiếp theo trong FL Studio",
    "Dùng Quantize ở Piano roll FL Studio",
    "Trong Reaper tôi muốn Strum Low và Strum High",
    "Mình muốn xem biểu diễn live ở sân khấu",
    "Vẽ đường cho giai điệu trong Logic Pro",
])
def test_no_implicit_live_tool_for_another_application(tmp_path: Path, text: str) -> None:
    assert all(not r["id"].startswith("live-midi-") for r in kb.search(text, tmp_path)[1])


@pytest.mark.parametrize("usage, lesson", [("qua", "pivot"), ("không qua", "direct")])
def test_modulation_respects_requested_transition(tmp_path: Path, usage: str, lesson: str) -> None:
    q = f"Chuyển giọng {usage} hợp âm chung như thế nào?"
    assert kb.search(q, tmp_path)[1][0]["id"] == "mtlab-" + lesson


def test_son_clave_direction_preserves_separate_time_selection(tmp_path: Path) -> None:
    for q in ("The 3–2 Son Clave", "Gõ son clave 2-3", "Son clave 3–2, gõ thế nào?"):
        assert kb.search(q, tmp_path)[1][0]["id"] == "mtlab-clave"
    assert parse("son clave 2-3, nghe ở 0:10").time == (10.,)
    assert parse("son clave 3–2 giây").kind == "clarify"
    assert parse("son clave 2-3.5 giây").time == (2., 3.5)


@pytest.mark.parametrize("text", ["Nốt C6 ở quãng tám nào?", "A7 B5", "G7 ở giây 9", "file C13.wav"])
def test_no_alteration_in_octave_or_file_name(text: str) -> None:
    from coach.chord_search import chord_topics
    assert not chord_topics(text) & {"Altered Dominant Seventh Chords", "Chord Symbol Specifics"}


@pytest.mark.parametrize("question", [
    "Trong FL Studio xuất WAV từng kênh Mixer ở đâu?",
    "Xuất WAV cả bài trong FL Studio",
    "Chọn Export Range cho dự án Ableton Live",
    "Trong Cubase mở Find Clipping ở đâu?",
])
def test_audacity_delivery_steps_do_not_override_another_daw(tmp_path: Path, question: str) -> None:
    hits = kb.search(question, tmp_path)[1]
    assert not any(r["id"].startswith("aud-master-") for r in hits)
    if "FL Studio" in question:
        assert hits and hits[0]["id"] in {"fl-render", "fl-export"}


@pytest.mark.parametrize("text, suffix", [
    ("Xuất WAV theo nhãn trong Audacity", "album"),
    ("Xuất WAV toàn dự án trong Audacity", "range"),
    ("Trong Audacity chia file WAV theo từng nhãn của album", "album"),
    ("Master nhạc trong Audacity cần làm sao để thấy đỉnh cắt thành chuỗi?", "clipped"),
    ("Gửi bản master trong Audacity kèm tên nghệ sĩ và tên bài hát", "tags"),
])
def test_master_delivery_specific_intent(tmp_path: Path, text: str, suffix: str) -> None:
    result = coach(Question(question=text), root=tmp_path)
    assert result.topic == "ref-aud-master-" + suffix
    assert not result.observations and not result.clips


@pytest.mark.parametrize("q", [
    "Tách bản thu của mỗi dự án ở giây 10",
    "Đo peak bản thu của từng dự án ở giây 2",
    "Kiểm tra giúp bản thu của tôi",
    "Kiểm tra giúp bản thu của mỗi dự án",
    "Tách bản thu của mỗi dự án trong Cubase",
    "Phách thứ hai và thứ tư của file này nghe sao?",
])
def test_project_and_beat_navigation_does_not_override_measurement_or_daw(tmp_path: Path, q: str) -> None:
    result = coach(Question(question=q), root=tmp_path)
    assert not result.observations and not result.clips
    assert not any(s.id.startswith(("fl-project-data:", "lm-backbeats:")) for s in result.sources)


def test_melody_time_shift_is_not_pitch_transposition(tmp_path: Path) -> None:
    for q in ("Dịch cả giai điệu lên hai bán cung", "Dịch cả câu nhạc lên cao hơn"):
        assert not any(r["id"] == "lm-ride-variations" for r in kb.search(q, tmp_path)[1])
