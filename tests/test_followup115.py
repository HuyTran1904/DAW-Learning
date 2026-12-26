import pytest
from coach import knowledge
from api.coaching import Question, coach
from coach.gemini11 import Context
from coach.teaching11 import TeachingPlan, verify


@pytest.fixture(scope="module")
def root(tmp_path_factory):
    folder = tmp_path_factory.mktemp("kb115")
    knowledge.build(folder)
    return folder


@pytest.mark.parametrize("prompt", [
    "Mình chưa muốn tăng lên 100 BPM",
    "Tôi vẫn chưa muốn tăng lên 100 BPM",
    "Mình tạm thời chưa muốn tăng lên 100 BPM",
    "Tạm thời đừng tăng lên 100 BPM nhé",
    "Giờ mình chưa muốn đổi sang Mi thứ",
    "Mình chưa muốn bạn đổi sang Mi thứ",
    "Bạn nghĩ sao nếu mình tăng lên 100 BPM?",
])
def test_keep_state(prompt, root):
    opts = dict(daw="FL Studio", guided=True, local=False)
    first = coach(Question(question="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM",
                           **opts), root=root)
    answer = coach(Question(question=prompt, previous=first.topic,
                            symbol=first.symbol, conversation=first.conversation,
                            **opts), root=root)
    current = answer.conversation.composition
    assert (current.key, current.tempo) == ("D", 88)


@pytest.mark.parametrize("conclusion,should_pass", [
    ("Bản B gần đích hơn bản A.", True),
    ("Bản B xa đích hơn bản A.", False),
])
def test_direction(conclusion, should_pass):
    fact = "Vị trí ô bốn · A lệch 120 tick, B lệch 0 tick · B gần đích hơn"
    context = Context(question="So A/B", facts=["M0|" + fact])
    plan = TeachingPlan(
        direct=conclusion, action="So sánh bản gốc và bản sửa.",
        check="Đo lại cùng đoạn.", limit="Chỉ trong đoạn được cung cấp.",
        hypothesis="", followup="",
        claims=[dict(kind="measured", evidence_ids=["M0"], text=fact)])
    if should_pass:
        verify(context, plan)
    else:
        with pytest.raises(ValueError):
            verify(context, plan)

def test_false_teaching_with_true_source(tmp_path,root,monkeypatch):
    import asyncio,json,httpx
    from types import SimpleNamespace
    from unittest.mock import AsyncMock
    from uuid import uuid4
    from api import lesson11
    from coach.budget11 import Budget,Settings
    from coach.gemini11 import Action, generate
    from tests.test_gemini11 import BAIT, reply, lesson_data
    db=tmp_path/"local"
    monkeypatch.setenv("GEMINI_API_KEY",BAIT)
    monkeypatch.setattr(knowledge,"DEFAULT",root)
    version=knowledge.active(root)
    monkeypatch.setattr(knowledge,"active",lambda *args:version)
    config=Budget(db).status(Settings(provider="gemini",consent=True))
    q=Question(question="EQ là gì?",daw="FL Studio",guided=True)
    calls=[]
    def mislead(req):
        fact=json.loads(json.loads(req.content)["contents"][0]["parts"][0]["text"])["facts"][0]
        assert fact.startswith("S0|")
        data=lesson_data()
        data.update(claims=[dict(kind="reference",text=fact[3:],evidence_ids=["S0"])])
        data[field]="EQ chỉ có thể thay đổi tốc độ phát nhạc."
        calls.append(field)
        return reply(data)
    async def simulate(*args,**kwargs):
        return await generate(*args,**kwargs,transport=httpx.MockTransport(mislead))
    monkeypatch.setattr(lesson11,"generate",simulate)
    for field in ("direct","action","check","hypothesis","limit","followup"):
        q.cloud=Action(id=str(uuid4()),epoch=config["epoch"])
        a=coach(q,root=root)
        r=asyncio.run(lesson11.augment(SimpleNamespace(is_disconnected=AsyncMock(return_value=False)),q,a,db))
        assert r.lesson11 is None and r.cloud.status=="fallback" and "âm sắc" in r.summary
    assert len(calls)==6


@pytest.mark.parametrize("rule,target,upper,a,b,result",[
    ("target",10,None,-4,8,"closer"),("target",0,None,0,-2,"farther"),
    ("target",0,None,-4,4,"equal"),("higher",None,None,-4,-2,"closer"),
    ("lower",None,None,-4,-2,"farther"),("range",5,10,5,8,"equal"),
    ("describe",None,None,3,1,"unknown"),("target",0,None,2,None,"unknown")])
def test_distance(rule,target,upper,a,b,result):
    from coach.evidence12 import MetricPair
    pair=MetricPair(id="x",finding="x",region="bar",unit="tick",revision="r",
        criterion="local",a=a,b=b,target=target,upper=upper,rule=rule)
    assert pair.direction(revision="r",unit="tick")==result
    assert pair.direction(revision="r",unit="ms")=="unknown"
    assert pair.direction(revision="old",unit="tick")=="unknown"
    assert pair.direction(revision="r",unit="tick",aligned=False)=="unknown"


def test_three_intents_and_continue(root):
    def ask(text,prior=None):
        return coach(Question(question=text,daw="FL Studio",guided=True,
                              conversation=prior.conversation if prior else None),root=root)
    a=ask("Lời hát khó nghe, phần điệp khúc yếu hơn verse và kick bị bass che")
    assert "verse" in a.summary and a.conversation.pending==["vocal","bass"]
    b=ask("Còn phần kia thì sao?",a)
    assert "giọng" in b.summary and b.conversation.pending==["bass"]
    c=ask("Còn phần kia thì sao?",b)
    assert "stem" in c.summary and not c.conversation.pending
    assert "âm sắc" in ask("Bạn ơi cho mình hỏi EQ là gì vậy?").summary
    r=ask("Sidechain compression dùng như thế nào vậy?")
    assert r.sources[0].id.startswith("fl-duck:") and "kick" in r.explanation


def test_held_charge_only_cleared_with_proof(tmp_path,monkeypatch):
    from coach.budget11 import Budget,Settings
    from coach.gemini11 import Action
    from tests.test_gemini11 import BAIT,call
    from tools.reconcile12 import confirm
    from uuid import uuid4
    import httpx
    db=tmp_path/"library"
    monkeypatch.setenv("GEMINI_API_KEY",BAIT)
    led=Budget(db)
    epoch=led.status(Settings(provider="gemini",consent=True,limit=.05))["epoch"]
    calls=[]
    def forbidden(req):
        calls.append(req.url.host)
        return httpx.Response(403)
    def submit():
        return call((db,Action(id=str(uuid4()),epoch=epoch)),forbidden,auto=True)[0]
    a=submit()
    assert a.reason=="http_403" and a.held and submit().reason=="budget" and len(calls)==1
    assert Budget(db).status()["held"]==.0306
    proof=tmp_path/"test-only.txt"
    proof.write_text("Synthetic provider evidence for request "+a.request_id)
    assert confirm(db,a.request_id,proof) and not confirm(db,a.request_id,proof)
    assert led.trials()["count"]==1 and led.status()["available"]==.05
    b=submit()
    assert b.held and len(calls)==2 and not confirm(db,b.request_id,proof)
    assert Budget(db).trials()["count"]==2


def test_upgrade_and_restore_copy(tmp_path):
    import sqlite3
    from coach.budget11 import Budget
    ledger=Budget(tmp_path/"profile")
    with sqlite3.connect(ledger.file) as db:
        db.execute("create table calls(id text primary key, month text,cost integer,state text,auto integer,inputs integer,outputs integer,thoughts integer)")
        db.execute("insert into calls values('old','2025-12',30600000,'held',1,0,0,0)")
    assert ledger.trials()["count"]==1
    backup=ledger.file.with_suffix(".pre12.sqlite3")
    restored=Budget(tmp_path/"recovered")
    restored.file.write_bytes(backup.read_bytes())
    assert restored.trials()==ledger.trials()


def test_live_ledger_consent_replay_concurrency(tmp_path):
    from coach.budget11 import Budget,Settings
    from concurrent.futures import ThreadPoolExecutor
    db=tmp_path/"stable"
    ledger=Budget(db)
    assert ledger.reserve("old","0"*32,True,"L1")=="consent"
    epoch=ledger.status(Settings(provider="gemini",consent=True))["epoch"]
    def reserve(i):
        return Budget(db).reserve(str(i),epoch,True,"L3")
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(reserve,range(5)))
    assert results.count("")==1 and results.count("duplicate")==4
    assert Budget(db).trials()["remaining"]==2
    ledger.status(Settings())
    assert ledger.reserve("new",epoch,True,"L1")=="consent"


def test_runner_blocked_without_permission(monkeypatch):
    from tools import live12
    monkeypatch.delenv("DAW_GEMINI_LIVE",raising=False)
    monkeypatch.setattr(live12,"report",lambda:{})
    monkeypatch.setattr(live12,"run_ui",lambda *_:pytest.fail("unauthorized send"))
    assert live12.execute(True,"L1",False)==2
