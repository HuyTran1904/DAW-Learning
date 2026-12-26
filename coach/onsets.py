"""Bounded minimum-distance matching within one instrument/channel/pitch."""
from dataclasses import dataclass
from collections.abc import Sequence


@dataclass(frozen=True)
class Match:
    expected: int | None
    actual: int | None

    @property
    def delta(self) -> int | None:
        if self.actual is None or self.expected is None:
            return None
        return self.actual - self.expected

    @property
    def anchor(self) -> int:
        if self.expected is not None:
            return self.expected
        assert self.actual is not None
        return self.actual


def align(expected: Sequence[int], actual: Sequence[int], window: int) -> list[Match]:
    """Absolute distance permits uncrossing. Prefer pairing earliest on ties."""
    m, n = len(expected), len(actual)
    if max(m, n) > 512 or window < 0:
        raise ValueError("Tối đa 512 nhát mỗi bên, cửa sổ không âm.")
    a, b = sorted(expected), sorted(actual)
    # Suffix optimum (negative count, cost). Tie order pair, missing, extra.
    moves = [bytearray(n+1) for _ in range(m+1)]
    below = [(0, 0)] * (n+1)
    for i in reversed(range(m)):
        row = [(0, 0)] * (n+1)
        for j in reversed(range(n)):
            options = [(*below[j], 1), (*row[j+1], 2)]
            d = abs(a[i]-b[j])
            if d <= window:
                count, cost = below[j+1]
                options.append((count-1, cost+d, 0))
            count, cost, moves[i][j] = min(options)
            row[j] = count, cost
        below = row
    result = []
    i = j = 0
    while i < m or j < n:
        move = 2 if i == m else 1 if j == n else moves[i][j]
        result.append(Match(None if move == 2 else a[i], None if move == 1 else b[j]))
        i += move != 2
        j += move != 1
    return result


def describe(pairs: list[Match], ppq: int, bpm: float, tolerance: int = 0) -> tuple[int, str]:
    missing = sum(x.actual is None for x in pairs)
    extra = sum(x.expected is None for x in pairs)
    offsets = [(p.anchor, p.delta) for p in pairs if p.delta is not None and abs(p.delta)>tolerance]
    early = sum(d < 0 for _, d in offsets)
    positions = ", ".join(f"{t} → {d:+} tick ({d*60000/(ppq*bpm):+.2f} ms)" for t,d in offsets)
    return (missing+extra+len(offsets),
            f"thiếu {missing}, thừa {extra}, sớm {early}, trễ {len(offsets)-early}. {positions}")

def bass_kick(data: bytes) -> tuple[int, int, dict[tuple[int,int],dict[int,int]]]:
    """Eight bars of isolated notes, deterministic roles set by student."""
    from io import BytesIO
    from struct import error as StructError
    import mido
    if not 0 < len(data) <= 524288 or not data.startswith(b"MThd"):
        raise ValueError("MIDI")
    try:
        song = mido.MidiFile(file=BytesIO(data))
    except (EOFError,OSError,ValueError,TypeError,LookupError,OverflowError,StructError,IndexError) as exc:
        raise ValueError("MIDI") from exc
    ppq = song.ticks_per_beat
    if song.type not in (0,1) or ppq <= 0 or len(song.tracks)>64:
        raise ValueError("PPQ")
    tempo = set()
    meter = start = False
    notes: dict[tuple[int,int],dict[int,int]] = {}
    count = 0
    for track in song.tracks:
        tick = 0
        live = {}
        for m in track:
            tick += m.time
            if tick > 32*ppq:
                raise ValueError("8 bars")
            if m.type == "set_tempo":
                start |= tick == 0
                tempo.add(m.tempo)
            if m.type == "time_signature":
                if (m.numerator,m.denominator) != (4,4):
                    raise ValueError("4/4")
                meter |= tick == 0
            if m.type not in ("note_on","note_off"):
                continue
            role = m.channel,m.note
            if m.channel != 1 and role != (9,36):
                raise ValueError("channels")
            if m.type == "note_on" and m.velocity:
                count += 1
                if role in live or count>256:
                    raise ValueError("density")
                live[role] = tick
            else:
                onset = live.pop(role,None)
                if onset is None or tick<=onset or onset in notes.setdefault(role,{}):
                    raise ValueError("overlap")
                notes[role][onset] = tick-onset
        if live:
            raise ValueError("note off")
    if not (meter and start and len(tempo)==1 and min(tempo)>0 and (9,36) in notes and len(notes)>1):
        raise ValueError("tempo or roles")
    return ppq, tempo.pop(), notes


def groove_report(left: bytes, right: bytes) -> list[str]:
    from math import lcm
    pa, tempo, a = bass_kick(left)
    pb, tempo_b, b = bass_kick(right)
    if tempo != tempo_b:
        raise ValueError("tempo")
    ppq = lcm(pa,pb)
    def scaled(notes: dict[int,int], source: int) -> dict[int,int]:
        return {k*(ppq//source): v*(ppq//source) for k,v in notes.items()}
    if scaled(a[9,36],pa) != scaled(b[9,36],pb):
        raise ValueError("kick")
    bpm = 60000000/tempo
    output = [f"4/4 · {bpm:.2f} BPM · PPQ quy đổi {ppq} · ghép ±1/8 phách. B trừ A, âm sớm, dương trễ. Đếm mọi thay đổi."]
    bars: list[list[Match]] = [[] for _ in range(8)]
    lengths: list[list[str]] = [[] for _ in range(8)]
    for key in sorted(a.keys()|b.keys()):
        if key[0]!=1:
            continue
        first,second = scaled(a.get(key,{}),pa),scaled(b.get(key,{}),pb)
        for pair in align(list(first),list(second),ppq//8):
            i = pair.anchor//(4*ppq)
            bars[i].append(pair)
            if pair.actual is not None and pair.expected is not None:
                diff = second[pair.actual]-first[pair.expected]
                if diff:
                    lengths[i].append(f"MIDI {key[1]} tại {pair.anchor}, dài {diff:+} tick")
    for i, pairs in enumerate(bars):
        _, detail = describe(pairs,ppq,bpm)
        output.append(f"Ô {i+1} · {detail} "+", ".join(lengths[i]))
    return output
