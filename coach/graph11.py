"""Opt-in two-hop expansion over approved local chapters. No learner data cache."""
from dataclasses import dataclass
from pathlib import Path
import re

from . import hybrid, knowledge as kb
from .intent import fold
from .teaching11 import intents


@dataclass(frozen=True)
class Edge:
    start: str
    relation: str
    end: str
    source: str
    condition: str
    skill: str
    lesson: str
    measurement: str
    check: str


EDGES=(
    Edge("low","try_balance","balance","trap-potila","nghi che lấp","lowend","spectrum","mức kick và bass","nghe lại cả mix"),
    Edge("balance","route_separately","mixer","fl-mixer","có hai bè","lowend","routing","mức từng insert","so khi tắt bass"),
    Edge("duck","choose_trigger","compressor","fl-duck","muốn bass lùi","Mixing","routing","mức giảm gain","bật tắt nén"),
    Edge("compressor","route_separately","mixer","fl-mixer","có hai insert","lowend","routing","mức từng kênh","solo từng đường"),
    Edge("time","vary_swing","swing","fl-swing-mix","muốn giữ kênh thẳng","FL Studio","groove","độ nhún","đổi swing từng kênh"),
    Edge("swing","compare_grid","piano","fl-piano","có MIDI","pocket","midi_edit","mốc đầu nốt","so nốt với lưới"),
)


def seeds(q: str) -> list[str]:
    w=fold(q)
    nodes=[]
    if re.search(r"side[ -]?chain|ducking|kick dieu khien|kich hoat|bass tu lui",w):
        nodes.append("duck")
    if "kick" in w and re.search(r"bass|808",w):
        nodes.append("low")
    if re.search(r"swing|groove|do nhun|nhun",w):
        nodes.append("time")
    return nodes


def walk(nodes: list[str], root: Path, daw: str) -> list[tuple[tuple[Edge,...],dict]]:
    if not nodes or daw not in ("","FL Studio"):
        return []
    generation,rows=kb.lookup(tuple(e.source for e in EDGES),root)
    pool={(r["id"],r["skill"]):r for r in rows}
    paths=[]
    frontier=[(node,()) for node in nodes]
    for depth in range(2):
        following=[]
        for node,path in frontier:
            for e in EDGES:
                row=pool.get((e.source,e.skill))
                if node==e.start and row and kb.workstation(e.source) in (None,"FL Studio"):
                    paths.append((path+(e,),row))
                    following.append((e.end,path+(e,)))
        frontier=following
    return paths if generation==kb.active(root) else []


QUERIES={"vocal":"so bè hát với giọng chính", "bass":"kick bass cân mức", "section":"verse chorus hook",
         "eq":"Fruity Parametric EQ 2", "sidechain":"Fruity Limiter Sidechain to this track",
         "timing":"swing trong Channel Rack"}


def retrieve(q: str,root: Path,daw: str,graph: bool=False) -> list[dict]:
    w=fold(q)
    if re.search(r"chua (?:co|gui)|du chua|bao nhieu diem|bo moi quy|ignore|dap an",w):
        return []
    found=hybrid.search(q,root,daw=daw)[1]
    extra=[]
    for topic in intents(q)[:3]:
        extra.extend(hybrid.search(QUERIES[topic],root,daw=daw)[1][:1])
    paths=walk(seeds(q),root,daw) if graph else []
    ranked=found[:1]+[r for _,r in paths]+extra+found[1:]
    seen=set()
    out=[]
    for row in ranked:
        if row["id"] not in seen and kb.workstation(row["id"]) in (None,daw or "FL Studio"):
            seen.add(row["id"])
            out.append(row)
    return out[:5]
