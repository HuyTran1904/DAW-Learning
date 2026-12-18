from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from coach.audio import analyze
from coach.history import save, versions
from coach.version_pair import comparison_cues, fingerprints, preview_gains, render_pair, verified_report


def wav(x: np.ndarray, rate: int = 16000) -> bytes:
    buf = BytesIO()
    sf.write(buf, x, rate, format="WAV", subtype="FLOAT")
    return buf.getvalue()


def test_pair_detects_separate_level_and_timbre_changes(tmp_path: Path) -> None:
    path = tmp_path / "library.db"
    t = np.arange(32000) / 16000
    source = .4 * np.sin(2 * np.pi * 220 * t)
    edited = source.copy()
    edited[8000:16000] *= .25
    edited[24000:] = .4 * np.sin(2 * np.pi * 1300 * t[24000:])
    first, second = wav(source), wav(edited)
    save(path, "demo", "A", analyze(first))
    save(path, "demo", "B", analyze(second))
    save(path, "other", "B", analyze(second))
    b_row, a_row = versions(path, "demo")
    ids = a_row["id"], b_row["id"]
    hashes = fingerprints(path, *ids)
    assert hashes and fingerprints(path, ids[0], versions(path, "other")[0]["id"]) is None
    with pytest.raises(ValueError, match="Tín hiệu khác"):
        verified_report(first, hashes[1])
    a, b = verified_report(first, hashes[0]), verified_report(second, hashes[1])
    level, spectral = comparison_cues(a, b, (0, 0))
    assert level.start == .5 and level.end == 1
    assert spectral.start == 1.5 and spectral.end == 2
    assert all(p.check and p.evidence and p.limitation for p in (level, spectral))
    loop_a, loop_b = render_pair(a, b, .5, 1, (0, 0), False)
    np.testing.assert_array_equal(analyze(loop_a).samples, a.samples[8000:16000])
    np.testing.assert_array_equal(analyze(loop_b).samples, b.samples[8000:16000])


def test_mixed_rates_fold_and_bounds() -> None:
    a = analyze(wav(.3 * np.sin(np.arange(12000)), 12000))
    x = np.sin(np.arange(16000)) * 1.5
    b = analyze(wav(np.column_stack((x, -x))))
    for match in (False, True):
        gains = preview_gains(a, b, match)
        assert max(r.peak * 10 ** (g/20) for r, g in zip((a, b), gains)) <= .892
        clips = render_pair(a, b, .1, .8, gains, True)
        assert not analyze(clips[1]).samples.any()
        assert [len(analyze(clip).samples) for clip in clips] == [8400, 11200]
    with pytest.raises(ValueError):
        render_pair(a, b, .1, 1.01, gains, False)
    short = analyze(wav(np.ones(1600)))
    assert not comparison_cues(a, short, gains)
    silent = analyze(wav(np.zeros(16000)))
    assert not comparison_cues(silent, silent, gains)
    assert "sàn đo" in comparison_cues(a, silent, (0, 0))[0].evidence
