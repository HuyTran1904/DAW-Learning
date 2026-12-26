"""Optional local-only search. The vector cache contains no learner text."""
from functools import lru_cache
from threading import BoundedSemaphore
from .runtime40 import current

_DENSE_SLOT = BoundedSemaphore(1)
import hashlib
from pathlib import Path
import sqlite3
from contextlib import closing

import numpy as np

from . import knowledge as kb
from .intent import fold, parse
from .review import Encoder, can_embed, passage, fuse

MODEL="Xenova/paraphrase-multilingual-MiniLM-L12-v2"
REV="2c4055b12046f11709e9df2c122e59ffbdc2f900"
FILES={"model_quantized.onnx":"66fc00f5f29afcaff34092e1bdd20008ca3918265a82fb9695a551e510cc4ebc",
       "tokenizer.json":"b60b6b43406a48bf3638526314f3d232d97058bc93472ff2de930d43686fa441"}
MODES=("fts","dense","hybrid","rerank")


@lru_cache(maxsize=1)
def minilm(folder: Path) -> Encoder:
    for name, expected in FILES.items():
        path=folder/name
        with path.open("rb") as f:
            if path.is_symlink() or hashlib.file_digest(f,"sha256").hexdigest()!=expected:
                raise ValueError("MiniLM file checksum")
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tokenizer=Tokenizer.from_file(str(folder/"tokenizer.json"))
    tokenizer.enable_truncation(max_length=128)
    tokenizer.enable_padding(pad_id=1,pad_token="<pad>")
    options=ort.SessionOptions()
    options.intra_op_num_threads=2
    options.inter_op_num_threads=1
    session=ort.InferenceSession(str(folder/"model_quantized.onnx"),options,
                                 providers=["CPUExecutionProvider"])

    def encode(texts: list[str]) -> list[list[float]]:
        output=[]
        for text in texts:
            encoded=tokenizer.encode(text)
            ids=np.array([encoded.ids],dtype=np.int64)
            mask=np.array([encoded.attention_mask],dtype=np.int64)
            hidden=session.run(["last_hidden_state"],dict(input_ids=ids,attention_mask=mask,
                                token_type_ids=np.zeros_like(ids)))[0]
            output.append(((hidden[0]*mask[0,:,None]).sum(0)/mask.sum()).tolist())
        return output

    return Encoder(MODEL,kb.digest([REV,FILES,"mask-mean-v1"]),"Apache-2.0",384,encode)


def normalized(data: np.ndarray, dim: int) -> np.ndarray:
    mag=np.linalg.norm(data)
    if data.shape!=(dim,) or not np.isfinite(mag) or not mag:
        raise ValueError("invalid vector")
    return data/mag


def rank_dense(query: str, rows: list[dict], root: Path, model: Encoder) -> list[dict]:
    if model.license not in {"MIT","Apache-2.0"} or len(model.revision)!=64 or not 1<=model.dimension<=4096:
        raise ValueError("model manifest")
    with closing(sqlite3.connect(root/"vectors.sqlite3",timeout=5)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS vectors(key TEXT PRIMARY KEY, data BLOB, checksum TEXT)")
        db.execute("PRAGMA secure_delete=ON")
        keep=set()
        items=[]
        for row in rows:
            if not can_embed(row):
                continue
            body=passage(row)
            key=kb.digest([model.revision,model.dimension,body])
            keep.add(key)
            cached=db.execute("SELECT data,checksum FROM vectors WHERE key=?",(key,)).fetchone()
            if cached and hashlib.sha256(cached[0]).hexdigest()==cached[1]:
                vec=normalized(np.frombuffer(cached[0],dtype="<f4"),model.dimension)
            else:
                vec=normalized(np.asarray(model.encode([body])[0],dtype="<f4"),model.dimension)
                blob=vec.tobytes()
                db.execute("INSERT OR REPLACE INTO vectors VALUES(?,?,?)",(key,blob,hashlib.sha256(blob).hexdigest()))
            items.append((row,vec))
        db.executemany("DELETE FROM vectors WHERE key=?",[(k,) for k, in db.execute("SELECT key FROM vectors") if k not in keep])
    if not items:
        return []
    q=normalized(np.asarray(model.encode([query])[0],dtype="<f4"),model.dimension)
    return sorted([dict(row,cosine=float(q@vec)) for row,vec in items],key=lambda r:-r["cosine"])


def guarded_ranking(variants: dict[str, list[dict]]) -> list[dict]:
    """Keep supported results in model order, then restore truncated chapters.

    The fused top five can include dense-only hits. They may not supply
    citations or remove lexical alternatives. Return the verified records.
    """
    remaining = {(r["id"], r["section"]): r for r in variants["fts"]}
    ordered = []
    for hit in variants["rerank"]:
        key = (hit["id"], hit["section"])
        if key in remaining:
            ordered.append(remaining.pop(key))
    return [*ordered, *remaining.values()]


def search(query: str, root: Path, genre: str="", *, daw: str="") -> tuple[str,list[dict]]:
    """Opt-in reranking only. Never turn an unsupported query into a citation."""
    import os
    folder=os.getenv("DAW_MINILM")
    trace=current.get()
    requested=os.getenv("DAW_RETRIEVAL")=="rerank"
    if trace is not None:
        trace.retrieval="FTS5"
        if trace.prefer_dense is not None:
            requested=trace.prefer_dense
    if requested and folder and _DENSE_SLOT.acquire(blocking=False):
        try:
            version,variants=compare(query,root,Path(folder),genre,daw=daw)
            ranked=guarded_ranking(variants)
            if trace is not None and variants["dense"]:
                trace.retrieval="FTS5 + MiniLM"
            return version, ranked
        except (OSError,ImportError,ValueError,RuntimeError,MemoryError,sqlite3.Error):
            if trace is not None:
                trace.reason="Lỗi xếp hạng MiniLM, dùng FTS5."
        finally:
            _DENSE_SLOT.release()
    elif requested and trace is not None:
        trace.reason="MiniLM bận hoặc chưa cấu hình, dùng FTS5."
    return kb.search(query,root,genre,daw=daw)


def compare(query: str, root: Path, encoder: Encoder | Path, genre: str="", *, daw: str="") -> tuple[str,dict[str,list[dict]]]:
    """A model directory selects lazy serving. An encoder computes all benchmark variants."""
    query=query[:500]
    version,lex=kb.search(query,root,genre,daw=daw)
    empty={mode:[] for mode in MODES}
    editor = kb.editor_request(query)
    if editor.choices or editor.no_target or editor.project_source:
        return version,empty
    # The lexical path already resolved the active editor. Encode the same
    # action, without a prior transfer or a different workstation's name.
    query = editor.text
    intent=parse(query)
    if intent.personal or intent.clarify or not query.strip():
        return version,empty
    if isinstance(encoder, Path):
        # Serving cannot add dense-only results. With fewer than two
        # supported chapters there is no ranking decision to make.
        if len(lex) <= 1:
            if kb.active(root) != version:
                return version, empty
            denied = kb.revoked(root)
            empty["fts"] = [r for r in lex if r["id"] not in denied and kb.permitted(r)]
            return version, empty
        encoder = minilm(encoder)
    generation,rows=kb.lookup(tuple(r["id"] for r in kb.catalog() if can_embed(r)),root)
    if generation!=version:
        return version,empty
    dense=rank_dense(query,rows,root,encoder)
    # Filter after encoding to keep the shared rights-scoped cache intact.
    hosts=kb.platforms(kb.phrases(query))
    dense=[r for r in dense if kb.matches_platform(hosts,r["id"],r.get("daw"))]
    if daw and not hosts:
        dense = [r for r in dense if r["skill"] == "ear" or kb.workstation(r["id"]) in (None, daw)]
    if intent.source:
        dense=[r for r in dense if r["id"]==intent.source]
    combined=fuse(lex,dense[:5],{r["id"] for r in rows+lex})
    scores={(r["id"], r["section"]): r["cosine"] for r in dense}
    def rerank(r: dict) -> float:
        # Give explicit product names priority over nearby topics.
        title=fold(r["title"])
        exact=title in kb.phrases(query)
        similarity=scores.get((r["id"], r["section"]), 0.)
        return 30*r["rrf"]+similarity+float(exact)
    results=dict(fts=lex,dense=dense[:5],hybrid=combined[:5],rerank=sorted(combined,key=rerank,reverse=True)[:5])
    if kb.active(root)!=version:
        return version,empty
    denied=kb.revoked(root)
    return version,{k:[r for r in v if r["id"] not in denied and kb.permitted(r)] for k,v in results.items()}
