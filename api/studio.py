"""Four-bar practice room. Patterns store notes once; clips reference them."""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from coach.beat_lab import LANES, NOTES, PPQ, Pattern, schedule
from coach.history import database
from coach.weekly import LOCAL_ZONE
from . import classroom as c, rewards, midi


class Part(c.Model):
    name: str = Field(min_length=1,max_length=48)
    score: c.Score


class Clip(c.Model):
    pattern: int = Field(ge=0)
    bar: int = Field(ge=0,le=3)
    length: int = Field(ge=1,le=9600)


class Mixer(c.Model):
    mute: bool
    solo: bool
    volume: int = Field(ge=0,le=100)


class Project(c.Model):
    style: Literal["R&B","Trap"]
    patterns: list[Part] = Field(min_length=1,max_length=12)
    clips: list[Clip] = Field(max_length=24)
    mixer: list[Mixer] = Field(min_length=4,max_length=4)
    active: int = Field(ge=0)
    mode: Literal["PAT","SONG"]

    @model_validator(mode="after")
    def check(self) -> "Project":
        if self.active>=len(self.patterns) or any(clip.pattern>=len(self.patterns) for clip in self.clips):
            raise ValueError
        if sum(len(part.score.notes) for part in self.patterns)>256:
            raise ValueError
        for part in self.patterns:
            if not part.name.strip() or part.score.ppq!=PPQ or part.score.bpm!=self.patterns[0].score.bpm:
                raise ValueError
            for note in part.score.notes:
                if note.track not in LANES or (note.track!="Bass" and note.pitch!=NOTES[LANES.index(note.track)]):
                    raise ValueError
        return self


class State(c.Model):
    project: Project
    revision: int = Field(ge=0,le=2**53-1)


class Check(c.Model):
    state: State
    attempt_id: str = Field(max_length=36)


class Outcome(c.Model):
    passed: bool
    message: str
    saved: str
    xp: int


class Room(c.Model):
    draft: State
    target: Project
    initial: Project
    last: Outcome | None


MISSIONS={"clap":"clap","split":"split","mute":"mute","bass":"bass","arrange":"arrange","free":"free"}


def seed(mission: str,style: str,target: bool=False) -> Project:
    bpm=100 if style=="R&B" else 140
    hats=(1,3,5,7,9,11,13,15) if style=="R&B" else tuple(range(1,17))
    kicks=(1,9) if style=="R&B" else (1,7,11)
    clap=(5,14) if mission=="clap" and not target else (5,13)
    pattern=Pattern(bpm=bpm,steps=(kicks,clap,hats,(1,9)),swing=50,bass_ms=0)
    notes=[c.Note(track=LANES[h.lane],pitch=NOTES[h.lane],velocity=h.velocity,tick=h.tick,
                  length=2400 if h.lane==3 else 400) for h in schedule(pattern,False)]
    if mission=="bass":
        notes=[n for n in notes if n.track!="Bass"]+c.template("bass",not target).notes
    def part(name: str, items: list[c.Note]) -> Part:
        return Part(name=name,score=c.Score(notes=items,bpm=bpm,ppq=PPQ,beats=4,unit=4))
    parts=[part("Clap",notes)]
    clips=[Clip(bar=0,pattern=0,length=9600)]
    if target and mission=="split":
        parts=[part("Clap",[n for n in notes if n.track!="HiHat"]),
               part("HiHat",[n for n in notes if n.track=="HiHat"])]
        clips.append(Clip(bar=0,pattern=1,length=9600))
    if target and mission=="arrange":
        parts.append(part("Biến thể",notes+[c.Note(track="Kick",pitch=36,tick=9000,length=400,velocity=96)]))
        clips=[Clip(bar=i,pattern=int(i==3),length=9600) for i in range(4)]
    return Project(style=style,patterns=parts,clips=clips,active=0,mode="SONG",
                   mixer=[Mixer(mute=mission=="mute" and i==1 and not target,solo=False,volume=100)
                          for i in range(4)])


def events(project: Project, mix: bool=True) -> list[c.Note]:
    clips=project.clips if project.mode=="SONG" else [Clip(bar=0,pattern=project.active,length=9600)]
    solo=any(m.solo for m in project.mixer)
    result=[]
    for clip in clips:
        for n in project.patterns[clip.pattern].score.notes:
            if n.tick>=clip.length:
                continue
            channel=project.mixer[LANES.index(n.track)]
            if mix and (channel.mute or not channel.volume or (solo and not channel.solo)):
                continue
            result.append(n.model_copy(update={"tick":n.tick+clip.bar*9600,
                "length":min(n.length,clip.length-n.tick),
                "velocity":max(1,(n.velocity*channel.volume+50)//100) if mix else n.velocity}))
    return result


def evaluate(key: str,project: Project) -> tuple[bool,str]:
    expected=seed(key,project.style,True)
    if project.mode!="SONG":
        return False,"Bạn đang ở PAT. Chuyển sang SONG để kiểm tra Playlist."
    if key=="split" and not any({n.track for n in project.patterns[clip.pattern].score.notes}=={"HiHat"}
                                for clip in project.clips):
        return False,"HiHat chưa nằm trong clip riêng. Tách rồi nghe hai clip cùng ô."
    if key=="arrange" and (len(project.clips)!=4 or len({clip.pattern for clip in project.clips})<2):
        return False,"Cần bốn clip và một pattern biến thể ở ô thứ tư."
    def signature(items: list[c.Note]) -> list[tuple]:
        return sorted((n.tick,n.track,n.pitch,n.length,n.velocity) for n in items)
    reference=signature(events(expected))
    actual=signature(events(project))
    if reference!=actual or signature(events(project,False))!=reference:
        for lane in LANES:
            a=[n for n in actual if n[1]==lane]
            b=[n for n in reference if n[1]==lane]
            if a!=b:
                if len(a)!=len(b):
                    return False,f"{lane} phát {len(a)} nốt, mẫu có {len(b)}. Kiểm tra mute, solo và clip."
                for hit,ref in zip(a,b):
                    if hit!=ref:
                        return False,(f"{lane} ở tick {hit[0]}, MIDI {hit[2]}, dài {hit[3]}, velocity {hit[4]}. "
                                      f"Mẫu cần {ref[0]}, MIDI {ref[2]}, dài {ref[3]}, velocity {ref[4]}.")
        return False,"Có nốt bị che trong bản phối. Kiểm tra lại từng bè."
    return True,f"{len(reference)} nốt trong SONG khớp mẫu. Thử nghe riêng từng bè."


def schema(db: sqlite3.Connection) -> None:
    db.execute("CREATE TABLE IF NOT EXISTS studio_drafts(name TEXT PRIMARY KEY,payload TEXT NOT NULL)")
    db.execute("""CREATE TABLE IF NOT EXISTS studio_results(
        attempt TEXT PRIMARY KEY REFERENCES classroom_attempts(id), name TEXT NOT NULL, outcome TEXT NOT NULL)""")


def state(db: sqlite3.Connection,name: str,initial: Project) -> State:
    row=db.execute("SELECT payload FROM studio_drafts WHERE name=?",(name,)).fetchone()
    return State.model_validate_json(row[0]) if row else State(project=initial,revision=0)


def room(path: Path,key: str,style: str) -> Room:
    initial=seed(key,style)
    with database(path) as db:
        schema(db)
        name=key+"/"+style
        db.execute("BEGIN")
        draft=state(db,name,initial)
        last=db.execute("""SELECT outcome FROM studio_results s JOIN classroom_attempts a ON a.id=s.attempt
                          WHERE name=? AND json_extract(a.payload,'$.state.revision')=?
                          ORDER BY s.rowid DESC LIMIT 1""",(name,draft.revision)).fetchone()
        return Room(draft=draft,initial=initial,target=seed(key,style,True),
                    last=Outcome.model_validate_json(last[0]) if last else None)


def save(path: Path,key: str,item: State) -> State:
    style=item.project.style
    name=key+"/"+style
    with database(path) as db:
        db.execute("BEGIN IMMEDIATE")
        old=state(db,name,seed(key,style))
        updated=item.model_copy(update={"revision":item.revision+1})
        if old.revision!=item.revision:
            if old==updated:
                return old
            raise c.Conflict
        db.execute("INSERT OR REPLACE INTO studio_drafts VALUES(?,?)",(name,updated.model_dump_json()))
        return updated


def check(path: Path,key: str,item: Check) -> Outcome:
    attempt=str(UUID(item.attempt_id))
    project=item.state.project
    name=key+"/"+project.style
    original=seed(key,project.style)
    when=datetime.now(timezone.utc)
    if key=="free":
        raise ValueError
    with database(path) as db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT payload,result FROM classroom_attempts WHERE id=?",(attempt,)).fetchone()
        payload=item.model_dump_json()
        if row:
            if row[0]!=payload:
                raise c.Conflict
            return Outcome.model_validate_json(row[1])
        if state(db,name,original)!=item.state:
            raise c.Conflict
        previous=db.execute("""SELECT a.payload FROM studio_results s JOIN classroom_attempts a ON a.id=s.attempt
                                WHERE s.name=? ORDER BY s.rowid DESC LIMIT 1""",(name,)).fetchone()
        before=Check.model_validate_json(previous[0]).state.project if previous else original
        if previous and Check.model_validate_json(previous[0]).state.revision==item.state.revision:
            raise c.Conflict
        passed,message=evaluate(key,project)
        db.execute("INSERT INTO classroom_attempts VALUES(?,?,?)",(attempt,payload,"{}"))
        xp=0
        if (project.mode=="SONG" and events(project) and events(project)!=events(original)
                and events(project)!=events(before)):
            xp=rewards.grant(db,attempt,key+"/1",when.astimezone(LOCAL_ZONE).date(),passed)
        outcome=Outcome(passed=passed,message=message,saved=when.isoformat(),xp=xp)
        db.execute("UPDATE classroom_attempts SET result=? WHERE id=?",(outcome.model_dump_json(),attempt))
        db.execute("INSERT INTO studio_results VALUES(?,?,?)",(attempt,name,outcome.model_dump_json()))
        return outcome


def export(project: Project) -> bytes:
    score=project.patterns[0].score.model_copy(update={"notes":events(project)})
    return midi.encode(score,bars=4 if project.mode=="SONG" else 1)


def import_song(data: bytes,style: str) -> Project:
    bars=midi.decode_bars(data,4)
    return Project(style=style,patterns=[Part(name=f"Ô {i+1}",score=s) for i,s in enumerate(bars)],
                   clips=[Clip(pattern=i,bar=i,length=9600) for i in range(4)],
                   mixer=[Mixer(mute=False,solo=False,volume=100) for _ in LANES],
                   active=0,mode="SONG")
