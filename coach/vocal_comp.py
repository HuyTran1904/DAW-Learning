"""Local, sample-aligned comping of two short takes with reversible edits."""
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO, StringIO
import csv
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import soundfile as sf

from .audio import MAX_AUDIO_BYTES, validate_wave_stream


@dataclass(frozen=True)
class Session:
    rate: int
    a: np.ndarray
    b: np.ndarray
    bed: np.ndarray | None
    hashes: tuple[str, str]

    @property
    def duration_ms(self) -> int:
        return len(self.a)*1000//self.rate

    def frame(self, ms: int) -> int:
        return round(ms*self.rate/1000)


@dataclass(frozen=True)
class Cut:
    ms: int
    fade_ms: int

    def bounds(self, session: Session) -> tuple[int, int]:
        count = session.frame(self.fade_ms)
        left = session.frame(self.ms)-count//2
        return left, left+count


@dataclass(frozen=True)
class Plan:
    first: str
    cuts: tuple[Cut, ...]

    def validate(self, session: Session) -> None:
        if self.first not in ("A", "B") or not 1 <= len(self.cuts) <= 4:
            raise ValueError("Chọn take đầu A hoặc B và từ một đến bốn điểm nối.")
        previous = 0
        for cut in self.cuts:
            if (type(cut.ms) is not int or not 1 <= cut.ms < session.duration_ms
                    or type(cut.fade_ms) is not int or not 0 <= cut.fade_ms <= 100):
                raise ValueError("Điểm nối phải nằm trong câu, độ dài crossfade từ 0 đến 100 ms.")
            left, right = cut.bounds(session)
            if left <= previous or right >= len(session.a):
                raise ValueError("Xếp mốc tăng dần, cách hai đầu câu và không để các vùng fade chồng nhau.")
            previous = right

    def source(self, segment: int) -> str:
        return "AB"[int(self.first == "B") ^ (segment % 2)]

    def recipe(self, session: Session) -> bytes:
        self.validate(session)
        return json.dumps({"format": "vocal-comp/1", "sources": session.hashes,
                           **asdict(self)}, indent=2).encode()


def restore(session: Session, data: bytes) -> Plan:
    if len(data) > 4096:
        raise ValueError("Tệp mốc vượt 4 KiB.")
    try:
        obj = json.loads(data.decode("utf-8-sig"))
        if (not isinstance(obj, dict) or set(obj) != {"format", "sources", "first", "cuts"}
                or obj["format"] != "vocal-comp/1" or not isinstance(obj["cuts"], list)):
            raise ValueError
        plan = Plan(obj["first"], tuple(Cut(**row) for row in obj["cuts"]))
    except (ValueError, TypeError, RecursionError) as exc:
        raise ValueError("Không đọc được mốc. Dùng comp.json từ gói đã tải.") from exc
    if obj["sources"] != list(session.hashes):
        raise ValueError("Hai take khác nguồn hoặc sai thứ tự A/B. Chọn lại đúng hai tệp ban đầu.")
    plan.validate(session)
    return plan


def _decode(data: bytes) -> tuple[int, np.ndarray]:
    if len(data) > MAX_AUDIO_BYTES:
        raise ValueError("Mỗi tệp tối đa 32 MiB.")
    try:
        with sf.SoundFile(BytesIO(data)) as f:
            rate = f.samplerate
            if f.format not in ("WAV", "WAVEX", "FLAC") or f.channels not in (1, 2):
                raise ValueError("Dùng WAV hoặc FLAC mono hay stereo.")
            if not 8000 <= rate <= 96000 or not rate <= f.frames <= rate*15:
                raise ValueError("Xuất một câu dài 1–15 giây ở 8–96 kHz.")
            if f.format != "FLAC":
                validate_wave_stream(BytesIO(data))
            x = f.read(dtype="float64", always_2d=True)
            if len(x) != f.frames or not np.isfinite(x).all() or np.max(abs(x)) > 1:
                raise ValueError("Dữ liệu bị thiếu hoặc vượt toàn thang. Kiểm tra mức xuất trong DAW.")
            return rate, x
    except sf.LibsndfileError as exc:
        raise ValueError("Không đọc được tệp âm thanh. Xuất lại WAV hoặc FLAC.") from exc


def load(a: bytes, b: bytes, bed: bytes | None = None) -> Session:
    rate, first = _decode(a)
    rate_b, second = _decode(b)
    if rate != rate_b or first.shape != second.shape:
        raise ValueError("Hai take cần cùng tần số lấy mẫu, số kênh và số khung mẫu. Xuất cùng vùng Playlist.")
    backing = None
    if bed is not None:
        bed_rate, backing = _decode(bed)
        if bed_rate != rate or len(backing) != len(first):
            raise ValueError("Nhạc nền cần cùng tần số lấy mẫu và độ dài với hai take.")
    return Session(rate, first, second, backing, (sha256(a).hexdigest(), sha256(b).hexdigest()))


def wav(x: np.ndarray, rate: int, subtype: str = "PCM_24") -> bytes:
    out = BytesIO()
    sf.write(out, x, rate, format="WAV", subtype=subtype)
    return out.getvalue()


def demo() -> tuple[bytes, bytes, bytes]:
    """A synthetic voiced phrase with short gaps and a simple backing."""
    rate = 24000
    t = np.arange(rate*6)/rate
    rng = np.random.default_rng(927)
    takes = []
    for i in range(2):
        x = rng.normal(0, .0004, len(t))
        for j, hz in enumerate((220, 261.6256, 293.665, 246.942)):
            local = t-(j*1.5+.055+i*.012)
            gain = np.clip(np.minimum(local, 1.39-local)/.07, 0, 1)
            phase = 2*np.pi*hz*local*(1+.002*i)+.23*np.sin(2*np.pi*5*local)+i
            x += (.24+.04*((i+j)%2))*gain*(np.sin(phase)+.34*np.sin(2*phase)+.16*np.sin(3*phase))
        takes.append(wav(x, rate))
    bed = .12*np.sin(2*np.pi*110*t)*np.exp(-3*(t%.5))+.055*np.sin(2*np.pi*165*t)
    return takes[0], takes[1], wav(bed, rate)


def render(session: Session, plan: Plan, *, hard: bool = False) -> np.ndarray:
    plan.validate(session)
    tracks = {"A": session.a, "B": session.b}
    current = tracks[plan.first]
    result = np.empty_like(current)
    last = 0
    for i, cut in enumerate(plan.cuts):
        following = tracks[plan.source(i+1)]
        left, right = cut.bounds(session) if not hard else (session.frame(cut.ms),)*2
        result[last:left] = current[last:left]
        if right > left:
            w = np.linspace(0., 1., right-left)[:, None]
            result[left:right] = current[left:right]*(1-w)+following[left:right]*w
        last, current = right, following
    result[last:] = current[last:]
    return result


def quiet_point(session: Session, plan: Plan, index: int) -> tuple[int, float, float]:
    """Minimize joint RMS over 20 ms, using only valid positions within ±80 ms."""
    plan.validate(session)
    cut = plan.cuts[index]
    width = session.frame(10)
    lo = max(0, session.frame(cut.ms-80)-width)
    hi = min(len(session.a), session.frame(cut.ms+80)+width)
    energy = np.mean(session.a[lo:hi]**2+session.b[lo:hi]**2, axis=1)/2
    cumulative = np.r_[0., np.cumsum(energy)]
    scores = {}
    for ms in range(cut.ms-80, cut.ms+81):
        candidate = Plan(plan.first, plan.cuts[:index]+(Cut(ms, cut.fade_ms),)+plan.cuts[index+1:])
        try:
            candidate.validate(session)
        except ValueError:
            continue
        center = session.frame(ms)-lo
        left, right = max(0, center-width), min(len(energy), center+width)
        scores[ms] = (cumulative[right]-cumulative[left])/(right-left)
    best = min(scores, key=lambda m: (scores[m], abs(m-cut.ms)))
    return best, float(np.sqrt(scores[cut.ms])), float(np.sqrt(scores[best]))


def jump(x: np.ndarray, frame: int) -> float:
    """Largest adjacent-sample change across channels at a single boundary."""
    return float(np.max(abs(x[frame]-x[frame-1])))


def preview(session: Session, plan: Plan, index: int, mode: str, bed_db: int | None = None
            ) -> tuple[float, bytes, bytes]:
    plan.validate(session)
    if mode not in ("takes", "fade", "A", "B"):
        raise ValueError("Chọn một cặp nghe.")
    center = session.frame(plan.cuts[index].ms)
    start, end = max(0, center-session.rate), min(len(session.a), center+session.rate)
    if mode == "takes":
        pair = (session.a, session.b)
    else:
        first = render(session, plan, hard=True) if mode == "fade" else (session.a if mode == "A" else session.b)
        pair = (first, render(session, plan))
    return _loop(session, start, end, pair, bed_db)


def _loop(session: Session, start: int, end: int, pair: tuple[np.ndarray, np.ndarray],
          bed_db: int | None) -> tuple[float, bytes, bytes]:
    left, right = (x[start:end].copy() for x in pair)
    if bed_db is not None:
        if session.bed is None or not -30 <= bed_db <= 0:
            raise ValueError("Cần nhạc nền và mức từ −30 đến 0 dB.")
        bed = session.bed[start:end]*10**(bed_db/20)
        left, right = left+bed, right+bed
    gain = .94/max(.94, float(np.max(abs(left))), float(np.max(abs(right))))
    fade = np.linspace(0., 1., session.frame(5))[:, None]
    for x in (left, right):
        x[:len(fade)] *= fade
        x[-len(fade):] *= fade[::-1]
    return start/session.rate, wav(left*gain, session.rate, "PCM_16"), wav(right*gain, session.rate, "PCM_16")


def package(session: Session, plan: Plan) -> bytes:
    result = render(session, plan)
    raw = render(session, plan, hard=True)
    text = StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(("from_take", "to_take", "time_ms", "rate_hz", "center_frame", "fade_ms",
                     "start_frame", "end_exclusive", "hard_jump", "comp_jump"))
    for i, cut in enumerate(plan.cuts):
        frame = session.frame(cut.ms)
        writer.writerow((plan.source(i), plan.source(i+1), cut.ms, session.rate, frame, cut.fade_ms,
                         *cut.bounds(session), jump(raw, frame), jump(result, frame)))
    out = BytesIO()
    with ZipFile(out, "w") as z:
        for name, content in (("Comp.wav", wav(result, session.rate)),
                              ("markers.csv", text.getvalue().encode("utf-8-sig")),
                              ("comp.json", plan.recipe(session)),
                              ("Huong-dan.txt", (
                                "Đặt Comp.wav ở cùng gốc thời gian với hai take. Giữ gain, tắt normalize. "
                                "Bản ghép PCM24 không chứa nhạc nền.\n"
                                "Mốc khung mẫu tính từ 0. Crossfade tuyến tính từ start_frame đến trước end_exclusive. "
                                "Hai cột jump là độ chênh biên độ tại hai mẫu sát tâm, không kết luận có click.\n"
                                "Lặp một giây trước và sau mỗi mốc. So phụ âm, hơi thở và mức nền khi solo rồi bật beat. "
                                "Để mở lại, chọn đúng hai take theo thứ tự và nạp comp.json.").encode("utf-8-sig"))):
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    return out.getvalue()


@dataclass(frozen=True)
class Difference:
    start: int
    stop: int
    worst: int
    channel: int
    peak: float
    rms: float


@dataclass(frozen=True)
class Recheck:
    reference: np.ndarray
    actual: np.ndarray
    rate: int
    whole: Difference
    cuts: tuple[Difference, ...]

    def clips(self, session: Session, frame: int) -> tuple[float, bytes, bytes]:
        if not 0 <= frame < len(self.actual) or self.rate != session.rate:
            raise ValueError("Mốc nghe nằm ngoài bản ghép.")
        return _loop(session, max(0, frame-self.rate), min(len(self.actual), frame+self.rate),
                     (self.reference, self.actual), None)

    def csv(self) -> bytes:
        out = StringIO(newline="")
        writer = csv.writer(out)
        writer.writerow(("region", "rate_hz", "start_frame", "stop_exclusive", "peak_frame",
                         "peak_s", "channel", "peak_difference", "rms_difference"))
        for i, row in enumerate((self.whole, *self.cuts)):
            writer.writerow((i or "all", self.rate, row.start, row.stop,
                             row.worst if row.peak else None, round(row.worst/self.rate, 7) if row.peak else None,
                             row.channel+1 if row.peak else None, row.peak, row.rms))
        return out.getvalue().encode("utf-8-sig")


def recheck(session: Session, plan: Plan, data: bytes) -> Recheck:
    rate, actual = _decode(data)
    if rate != session.rate or session.a.shape != actual.shape:
        raise ValueError("Bản đối chiếu cần cùng độ dài, số kênh và tần số lấy mẫu với bản ghép.")
    # Compare against the exported PCM24, including its quantization.
    _, reference = _decode(wav(render(session, plan), rate))
    delta = actual-reference

    def measure(left: int, right: int) -> Difference:
        clip = delta[left:right]
        frame, channel = divmod(int(np.argmax(abs(clip))), clip.shape[1])
        return Difference(left, right, left+frame, channel, float(abs(clip[frame, channel])),
                          float(np.sqrt(np.mean(clip**2))))

    width = session.frame(100)
    centers = [session.frame(c.ms) for c in plan.cuts]
    windows = tuple(measure(max(0, center-width), min(len(actual), center+width)) for center in centers)
    return Recheck(reference, actual, rate, measure(0, len(actual)), windows)
