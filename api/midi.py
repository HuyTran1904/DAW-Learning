"""Bounded drill and production MIDI interchange; never read a client-supplied path."""
from io import BytesIO
from struct import error as StructError
from collections import defaultdict, deque
from typing import Literal
import mido
from pydantic import Field
from .classroom import Model

from .classroom import Note, Score

CHANNELS = {"Piano":0, "Bass":1, "Kick":9, "Clap":9, "HiHat":9}
DRUMS = {36:"Kick",39:"Clap",42:"HiHat"}


def encode(score: Score, *, bars: int = 1) -> bytes:
    mid=mido.MidiFile(type=0,ticks_per_beat=score.ppq)
    track=mid.add_track()
    track.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(score.bpm)))
    track.append(mido.MetaMessage("time_signature",numerator=4,denominator=4))
    events=[]
    for n in score.notes:
        channel=CHANNELS[n.track]
        if channel==9 and DRUMS.get(n.pitch)!=n.track:
            raise ValueError
        for tick,velocity in ((n.tick,n.velocity),(n.tick+n.length,0)):
            events.append((tick,velocity,channel,n.pitch))
    last=0
    active=set()
    for tick,velocity,channel,pitch in sorted(events):
        key=(channel,pitch)
        if velocity and key in active:
            raise ValueError("overlapping MIDI key")
        if velocity:
            active.add(key)
        else:
            active.remove(key)
        track.append(mido.Message("note_on" if velocity else "note_off",channel=channel,
                                  note=pitch,velocity=velocity,time=tick-last))
        last=tick
    if not events:
        raise ValueError
    track.append(mido.MetaMessage("end_of_track",time=score.ppq*4*bars-last))
    out=BytesIO()
    mid.save(file=out)
    return out.getvalue()


def decode_bars(data: bytes, bars: int) -> list[Score]:
    if not 14<=len(data)<=65536 or data[:8]!=b"MThd\x00\x00\x00\x06":
        raise ValueError
    try:
        mid=mido.MidiFile(file=BytesIO(data))
        if mid.type==2 or len(mid.tracks)>16 or not 24<=mid.ticks_per_beat<=32767:
            raise ValueError
        tick,bpm=0,120
        notes=[]
        active: dict[tuple[int,int],tuple[int,int]]={}
        for msg in mido.merge_tracks(mid.tracks):
            tick+=msg.time
            if tick>mid.ticks_per_beat*4*bars:
                raise ValueError
            if msg.type=="set_tempo":
                if tick or not msg.tempo:
                    raise ValueError
                bpm=round(mido.tempo2bpm(msg.tempo))
            elif msg.type=="time_signature":
                if (msg.numerator,msg.denominator)!=(4,4):
                    raise ValueError
            elif msg.type in ("note_on","note_off"):
                key=msg.channel,msg.note
                if msg.channel not in (0,1,9):
                    raise ValueError
                if msg.type=="note_on" and msg.velocity:
                    if key in active:
                        raise ValueError
                    active[key]=(tick,msg.velocity)
                else:
                    start,velocity=active.pop(key)
                    lane=DRUMS[msg.note] if msg.channel==9 else ("Piano" if msg.channel==0 else "Bass")
                    notes.append(Note(pitch=msg.note,tick=start,length=tick-start,velocity=velocity,track=lane))
            elif msg.type not in ("track_name","end_of_track","copyright","text","key_signature"):
                raise ValueError
        if active or not notes:
            raise ValueError
        width=mid.ticks_per_beat*4
        buckets: list[list[Note]]=[[] for _ in range(bars)]
        for note in sorted(notes,key=lambda n:(n.tick,n.pitch)):
            bar, offset=divmod(note.tick,width)
            buckets[bar].append(note.model_copy(update={"tick":offset}))
        return [Score(notes=items,ppq=mid.ticks_per_beat,bpm=bpm,beats=4,unit=4) for items in buckets]
    except (EOFError,IndexError,KeyError,OSError,TypeError,StructError,ArithmeticError) as exc:
        raise ValueError("invalid MIDI") from exc


def decode(data: bytes) -> Score:
    return decode_bars(data,1)[0]


# Practice exchange keeps absolute notes, unlike the legacy one-bar editor.
LAYERS = {"Kick": 10, "Clap": 10, "HiHat": 10, "Bass": 2, "Keys": 1, "Lead": 3}


class PracticeNote(Note):
    layer: Literal["Kick", "Clap", "HiHat", "Bass", "Keys", "Lead"]


class PracticeScore(Model):
    notes: list[PracticeNote] = Field(min_length=1, max_length=4096)
    bpm: int = Field(ge=40, le=240)
    start: int = Field(ge=0, le=512)
    bars: int = Field(ge=1, le=128)


def write_region(score: PracticeScore) -> bytes:
    first = score.start * 1920
    size = score.bars * 1920
    mid = mido.MidiFile(type=1, ticks_per_beat=480)
    conductor = mid.add_track("Tempo")
    conductor.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(score.bpm)))
    conductor.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    conductor.append(mido.MetaMessage("end_of_track", time=size))
    expected = []
    for layer, channel in LAYERS.items():
        events = []
        for note in score.notes:
            if note.layer != layer:
                continue
            start, end = max(0, note.tick-first), min(size, note.tick+note.length-first)
            if end <= start:
                continue
            events.extend([(start,note.velocity,note.pitch),(end,0,note.pitch)])
            expected.append((layer,channel,note.pitch,start,end-start,note.velocity))
        if not events:
            continue
        track = mid.add_track(layer)
        last = 0
        # At a repeated key release the preceding note before starting the next.
        for tick, velocity, pitch in sorted(events):
            track.append(mido.Message("note_on" if velocity else "note_off",
                note=pitch, velocity=velocity, channel=channel-1, time=tick-last))
            last = tick
        track.append(mido.MetaMessage("end_of_track", time=size-last))
    output = BytesIO()
    mid.save(file=output)
    raw = output.getvalue()
    read = read_region(raw)
    actual = [(n.name,n.channel,n.pitch,n.tick,n.length,n.velocity) for n in read.notes]
    if sorted(expected) != sorted(actual) or read.end != size:
        raise ValueError("ambiguous overlapping keys")
    return raw


class ReturnedNote(Model):
    lane: int
    name: str
    channel: int
    pitch: int
    tick: int
    length: int
    velocity: int


class TempoPoint(Model):
    tick: int
    micros: int


class MidiRegion(Model):
    ppq: int
    end: int
    notes: list[ReturnedNote]
    tempo: list[TempoPoint]
    implicit: bool
    overlapping: bool
    controls: bool


def read_region(raw: bytes) -> MidiRegion:
    if len(raw)>1024**2 or raw[:8]!=b"MThd\x00\x00\x00\x06":
        raise ValueError("invalid MIDI")
    try:
        mid = mido.MidiFile(file=BytesIO(raw))
        ppq = mid.ticks_per_beat
        if mid.type not in (0,1) or not 1 <= ppq <= 32767 or len(mid.tracks)>128:
            raise ValueError("unsupported format")
        tempo: dict[int,int] = {}
        notes: list[ReturnedNote] = []
        overlapping = controls = False
        end = count = 0
        for lane, track in enumerate(mid.tracks):
            tick = 0
            pending: dict[tuple[int,int],deque[tuple[int,int]]] = defaultdict(deque)
            name = track.name[:64]
            for msg in track:
                count += 1
                tick += msg.time
                if count>60000 or tick>ppq*4*512:
                    raise ValueError("too large")
                if msg.type=="set_tempo":
                    if not msg.tempo or tempo.setdefault(tick,msg.tempo)!=msg.tempo:
                        raise ValueError("invalid tempo")
                elif msg.type=="time_signature" and (msg.numerator,msg.denominator)!=(4,4):
                    raise ValueError("meter")
                elif msg.type in ("note_on","note_off"):
                    q = pending[msg.channel,msg.note]
                    if msg.type=="note_on" and msg.velocity:
                        overlapping |= bool(q)
                        q.append((tick,msg.velocity))
                    else:
                        if not q:
                            raise ValueError("orphan note")
                        start, velocity = q.popleft()
                        if tick<=start or len(notes)>=4096:
                            raise ValueError("invalid duration or event count")
                        notes.append(ReturnedNote(lane=lane,name=name,channel=msg.channel+1,
                            pitch=msg.note,tick=start,length=tick-start,velocity=velocity))
                elif msg.type in ("control_change","pitchwheel","aftertouch","sysex","program_change"):
                    controls = True
            if any(pending.values()):
                raise ValueError("missing note off")
            end = max(end,tick)
        if not notes:
            raise ValueError("no notes")
        implicit = 0 not in tempo
        tempo.setdefault(0,500000)
        if len(tempo)>2048:
            raise ValueError("tempo map too large")
        return MidiRegion(ppq=ppq,end=end,notes=sorted(notes,key=lambda n:n.tick),implicit=implicit,
                          tempo=[TempoPoint(tick=k,micros=v) for k,v in sorted(tempo.items())],
                          overlapping=overlapping,controls=controls)
    except (EOFError,IndexError,KeyError,OSError,TypeError,StructError,ArithmeticError) as exc:
        raise ValueError("invalid MIDI") from exc
