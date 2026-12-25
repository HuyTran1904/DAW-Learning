"""Check teaching material and render the inventory from source + reviewed local runs."""
from collections import Counter
from csv import reader,writer
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from sys import argv
import json
import re

from api.depth91 import ROOT,check_graph,ids,lesson
from api.selfstudy import catalog

DOC=Path(__file__).parents[1]/"docs/zero/9.1"
RUN=DOC.parents[2]/".local-grading/road40/zero"
FLOW = {"blank to portfolio":"R05.10"}
HEADER = ["ID","Tái dùng","Loại dự kiến","Khoảng trống v1","Tệp","Phiên bản","Codex rà",
          "Mở và khôi phục","Kiểm luồng","DAW","Duyệt độc lập","Thử học viên","Cần làm","SHA-256 bài"]


def manual_reviews(path: Path, expected: set[str]) -> dict[str, list[str]]:
    """Keep external evidence attached to its ID even when rows were reordered."""
    if not path.exists():
        return {}
    with path.open(encoding="utf8", newline="") as f:
        header, *rows = reader(f, delimiter="\t")
    if (header not in (HEADER, HEADER[:-1]) or len(rows) != len(expected)
            or any(len(r) != len(header) for r in rows)
            or {r[0] for r in rows} != expected):
        raise ValueError(f"Unexpected progress table: {path}")
    return {r[0]:r for r in rows if any(r[9:12])}


def evidence(log: str) -> tuple[set[str],set[str]]:
    ui:set[str]=set()
    flow:set[str]=set()
    for line in log.splitlines():
        if not re.search(r"\bok\s+\d+ .*@pc ",line):
            continue
        match=re.search(r"(Depth|Solo|Self study offline) ([ZFPIAR]\d{2}\.\d{2})",line)
        if match:
            (ui if match[1]=="Depth" else flow).add(match[2])
        flow.update(v for k,v in FLOW.items() if k in line)
    return ui,flow


def verified_log(run: Path, label: str) -> str:
    """Require a complete passing run, with its original log and runner metadata."""
    info = json.loads((run / "run.json").read_text("utf8"))
    steps = [json.loads(line) for line in (run / "steps.jsonl").read_text("utf8").splitlines()]
    edge, = (step for step in steps if step["step"] == "edge")
    raw = (run / "edge.log").read_bytes()
    log = raw.decode("utf8")
    passed = re.findall(r"(?m)^\s*(\d+) passed \([^\r\n]+\)\s*$", log)
    ok = len(re.findall(r"(?m)^\s*ok\s+\d+ ", log))
    if (info["label"] != label or edge["exit"] != 0
            or sha256(raw).hexdigest() != edge["log_sha256"]
            or not ok or passed != [str(ok)]
            or edge["counts"] != {"passed":ok, "failed":0, "skipped":0, "errors":0}
            or re.search(r"(?m)^\s*\d+ (failed|flaky|skipped|interrupted|timed out)\b", log)):
        raise ValueError(f"Edge run incomplete or inconsistent: {label}")
    return log


def inventory(runs:list[str]) -> None:
    if not runs:
        raise ValueError("Supply Edge run labels to rebuild progress.tsv")
    units=catalog()
    check_graph(set(units))
    with (DOC/"baseline.tsv").open(encoding="utf8") as src:
        before=list(reader(src,delimiter="\t"))[1:]
    assert [x[0] for x in before]==list(units) and len(before)==350
    checks:dict[str,dict[str,str]]={}
    for label in runs:
        run,=RUN.glob("*-"+label)
        log=verified_log(run,label)
        for kind,keys in zip(("ui","flow"),evidence(log)):
            for k in keys:
                if k in ids():
                    assert (ROOT/(k+".json")).stat().st_mtime <= (run/"run.json").stat().st_mtime
                    checks.setdefault(k,{})[kind]=label
    totals:Counter[tuple[int,str]]=Counter()
    path = DOC/"progress.tsv"
    reviewed = manual_reviews(path, set(units))
    rows = []
    for uid,_,_,links,goal,kind,check in before:
        unit=units[uid]
        assert links==",".join(unit.legacy) and goal==unit.goal
        row=checks.get(uid,{})
        file,note="", ""
        if uid in ids():
            d=lesson(uid)
            file="coach/depth91/"+uid+".json"
            note=d.review
            totals[unit.level,"content"]+=1
        for key in row:
            totals[unit.level,key]+=1
        digest = sha256((ROOT/(uid+".json")).read_text("utf8").encode()).hexdigest() if file else ""
        manual = ["", "", ""]
        if uid in reviewed:
            old = reviewed[uid]
            if (len(old) != len(HEADER) or not digest or old[13] != digest
                    or old[4:6] != [file, str(unit.version)]):
                raise ValueError(f"Review history needs reconciliation before updating {uid}")
            manual = old[9:12]
        review = next((task for value, task in zip(manual, ("Thử DAW", "Duyệt độc lập", "Thử học viên"))
                       if not value.strip()), "Đối chiếu minh chứng")
        todo=("Biên soạn" if not file else "Kiểm UI" if "ui" not in row else "Kiểm luồng" if "flow" not in row else review)
        rows.append([uid,links or goal,kind,"Thiếu tiêu chí riêng để kiểm · "+check,file,unit.version,note,row.get("ui",""),row.get("flow",""),*manual,todo,digest])
    with NamedTemporaryFile("w", dir=DOC, encoding="utf8", newline="", delete=False) as out:
        pending = Path(out.name)
        w = writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(rows)
    try:
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)
    for i in range(6):
        print(i,[totals[i,key] for key in ("content","ui","flow")],dict(sorted(Counter(u.mode for u in units.values() if u.level==i).items())))
    print(len(ids()),"lessons",sha256(b"".join((ROOT/(k+".json")).read_bytes() for k in sorted(ids()))).hexdigest())


if __name__=="__main__":
    inventory(argv[1:])
