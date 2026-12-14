"""Search local editorial notes. Original media never enters the index."""
import csv
import json
import re
import sqlite3
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit

CATALOG = Path(__file__).with_name("grading_sources.tsv")
ALIASES = {"điệp khúc": "chorus arrangement", "phối khí": "arrangement", "sau nhịp": "pocket timing",
           "lệch nhịp": "pocket timing", "trống trầm": "kick bass", "đuôi bass": "808 bass"}


def words(value: str) -> set[str]:
    value = value.casefold()
    for phrase, equivalent in ALIASES.items():
        if phrase in value:
            value += " " + equivalent
    value = unicodedata.normalize("NFKD", value.replace("đ", "d"))
    return set(re.findall(r"[a-z0-9]+", value))


def index(conn: sqlite3.Connection, catalog: Path = CATALOG) -> None:
    """Rebuild the small derived table atomically from one row per verified section."""
    with catalog.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    keys, urls = {}, {}
    records = []
    for row in rows:
        if not all(row.values()) or urlsplit(row["url"]).scheme != "https":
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
        conn.execute("DELETE FROM grade_sources")
        conn.executemany("INSERT INTO grade_sources VALUES(?,?,?,?)", records)


def retrieve(conn: sqlite3.Connection, query: str, skill: str | None = None, limit: int = 2) -> list[dict]:
    query_words = words(query)
    rows = conn.execute("SELECT doc FROM grade_sources WHERE ? IS NULL OR skill=? ORDER BY id,section", (skill, skill))
    ranked = []
    for (payload,) in rows:
        row = json.loads(payload)
        score = len(query_words & words(" ".join(row[k] for k in ("title","section","skill","topics","genres","note"))))
        if score:
            ranked.append((score, row))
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

