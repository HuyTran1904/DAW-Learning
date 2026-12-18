"""Four-beat MIDI onset comparisons. No microphone or persistent learner data."""
from collections import Counter
from dataclasses import dataclass
from io import BytesIO
from math import floor, isfinite

import numpy as np
import soundfile as sf

from .lesson_audio import Bar, RATE
from .midi_reference import NoteEvent


@dataclass(frozen=True)
class Beat:
    number: int
    time: float
    target: tuple[int, ...]
    played: tuple[int, ...]
    missing: tuple[int, ...]
    extra: tuple[int, ...]
    offsets_ms: tuple[float, ...]


@dataclass(frozen=True)
class Comparison:
    beats: tuple[Beat, ...]
    outside: int
    period: float
    origin: float

    @property
    def matched(self) -> int:
        return sum(not b.missing and not b.extra for b in self.beats)


def compare(bar: Bar, events: list[NoteEvent], bpm: float, origin: float) -> Comparison:
    """Assign onsets to the nearest beat. Ties belong to the later beat."""
    if len(bar) != 4 or not 40 <= bpm <= 240 or not isfinite(origin) or origin < 0:
        raise ValueError("Chọn bốn phách, tempo 40–240 BPM và mốc đầu hợp lệ.")
    period = 60 / bpm
    groups: list[list[NoteEvent]] = [[] for _ in bar]
    outside = 0
    for event in events:
        if not event.pressed:
            continue
        position = (event.seconds-origin)/period
        if not -.5 <= position < 3.5:
            outside += 1
            continue
        group = groups[floor(position+.5)]
        group.append(event)
        if len(group) > 32:
            raise ValueError("Hơn 32 đầu nốt trong một phách. Kiểm tra tempo và chọn riêng bè cần so.")
    if not any(groups):
        raise ValueError("Không có đầu nốt trong bốn phách. Kiểm tra kênh MIDI, tempo và mốc đầu.")
    rows = []
    for index, target in enumerate(bar):
        time = origin + index*period
        ordered = sorted(groups[index], key=lambda e: (e.seconds, e.midi))
        played = tuple(e.midi for e in ordered)
        delta = Counter(target)
        delta.subtract(played)
        rows.append(Beat(index+1, time, target, played, tuple(delta.elements()),
                         tuple((-delta).elements()), tuple((e.seconds-time)*1000 for e in ordered)))
    return Comparison(tuple(rows), outside, period, origin)


def preview(result: Comparison) -> tuple[bytes, bytes]:
    """Synthesize both sequences with identical timbre, duration per note and gain."""
    lead = min(result.origin, result.period/2)
    length = round((lead+4*result.period)*RATE)
    t = np.arange(round(.4*result.period*RATE))/RATE
    envelope = np.minimum(1., np.minimum(t, t[-1]-t)*100)
    clips = [np.zeros(length), np.zeros(length)]
    for beat in result.beats:
        for channel, notes in enumerate((beat.target, beat.played)):
            for index, note in enumerate(notes):
                offset = beat.offsets_ms[index]/1000 if channel else 0.
                start = round((lead+(beat.number-1)*result.period+offset)*RATE)
                hz = 440 * 2**((note-69)/12)
                if hz >= RATE/2:
                    raise ValueError("Nốt vượt dải phát của mẫu 16 kHz. So số MIDI trong bảng và nghe trên DAW.")
                clips[channel][start:start+len(t)] += np.sin(2*np.pi*hz*t)*envelope
    gain = .55/max(1., *(float(np.max(abs(x))) for x in clips))

    def encode(signal: np.ndarray) -> bytes:
        buf = BytesIO()
        sf.write(buf, signal*gain, RATE, format="WAV", subtype="PCM_16")
        return buf.getvalue()

    return encode(clips[0]), encode(clips[1])
