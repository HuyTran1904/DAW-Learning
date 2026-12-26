from difflib import SequenceMatcher
from pathlib import Path
import re

from fastapi.testclient import TestClient

from api.main import create_app
from api.selfstudy import catalog, table
from coach.curriculum import BY_ID


def test_course(tmp_path: Path) -> None:
    units = catalog()
    modules = table("selfmodules")
    assert len(modules) == len({m[0] for m in modules}) == 35
    links = table("selflinks")
    assert len(links) == len(BY_ID) and set(dict(links)) == set(BY_ID)
    assert len(table("selfstudy")) == len(units)
    seen = {""}
    unique = set()
    for uid, u in units.items():
        assert re.fullmatch(r"[ZFPIAR]0[1-8]\.(0[1-9]|10)", uid)
        assert u.prior in seen and uid not in seen
        seen.add(uid)
        assert all(v.strip() for v in [u.goal,u.listen,u.test,u.fix,u.transfer,u.theory])
        assert u.goal not in unique and u.goal != u.transfer
        unique.add(u.goal)
        assert 0 < u.minutes <= 180
        assert not re.search("https?://|data:|<script", u.model_dump_json())
        assert all(key in BY_ID for key in u.legacy)
    with TestClient(create_app(tmp_path/"library"),base_url="http://localhost") as client:
        delivered = client.get("/api/v1/self/units").json()
        assert [u.model_dump() for u in units.values()] == delivered
    paragraphs = {}
    for u in units.values():
        text = " ".join([u.test,u.fix,u.transfer]).casefold()
        matcher = SequenceMatcher(None,"",text)
        for uid, other in paragraphs.items():
            matcher.set_seq1(other)
            if matcher.quick_ratio() > .84:
                assert matcher.ratio() < .84, (u.id,uid,"review similar exercises")
        paragraphs[u.id] = text

def test_complete_and_dependencies() -> None:
    from collections import Counter
    from coach.curriculum import BY_ID
    by_id = catalog()
    assert len(by_id)==350
    assert Counter(u.level for u in by_id.values())==dict(enumerate([20,50,70,80,80,50]))
    assert {k for u in by_id.values() for k in u.legacy} == set(BY_ID)
    for code,_,modes,question,method in table("selfmodules"):
        assert set(modes)==set("12345") and len(modes)==10 and question.endswith("?") and method
        assert by_id[code+".10"].mode == 5
        assert all(f"{code}.{i:02d}" in by_id for i in range(1,11))
    required={"Mixer":"Z01.07","Piano roll":"Z01.05","Playlist":"Z01.06","Channel Rack":"Z01.04"}
    order=list(by_id)
    for i,u in enumerate(by_id.values()):
        for tool,first in required.items():
            if tool in u.test:
                assert i>=order.index(first), (tool,u.id)

def test_real_rows_and_stable_keys() -> None:
    for field in ("goal","listen","theory","test","fix","transfer"):
        values = [getattr(u,field).strip().casefold() for u in catalog().values()]
        assert len(values)==len(set(values))
    for old, uid in table("selflinks"):
        assert old in catalog()[uid].legacy
    assert len([u for u in catalog().values() if u.legacy])==62
