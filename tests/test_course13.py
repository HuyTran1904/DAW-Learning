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
