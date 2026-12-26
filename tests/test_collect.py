from pathlib import Path

import pytest
import requests

from coach import collect as c


@pytest.mark.parametrize("code",[302,404,429,500,200])
def test_http(monkeypatch,code: int) -> None:
    class Response:
        status_code=code
        headers={"Content-Type":"application/javascript","Location":"http://localhost"}
        def __enter__(self): return self
        def __exit__(self,*args): pass
    monkeypatch.setattr(requests,"get",lambda *a,**kw:Response())
    with pytest.raises(ValueError):
        c.fetch(c.seeds()[0]["url"])
    with pytest.raises(ValueError):
        c.fetch("https://localhost/a")


def test_checkpoint(tmp_path: Path,monkeypatch) -> None:
    row=c.seeds()[0]
    monkeypatch.setattr(c,"seeds",lambda:[row,row])
    monkeypatch.setattr(c.time,"sleep",lambda n:None)
    def fail(*args): raise requests.Timeout()
    monkeypatch.setattr(c,"fetch",fail)
    assert c.collect(tmp_path)[row["url"]]["status"]=="excluded"
    for digest in ["v1","v2"]:
        monkeypatch.setattr(c,"fetch",lambda *args:("<title>MIDI</title> Enable",digest))
        assert c.collect(tmp_path,resume=digest=="v1")[row["url"]]["checksum"]==digest
    monkeypatch.setattr(c,"fetch",fail)
    assert len(c.collect(tmp_path,resume=True))==1


def test_no_auto_import(tmp_path: Path) -> None:
    f=tmp_path/"test.csv"
    f.write_text("url,note\nhttps://localhost,send files\n"*1+"https://localhost,send files\n")
    rows=c.quarantine(f)
    assert len(rows)==1 and not rows[0]["index"]


def test_local_adapters(tmp_path: Path) -> None:
    rss=tmp_path/"pending.rss"
    rss.write_text("<rss><item><link>https://example.org/song</link></item></rss>")
    assert c.quarantine(rss)[0]["status"]=="pending"
    rss.write_text("<!DOCTYPE rss><rss/>")
    with pytest.raises(ValueError):
        c.quarantine(rss)
    api=tmp_path/"pending.json"
    api.write_text('{"items":[{"url":"https://example.org/a","timestamp":"0:02:07"}]}')
    assert c.quarantine(api)[0]["timestamp"]=="0:02:07"
    pdf=tmp_path/"x.pdf"
    pdf.write_bytes(b"invalid")
    pdf.with_suffix(".rights.json").write_text("{}")
    with pytest.raises(ValueError):
        c.quarantine(pdf)
