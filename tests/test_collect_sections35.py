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
