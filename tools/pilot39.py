"""Create private, blank PC listening sheets. No uploads, copying or embedded media."""
import argparse
import csv
from pathlib import Path
from typing import Iterable

COLUMNS = "id source permission consent active style level goal revision file_a file_b".split()
EXPERT = "id focus evidence serious_error feasible useful notes".split()
LEARNER = "id session task finished explain distinguish transfer useful notes".split()
ROLES = {"producer":EXPERT,"teacher":EXPERT,"learner":LEARNER}
RATINGS = {"yes","no","unsure",""}


def write(path: Path, fields: list[str], rows: Iterable[dict]) -> None:
    with path.open("x",encoding="utf-8-sig",newline="") as f:
        sheet=csv.DictWriter(f,fieldnames=fields)
        sheet.writeheader()
        sheet.writerows(rows)


def prepare(folder: Path) -> None:
    folder.mkdir(parents=True,exist_ok=False)
    ids=[f"PC-{i:02}" for i in range(1,13)]
    write(folder/"rights.csv",COLUMNS,({"id":i} for i in ids))
    for role,fields in ROLES.items():
        if role=="learner":
            rows=[dict(id=i,session=n,task=task) for i in ids for n,task in enumerate(
                ("Nghe và giải thích một thay đổi","Sửa rồi đối chiếu A/B","Sau một ngày, áp dụng vào bài khác"),1)]
        else:
            rows=[{"id":i} for i in ids]
        write(folder/(role+".csv"),fields,rows)
    (folder/"READ-ME.txt").write_text(
        "Chỉ lưu cục bộ, không gửi tệp. Mỗi hàng là một bài thật, dùng mã ẩn danh. Ghi nguồn, mục tiêu, "
        "quyền duyệt và lịch sử sửa. Đặt permission, consent và active là yes khi đã có đủ quyền. "
        "Chỉ dùng tên tệp WAV hoặc MIDI trong thư mục này. Nếu thu hồi, dừng duyệt và đặt active=no. "
        "Giao riêng từng phiếu cùng bài đủ quyền và nhận xét Coach đã ẩn cấu hình. Không mở phiếu khác. "
        "Mỗi cột đánh giá dùng yes/no/unsure hoặc để trống. serious_error=yes là có lỗi quan trọng. "
        "Người mới ghi chú buổi, thao tác, đoạn nghe và điều tự giải thích. Không ghi tên thật. "
        "Đánh giá này không cấp quyền huấn luyện.",encoding="utf8")


def read(path: Path, fields: list[str]) -> list[dict]:
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=fields:
            raise ValueError("columns")
        rows=list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError("invalid row")
        return rows


def summarize(folder: Path) -> dict:
    eligible=set()
    seen=set()
    tracks=set()
    styles=set()
    levels=set()
    for row in read(folder/"rights.csv",COLUMNS):
        key=row["id"]
        if not key or key in seen:
            raise ValueError("duplicate")
        seen.add(key)
        if not all(row[k]=="yes" for k in ("consent","permission","active")):
            continue
        if not all(row[k].strip() for k in COLUMNS[:-1]):
            continue
        for name in filter(None,[row["file_a"],row["file_b"]]):
            path=(folder/name).resolve()
            if path.parent!=folder.resolve() or not path.is_file() or path.suffix.lower() not in {".wav",".mid",".midi"}:
                raise ValueError("invalid attachment")
        primary=(folder/row["file_a"]).resolve()
        if primary in tracks:
            raise ValueError("duplicate take")
        tracks.add(primary)
        eligible.add(key)
        styles.add(row["style"])
        levels.add(row["level"])
    report=dict(eligible=len(eligible),styles=len(styles),levels=len(levels),
                missing=0,disagreements=0,critical_flags=0,learner_sessions=0)
    answers={}
    for role,fields in ROLES.items():
        submitted=set()
        for row in read(folder/(role+".csv"),fields):
            key=row["id"]
            session=row.get("session","")
            if (key,session) in submitted or key not in seen or role=="learner" and session not in {"1","2","3"}:
                raise ValueError("unrecognized form")
            submitted.add((key,session))
            if key not in eligible:
                continue
            scores=tuple(row[k] for k in fields[-6:-1])
            if not set(scores)<=RATINGS:
                raise ValueError("ratings")
            if role!="learner" and row["serious_error"]=="yes":
                report["critical_flags"]+=1
            if set(scores)-{"yes","no"}:
                continue
            if role=="learner":
                report["learner_sessions"]+=1
            elif key in answers and scores!=answers[key]:
                report["disagreements"]+=1
            answers[key,role,session]=scores
            if role=="producer":
                answers[key]=scores
    report["missing"]=5*len(eligible)-sum(isinstance(k,tuple) for k in answers)
    return {"status":"NOT_RUN" if not eligible else "REVIEW_REQUIRED",**report}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--prepare",action="store_true")
    args=parser.parse_args()
    if args.prepare:
        prepare(args.folder)
    print(summarize(args.folder))
