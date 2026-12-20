from pathlib import Path

import pytest

from coach import knowledge
from coach.review import can_embed

@pytest.mark.parametrize("q,sid",[
    ("Cách gảy và kéo vĩ trong Sakura khác nhau thế nào?","fl-sakura"),
    ("Sawer làm sắc tiếng bằng SYNC FREQ ra sao?","fl-sawer"),
    ("Trong Morphine, làm sao thay thời gian chuyển giữa các breakpoint?","fl-morphine"),
    ("GMS khởi động lại pha OSC 2 có tác dụng gì?","fl-gms"),
    ("MiniSynth mất tiếng ở biên Modifier trong Pulse vì sao?","fl-minisynth"),
    ("Dùng Edison thu từ Mixer khi project phát","fl-edison"),
    ("Trong Harmless, harmonic mask tác dụng ra sao?","fl-harmless"),
    ("Harmor có thể tái tổng hợp mẫu hay không?","fl-harmor"),
    ("Plucked! có thể ngừng tiếng ngay lúc thả phím không?","fl-plucked"),
    ("BooBass thay đổi âm sắc phần treble như thế nào?","fl-boobass"),
    ("Fruity Formula Controller liên kết với knob khác qua đâu?","fl-formula"),
    ("Control Surface có điều khiển XY không?","fl-surface"),
])
def test_specific_instrument_study(q:str,sid:str,tmp_path:Path) -> None:
    _,found=knowledge.search(q,tmp_path)
    assert found and found[0]["id"]==sid
    item=found[0]
    assert item["publisher"]=="Image-Line" and item["daw"]=="FL Studio"
    assert not can_embed(item) and not item["rights"]["training"]
    assert item["exercise"]["condition"]!=item["note"]
    assert item["beginner"]!=item["technical"]
    assert len(item["checksum"])==64 and item["locator"] and item["retrieved_at"]
    _,other=knowledge.search("Trong Ableton Live "+q,tmp_path)
    assert not any(r["id"]==sid for r in other)
