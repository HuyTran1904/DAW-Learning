"""Open regression queries only. No acceptance questions or labels."""
import csv
from pathlib import Path
import unicodedata

import pytest

from coach import knowledge
from coach.intent import parse
from coach.chord_search import chord_topics


def no_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.replace("đ","d").replace("Đ","D"))
                   if not unicodedata.combining(c))


@pytest.mark.parametrize("style", ["unaccented", "request"])
def test_same_topic_in_beginner_requests(tmp_path: Path, style: str) -> None:
    errors = []
    for file in sorted(Path(__file__).parent.glob("teaching_*35.tsv")):
        with file.open(encoding="utf8") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                q = row["goal"]
                variant = (no_accents(q) if style == "unaccented" else
                           f"Em là người mới học sản xuất âm nhạc. {q} Hãy giải thích cụ thể và cho em một ví dụ dễ hiểu.")
                if variant == q:
                    continue
                _, hits = knowledge.search(variant, tmp_path)
                if not hits or hits[0]["id"] != row["source"]:
                    errors.append((q, row["source"], [h["id"] for h in hits[:2]]))
    assert not errors, errors


@pytest.mark.parametrize("prefix", ["Sản xuất beat", "Đề xuất cách", "Xuất phát từ", "Sản xuất âm nhạc"])
def test_non_export_words_keep_the_actual_music_task(prefix: str) -> None:
    assert parse(prefix + " ghi nốt từ bàn phím MIDI").source == "fl-record"
    assert parse(prefix + " xuất WAV từng insert mixer").source == "fl-export"


def test_purpose_of_an_export_is_not_a_suggestion() -> None:
    assert parse("Để xuất WAV từng track Mixer, chọn gì?").source == "fl-export"
    assert parse("Đề xuất cho em cách ghi nốt MIDI").source == "fl-record"


def test_pronoun_and_chord_can_coexist() -> None:
    target = {"The Best-Seller Progression"}
    assert chord_topics("Em muốn thử vòng G D Em C") == target
    assert chord_topics("Em C G D") != target
    assert chord_topics("Em B A B") != target
    assert chord_topics("Em D C D") == {"The i–VII–VI–VII Progression"}


def test_explicit_requests_for_a_simple_example_keep_the_requested_lesson(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    errors = []
    for file in sorted(Path(__file__).parent.glob("teaching_*35.tsv")):
        with file.open(encoding="utf8") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                text = row["goal"] + " Cho em một ví dụ dễ hiểu."
                answer = coach(Question(question=text, previous="ref-aud-compressor"), root=tmp_path)
                if not answer.sources or answer.sources[0].id.split(":")[0] != row["source"]:
                    errors.append((text, row["source"], answer.topic))
    assert not errors, (len(errors), errors)


@pytest.mark.parametrize("request_text", [
    "Cho em một ví dụ dễ hiểu về nhịp skank",
    "Ví dụ đơn giản về skank rhythm",
    "Vi du de hieu ve dem reggae",
    "Nhịp skank, kèm ví dụ đơn giản nhé.",
])
def test_example_request_preserves_subject_and_real_followup(tmp_path: Path, request_text: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    question = Question(question=request_text, previous="ref-aud-compressor", level="deep")
    first = coach(question, root=tmp_path)
    assert first.sources and first.sources[0].id.startswith("lm-get-up-stand-up:")
    again = coach(Question(question="Cho em một ví dụ dễ hiểu.", previous=first.topic), root=tmp_path)
    assert first.sources == again.sources and first.explanation == again.explanation
