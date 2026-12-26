"""Local measurements of key holds, note-on velocity and binary sustain."""
import csv
from dataclasses import dataclass, replace
from io import BytesIO, StringIO
from math import floor

import mido
import numpy as np
import soundfile as sf

from .keyboard_practice import Comparison
from .lesson_audio import Bar, RATE
from .midi_reference import KeyEvent, PedalEvent


@dataclass(frozen=True)
class Touch:
    beat: int
    start: float
    note: int
    velocity: int
    release: float | None
    pedal: bool | None
    end: float | None
    issue: str

    @property
    def hold_ms(self) -> float | None:
        return None if self.release is None else round((self.release-self.start)*1000, 2)

    @property
    def sustain_ms(self) -> float | None:
        if self.end is None or self.release is None or self.pedal is None:
            return None
        return round((self.end-self.release)*1000, 2)


def key_spans(events: list[KeyEvent | PedalEvent]) -> list[Touch]:
    """Read a single track/channel without imposing a metre. Beat 0 is unassigned."""
    keys: list[tuple[int, KeyEvent]] = []
    active: dict[int, list[int]] = {}
    ambiguous: set[int] = set()
    releases: dict[int, float] = {}
    ends: dict[int, float] = {}
    pedals: dict[int, bool] = {}
    pending: list[int] = []
    down: bool | None = None
    for index, e in enumerate(events):
        if isinstance(e, PedalEvent):
            down = e.value >= 64
            if not down:
                for key in pending:
                    ends[key] = e.seconds
                pending.clear()
        elif e.pressed:
            held = active.setdefault(e.midi, [])
            if held:
                ambiguous.update((held[-1], index))
            held.append(index)
            keys.append((index, e))
        elif active.get(e.midi):
            key = active[e.midi].pop()
            if key in ambiguous or e.seconds <= events[key].seconds:
                continue
            releases[key] = e.seconds
            if down is not None:
                pedals[key] = down
            if down:
                pending.append(key)
            else:
                ends[key] = e.seconds
    rows = []
    for key, event in keys:
        issue = ""
        if key in ambiguous:
            issue = "Nốt cùng cao độ chồng nhau"
        elif key not in releases:
            issue = "Thiếu mốc nhả phím hợp lệ"
        elif key not in ends:
            issue = "Thiếu mốc nhả pedal"
        elif key not in pedals:
            issue = "Chưa có CC64 lúc nhả phím"
        rows.append(Touch(0, event.seconds, event.midi, event.velocity,
                          releases.get(key), pedals.get(key), ends.get(key), issue))
    return sorted(rows, key=lambda row: (row.start, row.note))


def touches(events: list[KeyEvent | PedalEvent], result: Comparison) -> list[Touch]:
    """Apply the four-beat window after resolving pedal releases outside it."""
    rows: list[Touch] = []
    for row in key_spans(events):
        position = (row.start-result.origin)/result.period
        if -.5 <= position < 3.5:
            rows.append(replace(row, beat=floor(position+.5)+1))
    return rows


def touch_csv(rows: list[Touch]) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("beat", "start_s", "midi", "velocity", "release_s", "hold_ms",
                     "pedal_down_at_release", "sustain_ms", "issue"))
    for r in rows:
        writer.writerow((r.beat, round(r.start, 6), r.note, r.velocity,
                         round(r.release, 6) if r.release is not None else None,
                         r.hold_ms, None if r.pedal is None else int(r.pedal), r.sustain_ms, r.issue))
    return output.getvalue().encode("utf-8-sig")


def touch_preview(rows: list[Touch], result: Comparison, *, pedal: bool,
                  hold_ticks: int | None = None) -> tuple[bytes, bytes]:
    """Isolate velocity, key duration or sustain with common gain and original onsets."""
    if hold_ticks is not None and (pedal or not 1 <= hold_ticks <= 480):
        raise ValueError("Chọn độ dài mẫu trong một phách và tắt pedal.")
    if not rows or len(rows) > 128 or any(row.release is None for row in rows):
        raise ValueError("Cần mốc nhả rõ ràng cho từng nốt. Kiểm tra nốt chồng hoặc thiếu Note Off.")
    if pedal and any(row.end is None or row.pedal is None for row in rows):
        raise ValueError("Cần trạng thái CC64 khi nhả từng phím và mốc nhả pedal để so hai đoạn.")
    origin = max(0., result.origin-result.period/2)
    length = round((result.origin+4*result.period-origin)*RATE)
    tracks = np.zeros((2, length))
    for row in rows:
        hz = 440 * 2**((row.note-69)/12)
        if hz >= RATE/2:
            raise ValueError("Nốt vượt dải phát 16 kHz. Hãy nghe trong DAW.")
        start = round((row.start-origin)*RATE)
        for i in range(2):
            end = row.end if pedal and i else row.release
            if hold_ticks is not None and i == 0:
                end = row.start + result.period*hold_ticks/480
            assert end is not None
            stop = min(length, round((end-origin)*RATE))
            if stop-start < 3:
                raise ValueError("Nốt quá ngắn để nghe lại. Kiểm tra độ dài trong Piano roll.")
            t = np.arange(stop-start)/RATE
            ramp = np.minimum(1., np.minimum(t, t[-1]-t)*200)
            velocity = row.velocity if pedal or i or hold_ticks is not None else 80
            tracks[i, start:stop] += velocity/127 * ramp * np.sin(2*np.pi*hz*t)
    tracks *= .55 / max(1., float(np.max(abs(tracks))))

    def wav(signal: np.ndarray) -> bytes:
        stream = BytesIO()
        sf.write(stream, signal, RATE, format="WAV", subtype="PCM_16")
        return stream.getvalue()

    return wav(tracks[0]), wav(tracks[1])


def touch_example(bar: Bar) -> bytes:
    """120 BPM. Alternate velocities with a quarter-second hold and 125 ms sustain."""
    song = mido.MidiFile(type=0, ticks_per_beat=480)
    track = song.add_track("Piano")
    track.append(mido.MetaMessage("set_tempo", tempo=500000))
    for index, notes in enumerate(bar):
        track.append(mido.Message("control_change", control=64, value=127 if notes else 0,
                                  time=120 if index else 0))
        for note in notes:
            track.append(mido.Message("note_on", note=note, velocity=(100, 60, 80, 60)[index]))
        for i, note in enumerate(notes):
            track.append(mido.Message("note_off", note=note, velocity=0, time=0 if i else 240))
        track.append(mido.Message("control_change", control=64, value=0, time=120 if notes else 360))
    track.append(mido.MetaMessage("end_of_track", time=120))
    buf = BytesIO()
    song.save(file=buf)
    return buf.getvalue()
