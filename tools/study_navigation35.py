"""Check public lesson navigation separately from the independent retrieval suite."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

from api.coaching import Question, coach
from api.study_catalog import study_cards
from coach import knowledge as kb


def measure(root: Path) -> dict[str, int | str]:
    version = kb.build(root)
    cards = study_cards(root, include_daw=True)
    direct = first = in_five = primary = 0
    explained = checked = located = unmeasured = 0
    fl_cards = fl_prompts = fl_objectives = fl_topic_changes = 0
    beginner_prompts = 0
    for card in cards:
        source = kb.recall(card.topic, root)[1]
        if len(source) != 1 or source[0]["section"] != card.section:
            raise ValueError("ambiguous or stale reference")
        expected = source[0]["id"] + ":" + card.section
        selected = coach(Question(question="ôn kiến thức", previous=card.topic), root=root)
        direct += bool(selected.sources and selected.sources[0].id == expected and selected.practice)
        target_url = source[0]["url"] + "#:~:text=" + quote(source[0]["locator"], safe="")
        located += bool(selected.sources and selected.sources[0].url == target_url)
        # Some rhythm and counterpoint lessons include an original audition
        # on open. Only a labelled demo may have audio without an upload.
        demo = bool(selected.demo_seconds and selected.demo_seconds > 0)
        unmeasured += (selected.scope == "knowledge" and not selected.observations
                       and not selected.listen_window and (not selected.clips or demo))
        # These are known public strings, not an independent retrieval score.
        if card.daw == "FL Studio":
            fl_cards += 1
            for field, text in (("prompt", card.prompt), ("objective", card.objective)):
                response = coach(Question(question=text, daw="FL Studio"), root=root)
                hit = bool(response.sources and response.sources[0].id == expected
                           and response.sources[0].url == target_url and response.index_version == version)
                if field == "prompt":
                    fl_prompts += hit
                else:
                    fl_objectives += hit
                # A request for an easy explanation must not reuse an unrelated
                # measurement or its time range when the learner names a new topic.
                fresh = coach(Question(
                    question=f"Em mới học làm nhạc. {text.rstrip(' ?!.')} Xin hướng dẫn đơn giản và cho em ví dụ.",
                    daw="FL Studio", previous="mono", marker=[1.0, 2.0],
                ), root=root)
                fl_topic_changes += bool(
                    fresh.scope == "knowledge" and fresh.sources and fresh.sources[0].id == expected
                    and fresh.sources[0].url == target_url and fresh.index_version == version
                    and fresh.verify and fresh.limitations and not fresh.observations and not fresh.listen_window
                )
        links = {(c.kind, c.text) for c in selected.claims if c.evidence == [expected]}
        explained += ("explanation", selected.explanation) in links
        checked += ("verification", selected.verify) in links
        generation, rows = kb.search(card.prompt, root)
        matches = [r["id"] + ":" + r["section"] == expected for r in rows[:5]]
        first += bool(matches and matches[0])
        in_five += any(matches)
        answer = coach(Question(question=card.prompt), root=root)
        primary += bool(answer.sources and answer.sources[0].id == expected)
        # Conversational wording must not change the source or bypass DAW checks.
        request = "Em mới học, " + card.prompt.rstrip(" ?.") + " thì nên bắt đầu từ đâu ạ?"
        beginner = coach(Question(question=request, daw="FL Studio" if card.daw == "FL Studio" else ""), root=root)
        beginner_prompts += bool(beginner.sources and beginner.sources[0].id == expected
                                 and beginner.sources[0].url == target_url and beginner.index_version == version
                                 and beginner.verify and not beginner.observations)
        if generation != version or kb.active(root) != version:
            raise ValueError("index changed during navigation check")
    return dict(version=version, cards=len(cards), selected=direct, prompt_first=first,
                prompt_top5=in_five, prompt_primary=primary, beginner_prompts=beginner_prompts,
                selected_explanations=explained, selected_checks=checked,
                selected_locators=located, selected_without_measurement=unmeasured,
                fl_cards=fl_cards, fl_prompts=fl_prompts, fl_objectives=fl_objectives,
                fl_topic_changes=fl_topic_changes)


def complete(result: dict[str, int | str]) -> bool:
    """Require working navigation and evidence. Open-ended prompt ranks stay diagnostic."""
    return bool(result["cards"] and result["fl_cards"]
                and all(result[key] == result["cards"] for key in (
                    "selected", "selected_explanations", "selected_checks",
                    "selected_locators", "selected_without_measurement"))
                and result["fl_prompts"] == result["fl_objectives"] == result["fl_cards"]
                and result["fl_topic_changes"] == 2 * result["fl_cards"])


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        result = measure(Path(tmp))
    print(json.dumps(result))
    raise SystemExit(0 if complete(result) else 1)
