"""PC-only workflows through the real ASGI boundary."""
import json
from urllib.parse import quote

from test_review120 import http, flags, ask
import pytest

INIT = "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"

@pytest.mark.parametrize("prompt,source,action",[
    ("Làm cách nào để rút ngắn nốt trong Piano roll?","fl-edit","mép phải"),
    ("Cách thêm một pattern mới trong Channel Rack?","fl-pattern","F4"),
    ("Fruity Limiter dùng để chặn peak trên master như thế nào?","fl-limiter","CEIL"),
    ("Tôi muốn tăng dần âm lượng của hi-hat bằng velocity, làm thế nào?","fl-velocity","cao dần"),
    ("Hi-hat của mình quá chói, nên xử lý EQ thế nào?","fl-peq2","cùng mức"),
    ("Mở Piano roll thế nào?","fl-piano","F7"),
    ("Mute kênh trong FL Studio thế nào?","fl-mute-channel","Mute"),
    ("Bàn phím MIDI không phát tiếng","fl-midi","Enable"),
    ("Thu giọng hát trong FL Studio thế nào?","fl-record-track","micro"),
    ("Reverb cho vocal R&B thế nào?","fl-room-delay","DELAY"),
    ("LUFS là gì?","itu-1770","loudness"),
    ("Tôi không muốn dùng sidechain, còn cách nào để kick nổi trên bass không?","trap-potila","hạ nhẹ bass"),
])
def test_action(http, flags, prompt: str, source: str, action: str) -> None:
    a=ask(http,prompt)
    assert a["sources"][0]["id"].startswith(source+":")
    assert action in a["next_action"] and a["verify"] and a["summary"] and a["limitations"]
    assert "sidechain" not in json.dumps(a,ensure_ascii=False).lower()


def test_no_commit_until_applied(http,flags) -> None:
    base=ask(http,INIT)
    polite=ask(http,"Bạn tăng giúp mình thêm 5 BPM nhé?",base)
    assert polite["conversation"]["composition"]["tempo"]==93
    for text in ["Tang len 118 bpm co gap khong?", "Giả sử kéo dài thành 8 ô thì sao?",
                 "Bạn mình bảo đổi sang Sol trưởng", "Đổi thành 12 ô có dài quá không?",
                 "Mình sợ hạ xuống 55 BPM sẽ chậm quá."]:
        question=ask(http,text,polite)
        assert question["conversation"]==polite["conversation"] and question["keep_playing"],text
        assert not question["clips"]
    prompt="Cho mình nghe thử ở 101 BPM"
    demo=ask(http,prompt,polite)
    assert demo["conversation"]==polite["conversation"] and demo["preview_revision"]
    assert {c["revision"] for c in demo["clips"]}=={demo["preview_revision"]}
    cancelled=ask(http,"Giữ bản hiện tại",demo)
    assert cancelled["conversation"]==polite["conversation"] and not cancelled["preview_revision"]
    def apply(state: dict) -> dict:
        q=dict(question="Áp dụng bản thử",conversation=state,daw="FL Studio",guided=True,
               apply_preview=dict(prompt=prompt,revision=demo["preview_revision"]))
        r=http.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))})
        assert r.status_code==200
        return r.json()
    applied=apply(polite["conversation"])
    assert applied["conversation"]["composition"]["tempo"]==101
    assert applied["conversation"]["revision"]!=demo["preview_revision"]
    stale=apply(applied["conversation"])
    assert stale["scope"]=="missing" and stale["conversation"]==applied["conversation"]
    undo=ask(http,"Hoàn tác",applied)
    assert undo["conversation"]["composition"]==polite["conversation"]["composition"]
