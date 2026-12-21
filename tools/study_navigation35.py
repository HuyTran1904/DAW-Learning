"""Check public lesson navigation separately from the independent retrieval suite."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from api.coaching import Question, coach
from api.study_catalog import study_cards
from coach import knowledge as kb


def measure(root: Path) -> dict[str, int | str]:
    version = kb.build(root)
    cards = study_cards(root)
    direct = first = in_five = primary = 0
    explained = checked = 0
    for card in cards:
        source = kb.recall(card.topic, root)[1]
        if len(source) != 1 or source[0]["section"] != card.section:
            raise ValueError("ambiguous or stale reference")
        expected = source[0]["id"] + ":" + card.section
        selected = coach(Question(question="ôn kiến thức", previous=card.topic), root=root)
        direct += bool(selected.sources and selected.sources[0].id == expected and selected.practice)
        links = {(c.kind, c.text) for c in selected.claims if c.evidence == [expected]}
        explained += ("explanation", selected.explanation) in links
        checked += ("verification", selected.verify) in links
        generation, rows = kb.search(card.prompt, root)
        matches = [r["id"] + ":" + r["section"] == expected for r in rows[:5]]
        first += bool(matches and matches[0])
        in_five += any(matches)
        answer = coach(Question(question=card.prompt), root=root)
        primary += bool(answer.sources and answer.sources[0].id == expected)
        if generation != version or kb.active(root) != version:
            raise ValueError("index changed during navigation check")
    return dict(version=version, cards=len(cards), selected=direct, prompt_first=first,
                prompt_top5=in_five, prompt_primary=primary,
                selected_explanations=explained, selected_checks=checked)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        result = measure(Path(tmp))
    print(json.dumps(result))
    raise SystemExit(0 if result["cards"] and result["selected"] == result["cards"] else 1)
