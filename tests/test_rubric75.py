from dataclasses import replace
from io import BytesIO
import mido
import pytest
from coach.style66 import pair
from coach.rubric75 import compare,decode

# Start from the application's existing B exercise. Change just one measured event.
def example(kind:str,step:int=0)->bytes:
    style,focus={"voices":("R&B",1),"hats":("Trap",1),"hook":("Modern Pop",2)}[kind]
    s=pair(style,focus,"D",False,120,4,False)[1]
    notes=list(s.notes)
    if kind=="voices":
        n=max((n for n in notes if n.channel==0 and n.tick==3840),key=lambda n:n.pitch)
        notes[notes.index(n)]=replace(n,pitch=n.pitch+step)
    if kind=="hook":
        notes=[replace(n,tick=n.tick+step) if n.channel==0 and n.tick==6480 else n for n in notes]
    if kind=="hats" and step:
        n=next(n for n in notes if n.tick==7560 and n.pitch==42)
        if step<0:
            notes.remove(n)
        else:
            notes.append(replace(n,tick=7440+step,length=10))
    return replace(s,notes=tuple(notes)).midi()


@pytest.mark.parametrize("kind,bad,bar,expected",[("voices",12,3,12),("hats",-1,4,1),("hook",240,4,240)])
@pytest.mark.parametrize("case",range(10))
def test_pairs(kind:str,bad:int,bar:int,expected:int,case:int)->None:
    left,right=[(bad,0),(0,bad),(0,0),(bad,bad),(bad,0),(0,bad),(bad,0),(0,bad),(bad,bad),(0,0)][case]
    def variant(step:int,ppq:int)->bytes:
        f=mido.MidiFile(file=BytesIO(example(kind,step)))
        for m in f.tracks[0]:
            m.time*=ppq//480
        f.ticks_per_beat=ppq
        if case%2:
            f.tracks[0]=mido.MidiTrack([mido.Message("note_on",note=m.note,channel=m.channel,time=m.time,velocity=0)
                if m.type=="note_off" else m for m in f.tracks[0]])
        if case>=6:
            f.type=1
            f.add_track()
        buf=BytesIO()
        f.save(file=buf)
        return buf.getvalue()
    a=decode(variant(left,480*(1+case//2)))
    b=decode(variant(right,480*(1+case%3)))
    finding=next(m for m in compare(kind,a,b) if m.bar==bar and m.id.endswith({"voices":"v3","hats":"grid","hook":"entry"}[kind]))
    assert (finding.a,finding.b)==(expected if left else 0,expected if right else 0)
    if kind=="hook" and left:
        assert "250" in finding.detail and "trễ" in finding.detail


def test_corrupt_and_unverified()->None:
    for raw in (b"broken",example("voices")[:40]):
        with pytest.raises(ValueError):
            decode(raw)
    with pytest.raises(ValueError):
        compare("hook",decode(example("voices")),None)
    assert next(m for m in compare("hats",decode(example("hats",90)),None) if m.id=="b4-grid").a==1

@pytest.mark.parametrize("fault",["tempo","sustain","offset","meter","missing","late","duplicate"])
def test_unreliable_input(fault:str)->None:
    song=mido.MidiFile(file=BytesIO(example("voices")))
    track=song.tracks[0]
    if fault=="tempo":
        track.insert(3,mido.MetaMessage("set_tempo",tempo=400000))
    elif fault=="sustain":
        track.insert(3,mido.Message("control_change",control=64,value=127))
    elif fault=="offset":
        track[2].time=48
    elif fault=="meter":
        track[1].numerator=3
    elif fault=="missing":
        del track[0]
    elif fault=="late":
        track[-1].time+=1
    else:
        track.insert(3,track[2].copy())
    out=BytesIO()
    song.save(file=out)
    with pytest.raises(ValueError):
        decode(out.getvalue())


def test_opposing_changes()->None:
    a=decode(example("voices",12))
    b=decode(example("voices"))
    b=tuple(replace(n,pitch=n.pitch-12) if n.channel==0 and n.tick==5760 and
            n.pitch==min(p.pitch for p in b if p.tick==5760 and p.channel==0) else n for n in b)
    result=compare("voices",a,b)
    assert [(m.id,m.a,m.b) for m in result if m.a!=m.b]==[("b3-v3",12,0),("b4-v1",0,-12)]


def test_intentional_triplet()->None:
    notes=list(decode(example("hats")))
    hat=next(n for n in notes if n.tick==7200 and n.pitch==42)
    notes=[n for n in notes if not (n.tick>=7200 and n.pitch==42)]
    notes.extend(replace(hat,tick=t) for t in (7200,7360,7520))
    assert compare("hats",tuple(notes),None,True)[-1].a==0
    assert compare("hats",tuple(notes),None,False)[-1].a>0
