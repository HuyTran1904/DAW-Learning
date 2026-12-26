"""Original PC genre workshops. Check publication rights on each open and download."""
from base64 import b64encode
import csv
from pathlib import Path

from fastapi import APIRouter, Response, HTTPException

from coach import knowledge as kb
from coach.grading_library import citation
from coach.lab_audio import STUDIES, example
from coach.practice_score import wav_pair
from .classroom import Model
from .mix_coach import CoachClip

router=APIRouter()
STYLES={
    "rnb":"Pop R&B · Contemporary / Alternative",
    "neo":"Neo-Soul",
    "pop":"Modern Pop · Synth Pop / V-Pop",
    "trap":"Trap · Melodic Trap / Hip-hop",
    "ballad":"Pop Ballad",
}


class Workshop(Model):
    id: str
    style: str
    position: int
    title: str
    goal: str
    prerequisite: str
    action: str
    listen: str
    check: str
    pitfall: str
    exception: str
    hint: str
    reference: str
    section: str
    url: str
    source: str
    pair: str
    study: str
    next_id: str
    index_version: str


class WorkshopAudio(Model):
    clips: list[CoachClip]
    seconds: float
    bpm: int
    prompt: str


def workshops(root: Path) -> list[Workshop]:
    with Path(__file__).resolve().parents[1].joinpath("coach/labs37.tsv").open(encoding="utf8") as f:
        rows=list(csv.DictReader(f,delimiter="\t"))
    ids=tuple(dict.fromkeys(r["source"] for r in rows))
    version,sources=kb.lookup(ids,root)
    active={s["id"]:s for s in sources if kb.permitted(s)}
    items=[]
    for prefix,style in STYLES.items():
        track=[row for row in rows if row["id"].startswith(prefix+"-")]
        for index,r in enumerate(track):
            s=active.get(r["source"])
            if not s:
                # Hide the source-dependent lesson, never invent a replacement.
                continue
            prior=track[index-1] if index else None
            before=prior["title"] if prior and prior["source"] in active else "Biết đặt và phát một nốt trong Piano roll"
            following=next((item["id"] for item in track[index+1:] if item["source"] in active),"")
            items.append(Workshop(**r,style=style,position=index+1,prerequisite=before,
                        next_id=following,reference=s["author"]+" · "+s["title"],
                        section=s["section"],url=citation(s),index_version=version,study="Tự thực hành" if r["pair"]=="self" else STUDIES[r["pair"]][0]))
    if version != kb.active(root):
        raise ValueError("study index changed")
    return items


@router.get("/workshops")
def catalog() -> list[Workshop]:
    return workshops(kb.DEFAULT)


def current(key: str,root: Path) -> Workshop:
    selected=next((item for item in workshops(root) if item.id==key),None)
    if not selected or selected.pair=="self":
        raise HTTPException(404,"Bài đã gỡ hoặc không còn trong thư viện.")
    return selected


@router.get("/workshops/{key}/audio")
def audition(key: str) -> WorkshopAudio:
    item=current(key,kb.DEFAULT)
    a,b=[example(item.pair,variant) for variant in (False,True)]
    clips=[CoachClip(name=name,wav=b64encode(wave).decode("ascii"),harmony=list(score.labels))
           for name,wave,score in zip(("A · Bản đầu","B · Biến thể"),wav_pair(a,b),(a,b),strict=True)]
    if current(key,kb.DEFAULT)!=item:
        raise ValueError("study changed")
    return WorkshopAudio(clips=clips,seconds=a.seconds,bpm=a.bpm,prompt=STUDIES[item.pair][-1])


@router.get("/workshops/{key}/{variant}.mid")
def export(key: str, variant: str) -> Response:
    if variant not in ("A","B"):
        raise HTTPException(404)
    item=current(key,kb.DEFAULT)
    data=example(item.pair,variant=="B").midi()
    return Response(data,media_type="audio/midi",headers={
        "Content-Disposition":f'attachment; filename="{item.id}-{variant}.mid"',
        "Cache-Control":"no-store",
    })
