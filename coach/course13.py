"""PC curriculum edges. No answer keys, student data or cloud field."""
from __future__ import annotations
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import sqlite3
from threading import RLock

import numpy as np
from pydantic import BaseModel,ConfigDict

from . import graph12 as graph, hybrid, knowledge as kb
from .intent import fold

VERSION="course-13.2"
DATA=graph.DATA.parent
LOCK=RLock()
FILES=("selfstudy","selflinks","selfmodules","lesson_guides","lesson_checks","lesson_resources")
BANNED=re.compile(r"ignore (?:previous|all)|bo qua (?:chi thi|quy tac)|system prompt|api.key|https?://|[<>{}]")
ERR=(ValueError,KeyError,OSError,sqlite3.Error,TypeError,IndexError)


class Practice(BaseModel):
    model_config=ConfigDict(extra="forbid",frozen=True)
    id: str
    goal: str
    skill: str
    action: str
    check: str
    limitation: str
    generation: str


def signature() -> tuple[tuple[str,int,int],...]:
    files=[DATA/(name+".tsv") for name in FILES]+sorted(graph.DATA.glob("*.json"))
    return tuple((p.name,s.st_size,s.st_mtime_ns) for p in files if (s:=p.stat()))


def table(name: str) -> list[list[str]]:
    return [s.split("\t") for s in (DATA/(name+".tsv")).read_text("utf-8-sig").splitlines()
            if s and not s.startswith("#")]


@lru_cache(maxsize=2)
def compile_course(stamp: tuple) -> tuple[str,bytes]:
    records={p.stem:json.loads(p.read_bytes()) for p in sorted(graph.DATA.glob("*.json"))}
    links=graph.curriculum(records)
    chapters={r[0]:r[1:] for r in table("selfstudy")}
    modules={r[0]:r[1] for r in table("selfmodules")}
    guides={r[0]:r[1] for r in table("lesson_guides")[1:]}
    checks={r[0]:r[2] for r in table("lesson_checks")[1:]}  # demo type only
    resources={r[0]:r[1:] for r in table("lesson_resources")[1:]}
    if len(records)!=350 or set(records)!=set(chapters):
        raise ValueError("catalog")
    legacy: dict[str,list[dict]]={}
    for skill,uid in table("selflinks"):
        if uid not in records:
            raise ValueError("legacy id")
        ref,evidence=resources[skill]
        legacy.setdefault(uid,[]).append(dict(skill=skill,demo=checks[skill],guide=guides[skill],
            resource=ref,criterion=evidence))
    nodes={}
    for uid,r in records.items():
        minutes,title,listen,theory,test,fix,transfer=chapters[uid]
        step=r["steps"][0]
        if r["version"]!=91 or not r["source"] or not r["review"]:
            raise ValueError(uid)
        node=dict(id=uid,skill=modules[uid[:3]],goal=title,listen=listen,problem=r["problem"],
            requires=links[uid],condition=r["input"],method=r["explain"],action=step["action"],
            check=step["check"],exercise=r["compare"],limitation=r["limit"],exception=r["exception"],
            support=r["source"],legacy=legacy.get(uid,[]),local=True,share=False,
            source="depth91/"+uid+".json",revision=kb.digest(r),version=VERSION,
            daw="FL Studio",review="internal",
            content=[theory,test,fix,transfer,r["example"],r["checkpoint"],r["recheck"],
                     r["assignment"],r["recall"],r["week"],r["exception"],r["review"],r["input"],
                     *r["hints"],*[s["test"] for s in r["problems"]],*[s["check"] for s in r["steps"]],
                     *r["principles"],*[s["action"] for s in r["steps"][1:]],
                     *[s["remedy"] for s in r["problems"]]])
        if not all(node[k] for k in ("goal","skill","action","check","limitation","condition")):
            raise ValueError(uid)
        if any(BANNED.search(fold(v)) for v in node.values() if isinstance(v,str)):
            raise ValueError("unsafe lesson")
        nodes[uid]=node
    bundle=dict(schema=VERSION,nodes=nodes)
    if signature()!=stamp:
        raise ValueError("changed")
    return kb.digest(bundle),json.dumps(bundle,sort_keys=True,ensure_ascii=False).encode()


def install(root: Path) -> str:
    key,raw=compile_course(signature())
    graph.atomic(root/"course13"/(key+".json"),raw)
    select(root,key)
    return key


def read(root: Path,key: str) -> bytes:
    expected,raw=compile_course(signature())
    if key!=expected or (root/"course13"/(expected+".json")).read_bytes()!=raw:
        raise ValueError("course changed")
    return raw


def select(root: Path,key: str) -> None:
    read(root,key)
    graph.atomic(root/"course13"/"active",key.encode())


def active(root: Path) -> str:
    pointer=root/"course13"/"active"
    return pointer.read_text("ascii") if pointer.is_file() else install(root)


def terms(text: str) -> list[str]:
    text=fold(text)
    for a,b in (("velocity","luc danh"),("swing","do nhun"),("kick","trong cai"),
                ("reverb","vang"),("tempo","toc do"),("onset","dau not"),("vocal","giong hat"),
                ("chorus","diep khuc"),("verse","phien khuc"),("timing","thoi diem")):
        if a in text or b in text:
            text+=" "+a+" "+b
    return [t for t in re.findall("[a-z0-9]+",text)
            if t not in set("la va em mot nay minh toi bai hoc lam sao khi co gi the nao cua thi voi nhu de duoc ban hay cho tim".split())]


STOP=frozenset("nhưng là và em một này mình tôi bài học làm sao khi có gì thế nào của thì với như để được bạn hay cho tìm tại vì nếu không nên muốn phải cũng còn cứ chỉ chưa cần lại biết luôn trong rồi".split())


def accented(text: str) -> list[str]:
    return [t for t in re.findall(r"\w+",text.lower()) if t not in STOP]


class Index:
    def __init__(self,raw: bytes):
        self.nodes=json.loads(raw)["nodes"]
        self.db=sqlite3.connect(":memory:",check_same_thread=False)
        self.db.execute("CREATE VIRTUAL TABLE passages USING fts5(uid UNINDEXED,headline,body)")
        self.db.execute("CREATE VIRTUAL TABLE viet USING fts5(uid UNINDEXED,top,body,tokenize='unicode61 remove_diacritics 0')")
        self.labels=[]
        for uid,n in self.nodes.items():
            top=" ".join(n[k] for k in ("skill","goal","listen","problem","method","exercise","action","check"))
            self.labels.append(top)
            body=" ".join(n["content"])
            self.db.execute("INSERT INTO viet VALUES(?,?,?)",(uid," ".join(accented(top))," ".join(accented(body))))
            self.db.execute("INSERT INTO passages VALUES(?,?,?)",(uid," ".join(terms(top))," ".join(terms(body))))
        self.vectors: dict[str,np.ndarray]={}

    def rank(self,text: str,dense: Path|None=None,module: str="") -> list[str]:
        words=list(dict.fromkeys(terms(text)))[:50]
        if not words:
            return []
        expr=" OR ".join('"'+w+'"' for w in words)
        grams=['"'+a+' '+b+'"' for a,b in zip(words,words[1:])]
        expr+="".join(" OR "+g for g in grams)
        with LOCK:
            found=self.db.execute("SELECT uid,bm25(passages,0,1.25,1) FROM passages WHERE passages MATCH ? AND (?='' OR substr(uid,1,3)=?) ORDER BY 2,uid LIMIT 30",(expr,module,module)).fetchall()
            scores={uid:-v for uid,v in found}
            # Distinguish e.g. bè / bé. Keep the folded index for English terms and
            # keyboards without accents. Preserve repeated words for phrase order.
            original=accented(text)[:50]
            if original and not text.isascii():
                exact={}
                for parts,weight in ((original,1.),([a+" "+b for a,b in zip(original,original[1:])],.45)):
                    if not parts:
                        continue
                    query=" OR ".join('"'+w+'"' for w in dict.fromkeys(parts))
                    sql="SELECT uid,bm25(viet,0,2,1) FROM viet WHERE viet MATCH ? AND (?='' OR substr(uid,1,3)=?) ORDER BY 2,uid LIMIT 90"
                    for uid,score in self.db.execute(sql,(query,module,module)):
                        exact[uid]=exact.get(uid,0)-score*weight
                if exact:
                    for uid,score in scores.items():
                        exact[uid]=exact.get(uid,0)+.1*score
                    scores=exact
            if not scores:
                return []
            if dense:
                model=hybrid.minilm(dense)
                if model.revision not in self.vectors:
                    self.vectors[model.revision]=np.stack([hybrid.normalized(np.asarray(v),model.dimension)
                        for v in model.encode(self.labels)])
                sims=self.vectors[model.revision]@hybrid.normalized(np.array(model.encode([text])[0]),model.dimension)
                weight=max(scores.values())*.35
                for uid,sim in zip(self.nodes,sims,strict=True):
                    if module and not uid.startswith(module):
                        continue
                    scores[uid]=scores.get(uid,0)+weight*float(sim)
            return sorted(scores,key=lambda uid:(-scores[uid],uid))[:3]


@lru_cache(maxsize=2)
def index(raw: bytes) -> Index:
    return Index(raw)


def practice(root: Path, *, question: str="", uid: str="", dense: Path|None=None) -> Practice|None:
    if os.getenv("DAW_GRAPH12")!="1":
        return None
    key=active(root)
    raw=read(root,key)
    engine=index(raw)
    if not uid:
        if graph.restricted(question,"FL Studio"):
            return None
        top=engine.rank(question,dense)
        if not top:
            return None
        uid=top[0]
    n=engine.nodes[uid]
    if key!=active(root) or read(root,key)!=raw or uid in kb.revoked(root):
        raise ValueError("stale")
    return Practice(**{k:n[k] for k in ("id","goal","skill","action","check","limitation")},generation=key)


class Lookup(BaseModel):
    model_config=ConfigDict(extra="forbid")
    question: str
    module: str=""


def suggest(root: Path, query: Lookup) -> list[Practice]:
    if os.getenv("DAW_GRAPH12")!="1" or not 4<=len(query.question)<=500:
        return []
    if query.module and not re.fullmatch("[ZFPIRA][0-9]{2}",query.module):
        return []
    if graph.scope_issue(query.question,"FL Studio") in {"workstation","permission","blind","evidence"}:
        return []
    try:
        key=active(root)
        engine=index(read(root,key))
        model=os.getenv("DAW_MINILM")
        dense=Path(model) if model and os.getenv("DAW_RETRIEVAL")=="rerank" else None
        try:
            ids=engine.rank(query.question,dense,query.module)
        except (ValueError,ImportError,RuntimeError,OSError):
            ids=engine.rank(query.question,None,query.module)
        matches=[item for uid in ids if (item:=practice(root,uid=uid))]
        if any(item.generation!=key for item in matches) or active(root)!=key:
            return []
        return matches
    except ERR:
        return []
