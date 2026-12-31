"""Rebuild the evidence index. Content review is explicit, never inferred from length."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from graphlib import CycleError, TopologicalSorter

from api.depth91 import ROOT, DeepLesson
from api.selfstudy import table
from coach.curriculum import BY_ID

OUTPUT = ROOT.parents[1] / "docs/audit/LESSON_AUDIT.csv"
READ = {f"{module}.{number:02}" for module in ("Z01", "Z02", "F01", "F02", "F03", "F04", "F05")
        for number in range(1, 11)}
NOTES = {
    "Z01.01": "Thiếu FL ở buổi đầu → nhánh trình duyệt",
    "Z01.06": "Cần có nốt trước khi xếp Pattern",
    "Z02.01": "Cần WAV của chính Pattern",
    "F01.03": "Thiếu nhịp ghép và chia tư",
    "F02.04": "Bổ sung chính tả nốt, quãng bốn và năm trước bài tìm quãng",
    "F02.06": "Bổ sung công thức thứ tự nhiên trước đề đổi âm chủ",
    "F02.07": "Cần tách cùng chủ và tương đối",
    "F03.02": "Bổ sung chọn bậc trước bài nốt chung",
    "F03.03": "Phân biệt cùng tên với cùng cao độ",
    "F03.06": "Thử hỏi đáp trên phím rồi mở rộng từ bốn ô",
    "F04.08": "Tách biến thể giữa hai phần trong bản 16 ô",
    "F05.08": "Tách thay đổi cân bằng lớp và bù mức nghe",
    "F05.09": "Đối chiếu tệp xuất với lưới và nghe lại riêng",
}


def check_edges(edges: dict[str, list[str]], entrances: set[str]) -> list[str]:
    errors = [f"Không có lối vào {k}" for k in edges.keys() - entrances]
    errors.extend(f"{k} → {p}" for k, refs in edges.items() for p in refs if p not in edges)
    try:
        TopologicalSorter(edges).prepare()
    except CycleError as exc:
        errors.append(f"Vòng bắt buộc {exc.args[1]}")
    return errors


def audit(out: Path = OUTPUT) -> list[str]:
    units, modules, links = table("selfstudy"), table("selfmodules"), table("selflinks")
    issues = []
    for rows in (units, modules, links):
        issues.extend(f"Trùng {k}" for k, n in Counter(r[0] for r in rows).items() if n > 1)
    modules_ok = [m for m in modules if len(m)==5 and re.fullmatch(r"[ZFPIAR]\d{2}", m[0])
                  and m[1].strip() and re.fullmatch("[1-5]+", m[2])]
    if len(modules_ok)!=len(modules):
        issues.append("Dòng học phần thiếu tên, sai mã hoặc sai định dạng hoạt động")
    keys = {r[0] for r in units}
    expected = {f"{m[0]}.{n:02}" for m in modules_ok for n in range(1, len(m[2])+1)}
    issues.extend(f"Sai danh mục {k}" for k in expected ^ keys)
    for link in links:
        if len(link)!=2 or link[0] not in BY_ID or link[1] not in keys:
            issues.append("Sai liên kết " + " → ".join(link))
    issues.extend(f"Kỹ năng chưa nối {s}" for s in BY_ID.keys()-{r[0] for r in links})
    issues.extend(f"Thiếu hoặc thừa tài liệu {k}" for k in keys ^ {p.stem for p in ROOT.glob("*.json")})
    graph: dict[str, list[str]] = {}
    entries = []
    for row in units:
        uid = row[0]
        try:
            if not re.fullmatch(r"[ZFPIAR]\d{2}\.\d{2}", uid) or len(row)!=8 or not row[2].strip():
                raise ValueError("Mã hoặc mục tiêu không hợp lệ")
            raw = (ROOT / (uid+".json")).read_text("utf8")
            d = DeepLesson.model_validate_json(raw)
            refs = set(re.findall(r"\b[ZFPIAR]\d{2}\.\d{2}\b", raw + " ".join(row)))
            issues.extend(f"{uid} → {r}" for r in sorted(refs-keys))
            if d.id != uid or not d.evidence or not d.output:
                raise ValueError("Sai mã, thiếu nội dung hoặc nơi ghi kết quả")
        except (OSError, ValueError) as exc:
            issues.append(uid + " " + str(exc).splitlines()[0])
            entries.append([uid] + [""] * 6 + [issues[-1], "P0", "FAIL", "Chưa kiểm chứng", "Chưa kiểm chứng"])
            continue
        graph[uid] = [p.id for p in d.prerequisites if p.kind == "Cần thao tác"]
        optional = [p.id for p in d.prerequisites if p.kind != "Cần thao tác"]
        issues.extend(f"{uid} → {p}" for p in optional if p not in keys)
        entries.append([uid, row[2], " ".join(graph[uid]), " ".join(optional), d.assignment,
                        " / ".join(c.title for c in d.criteria) + " · " + d.media,
                        f"coach/depth91/{uid}.json · /learn/self/{uid} · self/save → self_v1",
                        NOTES.get(uid, ""), "P1" if uid in NOTES else "—",
                        "Tự động", "Đã đọc đầu vào và bài tự làm" if uid in READ else "Chưa kiểm chứng",
                        "Chưa kiểm chứng"])
    issues += check_edges(graph, expected & keys)
    if not issues:
        from api.selfstudy import catalog, self_router
        routes = {(route.path, method) for route in self_router(Path("audit")).routes
                  for method in route.methods}
        if not {("/self/index","GET"), ("/self/unit/{uid}","GET"), ("/self/lesson/{uid}","GET"),
                ("/self/read","POST"), ("/self/save","PUT")} <= routes:
            issues.append("Thiếu đường mở hoặc ghi sổ")
        cards = catalog()
        issues += check_edges(graph, set(cards))
        # Historical evidence only for the exact catalog exercised by selfstudy.spec.
        evidence = json.dumps([(k, u.goal, u.listen) for k, u in cards.items()]).encode()
        if hashlib.sha256(evidence).hexdigest() == "55137a1e3e9a7ace55bab13e89cc097daa6a8f2155cd1d11471bfe4a62f1f33c":
            for entry in entries:
                entry[-1] = "Edge · mở, tiêu đề, mốc nghe, focus · xem FOUNDATION-PC.md"
    for entry in entries:
        related = [issue for issue in issues if entry[0] in issue and entry[0]]
        if related:
            entry[7:10] = [" · ".join(related), "P0", "FAIL"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Mã", "Mục tiêu", "Cần thao tác", "Nên biết / đọc thêm", "Tự làm",
                         "Đánh giá", "Bằng chứng", "Điểm rà", "Ưu tiên", "Cấu trúc", "Nội dung", "UI"])
        writer.writerows(entries)
    print(len(units), "bài", len(modules), "học phần", len({k[:1] for k in keys}), "cấp", len(links), "liên kết kỹ năng")
    return issues


if __name__ == "__main__":
    errors = audit()
    if errors:
        raise SystemExit("\n".join(errors))
