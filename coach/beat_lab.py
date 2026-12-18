"""A drum and bass sequencer with a common MIDI and PCM clock."""
from dataclasses import asdict, dataclass, replace
from io import BytesIO, StringIO
import csv
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import numpy as np
import soundfile as sf


RATE = 24000
PPQ = 2400
LANES = ("Kick", "Clap", "HiHat", "Bass")
NOTES = (36, 39, 42, 33)


@dataclass(frozen=True)
class Pattern:
    bpm: int = 120
    swing: int = 58
    bass_ms: int = 30
    steps: tuple[tuple[int, ...], ...] = ((1, 5, 9, 13), (5, 13), tuple(range(1, 17)), (1, 7, 9, 15))
    bass_step: int | None = None

    def __post_init__(self) -> None:
        if not all(type(x) is int and lo <= x <= hi for x, lo, hi in
                   ((self.bpm, 60, 160), (self.swing, 50, 65), (self.bass_ms, 0, 40))):
            raise ValueError("Tempo 60–160 BPM, swing 50–65% và trễ bass 0–40 ms.")
        if (len(self.steps) != 4 or any(len(lane) > 16 or
                not all(type(x) is int and 1 <= x <= 16 for x in lane)
                or tuple(sorted(set(lane))) != lane for lane in self.steps)):
            raise ValueError("Mỗi bè cần các bước 1–16 theo thứ tự, không trùng.")

        if self.bass_step is not None and (type(self.bass_step) is not int or self.bass_step not in self.steps[3]):
            raise ValueError("Chọn một bước bass đang bật.")

    @property
    def tempo(self) -> int:
        return round(60_000_000 / self.bpm)

    def seconds(self, tick: int) -> float:
        return tick * self.tempo / (PPQ * 1_000_000)

    def config(self) -> bytes:
        return json.dumps({"format": "beat-lab/1", **asdict(self)}, indent=2).encode()


def load_pattern(data: bytes) -> Pattern:
    if len(data) > 4096:
        raise ValueError("Tệp nhịp vượt 4 KiB.")
    try:
        obj = json.loads(data.decode("utf-8-sig"))
        if (not isinstance(obj, dict) or set(obj) != {"format", "bpm", "swing", "bass_ms", "steps", "bass_step"}
                or obj["format"] != "beat-lab/1" or not isinstance(obj["steps"], list)
                or not all(isinstance(lane, list) for lane in obj["steps"])):
            raise ValueError
        return Pattern(obj["bpm"], obj["swing"], obj["bass_ms"], tuple(tuple(s) for s in obj["steps"]), obj["bass_step"])
    except (ValueError, TypeError, RecursionError) as exc:
        raise ValueError("Không đọc được mẫu nhịp. Chọn beat.json nguyên vẹn từ gói thực hành.") from exc


@dataclass(frozen=True)
class Hit:
    lane: int
    step: int
    tick: int
    velocity: int


def schedule(pattern: Pattern, revised: bool) -> list[Hit]:
    swing = (pattern.swing-50) * PPQ // 200 if revised else 0
    delay = round(pattern.bass_ms * PPQ * 1000 / pattern.tempo) if revised else 0
    return [Hit(lane, step, (step-1)*PPQ//4 + (swing if step % 2 == 0 else 0)
                + (delay if lane == 3 and pattern.bass_step in (None, step) else 0), 68 if lane == 2 and step % 2 == 0 else 96)
            for lane, steps in enumerate(pattern.steps) for step in steps]


def _sounds() -> tuple[np.ndarray, ...]:
    t = np.arange(round(.24*RATE))/RATE
    noise = np.random.default_rng(4242).uniform(-1, 1, len(t))
    kick = .39*np.sin(2*np.pi*(54*t+1.7*(1-np.exp(-60*t))))*np.exp(-21*t)
    clap = .21*noise*sum(np.exp(-65*np.maximum(t-d, 0))*(t >= d) for d in (0., .012, .024))
    hat = .14*np.diff(noise, prepend=0)*np.exp(-85*t)
    bass = .24*np.sin(2*np.pi*55*t)*np.exp(-5*t)
    return kick, clap, hat, bass


def _tracks(pattern: Pattern, revised: bool, bar: int = 0) -> np.ndarray:
    # Round absolute sample positions so fractional frames never accumulate over bars.
    tick = bar*4*PPQ
    first = round(RATE*pattern.seconds(tick))
    tracks = np.zeros((4, round(RATE*pattern.seconds(tick+4*PPQ))-first))
    sounds = _sounds()
    for hit in schedule(pattern, revised):
        start = round(RATE*pattern.seconds(tick+hit.tick))-first
        signal = sounds[hit.lane][:tracks.shape[1]-start]
        fade = np.minimum(1., np.arange(len(signal))[::-1]/(.005*RATE))
        tracks[hit.lane, start:start+len(signal)] += signal * fade * hit.velocity/96
    return tracks


def _wav(x: np.ndarray) -> bytes:
    stream = BytesIO()
    sf.write(stream, x, RATE, format="WAV", subtype="PCM_16")
    return stream.getvalue()


@dataclass(frozen=True)
class Session:
    pattern: Pattern
    tracks: np.ndarray
    gain: float

    def pair(self, lane: int | None = None) -> tuple[bytes, bytes]:
        audio = self.tracks.sum(axis=1) if lane is None else self.tracks[:, lane]
        return _wav(audio[0]), _wav(audio[1])


def render(pattern: Pattern) -> Session:
    tracks = np.stack([_tracks(pattern, False), _tracks(pattern, True)])
    gain = .85 / max(.85, float(np.max(abs(tracks))), float(np.max(abs(tracks.sum(axis=1)))))
    return Session(pattern, tracks*gain, gain)


def midi(pattern: Pattern, revised: bool) -> bytes:
    return _midi_song(pattern, schedule(pattern, revised), 1)


def _midi_song(pattern: Pattern, hits: list[Hit], bars: int) -> bytes:
    import mido
    ticks = 4*PPQ*bars
    song = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    tempo = song.add_track("Tempo")
    tempo.append(mido.MetaMessage("set_tempo", tempo=pattern.tempo))
    tempo.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    tempo.append(mido.MetaMessage("end_of_track", time=ticks))
    for i, name in enumerate(LANES):
        track = song.add_track(name)
        channel = 0 if name == "Bass" else 9
        previous = 0
        lane_hits = [hit for hit in hits if hit.lane == i]
        for index, hit in enumerate(lane_hits):
            # A delayed sixteenth can approach the next trigger at high tempos.
            next_tick = lane_hits[index+1].tick if index+1 < len(lane_hits) else ticks
            length = min(PPQ//8, 4*PPQ-hit.tick%(4*PPQ), next_tick-hit.tick)
            track.append(mido.Message("note_on", channel=channel, note=NOTES[i],
                                      velocity=hit.velocity, time=hit.tick-previous))
            track.append(mido.Message("note_off", channel=channel, note=NOTES[i],
                                      velocity=0, time=length))
            previous = hit.tick+length
        track.append(mido.MetaMessage("end_of_track", time=ticks-previous))
    output = BytesIO()
    song.save(file=output)
    return output.getvalue()


def timing(pattern: Pattern) -> bytes:
    text = StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(("track", "step", "midi", "velocity", "a_s", "b_s", "delta_ms"))
    for a, b in zip(schedule(pattern, False), schedule(pattern, True)):
        writer.writerow((LANES[a.lane], a.step, NOTES[a.lane], a.velocity,
                         round(pattern.seconds(a.tick), 6), round(pattern.seconds(b.tick), 6),
                         round(pattern.seconds(b.tick-a.tick)*1000, 3)))
    return text.getvalue().encode("utf-8-sig")


def kit(session: Session) -> bytes:
    output = BytesIO()
    p = session.pattern
    with ZipFile(output, "w") as archive:
        def add(name: str, data: bytes) -> None:
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)

        add("beat.json", p.config())
        add("timing.csv", timing(p))
        for i, audio in enumerate(session.pair()):
            folder = "AB"[i]
            add(f"{folder}/Mix.wav", audio)
            add(f"{folder}/Beat.mid", midi(p, bool(i)))
            for lane, name in enumerate(LANES):
                add(f"{folder}/{name}.wav", _wav(session.tracks[i, lane]))
        add("Huong-dan.txt", (f"Nhịp 4/4 · {p.bpm} BPM · một ô nhịp. A thẳng, B swing {p.swing}%, "
            f"bass trễ thêm {p.bass_ms} ms ở {f'bước {p.bass_step}' if p.bass_step else 'mọi bước bass'}.\nĐặt bốn WAV riêng của cùng bản ở đầu Playlist. "
            "Giữ nguyên gain, tắt normalize, không phát chồng Mix.wav. So với Mix.wav ở cùng mức.\n"
            "Nếu dùng Beat.mid, chọn kênh 10 cho trống và 1 cho bass. Giữ vị trí nốt, tắt swing bổ sung. "
            "MIDI mô tả đầu nốt, âm sắc và đuôi âm tùy nhạc cụ. So bước và mốc trong timing.csv.\n"
            "Nạp beat.json trong bài Groove để chỉnh lại. Âm thanh tổng hợp trên máy.").encode("utf-8-sig"))
    return output.getvalue()


@dataclass(frozen=True)
class Exercise:
    bar: int
    step: int
    before: float
    after: float
    clips: tuple[bytes, bytes]
    package: bytes


def exercise_hits(pattern: Pattern, bar: int, step: int, revised: bool) -> list[Hit]:
    """Keep swing throughout and apply bass lag only to the selected trigger."""
    if type(bar) is not int or not 1 <= bar <= 8 or not pattern.bass_ms:
        raise ValueError("Chọn ô nhịp 1–8 và độ trễ bass lớn hơn 0.")
    if type(step) is not int or step not in pattern.steps[3]:
        raise ValueError("Chọn một bước bass đang bật.")
    changed = replace(pattern, bass_step=step)
    base = replace(changed, bass_ms=0)
    return [replace(hit, tick=hit.tick+i*4*PPQ) for i in range(8)
            for hit in schedule(changed if revised and i+1 == bar else base, True)]


def eight_bars(pattern: Pattern, bar: int, step: int) -> Exercise:
    """The two exports share swing. Only one bass onset differs in the entire take."""
    takes = [exercise_hits(pattern, bar, step, take) for take in (False, True)]
    changed = replace(pattern, bass_step=step)
    base = replace(changed, bass_ms=0)
    mixes = []
    sequences = []
    marks = []
    for take, events in enumerate(takes):
        chunks = [_tracks(changed if take and i+1 == bar else base, True, i).sum(axis=0)
                  for i in range(8)]
        marks.append(next(pattern.seconds(hit.tick) for hit in events
                          if hit.tick//(4*PPQ)+1 == bar and hit.lane == 3 and hit.step == step))
        mixes.append(np.concatenate(chunks))
        sequences.append(_midi_song(pattern, events, 8))
    gain = .85 / max(.85, *(float(np.max(abs(x))) for x in mixes))
    start = max(0, round((marks[0]-.6)*RATE))
    end = min(len(mixes[0]), round((marks[1]+.8)*RATE))
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        def add(name: str, data: bytes) -> None:
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
        for name, mix, sequence in zip(("A", "B"), mixes, sequences):
            add(name+".wav", _wav(mix*gain))
            add(name+".mid", sequence)
        add("beat.json", changed.config())
        add("Huong-dan.txt", (f"8 ô nhịp ở {pattern.bpm} BPM, swing {pattern.swing}% trên cả hai bản. "
            f"Chỉ bass ô {bar}, bước {step} đổi từ {marks[0]:.6f} s sang {marks[1]:.6f} s. "
            "Đặt hai bản cùng đầu Playlist. Solo bass trong MIDI, nghe lại với kick và ghi bản bạn chọn. "
            f"Nạp beat.json rồi chọn ô {bar} trong bài tám ô để tạo lại bản so sánh.").encode("utf-8-sig"))
    clips = (_wav(mixes[0][start:end]*gain), _wav(mixes[1][start:end]*gain))
    return Exercise(bar, step, marks[0], marks[1], clips, output.getvalue())
