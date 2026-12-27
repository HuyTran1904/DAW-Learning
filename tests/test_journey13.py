"""Failure branches shared by three offline PC journeys."""
from pathlib import Path
from uuid import uuid4
import json
import pytest
from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb
from tools.teaching12 import sample


@pytest.mark.parametrize("kind",["voices","hats","hook"])
def test_offline_revision_and_revocation(tmp_path:Path,monkeypatch,kind:str) -> None:
    root=tmp_path/"index"
    kb.build(root)
    monkeypatch.setattr(kb,"DEFAULT",root)
    for name in ("DAW_GRAPH12","DAW_AGENT12","DAW_LESSON13"):
        monkeypatch.setenv(name,"1")
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    monkeypatch.delenv("DAW_GEMINI_LIVE",raising=False)
    a,b=sample(kind,(5,)),sample(kind,(0,))
    with TestClient(create_app(tmp_path/"db"),base_url="http://localhost",headers={"x-classroom":"1"}) as client:
        url=f"/api/v1/studies/{kind}?size={len(a)}"
        assert client.post(url,content=b"").status_code==422
        only=client.post(url,content=a).json()
        assert all(r["b"] is None for r in only["findings"])
        stale=client.post(url+"&selected="+only["priority"]+"&why=true&revision="+only["revision"],content=a+b)
        assert stale.status_code==409
        headers={"x-coach-action":json.dumps(dict(id=str(uuid4()),epoch="0"*32))}
        pair=client.post(url,content=a+b,headers=headers).json()
        assert pair["sources12"] and pair["cloud"]["calls"]==0 and not pair["lesson11"]
        monkeypatch.setattr(kb,"revoked",lambda *_:[s["id"].split(":")[0] for s in pair["sources12"]])
        denied=client.post(url,content=a+b,headers=headers).json()
        assert not denied["sources12"] and not denied["lesson11"]
        assert denied["findings"]==pair["findings"] and denied["revision"]==pair["revision"]
        assert not (tmp_path/"db.practice13.sqlite3").exists()
