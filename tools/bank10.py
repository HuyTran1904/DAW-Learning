"""Render the actual TypeScript sound bank and inspect floating-point PCM in memory."""
import base64
import csv
import json
from pathlib import Path
import subprocess
import tempfile
from typing import Iterator

import numpy as np
import pyloudnorm as pyln
from scipy.signal import resample_poly


def presets() -> Iterator[tuple[str, int, np.ndarray]]:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp).resolve() / "presets.cjs"
        subprocess.run(["node", "-e",
                        "require('esbuild').buildSync({entryPoints:['scripts/measure-bank.ts'],"
                        "bundle:true,platform:'node',outfile:process.argv[1]})", str(script)],
                       cwd="frontend", check=True)
        with subprocess.Popen(["node", str(script)], stdout=subprocess.PIPE) as proc:
            assert proc.stdout
            for line in proc.stdout:
                row = json.loads(line)
                channels = [np.frombuffer(base64.b64decode(ch, validate=True), dtype="<f4")
                            for ch in row["pcm"]]
                yield row["id"], row["rate"], np.stack(channels, axis=1).astype(float)
            if proc.wait():
                raise RuntimeError("Sound bank rendering failed")


def metrics(rate: int, samples: np.ndarray) -> list[str]:
    frames, channels = samples.shape
    if channels not in (1, 2) or not frames or not np.isfinite(samples).all():
        raise ValueError("Invalid PCM")
    peak = np.max(abs(samples))
    rms = np.mean(samples**2)**0.5
    mono = samples.mean(axis=1)
    energy = np.mean(mono**2)**0.5
    dc = np.max(abs(samples.mean(axis=0)))
    interp = np.max(abs(resample_poly(samples, 4, 1, axis=0)))
    # Keep native peak/RMS and duration. Only the loudness meter needs a full 400 ms block.
    window = np.pad(samples, ((0, max(0, int(rate * .4) - frames)), (0, 0)))
    loud = pyln.Meter(rate).integrated_loudness(window)
    correlation = np.corrcoef(samples.T)[0, 1] if channels == 2 else 1.
    spectrum = abs(np.fft.rfft(mono * np.hanning(frames)))
    centroid = spectrum @ np.fft.rfftfreq(frames, 1/rate) / max(1e-12, spectrum.sum())
    issues = [name for name, failed in (
        ("peak", peak >= 1), ("4x", interp >= 1), ("dc", dc > .01), ("silent", rms < 1e-6),
        ("mono", energy < .1*rms), ("level", not np.isfinite(loud)),
        ("correlation", not np.isfinite(correlation))) if failed]
    return [str(rate), str(channels), f"{frames/rate:.5f}", f"{peak:.6f}", f"{rms:.6f}",
            f"{dc:.6f}", f"{loud:.2f}", f"{interp:.6f}", f"{centroid:.1f}", f"{correlation:.4f}",
            f"{energy:.6f}", ", ".join(issues) or "—"]


def audit() -> None:
    rows = [[key, *metrics(rate, pcm)] for key, rate, pcm in presets()]
    flagged = [(r[0], r[-1]) for r in rows if r[-1] != "—"]
    print(len(rows), "preset renders", len(flagged), "flags", flagged[:10])
    if len(rows) != 193 or len({r[0] for r in rows}) != len(rows) or flagged:
        raise ValueError("Review sound bank changes")
    with Path("docs/v10/BANK_AUDIO.tsv").open("w", encoding="utf8", newline="") as output:
        table = csv.writer(output, delimiter="\t", lineterminator="\n")
        table.writerow(["ID", "Hz", "Kênh", "Giây", "Đỉnh", "RMS", "DC", "LUFS-I",
                        "Đỉnh nội suy 4×", "Trọng tâm phổ Hz", "Tương quan LR", "RMS mono", "Cần xem"])
        table.writerows(rows)


if __name__ == "__main__":
    audit()
