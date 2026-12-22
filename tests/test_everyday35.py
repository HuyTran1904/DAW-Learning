"""New open development questions, separate from the acceptance probes."""
import csv
from pathlib import Path

import pytest

from coach import knowledge as kb
from coach.chord_search import chord_topics
from coach.intent import fold


def test_everyday_tasks_in_fl_studio(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach

    bank = Path(__file__).with_name("teaching_everyday35.tsv")
    rows = list(csv.DictReader(bank.read_text("utf8").splitlines(), delimiter="\t"))
    assert len({fold(r["goal"]) for r in rows}) == len(rows) == 49
    errors = []
    for row in rows:
        query, sid = row["goal"], row["source"]
        hits = kb.search(query, tmp_path, daw="FL Studio")[1]
        answer = coach(Question(question=query, daw="FL Studio"), root=tmp_path)
        if (not hits or hits[0]["id"] != sid or not answer.sources
                or answer.sources[0].id != sid + ":" + hits[0]["section"]
                or not answer.practice or not answer.verify or not answer.limitations or answer.observations):
            errors.append((sid, answer.topic))
    assert not errors, errors


@pytest.mark.parametrize(("text", "section"), [
    ("Giai điệu Sol qua La đến Si trên nền hợp âm Sol trưởng", "Passing Tones"),
    ("Từ Fa qua Mi tới Rê trên nền Rê thứ", "Passing Tones"),
    ("Đàn Si lên Đô rồi quay ngay về Si", "Neighbor Tones"),
    ("Từ Rê giáng xuống Đô rồi trở về Rê giáng", "Neighbor Tones"),
    ("Sol trưởng, Rê trưởng, Mi thứ, Đô trưởng", "The Best-Seller Progression"),
    ("Fa trưởng – Đô trưởng – Rê thứ – Si giáng trưởng", "The Best-Seller Progression"),
    ("La thứ, Sol trưởng, Fa trưởng, Sol trưởng", "The i–VII–VI–VII Progression"),
])
def test_transposed_spoken_patterns(text: str, section: str) -> None:
    assert chord_topics(text) == {section}


@pytest.mark.parametrize("text", [
    "Từ Đô qua Sol tới Mi", "Từ Đô qua Rê tới Đô", "Từ Đô qua Đô thăng tới Rê",
    "Từ Sol xuống Rê rồi trở về Sol", "Đô trưởng Sol thứ La thứ Fa trưởng",
    "Đô trưởng Sol trưởng La trưởng Fa trưởng", "Đô trưởng hoặc Sol trưởng, rồi La thứ, Fa trưởng",
])
def test_do_not_force_an_unrelated_pattern(text: str) -> None:
    assert not chord_topics(text) & {"Passing Tones", "Neighbor Tones", "The Best-Seller Progression"}


def test_pickup_note_is_not_a_midi_controller(tmp_path: Path) -> None:
    hits = kb.search("Đầu bài vào trước phách một có mấy nốt lấy đà thì đặt ở đâu trong FL", tmp_path)[1]
    assert all(hit["id"] != "fl-pickup" for hit in hits)
