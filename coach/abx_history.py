"""Validated, audio-free ABX sessions. Dates describe library saves, not capture dates."""
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from hashlib import sha256
from io import StringIO
import math
from pathlib import Path
import re
import sqlite3

from .history import database
from .weekly import LOCAL_ZONE

HEADER = "trial,X,choice,correct,A_start_s,B_start_s,duration_s,A_gain_dB,B_gain_dB"
EXTENDED = HEADER + ",session,metric,matched"
TOPICS = {"rms": "Tương phản động", "crest": "Attack của compressor",
          "bass": "Cân bằng âm sắc", "side": "Mono và stereo"}
MAX_BYTES = 8192
SCHEMA = """CREATE TABLE IF NOT EXISTS abx_sessions (
    token TEXT PRIMARY KEY NOT NULL, saved TEXT NOT NULL, payload TEXT NOT NULL,
    origin TEXT NOT NULL CHECK(origin IN ('player','csv')))"""


@dataclass(frozen=True)
class Session:
    token: str
    metric: str
    matched: str
    cue: tuple[float, float, float, float, float]
    answers: tuple[tuple[str, str], ...]

    @property
    def score(self) -> int:
        return sum(actual == chosen for actual, chosen in self.answers)

    def export(self) -> str:
        extra = [self.token, self.metric, self.matched] if self.metric else []
        rows = [EXTENDED if extra else HEADER]
        for i, (actual, chosen) in enumerate(self.answers, 1):
            values = [i, actual, chosen, int(actual == chosen), *self.cue, *extra]
            rows.append(",".join(map(str, values)))
        return "\r\n".join(rows)


@dataclass(frozen=True)
class Entry:
    saved: datetime
    origin: str
    session: Session


def parse(data: bytes) -> Session:
    if not 0 < len(data) <= MAX_BYTES:
        raise ValueError("Chọn CSV ABX tối đa 8 KiB.")
    try:
        rows = list(csv.reader(StringIO(data.decode("utf-8-sig")), strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise ValueError("CSV ABX phải dùng UTF-8 và dấu phẩy.") from exc
    if len(rows) != 9 or rows[0] not in (HEADER.split(","), EXTENDED.split(",")):
        raise ValueError("Cần CSV ABX có tiêu đề và đúng 8 lượt.")
    answers = []
    for i, row in enumerate(rows[1:], 1):
        if (len(row) != len(rows[0]) or row[0] != str(i) or row[1] not in ("A", "B")
                or row[2] not in ("A", "B") or row[3] != str(int(row[1] == row[2]))
                or row[4:] != rows[1][4:]):
            raise ValueError(f"Kiểm tra thứ tự, đáp án, điểm và mốc ABX ở lượt {i}.")
        answers.append((row[1], row[2]))
    try:
        a, b, length, ga, gb = map(float, rows[1][4:9])
    except ValueError as exc:
        raise ValueError("Mốc và gain ABX cần là số.") from exc
    cue = (a, b, length, ga, gb)
    if (not all(map(math.isfinite, cue)) or min(a, b) < 0 or max(a, b)+length > 1250.000001
            or not .5 <= length <= 8 or min(ga, gb) < -1000 or max(ga, gb) > 0):
        raise ValueError("Mốc, độ dài hoặc gain ABX vượt phạm vi trình phát.")
    if len(rows[0]) == 12:
        token, metric, matched = rows[1][9:]
        if (not re.fullmatch("[0-9a-f]{32}", token) or metric not in TOPICS or matched not in ("0", "1")
                or (matched == "0" and (ga or gb))):
            raise ValueError("Mã phiên, chỉ số hoặc chế độ cân mức ABX không hợp lệ.")
    else:
        metric = matched = ""
        normalized = tuple(v or 0. for v in cue)
        token = sha256(repr((normalized, answers)).encode()).hexdigest()
    return Session(token, metric, matched, cue, tuple(answers))


def save(path: Path, data: bytes, origin: str = "csv") -> bool:
    session = parse(data)
    if origin not in ("player", "csv") or (origin == "player" and not session.metric):
        raise ValueError("Nguồn phiên ABX không hợp lệ.")
    payload = session.export()
    with database(path) as conn:
        conn.execute(SCHEMA)
        saved = datetime.now(LOCAL_ZONE).isoformat(timespec="seconds")
        cursor = conn.execute("""INSERT INTO abx_sessions(token,saved,payload,origin) VALUES(?,?,?,?)
            ON CONFLICT(token) DO NOTHING""", (session.token, saved, payload, origin))
        if cursor.rowcount:
            return True
        if conn.execute("SELECT payload FROM abx_sessions WHERE token=?", (session.token,)).fetchone() != (payload,):
            raise ValueError("Mã ABX đã có dữ liệu khác. Giữ nguyên phiên đã lưu.")
        return False


def entries(conn: sqlite3.Connection) -> list[Entry]:
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='abx_sessions'").fetchone():
        return []
    result = []
    for token, stamp, payload, origin in conn.execute(
            "SELECT token,saved,payload,origin FROM abx_sessions ORDER BY saved DESC,rowid DESC"):
        if not isinstance(payload, str) or not isinstance(stamp, str) or len(payload) > MAX_BYTES:
            raise ValueError("Bản ghi ABX không hợp lệ.")
        session = parse(payload.encode())
        saved = datetime.fromisoformat(stamp)
        if (token != session.token or origin not in ("player", "csv") or (origin == "player" and not session.metric)
                or saved.utcoffset() != LOCAL_ZONE.utcoffset(None) or session.export() != payload):
            raise ValueError("Kiểm tra nguồn, ngày lưu hoặc nội dung phiên ABX.")
        result.append(Entry(saved, origin, session))
    return result


def history(path: Path) -> list[Entry]:
    with database(path) as conn:
        return entries(conn)


def remove(path: Path, entry: Entry) -> bool:
    with database(path) as conn:
        conn.execute(SCHEMA)
        return bool(conn.execute("DELETE FROM abx_sessions WHERE token=? AND saved=? AND payload=?",
                                 (entry.session.token, entry.saved.isoformat(), entry.session.export())).rowcount)


def guidance(group: list[Entry]) -> str:
    if not group:
        return "Chọn hai lần xuất cùng câu nhạc và thay đúng một thông số."
    sessions = [e.session for e in group]
    total = sum(s.score for s in sessions)
    days = len({e.saved.date() for e in group})
    summary = f"Đúng {total}/{8*len(group)} lượt trong {len(group)} phiên lưu vào {days} ngày."
    if len({(s.metric, s.matched) for s in sessions}) > 1 or not sessions[0].metric:
        return summary + " Chọn cùng chỉ số và chế độ cân mức để đối chiếu, hoặc thử lại một cặp mới có ghi chế độ."
    if sessions[0].matched != "1":
        return summary + " Cân loudness rồi nghe lại để kiểm tra ảnh hưởng của chênh lệch mức."
    if total <= 4*len(group):
        return summary + " Tăng độ lệch của một thông số, nghe A/B trước rồi thử lại X."
    return summary + " Giữ cách cân mức, thử một câu nhạc khác và giảm dần độ lệch của thông số."


@dataclass(frozen=True)
class Period:
    metric: str
    matched: str
    origin: str
    sessions: int
    days_saved: int
    correct: int
    previous_sessions: int
    previous_correct: int


def periods(path: Path, start: date, end: date) -> list[Period]:
    """Two inclusive local periods, split by source and listening conditions."""
    if end < start:
        raise ValueError("Khoảng ngày ABX không hợp lệ.")
    previous = start - (end-start) - timedelta(days=1)
    groups: dict[tuple[str, str, str], list[Entry]] = {}
    for entry in history(path):
        if previous <= entry.saved.date() <= end:
            key = (entry.session.metric, entry.session.matched, entry.origin)
            groups.setdefault(key, []).append(entry)
    result = []
    for key, records in sorted(groups.items()):
        current = [r for r in records if r.saved.date() >= start]
        past = [r for r in records if r.saved.date() < start]
        result.append(Period(*key, len(current), len({r.saved.date() for r in current}),
                             sum(r.session.score for r in current), len(past), sum(r.session.score for r in past)))
    return result
