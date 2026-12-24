from base64 import b64decode
from io import BytesIO
from pathlib import Path
import mido
import numpy as np
import pytest
from scipy.io import wavfile
from coach.practice_score import RATE
from coach.style66 import lesson,pair,encode,weighted,validate_pair
from api.coaching import coach,Question


@pytest.mark.parametrize("style",["R&B","Trap","Modern Pop"])
@pytest.mark.parametrize("focus",[1,2,3])
@pytest.mark.parametrize("root,bpm,bars",[("D",88,4),("F#",140,8),("Bb",60,3)])
def test_score_drives_pcm_and_midi(style:str,focus:int,root:str,bpm:int,bars:int)->None:
    a,b=pair(style,focus,root,False,bpm,bars,False)
    if style=="R&B" and focus==2:
        assert [i for i,(x,y) in enumerate(zip(a.labels,b.labels)) if x!=y]==[min(4,bars)-1]
    else:
        assert a.labels==b.labels
    assert a.notes!=b.notes
    assert validate_pair(a,b,style,focus)
    assert not validate_pair(a,a,style,focus)
    waves=encode(a,b)
    levels=[]
    for s,w in zip((a,b),waves,strict=True):
        sr,x=wavfile.read(BytesIO(w))
        assert sr==RATE and abs(len(x)-s.seconds*sr)<1 and np.max(abs(x))<=.91
        assert np.any(abs(x[:500])>.001) and np.max(abs(x[-50:]))==0
        assert np.corrcoef(x,s.render())[0,1]>.99999
        levels.append(weighted(x))
        f=mido.MidiFile(file=BytesIO(s.midi()))
        assert abs(f.length-s.seconds)<.00001
        tick=0
        events=[]
        active=set()
        for msg in f.tracks[0]:
            tick+=msg.time
            if msg.type=="set_tempo":
                assert msg.tempo==mido.bpm2tempo(bpm)
            if msg.type=="note_on":
                assert (msg.channel,msg.note) not in active
                active.add((msg.channel,msg.note))
                events.append((tick,msg.note,msg.velocity,msg.channel))
            if msg.type=="note_off":
                active.remove((msg.channel,msg.note))
        assert not active and sorted(events)==sorted((n.tick,n.pitch,n.velocity,n.channel) for n in s.notes)
        assert any(n.channel==9 and n.pitch==36 for n in s.notes)
    assert abs(20*np.log10(levels[0]/levels[1]))<.05
    assert waves[0]!=waves[1]
    solo=pair(style,focus,root,False,bpm,bars,True)
    assert all(set(t.notes)<set(s.notes) for s,t in zip((a,b),solo,strict=True))
    if style=="Trap" and focus==1:
        extra=set(b.notes)-set(a.notes)
        assert len(extra)==2 and all(n.tick>=min(bars,4)*1920-480 and n.pitch==42 for n in extra)


def test_api_excerpts_and_lessons(tmp_path: Path) -> None:
    a=coach(Question(question="Viết vòng hợp âm Trap 16 ô Rê thứ 60 BPM"),root=tmp_path)
    b=coach(Question(question="Nghe cách phối 1",conversation=a.conversation),root=tmp_path)
    assert b.demo_seconds==32 and len(b.clips)==2 and "hi-hat" in b.next_action
    assert b.clips[0].revision==b.conversation.revision
    assert len(b.clips[0].harmony)==8 and b.style_focus==1
    assert b64decode(b.clips[0].midi)!=b64decode(b.clips[1].midi)
    assert "Piano roll" in lesson("R&B",1,4)

def test_unchanged_drum_stems_and_actual_voice_motion() -> None:
    from dataclasses import replace
    def stem(s,channel:int):
        return replace(s,notes=tuple(n for n in s.notes if n.channel==channel and n.pitch!=42)).render()
    a,b=pair("Trap",1,"D",False,88,8,False)
    assert np.array_equal(stem(a,9),stem(b,9))
    def travel(s)->int:
        notes=np.array([n.pitch for n in s.notes if n.channel==0]).reshape(-1,3)
        return int(abs(np.diff(notes,axis=0)).sum())
    a,b=pair("R&B",1,"D",False,88,4,False)
    assert travel(b)<travel(a)
    assert np.array_equal(stem(a,1),stem(b,1))
    # Remove the unchanged bass, kick and chord stems. A fill may not change
    # unrelated drum timbres later in the take.
    a,b=pair("Trap",1,"D",False,88,8,False)
    assert np.array_equal(a.render()[round(a.seconds*RATE/2):],b.render()[round(b.seconds*RATE/2):])
