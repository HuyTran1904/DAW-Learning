"""Decode bounded local audio uploads and measure sample-domain properties."""
from dataclasses import dataclass
from io import BytesIO
from typing import BinaryIO
import warnings

import numpy as np
import soundfile as sf


MAX_DIRECT_MIB = 32
MAX_AUDIO_BYTES = MAX_DIRECT_MIB * 1024**2
MAX_UPLOAD_MIB = 96
MAX_UPLOAD_BYTES = MAX_UPLOAD_MIB * 1024**2
MAX_SAMPLES = 11_520_000
MAX_SOURCE_SECONDS = 300
DIRECT_LIMIT = (f"{MAX_DIRECT_MIB} MiB và {MAX_SAMPLES/1e6:g} triệu mẫu gộp kênh. "
                "Với bản dài hơn, chọn đoạn trong Audio Analyzer.").replace(".", ",", 1)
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

    source_start: float = 0.0
    source_duration: float | None = None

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


@dataclass(frozen=True)
class AudioInfo:
    frames: int
    rate: int
    channels: int
    container: str
    subtype: str
    needs_selection: bool

    @property
    def seconds(self) -> float:
        return self.frames/self.rate


def inspect_audio(data: bytes) -> AudioInfo:
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError(f"Tệp vượt giới hạn {MAX_UPLOAD_MIB} MiB.")
    try:
        with sf.SoundFile(BytesIO(data)) as source:
            if source.format not in {"WAV", "WAVEX", "FLAC"} and not (
                    source.format == "MP3" and source.subtype == "MPEG_LAYER_III"):
                raise ValueError("Định dạng âm thanh không được hỗ trợ.")
            if source.channels not in (1, 2):
                raise ValueError("Hãy chọn bản thu mono hoặc stereo.")
            if not 8000 <= source.samplerate <= 192000 or source.frames <= 0:
                raise ValueError("Tệp cần có ít nhất một khung mẫu, tần số lấy mẫu 8–192 kHz.")
            if source.format in {"WAV", "WAVEX"}:
                validate_wave_stream(BytesIO(data))
            needs = source.frames * source.channels > MAX_SAMPLES or len(data) > MAX_AUDIO_BYTES
            if needs and (source.frames > source.samplerate*MAX_SOURCE_SECONDS or
                          source.format not in {"WAV", "WAVEX"}):
                raise ValueError("Xuất WAV tối đa 5 phút hoặc chia đoạn ngắn hơn trong DAW.")
            return AudioInfo(source.frames, source.samplerate, source.channels, source.format, source.subtype, needs)
    except (sf.LibsndfileError, RuntimeError) as exc:
        raise ValueError("Không giải mã được tệp âm thanh.") from exc


def analyze(data: bytes, *, start: float = 0., duration: float | None = None) -> Report:
    info = inspect_audio(data)
    if duration is None:
        if info.needs_selection or start != 0:
            raise ValueError("Phân tích trực tiếp tối đa " + DIRECT_LIMIT)
        first, stop = 0, info.frames
    else:
        if not (0 <= start and 0.5 <= duration and start + duration <= info.seconds + 1e-10):
            raise ValueError("Chọn đoạn từ 0,5 giây nằm trọn trong tệp.")
        first, stop = round(start * info.rate), round((start + duration) * info.rate)
    if (stop-first)*info.channels > MAX_SAMPLES:
        raise ValueError("Hãy chọn đoạn ngắn hơn. " + DIRECT_LIMIT)
    samples = np.empty((stop-first, info.channels), dtype=np.float64)
    try:
        with sf.SoundFile(BytesIO(data)) as source:
            if first and source.seek(first) != first:
                raise ValueError("Không thể đến đúng mốc đã chọn.")
            for pos in range(0, len(samples), 65536):
                block = samples[pos:pos+65536]
                if len(source.read(out=block)) != len(block):
                    raise ValueError("Tệp âm thanh bị thiếu dữ liệu.")
    except RuntimeError as exc:
        raise ValueError("Không giải mã được đoạn âm thanh.") from exc
    result = _measure(samples, info.rate, info.subtype, info.container)
    if first or stop != info.frames:
        result.source_start, result.source_duration = first/info.rate, info.seconds
    return result


def excerpt(report: Report, start: float, duration: float) -> Report:
    """Recompute every measurement from the selected source frames, without re-encoding."""
    if not (0 <= start and 0.5 <= duration and start + duration <= len(report.samples)/report.rate + 1e-10):
        raise ValueError("Chọn đoạn dài ít nhất 0,5 giây và nằm trọn trong tệp.")
    first = round(start * report.rate)
    stop = round((start + duration) * report.rate)
    if first == 0 and stop == len(report.samples):
        return report
    result = _measure(report.samples[first:stop], report.rate, report.subtype, report.container)
    result.source_start = report.source_start + first/report.rate
    result.source_duration = report.source_duration or len(report.samples)/report.rate
    return result


def __getattr__(name: str):
    if name == "welch":
        from scipy.signal import welch
        return welch
    if name == "pyloudnorm":
        import pyloudnorm
        return pyloudnorm
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _spectrum(samples: np.ndarray, rate: int) -> tuple[np.ndarray, np.ndarray]:
    """Batch overlapping Welch windows without changing the hop or dropping a boundary."""
    welch_fn = globals().get("welch") or __getattr__("welch")
    width = min(4096, len(samples))
    hop = width - width//2
    count = 1 + (len(samples)-width)//hop
    total = np.zeros(width//2 + 1)
    for first in range(0, count, 64):
        windows = min(64, count-first)
        block = samples[first*hop:(first+windows-1)*hop+width]
        frequencies, density = welch_fn(block, fs=rate, axis=0, nperseg=width, detrend=False, window="hann")
        total += density.mean(axis=1)*windows
    return frequencies, total/count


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
        loudnorm = globals().get("pyloudnorm") or __getattr__("pyloudnorm")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            level = loudnorm.Meter(rate).integrated_loudness(samples)
        if np.isfinite(level):
            lufs = float(level)
    frequencies, power = _spectrum(samples, rate)
    total = power.sum()
    bands = {}
    for band, (low, high) in BAND_LIMITS.items():
        bins = (frequencies >= low) & (frequencies < high)
        bands[band] = float(100 * power[bins].sum() / total) if total and bins.any() else None
    return Report(samples, rate, subtype, rms, peak, hits, lufs, frequencies, power, bands, container,
                  (frame, channel) if peak else None)


def tonal_peaks(report: Report, count: int=2) -> list[float]:
    """Dominant local maxima over one stationary selection, independent of Welch."""
    from scipy.signal import find_peaks
    n=len(report.samples)
    if not 1<=count<=2 or n<report.rate or n>min(report.rate*8,2_000_000):
        raise ValueError("Chọn đoạn ổn định dài từ 1 đến 8 giây.")
    taper=np.hanning(n)
    power=np.zeros(n//2+1)
    for x in report.samples.T:
        power+=np.abs(np.fft.rfft(x*taper))**2
    peaks,_=find_peaks(power,height=power.max()*.01,distance=3)
    return [float(i*report.rate/n) for i in sorted(peaks,key=lambda k:-power[k])[:count]]
