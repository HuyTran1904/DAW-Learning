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
