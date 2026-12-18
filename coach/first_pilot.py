"""Aggregate observer records without writing participants' data to SQLite."""
import csv
from dataclasses import dataclass
from io import StringIO
import json
from math import isfinite
from statistics import median

STEPS = ("bat_dau", "tiep_tuc", "san_pham", "so_sanh")
FIELDS = ("ma", "nhanh", "hoan_thanh", "phut", *STEPS, "sau_48h", "tu_lam", "ly_do_dung")
TEMPLATE = (",".join(FIELDS)+"\r\n").encode("utf-8-sig")
FOLLOW_STEPS = ("tim_mixer", "doi_muc", "xuat_lai")
FOLLOW_FIELDS = ("ma", "sau_48h", *FOLLOW_STEPS)
FOLLOW_TEMPLATE = (",".join(FOLLOW_FIELDS)+"\r\n").encode("utf-8-sig")
BRANCHES = {"mau": "WAV mẫu", "tu_xuat": "Tự xuất"}
STAGES = dict(zip(STEPS, ("Bắt đầu", "Tiếp tục", "Sản phẩm", "So sánh")))
FOLLOW_NAMES = dict(zip(FOLLOW_STEPS, ("Tìm Mixer", "Đổi mức", "Xuất lại")))
Row = dict[str, str]
Aggregate = dict[str, str | int | float | None]


@dataclass(frozen=True)
class PilotReport:
    branches: list[Aggregate]
    help_by_stage: list[Aggregate]
    follow_up: list[Aggregate]

    def download(self) -> bytes:
        """Allow only fixed aggregate tables, without identifiers or observer notes."""
        return json.dumps({
            "format": "first-pilot/2", "branches": self.branches,
            "help_by_stage": self.help_by_stage, "follow_up": self.follow_up,
            "limitation": "Các phiên có thể khác thiết bị và kinh nghiệm. Thiếu phiếu chi tiết không có nghĩa là làm sai.",
            "check": "Đếm lại từng mã trên phiếu gốc và lặp ba thao tác trên dự án khác sau 48 giờ.",
        }, ensure_ascii=False, allow_nan=False, indent=2).encode("utf-8")


def _read(data: bytes) -> dict[str, list[Row]]:
    if len(data) > 1024**2:
        raise ValueError("CSV vượt 1 MiB.")
    try:
        reader = csv.reader(StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        if tuple(next(reader, [])) != FIELDS:
            raise ValueError("Dùng đúng tiêu đề CSV trong mẫu.")
        groups: dict[str, list[Row]] = {key: [] for key in BRANCHES}
        seen = set()
        for values in reader:
            if not values:
                continue
            error = f"Kiểm tra dòng {reader.line_num}."
            if len(values) != len(FIELDS):
                raise ValueError(error + " Số cột không đúng.")
            row = dict(zip(FIELDS, (value.strip() for value in values)))
            code = row["ma"].casefold()
            if not code or code in seen:
                raise ValueError(error + " Mã phiên trống hoặc trùng.")
            seen.add(code)
            if row["nhanh"] not in groups or row["hoan_thanh"] not in ("0", "1"):
                raise ValueError(error + " Kiểm tra nhánh và trạng thái hoàn thành.")
            if row["hoan_thanh"] == "0" and not row["ly_do_dung"]:
                raise ValueError(error + " Cần lý do dừng.")
            try:
                minutes = float(row["phut"])
                if not isfinite(minutes) or minutes <= 0 or any(not 0 <= int(row[k]) <= 2**31-1 for k in STEPS):
                    raise ValueError
            except ValueError as exc:
                raise ValueError(error + " Kiểm tra thời lượng và số lần cần trợ giúp.") from exc
            if row["sau_48h"] not in ("", "0", "1") or (
                row["tu_lam"] not in (("0", "1", "2", "3") if row["sau_48h"] == "1" else ("",))
            ):
                raise ValueError(error + " Kiểm tra dữ liệu sau 48 giờ.")
            groups[row["nhanh"]].append(row)
    except (UnicodeError, csv.Error) as exc:
        raise ValueError("Cần CSV UTF-8 phân cách bằng dấu phẩy.") from exc
    return groups


def _merge(groups: dict[str, list[Row]], data: bytes) -> None:
    if len(data) > 1024**2:
        raise ValueError("Phiếu 48 giờ vượt 1 MiB.")
    sessions = {r["ma"].casefold(): r for rows in groups.values() for r in rows}
    seen: set[str] = set()
    try:
        reader = csv.reader(StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        if tuple(next(reader, [])) != FOLLOW_FIELDS:
            raise ValueError("Dùng đúng tiêu đề mẫu theo dõi 48 giờ.")
        for fields in reader:
            if not fields:
                continue
            error = f"Phiếu 48 giờ dòng {reader.line_num}"
            if len(fields) != len(FOLLOW_FIELDS):
                raise ValueError(f"{error} cần đủ 5 cột.")
            code, returned, *steps = [v.strip() for v in fields]
            code = code.casefold()
            if code not in sessions or code in seen:
                raise ValueError(f"{error} có mã trùng hoặc không có trong phiếu buổi đầu.")
            seen.add(code)
            if returned not in ("0", "1") or (returned == "1" and any(v not in ("0", "1") for v in steps)):
                raise ValueError(f"{error} cần 0 hoặc 1 cho trạng thái và từng thao tác đã đánh giá.")
            if returned == "0" and any(steps):
                raise ValueError(f"{error} cần để trống thao tác khi không quay lại.")
            row = sessions[code]
            count = str(steps.count("1")) if returned == "1" else ""
            if row["sau_48h"] and (row["sau_48h"], row["tu_lam"]) != (returned, count):
                raise ValueError(f"{error} mâu thuẫn với kết quả buổi đầu. Đối chiếu phiếu gốc.")
            row.update(sau_48h=returned, tu_lam=count)
            row.update(zip(FOLLOW_STEPS, steps))
    except (UnicodeError, csv.Error) as exc:
        raise ValueError("Phiếu 48 giờ cần là CSV UTF-8 phân cách bằng dấu phẩy.") from exc


def evaluate(data: bytes, follow_up: bytes | None = None) -> PilotReport:
    groups = _read(data)
    if follow_up is not None:
        _merge(groups, follow_up)
    results: list[Aggregate] = []
    stages: list[Aggregate] = []
    details: list[Aggregate] = []
    for branch, rows in groups.items():
        if not rows:
            continue
        finished = [float(row["phut"]) for row in rows if row["hoan_thanh"] == "1"]
        follow = [int(row["tu_lam"]) for row in rows if row["sau_48h"] == "1"]
        reached = sum(bool(row["sau_48h"]) for row in rows)
        observed = [r for r in rows if r["sau_48h"] == "1" and FOLLOW_STEPS[0] in r]
        for key, label in STAGES.items():
            helped = [r for r in rows if int(r[key]) > 0]
            stages.append({"Nhánh": BRANCHES[branch], "Bước": label, "Phiên cần giúp": len(helped),
                           "Tổng lượt giúp": sum(int(r[key]) for r in helped),
                           "Phiên cần giúp nhiều lần": sum(int(r[key]) > 1 for r in helped)})
        for key, label in FOLLOW_NAMES.items():
            details.append({"Nhánh": BRANCHES[branch], "Thao tác": label, "Có phiếu chi tiết": len(observed),
                            "Tự làm": sum(r[key] == "1" for r in observed) if observed else None,
                            "Chưa tự làm": sum(r[key] == "0" for r in observed) if observed else None})
        results.append({
            "Nhánh": BRANCHES[branch],
            "Bắt đầu": len(rows), "Hoàn thành": len(finished),
            "Dừng": len(rows)-len(finished),
            "Hoàn thành (%)": round(100*len(finished)/len(rows), 1),
            "Trung vị phút hoàn thành": _median(finished) if finished else None,
            "Có kết quả liên hệ 48h": reached,
            "Chưa có kết quả 48h": len(rows)-reached, "Không quay lại": reached-len(follow),
            "Quay lại (%) trên số có kết quả": round(100*len(follow)/reached, 1) if reached else None,
            "Có phiếu chi tiết": len(observed),
            "Quay lại": len(follow), "Tự làm đủ 3 bước": follow.count(3),
            **{f"Trợ giúp · {key}": sum(int(r[key]) for r in rows) for key in STEPS},
        })
    return PilotReport(results, stages, details)


def _median(values: list[float]) -> float:
    value = median(values)
    return value if isfinite(value) else median(v/2 for v in values)*2


def summarize(data: bytes) -> list[Aggregate]:
    return evaluate(data).branches
