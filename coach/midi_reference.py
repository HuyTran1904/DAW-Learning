"""Convert Standard MIDI File tracks to aligned monophonic note intervals."""
from dataclasses import dataclass
from io import BytesIO
from math import isfinite
from struct import error as StructError

import mido
import numpy as np
import soundfile as sf

from .audio import Report


@dataclass(frozen=True)
class Voice:
    track: int
    channel: int
    name: str

    def label(self) -> str:
        return f"Track {self.track + 1} · Kênh {self.channel + 1} · {self.name or 'Chưa đặt tên'}"


@dataclass(frozen=True)
class NoteEvent:
    seconds: float
    midi: int
    pressed: bool


@dataclass(frozen=True)
class PedalEvent:
    seconds: float
    value: int


@dataclass(frozen=True)
class KeyEvent(NoteEvent):
    velocity: int


def midi_performances(data: bytes) -> dict[Voice, list[KeyEvent | PedalEvent]]:
    return performance_map(data)[0]


def performance_map(data: bytes) -> tuple[dict[Voice, list[KeyEvent | PedalEvent]], list[tuple[float, float]]]:
    """Keep CC64 in event order within its original track/channel."""
    if len(data) > 512 * 1024:
        raise ValueError("MIDI vượt 512 KiB. Xuất riêng track giai điệu cần so.")
    try:
        song = mido.MidiFile(file=BytesIO(data))
    except (EOFError, OSError, ValueError, TypeError, LookupError, OverflowError, StructError) as exc:
        raise ValueError("Không đọc được MIDI. Kiểm tra tệp và xuất lại từ DAW.") from exc
    if song.type not in (0, 1) or song.ticks_per_beat <= 0:
        raise ValueError("Cần MIDI loại 0 hoặc 1 dùng tick theo phách (PPQ).")
    events = []
    for track_id, track in enumerate(song.tracks):
        tick = 0
        for message in track:
            if message.time > 0x0fffffff:
                raise ValueError("Khoảng thời gian MIDI không hợp lệ.")
            tick += message.time
            if (message.type in ("set_tempo", "note_on", "note_off")
                    or (message.type == "control_change" and message.control == 64)):
                events.append((tick, track_id, message))
            if message.type == "end_of_track":
                break
    # Tempo often lives on a conductor track. Integrate it across all voices.
    tempo = 500_000
    changes: list[tuple[float, float]] = []
    previous = 0
    seconds = 0.
    voices: dict[Voice, list[KeyEvent | PedalEvent]] = {}
    keyed: set[Voice] = set()
    names = [track.name for track in song.tracks]
    for tick, track_id, message in sorted(events, key=lambda event: event[0]):
        seconds += mido.tick2second(tick - previous, song.ticks_per_beat, tempo)
        previous = tick
        if message.type == "set_tempo":
            if message.tempo <= 0:
                raise ValueError("Tempo MIDI không hợp lệ.")
            tempo = message.tempo
            changes.append((seconds, 60_000_000 / tempo))
            continue
        voice = Voice(track_id, message.channel, names[track_id])
        if message.type == "control_change":
            voices.setdefault(voice, []).append(PedalEvent(seconds, message.value))
            continue
        keyed.add(voice)
        pressed = message.type == "note_on" and message.velocity > 0
        voices.setdefault(voice, []).append(KeyEvent(seconds, message.note, pressed, message.velocity))
    if not keyed:
        raise ValueError("Tệp MIDI chưa có nốt để so sánh.")
    return {voice: rows for voice, rows in voices.items() if voice in keyed}, changes


def midi_voices(data: bytes) -> dict[Voice, list[NoteEvent]]:
    return {voice: [NoteEvent(e.seconds, e.midi, e.pressed) for e in rows if isinstance(e, KeyEvent)]
            for voice, rows in midi_performances(data).items()}


def melody(events: list[NoteEvent], offset: float = 0.) -> list[tuple[float, float, int]]:
    if not isfinite(offset):
        raise ValueError("Độ dịch thời gian cần là số hữu hạn.")
    notes = []
    active = None
    for event in events:
        if event.pressed:
            if active is not None:
                raise ValueError("Các nốt MIDI chồng nhau. Chọn một kênh đơn âm hoặc tách bè trong Piano roll.")
            active = event
        elif active is None:
            # DAWs may send redundant note-offs at the start of an export.
            continue
        elif event.midi == active.midi:
            start, end = active.seconds + offset, event.seconds + offset
            if end <= start:
                raise ValueError("Nốt MIDI có thời lượng bằng 0. Kiểm tra Piano roll.")
            if end > 0:
                notes.append((max(0., start), end, active.midi))
            active = None
    if active is not None:
        raise ValueError("Nốt MIDI cuối chưa có điểm kết thúc. Hãy xuất lại cả câu.")
    if not notes:
        raise ValueError("Chưa có nốt sau mốc bắt đầu. Kiểm tra kênh và độ dịch MIDI.")
    return notes


def lesson_midi(kind: str) -> bytes:
    """Match the A/B lesson clock, including a half-beat gap and trailing rests."""
    from .lesson_audio import SCORES, TOUCH_LESSONS, touch_parameters

    song = mido.MidiFile(type=0, ticks_per_beat=480)
    track = song.add_track(kind)
    track.append(mido.MetaMessage("set_tempo", tempo=500_000))
    pending = 0
    for index, bar in enumerate(SCORES[kind]):
        if index:
            pending += 240
        for beat, notes in enumerate(bar):
            if kind in TOUCH_LESSONS:
                velocity, hold, pedal = touch_parameters(kind, index, beat)
                track.append(mido.Message("control_change", control=64, value=127 if pedal else 0, time=pending))
                track.append(mido.Message("note_on", note=notes[0], velocity=velocity))
                track.append(mido.Message("note_off", note=notes[0], velocity=0, time=hold))
                if pedal:
                    track.append(mido.Message("control_change", control=64, value=0, time=pedal))
                pending = 480-hold-pedal
                continue
            for note in notes:
                track.append(mido.Message("note_on", note=note, velocity=80, time=pending))
                pending = 0
            pending += 480
            for note in notes:
                track.append(mido.Message("note_off", note=note, velocity=0, time=pending))
                pending = 0
    track.append(mido.MetaMessage("end_of_track", time=pending))
    buffer = BytesIO()
    song.save(file=buffer)
    return buffer.getvalue()


def octave_example() -> bytes:
    """Match the two 2 s tones and 250 ms rest in the Academy octave WAV."""
    song = mido.MidiFile(type=0, ticks_per_beat=480)
    track = song.add_track("Octave")
    track.append(mido.MetaMessage("set_tempo", tempo=500_000))
    for note, rest in ((57, 0), (69, 240)):
        track.append(mido.Message("note_on", note=note, velocity=80, time=rest))
        track.append(mido.Message("note_off", note=note, velocity=0, time=1920))
    buffer = BytesIO()
    song.save(file=buffer)
    return buffer.getvalue()


def audition(report: Report, notes: list[tuple[float, float, int]], start: float,
             stop: float | None = None) -> tuple[bytes, bytes]:
    """Render an aligned local take and a sine guide from the selected start."""
    rate = report.rate
    if not 0 <= start < len(report.samples)/rate:
        raise ValueError("Chọn vị trí nghe trong bản thu.")
    first = round(start * rate)
    last = first+8*rate
    if stop is not None:
        if not start < stop <= len(report.samples)/rate:
            raise ValueError("Mốc cuối cần sau mốc đầu và nằm trong bản thu.")
        last = min(last, round(stop*rate))
    take = report.samples[first:last]
    if len(take) < round(.05*rate):
        raise ValueError("Chọn vị trí sớm hơn để có đủ đoạn nghe.")
    guide = np.zeros(len(take))
    for begin, end, note in notes:
        if begin >= (first+len(take))/rate:
            break
        left = max(0, round(begin*rate)-first)
        right = min(len(take), round(end*rate)-first)
        if right <= left:
            continue
        hz = 440 * 2**((note-69)/12)
        if hz >= rate/2:
            raise ValueError("Nốt MIDI vượt dải phát của tần số lấy mẫu này.")
        t = np.arange(right-left) / rate
        fade = np.minimum(1., np.minimum(t, t[::-1])/.005)
        guide[left:right] = np.sin(2*np.pi*hz*t)*fade
    if not guide.any():
        raise ValueError("Đoạn nghe này chưa có nốt MIDI. Hãy chọn mốc khác.")
    if np.abs(take).max() < 1e-6:
        raise ValueError("Bản thu im lặng hoặc quá nhỏ ở đoạn này. Hãy chọn mốc khác.")
    # Lower the louder side to equal RMS, then leave common sample headroom.
    take_rms = np.sqrt(np.mean(take**2))
    guide_rms = np.sqrt(np.mean(guide**2))
    target = min(take_rms, guide_rms, .85*take_rms/np.abs(take).max(), .85*guide_rms)

    def encode(signal: np.ndarray, rms: float) -> bytes:
        buf = BytesIO()
        sf.write(buf, signal*(target/rms), rate, format="WAV", subtype="FLOAT")
        return buf.getvalue()

    return encode(take, take_rms), encode(guide, guide_rms)
