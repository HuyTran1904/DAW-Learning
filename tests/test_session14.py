import json
from urllib.parse import quote

from test_review130 import http,flags,ask
from test_actions14 import INIT


def test_cannot_apply_in_another_conversation(http,flags):
    left=ask(http,INIT)
    right=ask(http,INIT)
    prompt="Nghe thử 96 BPM"
    preview=ask(http,prompt,left)
    q=dict(question="Áp dụng bản thử",guided=True,daw="FL Studio",conversation=right["conversation"],
           apply_preview=dict(prompt=prompt,revision=preview["preview_revision"]))
    r=http.post("/api/v1/mix-coach?size=0",headers={"x-question":quote(json.dumps(q))})
    assert r.status_code==200
    assert r.json()["scope"]=="missing" and r.json()["conversation"]==right["conversation"]
