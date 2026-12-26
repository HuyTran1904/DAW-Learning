"""Plan splits globally. Music variants and edits must stay on the same side."""
from __future__ import annotations
from collections import Counter,defaultdict
from hashlib import sha256
import re
from typing import Iterable
from unicodedata import normalize

TASKS=("teaching","review","intent")


def clean(s: str) -> str:
    s=normalize("NFC",s).replace("♯","#").replace("♭","b").casefold()
    return " ".join(re.findall(r"[\w#]+|[+−-]",s))


def template(s: str) -> str:
    t=re.sub(r"\b\d+(?:[.,]\d+)?\s*(?:bpm|ms|hz|dbfs)\b"," value ",s,flags=re.I)
    t=re.sub(r"\b[A-G][b#♯♭]?(?:(?:m|maj|dim|sus)\d*|[79])?\b"," note ",t)
    t=re.sub(r"\b(?:đô|rê|mi|fa|sol|la|si)(?: thăng| giáng)? (thứ|trưởng)\b",r"note \1",t,flags=re.I)
    return clean(t)


NEGATIVE=re.compile(r"\b(?:không|đừng|chưa|not|never|without|avoid|don't|dont)\b",re.I)
# Only fold complete phrases with a concrete operation. Keep order, direction,
# negation, source, routing destination, instrument and file format.
POLITE=re.compile(r"^(?:(?:em|tôi|mình) muốn|làm sao|làm thế nào để|cách|how (?:do|can) i|i want to) ")
PHRASES={
    "giảm":"lower","hạ":"lower","decrease":"lower","reduce":"lower",
    "tăng":"raise","increase":"raise","turn up":"raise","turn down":"lower",
    "âm lượng":"volume","mức âm":"volume","giọng hát":"vocal","tắt tiếng":"mute",
    "trong":"in","trên":"on","xuất":"export","thành":"as","đoạn loop":"loop",
    "vòng lặp":"loop","mở":"open","nhân đôi":"duplicate","chuyển":"convert",
    "đường tiếng":"track","đổi tên":"rename","giọng chính":"lead vocal",
}
LEXICON=re.compile(r"\b(?:"+"|".join(re.escape(k) for k in sorted(PHRASES,key=len,reverse=True))+r")\b")


def equivalent(s: str) -> str|None:
    if len(s)>512 or NEGATIVE.search(s):
        return None
    value=POLITE.sub("",clean(s))
    value=LEXICON.sub(lambda m:PHRASES[m[0]],value)
    value=re.sub(r"\ba (?=loop\b|track\b|kick\b|snare\b)","",value)
    value=" ".join(w for w in value.split() if w not in {"the","một","của","of","an"})
    if not re.match(r"^(?:raise|lower|mute|export|open|duplicate|convert|rename) ",value):
        return None
    value=re.sub(r"^(raise|lower) (kick|vocal|snare|bass|guitar|piano) volume\b",r"\1 volume \2",value)
    return value if len(value.split())>=4 else None


def plan(rows: Iterable[dict]) -> tuple[dict,dict[str,str]]:
    parent={}
    size={}
    owner={}
    tasks={}
    anchors=defaultdict(list)
    features={}
    reasons=Counter()
    def find(a: str) -> str:
        while parent[a]!=a:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    def merge(a: str,b: str,reason: str) -> None:
        x,y=find(a),find(b)
        if x==y:
            return
        reasons[reason]+=1
        x,y=sorted((x,y),key=lambda k:(-size[k],k))
        size[x]+=size[y]
        parent[y]=x
    for r in rows:
        uid=r["lesson"]
        if uid in parent:
            raise ValueError("duplicate id")
        parent[uid]=uid
        size[uid]=1
        tasks[uid]=r.get("task","teaching")
        def bind(field: str,value: str) -> None:
            if not value.strip():
                raise ValueError("missing grouping evidence")
            key=sha256((field+"\0"+value).encode()).digest()
            merge(uid,owner.setdefault(key,uid),field)
        for field in ("author","project","family"):
            bind(field,clean(r[field]))
        for sid in [r["provenance"],*r["references"]]:
            bind("source",clean(sid))
        for blob in r.get("media",[]):
            bind("media",blob)
        for field in ("request","proposed_answer"):
            bind(field,clean(r[field]))
            if field=="request" and (key:=equivalent(r[field])):
                bind("paraphrase",key)
            pattern=template(r[field])
            if len(pattern.split())>=6:
                bind("variant-"+field,pattern)
                # Prefix filtering for Jaccard >= 0.8. Globally order shingles by
                # their stable digest, so an eligible pair shares a prefix key.
                words=pattern.split()
                grams={sha256((a+" "+b).encode()).digest()[:8] for a,b in zip(words,words[1:])}
                order=sorted(grams)
                candidates=set()
                negative=bool(NEGATIVE.search(r[field]))
                for g in order[:len(order)//5+1]:
                    candidates.update(anchors[field,negative,g])
                    anchors[field,negative,g].append(uid)
                for other in candidates:
                    if find(uid)==find(other):
                        continue
                    old=features[other,field]
                    if 5*len(grams & old)>=4*len(grams | old):
                        merge(uid,other,"near-"+field)
                features[uid,field]=grams
    clusters=defaultdict(list)
    for k in sorted(parent):
        clusters[find(k)].append(k)
    counts=Counter()
    grouped=Counter()
    assigned={}
    target=dict(train=.8,dev=.1,test=.1)
    for group in clusters.values():
        grouped.update(set(tasks[i] for i in group))
    possible=bool(clusters) and min(grouped.values(),default=0)>=3
    if possible:
        totals=Counter(tasks.values())
        coverage=defaultdict(Counter)
        for group in sorted(clusters.values(),key=lambda g:(-len(g),g[0])):
            by_task=Counter(tasks[i] for i in group)
            def priority(s: str) -> tuple:
                return (sum(not coverage[t][s] for t in by_task),
                        sum((target[s]*totals[t]-coverage[t][s])*n for t,n in by_task.items()))
            split=max(target,key=priority)
            assigned.update(dict.fromkeys(group,split))
            for task,n in by_task.items():
                coverage[task][split]+=n
            counts[split]+=len(group)
        possible=all(len(c)==3 for c in coverage.values())
    return dict(rows=len(parent),groups=len(clusters),largest=max(map(len,clusters.values()),default=0),
                reasons=dict(reasons),groups_missing={k:max(0,3-grouped[k]) for k in TASKS},
                tasks=dict(Counter(tasks.values())),possible=possible,
                split={k:counts[k] if possible else 0 for k in target}),assigned if possible else {}
