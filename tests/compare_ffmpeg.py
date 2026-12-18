"""Optional meter cross-check on deterministic PCM WAVs; see docs/TESTING.md."""
from argparse import ArgumentParser
from io import BytesIO
import math
import re
import struct
import subprocess
import wave

from coach.audio import analyze
from coach.grading import master_metrics
from coach.grading_examples import example


def pcm_wave(channels: tuple[list[int], ...]) -> bytes:
    out = BytesIO()
    with wave.open(out, "wb") as stream:
        stream.setparams((len(channels), 2, 48000, 0, "NONE", "not compressed"))
        samples = [sample for frame in zip(*channels, strict=True) for sample in frame]
        stream.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    return out.getvalue()


def db(value: float) -> float:
    return 20 * math.log10(value) if value else -math.inf


def ffmpeg_metrics(binary: str, wav: bytes) -> tuple[float, float, float]:
    result = subprocess.run(
        [binary, "-hide_banner", "-nostats", "-f", "wav", "-i", "pipe:0",
         "-af", "astats,ebur128", "-f", "null", "-"],
        input=wav, capture_output=True, check=True, timeout=20,
    )
    log = result.stderr.decode(errors="replace")
    overall = log.rsplit("Overall", 1)[-1]
    peak = float(re.search(r"Peak level dB: (\S+)", overall)[1])
    rms = float(re.search(r"RMS level dB: (\S+)", overall)[1])
    lufs = float(re.findall(r"\bI:\s*(-?\d+\.\d+)\s+LUFS", log)[-1])
    return peak, rms, lufs


def main(binary: str) -> None:
    version = subprocess.check_output([binary, "-version"], timeout=10).decode().splitlines()[0]
    print(version)
    tone = [round(16384 * math.sin(2 * math.pi * i / 48)) for i in range(48000)]
    quieter = [round(value * 10**(-6 / 20)) for value in tone]
    for name, channels in {
        "A mono": (tone,),
        "B mono (-6 dB gain)": (quieter,),
        "Stereo opposite polarity": (tone, [-value for value in tone]),
        "Silence": ([0] * 48000,),
    }.items():
        wav = pcm_wave(channels)
        report = analyze(wav)
        actual = (db(report.peak), db(report.rms), report.lufs)
        external = ffmpeg_metrics(binary, wav)
        print(f"{name}: app {actual}; FFmpeg {external}")
        assert math.isclose(actual[0], external[0], abs_tol=.001), name
        assert math.isclose(actual[1], external[1], abs_tol=.001), name
        if name == "Silence":
            assert actual[2] is None and external[2] == -70.0, name
        else:
            assert actual[2] is not None and abs(actual[2] - external[2]) <= .2, name
    for label, data in zip(("A", "B"), example("mastering")[1:3], strict=True):
        result = subprocess.run(
            [binary, "-hide_banner", "-nostats", "-i", "pipe:0", "-af", "ebur128=peak=true",
             "-f", "null", "-"], input=data, capture_output=True, check=True, timeout=20,
        )
        summary = result.stderr.decode(errors="replace").rsplit("True peak:", 1)[-1]
        expected = float(re.search(r"Peak:\s*(-?\d+\.\d+)\s+dBFS", summary)[1])
        measured = master_metrics(analyze(data))["peak_4x_dbfs"]
        print(f"Master {label} 4x {measured:.4f} dBFS, FFmpeg {expected:.1f} dBFS")
        assert abs(measured-expected) <= .1, label


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("ffmpeg", nargs="?", default="ffmpeg", help="Path to the FFmpeg executable")
    main(parser.parse_args().ffmpeg)
