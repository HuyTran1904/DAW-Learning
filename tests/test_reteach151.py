"""A second PC browser must not turn G6 into an unrelated first request."""
import asyncio
from dataclasses import replace
import json
from pathlib import Path

import httpx
import pytest

from coach import quota15, teacher15
from coach.budget11 import Budget
from coach.inspection14 import revision
from tests.test_review140 import http
from tests.test_scope151 import comparison, wav
from tests.test_teacher15 import connected, packet
from tools.live15 import rehearsal, samples


def test_context_required_before_call(tmp_path: Path):
    b=Budget(tmp_path/"budget")
    epoch=quota15.approve(b,"matrix")
    sent=[]
    def capture(req):
        sent.append(req)
        return rehearsal(req)
    def send(p,case):
        uid=("5" if case=="G5" else "6")*32
        return asyncio.run(teacher15.generate(b,p,uid,epoch,lambda:True,connected,case,
                                             httpx.MockTransport(capture)))
    p=replace(wav(),facts=("Cùng dạng sóng sau cân mức.","Đo RMS."),goal="auto",style="R&B")
    simpler=replace(p,follow="easier",reported=("needs simpler example",))
    assert send(simpler,"G6")["audit"]["calls"]==0 and not sent
    first=send(p,"G5")
    assert first["lesson"]
    for invalid in [p,replace(simpler,revision="b"*20),replace(simpler,facts=("Đổi mốc","Đo RMS.")),
                    replace(simpler,goal="timing"),replace(simpler,constraints=("khác",))]:
        r=send(invalid,"G6")
        assert not r["lesson"] and r["audit"]["calls"]==0 and len(sent)==1
    second=send(simpler,"G6")
    assert second["lesson"] and len(sent)==2
    assert first["audit"]["context_hash"]==second["audit"]["context_hash"]
    for key in ("exercise","explanation"):
        assert first["lesson"][key]!=second["lesson"][key]
        assert len(second["lesson"][key].split())<=16
    assert "mốc" in " ".join(second["lesson"].values())
    assert "mức" in " ".join(second["lesson"].values())
    assert all(text not in sent[1].content.decode() for text in first["lesson"].values())


@pytest.mark.parametrize("part",["explanation","exercise"])
def test_repeated_line_rejected_even_across_sessions(tmp_path:Path,part:str):
    b=Budget(tmp_path/"repeat")
    epoch=quota15.approve(b,"matrix")
    def call(p,case,transport):
        return asyncio.run(teacher15.generate(b,p,case[1]*32,epoch,lambda:True,connected,case,
                                             httpx.MockTransport(transport)))
    first=call(wav(),"G5",rehearsal)
    def repeat(req):
        result=rehearsal(req).json()
        bit=result["candidates"][0]["content"]["parts"][0]
        text=json.loads(bit["text"])
        text[part]=first["lesson"][part].upper().rstrip(".")+"!"
        bit["text"]=json.dumps(text)
        return httpx.Response(200,json=result)
    response=call(replace(wav(),follow="easier",reported=("needs simpler example",)),"G6",repeat)
    assert response["lesson"] is None and response["audit"]["gate"]=="repeated"
    assert not response["audit"]["applied"]

@pytest.mark.parametrize("basis",["gain","uncertain"])
def test_reteach_without_new_observations(basis:str):
    # The real HTTP endpoint is deliberately never involved.
    p=wav(basis)
    def reply(turn:teacher15.Packet) -> dict:
        req=httpx.Request("POST","https://example.invalid",json=teacher15.payload(turn))
        res=rehearsal(req).json()["candidates"][0]["content"]["parts"][0]["text"]
        return teacher15.validate(turn,json.loads(res)).model_dump()
    first=reply(p)
    second=reply(replace(p,follow="easier",reported=("needs simpler example",)))
    assert first["claims"]==second["claims"]==list(p.facts)
    assert all(first[key]!=second[key] for key in teacher15.FIELDS)
    if basis=="uncertain":
        assert "thấp" in first["uncertainty"] and "thấp" in second["uncertainty"]
    for key in ("explanation","exercise"):
        assert len(second[key].split())<=16


@pytest.mark.parametrize("field",["explanation","exercise"])
def test_simplification_limits_do_not_apply_to_initial_answer(field:str):
    from tests.test_scope151 import comparison
    p=wav()
    line="Thử nghe lại cùng một đoạn ngắn ở cùng một mốc rồi đảo thứ tự nghe và so lại."
    assert teacher15.validate(p,dict(comparison(p),**{field:line}))
    with pytest.raises(teacher15.ScopeViolation) as exc:
        teacher15.validate(replace(p,follow="easier"),dict(comparison(p),**{field:line}))
    assert (exc.value.field,exc.value.category)==(field,"simplify_length")

@pytest.mark.parametrize("fault",["missing","wrong_total","negative","wrong_type","over_limit","not_an_object"])
def test_unreconciled_usage_never_applied(tmp_path:Path,fault:str):
    b=Budget(tmp_path/"synthetic")
    epoch=quota15.approve(b,"matrix")
    def invalid(req:httpx.Request) -> httpx.Response:
        body=rehearsal(req).json()
        usage=body["usageMetadata"]
        if fault=="missing":
            del body["usageMetadata"]
        elif fault=="wrong_total":
            usage["totalTokenCount"]+=1
        elif fault=="negative":
            usage.update(thoughtsTokenCount=-1,totalTokenCount=249)
        elif fault=="wrong_type":
            usage["totalTokenCount"]=260.0
        elif fault=="over_limit":
            usage.update(promptTokenCount=16001,totalTokenCount=16121)
        else:
            body["usageMetadata"]=None
        return httpx.Response(200,json=body)
    result=asyncio.run(teacher15.generate(b,wav(),"5"*32,epoch,lambda:True,connected,
                       "G5",httpx.MockTransport(invalid)))
    a=result["audit"]
    assert not result["lesson"] and a["reason"]=="usage"
    assert a["held"] is True and not a["applied"] and "line_hashes" not in a
    assert quota15.report(b,"matrix")["held"]==quota15.HOLD/quota15.NANO
    simpler=replace(wav(),follow="easier",reported=("needs simpler example",))
    assert not teacher15.previous_wav(b,simpler,epoch,True)


@pytest.mark.parametrize("fault",["usage","id","build","version","scope","held","reason","hashes","wire",
                                  "invalid_json","cost","tokens","state","digest"])
def test_inconsistent_receipt_blocks_next_turn(tmp_path:Path,fault:str):
    import sqlite3
    from tools.live15 import receipt
    b=Budget(tmp_path/"isolated")
    epoch=quota15.approve(b,"matrix")
    uid="5"*32
    answer=asyncio.run(teacher15.generate(b,wav(),uid,epoch,lambda:True,connected,
                       "G5",httpx.MockTransport(rehearsal)))
    a=answer["audit"]
    dom=dict(id=uid,digest=a["digest"],displayed=True,remaining=5)
    simpler=replace(wav(),follow="easier",reported=("needs simpler example",))
    assert receipt(b,"G5",dom,False)["status"]=="PASS"
    assert teacher15.previous_wav(b,simpler,epoch,True)
    with sqlite3.connect(b.file) as db:
        if fault=="cost":
            db.execute("UPDATE calls SET cost=cost+1")
        elif fault=="tokens":
            db.execute("UPDATE calls SET inputs=inputs+1")
        elif fault=="state":
            db.execute("UPDATE calls SET state='held'")
        elif fault=="invalid_json":
            db.execute("UPDATE requests15 SET receipt='{'")
        else:
            if fault=="usage":
                a["usage"]["totalTokenCount"]+=1
            elif fault=="hashes":
                a["line_hashes"]=[]
            elif fault=="held":
                a["held"]=True
            else:
                a[fault]="unexpected"
            db.execute("UPDATE requests15 SET receipt=?",(json.dumps(a),))
    assert receipt(b,"G5",dom,False)["status"]=="FAIL"
    assert not teacher15.previous_wav(b,simpler,epoch,True)
    assert quota15.report(b,"matrix")["count"]==1

def test_gain_reteach_keeps_evidence_and_changes_the_guiding_task():
    first=wav()
    second=replace(first,follow="easier",reported=("needs simpler example",))
    def descriptions(p:teacher15.Packet) -> dict:
        body=teacher15.payload(p)
        props=body["generationConfig"]["responseJsonSchema"]["properties"]
        assert all("enum" not in props[k] for k in teacher15.FIELDS)
        return props
    a,b=descriptions(first),descriptions(second)
    assert a["claims"]==b["claims"] and a["evidence_ids"]==b["evidence_ids"]
    for field in ("explanation","exercise"):
        assert a[field]["description"]!=b[field]["description"]
    assert "đảo thứ tự" not in descriptions(replace(first,follow="reversed"))["self_check"]["description"]

@pytest.mark.parametrize("basis,follow",[("gain",""),("gain","easier"),("gain","reversed"),("uncertain","")])
def test_word_groups_stay_in_existing_scope_without_prescribing_answers(basis:str,follow:str):
    schema=teacher15.payload(wav(basis,follow))["generationConfig"]["responseJsonSchema"]
    for field in teacher15.FIELDS:
        prop=schema["properties"][field]
        assert "enum" not in prop and "const" not in prop
        cue=prop["description"].split("Gợi ý gồm ")[1].rstrip(".")
        assert set(cue.replace(",","").split())<=teacher15._LEVEL_WORDS
        if basis=="uncertain":
            assert "giống nhau" not in cue


@pytest.mark.parametrize("basis",["gain","uncertain"])
def test_simpler_turn_sets_a_new_listening_task_without_sending_the_first(basis:str):
    first=wav(basis)
    second=replace(first,follow="easier",reported=("needs simpler example",))
    def guidance(p:teacher15.Packet) -> dict[str,str]:
        body=teacher15.payload(p)
        props=body["generationConfig"]["responseJsonSchema"]["properties"]
        return {field:props[field]["description"] for field in teacher15.FIELDS}
    a,b=guidance(first),guidance(second)
    assert all(a[k]!=b[k] for k in ("explanation","exercise","follow_up","self_check"))
    assert "mốc" in b["follow_up"] and "đoạn ngắn" in b["exercise"]
    assert "đảo thứ tự" in a["self_check"] and "cùng mốc" in b["self_check"]
    limit="mức quá thấp" if basis=="uncertain" else "sai số"
    assert limit in b["uncertainty"]
    assert teacher15.context_hash(first)==teacher15.context_hash(second)


def test_natural_comparison_then_shorter_example_across_sessions(tmp_path:Path,http):
    """Six distinct fields each turn, including connectors that once blocked the first."""
    b=Budget(tmp_path/"independent")
    epoch=quota15.approve(b,"matrix")
    samples(tmp_path)
    left,right=(tmp_path/"A.wav").read_bytes(),(tmp_path/"B.wav").read_bytes()
    response=http.post("/api/v1/inspect14",params=dict(ext="wav",size=len(left),aligned=True,
                       expected=revision(left),style="R&B"),content=left+right,headers={"x-teacher15":"preview"})
    assert response.status_code==200 and response.json()["pair"]["same_shape"]
    p=http.app.state.tickets15[response.json()["teacher15"]["id"]].packet
    assert p.basis=="gain" and "-6.0206" in p.facts[0]
    first=dict(
        explanation="Việc cân mức giúp bạn so sánh hai bản ghi một cách công bằng.",
        hypothesis="Có thể thứ tự nghe làm thay đổi lựa chọn của bạn.",
        exercise="Thử nghe lần lượt hai bản tại cùng một mốc.",
        self_check="Hãy đảo ngược thứ tự nghe rồi so sánh lại cảm nhận của mình.",
        follow_up="Bạn muốn nghe bản nào trước để bắt đầu so sánh?",
        uncertainty="Kết quả đo chỉ cho biết hai dạng sóng trùng nhau trong sai số.",
    )
    second=dict(
        explanation="Nghe cùng chỗ giúp bạn so đúng đoạn ở hai bản.",
        hypothesis="Có thể mốc nghe ảnh hưởng đến cảm nhận của bạn.",
        exercise="Thử lặp lại cùng một đoạn ngắn ở hai bản.",
        self_check="So từng bản ở cùng mốc và cùng mức phát.",
        follow_up="Bạn muốn lặp lại đoạn ngắn từ mốc nào?",
        uncertainty="Cảm nhận còn phụ thuộc vào thứ tự nghe.",
    )
    requests=[]
    def simulate(req:httpx.Request) -> httpx.Response:
        requests.append(req.content.decode())
        body=rehearsal(req).json()
        part=body["candidates"][0]["content"]["parts"][0]
        lesson=json.loads(part["text"])
        lines=first if len(requests)==1 else second
        lesson.update({k:v.lower().rstrip(".?").split() for k,v in lines.items()})
        part["text"]=json.dumps(lesson)
        return httpx.Response(200,json=body)
    audits=[]
    for case,turn,reply in [("G5",p,first),("G6",replace(p,follow="easier",reported=("needs simpler example",)),second)]:
        result=asyncio.run(teacher15.generate(b,turn,case[1]*32,epoch,lambda:True,connected,
                                              case,httpx.MockTransport(simulate)))
        assert result["lesson"]==reply and result["audit"]["applied"]==list(teacher15.FIELDS)
        assert result["audit"]["wire"]=="level_words_v1"
        audits.append(result["audit"])
    assert len(requests)==2 and not any(s in requests[1] for s in first.values())
    assert audits[0]["context_hash"]==audits[1]["context_hash"]
    assert set(audits[0]["line_hashes"]).isdisjoint(audits[1]["line_hashes"])


@pytest.mark.parametrize("basis",["gain","uncertain"])
@pytest.mark.parametrize("turn",["","easier","reversed"])
def test_level_generation_constrains_words_not_sentences(basis:str,turn:str):
    p=wav(basis,turn)
    body=teacher15.payload(p)
    assert "kết thúc bằng dấu hỏi" not in body["systemInstruction"]["parts"][0]["text"]
    props=body["generationConfig"]["responseJsonSchema"]["properties"]
    response=rehearsal(httpx.Request("POST","https://example.invalid",json=body)).json()
    output=json.loads(response["candidates"][0]["content"]["parts"][0]["text"])
    lesson=teacher15.validate(p,output)
    for field in teacher15.FIELDS:
        schema=props[field]
        assert "kết thúc bằng dấu hỏi" not in schema["description"]
        assert schema["type"]=="array" and "enum" not in schema
        choices=schema["items"]["enum"]
        assert len(set(choices))==len(choices)>=20 and all(len(w.split())==1 for w in choices)
        assert not {"piano","giọng","guitar","bè","trống","đàn","pha","plugin"}.intersection(choices)
        if basis=="uncertain":
            assert not {"trùng","giống"}.intersection(choices)
        assert isinstance(output[field],list) and set(output[field])<=set(choices)
        assert schema["minItems"]<=len(output[field])<=schema["maxItems"]<=20
        assert getattr(lesson,field).lower().rstrip(".?").split()==output[field]
    assert len(json.dumps(body,ensure_ascii=False).encode())+2048<=quota15.IN_MAX


def test_word_only_protocol_still_checks_meaning_and_handles_malformed_input():
    p=wav()
    body=teacher15.payload(p)
    props=body["generationConfig"]["responseJsonSchema"]["properties"]
    result=rehearsal(httpx.Request("POST","https://example.invalid",json=body)).json()
    data=json.loads(result["candidates"][0]["content"]["parts"][0]["text"])
    for sentence in ("Cân mức giúp bạn so sánh hai bản ở cùng mốc.",
                     "Nghe hai bản cùng mức giúp bạn so lại cùng đoạn."):
        words=sentence.lower().rstrip(".").split()
        assert teacher15.validate(p,dict(data,explanation=words)).explanation==sentence
    unsupported="bạn đã nghe thấy hai bản khác nhau".split()
    assert set(unsupported)<=set(props["explanation"]["items"]["enum"])
    with pytest.raises(teacher15.ScopeViolation) as fault:
        teacher15.validate(p,dict(data,explanation=unsupported))
    assert fault.value.category=="listener_assumption"
    for invalid in [[],[None],["nghe"]*21,["nghe"]*9,["tự ý thêm nội dung"]*8,
                    ["nghe","từng","bản",True,"ở","cùng","mốc","này"]]:
        with pytest.raises(ValueError):
            teacher15.validate(p,dict(data,explanation=invalid))
    for other in (replace(p,basis="pair"),replace(p,basis="single"),replace(p,intent="MIDI",basis="midi")):
        schema=teacher15.payload(other)["generationConfig"]["responseJsonSchema"]["properties"]
        assert all(schema[f]["type"]=="string" for f in teacher15.FIELDS)
        with pytest.raises(ValueError):
            teacher15.validate(other,data)


@pytest.mark.parametrize("field,words",[
    ("explanation","nghe mức này hai bản đoạn để và"),
    ("follow_up","bạn nghe hai bản ở cùng mốc"),
    ("exercise","một đoạn ở mốc này với hai bản"),
    ("self_check","thứ tự nghe hai bản ở cùng mốc"),
    ("uncertainty","hai bản ở cùng mốc với mức phát"),
])
def test_no_list_of_valid_words_in_place_of_a_teaching_point(field:str,words:str):
    p=wav()
    assert set(words.split())<=set(teacher15.level_words(p,field))
    with pytest.raises(teacher15.ScopeViolation) as err:
        teacher15.validate(p,dict(comparison(p),**{field:words.split()}))
    assert (err.value.field,err.value.category)==(field,"level_shape")


@pytest.mark.parametrize("field,bad,good",[
    ("hypothesis","có thể thứ tự nghe ảnh hưởng đến lựa chọn cảm nhận",
     "có thể thứ tự nghe ảnh hưởng đến cảm nhận"),
    ("follow_up","bạn nghe bản nào trước cùng mốc không",
     "bạn muốn nghe bản nào trước"),
    ("uncertainty","cảm nhận còn phụ thuộc mức phát thứ tự nghe sai số",
     "cảm nhận còn phụ thuộc vào thứ tự nghe"),
    ("uncertainty","cảm nhận còn phụ thuộc vào mức phát thứ tự nghe",
     "hai dạng sóng trùng nhau trong sai số sau khi cân mức"),
])
def test_word_protocol_rejects_stacked_nouns_and_double_questions(field:str,bad:str,good:str):
    p=wav()
    assert set(bad.split()+good.split())<=set(teacher15.level_words(p,field))
    with pytest.raises(teacher15.ScopeViolation) as failure:
        teacher15.validate(p,dict(comparison(p),**{field:bad.split()}))
    assert failure.value.rule=="grammar"
    lesson=teacher15.validate(p,dict(comparison(p),**{field:good.split()}))
    assert getattr(lesson,field).casefold().rstrip(".?")==good


def test_word_protocol_does_not_fall_back_to_unstructured_provider_text(tmp_path:Path):
    b=Budget(tmp_path/"no_downgrade")
    epoch=quota15.approve(b,"matrix")
    def send(req:httpx.Request) -> httpx.Response:
        payload=rehearsal(req).json()
        part=payload["candidates"][0]["content"]["parts"][0]
        document=json.loads(part["text"])
        document["exercise"]="Thử nghe hai bản cùng mốc sau khi cân mức."
        part["text"]=json.dumps(document)
        return httpx.Response(200,json=payload)
    result=asyncio.run(teacher15.generate(b,wav(),"5"*32,epoch,lambda:True,connected,
                                         "G5",httpx.MockTransport(send)))
    assert result["lesson"] is None and not result["audit"]["applied"]
    assert result["audit"]["category"]=="level_shape"
    assert result["audit"]["rule"]=="array_required"
    from tools.live15 import diagnostics
    assert diagnostics(b)["G5"]["rule"]=="array_required"
    assert result["audit"]["field_name"]=="exercise" and result["audit"]["calls"]==1
    assert "Thử nghe" not in json.dumps(result,ensure_ascii=False)


@pytest.mark.parametrize("turn",["","easier","reversed"])
def test_compact_wire_retains_word_lists_and_local_length_limits(turn:str):
    p=wav(follow=turn)
    body=teacher15.provider_payload(p)
    guide=body["systemInstruction"]["parts"][0]["text"]
    assert "thứ tự nghe" in guide and "cùng mốc" in guide
    assert ("thử lặp" if turn=="easier" else "thử nghe") in guide
    schema=body["generationConfig"]["responseJsonSchema"]["properties"]
    local=teacher15.payload(p)["generationConfig"]["responseJsonSchema"]["properties"]
    for field in teacher15.FIELDS:
        assert schema[field]["items"]==local[field]["items"]
        assert "maxItems" not in schema[field] and "minItems" not in schema[field]
        for count in (5,local[field]["maxItems"]+1):
            with pytest.raises(teacher15.ScopeViolation) as exc:
                teacher15.level_sentence(p,field,schema[field]["items"]["enum"][:count])
            assert exc.value.rule=="count"
    for field in ("evidence_ids","claims","action_ids","revision","interpreted_intent"):
        assert schema[field]==local[field]
    assert teacher15.provider_payload(packet())==teacher15.payload(packet())
