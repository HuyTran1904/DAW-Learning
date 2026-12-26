from pathlib import Path
import pytest
from coach import knowledge as kb
from tools.open73 import cases


def test_new_panel()->None:
    items=cases()
    assert len(items)==len(set(q for _,q in items))==183
    assert sum(s=="-" for s,_ in items)==30
    assert not set(s for s,_ in items if s!="-")-{r["id"] for r in kb.catalog()}


@pytest.mark.parametrize("q",["Không dùng Arpeggiate trong FL","Ableton Live Tools Arpeggiate",
        "Mở .mid gửi từ FL","Gửi .mid hay WAV?","Nhập .mid đã lưu","Đừng gửi .mid"])
def test_no_alias(q:str)->None:
    assert kb.clarify_terms(q)==q


@pytest.mark.parametrize("q,sid",[("FL Studio Tools Arpeggiate chỉnh Range ở đâu?","fl-arp"),
    ("Gửi .mid để người khác sửa nốt thì làm sao?","fl-midi-export"),
    ("Trong FL Studio mở Convolver để thử phòng khác sao?","fl-convolver"),
    ("Không xuất MIDI, muốn nhập pedal CC vào FL thì sao?","fl-cc-import")])
def test_positive_and_revoke(q:str,sid:str,tmp_path:Path)->None:
    assert kb.search(q,tmp_path,daw="FL Studio")[1][0]["id"]==sid
    kb.remove(sid,tmp_path)
    assert all(r["id"]!=sid for r in kb.search(q,tmp_path,daw="FL Studio")[1])
