"""Frozen identity and curriculum regressions. No learner data."""
from pathlib import Path
import csv

from api.selfstudy import catalog


def test_frozen_catalog() -> None:
    path = Path(__file__).parents[1] / "docs/zero/9.1/baseline.tsv"
    with path.open(encoding="utf8") as src:
        rows = list(csv.reader(src, delimiter="\t"))[1:]
    assert len(rows) == 350
    assert [(r[0], r[3], r[4]) for r in rows] == [
        (u.id, ",".join(u.legacy), u.goal) for u in catalog().values()
    ]


def test_silent_path_has_own_check_and_review() -> None:
    from api.depth91 import lesson
    course = lesson("Z01.08")
    assert "Z01.01" in {p.id for p in course.prerequisites}
    assert course.week != course.recall
    assert 2 <= len(course.criteria) < 6
    assert course.required == ["A"]

from datetime import datetime, timezone
from shutil import copyfile
import sqlite3

import pytest
from fastapi import HTTPException
from api.depth91 import ids, lesson, check_graph
from api.selfstudy import StudyLog, StudyLogWrite, StudyAnswer, WaveProof, validate, history
from api.song38 import Notebook


def test_depth_map() -> None:
    assert set(catalog()) == ids() and len(ids()) == 350
    check_graph(set(catalog()))
    for uid in ids():
        d = lesson(uid)
        assert d.version == catalog()[uid].version
        assert all(p.why and p.id != uid for p in d.prerequisites)
        assert not set(d.hints) & {d.assignment,d.week,d.recall,d.example}
        assert len({x.sign for x in d.problems}) == len(d.problems)
        assert all(len(set(c.levels)) == 4 for c in d.criteria)


def sample(uid: str) -> StudyLog:
    course = lesson(uid)
    return StudyLog(unit=uid,version=91,brief=1,help=0,state="submitted",marker="đối chiếu",
        choice="own", reason="ca thử", result="tự khai",confidence="thử nghiệm",
        participant="scenario" if course.participation else "",
        product="fixture",files=[WaveProof(slot=k,digest=k.lower()*64,seconds=1,peak=.1,rate=44100,channels=2)
                                for k in course.required],
        ratings=[1 if i in {c.axis for c in course.criteria} else -1 for i in range(6)],
        context="giả thuyết",feedback="",timing="",independent=False,
        answers=[StudyAnswer(prompt=p,value="bằng chứng thử") for p in course.evidence])


@pytest.mark.parametrize("uid",sorted(ids()))
def test_proof_rules(uid: str) -> None:
    base = sample(uid)
    validate(base,[])
    if lesson(uid).participation:
        absent = base.model_copy(update={"participant":""})
        with pytest.raises(HTTPException, match="hình thức tham gia"):
            validate(absent, [])
        validate(absent.model_copy(update={"state":"draft"}), [])
        for role in ("solo", "collaboration"):
            validate(base.model_copy(update={"participant":role}), [])
    for key,value in [("product"," "),("answers",[]),("marker","")]:
        invalid=base.model_copy(update={key:value})
        with pytest.raises(HTTPException):
            validate(invalid,[])
        validate(invalid.model_copy(update={"state":"draft"}),[])
    for answer in base.answers:
        value=answer.value
        answer.value=" "
        with pytest.raises(HTTPException):
            validate(base,[])
        answer.value=value
    for file in base.files:
        with pytest.raises(HTTPException):
            validate(base.model_copy(update={"files":[f for f in base.files if f.slot!=file.slot]}),[])
        if lesson(uid).measure=="stereo":
            for channels in (1, None):
                file.channels=channels
                with pytest.raises(HTTPException):
                    validate(base,[])
                validate(base.model_copy(update={"state":"draft"}),[])
            file.channels=2
        file.peak=0
        with pytest.raises(HTTPException):
            validate(base,[])
        file.peak=.1
    if len(base.files)>1:
        base.files[0].seconds+=.1
        with pytest.raises(HTTPException):
            validate(base,[])


def test_legacy_and_two_tabs(tmp_path: Path) -> None:
    key=Notebook(profile="Test",project="Case")
    book=tmp_path/"old"
    db=book.with_name("old.songs.sqlite3")
    first=sample("Z01.08").model_copy(update=dict(version=1,state="draft",help=2,answers=[]))
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE self_v1(profile, project, unit, revision, payload, saved DEFAULT CURRENT_TIMESTAMP)")
        con.execute("INSERT INTO self_v1 VALUES(?,?,?,?,?,?)",
                    (key.profile,key.project,first.unit,1,first.model_dump_json(exclude_defaults=True),"2026-01-01 12:01:00"))
    con.close()
    snapshot=tmp_path/"snapshot"
    copyfile(db,snapshot)
    old=history(book,key)
    assert old==history(book,key) and old[0].entry==first
    assert datetime.fromisoformat(old[0].saved).tzinfo==timezone.utc
    edit=StudyLogWrite(**key.model_dump(),entry=first.model_copy(update=dict(state="draft",result="continued")),parent=1)
    assert len(history(book,edit))==len(history(book,edit))==2
    edit.entry.help=3
    with pytest.raises(HTTPException) as conflict:
        history(book,edit)
    assert conflict.value.status_code==409
    copyfile(snapshot,db)
    assert history(book,key)==old
    assert history(tmp_path/"unrelated",key)==[]

def test_review_version_and_required_criteria() -> None:
    from api.selfstudy import RecordEntry
    base=sample("F04.02").model_copy(update={"state":"checked"})
    validate(base,[])
    for values in ([-1]*6, [-2]*6, [3]*6):
        with pytest.raises(HTTPException):
            validate(base.model_copy(update={"ratings":values}),[])
    records=[RecordEntry(revision=1,saved="2026-01-01 12:00:00Z",entry=base)]
    assisted=base.model_copy(update={"help":2,"brief":2,"challenge":"recall","product":"second"})
    validate(assisted,records)
    records.append(RecordEntry(revision=2,saved="2026-01-03 12:00:00Z",entry=assisted))
    for change in ({"version":1},{"challenge":"week"},{"help":1},{"independent":True}):
        with pytest.raises(HTTPException):
            validate(assisted.model_copy(update=change),records)


def test_index_offline_and_narrow(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    import socket
    from fastapi.testclient import TestClient
    from api.main import create_app
    monkeypatch.delenv("DAW_DISABLE_LOCAL_MODEL",raising=False)
    def no_io(*args: object,**kwargs: object) -> None:
        raise AssertionError("self study must never dial a model or remote service")
    with TestClient(create_app(tmp_path/"empty"),base_url="http://localhost") as client:
        monkeypatch.setattr(socket.socket,"connect",no_io)
        index=client.get("/api/v1/self/index")
        assert len(index.content)<len(client.get("/api/v1/self/units").content)*.55
        assert len(index.json())==350
        for card in index.json():
            if card["version"]==91:
                url="/api/v1/self/lesson/"+card["id"]
                assert client.get(url).json()==lesson(card["id"]).model_dump()
        assert client.get("/api/v1/self/lesson/invalid").status_code==404
        headers={"x-classroom":"1"}
        payload=dict(profile="qa",project="test",parent=0,entry=sample("F04.02").model_dump())
        assert client.put("/api/v1/self/save",headers=headers,json=payload).status_code==200
        assert client.post("/api/v1/self/read",headers=headers,json={"profile":"qa","project":"test"}).json()[0]["entry"]["version"]==91


def test_check_for_recycled_prose() -> None:
    from difflib import SequenceMatcher
    import re
    def remove_terms(text: str) -> str:
        return " ".join(w for w in re.findall(r"[^\W\d_]+",text.lower())
                        if w not in set("bản một và lại nếu có tại khi trước sau để của trong thử kiểm giữ cho với thì đoạn bạn theo mức wav midi fl studio pop rock funk retro".split()))
    for field in ("predict","example","assignment","recall","week","review","exception"):
        other: dict[str,str]={}
        for uid in sorted(ids()):
            current=remove_terms(getattr(lesson(uid),field))
            for key,earlier in other.items():
                matcher=SequenceMatcher(None,earlier,current)
                if matcher.quick_ratio()>.8:
                    assert matcher.ratio()<.8,(uid,key,field)
            other[uid]=current

def test_only_resume_legacy_attempt_from_current_ui(tmp_path: Path) -> None:
    from api.main import create_app
    from fastapi.testclient import TestClient
    key=Notebook(profile="qa",project="restore")
    old=sample("F01.01").model_copy(update={"version":1,"answers":[],"ratings":[1]*6,"state":"draft","help":1})
    payload=StudyLogWrite(**key.model_dump(),entry=old,parent=0)
    db=tmp_path/"legacy.sqlite3"
    with TestClient(create_app(db),base_url="http://localhost") as client:
        def write() -> int:
            return client.put("/api/v1/self/save",headers={"x-classroom":"1"},json=payload.model_dump()).status_code
        assert write()==409
        history(db,payload)
        payload.parent=1
        payload.entry.state="checked"
        assert write()==200
        payload.parent=2
        payload.entry.brief=2
        assert write()==409
        payload.entry=sample("F01.01").model_copy(update={"brief":2,"challenge":"practice"})
        assert write()==200
        assert [(r.entry.help,r.entry.version) for r in history(db,key)]==[(1,1),(1,1),(0,91)]

def test_edge_report_requires_verified_complete_run(tmp_path: Path) -> None:
    import json
    from hashlib import sha256
    from tools.depth91 import verified_log

    log = "  ok 1 test › home keyboard resume, failed attempt and review @pc (2s)\n  1 passed (2s)\n"
    (tmp_path / "run.json").write_text('{"label":"fixture"}', encoding="utf8")
    def record(body: str, code: int = 0, skipped: int = 0) -> None:
        raw = body.encode()
        (tmp_path / "edge.log").write_bytes(raw)
        step = {"step":"edge", "exit":code, "log_sha256":sha256(raw).hexdigest(),
                "counts":{"passed":1, "failed":0, "skipped":skipped, "errors":0}}
        (tmp_path / "steps.jsonl").write_text(json.dumps(step), encoding="utf8")

    record(log)
    assert verified_log(tmp_path, "fixture") == log
    (tmp_path / "edge.log").write_bytes(log.replace("home", "other").encode())
    with pytest.raises(ValueError):
        verified_log(tmp_path, "fixture")
    for body, code, skipped in [(log,1,0),(log,0,1),(log+"  1 failed\n",0,0),
                                (log.replace("1 passed","2 passed"),0,0)]:
        record(body,code,skipped)
        with pytest.raises(ValueError):
            verified_log(tmp_path, "fixture")

def test_v1_replay_uses_frozen_wav_rules() -> None:
    # An upgrade may add WAV requirements only for new attempts.
    old = sample("F01.01").model_copy(update={"version":1, "answers":[], "files":[]})
    for uid in catalog():
        entry = old.model_copy(update={"unit":uid})
        required = {"Z01.08":"A", "P02.06":"AB", "A01.10":"AB"}.get(uid, "")
        for slot in required:
            with pytest.raises(HTTPException) as missing:
                validate(entry, [])
            assert missing.value.status_code == 422
            entry = entry.model_copy(update={"files":[*entry.files, WaveProof(
                slot=slot, digest=slot.lower()*64, seconds=2, peak=.1, rate=44100)]})
        validate(entry, [])

def test_inventory_keeps_manual_evidence_only_on_reviewed_revision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tools import depth91

    copyfile(depth91.DOC / "baseline.tsv", tmp_path / "baseline.tsv")
    monkeypatch.setattr(depth91, "DOC", tmp_path)
    monkeypatch.setattr(depth91, "RUN", tmp_path)
    (tmp_path / "case-fixture").mkdir()
    monkeypatch.setattr(depth91, "verified_log", lambda *_: "")
    depth91.inventory(["fixture"])
    file = tmp_path / "progress.tsv"

    def rows() -> list[list[str]]:
        with file.open(encoding="utf8", newline="") as f:
            return list(csv.reader(f, delimiter="\t"))

    def write(data: list[list[str]]) -> None:
        with file.open("w", encoding="utf8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(data)

    data = rows()
    assert data[1][0] == "Z01.01"
    manual = ["fixture DAW", "fixture reviewer", "fixture learner"]
    data[1][9:12] = manual
    write(data)
    depth91.inventory(["fixture"])
    data = rows()
    assert data[1][9:12] == manual
    assert data[2][9:12] == ["", "", ""]
    for column in (5, 13):
        changed = [row.copy() for row in data]
        changed[1][column] = "other revision"
        write(changed)
        saved = file.read_bytes()
        with pytest.raises(ValueError, match="Z01.01"):
            depth91.inventory(["fixture"])
        assert file.read_bytes() == saved

def test_creative_briefs_preserve_original_modes() -> None:
    from api.selfstudy import table
    base = {row[0]:row[2] for row in table("selfmodules")}
    for module, original in base.items():
        modes = []
        for n, code in enumerate(original,1):
            uid = f"{module}.{n:02}"
            unit = catalog()[uid]
            modes.append(unit.mode)
            if unit.legacy_mode is not None:
                assert unit.level in (4,5) and unit.version == 91
                assert unit.mode == 5 and unit.legacy_mode == int(code) != 5
                assert lesson(uid).creation and len(lesson(uid).criteria) >= 2
            else:
                assert unit.mode == int(code)
        assert set(modes) == {1,2,3,4,5}
        if module.startswith(("A","R")) and all(f"{module}.{n:02}" in ids() for n in range(1,11)):
            assert modes.count(5) >= (3 if module.startswith("A") else 4)

def test_three_way_objective_preserves_old_instructions() -> None:
    unit = catalog()["A02.10"]
    assert unit.listen == lesson(unit.id).objective
    assert "ba phương án" in unit.listen
    assert unit.legacy_listen and "nộp hai phương án" in unit.legacy_listen

def test_three_style_briefs_are_comparable_only_for_v91() -> None:
    from api.selfstudy import Deliverable
    works = [Deliverable(name=str(i),code=str(i),origin="tự làm",first="nháp",response="tự nghe",final=f"v{i}",receipt="kiểm gói",source="self",approach_a="giữ trục",approach_b="dời vai") for i in range(3)]
    checked = sample("A08.10").model_copy(update={"state":"checked","works":works})
    validate(checked,[])
    for value in (" ", " GIỮ TRỤC "):
        works[1].approach_b=value
        with pytest.raises(HTTPException):
            validate(checked,[])
        validate(checked.model_copy(update={"state":"draft"}),[])
    validate(checked.model_copy(update={"version":1,"ratings":[1]*6}),[])

@pytest.mark.parametrize("uid", ["R03.10","A01.10"])
def test_revised_audio_belongs_to_specific_submitted_pair(uid: str) -> None:
    from api.selfstudy import RecordEntry

    first = sample(uid)
    assert lesson(uid).media == "revision"
    history = [RecordEntry(revision=1, saved="2026-01-02 00:00:00Z", entry=first)]
    corrected = first.files[0].model_copy(update={"slot":"C","digest":"c"*64})
    final = first.model_copy(update={
        "files":[*first.files,corrected], "state":"checked","feedback":"đã so hai cách"
    })
    validate(final,history)
    with pytest.raises(HTTPException):
        validate(final,[])
    with pytest.raises(HTTPException):
        validate(final.model_copy(update={"feedback":"  "}),history)
    for state in ("checked","submitted"):
        other = first.files[1].model_copy(update={"digest":"d"*64})
        with pytest.raises(HTTPException):
            validate(final.model_copy(update={"state":state,"files":[first.files[0],other,corrected]}),history)


def test_portfolio_across_levels_offline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Use only fixture metadata. Copy closed scratch books, never a learner's library."""
    import socket

    from fastapi.testclient import TestClient

    from api.main import create_app
    from api.selfstudy import Deliverable, RecordEntry

    stages = {
        "Z01.08": 0, "Z02.10": 1, "F05.10": 5, "P07.10": 5, "I08.10": 5,
        "A01.10": 0, "A08.10": 3, "R02.10": 0, "R03.10": 0, "R05.10": 3,
    }
    book = Notebook(profile="QA", project="Qua sáu cấp")
    other = Notebook(profile=book.profile, project="Sổ khác")
    unknown = Notebook(profile="Khác", project=book.project)
    monkeypatch.delenv("DAW_DISABLE_LOCAL_MODEL", raising=False)
    db = tmp_path / "qa"
    headers = {"x-classroom": "1"}

    def deny_connection(*args: object, **kwargs: object) -> None:
        raise AssertionError("Unexpected connection while reading or saving a study book")

    def read(client: TestClient, key: Notebook) -> list[RecordEntry]:
        result = client.post("/api/v1/self/read", headers=headers, json=key.model_dump())
        assert result.status_code == 200
        return [RecordEntry.model_validate(r) for r in result.json()]

    def save(client: TestClient, key: Notebook, entry: StudyLog, parent: int, status: int = 200) -> None:
        item = StudyLogWrite(**key.model_dump(), entry=entry, parent=parent)
        result = client.put("/api/v1/self/save", headers=headers, json=item.model_dump())
        assert result.status_code == status, (entry.unit, result.text[:200])

    def work(uid: str, i: int) -> Deliverable:
        return Deliverable(
            name=f"QA {i}", code=f"QA-{i}", origin="fixture", first=f"{uid}-{i}-1",
            final=f"{uid}-{i}-2", response="thử", receipt="QA", source="scenario",
            approach_a="thử A", approach_b="thử B", location=f"QA-{i}/v2", delivery="QA",
        )

    # Let Windows create asyncio's internal socket pair before blocking connections.
    with TestClient(create_app(db), base_url="http://localhost") as client, monkeypatch.context() as local:
        local.setattr(socket.socket, "connect", deny_connection)
        for uid, count in stages.items():
            entry = sample(uid)
            entry.product = "QA-0"
            entry.help = int(uid == "Z01.08")
            entry.route = "guide" if entry.help else "solo"
            entry.state = "draft"
            save(client, book, entry, 0)
            entry.state = "submitted"
            save(client, book, entry, 1)
            entry.state = "checked"
            if count:
                save(client, book, entry, 2, 422)
                entry.works = [work(uid, i) for i in range(count)]
                entry.handover = "QA"
            if uid in ("A01.10", "R03.10"):
                save(client, book, entry, 2, 422)
                entry.feedback = "QA"
                entry.files.append(entry.files[0].model_copy(update={"slot": "C", "digest": "c"*64}))
            save(client, book, entry, 2)
            save(client, book, entry, 2)
            save(client, book, entry.model_copy(update={"marker": "stale"}), 2, 409)
        expected = read(client, book)
        assert len(expected) == 3 * len(stages)
        assert [r.entry.unit for r in expected if r.entry.state == "checked"] == list(stages)
        assert [r.entry.help for r in expected] == [1]*3 + [0]*27
        assert all(r.entry.product == "QA-0" for r in expected)
        assert sum(len(r.entry.works) for r in expected) == sum(stages.values())
        draft = sample("Z01.08").model_copy(update={"state": "draft", "help": 3, "product": "QA-0"})
        assert not read(client, other)
        save(client, other, draft, 0)

    for path in (db, tmp_path / "copy1", tmp_path / "copy2"):
        if path != db:
            copyfile(db.with_suffix(".songs.sqlite3"), path.with_suffix(".songs.sqlite3"))
        with TestClient(create_app(path), base_url="http://localhost") as client, monkeypatch.context() as local:
            local.setattr(socket.socket, "connect", deny_connection)
            assert read(client, book) == expected
            assert [r.entry for r in read(client, other)] == [draft]
            assert not read(client, unknown)
