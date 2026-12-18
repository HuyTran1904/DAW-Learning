"""Local MIDI onset comparison for the groove lesson, in absolute song time."""
import csv
from dataclasses import dataclass
from io import StringIO
from statistics import median

import numpy as np

from .beat_lab import LANES, NOTES, PPQ, RATE, Pattern, _sounds, _wav, exercise_hits, schedule


@dataclass(frozen=True)
class Strike:
    lane: int
    time: float
    velocity: int
    bar: int
    step: int | None = None


@dataclass(frozen=True)
class Match:
    goal: Strike | None
    played: Strike | None

    @property
    def anchor(self) -> Strike:
        if self.goal is not None:
            return self.goal
        assert self.played is not None
        return self.played

    @property
    def ms(self) -> float | None:
        if self.goal is None or self.played is None:
            return None
        return round(1000*(self.played.time-self.goal.time), 4)

    @property
    def status(self) -> str:
        if self.goal is None:
            return "Thừa"
        if self.played is None:
            return "Thiếu"
        if abs(self.ms or 0) <= 1:
            return "Trong ±1 ms"
        return "Sớm" if self.played.time < self.goal.time else "Muộn"


@dataclass(frozen=True)
class Target:
    pattern: Pattern
    goals: tuple[Strike, ...]
    bars: int
    variant: str

    @property
    def window(self) -> float:
        return .45*self.pattern.seconds(PPQ//4)

    @property
    def duration(self) -> float:
        return self.pattern.seconds(self.bars*4*PPQ)


def target(pattern: Pattern, revised: bool, exercise: tuple[int, int] | None = None) -> Target:
    hits = schedule(pattern, revised) if exercise is None else exercise_hits(pattern, *exercise, revised)
    if not hits:
        raise ValueError("Mẫu cần có ít nhất một nốt.")
    goals = tuple(Strike(h.lane, pattern.seconds(h.tick), h.velocity, 1+h.tick//(4*PPQ), h.step)
                  for h in hits)
    return Target(pattern, goals, 8 if exercise else 1, "B" if revised else "A")


def _pair(goals: list[Strike], played: list[Strike], window: float) -> list[Match]:
    """Ordered assignment maximizes pair count, then minimizes total absolute error."""
    n, m = len(goals), len(played)
    path = [bytearray(m+1) for _ in range(n+1)]
    previous = [(0, 0.)]*(m+1)
    for i, goal in enumerate(goals, 1):
        current = [(0, 0.)]
        for j, strike in enumerate(played, 1):
            best, move = (previous[j], 1) if previous[j] < current[-1] else (current[-1], 2)
            error = abs(goal.time-strike.time)
            if error <= window+1e-9:
                count, cost = previous[j-1]
                candidate = (count-1, cost+error)
                if candidate < best:
                    best, move = candidate, 3
            current.append(best)
            path[i][j] = move
        previous = current
    rows = []
    while n or m:
        move = path[n][m] if n and m else (1 if n else 2)
        rows.append(Match(goals[n-1] if move & 1 else None, played[m-1] if move & 2 else None))
        n -= int(bool(move & 1))
        m -= int(bool(move & 2))
    return rows[::-1]


@dataclass(frozen=True)
class Review:
    reference: Target
    rows: tuple[Match, ...]
    mapping: tuple[int, ...]
    ignored: int

    @property
    def missing(self) -> int:
        return sum(r.played is None for r in self.rows)

    @property
    def extra(self) -> int:
        return sum(r.goal is None for r in self.rows)

    @property
    def paired(self) -> int:
        return len(self.reference.goals)-self.missing

    def csv(self) -> bytes:
        out = StringIO(newline="")
        writer = csv.writer(out)
        writer.writerow(("variant", "bars", "bpm", "swing_pct", "window_ms", "ignored", "lane",
                         "midi", "bar", "step", "target_s", "played_s", "offset_ms",
                         "target_velocity", "played_velocity", "status"))
        ref = self.reference
        for r in self.rows:
            a = r.anchor
            writer.writerow((ref.variant, ref.bars, ref.pattern.bpm, ref.pattern.swing,
                             round(ref.window*1000, 4), self.ignored, LANES[a.lane], self.mapping[a.lane],
                             a.bar, a.step, round(r.goal.time, 7) if r.goal else None,
                             round(r.played.time, 7) if r.played else None, r.ms,
                             r.goal.velocity if r.goal else None, r.played.velocity if r.played else None,
                             r.status))
        return out.getvalue().encode("utf-8-sig")


def review(reference: Target, data: bytes, mapping: tuple[int, ...] = NOTES) -> Review:
    from .midi_reference import KeyEvent, midi_performances

    if (len(mapping) != 4 or any(type(x) is not int or not 0 <= x <= 127 for x in mapping)
            or len(set(mapping)) != 4):
        raise ValueError("Chọn bốn số nốt MIDI khác nhau trong khoảng 0–127.")
    attacks = [e for events in midi_performances(data).values() for e in events
               if isinstance(e, KeyEvent) and e.pressed]
    if len(attacks) > 1024:
        raise ValueError("Quá 1024 đầu nốt. Xuất riêng đoạn groove cần so.")
    bar_time = reference.duration/reference.bars
    played = [Strike(mapping.index(e.midi), e.seconds, e.velocity, 1+int((e.seconds+1e-9)/bar_time))
              for e in attacks if e.midi in mapping]
    if not played:
        raise ValueError("Không có đầu nốt thuộc bốn bè. Kiểm tra số nốt MIDI trong Piano roll.")
    if max(p.time for p in played) > reference.duration+reference.window:
        raise ValueError("Có nốt vượt cuối mẫu. Kiểm tra số ô, tempo và điểm bắt đầu khi xuất MIDI.")
    rows = []
    for lane in range(4):
        goals = [x for x in reference.goals if x.lane == lane]
        actual = sorted((x for x in played if x.lane == lane), key=lambda x: x.time)
        rows.extend(_pair(goals, actual, reference.window))
    rows.sort(key=lambda r: (r.anchor.time, r.anchor.lane))
    return Review(reference, tuple(rows), mapping, len(attacks)-len(played))


def common_errors(first: Review, second: Review) -> tuple[int, float, float] | None:
    """Compare only target positions present in both takes."""
    if first.reference != second.reference or first.mapping != second.mapping:
        raise ValueError("Cần cùng mẫu và cùng số nốt MIDI để đối chiếu hai lần.")
    a, b = [{r.goal: abs(r.ms) for r in take.rows if r.ms is not None} for take in (first, second)]
    shared = a.keys() & b.keys()
    if not shared:
        return None
    return len(shared), median(a[k] for k in shared), median(b[k] for k in shared)


def changes(first: Review, second: Review) -> list[tuple[Strike, float | None, float | None]]:
    """Include lost and recovered target positions as well as timing changes."""
    if first.reference != second.reference or first.mapping != second.mapping:
        raise ValueError("Cần cùng mẫu và cùng số nốt MIDI để đối chiếu hai lần.")
    a, b = [{r.goal: r.ms for r in take.rows if r.goal} for take in (first, second)]
    return [(goal, a[goal], b[goal]) for goal in sorted(a, key=lambda g: g.time) if a[goal] != b[goal]]


def audition(take: Review, center: float, lane: int | None = None,
             previous: Review | None = None) -> tuple[float, bytes, bytes]:
    """Re-trigger the same kit at fixed velocity so timing can be heard in isolation."""
    if previous and (previous.reference != take.reference or previous.mapping != take.mapping):
        raise ValueError("Cần cùng mẫu và cùng số nốt MIDI để nghe lại hai lần.")
    if not 0 <= center <= take.reference.duration+take.reference.window or lane not in (None, 0, 1, 2, 3):
        raise ValueError("Mốc hoặc bè nằm ngoài bài.")
    start = max(0, round((center-.65)*RATE))
    end = round((center+.85)*RATE)
    pair = np.zeros((2, end-start))
    sounds = _sounds()
    left_events = [r.played for r in previous.rows] if previous else list(take.reference.goals)
    for index, events in enumerate((left_events, [r.played for r in take.rows])):
        for event in events:
            if event is None or (lane is not None and lane != event.lane):
                continue
            onset = round(event.time*RATE)-start
            wave = sounds[event.lane]
            left, right = max(0, onset), min(len(pair[index]), onset+len(wave))
            if left < right:
                pair[index, left:right] += wave[left-onset:right-onset]
    fade = np.linspace(0., 1., round(.005*RATE))
    pair[:, -len(fade):] *= fade[::-1]
    if start:
        pair[:, :len(fade)] *= fade
    pair *= .8/max(.8, float(np.max(abs(pair))))
    return start/RATE, _wav(pair[0]), _wav(pair[1])
