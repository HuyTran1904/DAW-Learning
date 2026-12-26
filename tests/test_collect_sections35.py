from pathlib import Path

import pytest

from coach import collect as c


def test_resume_verifies_each_locator_even_when_the_page_is_shared(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    url="https://www.ableton.com/en/manual/live-instrument-reference/"
    pages=[]
    def fetch(link: str,robot: bool=False) -> tuple[str,str]:
        if robot:
            return "",""
        pages.append(link)
        return "<title>Manual</title><p>Operator</p><script>missing</script><p>Simpler&#8217;s Filter</p>","v1"
    monkeypatch.setattr(c,"fetch",fetch)
    monkeypatch.setattr(c.time,"sleep",lambda _:None)
    a,b,missing=[dict(id=k,url=url,locator=k) for k in ("Operator","Simpler’s Filter","missing")]
    c.collect(tmp_path,True,candidates=[a])
    both=c.collect(tmp_path,True,candidates=[a,b])[url]
    assert both["locator"] and both["locators"]=={"Operator":True,"Simpler’s Filter":True}
    c.collect(tmp_path,True,candidates=[b,a])
    assert pages==[url,url]
    failed=c.collect(tmp_path,True,candidates=[a,b,missing])[url]
    assert not failed["locator"] and not failed["locators"]["missing"]
    assert pages==[url,url,url]


def test_access_denied_pauses_only_that_host(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    urls = ["https://www.shure.com/one", "https://www.shure.com/two", "https://www.ableton.com/three"]
    seen = []

    def fetch(link: str, robot: bool = False) -> tuple[str, str]:
        if robot:
            return "", ""
        seen.append(link)
        if link == urls[0]:
            raise ValueError("HTTP 403")
        return "<title>Manual</title><p>Operator</p>", "v1"

    monkeypatch.setattr(c, "fetch", fetch)
    monkeypatch.setattr(c.time, "sleep", lambda _: None)
    rows = [dict(id=str(i), url=url, locator="Operator") for i, url in enumerate(urls)]
    report = c.collect(tmp_path, candidates=rows)
    assert seen == [urls[0], urls[2]]
    assert report[urls[0]]["status"] == "excluded" and report[urls[2]]["locator"]
