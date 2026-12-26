from pathlib import Path
import sqlite3
from uuid import uuid4

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

from api.main import create_app
from api.contracts import models
from api.classroom import example, feedback
from coach.curriculum import SKILLS
from coach.daily_practice import daily_tasks
from coach.weekly import LOCAL_ZONE
from datetime import datetime
from coach.learning_path import learning_path
from coach.progress import LessonProgress, save_progress
from coach.restore import restore
from coach.settings_ui import checked_backup


def client(path: Path) -> TestClient:
    return TestClient(create_app(path), base_url="http://127.0.0.1/api/v1/",
                      headers={"x-classroom":"1"})


def test_contract_types() -> None:
    target=Path(__file__).resolve().parents[1]/"frontend/src/models.ts"
    assert target.read_text(encoding="utf-8")==models()


def test_contract(tmp_path: Path) -> None:
    path = tmp_path/"test.sqlite3"
    save_progress(path,"pulse",LessonProgress(True))
    api = client(path)
    assert api.get("health").json() == {"schema":1}
    assert api.get("health").status_code == 200
    assert api.put("goal/bass_808").is_success
    home = api.get("home").json()
    assert home["path"] == list(learning_path("bass_808"))
    assert [s["id"] for s in home["lessons"]] == [s.id for s in SKILLS]
    assert next(s for s in home["lessons"] if s["id"]=="pulse")["steps"] == 1
    assert api.get("missing").status_code == 404
    assert api.put("goal/nope").status_code == 422
    assert api.put("draft", json={}).status_code == 422
    assert api.put("draft", json={},headers={"origin":"https://outside.example"}).status_code == 403
    draft = home["draft"]
    new = dict(draft,score=home["target"],step=1)
    saved = api.put("draft",json=new).json()
    assert saved["revision"]==1
    assert api.put("draft",json=new).json()==saved
    assert api.put("draft",json=draft).status_code==409
    assert client(path).get("home").json()["draft"]==saved
    body = dict(attempt_id=str(uuid4()),draft=saved,lesson="midi_edit",exercise="clap",content=1)
    result = api.post("attempts",json=body).json()
    assert result["passed"]
    assert result["xp"] == 10
    assert api.post(f"daily/{uuid4()}").json()["clap"]
    assert api.post("attempts",json=body).json()==result
    assert api.post("attempts",json=dict(body,draft=draft)).status_code==409
    snapshot=tmp_path/"copy.sqlite3"
    snapshot.write_bytes(checked_backup(path)[0])
    reopened=tmp_path/"other.sqlite3"
    restore(snapshot,reopened)
    assert client(reopened).get("home").json()["results"]==[result]
    assert client(reopened).post(f"daily/{uuid4()}").json()["clap"]
    assert client(reopened).post("attempts", json=body).json()==result
    assert client(reopened).get("home").json()["rewards"]["total"]==10


def test_bad_library(tmp_path: Path) -> None:
    db=tmp_path/"private.sqlite3"
    db.write_bytes(b"not a real database"*10)
    response=client(db).get("health")
    assert response.status_code==503 and "private" not in response.text


def test_measurements() -> None:
    score=example(True)
    assert "trễ 150 ms" in feedback(score)[1]
    score.notes[-1].tick=6600
    assert "sớm 150 ms" in feedback(score)[1]
    score.notes[-1].tick=7240
    assert feedback(score)[0]
    score.notes[-1].tick+=1
    assert not feedback(score)[0]
    score.notes[-1].pitch=40
    assert "MIDI 40" in feedback(score)[1]
    score.notes.append(score.notes[-1])
    assert "thừa" in feedback(score)[1]
    score.notes.clear()
    assert "thiếu" in feedback(score)[1]


def test_read_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db=tmp_path/"fixture.sqlite3"
    api=client(db)
    home=api.get("home").json()
    connect=sqlite3.connect
    monkeypatch.setattr(sqlite3,"connect",lambda *a, **kw: connect(db.as_uri()+"?mode=ro",uri=True))
    assert api.put("draft",json=dict(home["draft"],step=1)).status_code==503


def test_journal(tmp_path: Path) -> None:
    db=tmp_path/"fixture.sqlite3"
    api=client(db)
    home=api.get("home").json()
    assert home["today"] is None
    tasks=daily_tasks(db,datetime.now(LOCAL_ZONE).date())
    reasons={t.skill:t.reason for t in tasks}
    for lesson in home["lessons"]:
        assert lesson["reason"]==reasons.get(lesson["id"],"")
        assert lesson["prerequisites"]==list(next(s.prerequisites for s in SKILLS if s.id==lesson["id"]))
    body=dict(expected=None,skill="",minutes=15)
    assert api.post("minutes",json=body).is_success
    assert api.post("minutes",json=body).status_code==422
    assert api.post("minutes",json=dict(body,expected=15,skill="pulse")).is_success
    assert api.get("home").json()["minutes"]==30


def test_curriculum(tmp_path: Path) -> None:
    from coach.lesson_checks import CHECKS
    from coach.progress import load_progress
    db=tmp_path/"library.sqlite3"
    api=client(db)
    known=set()
    for skill in SKILLS:
        assert not set(skill.prerequisites)-known
        known.add(skill.id)
        detail=api.get("lessons/"+skill.id).json()
        assert detail["task"]==skill.assignment
        assert detail["question"]==CHECKS[skill.id].question
    assert api.get("lessons/missing").status_code==404
    url="lessons/pulse"
    assert api.get(url+"/audio").content.startswith(b"RIFF")
    draft=api.get(url).json()["notes"]
    assert api.put(url,json=dict(draft,studied=True,evidence="Nghe phách")).is_success
    assert api.put(url,json=draft).status_code==409
    assert load_progress(db)["pulse"].evidence=="Nghe phách"
    assert api.get("home").json()["resume"]=="pulse"
    assert api.post(url+"/answer",json={"choice":CHECKS["pulse"].answer}).json()["correct"]
    assert load_progress(db)["pulse"].steps==1
    assert api.get("home").json()["rewards"]["total"]==0


def test_roll_and_midi(tmp_path: Path) -> None:
    api=client(tmp_path/"roll.sqlite3")
    api.get("home")
    for key,lesson in (("bass","bass_808"),("triad","piano_triads")):
        url="exercises/"+key
        data=api.get(url).json()
        score=data["target"]
        score["notes"][0]["tick"]=7
        score["notes"][0]["length"]-=7
        score["notes"][0]["velocity"]=51
        binary=api.post("midi/export",json=score)
        assert binary.content.startswith(b"MThd")
        # MIDI events are serialized chronologically, independent of editor insertion order.
        assert api.post("midi",content=binary.content).json()==dict(
            score,notes=sorted(score["notes"],key=lambda note:(note["tick"],note["pitch"])))
        draft=api.put(url,json=dict(data["draft"],step=1,score=score)).json()
        result=api.post("attempts",json=dict(lesson=lesson,exercise=key,attempt_id=str(uuid4()),draft=draft,content=1))
        assert result.json()["passed"] and result.json()["xp"]==10
        assert api.get(url).json()["results"]==[result.json()]
    assert api.get("home").json()["results"]==[]
    for bad in (b"",b"not midi",binary.content[:20]):
        assert api.post("midi",content=bad).status_code==422
    assert api.post("midi",content=b"x"*65537).status_code==413


def test_studio_round_trip(tmp_path: Path) -> None:
    from api.studio import Project, events
    api=client(tmp_path/"studio.sqlite3")
    api.get("home")
    for style in ("R&B","Trap"):
        for key in ("clap","bass","mute","split","arrange"):
            url="studio/"+key
            room=api.get(url,params={"style":style}).json()
            target=room["target"]
            state=api.put(url,json={"project":target,"revision":0}).json()
            attempt={"state":state,"attempt_id":str(uuid4())}
            result=api.post(url+"/check",json=attempt).json()
            assert result["passed"] and result["xp"]==(10 if style=="R&B" else 0)
            assert api.post(url+"/check",json=attempt).json()==result
            assert api.get(url,params={"style":style}).json()["last"]==result
            midi=api.post("studio/export/midi",json=target)
            decoded=api.post("studio/import/midi",params={"style":style},content=midi.content)
            def hits(project: dict) -> list[tuple[int,int,int,int]]:
                return sorted((n.tick,n.pitch,n.length,n.velocity) for n in events(Project.model_validate(project)))
            assert hits(target)==hits(decoded.json())
    assert api.get("home").json()["rewards"]["total"]==50


def test_analyzer_parity(tmp_path: Path) -> None:
    from coach.audio import analyze
    from coach.history import snapshot
    from coach.lesson_audio import lesson_demo
    api=client(tmp_path/"metrics.sqlite3")
    audio=lesson_demo("gain")
    expected=snapshot(analyze(audio))
    response=api.post("analyze?save=true",content=audio,headers={"x-project":"A","x-version":"B"})
    assert response.status_code==200
    assert {m["name"]:m["value"] for m in response.json()["metrics"]}==expected
    assert api.get("versions").json()[0]["version"]=="B"
    for bad in (b"",audio[:60]):
        assert api.post("analyze",content=bad).status_code==422


def test_confirm_only_separate_copy(tmp_path: Path) -> None:
    db=tmp_path/"active.sqlite3"
    api=client(db)
    home=api.get("home").json()
    assert api.put("draft",json=dict(home["draft"],step=1,score=home["target"])).is_success
    data=api.post("backup",json={}).content
    info=api.post("recover",content=data).json()
    assert not info["identifier"] and not list(tmp_path.glob("recovered-*"))
    assert api.post("recover?confirm=wrong",content=data).status_code==422
    assert api.put("goal/groove").is_success
    before=db.read_bytes()
    result=api.post("recover",params={"confirm":info["digest"]},content=data).json()
    copy=tmp_path/("recovered-"+result["identifier"]+".sqlite3")
    assert copy.exists()
    restored=client(copy).get("home").json()
    assert restored["draft"]["score"]==home["target"]
    assert restored["goal"]==""
    assert db.read_bytes()==before
