"""Deterministic major ii–V–I voicings, local audio and MIDI exercises."""
from collections import Counter
from dataclasses import dataclass
from io import BytesIO, StringIO
import csv
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import soundfile as sf

KEYS = ("C", "D♭", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B")
SCALES = (
    "C D E F G A B", "D♭ E♭ F G♭ A♭ B♭ C", "D E F♯ G A B C♯", "E♭ F G A♭ B♭ C D",
    "E F♯ G♯ A B C♯ D♯", "F G A B♭ C D E", "F♯ G♯ A♯ B C♯ D♯ E♯", "G A B C D E F♯",
    "A♭ B♭ C D♭ E♭ F G", "A B C♯ D E F♯ G♯", "B♭ C D E♭ F G A", "B C♯ D♯ E F♯ G♯ A♯",
)
RATE = 24000
PPQ = 960
VOICES = ("Bass", "Bè thấp", "Bè giữa", "Bè cao", "Bậc chín")
Chord = tuple[int, ...]
Phrase = tuple[Chord, ...]


@dataclass(frozen=True)
class Lesson:
    key: str = "C"
    bpm: int = 100
    ninths: bool = False

    def __post_init__(self) -> None:
        if self.key not in KEYS or type(self.bpm) is not int or not 60 <= self.bpm <= 150:
            raise ValueError("Chọn giọng trưởng và tempo từ 60 đến 150 BPM.")
        if type(self.ninths) is not bool:
            raise ValueError("Chọn bài dẫn bè hoặc thêm bậc chín.")

    @property
    def tempo(self) -> int:
        return round(60_000_000/self.bpm)

    @property
    def bar(self) -> float:
        return self.tempo*4/1_000_000

    def note(self, pitch: int) -> str:
        for offset, name in zip((0, 2, 4, 5, 7, 9, 11), SCALES[KEYS.index(self.key)].split()):
            if (pitch-KEYS.index(self.key)) % 12 == offset:
                return f"{name}{pitch//12-1}"
        return f"{KEYS[pitch%12]}{pitch//12-1}"

    def names(self, revised: bool) -> tuple[str, str, str]:
        tonic, second, _, _, fifth, _, _ = SCALES[KEYS.index(self.key)].split()
        if self.ninths and revised:
            return second+"m9", fifth+"9", tonic+"add9"
        return second+"m7", fifth+"7", tonic

    def chords(self, revised: bool) -> Phrase:
        shift = KEYS.index(self.key)
        if shift > 6:
            shift -= 12
        # The bass fixes each root. In B, F–E and B–C resolve in separate voices.
        notes = ((38, 53, 57, 60), (43, 59, 62, 65), (36, 52, 55, 60))
        if self.ninths or revised:
            notes = ((38, 53, 57, 60), (43, 53, 59, 62), (36, 52, 60, 67))
        return tuple(tuple(n+shift for n in chord+((extra,) if self.ninths and revised else ()))
                     for chord, extra in zip(notes, (64, 69, 74)))


def movement(chords: Phrase) -> int:
    return sum(abs(x-y) for a, b in zip(chords, chords[1:]) for x, y in zip(a[1:], b[1:]))


def _render(lesson: Lesson, chords: Phrase, voice: int | None = None) -> np.ndarray:
    samples = np.zeros(round(len(chords)*lesson.bar*RATE))
    for i, chord in enumerate(chords):
        start = round(i*lesson.bar*RATE)
        end = round((i+.875)*lesson.bar*RATE)
        t = np.arange(end-start)/RATE
        envelope = np.minimum(1., np.minimum(t, t[::-1])/.018)*np.exp(-.65*t)
        for j, note in enumerate(chord):
            if voice is None or voice == j:
                phase = 2*np.pi*440*2**((note-69)/12)*t
                samples[start:end] += envelope*(np.sin(phase)+.12*np.sin(2*phase))
    return samples


def _wav(audio: np.ndarray) -> bytes:
    out = BytesIO()
    sf.write(out, audio, RATE, format="WAV", subtype="PCM_16")
    return out.getvalue()


def listen(lesson: Lesson, a: Phrase, b: Phrase, voice: int | None = None) -> tuple[bytes, bytes]:
    pair = np.stack([_render(lesson, x, voice) for x in (a, b)])
    rms = np.sqrt(np.mean(pair**2, axis=1))
    for i in range(2):
        if rms[i]:
            pair[i] /= rms[i]
    pair *= .78/max(1., float(np.max(abs(pair))))
    return _wav(pair[0]), _wav(pair[1])


def midi(lesson: Lesson, revised: bool) -> bytes:
    import mido

    song = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    conductor = song.add_track("Tempo")
    conductor.append(mido.MetaMessage("set_tempo", tempo=lesson.tempo))
    conductor.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    conductor.append(mido.MetaMessage("end_of_track", time=12*PPQ))
    for i, notes in enumerate(zip(*lesson.chords(revised))):
        track = song.add_track(("Bass", "Lower", "Middle", "Upper", "Ninth")[i])
        for j, pitch in enumerate(notes):
            track.append(mido.Message("note_on", channel=i, note=pitch, velocity=84, time=PPQ//2 if j else 0))
            track.append(mido.Message("note_off", channel=i, note=pitch, velocity=0, time=7*PPQ//2))
        track.append(mido.MetaMessage("end_of_track", time=PPQ//2))
    out = BytesIO()
    song.save(file=out)
    return out.getvalue()


def package(lesson: Lesson) -> bytes:
    clips = listen(lesson, lesson.chords(False), lesson.chords(True))
    out = BytesIO()
    text = StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(("version", "bar", "seconds", "chord", "voice", "note", "midi"))
    with ZipFile(out, "w") as z:
        def add(name: str, data: bytes) -> None:
            z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)

        for revised, clip, version in zip((False, True), clips, "AB"):
            add(version+".mid", midi(lesson, revised))
            add(version+".wav", clip)
            for bar, chord in enumerate(lesson.chords(revised)):
                for voice, note in enumerate(chord):
                    writer.writerow((version, bar+1, round(bar*lesson.bar, 6), lesson.names(revised)[bar],
                                     VOICES[voice], lesson.note(note), note))
        add("notes.csv", text.getvalue().encode("utf-8-sig"))
        mode = "B thêm bậc chín, giữ các bè cũ" if lesson.ninths else "B đổi cách xếp ba bè trên"
        add("Huong-dan.txt", (f"{lesson.key} trưởng · {lesson.bpm} BPM · 4/4. {mode}.\n"
             "Đặt MIDI tại giây 0. Mỗi hợp âm dài một ô, nhả sau 3,5 phách. "
             "Solo Lower và Middle ở hai ô cuối rồi nghe lại cả nhóm. "
             "Đối chiếu số MIDI trong notes.csv nếu DAW đánh số quãng tám khác. "
             "WAV tổng hợp được cân RMS, âm sắc thực phụ thuộc nhạc cụ. "
             "Xuất ba ô kèm tempo để đối chiếu lại trong bài.").encode("utf-8-sig"))
    return out.getvalue()


@dataclass(frozen=True)
class Check:
    goal: Chord
    actual: Chord
    spread_ms: float | None

    @property
    def status(self) -> str:
        if not self.actual:
            return "Thiếu hợp âm"
        if self.goal == self.actual:
            return "Trùng nốt và quãng tám"
        if {n % 12 for n in self.goal} == {n % 12 for n in self.actual}:
            return "Cùng lớp cao độ, khác cách xếp"
        return "Khác thành phần nốt"

    @property
    def missing(self) -> Chord:
        return tuple((Counter(self.goal)-Counter(self.actual)).elements())

    @property
    def added(self) -> Chord:
        return tuple((Counter(self.actual)-Counter(self.goal)).elements())


def compare(lesson: Lesson, data: bytes, revised: bool) -> tuple[Check, ...]:
    from .midi_reference import KeyEvent, midi_performances

    attacks = sorted((e.seconds, e.midi) for events in midi_performances(data).values()
                     for e in events if isinstance(e, KeyEvent) and e.pressed)
    if not attacks or len(attacks) > 36:
        raise ValueError("Xuất riêng ba hợp âm, tối đa 12 nốt mỗi ô.")
    bars: list[list[tuple[float, int]]] = [[], [], []]
    for time, note in attacks:
        bar = round(time/lesson.bar)
        if bar not in range(3) or abs(time-bar*lesson.bar) > .15+1e-8:
            raise ValueError("Có nốt cách đầu ô hơn 150 ms hoặc ngoài ba ô. Kiểm tra tempo và điểm xuất.")
        bars[bar].append((time, note))
        if len(bars[bar]) > 12:
            raise ValueError("Một ô vượt 12 nốt. Tách giai điệu và trống trước khi xuất.")
    return tuple(Check(goal, tuple(sorted(n for _, n in group)),
                       round((group[-1][0]-group[0][0])*1000, 2) if group else None)
                 for goal, group in zip(lesson.chords(revised), bars))
