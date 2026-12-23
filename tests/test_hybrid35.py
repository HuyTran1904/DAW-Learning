from pathlib import Path
import sqlite3
import pytest

from coach import hybrid, knowledge as kb
from coach.review import can_embed, Encoder


@pytest.mark.parametrize("prompt", [
    "Dùng FL Studio hay Audacity để xuất WAV?",
    "Chuyển dự án từ FL Studio sang Ableton Live thế nào?",
    "Không dùng FL Studio, làm sao xuất MIDI?",
    "Sau khi dùng PEQ2, đo peak bản thu của em ở giây 3",
    "Hi-hat của em có bị lệch nhịp sau khi quantize không?",
])
def test_no_vectors_for_unresolved_tasks(prompt: str, tmp_path: Path) -> None:
    def reject(texts: list[str]) -> list[list[float]]:
        pytest.fail("unresolved questions must not invoke the encoder")

    encoder = Encoder("fixture", "0" * 64, "MIT", 2, reject)
    version, results = hybrid.compare(prompt, tmp_path, encoder)
    assert version == kb.active(tmp_path) and not any(results.values())
    assert not (tmp_path / "vectors.sqlite3").exists()


def test_vector_query_has_only_the_active_editing_step(tmp_path: Path) -> None:
    calls: list[str] = []

    def encode(texts: list[str]) -> list[list[float]]:
        calls.extend(texts)
        return [[1., 0.] for _ in texts]

    encoder = Encoder("fixture", "0" * 64, "MIT", 2, encode)
    question = "Em đã xuất WAV từ Audacity, giờ trong FL Studio trượt nội dung clip giữ nguyên hai mép"
    _, results = hybrid.compare(question, tmp_path, encoder, daw="Audacity")
    assert calls[-1] == "FL Studio trượt nội dung clip giữ nguyên hai mép"
    assert results["fts"][0]["id"] == "fl-slip"
    assert all(not hit["id"].startswith("aud-") for hits in results.values() for hit in hits)


def test_cache_scope_revocation_and_restore(tmp_path: Path) -> None:
    calls=[]
    def encode(texts: list[str]) -> list[list[float]]:
        calls.extend(texts)
        return [[1.,0.] for _ in texts]
    model=Encoder("fixture","0"*64,"MIT",2,encode)
    query="Cách điều chỉnh Fruity Delay 3"
    initial,results=hybrid.compare(query,tmp_path,model)
    assert all(results.values()) and results["rerank"][0]["id"]=="fl-delay3"
    allowed=[r for r in kb.catalog() if can_embed(r)]
    assert len(calls)==len(allowed)+1
    assert not any("https:" in c or any(r["note"] in c for r in allowed) for c in calls)
    calls.clear()
    hybrid.compare(query,tmp_path,model)
    assert calls==[query]
    kb.remove("fl-delay3",tmp_path)
    assert kb.rollback(tmp_path)==initial
    _,results=hybrid.compare(query,tmp_path,model)
    assert not any(r["id"]=="fl-delay3" for rows in results.values() for r in rows)
    with sqlite3.connect(tmp_path/"vectors.sqlite3") as db:
        assert db.execute("SELECT count(*) FROM vectors").fetchone()[0]==len(allowed)-1


def test_unverified_model_and_ambiguous_time(tmp_path: Path) -> None:
    (tmp_path/"model_quantized.onnx").write_bytes(b"invalid")
    with pytest.raises(ValueError,match="checksum"):
        hybrid.minilm(tmp_path)
    model=Encoder("fixture","0"*64,"MIT",2,lambda texts:[[0.,0.]])
    assert not any(hybrid.compare("Mono giây 1 và 4",tmp_path,model)[1].values())
    with pytest.raises(ValueError,match="invalid vector"):
        hybrid.compare("Fruity Delay 3",tmp_path,model)


def test_reranking_does_not_copy_similarity_to_sibling_sections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    first = next(r for r in kb.catalog() if can_embed(r))
    second = dict(first, section="alternate")
    monkeypatch.setattr(kb, "search", lambda *args, **kwargs: ("v", [second, first]))
    monkeypatch.setattr(kb, "lookup", lambda *args: ("v", [first, second]))
    monkeypatch.setattr(kb, "active", lambda root: "v")
    monkeypatch.setattr(hybrid, "rank_dense", lambda *args: [
        dict(first, cosine=1.), dict(second, cosine=0.),
    ])
    encoder = Encoder("fixture", "0" * 64, "MIT", 2, lambda texts: [])
    _, result = hybrid.compare("Câu hỏi học nhạc", tmp_path, encoder)
    assert result["rerank"][0]["section"] == first["section"]


def test_guarded_rerank_preserves_existing_supported_order_then_restores_cutoff_chapters(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    first, second, third, fourth, unrelated = [
        dict(id="same", section=chapter) for chapter in ("a", "b", "c", "d", "e")
    ]
    monkeypatch.setenv("DAW_MINILM", str(tmp_path))
    monkeypatch.setenv("DAW_RETRIEVAL", "rerank")
    monkeypatch.setattr(hybrid, "minilm", lambda path: None)
    # Preserve the previously served ranking, even for a partial intersection.
    # Restore the rest of the lexical list without admitting dense-only hits.
    variants = dict(fts=[first, second, third, fourth], dense=[unrelated, third, second],
                    rerank=[unrelated, third, second])
    monkeypatch.setattr(hybrid, "compare", lambda *args, **kwargs: ("v", variants))
    assert hybrid.search("Căn phách", tmp_path) == ("v", [third, second, first, fourth])
    variants["rerank"] = [unrelated, third]
    assert hybrid.search("Căn phách", tmp_path) == ("v", [third, first, second, fourth])
    variants["rerank"] = [unrelated]
    assert hybrid.search("Căn phách", tmp_path) == ("v", [first, second, third, fourth])
    variants["fts"] = []
    assert hybrid.search("Căn phách", tmp_path) == ("v", [])

@pytest.mark.parametrize("query", [
    "Trong giọng Rê thứ, tại sao dùng hợp âm A thay cho Am?",
    "Ky hieu d9 thi bam nhung phim nao?",
    "Đẩy tín hiệu lên mà chặn đỉnh trong Fruity Limiter ở trang nào?",
    "Dùng FL Studio hay Audacity để xuất WAV?",
])
def test_no_cold_start_if_ranking_cannot_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str,
) -> None:
    monkeypatch.setenv("DAW_MINILM", str(tmp_path))
    monkeypatch.setenv("DAW_RETRIEVAL", "rerank")
    monkeypatch.setattr(hybrid, "minilm", lambda path: pytest.fail("nothing to reorder"))
    generation, hits = kb.search(query, tmp_path, daw="FL Studio")
    assert len(hits) <= 1, [hit["id"] for hit in hits]
    assert hybrid.search(query, tmp_path, daw="FL Studio") == (generation, hits)
    assert not (tmp_path / "vectors.sqlite3").exists()
