from pathlib import Path
import pytest
from coach.decisions58 import conversational,check_step
from tools.dev72 import chains
from api.coaching import coach,Question


def test_lock_dialogues()->None:
    from hashlib import sha256
    from tools.store59 import data
    cases=list(chains())
    assert len(cases)==120 and len(set(k for k,_ in cases))==40
    assert sha256(data(cases)).hexdigest()=="fca90b3c46df8b6030a22cc768ffc233c90a8118970c78595f54003585fb10de"


def test_bound_to_current_revision()->None:
    s="Kể mình nghe vì sao chọn vòng này"
    op=conversational(s,"a"*20)
    assert op and check_step(s,"a"*20,op)
    assert not check_step(s,"b"*20,op)
    assert not check_step("Đừng "+s,"a"*20,op)
    for forged in ({"value":3},{"action":"listen"},{"field":"tempo"},{"condition":"has_previous"}):
        assert not check_step(s,"a"*20,op.model_copy(update=forged))


@pytest.mark.parametrize(("text","ask"),[
    ("Đổi từ 301 lên 302",True),("Cho nghe riêng",True),("Giữ tempo và tăng lên 140 BPM",True),
    ("Bạn An nói “tăng 8 BPM”, ý là sao?",False),("Em ơi đừng đổi giọng",False),
    ("Bạn đừng dùng piano để tăng 5 BPM",False),("Vẫn giữ cái trước",False)])
def test_keep_loop(tmp_path:Path,text:str,ask:bool)->None:
    a=coach(Question(question="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"),root=tmp_path)
    b=coach(Question(question=text,conversation=a.conversation,local=True,guided=True),root=tmp_path)
    assert not b.clips and (b.scope=="missing")==ask and b.conversation==a.conversation and b.inference.calls==0
