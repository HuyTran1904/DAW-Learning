"""Deterministic meter fixtures run even on machines without FFmpeg."""
import numpy as np
import pytest

from coach.acoustics import interpolated_peak
from tools.peak_reference35 import probes, read_peak


def test_only_parse_the_final_true_peak_not_the_sample_peak() -> None:
    summary = "Sample peak:\n    Peak: -7.9 dBFS\n True peak:\r\n    Peak: -4.3 dBFS"
    assert read_peak(summary) == -4.3
    assert read_peak("True peak:\n Peak: -inf dBFS") is None
    for log in ("Peak: -1 dBFS", summary + summary, "True peak: Peak: nan dBFS"):
        with pytest.raises(ValueError):
            read_peak(log)


@pytest.mark.parametrize("rate", [44100, 48000, 88200, 96000])
def test_local_meter_keeps_the_last_sample_and_detects_intersample_maxima(rate: int) -> None:
    rows = dict(probes(rate))
    last = 2 * rate - 1
    assert np.array_equal(rows["last_frame"], rows["last_frame_padded"][:last + 1])
    for kind, pos in [("block_boundary", 65536), ("first_frame", 0),
                      ("last_frame", last), ("last_frame_padded", last)]:
        peak, frame, channel = interpolated_peak(rows[kind])
        assert peak == pytest.approx(.8, abs=.001)
        assert (frame, channel) == (4 * pos, 1)
    wave = rows["quarter_rate"]
    assert np.abs(wave).max() == pytest.approx(.8 / np.sqrt(2), abs=.00001)
    assert interpolated_peak(wave)[0] == pytest.approx(.8, abs=.002)
    assert interpolated_peak(rows["silence"])[0] == 0
