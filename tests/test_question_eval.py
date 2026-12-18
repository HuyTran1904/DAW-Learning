from pathlib import Path
from unittest.mock import Mock

import pytest

from coach.analyzer_questions import TERMS
from coach.question_eval import HEADER, LABELS, counts, offline, parse_cases, raw_model


def test_question_routing_fixture() -> None:
    assert set(LABELS.values()) == set(TERMS) | {None}
    cases = parse_cases(Path(__file__).with_name("analyzer_queries.csv").read_bytes())
    assert counts(offline(cases))["correct"] == 3
    provider = Mock()
    provider.route.side_effect = ["Loudness", None, "Gộp mono"]
    rows = raw_model(cases, provider, "local")
    assert counts(rows) == dict(total=3, correct=0, outside=1, false_accept=1, false_reject=1, wrong_topics=1)
    assert all(call.args[3] == list(TERMS) for call in provider.route.call_args_list)
    assert all(c.question not in repr(rows) for c in cases)
    provider.route.side_effect = ValueError("offline")
    with pytest.raises(ValueError, match="offline"):
        raw_model(cases, provider, "local")


@pytest.mark.parametrize("body", [
    "", "a,unknown", "abc", "?,outside", "rms,rms\nRMS?,rms", "độ lớn,lufs\ndo lon,lufs",
    "abc,,rms", "a"*501 + ",peak", '"unclosed,rms', "a"*65537,
    "\n".join(f"q{i},outside" for i in range(101)),
], ids=lambda body: str(len(body)))
def test_reject_bad_labels_duplicates_and_limits(body: str) -> None:
    with pytest.raises(ValueError):
        parse_cases((HEADER + body).encode("utf-8-sig"))


def test_multi_topic_is_not_single_success_and_model_batch_is_bounded() -> None:
    cases = parse_cases((HEADER + '"Peak, LUFS?",peak\n' +
                         "\n".join(f"unknown {i},outside" for i in range(20))).encode())
    assert counts(offline(cases))["wrong_topics"] == 1
    provider = Mock()
    with pytest.raises(ValueError, match="20"):
        raw_model(cases, provider, "local")
    provider.route.assert_not_called()
