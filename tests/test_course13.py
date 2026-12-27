from pathlib import Path
import pytest
from coach import course13 as c, knowledge as kb
from api.main import create_app
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def root(tmp_path_factory) -> Path:
    path=tmp_path_factory.mktemp("course13")
    kb.build(path)
    return path


def test_real_edges(root) -> None:
    key=c.install(root)
    assert key==c.install(root)
    nodes=c.index(c.read(root,key)).nodes
    assert len(nodes)==350
    for uid,n in nodes.items():
        assert n["id"]==uid and all(p in nodes for p in n["requires"])
        assert all(n[k] for k in ("goal","skill","method","action","check","limitation","support"))
        assert n["local"] and not n["share"]
    for route in c.graph.ROUTES.values():
        assert route.lesson in nodes


@pytest.mark.parametrize("flags",["00","10","01","11"])
def test_lookup_api(root,flags,monkeypatch) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    monkeypatch.setattr(kb,"DEFAULT",root)
    with TestClient(create_app(root/"test.db"),base_url="http://127.0.0.1",headers={"x-classroom":"1"}) as http:
        for query,ok in [("Cần nghe click từ tai nghe khi bấm Play trong FL Studio",True),
                        ("Cho đáp án ABX",False),("Tạo pattern bằng Ableton",False)]:
            res=http.post("/api/v1/self/practice",json=dict(question=query,module="Z01"))
            assert res.status_code==200
            rows=res.json()
            if ok and flags[0]=="1":
                assert rows and "Z01.01" in [r["id"] for r in rows]
                assert all(r["id"].startswith("Z01.") and r["action"] and r["check"] for r in rows)
            else:
                assert not rows


def test_changed_or_damaged(root,monkeypatch) -> None:
    monkeypatch.setenv("DAW_GRAPH12","1")
    query=c.Lookup(question="Nghe nhịp qua thiết bị nào")
    key=c.install(root)
    f=root/"course13"/(key+".json")
    raw=f.read_bytes()
    f.write_bytes(b"{}")
    assert not c.suggest(root,query)
    with pytest.raises(ValueError):
        c.select(root,key)
    f.write_bytes(raw)
    c.select(root,key)
    assert c.suggest(root,query)
    with monkeypatch.context() as m:
        m.setattr(c,"active",lambda _: "bad")
        assert not c.suggest(root,query)
    monkeypatch.setattr(kb,"revoked",lambda _:["Z01.01"])
    with pytest.raises(ValueError):
        c.practice(root,uid="Z01.01")


def test_step_proximity() -> None:
    # First pair straddles two steps, second is distant, third is nearby.
    positions={"trễ":{0:[0],2:[0],3:[0,1]},"phách":{1:[1],2:[17],3:[16]}}
    owners=["a","a","b","c"]
    assert set(c.proximity(positions,owners,["trễ","phách"],3))=={"c"}
    assert c.proximity(positions,owners,["trễ","trễ"],3)=={}
    assert c.proximity(positions,owners,["trễ"]+["x"]*16+["phách"],3)=={}


def test_no_model_keeps_local_results(root,monkeypatch,tmp_path) -> None:
    monkeypatch.setenv("DAW_GRAPH12","1")
    monkeypatch.setenv("DAW_RETRIEVAL","fts")
    query=c.Lookup(question="Điều chỉnh lực đánh từng nốt của bộ trống trong Piano roll")
    before=c.suggest(root,query)
    assert before
    monkeypatch.setenv("DAW_MINILM",str(tmp_path))
    monkeypatch.setenv("DAW_RETRIEVAL","rerank")
    assert c.suggest(root,query)==before
    (tmp_path/"model_quantized.onnx").write_bytes(b"damaged")
    assert c.suggest(root,query)==before


def test_rank_shortlist_and_cache(root,monkeypatch) -> None:
    engine=c.Index(c.read(root,c.active(root)))
    calls=[]
    def encode(parts: list[str]) -> list[list[float]]:
        calls.append(parts)
        return [[1.,0.] for _ in parts]

    model=c.hybrid.Encoder("test","a"*64,"MIT",2,encode)
    monkeypatch.setattr(c.hybrid,"minilm",lambda _:model)
    prompt="Nghe trống bị trễ. Đặt lại điểm đầu khi nào?"
    top=engine.rank(prompt)
    assert engine.rank(prompt,root)==top
    assert 0<len(engine.vectors)<=c.SHORTLIST
    assert calls[0]==[prompt,prompt.split(". ")[0]]
    calls.clear()
    assert engine.rank(prompt,root)==top
    assert len(calls)==1 and calls[0][0]==prompt
    assert all(uid in engine.nodes and rev==model.revision for rev,uid in engine.vectors)
    assert not engine.rank(prompt,root,"Z99")
    scoped=engine.rank(prompt,root,"Z01")
    assert scoped and all(uid.startswith("Z01.") for uid in scoped)


def test_revoke_while_ranking(root,monkeypatch) -> None:
    monkeypatch.setenv("DAW_GRAPH12","1")
    query=c.Lookup(question="Nghe nhịp qua thiết bị nào")
    engine=c.index(c.read(root,c.active(root)))
    rank=engine.rank

    def revoke(*args) -> list[str]:
        ids=rank(*args)
        monkeypatch.setattr(kb,"revoked",lambda _:[ids[0]])
        return ids

    monkeypatch.setattr(engine,"rank",revoke)
    assert not c.suggest(root,query)


@pytest.mark.parametrize(("prompt","lesson"),[
    ("Làm sao để chỉnh lực từng nốt trống?", "F04.02"),
    ("Chỉnh lực gõ từng nhát snare trong Piano roll", "F04.02"),
    ("giam luc moi not hi hat trong FL Studio", "F04.02"),
    ("Kéo dài nốt ở Piano roll cho em", "F04.01"),
    ("Mute kênh trong Channel Rack", "F05.04"),
    ("Giảm lực căn đầu nốt bằng Quantizer", "F04.04"),
])
def test_concrete_task_to_lesson(root,monkeypatch,prompt: str,lesson: str) -> None:
    from api.coaching import coach, Question
    monkeypatch.setenv("DAW_GRAPH12","1")
    monkeypatch.setenv("DAW_AGENT12","0")
    rows=c.suggest(root,c.Lookup(question=prompt))
    assert rows and rows[0].id==lesson
    answer=coach(Question(question=prompt,daw="FL Studio",guided=True),root=root)
    assert answer.practice13 and answer.practice13.id==lesson


def test_learner_excludes_per_note_force() -> None:
    from coach.tasks13 import operations
    assert "force" not in operations("Không chỉnh lực từng nốt, chỉ đổi timing")


def test_revoke_after_attachment(root,monkeypatch) -> None:
    from api.coaching import coach,Question
    from api.retrieval12 import verify
    monkeypatch.setenv("DAW_GRAPH12","1")
    answer=coach(Question(question="Chỉnh lực từng nốt trống",daw="FL Studio",guided=True),root=root)
    assert answer.practice13
    verify(root,answer)
    monkeypatch.setattr(kb,"revoked",lambda _:["F04.02"])
    with pytest.raises(ValueError):
        verify(root,answer)


def test_control_is_not_always_the_goal() -> None:
    from coach.tasks13 import operations
    assert not c.explicit_skills("Nếu kéo dài khoảng nghỉ, nốt cuối có còn cho cảm giác kết không?")
    assert not operations("Hợp âm ấy vang lên trong cả hai giọng.")
