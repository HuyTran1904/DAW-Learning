"""Public FL Studio workflow probes and independent sample checks."""
import csv
from pathlib import Path

import numpy as np
import pytest

from coach import knowledge as kb
from coach.intent import fold
from coach.mix_examples import render, RATE


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("fl_editing")


with Path(__file__).with_name("fl_editing35.tsv").open(encoding="utf8") as stream:
    CASES = list(csv.DictReader(stream, delimiter="\t"))
IDS = sorted({r["source"] for r in CASES})


@pytest.mark.parametrize("row", CASES)
def test_fl_editing_topics(root: Path, row: dict[str, str]) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    for text in (row["goal"], fold(row["goal"])):
        result = coach(Question(question=text, daw="FL Studio"), root=root)
        assert result.sources and result.sources[0].id.split(":")[0] == row["source"], (text, result.topic)
        assert result.practice and result.verify and result.limitations
        assert not result.observations and not result.clips


@pytest.mark.parametrize("sid", IDS)
def test_editing_demo_requires_request_and_current_source(root: Path, sid: str) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    from base64 import b64decode
    from io import BytesIO
    from scipy.io.wavfile import read
    q = Question(question="ôn kiến thức", previous="ref-" + sid, daw="FL Studio")
    first = coach(q, root=root)
    assert first.mix_prompt and not first.clips
    reply = coach(q.model_copy(update={"question": "Nghe ví dụ A/B"}), root=root)
    assert reply.sources == first.sources and reply.demo_seconds == 3
    assert not reply.observations and reply.limitations and not reply.listen_window
    for clip, samples in zip(reply.clips, render(sid), strict=True):
        rate, data = read(BytesIO(b64decode(clip.wav)))
        assert rate == RATE and clip.rhythm and clip.rhythm.bpm == 80
        np.testing.assert_array_equal(data, samples)


def test_removed_slice_cannot_be_auditioned_after_rollback(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    from api.coaching import Question, coach
    q = Question(question="Nghe ví dụ A/B", previous="ref-fl-slicer", daw="FL Studio")
    assert coach(q, root=tmp_path).clips
    kb.remove("fl-slicer", tmp_path)
    kb.rollback(tmp_path)
    result = coach(q, root=tmp_path)
    assert not result.sources and not result.clips and not result.mix_prompt


def sample(ms: float) -> int:
    return round(ms * RATE / 1000)


def test_slice_moves_once_then_slicex_isolates_the_same_two_hits() -> None:
    a, b = render("fl-slicer")
    np.testing.assert_array_equal(a[:sample(2250)], b[:sample(2250)])
    # Only the reference pulse occupies the first 115 ms of each beat in B.
    np.testing.assert_array_equal(a[sample(2365):sample(2385)], b[sample(2490):sample(2510)])
    assert not b[sample(2365):sample(2375)].any()
    assert a[sample(2365):sample(2375)].any()
    a, b = render("fl-slicex")
    for beat in range(4):
        section = slice(sample(750 * beat), sample(750 * (beat+1)))
        assert np.array_equal(a[section], b[section]) == (beat % 2 == 1)
        if not beat % 2:
            assert not b[section][sample(115):].any()


def test_matching_slip_windows_and_four_identical_repeats() -> None:
    a, b = render("fl-slip")
    np.testing.assert_array_equal(a[sample(750):], b[:-sample(750)])
    assert not np.array_equal(a[-sample(750):], b[-sample(750):])
    a, b = render("fl-gross")
    np.testing.assert_array_equal(a[:sample(2250)], b[:sample(2250)])
    for n in range(4):
        start = 2250 + n * 187.5
        np.testing.assert_array_equal(a[sample(1615):sample(1660)], b[sample(start+115):sample(start+160)])


def test_hat_spacing_and_loop_extension() -> None:
    a, b = render("fl-claw")
    for i in range(16):
        span = slice(sample(i * 187.5), sample((i+1) * 187.5))
        assert a[span].any() and b[span].any() == (i % 4 != 3)
    a, b = render("fl-swing-mix")
    for i in range(16):
        start = i * 187.5
        offset = 50 if i % 2 else 0
        np.testing.assert_array_equal(a[sample(start):sample(start+65)],
                                      b[sample(start+offset):sample(start+offset+65)])
    a, b = render("fl-loop-steps")
    np.testing.assert_array_equal(a[:sample(750)], b[:sample(750)])
    np.testing.assert_array_equal(b[:sample(750)], b[sample(1500):sample(2250)])
    for i in (1, 2, 3):
        diff = (a-b)[sample(i*750):sample((i+1)*750)]
        assert diff[:sample(110)].any() and not diff[sample(110):].any()


def test_pitch_anchor_retrigger_and_fixed_dynamic_contour() -> None:
    a, b = render("fl-transpose")
    for i, target in enumerate((262, 330, 392, 131)):
        for data, factor in ((a, 1), (b, 2 if i < 3 else 1)):
            region = data[sample(i*750+125):sample(i*750+425)]
            assert np.argmax(abs(np.fft.rfft(region, n=RATE))) == target * factor
    np.testing.assert_array_equal(a[sample(2250):], b[sample(2250):])
    a, b = render("fl-glue")
    for t in (752, 2252):
        assert abs(a[sample(t)] - b[sample(t)]) > .01
    a, b = render("fl-random")
    for i in range(4):
        region = slice(sample(750*i+120), sample(750*i+400))
        ratio = np.linalg.norm(a[region])/np.linalg.norm(b[region])
        assert ratio == pytest.approx(.28/.85 if i % 2 else .85/.28, rel=1e-5)


@pytest.mark.parametrize(("text", "expected"), [
    ("Dấu nối hai nốt cùng hàng trên khuông nhạc", "mt-dotsandties"),
    ("Nối hai nốt cùng cao độ qua vạch nhịp", "mt-dotsandties"),
    ("Nối hai nốt cùng hàng trong Piano roll", "fl-glue"),
    ("Tạo Pattern mới", "fl-pattern"),
])
def test_editing_and_notation_remain_separate(root: Path, text: str, expected: str) -> None:
    for query in (text, fold(text)):
        assert kb.search(query, root, daw="FL Studio")[1][0]["id"] == expected


def test_tool_request_cannot_cross_explicit_editor(root: Path) -> None:
    for row in CASES:
        result = kb.search(row["goal"] + " trong Audacity", root, daw="FL Studio")[1]
        assert all(not r["id"].startswith("fl-") for r in result)
