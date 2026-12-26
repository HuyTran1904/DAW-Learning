"""Reopen both downloads of every lesson example with independent WAV and MIDI readers."""
import base64
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
from typing import Any, Iterator

import mido
import numpy as np
import soundfile as sf

from tools.bank10 import metrics


def exports() -> Iterator[dict[str, Any]]:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp).resolve() / "contrasts.cjs"
        subprocess.run(["node", "-e",
                        "require('esbuild').buildSync({entryPoints:['scripts/measure-contrasts.ts'],"
                        "bundle:true,platform:'node',outfile:process.argv[1]})", str(script)],
                       cwd="frontend", check=True)
        with subprocess.Popen(["node", str(script)], stdout=subprocess.PIPE) as proc:
            assert proc.stdout
            for line in proc.stdout:
                yield json.loads(line)
            if proc.wait():
                raise RuntimeError("Contrast rendering failed")


def check_midi(data: bytes, score: dict[str, Any], seconds: float) -> None:
    song = mido.MidiFile(file=BytesIO(data))
    if (len(song.tracks) != 1 or song.ticks_per_beat != 1200
            or abs(song.length - seconds) > 1e-7):
        raise ValueError("MIDI length or PPQ")
    tick = 0
    meter = tempo = None
    found = []
    for msg in song.tracks[0]:
        tick += msg.time
        if msg.type == "time_signature":
            meter = f"{msg.numerator}/{msg.denominator}"
        if msg.type == "set_tempo":
            tempo = msg.tempo
        if msg.type in ("note_on", "note_off"):
            found.append((tick, msg.channel, msg.note, msg.velocity if msg.type == "note_on" else 0))
    expected = []
    for n in score["notes"]:
        ch = {"Drums": 9, "Piano": 0, "Bass": 1}[n["track"]]
        expected.extend([(n["tick"], ch, n["pitch"], n["velocity"]),
                         (n["tick"] + n["length"], ch, n["pitch"], 0)])
    if (sorted(found) != sorted(expected) or meter != score["meter"] or tempo != 500000
            or tick != score["beats"] * 1200):
        raise ValueError("MIDI sequence mismatch")


def audit() -> None:
    rows = []
    paired: dict[str, np.ndarray] = {}
    seen: set[tuple[str, str]] = set()
    for item in exports():
        key, side = item["id"], item["variant"]
        if (key, side) in seen or side not in {"A", "B"}:
            raise ValueError(key)
        seen.add((key, side))
        wav, midi = (base64.b64decode(item[k], validate=True) for k in ("wav", "midi"))
        with sf.SoundFile(BytesIO(wav)) as f:
            if f.channels != 1 or f.samplerate != 48000 or f.subtype != "PCM_24":
                raise ValueError(f"{key} format")
            pcm = f.read(always_2d=True)
        score = item["score"]
        check_midi(midi, score, len(pcm) / 48000)
        values = metrics(48000, pcm)
        if values[-1] != "—":
            raise ValueError(f"{key} {side} {values}")
        gain = item["gain"]
        if not (0 < gain <= 1) or (item["preserve"] and gain != 1):
            raise ValueError(f"{key} level")
        if side == "A":
            paired[key] = pcm * gain
        else:
            a, b = paired.pop(key), pcm * gain
            if a.shape != b.shape or np.max(np.abs(a - b)) < .001:
                raise ValueError(f"{key} comparison")
            if not item["preserve"] and abs(np.mean(a*a)**.5 - np.mean(b*b)**.5) > 1e-6:
                raise ValueError(f"{key} unmatched RMS")
        rows.append([key, side, score["meter"], len(score["notes"]), f"{gain:.6f}",
                     *values[:9], values[-1], sha256(wav).hexdigest(), sha256(midi).hexdigest(),
                     item["ask"], item["reason"]])
    if paired or len(seen) != 156:
        raise ValueError("Missing lesson pairs")
    with Path("docs/v10/CONTRASTS.tsv").open("w", encoding="utf8", newline="") as output:
        table = csv.writer(output, delimiter="\t", lineterminator="\n")
        table.writerow(["ID", "Bản", "Nhịp", "Nốt", "Gain phát", "Hz", "Kênh", "Giây",
                        "Đỉnh", "RMS", "DC", "LUFS-I", "Đỉnh nội suy 4×", "Trọng tâm phổ Hz",
                        "Cần xem", "SHA256 WAV", "SHA256 MIDI", "Dự đoán", "Kiểm lại"])
        table.writerows(rows)
    print(len(rows), "verified WAV and MIDI pairs")


if __name__ == "__main__":
    audit()
