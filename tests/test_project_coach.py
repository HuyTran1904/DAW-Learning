from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException
from api import backups
from api.classroom import migrate
from api.project_coach import guide
from api.projects16 import project
from tests.test_evidence17 import AB, C, KEY, record
from tests.test_project_handoff import READY


def attempt(**extra: str) -> dict[str,str]:
    return (dict(coachAim="Rõ chữ", coachHeard="Mất chữ cuối", coachGuess="Đuôi vang?",
                 coachChange="Bớt vang", coachAccess="Có project", coachResult="Có đánh đổi",
                 coachDecision="Bỏ", coachReason="Hẹp hơn", coachClient="Giữ không gian nhé?",
                 coachId=str(uuid4()),coachLevel="Từng bước",coachScene="voice",coachPair="C",
                 coachRef="3",coachSkill="space",coachNext="I06.06") | extra)


def test_v08_v13_restore_practice_and_append(tmp_path: Path) -> None:
    db = tmp_path/"local.db"
    migrate(db)
    base = AB | dict(refAB="1")
    project(db, record(0, base))
    trial = base | C | READY | dict(refC="2")
    project(db, record(1, trial, 3))
    final = trial | attempt() | dict(finalSlot="B",finalRevision="1",finalDigest="b"*64,refPack="3")
    plan=guide("brief",record(2,final,3).data,2)
    assert plan.can_finish and "vẫn chưa" in plan.unresolved and plan.retry
    for bad in (dict(coachNext="bad"),dict(coachAccess="Chỉ có stereo"),dict(coachReason="")):
        with pytest.raises(HTTPException):
            project(db,record(2,final|bad,3))
    original=project(db,record(2,final,3))
    raw=backups.backup(db)
    copy=backups.recover(tmp_path,raw,backups.recover(tmp_path,raw,"").digest)
    restored=tmp_path/f"recovered-{copy.identifier}.sqlite3"
    assert project(restored,KEY)==original
    assert project(restored,record(3,final,3)).versions[:3]==original.versions
    assert project(db,KEY)==original


@pytest.mark.parametrize("scene,verb", [("clap","tiếng vỗ"),("voice","reverb"),("bass","bass"),
    ("harmony","nốt đệm"),("loop","điệp khúc"),("level","RMS")])
def test_v06_exercise_pair(scene: str,verb:str) -> None:
    kind="beat" if scene=="clap" else "brief"
    v=AB | C | attempt(coachScene=scene,coachNotes="C4 và D4",coachBalanced="Đã so cùng mức",
                      blindNote="Ô 4 · phách 4 · Chưa rõ" if scene=="clap" else "B · 23 giây / C · 23 giây · 4.00 giây · Ghi nhận")
    def run(**change: str):
        data=record(2,v|change,0 if kind=="beat" else 3).data
        data.pads=[0,1,0,0]
        return guide(kind,data,2)
    plan=run()
    assert plan.can_finish and verb in plan.action and plan.skill
    assert len(plan.hypotheses)==2 and plan.next_unit!=run(coachOther="yes").next_unit
    assert plan.retry and plan.transfer and plan.request
    missing=run(coachNotes="",coachAccess="",blindNote="")
    assert not missing.can_finish and missing.missing
    if scene=="harmony":
        assert "nốt" in missing.missing


def test_v07_no_stem_inference_or_fake_markers() -> None:
    v=AB | C | attempt(coachAccess="Chỉ có stereo")
    for change in (dict(changed=""),dict(control="1:05"),dict(offsetC="5:00"),dict(control="0:23"),{}):
        plan=guide("brief",record(2,v|change,3).data,2)
        assert not plan.can_finish and plan.missing
        assert all(e.limit and e.check for e in plan.evidence)
        assert ("mốc" if change else "stereo") in plan.action
    plan=guide("brief",record(2,v|dict(coachAccess="Có project"),0).data,2)
    assert not any(e.source.startswith("Số đo") for e in plan.evidence)



def test_v09_v10_distinct_attempts_not_writes(tmp_path:Path) -> None:
    db=tmp_path/"test.db"
    migrate(db)
    def case(n:int,letters:str,a:dict[str,str]):
        request=record(n,AB|C|a,3)
        request.operation=str(uuid4())
        for w,s in zip(request.data.waves,letters):
            w.digest=s*64
        return request
    # Multiple edits, repeated operation and a conflicting tab on one book
    a=attempt(coachRef="")
    project(db,record(0,AB|a))
    draft=case(1,"abc",a)
    assert project(db,draft)==project(db,draft)
    with pytest.raises(HTTPException) as exc:
        project(db,case(1,"abc",a))
    assert exc.value.status_code==409
    a["coachRef"]="3"
    start=project(db,case(2,"abc",a)).practice
    assert start and start.count==1 and not start.reasons
    duplicate=project(db,case(3,"abc",attempt(coachRef="4"))).practice
    assert duplicate and not duplicate.reasons
    b=attempt(coachRef="5")
    repeat=project(db,case(4,"ade",b)).practice
    assert repeat and len(repeat.reasons)==2 and repeat.first==start.first
    assert "Bản 3" in repeat.reasons[0] and "Bản 5" in repeat.reasons[1]
    hidden=project(db,case(5,"ade",b|dict(coachHide="yes"))).practice
    assert hidden and not hidden.reasons
    stale=project(db,case(6,"ade",b|dict(control="0:14"))).practice
    assert stale and stale.status=="Cần kiểm lại"
    new=project(db,case(7,"af0",attempt(coachRef="8",coachLevel="Tự làm",coachResult="Tốt hơn",
        coachRequest="Đề nghị nghe lại chỗ nghỉ trước khi chốt"))).practice
    assert new and new.status=="Tự làm trên đề khác" and not new.reasons
    assert new.first==start.first and new.count==4
    assert not project(db,KEY.model_copy(update={"profile":"other"})).practice


@pytest.mark.parametrize("variant",["ok","malformed","timeout","stamp","lesson","claim","expired"])
def test_v11_v12_model_boundary(tmp_path: Path,variant:str) -> None:
    import asyncio
    import json
    import httpx
    from api.project_coach import PracticePreview
    from coach import teacher15 as teacher, quota15 as quota
    from coach.budget11 import Budget
    from tests.test_teacher15 import connected
    from tools.live15 import rehearsal
    with pytest.raises(ValueError):
        PracticePreview(scene="voice",level="Tự làm",coachClient="private")
    with pytest.raises(HTTPException):
        PracticePreview(scene="voice",level="private").packet()
    packet=PracticePreview(scene="voice",level="Tự làm",outcome="Có đánh đổi").packet()
    b=Budget(tmp_path/"mock")
    grant=quota.approve(b,"daily")
    if variant=="expired":
        quota.revoke(b,"daily")
    sent=[]
    def handle(request:httpx.Request) -> httpx.Response:
        sent.append(request)
        body=json.loads(request.content)
        assert json.loads(body["contents"][0]["parts"][0]["text"])==json.loads(json.dumps(packet.preview()))
        assert "private" not in request.content.decode()
        if variant=="timeout":
            raise httpx.ReadTimeout("synthetic")
        if variant=="malformed":
            return httpx.Response(200,content=b"not json")
        doc=rehearsal(request).json()
        if variant!="ok":
            part=doc["candidates"][0]["content"]["parts"][0]
            part["text"]=json.dumps(dict(json.loads(part["text"]),explanation={
                "stamp":"Nghe ở 0:25 và 0:42.","lesson":"Hãy học bài X01.06.","claim":"Bản thu này có giọng bị chìm."
            }[variant]))
        return httpx.Response(200,json=doc)
    result=asyncio.run(teacher.generate(b,packet,"1"*32,grant,lambda:True,connected,
        transport=httpx.MockTransport(handle)))
    assert len(sent)==int(variant!="expired")
    assert bool(result["lesson"])==(variant=="ok"),result["audit"]



def test_v13_limits_preserve_last_good_draft(tmp_path: Path) -> None:
    from fastapi.testclient import TestClient
    from api.main import create_app

    path=tmp_path/"local.db"
    headers={"x-classroom":"1"}
    base=attempt(coachRef="",coachPair="AB",coachClient="ệ"*700)
    base.update({f"note{i}":"a" for i in range(144-len(base))})
    with TestClient(create_app(path),base_url="http://localhost",headers=headers) as client:
        api="/api/v1/projects16/"
        first=client.post(api+"save",json=record(0,base,0).model_dump())
        assert first.status_code==200
        assert first.json()["practice"]["count"]==1
        body=record(1,base,0).model_dump()
        fields=body["data"]["answers"]
        fields.append({"key":"overflow","value":"X"})
        assert client.post(api+"save",json=body).status_code==422
        fields.pop()
        item=next(a for a in fields if a["key"]=="coachClient")
        item["value"]+="x"
        assert client.post(api+"save",json=body).status_code==422
        for item in fields:
            item["value"]="ệ"*700
        assert client.post(api+"save",json=body).status_code==413
        assert client.post(api+"read",json=KEY.model_dump()).json()==first.json()

