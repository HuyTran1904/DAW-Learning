"""Read-only listening checks for an explicitly selected MIDI voice."""
from dataclasses import dataclass
from math import isfinite

import numpy as np

from .beat_lab import RATE, _sounds, _wav
from .harmony import NOTE_NAMES
from .midi_reference import KeyEvent, PedalEvent

Event = KeyEvent | PedalEvent

# Exact pitch-class sets only. Omissions and inferred roots are deliberately excluded.
QUALITIES = {
    "": (0,4,7), "m": (0,3,7), "6": (0,4,7,9), "m6": (0,3,7,9),
    "maj7": (0,4,7,11), "m7": (0,3,7,10), "7": (0,4,7,10),
    "add9": (0,2,4,7), "maj9": (0,2,4,7,11), "m9": (0,2,3,7,10), "9": (0,2,4,7,10),
    "11": (0,2,4,5,7,10), "m11": (0,2,3,5,7,10), "maj11": (0,2,4,5,7,11),
    "13": (0,2,4,5,7,9,10), "m13": (0,2,3,5,7,9,10), "maj13": (0,2,4,5,7,9,11),
}


@dataclass(frozen=True)
class Chord:
    notes: tuple[int, ...]
    names: tuple[str, ...]
    pedal: bool


def chord_at(events: list[Event], time: float) -> Chord:
    if not isfinite(time) or time < 0:
        raise ValueError("Chọn mốc MIDI từ 0 giây.")
    active: set[int] = set()
    held: set[int] = set()
    pedal = False
    for event in events:
        if event.seconds > time + 1e-9:
            break
        if isinstance(event, PedalEvent):
            pedal = event.value >= 64
            if not pedal:
                held.clear()
        elif event.pressed:
            if event.midi in active:
                raise ValueError("Hai nốt cùng cao độ chồng nhau. Tách bè trước khi đọc hợp âm.")
            active.add(event.midi)
            held.discard(event.midi)
        elif event.midi in active:
            active.remove(event.midi)
            if pedal:
                held.add(event.midi)
    notes = tuple(sorted(active | held))
    if not notes or len(notes) > 16:
        raise ValueError("Chọn mốc có 1–16 nốt đang vang trên một bè hợp âm.")
    classes = {n % 12 for n in notes}
    names = tuple(NOTE_NAMES[root]+suffix for root in sorted(classes)
                  for suffix, pattern in QUALITIES.items() if {(n-root)%12 for n in classes} == set(pattern))
    return Chord(notes, names, bool(held))


def chord_clips(first: Chord, second: Chord) -> tuple[bytes, bytes]:
    """Same chord sequence with and without its lowest note."""
    t = np.arange(RATE)/RATE
    env = .22*np.minimum(1,t*60)*np.minimum(1,(1-t)*15)
    def render(skip: int) -> bytes:
        parts = []
        for chord in (first, second):
            signal = np.zeros_like(t)
            for note in chord.notes[skip:]:
                if not 16 <= note <= 108:
                    raise ValueError("Mẫu nghe hỗ trợ MIDI 16–108. Kiểm tra nốt ngoài khoảng trong Piano roll.")
                signal += np.sin(2*np.pi*440*2**((note-69)/12)*t)
            parts.append(signal*env/len(chord.notes))
        return _wav(np.concatenate(parts))
    return render(0), render(1)


@dataclass(frozen=True)
class Hat:
    start: float
    length: float | None
    velocity: int


@dataclass(frozen=True)
class HatBar:
    hits: tuple[Hat, ...]
    gaps_ms: tuple[float, ...]
    clips: tuple[bytes, bytes]


def hat_bar(events: list[Event], bpm: float, start: float, midi: int, beat: int) -> HatBar:
    if not (40 <= bpm <= 240 and 0 <= start <= 36000 and 0 <= midi <= 127 and beat in range(4)):
        raise ValueError("Kiểm tra BPM 40–240, đầu ô nhịp, nốt và phách.")
    period = 60/bpm
    times = [e for e in events if isinstance(e, KeyEvent) and e.midi == midi]
    hits = []
    for i, event in enumerate(times):
        pos = round((event.seconds-start)/period, 9)
        if not event.pressed or not 0 <= pos < 4:
            continue
        following = times[i+1] if i+1 < len(times) else None
        length = (following.seconds-event.seconds if following and not following.pressed
                  and following.seconds > event.seconds else None)
        hits.append(Hat(pos*period, length, event.velocity))
    if not 2 <= len(hits) <= 128:
        raise ValueError("Cần 2–128 lần gõ nốt hi-hat đã chọn trong ô nhịp.")
    selected = [h for h in hits if beat <= round(h.start/period,9) < beat+1]
    if not selected:
        raise ValueError("Phách này không có hi-hat. Chọn phách khác để thử chia đều.")
    altered = [h for h in hits if h not in selected]
    altered.extend(Hat((beat+i/4)*period, None, selected[i%len(selected)].velocity) for i in range(4))
    kick, clap, hat, _ = _sounds()

    def render(notes: list[Hat]) -> bytes:
        output = np.zeros(round(4*period*RATE))
        def add(sound: np.ndarray, seconds: float, gain: float) -> None:
            index = round(seconds*RATE)
            part = output[index:index+len(sound)]
            part += gain*sound[:len(part)]
        for i in range(4):
            add(kick if i%2==0 else clap, i*period, .65)
        for h in notes:
            add(hat, h.start, h.velocity/127)
        return _wav(output)
    return HatBar(tuple(hits), tuple((b.start-a.start)*1000 for a,b in zip(hits,hits[1:])),
                  (render(hits),render(altered)))
