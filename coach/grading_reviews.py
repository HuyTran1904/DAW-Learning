"""Local listening notes and independent audits of a saved grade."""
import argparse
from collections import Counter
from collections.abc import Iterable
from contextlib import closing
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3
from statistics import median

from .grade_cases import digest, line, stored, validate
from .history import database

CRITERIA = {
    "location": "Mốc nghe đúng đoạn",
    "evidence": "Bằng chứng hỗ trợ nhận xét",
    "source": "Mục tài liệu hỗ trợ nguyên tắc",
    "action": "Thao tác làm được trong FL Studio",
    "restraint": "Gia sư tránh bắt lỗi vô cớ",
}
RATINGS = ("Đạt", "Chưa đạt", "Chưa thể kiểm tra")
DECISIONS = ("Đồng ý", "Có cách khác hợp lý", "Bác bỏ", "Thiếu dữ liệu")
LABELS = ("Đã đạt mục tiêu", "Cần sửa", "Nhiều lựa chọn hợp lý", "Thiếu dữ liệu")
FL_RESULTS = ("Chưa quan sát", "Tự làm được", "Làm được khi có trợ giúp", "Chưa làm được")


def case_id(case: dict) -> str:
    return digest(line(case).encode("utf-8"))


def reviewer_id(name: str) -> str:
    value = " ".join(name.split()).casefold()
    if not 1 <= len(value) <= 80:
        raise ValueError("Cần mã người duyệt dài 1–80 ký tự.")
    return value


def check_note(note: dict, duration: float) -> None:
    if set(note) != {"label","window_s","evidence","limitation","check"} or note["label"] not in LABELS:
        raise ValueError("Kiểm tra nhãn nghe độc lập.")
    for field in ("evidence","limitation","check"):
        if not isinstance(note[field], str) or not 1 <= len(note[field].strip()) <= 2000:
            raise ValueError("Điền bằng chứng, giới hạn và cách kiểm tra lại, mỗi mục tối đa 2.000 ký tự.")
    interval = note["window_s"]
    if interval is not None:
        if (not isinstance(interval,list) or len(interval) != 2
                or any(type(t) not in (float,int) or not math.isfinite(t) for t in interval)
                or not 0 <= interval[0] < interval[1] <= duration):
            raise ValueError("Đoạn nghe phải nằm trong bản A và có độ dài dương.")


def check_audit(audit: dict) -> None:
    if not isinstance(audit, dict) or set(audit) - {"fl_trial"} != {"decision","reason","alternative","ratings"} or audit["decision"] not in DECISIONS:
        raise ValueError("Thiếu kết luận đối chiếu.")
    if not isinstance(audit["reason"],str) or not 1 <= len(audit["reason"].strip()) <= 2000:
        raise ValueError("Ghi lý do cho kết luận, tối đa 2.000 ký tự.")
    other = audit["alternative"]
    if not isinstance(other,str) or len(other) > 2000 or (audit["decision"] == DECISIONS[1] and not other.strip()):
        raise ValueError("Mô tả phương án khác hợp lý, tối đa 2.000 ký tự.")
    ratings = audit["ratings"]
    if not isinstance(ratings,dict) or ratings.keys() != CRITERIA.keys() or any(v not in RATINGS for v in ratings.values()):
        raise ValueError("Cần đánh giá cả năm tiêu chí.")
    if "fl_trial" in audit:
        trial = audit["fl_trial"]
        if (not isinstance(trial, dict) or set(trial) != {"result", "observation"}
                or trial["result"] not in FL_RESULTS[1:]
                or not isinstance(trial["observation"], str)
                or not 1 <= len(trial["observation"].strip()) <= 2000):
            raise ValueError("Chọn kết quả thử trong FL Studio và ghi điều đã quan sát, tối đa 2.000 ký tự.")


def history(conn: sqlite3.Connection, case: dict) -> dict[str,list[dict]]:
    conn.execute("""CREATE TABLE IF NOT EXISTS grading_reviews(
        project TEXT NOT NULL, take TEXT NOT NULL, reviewer TEXT NOT NULL,
        version INTEGER NOT NULL, payload TEXT NOT NULL,
        PRIMARY KEY(project,take,reviewer,version),
        FOREIGN KEY(project,take) REFERENCES grade_cases(project,take) ON DELETE CASCADE)""")
    rows = conn.execute("""SELECT reviewer,payload FROM grading_reviews
                           WHERE project=? AND take=? ORDER BY reviewer,version""",
                        (case["project"],case["take"]))
    result: dict[str,list[dict]] = {}
    for reviewer, payload in rows:
        result.setdefault(reviewer,[]).append(json.loads(payload))
    return result


def revoke_training(conn: sqlite3.Connection, case: dict) -> None:
    """Withdraw permission on the stored case, preserving independent listening history."""
    updated = dict(case, rights="local-only", rights_basis=None)
    with conn:
        result = conn.execute("UPDATE grade_cases SET payload=? WHERE project=? AND take=? AND payload=?",
                              (line(updated),case["project"],case["take"],line(case)))
        if not result.rowcount:
            raise ValueError("Ca đã thay đổi. Mở lại trước khi thu hồi quyền.")


def summary(records: dict[str,list[dict]]) -> dict:
    latest = [entries[-1] for entries in records.values() if entries[-1]["audit"]]
    decisions = Counter(r["audit"]["decision"] for r in latest)
    labels = Counter(r["note"]["label"] for r in latest)
    agreement = "Cần thêm người duyệt"
    if len(latest) >= 2:
        agreement = "Cùng nhãn và kết luận" if len(labels) == len(decisions) == 1 else "Có bất đồng"
    return {"completed":len(latest), "agreement":agreement, "decisions":dict(decisions), "labels":dict(labels),
            "ratings":{k:dict(Counter(r["audit"]["ratings"][k] for r in latest)) for k in CRITERIA}}


def pilot_report(conn: sqlite3.Connection, cases: list[dict]) -> tuple[list[dict],list[dict]]:
    """Count the latest completed audit per reviewer and take, including abstentions."""
    groups: dict[tuple,dict] = {}
    details = []
    for case in cases:
        inputs = " + ".join(sorted(case.get("input_types",case["inputs"])))
        key = (case["provenance"],case["skill"],inputs)
        group = groups.setdefault(key,{"works":set(),"paired_works":set(),"cases":0,"disputed":0,"votes":0,
                                       "audited":0,"paired":0,"overlaps":[],"trials":Counter(),
                                       "rated":Counter(),"passed":Counter()})
        work = case["original_work"].strip().casefold()
        group["works"].add(work)
        group["cases"] += 1
        records = history(conn,case)
        outcome = summary(records)
        group["disputed"] += int(outcome["agreement"] == "Có bất đồng")
        group["audited"] += int(outcome["completed"] > 0)
        if outcome["completed"] >= 2:
            group["paired"] += 1
            group["paired_works"].add(work)
        for name, entries in records.items():
            latest = entries[-1]
            audit = latest["audit"]
            if not audit:
                continue
            note = latest["note"]
            group["votes"] += 1
            if note["label"] == LABELS[3]:
                group["rated"]["abstention"] += 1
                abstained = case["grade"].get("confidence", "").startswith("Chưa đủ bằng chứng")
                group["passed"]["abstention"] += int(abstained and audit["decision"] == DECISIONS[0])
            trial = audit.get("fl_trial", {})
            outcome_fl = trial.get("result", FL_RESULTS[0])
            group["trials"][outcome_fl] += 1
            for field,rating in audit["ratings"].items():
                if rating == RATINGS[2]:
                    continue
                group["passed"][field] += int(rating == RATINGS[0])
                group["rated"][field] += 1
            if note["label"] == LABELS[0] and audit["ratings"]["restraint"] != RATINGS[2]:
                group["rated"]["false_alarm"] += 1
                group["passed"]["false_alarm"] += int(audit["ratings"]["restraint"] == RATINGS[1])
            human, machine = note["window_s"],case["grade"]["window_s"]
            overlap = None
            if human and machine:
                intersection = max(0.,min(human[1],machine[1])-max(human[0],machine[0]))
                union = human[1]-human[0]+machine[1]-machine[0]-intersection
                overlap = intersection/union
                group["overlaps"].append(overlap)
                overlap = round(overlap, 3)
            details.append({"Dự án":case["project"],"Take":case["take"],"Mã":name,"Nhãn":note["label"],
                            "Kết luận":audit["decision"],"Lý do":audit["reason"],"Giao / hợp":overlap,
                            "Thử trong FL Studio":outcome_fl,"Quan sát":trial.get("observation",""),
                            **{CRITERIA[k]:v for k,v in audit["ratings"].items()}})
    totals = []
    for (origin,skill,inputs),group in sorted(groups.items()):
        ratios = {}
        for field,title in {**CRITERIA,"abstention":"Từ chối đúng / phiếu thiếu dữ liệu","false_alarm":"Bắt lỗi oan trên bài đã ổn"}.items():
            rated = group["rated"][field]
            ratios[title] = f"{group['passed'][field]}/{rated}" if rated else "—"
        overlaps = group["overlaps"]
        trials = group["trials"]
        observed = group["votes"] - trials[FL_RESULTS[0]]
        totals.append({"Nguồn":origin,"Kỹ năng":skill,"Đầu vào":inputs,"Bài gốc":len(group["works"]),
                       "Ca":group["cases"],"Ca đã đối chiếu":group["audited"],"Phiếu":group["votes"],
                       "Ca có ít nhất hai phiếu":group["paired"],"Bài gốc có ca hai phiếu":len(group["paired_works"]),
                       "Ca bất đồng":group["disputed"],
                       "Phiếu đủ hai mốc":len(overlaps),
                       "Trung vị giao / hợp":round(median(overlaps), 3) if overlaps else None,
                       "Phiếu đã thử FL Studio":observed,
                       "Tự làm / đã thử":f"{trials[FL_RESULTS[1]]}/{observed}" if observed else "—",
                       "Cần trợ giúp":trials[FL_RESULTS[2]], "Chưa làm được":trials[FL_RESULTS[3]],
                       **ratios})
    return totals,details


def aggregate_report(totals: list[dict], include_synthetic: bool) -> dict:
    return {"format": "grading-pilot/1", "includes_synthetic": include_synthetic, "groups": totals}


def _merge(conn: sqlite3.Connection, case: dict, incoming: dict[str,list[dict]]) -> None:
    """Append compatible history inside the caller's write transaction."""
    cases = stored(conn)
    if case not in cases:
        validate([*cases,case])
        conn.execute("INSERT INTO grade_cases VALUES(?,?,?)",(case["project"],case["take"],line(case)))
    current = history(conn,case)
    for name, rows in incoming.items():
        if reviewer_id(name) != name or not isinstance(rows,list) or not rows:
            raise ValueError("Mã người duyệt hoặc lịch sử không hợp lệ.")
        previous = current.get(name,[])
        shared = min(len(rows),len(previous))
        if previous[:shared] != rows[:shared]:
            raise ValueError("Hai phiên có nội dung khác nhau. Mở lại lịch sử trước khi lưu.")
        for number, row in enumerate(rows[len(previous):],start=len(previous)+1):
            if set(row) != {"saved","note","audit"} or row["note"] != rows[0]["note"]:
                raise ValueError("Phải giữ nguyên phiếu nghe ban đầu.")
            datetime.fromisoformat(row["saved"])
            check_note(row["note"],case["grade"]["measurements"]["Duration (s)"])
            if number > 1:
                check_audit(row["audit"])
            elif row["audit"] is not None:
                raise ValueError("Phiếu đầu tiên chỉ ghi nhận xét nghe độc lập.")
            conn.execute("INSERT INTO grading_reviews VALUES(?,?,?,?,?)",
                         (case["project"],case["take"],name,number,line(row)))


def submit(conn: sqlite3.Connection, case: dict, name: str, note: dict,
           audit: dict | None, expected_version: int) -> None:
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        key = reviewer_id(name)
        rows = history(conn,case).get(key,[])
        if rows and audit is None and rows[-1]["audit"] is not None:
            raise ValueError("Đã mở đối chiếu. Phiếu nghe đầu tiên được giữ nguyên.")
        if rows and rows[-1]["note"] == note and rows[-1]["audit"] == audit:
            return
        if len(rows) != expected_version:
            raise ValueError("Phiếu đã thay đổi. Tải lại trước khi lưu.")
        record = {"saved":datetime.now(timezone.utc).isoformat(), "note":note, "audit":audit}
        _merge(conn,case,{key:[*rows,record]})


def bundle(case: dict, records: dict[str,list[dict]]) -> str:
    return line({"format":"listening-reviews/1","case":case,"case_id":case_id(case),"records":records})+"\n"


def _import_bundle(conn: sqlite3.Connection, data: bytes) -> None:
    """Validate and merge a local draft within the active transaction."""
    try:
        packet = json.loads(data.decode("utf-8-sig"))
        case = packet["case"]
        if (packet["format"] != "listening-reviews/1" or case_id(case) != packet["case_id"]
                or not isinstance(packet["records"],dict) or not packet["records"]):
            raise ValueError("Gói phiếu duyệt thiếu dữ liệu hoặc sai phiên bản.")
        if case["review"] != "draft" or case["rights"] != "local-only":
            raise ValueError("Chỉ nhập bản nháp có quyền sử dụng trên máy.")
        validate([case])
        if (not isinstance(case["genres"],list) or not all(isinstance(tag,str) for tag in case["genres"])
                or not isinstance(case["sections_s"],list) or len(case["sections_s"]) not in (0,4)
                or any(type(t) not in (float,int) for t in case["sections_s"])
                or any(type(v) not in (float,int,type(None)) for v in (case["bpm"],case["grid_origin_s"]))
                or not all(isinstance(case["grade"][k],str) for k in ("keep","priority","action","check","limitation"))):
            raise ValueError("Ngữ cảnh ca chấm không hợp lệ.")
        for source in case["grade"]["sources"]:
            if not all(isinstance(source[k],str) for k in ("author","locator")):
                raise ValueError("Nguồn thiếu tác giả hoặc mục tra cứu.")
        _merge(conn,case,packet["records"])
    except (KeyError,TypeError,AttributeError,OverflowError,UnicodeError,json.JSONDecodeError,RecursionError) as exc:
        raise ValueError("Tệp phiếu duyệt không hợp lệ.") from exc


def import_bundles(conn: sqlite3.Connection, packets: Iterable[bytes]) -> int:
    """Merge draft review packets together or roll back the whole batch."""
    count = 0
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        for count, packet in enumerate(packets, start=1):
            try:
                _import_bundle(conn, packet)
            except ValueError as exc:
                raise ValueError(f"Gói thứ {count}. {exc}") from exc
    return count


def import_bundle(conn: sqlite3.Connection, data: bytes) -> None:
    import_bundles(conn, (data,))


def main() -> None:
    parser = argparse.ArgumentParser(description="Import draft listening reviews or export aggregate pilot results.")
    parser.add_argument("--db", type=Path, required=True)
    subcommands = parser.add_subparsers(dest="command", required=True)
    importer = subcommands.add_parser("import", help="Import review bundles as one transaction")
    importer.add_argument("packets", nargs="+", type=Path)
    reporter = subcommands.add_parser("report", help="Read a local SQLite snapshot and summarize the pilot")
    reporter.add_argument("--include-synthetic", action="store_true")
    reporter.add_argument("--out", type=Path, help="Create a new UTF-8 JSON file")
    args = parser.parse_args()

    try:
        if args.command == "import":
            with database(args.db) as conn:
                count = import_bundles(conn, (path.read_bytes() for path in args.packets))
            print(f"{count} bundles processed")
            return

        uri = args.db.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as source, closing(sqlite3.connect(":memory:")) as snapshot:
            source.backup(snapshot)
            cases = [case for case in stored(snapshot) if args.include_synthetic or case["provenance"] != "synthetic"]
            validate(cases)
            totals, _ = pilot_report(snapshot, cases)
        report = aggregate_report(totals, args.include_synthetic)
        if args.out:
            with args.out.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
        else:
            print(json.dumps(report, indent=2))
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
