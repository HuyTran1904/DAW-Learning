from pathlib import Path
import csv

import pytest

from coach import knowledge as kb
from coach.intent import fold


@pytest.mark.parametrize("bank,n",[("teaching_goals35.tsv",62),("teaching_terms35.tsv",47),("teaching_notation35.tsv",47),("teaching_studio35.tsv",56)])
def test_relational_learning_goals_in_development(tmp_path:Path,bank:str,n:int) -> None:
    rows=list(csv.DictReader(Path(__file__).with_name(bank).read_text("utf8").splitlines(),delimiter="\t"))
    assert len({fold(r["goal"]) for r in rows})==len(rows)==n
    missed=[]
    for r in rows:
        _,found=kb.search(r["goal"],tmp_path)
        if not found or found[0]["id"]!=r["source"]:
            missed.append((r["goal"],r["source"],[x["id"] for x in found[:3]]))
    assert not missed,missed


def test_teaching_concepts_respect_source_permissions(tmp_path:Path) -> None:
    q="Nốt của hợp âm tiếp theo được chơi trước"
    _,rows=kb.search(q,tmp_path)
    assert rows and rows[0]["id"]=="mt-anticipation"
    kb.remove("mt-anticipation",tmp_path)
    assert not any(r["id"]=="mt-anticipation" for r in kb.search(q,tmp_path)[1])


def test_topic_facets_do_not_infer_context_or_measurements() -> None:
    from coach.task_concepts import facets,definitions
    from coach.music_terms import dictionary
    assert set(definitions())<=set(dictionary())
    for query in ("Cắt hết", "Giải thích hình học", "Nồi cơm", "Ba chiếc xe", "Tăng số điểm", "Gửi file qua mạng"):
        assert not facets(query)
    assert "Neighbor Tones" in facets("từ nốt gốc đi lên một bậc rồi trở về nốt cũ")
    assert "Neighbor Tones" not in facets("các hợp âm đi lên một bậc")
    assert "Time markers" not in facets("Giải thích timeline của lịch làm việc")


@pytest.mark.parametrize("text,topic",[
    ("Nhận diện Bm7 E7 Amaj7","Shorter Progressions from the Circle of Fifths"),
    ("G/B ở thế nào?","Inverted Triads"),
    ("Hợp âm Ebmaj9", "Jazz Chord Basics"),
    ("Trong Dm, A7 thay Am tạo sức kéo thế nào?","Diatonic Chords in Minor"),
    ("Giải thích Bb F Gm Eb","The Best-Seller Progression"),
    ("Hợp âm rê sus2",'Simple "Sus" Chords'),
])
def test_transposed_notation(text:str,topic:str,tmp_path:Path) -> None:
    _,rows=kb.search(text,tmp_path)
    assert rows and rows[0]["section"]==topic


def test_numbers_and_paths_do_not_count_as_music() -> None:
    from coach.task_concepts import facets
    from coach.intent import parse
    assert not facets("C:/Audio/3.wav")
    assert not facets("Phím F7 của bàn phím máy tính")
    assert not facets("Tôi cài app ở C/Documents")
    assert parse("Kiểm tra mono ở 3 và 6 giây").clarify
    assert not parse("Nhịp 3/4 và 6/8 nhấn khác nhau thế nào?").clarify
    assert not parse("Phân biệt 3/4 và 6/8 bằng tai?").clarify
    assert not parse("Tại sao 3/4 và 6/8 nghe khác nhau?").clarify
    assert parse("So mono ở 3/4 và 6/8 giây").clarify
    assert parse("Tại 3/4 và 6/8 cần sửa gì?").clarify
