from pathlib import Path
import json
import pytest

from tools import corpus53,train5
from tools.batch57 import assign,clean_example,project,Example
from tools.retrieval57 import metrics,panel


def control(n: int) -> dict:
    # Schema controls only. No signatures, identity claims, permissions or approval.
    prompts=["Kiểm tra tiếng gõ đầu câu với nhịp đếm",
             "Độ rộng bè ngoài có đổi khi đảo hợp âm",
             "Vẽ đường automation cho mức nhạc nền",
             "Đánh dấu ranh giới giữa lời và điệp khúc"]
    return dict(lesson=f"test-{n}",author=f"test-writer-{n}",project=f"test-book-{n}",
                family=f"test-family-{n}",provenance=f"test-source-{n}",references=[f"test-ref-{n}"],
                request=prompts[n],proposed_answer=["So với click","Hát bè cao","Vẽ hai điểm","Đặt mốc"][n])


def test_components_are_transitive_and_order_independent() -> None:
    rows=[control(i) for i in range(4)]
    mapping=assign(rows)
    assert mapping==assign(rows[::-1])
    assert set(mapping.values())=={"train","dev","test"}
    rows[1]["references"]=rows[0]["references"]
    assert assign(rows)["test-0"]==assign(rows)["test-1"]
    rows[2]["author"]=rows[1]["author"]
    assert not assign(rows)


def test_near_duplicate_and_shared_source() -> None:
    rows=[control(i) for i in range(3)]
    rows[1]["request"]=rows[0]["request"]+"?"
    assert not assign(rows)
    rows=[control(i) for i in range(3)]
    rows[2]["references"]=[rows[0]["provenance"]]
    assert not assign(rows)


def test_projection_and_privacy() -> None:
    row=dict(**control(0),goal="Giữ nhịp",readings=[],revision="draft",recheck="Đếm lại",
             source_set="original",genre="Ballad",level="new",limit="Nhịp đẩy có thể có chủ ý.",
             origin="synthetic control",source_revision="draft")
    item=Example.model_validate(row)
    assert clean_example(item)
    line=project(item)
    assert set(line)=={"messages","task","genre"}
    assert [m["role"] for m in line["messages"]]==["system","user","assistant"]
    assert row["proposed_answer"] not in str(line["messages"][:-1])
    for field,value in [("request","private.wav"),("goal","mail@example.org"),
                        ("proposed_answer","heldout"),("request","093 123 4567")]:
        assert not clean_example(item.model_copy(update={field:value}))


def test_real_catalog_rejects_export(tmp_path: Path,monkeypatch: pytest.MonkeyPatch) -> None:
    for mod in corpus53,train5:
        monkeypatch.setattr(mod,"ROOT",tmp_path)
    folder=tmp_path/"review"
    manifest=corpus53.build(folder,tmp_path/"kb")
    report=train5.audit(folder)
    assert len(report["decisions"])==report["rows"]==511  # includes the new Channel Rack Mute note
    assert report["eligible"]==0 and not report["split_ready"]
    assert report["issues"]["no_teacher"]==manifest["pending"]
    assert not report["issues"].get("invalid_schema")
    assert not list(folder.glob("train.jsonl"))
    (folder/"decisions.jsonl").write_text(json.dumps({"verdict":"accept"}),encoding="utf8")
    with pytest.raises(ValueError):
        train5.audit(folder)


def test_open_scoring() -> None:
    assert len(panel())==24
    assert metrics([1,2,3,0,6])==dict(n=5,hit1=1,hit3=3,mrr5=.3667)
