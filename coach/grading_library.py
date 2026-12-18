"""Search local editorial notes. Original media never enters the index."""
import csv
import hashlib
import json
import re
import sqlite3
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit

CATALOG = Path(__file__).with_name("grading_sources.tsv")
ALIASES = {"diep khuc": "chorus arrangement", "phoi khi": "arrangement", "sau nhip": "pocket timing",
           "lech nhip": "pocket timing", "trong tram": "kick bass", "duoi bass": "808 bass",
           "keo nhip":"pocket timing groove", "loi hat":"vocal", "do tre":"timing",
           "giong hat":"vocal", "hat be":"backing vocal", "hop am":"chord voicing"}
ALIASES.update({
    "xuat rieng": "split export", "tung kenh": "tracks", "xuat stem": "stem export",
    "dat moc": "marker", "danh dau doan": "marker section",
    "tu dong hoa": "automation", "duong tu dong hoa": "automation clips",
    "can not": "quantize quantizer", "vao luoi": "quantize grid", "luoi piano roll": "snap grid",
    "sau phach": "behind timing", "xep be": "voicing voicings", "be doi": "double doubling tracking",
    "thu chong": "double tracking", "dai tram": "bass", "do lon tich hop": "loudness lufs",
    "dinh thuc": "true peak", "bo gioi han": "limiter limiting", "dat tran": "ceiling",
    "cong hai kenh": "mono mid", "pho tan so": "spectrum",
    "bo dao dong": "oscillator harmonics", "nha phim": "release", "duoi sample": "sampler decay",
})
COMMON_WORDS = set(("cua va cho khi nhu bi van hoi voi co la nghe mot lam nao minh toi trong the de o cac nay "
                    "sao gi cach muon duoc a an of to in how is it for my on with").split())


def words(value: str) -> set[str]:
    value = unicodedata.normalize("NFKD", value.casefold().replace("đ","d"))
    value = "".join(c for c in value if not unicodedata.combining(c))
    tokens = re.findall(r"[a-z0-9]+", value)
    phrase_text = " " + " ".join(tokens) + " "
    terms = set(tokens)
    for phrase, equivalent in ALIASES.items():
        if " " + phrase + " " in phrase_text:
            terms.update(equivalent.split())
    return terms - COMMON_WORDS


def index(conn: sqlite3.Connection, catalog: Path = CATALOG) -> None:
    """Rebuild the small derived table atomically from one row per verified section."""
    with catalog.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        fields = {"id","author","title","url","section","skill","genres","topics","note","locator",
                  "checked","language","rights","rag","training","redistribution"}
        if set(reader.fieldnames or ()) != fields or len(reader.fieldnames or ()) != len(fields):
            raise ValueError("Danh mục chỉ nhận metadata và ghi chú tự viết.")
        rows = list(reader)
    keys, urls = {}, {}
    records = []
    for row in rows:
        if None in row or not all(row.values()) or urlsplit(row["url"]).scheme != "https":
            raise ValueError("Nguồn thiếu metadata hoặc URL.")
        date.fromisoformat(row["checked"])
        key, url = row["id"], row["url"]
        if keys.setdefault(key, url) != url or urls.setdefault(url, key) != key:
            raise ValueError("ID hoặc URL nguồn bị trùng.")
        if row["rag"] != "editorial-note-only" or row["training"] != "unlicensed" or row["redistribution"] != "metadata-only":
            raise ValueError("Chỉ nhập ghi chú tự viết và metadata.")
        records.append((key, row["section"], row["skill"], json.dumps(row, ensure_ascii=False)))
    with conn:
        conn.execute("CREATE TABLE IF NOT EXISTS grade_sources(id TEXT, section TEXT, skill TEXT, doc TEXT, PRIMARY KEY(id,section))")
        conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS grade_terms USING fts5(terms)")
        conn.execute("CREATE TABLE IF NOT EXISTS grade_index_version(singleton INTEGER PRIMARY KEY, digest TEXT)")
        conn.execute("DELETE FROM grade_terms")
        conn.execute("DELETE FROM grade_sources")
        conn.executemany("INSERT INTO grade_sources VALUES(?,?,?,?)", records)
        for rowid, payload in conn.execute("SELECT rowid,doc FROM grade_sources"):
            doc = json.loads(payload)
            terms = words(" ".join(doc[k] for k in ("title","section","skill","topics","genres","note")))
            conn.execute("INSERT INTO grade_terms(rowid,terms) VALUES(?,?)",(rowid," ".join(sorted(terms))))
        conn.execute("INSERT OR REPLACE INTO grade_index_version VALUES(1,?)",(fingerprint(catalog),))


def fingerprint(catalog: Path) -> str:
    return "fts5-v3-" + hashlib.sha256(catalog.read_bytes()).hexdigest()


def ensure_index(conn: sqlite3.Connection) -> None:
    exists = conn.execute("SELECT 1 FROM sqlite_master WHERE name='grade_index_version'").fetchone()
    if exists and conn.execute("SELECT digest FROM grade_index_version WHERE singleton=1").fetchone() == (fingerprint(CATALOG),):
        return
    index(conn)


def retrieve(conn: sqlite3.Connection, query: str, skill: str | None = None, limit: int = 2) -> list[dict]:
    query_words = words(query[:1000])
    if not query_words:
        return []
    expression = " OR ".join(f'"{term}"' for term in sorted(query_words))
    rows = conn.execute("""SELECT doc FROM grade_terms JOIN grade_sources ON grade_sources.rowid=grade_terms.rowid
                           WHERE grade_terms MATCH ? AND (? IS NULL OR skill=?) ORDER BY id,section""",
                        (expression,skill,skill))
    ranked = []
    for (payload,) in rows:
        row = json.loads(payload)
        metadata = words(" ".join(row[k] for k in ("title","section","skill","topics","genres")))
        matches = query_words & (metadata | words(row["note"]))
        if matches & metadata or len(matches) >= 2:
            # A phrase in a learner question is more useful when it names a source topic.
            # Keep the existing rubric selection order for skill-filtered grade evidence.
            weight = 0 if skill else len(matches & metadata)
            ranked.append((len(matches) + weight, row))
    ranked.sort(key=lambda item: -item[0])
    ordered = [row for _, row in ranked]
    authors = set()
    diverse = []
    for row in ordered:
        if row["author"] not in authors:
            diverse.append(row)
            authors.add(row["author"])
    return (diverse + [row for row in ordered if row not in diverse])[:limit]


def citation(row: dict) -> str:
    if "#" in row["url"]:
        return row["url"]
    return row["url"] + "#:~:text=" + quote(row["locator"], safe="")

