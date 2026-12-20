"""Open development cases. Never count these as unseen queries."""
import csv
from pathlib import Path
import pytest

pytest.importorskip("fastapi")
from api.coaching import Question, coach
from coach import knowledge as kb
from coach.intent import fold


@pytest.mark.parametrize("name,count",[("paraphrases",106),("workflows",60),("beginner",55)])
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
])
def test_no_false_file_export(question: str,tmp_path: Path) -> None:
    results=kb.search(question,tmp_path)[1]
    assert not {s["id"] for s in results} & {"fl-midi-export","fl-export","fl-render"}
