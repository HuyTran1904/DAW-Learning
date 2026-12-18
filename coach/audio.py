"""Decode bounded local audio uploads and measure sample-domain properties."""
from dataclasses import dataclass
from io import BytesIO
from typing import BinaryIO
import warnings

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import welch


MAX_AUDIO_BYTES = 32 * 1024**2
_EDGES = (20, 60, 250, 500, 2000, 4000, 6000, 20000)
BAND_LIMITS = {f"{low}–{high} Hz": (low, high) for low, high in zip(_EDGES, _EDGES[1:])}


@dataclass
class Report:
    samples: np.ndarray
    rate: int
    subtype: str
    rms: float
    peak: float
    rail_hits: int
    lufs: float | None
    frequencies: np.ndarray
    power: np.ndarray
    bands: dict[str, float | None]
    container: str = "WAV"
    peak_location: tuple[int, int] | None = None

    @property
    def mime_type(self) -> str:
        return {"MP3": "audio/mpeg", "FLAC": "audio/flac"}.get(self.container, "audio/wav")


def supports_mp3() -> bool:
    return "MPEG_LAYER_III" in sf.available_subtypes("MP3")


def validate_wave_stream(stream: BinaryIO) -> None:
    """Check RIFF boundaries without loading the full audio payload into memory."""
    length = stream.seek(0, 2)
    stream.seek(0)
    header = stream.read(12)
    if header[:4] not in (b"RIFF", b"RIFX") or header[8:12] != b"WAVE":
        return
    order = "little" if header[:4] == b"RIFF" else "big"
    declared = int.from_bytes(header[4:8], order)
    # WAV streams written to a pipe can use an unknown RIFF and data length.
    end = length if declared == 0xffffffff else declared + 8
    if end > length:
        raise ValueError("Tệp WAV thiếu dữ liệu so với kích thước đã khai báo.")
    offset = 12
    while offset < end:
        if end - offset < 8:
            raise ValueError("Phần đầu của khối WAV bị thiếu.")
        stream.seek(offset)
        kind = stream.read(4)
        size = int.from_bytes(stream.read(4), order)
        if kind == b"data" and size == 0xffffffff and declared == 0xffffffff:
            return
        stop = offset + 8 + size
        if stop > end:
            raise ValueError("Dữ liệu trong khối WAV bị thiếu.")
        offset = stop + size % 2


def analyze(data: bytes) -> Report:
    if len(data) > MAX_AUDIO_BYTES:
        raise ValueError("Tệp vượt giới hạn 32 MiB.")
    try:
        with sf.SoundFile(BytesIO(data)) as source:
            rate, subtype = source.samplerate, source.subtype
            container = source.format
            is_mp3 = source.format == "MP3" and subtype == "MPEG_LAYER_III"
            if source.format not in {"WAV", "WAVEX", "FLAC"} and not is_mp3:
                raise ValueError("Định dạng âm thanh không được hỗ trợ.")
            if source.channels not in (1, 2):
                raise ValueError("Hãy chọn bản thu mono hoặc stereo.")
            if not 8000 <= rate <= 192000 or not 0 < source.frames * source.channels <= 10_000_000:
                raise ValueError("Tệp cần có ít nhất một khung mẫu, tần số lấy mẫu 8–192 kHz và tối đa 10 triệu mẫu gộp các kênh.")
            if container in {"WAV", "WAVEX"}:
                validate_wave_stream(BytesIO(data))
            expected_frames = source.frames
            samples = source.read(expected_frames, dtype="float64", always_2d=True)
            if len(samples) != expected_frames:
                raise ValueError("Tệp âm thanh bị thiếu dữ liệu.")
    except sf.LibsndfileError as exc:
        raise ValueError("Không giải mã được tệp âm thanh.") from exc
    return _measure(samples, rate, subtype, container)


def excerpt(report: Report, start: float, duration: float) -> Report:
    """Recompute every measurement from the selected source frames, without re-encoding."""
    if not (0 <= start and 0.5 <= duration and start + duration <= len(report.samples)/report.rate + 1e-10):
        raise ValueError("Chọn đoạn dài ít nhất 0,5 giây và nằm trọn trong tệp.")
    first = round(start * report.rate)
    stop = round((start + duration) * report.rate)
    if first == 0 and stop == len(report.samples):
        return report
    return _measure(report.samples[first:stop], report.rate, report.subtype, report.container)


def _measure(samples: np.ndarray, rate: int, subtype: str, container: str) -> Report:
    if not len(samples) or not np.isfinite(samples).all():
        raise ValueError("Tệp không có mẫu hoặc chứa giá trị mẫu không hữu hạn.")
    frame, channel = divmod(int(np.abs(samples).argmax()), samples.shape[1])
    peak = abs(float(samples[frame, channel]))
    # Preserve ordinary floating-point headroom; bound DOUBLE files before
    # squaring, filtering and comparing stereo energy downstream.
    if peak > np.finfo(np.float32).max.item():
        raise ValueError("Biên độ trong tệp vượt phạm vi phân tích.")
    rms = float(np.sqrt(np.mean(samples**2)))
    bits = {"PCM_U8": 8, "PCM_16": 16, "PCM_24": 24, "PCM_32": 32}.get(subtype)
    upper = 1 - 2 ** (1 - bits) if bits else 1
    hits = int(np.count_nonzero((samples >= upper) | (samples <= -1)))
    lufs = None
    if peak and len(samples) >= 0.4 * rate:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            level = pyloudnorm.Meter(rate).integrated_loudness(samples)
        if np.isfinite(level):
            lufs = float(level)
    frequencies, density = welch(samples, fs=rate, axis=0, nperseg=min(4096, len(samples)),
                                 detrend=False, window="hann")
    power = density.mean(axis=1)
    total = power.sum()
    bands = {}
    for band, (low, high) in BAND_LIMITS.items():
        bins = (frequencies >= low) & (frequencies < high)
        bands[band] = float(100 * power[bins].sum() / total) if total and bins.any() else None
    return Report(samples, rate, subtype, rms, peak, hits, lufs, frequencies, power, bands, container,
                  (frame, channel) if peak else None)
