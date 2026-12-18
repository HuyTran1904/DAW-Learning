"""Short polyphonic synth exercises. All sound is generated locally."""
from dataclasses import asdict, dataclass
from functools import lru_cache
from io import BytesIO, StringIO
import csv
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

RATE = 44100
SHAPES = ("Sin", "Tam giác", "Vuông", "Răng cưa")
LAYER_MODES = ("Tắt", "Cả câu", "Nửa sau")


@dataclass(frozen=True)
class Patch:
    wave: str = "Răng cưa"
    cutoff: int = 3200
    attack: int = 10
    decay: int = 120
    sustain: int = 55
    release: int = 160
    layer: str = "Tắt"
    shape: str = "Tam giác"
    octave: int = 1
    cents: int = 7
    level: int = -9

    def __post_init__(self) -> None:
        if self.wave not in SHAPES or self.shape not in SHAPES or self.layer not in LAYER_MODES:
            raise ValueError("Chọn dạng sóng và chế độ lớp âm trong danh sách.")
        for x, low, high in ((self.cutoff, 100, 12000), (self.attack, 2, 800), (self.decay, 5, 1000),
                             (self.sustain, 0, 100), (self.release, 5, 1500), (self.octave, -1, 1),
                             (self.cents, -25, 25), (self.level, -30, 0)):
            if type(x) is not int or not low <= x <= high:
                raise ValueError("Thông số âm thanh vượt phạm vi cho phép.")


PRESETS = {
    "Âm gốc": Patch(),
    "Bass ngắn": Patch("Vuông", 650, 4, 100, 18, 65),
    "Pad dài": Patch("Răng cưa", 2400, 330, 450, 73, 950, "Cả câu", "Tam giác", 0, -8, -6),
    "Thêm lớp ở nửa sau": Patch(layer="Nửa sau"),
}


def settings(a: Patch, b: Patch) -> bytes:
    return json.dumps({"format": "synth/1", "A": asdict(a), "B": asdict(b)}, ensure_ascii=False,
                      sort_keys=True, indent=2).encode()


def restore(data: bytes) -> tuple[Patch, Patch]:
    if len(data) > 4096:
        raise ValueError("Tệp âm sắc vượt 4 KiB.")
    try:
        obj = json.loads(data.decode("utf-8-sig"))
        if (not isinstance(obj, dict) or set(obj) != {"format", "A", "B"} or obj["format"] != "synth/1"
                or any(not isinstance(obj[k], dict) or set(obj[k]) != set(asdict(Patch())) for k in "AB")):
            raise ValueError
        return Patch(**obj["A"]), Patch(**obj["B"])
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError("Không đọc được âm sắc. Chọn synth.json nguyên vẹn trong gói.") from exc


@dataclass(frozen=True, order=True)
class Note:
    start: float
    stop: float
    pitch: int
    velocity: int


def demo() -> tuple[Note, ...]:
    # Repeat the same two-bar phrase so the second layer can be isolated.
    return tuple(Note(offset+t, offset+t+d, pitch, velocity)
                 for offset in (0., 4.)
                 for t, d, pitches, velocity in ((0., .22, (36,), 104), (.5, .22, (43,), 90),
                                                 (1., .22, (45,), 100), (1.5, .22, (43,), 90),
                                                 (2., 1., (60, 64, 67), 82), (3., 1., (55, 59, 62), 82))
                 for pitch in pitches)


def demo_midi() -> bytes:
    import mido

    song = mido.MidiFile(type=0, ticks_per_beat=500)
    track = song.add_track("Synth")
    track.append(mido.MetaMessage("set_tempo", tempo=500000))
    track.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    events = [(round(t*1000), vel, n.pitch) for n in demo() for t, vel in ((n.start, n.velocity), (n.stop, 0))]
    last = 0
    for tick, velocity, pitch in sorted(events):
        track.append(mido.Message("note_on" if velocity else "note_off", note=pitch,
                                  velocity=velocity, time=tick-last))
        last = tick
    output = BytesIO()
    song.save(file=output)
    return output.getvalue()


def _check(notes: tuple[Note, ...]) -> None:
    if not 1 <= len(notes) <= 128:
        raise ValueError("Chọn một câu có từ 1 đến 128 nốt, không tính kênh trống 10.")
    if any(not 0 <= n.start < n.stop <= 16.00001 or n.stop-n.start < .002-1e-8
           or type(n.pitch) is not int or not 24 <= n.pitch <= 96
           or type(n.velocity) is not int or not 1 <= n.velocity <= 127 for n in notes):
        raise ValueError("Dùng nốt MIDI 24–96, dài ít nhất 2 ms, kết thúc trong 16 giây.")
    if sum(n.stop-n.start for n in notes) > 96:
        raise ValueError("Tổng thời lượng các nốt vượt 96 giây. Tách bớt bè hoặc rút ngắn câu.")


def read_midi(data: bytes) -> tuple[Note, ...]:
    from .midi_reference import KeyEvent, midi_performances

    notes = []
    for voice, events in midi_performances(data).items():
        if voice.channel == 9:
            continue
        held: dict[int, KeyEvent] = {}
        for e in events:
            if not isinstance(e, KeyEvent):
                continue
            if e.pressed:
                if e.midi in held:
                    raise ValueError("Hai nốt cùng cao độ chồng nhau trên một bè. Tách hoặc rút ngắn nốt.")
                held[e.midi] = e
            elif e.midi in held:
                first = held.pop(e.midi)
                notes.append(Note(first.seconds, e.seconds, e.midi, first.velocity))
        if held:
            raise ValueError("Có nốt thiếu sự kiện nhả phím. Xuất lại MIDI đầy đủ.")
    sequence = tuple(sorted(notes))
    _check(sequence)
    return sequence


@lru_cache(maxsize=128)
def _table(shape: str, partials: int) -> np.ndarray:
    # Create one period, excluding harmonics too high for this note.
    spectrum = np.zeros(4097, dtype=complex)
    h = np.arange(1, partials+1)
    if shape == "Sin":
        h = h[:1]
    if shape in ("Tam giác", "Vuông"):
        h = h[h % 2 == 1]
    spectrum[h] = -1j/h
    if shape == "Tam giác":
        spectrum[h] *= (-1.)**((h-1)//2)/h
    table = np.fft.irfft(spectrum)
    return table/np.max(abs(table))


def oscillator(shape: str, hz: float, size: int) -> np.ndarray:
    table = _table(shape, min(128, int(.47*RATE/hz)))
    phase = np.arange(size)*(hz*len(table)/RATE)
    base = phase.astype(np.int64)
    frac = phase-base
    return table[base % len(table)]*(1-frac)+table[(base+1) % len(table)]*frac


def envelope(patch: Patch, held: int) -> np.ndarray:
    attack = round(patch.attack*RATE/1000)
    decay = round(patch.decay*RATE/1000)
    release = round(patch.release*RATE/1000)
    # A short note releases from its current level, even during the attack.
    index = np.arange(held+1)
    amp = np.interp(index, [0, attack, attack+decay], [0., 1., patch.sustain/100])
    return np.concatenate((amp[:-1], np.linspace(amp[-1], 0., release+1)))


def _layers(patch: Patch, notes: tuple[Note, ...], size: int, midpoint: float) -> np.ndarray:
    tracks = np.zeros((2, size))
    for note in notes:
        start = round(note.start*RATE)
        curve = envelope(patch, round(note.stop*RATE)-start)*(note.velocity/127)
        hz = 440*2**((note.pitch-69)/12)
        stop = start+len(curve)
        tracks[0, start:stop] += oscillator(patch.wave, hz, len(curve))*curve
        if patch.layer == "Cả câu" or (patch.layer == "Nửa sau" and note.start >= midpoint-1e-8):
            freq = hz*2**(patch.octave+patch.cents/1200)
            tracks[1, start:stop] += oscillator(patch.shape, freq, len(curve))*curve*10**(patch.level/20)
    return sosfilt(butter(2, patch.cutoff, fs=RATE, output="sos"), tracks, axis=1)


def _wav(audio: np.ndarray) -> bytes:
    out = BytesIO()
    sf.write(out, audio, RATE, format="WAV", subtype="PCM_24")
    return out.getvalue()


@dataclass(frozen=True)
class Session:
    notes: tuple[Note, ...]
    patches: tuple[Patch, Patch]
    tracks: np.ndarray
    gains: tuple[float, float]
    midpoint: float

    def pair(self, part: str = "Mix") -> tuple[bytes, bytes]:
        sides = self.tracks.sum(axis=1) if part == "Mix" else self.tracks[:, ("Main", "Layer").index(part)]
        return _wav(sides[0]), _wav(sides[1])


def render(notes: tuple[Note, ...], a: Patch, b: Patch, balance: bool = True) -> Session:
    _check(notes)
    end = max(n.stop for n in notes)
    midpoint = end/2
    size = round(end*RATE)+round(max(a.release, b.release)*RATE/1000)+round(.04*RATE)
    tracks = np.stack([_layers(p, notes, size, midpoint) for p in (a, b)])
    rms = np.sqrt(np.mean(tracks.sum(axis=1)**2, axis=1))
    gains = np.ones(2)
    if balance and np.min(rms) > 0:
        gains = np.min(rms)/rms
    tracks *= gains[:, None, None]
    peak = max(float(np.max(abs(tracks))), float(np.max(abs(tracks.sum(axis=1)))))
    scale = .8/max(peak, 1e-9)
    tracks *= scale
    return Session(notes, (a, b), tracks, (float(gains[0]*scale), float(gains[1]*scale)), midpoint)


@dataclass(frozen=True)
class Measure:
    rms: float
    peak: float
    high_percent: float | None
    first_ms: float | None
    last_ms: float | None


def measure(x: np.ndarray) -> Measure:
    from scipy.signal import welch

    peak = float(np.max(abs(x)))
    if not peak:
        return Measure(0., 0., None, None, None)
    bins, power = welch(x, RATE, nperseg=min(4096, len(x)), detrend=False)
    fraction = float(100*power[bins >= 2000].sum()/power.sum()) if power.sum() else None
    active = np.flatnonzero(abs(x) >= peak*.01)
    return Measure(float(np.sqrt(np.mean(x*x))), peak, fraction,
                   round(1000*int(active[0])/RATE, 2), round(1000*int(active[-1])/RATE, 2))


def package(session: Session) -> bytes:
    out = BytesIO()
    text = StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(("start_s", "stop_s", "midi", "velocity"))
    for n in session.notes:
        writer.writerow((round(n.start, 7), round(n.stop, 7), n.pitch, n.velocity))
    with ZipFile(out, "w") as z:
        def add(name: str, content: bytes) -> None:
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)

        add("synth.json", settings(*session.patches))
        add("notes.csv", text.getvalue().encode("utf-8-sig"))
        if session.notes == demo():
            add("Synth.mid", demo_midi())
        for part in ("Mix", "Main", "Layer"):
            for side, audio in zip("AB", session.pair(part)):
                add(f"{side}/{part}.wav", audio)
        add("Huong-dan.txt", (
            "WAV mono 44,1 kHz PCM24. Đặt Main.wav và Layer.wav của cùng bản ở giây 0, giữ gain. "
            "Tắt normalize và so tổng hai bè với Mix.wav. Không bật Mix cùng hai bè.\n"
            f"Mốc nửa câu {session.midpoint:.6f} s. Hệ số xuất A {session.gains[0]:.8f}, B {session.gains[1]:.8f}. "
            "Lớp tắt sẽ xuất WAV im lặng. Hai lớp dùng chung ADSR và bộ lọc.\n"
            "Nạp synth.json để mở lại hai âm sắc. Nếu dùng MIDI riêng, giữ lại tệp gốc. "
            "Kiểm tra nốt đầu và đuôi cuối với notes.csv. Không mô phỏng pedal hay pitch bend."
        ).encode("utf-8-sig"))
    return out.getvalue()


@dataclass(frozen=True)
class Isolated:
    note: Note
    held_frames: int
    curves: np.ndarray
    clips: tuple[bytes, bytes]
    extra: tuple[bool, bool]

    def trace(self) -> dict[str, np.ndarray]:
        # Preserve peaks and the note-off even when decimating long notes.
        points = np.unique(np.r_[np.arange(0, self.curves.shape[1], max(1, self.curves.shape[1]//500)),
                                 self.held_frames, np.argmax(self.curves, axis=1), self.curves.shape[1]-1])
        return {"Thời gian (ms)": points*1000/RATE, "A": self.curves[0, points]*100,
                "B": self.curves[1, points]*100}


def isolate(session: Session, index: int, hold_ms: int | None = None) -> Isolated:
    """Re-trigger one note, preserving its original layer eligibility and velocity."""
    if type(index) is not int or not 0 <= index < len(session.notes):
        raise ValueError("Chọn nốt trong câu đang phát.")
    note = session.notes[index]
    if hold_ms is not None and (type(hold_ms) is not int or not 2 <= hold_ms <= 4000):
        raise ValueError("Thử thời lượng giữ từ 2 đến 4000 ms.")
    held = (round(note.stop*RATE)-round(note.start*RATE) if hold_ms is None else round(hold_ms*RATE/1000))
    curves = [envelope(p, held) for p in session.patches]
    size = max(map(len, curves))+round(.04*RATE)
    single = Note(0., held/RATE, note.pitch, note.velocity)
    boundary = session.midpoint-note.start
    sounds = np.stack([_layers(p, (single,), size, boundary) for p in session.patches])
    extra = (bool(sounds[0, 1].any()), bool(sounds[1, 1].any()))
    mix = sounds.sum(axis=1)
    mix *= .8/max(1e-9, float(np.max(abs(mix))))
    padded = np.stack([np.pad(x, (0, size-len(x))) for x in curves])
    return Isolated(note, held, padded, (_wav(mix[0]), _wav(mix[1])), extra)
