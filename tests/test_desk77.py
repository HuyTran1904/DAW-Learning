from tools.desk77 import issues,desk,triage
import pytest
from tools.policy69 import QUOTA


def test_desk_escapes_and_keeps_pending_separate()->None:
    row=dict(genre="Chưa chỉ định",lesson="<b>id</b>",candidate_digest="a"*64,task="intent")
    report=dict(states={"pending":1},physical={"candidates":1},verified=0,checks={"export":False},
        deficit={t:{"train":50000} for t in ("intent","teaching","review")},splits={"train":0},issues={},
        topic_deficit=QUOTA["topics"])
    audit=triage(report,[row])
    html=desk(audit,[row])
    assert "&lt;b&gt;" in html and "<b>id" not in html and "Thiếu trạng thái đầu" in issues(row)
    assert audit["debt"]["100"]==100 and audit["unique_training_units"]==0
    with pytest.raises(ValueError):
        triage(audit,[row,row])
