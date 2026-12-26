"""Local DSP cross-check with FFmpeg ebur128. Never reads a learner's audio."""
import argparse
from collections.abc import Iterator
from pathlib import Path
import re
import shutil
import subprocess

import numpy as np

from coach.acoustics import db, interpolated_peak
from coach.review import exclusive


def executable() -> str:
    if path := shutil.which("ffmpeg"):
        return path
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError as exc:
        raise RuntimeError("Install FFmpeg locally to use this optional comparison.") from exc
    return get_ffmpeg_exe()


def probes(rate: int) -> Iterator[tuple[str, np.ndarray]]:
    """Two seconds, stereo float, with the stronger signal on the right."""
    n = np.arange(2 * rate)
    fade = np.clip(np.minimum(n, n[-1] - n) / (rate * .05), 0., 1.)

    def stereo(x: np.ndarray) -> np.ndarray:
        return np.column_stack((x * .25, x)).astype("<f4")

    for name, hz in [("midrange", 997.), ("quarter_rate", rate / 4), ("high", rate * .45)]:
        yield name, stereo(.8 * fade * np.sin(2 * np.pi * hz * n / rate + np.pi / 4))
    for name, frame in [("block_boundary", 65536), ("first_frame", 0), ("last_frame", len(n) - 1)]:
        x = np.zeros(len(n))
        x[frame] = .8
        yield name, stereo(x)
        if name == "last_frame":
            # Compare the identical impulse with and without a silent tail.
            # Some decoders/meters report before their filter delay is drained.
            yield "last_frame_padded", stereo(np.pad(x, (0, rate // 2)))
    yield "silence", stereo(np.zeros(len(n)))


def read_peak(log: str) -> float | None:
    matches = re.findall(r"True peak:\s*Peak:\s*(-inf|[+-]?\d+(?:\.\d+)?)\s*dBFS", log)
    if len(matches) != 1:
        raise ValueError("Expected exactly one FFmpeg true-peak summary")
    return None if matches[0] == "-inf" else float(matches[0])


def reference(path: str, rate: int, samples: np.ndarray) -> float | None:
    cmd = [path, "-nostdin", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(rate),
           "-ac", "2", "-i", "pipe:0", "-af", "ebur128=peak=true:framelog=verbose",
           "-f", "null", "-"]
    process = subprocess.run(cmd, input=samples.tobytes(), capture_output=True, timeout=20, check=True)
    return read_peak(process.stderr.decode("utf8", "replace"))


def compare(path: str) -> dict:
    version = subprocess.check_output([path, "-version"], timeout=10).decode("utf8", "replace").splitlines()[0]
    rows = []
    for rate in (44100, 48000, 88200, 96000):
        for name, samples in probes(rate):
            amplitude, frame, channel = interpolated_peak(samples)
            estimate = db(amplitude)
            ref = reference(path, rate, samples)
            delta = None if ref is None or estimate is None else round(estimate - ref, 4)
            rows.append(dict(rate=rate, signal=name, sample_dbfs=db(float(np.abs(samples).max())),
                             estimate_dbfs=estimate, ffmpeg_dbfs=ref, delta_db=delta,
                             channel=channel + 1 if amplitude else None,
                             position_s=frame / (4 * rate) if amplitude else None))
    return dict(reference=version, method="ebur128 peak=true", calibration=False, rows=rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output
    report = compare(executable())
    exclusive(output, report)
    print(report["reference"])
    for row in report["rows"]:
        print(row["rate"], row["signal"], row["delta_db"], row["ffmpeg_dbfs"])


if __name__ == "__main__":
    main()
