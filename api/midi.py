"""Bounded, one-bar MIDI interchange; never read a client-supplied path."""
from io import BytesIO
import mido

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
    except (EOFError,IndexError,KeyError,OSError,TypeError,OverflowError,ArithmeticError) as exc:
        raise ValueError("invalid MIDI") from exc


def decode(data: bytes) -> Score:
    return decode_bars(data,1)[0]
