"""One local task and its evidence contract. Never log the learner's sentence."""
from __future__ import annotations
from dataclasses import dataclass
import re
from . import graph12 as g,knowledge as kb
from .tasks13 import blocked
from .intent import fold

# Different validators for the supporting text and for the actual control.
ANCHOR={
    "length":"canh phai|mep phai","empty":"find next empty|f4","limit":"limit",
    "force":"velocity","mute":"mute","input":"enable","recording":"micro",
    "space":"delay","lufs":"loudness","low":"kick","route":"insert","duck":"sidechain",
    "swing":"swingmix","grid":"piano roll","quant":"luoi","zone":"quantizer",
    "eq":"pho|parametric eq","comp":"nguong","vocal":"be hat","voices":"hop am",
    "jazz":"cmaj7","hook":"diep khuc","clone":"clone","gain":"gain","loud":"pro l",
}
CONFLICT={"duck":"side ?chain|ducking","swing":"swing|swingmix|shuffle","eq":"eq|equalizer",
          "force":"velocity","quant":"quantize|quantizer","gain":"gain","comp":"compressor",
          "voices":"voicing"}


def has(text: str,pattern: str) -> bool:
    return bool(re.search(r"\b(?:"+pattern+r")\b",fold(text).replace("-"," ")))


@dataclass(frozen=True)
class Brief:
    tasks: tuple[str,...]
    avoid: frozenset[str]
    instrument: str
    daw: str

    def permitted(self, text: str) -> bool:
        return not any(has(text,CONFLICT[n]) for n in self.avoid if n in CONFLICT)

    def supports(self,row: dict) -> bool:
        name=next((n for n in self.tasks if g.ROUTES[n].sid==row["id"]),"")
        if not name or row.get("daw") not in (None,"","DAW",self.daw):
            return False
        return (name not in self.avoid and g.safe_note(row) and has(row["note"],ANCHOR[name])
                and self.permitted(row["note"]) and
                any(r["id"]==row["id"] and r["note"]==row["note"] and r["section"]==row["section"]
                    and r["url"]==row["url"] for r in kb.catalog()))

    def complete(self,summary: str,action: str,rest: str) -> bool:
        if not self.tasks or not summary or not self.permitted(" ".join((summary,action,rest))):
            return False
        if any(not has(action,ANCHOR[n]) for n in self.tasks):
            return False
        return all(g.ROUTES[n].hypothesis in summary or n in {"grid","swing","duck","clone"}
                   for n in self.tasks)


def plan(text: str, names: tuple[str,...], daw: str) -> Brief:
    clean,avoid=blocked(fold(text).replace("-"," "))
    obj=next((n for n in ("hi hat","kick","bass","vocal","piano roll","midi","master")
              if has(clean,n)),"other")
    return Brief(names,frozenset(avoid),obj,daw or "FL Studio")
