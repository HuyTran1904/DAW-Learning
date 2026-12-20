from pathlib import Path

import pytest

from api.coaching import Question, coach
from coach import knowledge as kb
from coach.review import can_embed


def test_existing_sources_keep_original_permissions_and_unique_exercises() -> None:
    rows=[r for r in kb.catalog() if r.get("practice_revision")]
    assert len(rows)>=49
    assert len({r["exercise"]["condition"] for r in rows})==len(rows)
    for r in rows:
        assert not can_embed(r) and "exercise_rights" not in r
        assert r["beginner"]!=r["technical"]
        assert len(r["checksum"])==64 and r["retrieved_at"] and r["review"]
        assert r["related_skills"] and r["prerequisites"]
        assert r.get("rag")=="editorial-note-only" or r["rights"]["embed"] is False


@pytest.mark.parametrize("sid",["fl-peq2","web-pan","fl-midi","mir-beat","pop-form"])
def test_recall_levels_and_revocation(sid: str,tmp_path: Path) -> None:
    row=next(r for r in kb.catalog() if r["id"]==sid)
    q=Question(question="ôn kiến thức",previous="ref-"+sid,level="new")
    simple=coach(q,root=tmp_path)
    detailed=coach(q.model_copy(update={"level":"deep"}),root=tmp_path)
    assert simple.scope=="knowledge"
    assert simple.explanation==row["beginner"] and detailed.explanation==row["technical"]
    assert simple.practice==row["exercise"]["condition"]
    assert row["exercise"]["check"] in simple.verify
    assert row["exercise"]["exception"] in simple.limitations
    assert simple.sources[0].note==row["note"]
    kb.remove(sid,tmp_path)
    assert not coach(q,root=tmp_path).sources


def test_changed_note_and_untrusted_card_do_not_grant_permissions() -> None:
    import json
    card=json.loads(kb.CARDS.read_text("utf8"))["fl-midi"]
    row=next(r for r in kb.catalog() if r["id"]=="fl-midi")
    stale=dict(row,note="different note")
    assert kb.with_practice(stale,card) is stale
    with pytest.raises(ValueError):
        kb.with_practice({k:v for k,v in row.items() if k!="exercise"},dict(card,rights={}))


def test_all_exercises_have_teaching_material() -> None:
    rows=[r for r in kb.catalog() if r.get("exercise")]
    assert len(rows)>=150
    for r in rows:
        assert isinstance(r["prerequisites"],list)  # Introductory lessons may have no prerequisites.
        assert all(r.get(k) for k in ("beginner","technical","objective",
            "related_skills","level","evidence","review","retrieved_at","checksum")),r["id"]
        assert r["beginner"]!=r["technical"]


@pytest.mark.parametrize("sid",["web-pan","mt-themajorscale","lm-pentatonic"])
def test_followup_buttons_change_lesson_with_same_evidence(sid: str,tmp_path: Path) -> None:
    row=next(r for r in kb.catalog() if r["id"]==sid)
    def ask(text: str):
        return coach(Question(question=text,previous="ref-"+sid,level="new"),root=tmp_path)
    reason=ask("Tại sao lại như vậy?")
    review=ask("Ngày mai em nên học gì?")
    simplify=ask("Giải thích đơn giản hơn")
    assert reason.sources==review.sources==simplify.sources
    assert reason.explanation==row["technical"]
    assert simplify.explanation==row["beginner"]
    assert "ngày mai" in review.summary.lower() and review.next_action!=simplify.next_action
    assert row["exercise"]["check"] in review.verify


def test_inventory_distinguishes_exercises_sources_and_teaching_material() -> None:
    from coach.review import audit
    row=next(r for r in kb.catalog() if r["id"]=="mt-themajorscale")
    incomplete=dict(row,technical=row["beginner"])
    result=audit([row,incomplete])
    assert result["exercises"]==2 and result["teaching_fields"]==1
    assert result["lesson_urls"]==result["lesson_locators"]==1
    assert result["lesson_publishers"]=={row["publisher"]:1}
    assert audit([dict(row,exercise={"check":"missing"})])["teaching_fields"]==0
