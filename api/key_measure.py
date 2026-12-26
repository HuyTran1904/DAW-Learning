"""Local MIDI observations. No track names, file contents or playback."""
from bisect import bisect_right
from hashlib import sha256

from .classroom import Model


class KeyRow(Model):
    track: int
    channel: int
    pitch: int
    start_ms: float
    velocity: int
    hold_ms: float | None
    sustain_ms: float | None
    bpm: float
    default_tempo: bool
    issue: str


class KeyReport(Model):
    digest: str
    ppq: int
    tempo_changes: int
    rows: list[KeyRow]


def measure_keys(data: bytes) -> KeyReport:
    from coach.keyboard_touch import key_spans
    from coach.midi_reference import performance_map

    try:
        voices, changes = performance_map(data)
    except (IndexError, KeyError, ZeroDivisionError) as exc:
        raise ValueError("MIDI không hợp lệ") from exc
    times = [t for t, _ in changes]
    rows: list[KeyRow] = []
    for voice, events in voices.items():
        for note in key_spans(events):
            if len(rows) >= 256:
                raise ValueError("Tối đa 256 đầu nốt")
            i = bisect_right(times, note.start) - 1
            rows.append(KeyRow(
                track=voice.track+1, channel=voice.channel+1, pitch=note.note,
                start_ms=round(note.start*1000, 3), velocity=note.velocity,
                hold_ms=note.hold_ms, sustain_ms=note.sustain_ms,
                bpm=round(changes[i][1], 4) if i >= 0 else 120.0,
                default_tempo=i < 0, issue=note.issue,
            ))
    if not rows:
        raise ValueError("Thiếu đầu nốt")
    rows.sort(key=lambda r: (r.start_ms, r.track, r.channel, r.pitch))
    return KeyReport(digest=sha256(data).hexdigest(), ppq=int.from_bytes(data[12:14], "big"),
                     tempo_changes=len(changes), rows=rows)
