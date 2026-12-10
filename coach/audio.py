"""Decode bounded local audio uploads and measure sample-domain properties."""
from dataclasses import dataclass
from io import BytesIO
import warnings

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import welch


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

    @property
    def mime_type(self) -> str:
        return {"MP3": "audio/mpeg", "FLAC": "audio/flac"}.get(self.container, "audio/wav")


def supports_mp3() -> bool:
    return "MPEG_LAYER_III" in sf.available_subtypes("MP3")


def analyze(data: bytes) -> Report:
    if len(data) > 32 * 1024**2:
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
                raise ValueError("Use 8–192 kHz and at most 10 million channel samples.")
            samples = source.read(dtype="float64", always_2d=True)
    except sf.LibsndfileError as exc:
        raise ValueError("Không giải mã được tệp âm thanh.") from exc
    if not len(samples) or not np.isfinite(samples).all():
        raise ValueError("Empty or non-finite audio.")
    peak = float(np.abs(samples).max())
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
    return Report(samples, rate, subtype, rms, peak, hits, lufs, frequencies, power, bands, container)
