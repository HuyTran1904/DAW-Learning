"""Internal offline transfer questions frozen before PC15.0.1 changes."""
import json
import os
from pathlib import Path
from urllib.parse import quote

from fastapi.testclient import TestClient

from api.main import create_app
from coach import knowledge as kb
from coach.intent import fold

MOVES = (
    ("Hat nhẹ hơn rồi cho snare mạnh hơn, giữ lưới", ("hi-hat -", "snare +")),
    ("Tang velocity snare, kick thi ha xuong", ("snare +", "kick -")),
    ("Cho clap mạnh hơn và kick nhẹ hơn", ("clap +", "kick -")),
    ("Hihat đánh nhẹ hơn, kick đánh mạnh hơn", ("hi-hat -", "kick +")),
    ("Giảm lực clap, khoan tăng kick", ("clap -",)),
    ("Tăng velocity hi hat và giảm velocity snare", ("hi-hat +", "snare -")),
    ("Tăng velocity kick và giảm velocity kick", ()),
    ("Giảm velocity kick, còn tăng lực snare", ("kick -", "snare +")),
)
DRAFT = (
    ("Tăng thêm 6 BPM, thôi đừng thay đổi gì hết", 82),
    ("Giảm đi 3 BPM nhé", 79),
    ("Đổi sang 104 BPM chỉ là phương án", 82),
    ("Thêm 4 BPM, khoan đã", 82),
)


def ask(c: TestClient, text: str, old: dict | None = None) -> dict:
    q = dict(question=text, guided=True, daw="FL Studio", rerank=False)
    if old:
        q.update(previous=old["topic"], conversation=old["conversation"], symbol=old["symbol"])
    r = c.post("/api/v1/mix-coach?size=0", headers={
        "x-question": quote(json.dumps(q)), "x-teacher15": "preview"})
    r.raise_for_status()
    return r.json()


def complete(rows:list[tuple[str,int,bool]]) -> bool:
    """Every frozen case must occur once and pass, even when collection is partial."""
    expected={("M",i) for i in range(8)}|{("D",i) for i in range(4)}
    return (len(rows)==len(expected) and {(group,index) for group,index,_ in rows}==expected
            and all(ok is True for _,_,ok in rows))


def run() -> int:
    if os.getenv("GEMINI_API_KEY") or os.getenv("DAW_DISABLE_LOCAL_MODEL") != "1":
        raise ValueError("offline only")
    rows=[]
    kb.build(kb.DEFAULT)
    with TestClient(create_app(Path(os.environ["DAW_RUN"])/"transfer.db"),
                    base_url="http://127.0.0.1", headers={"x-classroom": "1"}) as c:
        for i, (text, expected) in enumerate(MOVES):
            r = ask(c, text)
            p = r.get("teacher15")
            moves = p["preview"]["steps"] if p else []
            ok = (moves == ["force "+x+"1 selection" for x in expected] if expected
                  else not p and "?" in fold(r["next_action"]))
            rows.append(("M",i,ok))
            print("M", i, ok, moves, r["next_action"][:120])
        first = ask(c, "Viết vòng hợp âm R&B 4 ô La thứ 82 BPM")
        for i, (text, expected_bpm) in enumerate(DRAFT):
            d = ask(c, text, first)["conversation"]["composition"]
            ok=d["key"]=="A" and d["tempo"]==expected_bpm
            rows.append(("D",i,ok))
            print("D",i,ok,d["tempo"])
    prompts=[fold(text) for text,_ in (*MOVES,*DRAFT)]
    return int(not complete(rows) or len(set(prompts))!=len(prompts))


if __name__ == "__main__":
    raise SystemExit(run())
