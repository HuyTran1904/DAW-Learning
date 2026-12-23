"""One score drives the PC listening preview and the exported SMF."""
from dataclasses import dataclass
from io import BytesIO

import mido
import numpy as np
from scipy.io import wavfile

from .chord_search import _spell

RATE = 16000
PPQ = 480
PITCH = dict(zip("CDEFGAB",(0,2,4,5,7,9,11)))


@dataclass(frozen=True)
class Note:
    tick: int
    length: int
    pitch: int
    velocity: int = 82
    channel: int = 0


@dataclass(frozen=True)
class Score:
    bpm: int
    bars: int
    notes: tuple[Note,...]
    labels: tuple[str,...]

    def __post_init__(self) -> None:
        if not (40 <= self.bpm <= 220 and 1 <= self.bars <= 16 and len(self.labels)==self.bars):
            raise ValueError("Kiểm tra nhịp độ và số ô.")
        if any(not (0<=n.tick<n.tick+n.length<=self.bars*4*PPQ and 0<n.velocity<128
                    and 0<=n.channel<=15 and 0<=n.pitch<=127) for n in self.notes):
            raise ValueError("Nốt nằm ngoài vùng phát.")

    @property
    def seconds(self) -> float:
        return self.bars*4*mido.bpm2tempo(self.bpm)/1e6

    def midi(self) -> bytes:
        song=mido.MidiFile(type=0,ticks_per_beat=PPQ)
        track=song.add_track()
        track.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(self.bpm)))
        track.append(mido.MetaMessage("time_signature",numerator=4,denominator=4))
        events=[(n.tick+offset,on,n) for n in self.notes for offset,on in ((0,True),(n.length,False))]
        prev=0
        for tick,on,n in sorted(events,key=lambda e:(e[0],e[1])):
            track.append(mido.Message("note_on" if on else "note_off",note=n.pitch,velocity=n.velocity if on else 0,
                                      time=tick-prev, channel=n.channel))
            prev=tick
        track.append(mido.MetaMessage("end_of_track",time=self.bars*4*PPQ-prev))
        out=BytesIO()
        song.save(file=out)
        return out.getvalue()

    def render(self) -> np.ndarray:
        samples=np.zeros(round(self.seconds*RATE),dtype=np.float64)
        scale=self.seconds*RATE/(4*PPQ*self.bars)
        for n in self.notes:
            lo=round(n.tick*scale)
            hi=round((n.tick+n.length)*scale)
            t=np.arange(hi-lo)/RATE
            f=440*2**((n.pitch-69)/12)
            tone=np.sin(2*np.pi*f*t)+.18*np.sin(4*np.pi*f*t)
            if n.channel==9:
                if n.pitch==36:
                    tone=np.sin(2*np.pi*(52*t+3*(1-np.exp(-42*t))))*np.exp(-15*t)
                else:
                    # A fill must leave every other hit identical in A and B.
                    rng=np.random.default_rng((36,n.tick,n.pitch))
                    noise=rng.standard_normal(len(t))
                    tone=np.diff(noise,prepend=0)*np.exp(-(70 if n.pitch==42 else 24)*t)*.38
            envelope=np.minimum(1,t/.004)*np.minimum(1,(len(t)/RATE-t)/.016)
            samples[lo:hi]+=n.velocity/127*envelope*tone
        return samples


def wav_pair(first: Score, second: Score) -> tuple[bytes,bytes]:
    if first.seconds!=second.seconds:
        raise ValueError("Hai mẫu phải cùng thời lượng.")
    signals=[s.render() for s in (first,second)]
    rms=[float(np.sqrt(np.mean(x*x))) for x in signals]
    if not min(rms)>0:
        raise ValueError("Mẫu im lặng.")
    target=min(.1,*[.9*r/np.max(np.abs(x)) for x,r in zip(signals,rms)])
    def encode(i: int) -> bytes:
        out=BytesIO()
        wavfile.write(out,RATE,(signals[i]*(target/rms[i])).astype("<f4"))
        return out.getvalue()
    return encode(0),encode(1)


def harmony(major: bool) -> tuple[tuple[int,int,str],...]:
    if major:
        return ((1,0,""),(5,7,""),(6,9,"m"),(4,5,""))
    return ((1,0,"m"),(6,8,""),(3,3,""),(7,10,""))


def progression_pair(root: str, bars: int, easy: bool, bpm: int=120, major: bool=False) -> tuple[Score,Score]:
    base=PITCH[root[0]]+{"":0,"#":1,"b":-1}[root[1:]]
    steps=harmony(major)
    labels=tuple(_spell(root,degree,offset)+suffix for degree,offset,suffix in steps)
    def score(short: bool) -> Score:
        notes=[]
        for i in range(bars):
            _,offset,suffix=steps[i%4]
            pitch=48+(base+offset)%12
            chord=(0,3 if suffix else 4,7)
            for interval in chord[:2 if easy else 3]:
                notes.append(Note(i*1920,960 if short else 1800,pitch+interval))
        return Score(bpm,bars,tuple(notes),tuple(labels[i%4] for i in range(bars)))
    return score(False),score(True)
