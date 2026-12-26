"""Bounded lesson plans, isolation, and follow-up evidence."""
import json
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from api.coaching import LocalOllama, Question, coach, kb


@pytest.fixture
def packets(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    calls: list[dict] = []
    monkeypatch.setattr(LocalOllama, "_require_local", lambda *_: None)

    def post(self: LocalOllama, path: str, body: dict) -> dict:
        assert path == "/api/chat"
        packet = json.loads(body["messages"][1]["content"])
        calls.append(packet)
        keys = list(packet["evidence"])
        assert set(keys) == set(body["format"]["properties"]["first"]["enum"])
        assert "http" not in str(packet) and "previous" not in packet
        plan = dict(first=keys[-1], explain="beginner", practice="avoid")
        return {"message": {"content": json.dumps(plan)}}

    monkeypatch.setattr(LocalOllama, "_post", post)
    return calls


@pytest.mark.parametrize("question, sid", [
    ("Dùng GainNode trên Web Audio", "web-gain"),
    ("Tạo automation clip trong FL Studio", "fl-automation"),
    ("Thu nốt MIDI trong FL Studio", "fl-record"),
])
def test_practice_card_keeps_action(question: str, sid: str, tmp_path: Path, packets: list[dict]) -> None:
    offline = coach(Question(question=question),root=tmp_path)
    assert offline.sources[0].id.startswith(sid+":")
    reply = coach(Question(question=question,local=True),root=tmp_path)
    assert reply.model_id and packets[0]["evidence"].keys()=={sid}
    assert reply.next_action == offline.next_action
    assert reply.limitations == offline.limitations
    assert offline.practice in reply.practice
    assert reply.explanation == offline.explanation


def test_chapter_depth_and_recall(tmp_path: Path, packets: list[dict]) -> None:
    q = Question(question="Hợp âm đảo là gì?", goal="nghe bass", local=True, level="deep")
    answer = coach(q, root=tmp_path)
    assert answer.model_id and answer.topic == "ref-mt-invertedtriads"
    assert "đảo hai" in answer.explanation.lower()
    assert "Đừng gọi" in answer.practice and answer.verify not in answer.practice
    assert "Fa–La–Đô" in answer.practice
    assert packets[0]["goal"] == q.goal
    assert all(c.evidence == [answer.sources[0].id] for c in answer.claims)
    assert any(c.text == answer.explanation for c in answer.claims)
    again = coach(Question(question="Em chưa hiểu", previous=answer.topic, local=True), root=tmp_path)
    assert again.sources == answer.sources and "Nghe nốt trầm" in again.explanation
    assert packets[-1]["turn"] == "simplify"


def test_both_tools_survive_recall_but_not_revocation(tmp_path: Path, packets: list[dict]) -> None:
    answer = coach(Question(question="So sánh Harmless và Harmor", local=True), root=tmp_path)
    assert len(answer.sources) == 2 and answer.sources[0].title == "Harmor"
    assert "Harmless" in answer.explanation and "Harmor" in answer.explanation
    for s in answer.sources:
        assert any(limit.startswith(s.title+" · ") for limit in answer.limitations)
        linked = [c for c in answer.claims if c.evidence == [s.id]]
        assert {c.kind for c in linked} == {"explanation", "procedure", "verification"}
        assert any(s.title in c.text for c in linked)
    follow = Question(previous=answer.topic, question="Tại sao lại như vậy?", local=True)
    again = coach(follow, root=tmp_path)
    assert {s.id for s in again.sources} == {s.id for s in answer.sources}
    assert "IMG" in again.explanation and "harmonic mask" in again.explanation.lower()
    assert packets[-1]["turn"] == "reason"
    kb.remove("fl-harmless", tmp_path)
    assert coach(follow, root=tmp_path).scope == "missing"
    assert len(packets) == 2


@pytest.mark.parametrize("private", [r"C:\Users\me\work.wav", "/home/me/private.mp3", "file:///home/music",
                                     "https://example.org/secret", "user@example.net", "private.WAV"])
def test_private_text_stays_offline(tmp_path: Path, packets: list[dict], private: str) -> None:
    answer = coach(Question(question="Fruity Delay 3", goal=private, local=True), root=tmp_path)
    assert not packets and not answer.model_id and answer.sources
    assert private not in answer.model_dump_json()


def test_two_names_are_not_necessarily_a_comparison(tmp_path: Path, packets: list[dict]) -> None:
    answer = coach(Question(question="Tôi dùng Harmor sau Harmless, chỉnh IMG ở Harmor thế nào?", local=True), root=tmp_path)
    assert len(answer.sources) == 1 and len(packets[0]["evidence"]) == 1

@pytest.mark.parametrize("question",["Hợp âm đảo là gì?","Hop am dao la gi", "BPM là gì?"])
def test_definition_skips_music_generation_classifier(question: str,tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    def unexpected(*args: object) -> None:
        pytest.fail("definition routed to composition classifier")
    monkeypatch.setattr("api.coaching.classify",unexpected)
    def offline(*args: object) -> None:
        raise ConnectionRefusedError("offline")
    monkeypatch.setattr(LocalOllama,"_require_local",offline)
    answer=coach(Question(question=question,local=True),root=tmp_path)
    assert not answer.model_id and not answer.clips
