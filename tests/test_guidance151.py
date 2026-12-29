"""PC teaching gates using the same public tasks as the live campaign, offline."""
from dataclasses import replace

import pytest

from coach.teacher15 import instruction, validate
from tests.test_review140 import flags, http
from tests.test_review150 import ask
from tests.test_teacher15 import packet, valid
from tools.live15 import QUESTIONS


@pytest.mark.parametrize("text",[QUESTIONS["G1"],"Bỏ chọn trong Piano roll"])
def test_selection_has_one_verified_instruction(http,flags,text):
    r=ask(http,text)
    assert "giữ Ctrl" in r["next_action"] and "vùng trống" in r["next_action"]
    assert "Ctrl+D" in r["next_action"] and "vị trí" in r["verify"]
    p=http.app.state.tickets15[r["teacher15"]["id"]].packet
    assert p.goal=="selection" and p.steps==(r["next_action"],)
    assert "không hướng dẫn nhấp" in instruction(p)


def test_conditional_sidechain(http,flags):
    from coach.teacher15 import payload
    r=ask(http,QUESTIONS["G3"])
    assert "chưa" in r["summary"].lower() and "?" in r["next_action"]
    assert "nếu" in r["explanation"].lower() and "bass riêng" in r["verify"].lower()
    p=http.app.state.tickets15[r["teacher15"]["id"]].packet
    assert p.intent=="sidechain" and any("chưa có bản thu" in s.lower() for s in p.facts)
    assert "giả thuyết" in instruction(p)
    x=dict(valid(p),action_ids=p.preview()["actions"],hypothesis="Có thể tiếng trống che một phần tiếng trầm.",
           exercise="Thử nghe riêng tiếng trầm rồi nghe cùng tiếng trống.")
    assert validate(p,x)
    props=payload(p)["generationConfig"]["responseJsonSchema"]["properties"]
    assert "mức đều" in props["explanation"]["description"]
    assert "theo nhịp" in props["explanation"]["description"]
    assert "trong explanation" in instruction(p).lower()
    assert validate(p,dict(x,explanation="So lúc trống vào với giữa hai cú giúp kiểm mức tiếng trầm."))
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(x,explanation="Hai tiếng đang tranh nhau và làm bass mất đi độ nét."))
    assert "bản thu" in props["uncertainty"]["description"]
    assert "bộ nén" in props["uncertainty"]["description"]
    assert validate(p,dict(x,uncertainty="Chưa có bản thu và chưa biết bộ nén nhận được tín hiệu nào."))
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(x,uncertainty="Chưa có bản thu nhưng tiếng trống che mất bass."))


@pytest.mark.parametrize("key",["exercise","self_check","hypothesis","follow_up","uncertainty","explanation"])
@pytest.mark.parametrize("goal,line",[
    ("selection","Nhấp chuột vào vùng trống bên ngoài nhóm nốt."),
    ("selection","Bấm vào khoảng trống để bỏ chọn."),
    ("sidechain","Âm thanh trống lấn át làm mất sự rõ nét của âm thanh trầm."),
    ("sidechain","Kick đang che mất bass của bạn."),
    ("sidechain","Tiếng trầm bị chìm mỗi khi trống vang lên."),
])
def test_no_unverified_steps_or_masking(key,goal,line):
    p=replace(packet(),intent="sidechain" if goal=="sidechain" else "FL Studio",goal=goal)
    text=line+("?" if key=="follow_up" else "")
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),**{key:text}))


@pytest.mark.parametrize("goal",["auto","timing","groove"])
def test_compare_every_bar_by_goal(http,goal):
    from coach.inspection14 import revision
    from tests.test_review150 import midi
    a,b=midi([24,6,10,21]),midi([8,18,6,21])
    data=http.post("/api/v1/inspect14",params=dict(size=len(a),ext="mid",expected=revision(a),
                   aligned=True,style="Trap",goal=goal),content=a+b,headers={"x-teacher15":"preview"}).json()
    card=data["card"]
    measured=card["measured"]
    assert "24 → 8" in measured and "6 → 18" in measured
    assert "16 tick" in measured and "12 tick" in measured
    assert [r["change"] for r in data["positions"]]==[-16,12,-4]
    assert "Ô 3" in data["positions"][2]["text"] and "4 tick" in data["positions"][2]["text"]
    assert "âm sắc" in card["limit"] and "808" not in card["action"]
    assert ("sát lưới" if goal=="timing" else "độ nhún") in card["check"]
    p=data["teacher15"]["preview"]
    assert p["facts"][0]==measured and card["limit"] in p["constraints"]
    assert card["action"] in p["steps"]


@pytest.mark.parametrize("line",["Bản sau nghe hay hơn.","Âm sắc của nốt thứ hai sáng hơn.",
    "Tiếng trống trở nên ấm hơn.","Câu nhạc nghe rõ hơn sau khi đổi vị trí.",
    "Nốt ở ô đầu đã tạo cảm giác chậm hơn."])
def test_timing_does_not_predict_audio(line):
    p=replace(packet(),intent="MIDI",basis="midi")
    with pytest.raises(ValueError):
        validate(p,dict(valid(p),explanation=line))
    assert validate(p,dict(valid(p),explanation="Thử gõ theo phách trong từng ô rồi so với bản gốc."))


def test_equal_distance_on_opposite_sides():
    from coach.focus15 import compare_midi
    def side(offset):
        event=dict(track=0,channel=1,pitch=42,bar=1,beat=1,seconds=.25,tick=240+offset,offset=offset)
        return dict(tempo=[],meter=[],ppq=480,notes=[event])
    row,=compare_midi(side(-5),side(5))
    assert row["change"]==0 and "đổi phía" in row["text"] and "khoảng cách không đổi" in row["text"]


@pytest.mark.parametrize("goal,line",[
    ("selection","Thử ấn vào vùng trống của lưới."),
    ("selection","Hãy bôi đen các nốt."),
    ("selection","Hãy dùng chuột trái trên khoảng trống."),
    ("sidechain","Trống làm cho tiếng bass không còn rõ."),
    ("sidechain","Tiếng trống và tiếng bass đang chồng lấn."),
    ("sidechain","Bass bị mất khi kick phát."),
    ("midi","Bản B nghe mượt mà hơn bản A."),
    ("midi","Các nốt nghe sáng và trong."),
    ("midi","Âm thanh ở ô đầu tệ hơn."),
    ("midi","Nhạc cụ này phát ra tiếng ấm áp."),
    ("midi","Bản B có độ rõ tốt hơn."),
    ("gain","Bản A sau cân mức nghe rõ hơn bản B."),
    ("gain","Bạn nghe thấy khác biệt sau khi cân mức."),
    ("gain","Sau khi cân mức bản B rõ hơn bản A."),
    ("gain","Có thể bạn vẫn phân biệt hai bản sau khi nghe."),
])
def test_unverified_paraphrases(goal,line):
    intent={"selection":"FL Studio","sidechain":"sidechain","midi":"MIDI","gain":"WAV"}[goal]
    p=replace(packet(),intent=intent,goal=goal,basis=goal if goal in ("gain","midi") else "procedure")
    control=dict(valid(p),hypothesis="Có thể mức phát làm lệch lựa chọn.")
    assert validate(p,control)
    with pytest.raises(ValueError):
        validate(p,dict(control,explanation=line))


def test_midi_limit_is_not_an_audio_observation():
    p=replace(packet(),intent="MIDI",basis="midi")
    limit="Chưa thể suy ra âm sắc từ vị trí đầu nốt."
    assert validate(p,dict(valid(p),uncertainty=limit))
    with pytest.raises(ValueError):
        validate(p,dict(valid(p),uncertainty=limit+" Bản này nghe ấm hơn."))


def test_clear_listening_limit_instead_of_a_verdict():
    p=replace(packet(),intent="WAV",basis="gain")
    x=dict(valid(p),hypothesis="Có thể hai bản nghe giống nhau sau khi cân mức.")
    assert validate(p,dict(x,uncertainty="Nghe giống nhau cũng là một kết quả hợp lệ."))
    with pytest.raises(ValueError):
        validate(p,dict(x,uncertainty="Bạn nghe giống nhau cũng là một kết quả hợp lệ."))

def test_no_verdict_after_hypothesis():
    p=replace(packet(),intent="sidechain")
    for sentence in ("Có thể hai tiếng sát nhau, nhưng kick đang che bass.",
                     "Có thể bass khó nghe. Kick đang lấn tiếng bass.",
                     "Có thể khi nghe cùng, tiếng bass chắc chắn bị chìm."):
        with pytest.raises(ValueError):
            validate(p,dict(valid(p),hypothesis=sentence))


def test_selection_follow_up_is_visual(http,flags):
    r=ask(http,QUESTIONS["G1"])
    p=http.app.state.tickets15[r["teacher15"]["id"]].packet
    prompt=instruction(replace(p,follow="easier"))
    assert "Đếm nhịp" not in prompt and "vùng sáng" in prompt

@pytest.mark.parametrize("a_tick,b_tick,move,anchor",[
    (55,65,"muộn hơn A 10 tick","từ tick 0 sang tick 120"),
    (65,55,"sớm hơn A 10 tick","từ tick 120 sang tick 0"),
    (55,86,"muộn hơn A 31 tick","từ tick 0 sang tick 120"),
    (118,122,"muộn hơn A 4 tick","đổi phía, khoảng cách không đổi"),
    (24,8,"sớm hơn A 16 tick","gần lưới hơn 16 tick"),
])
def test_grid_anchor_is_not_the_direction_of_the_move(a_tick:int,b_tick:int,move:str,anchor:str):
    from api.inspect14 import inspect
    from coach.inspection14 import revision
    from tests.test_focus15 import midi
    a,b=midi(a_tick,0),midi(b_tick,0)
    data=inspect(a+b,len(a),"mid",revision(a),True,None,None,None,None)
    row,=data["positions"]
    assert move in row["text"] and anchor in row["text"]
    if "sang tick" in anchor:
        assert "đổi phía" not in row["text"]
    assert row["at"]==pytest.approx(a_tick/960)

@pytest.mark.parametrize("goal,line",[
    ("selection","Bỏ chọn bằng phím Delete."),
    ("selection","Ấn Delete để bỏ chọn nốt."),
    ("selection","Nhấn phím cách để xóa vùng chọn."),
    ("selection","Chọn hết rồi cắt các nốt."),
    ("selection","Chỉ cần chạm chỗ trống trên lưới."),
    ("sidechain","Bass mờ đi khi kick vào."),
    ("sidechain","Kick khiến bass nhỏ đi mỗi lần vang lên."),
    ("sidechain","Tiếng trống khiến tiếng trầm khó nghe."),
    ("sidechain","Khi có kick thì tiếng bass biến mất."),
    ("midi","Giai điệu nghe dễ chịu hơn."),
    ("midi","Âm thanh của bản B đã được cải thiện."),
    ("midi","Màu âm sáng lên ở ô thứ hai."),
])
def test_unsafe_rewording(goal:str,line:str):
    intent={"selection":"FL Studio","sidechain":"sidechain","midi":"MIDI"}[goal]
    p=replace(packet(),intent=intent,goal=goal,basis="midi" if goal=="midi" else "procedure")
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),exercise=line))


@pytest.mark.parametrize("intent,limit,verdict",[
    ("sidechain","Chưa đủ dữ liệu để kết luận có che lấp.","Bass mờ đi khi kick vào."),
    ("sidechain","Chưa có bản thu để kết luận hai tiếng che nhau.","Kick đang lấn bass."),
    ("MIDI","Chưa có âm thanh để đánh giá âm sắc.","Giai điệu nghe dễ chịu hơn."),
    ("MIDI","Vị trí nốt không cho biết chất lượng âm thanh.","Màu âm sáng hơn."),
])
def test_limit_does_not_license_verdict(intent:str,limit:str,verdict:str):
    p=replace(packet(),intent=intent)
    assert validate(p,dict(valid(p),uncertainty=limit))
    for join in (". ",", nhưng "," và "):
        with pytest.raises(ValueError,match="scope"):
            validate(p,dict(valid(p),uncertainty=limit[:-1]+join+verdict))

@pytest.mark.parametrize("question",[
    "Bạn nghe rõ phách ở ô đầu hay ô sau?",
    "Bạn nghe rõ tiếng đếm ở ô nào?",
    "Bạn nghe hay gõ theo phách trước?",
    "Bạn nghe rõ đầu nốt ở ô nhịp nào?",
    "Bạn muốn gõ theo ô nào trước?",
])
def test_midi_timing_question_is_not_a_quality_claim(question:str):
    p=replace(packet(),intent="MIDI",basis="midi")
    assert validate(p,dict(valid(p),follow_up=question)).follow_up==question
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),follow_up=question[:-1]+", vì bản này nghe sáng hơn?"))


@pytest.mark.parametrize("question",[
    "Bạn thấy âm sắc ở ô sau tốt hơn không?",
    "Bạn có nghe rõ hơn ở bản sau không?",
    "Bạn thấy ô nhịp nào nghe hay hơn?",
    "Bạn nghe rõ phách ở ô đầu hay ô sau vì âm thanh đã hay hơn?",
    "Bạn nghe ra âm nào sáng hơn?",
    "Bạn có thấy tiếng trống đã bớt đục không?",
])
def test_no_leading_midi_sound_verdict(question:str):
    p=replace(packet(),intent="MIDI",basis="midi")
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),follow_up=question))


def test_midi_prompt_asks_for_a_bar_not_tone():
    from coach.teacher15 import payload
    p=replace(packet(),intent="MIDI",basis="midi")
    desc=payload(p)["generationConfig"]["responseJsonSchema"]["properties"]["follow_up"]
    assert "ô nhịp" in desc["description"] and "enum" not in desc
    assert "gõ theo phách" in desc["description"] and "ô nhịp nào" in desc["description"]
    assert "không dùng từ nghe" in desc["description"].lower()
    assert "ô nhịp" not in payload(replace(p,intent="WAV",basis="gain"))["generationConfig"]["responseJsonSchema"]["properties"]["follow_up"]["description"]


@pytest.mark.parametrize("line",[
    "Có thể nốt đang chọn che mất các nốt khác ở xung quanh.",
    "Có thể vùng chọn che khuất nốt bên cạnh.",
    "Có thể nốt được chọn làm ẩn những nốt khác.",
    "Có thể vùng sáng làm mờ đi vị trí nốt.",
])
def test_selection_highlight_does_not_imply_occlusion(line:str):
    p=replace(packet(),intent="FL Studio",goal="selection")
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),hypothesis=line))
    assert validate(p,dict(valid(p),hypothesis="Có thể màu nốt khiến bạn nhầm trạng thái chọn với vị trí."))


@pytest.mark.parametrize("line",[
    "Nhận xét dựa trên hình ảnh thay vì thao tác trực tiếp trên giao diện của bạn.",
    "Từ ảnh chụp có thể thấy vùng chọn.",
    "Tôi thấy các nốt qua màn hình của bạn.",
])
def test_selection_text_does_not_provide_screen_access(line:str):
    p=replace(packet(),intent="FL Studio",goal="selection")
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),uncertainty=line))
    assert validate(p,dict(valid(p),uncertainty="Màu sắc có thể khác tùy giao diện."))
    assert validate(p,dict(valid(p),exercise="Thử nhìn màu của các nốt trên màn hình."))


@pytest.mark.parametrize("line",[
    "Hai tiếng thường cạnh tranh nhau ở vùng tần số thấp.",
    "Có thể tần số trầm của tiếng trống lấn át bass.",
    "Có thể dải trầm đang bị chồng lên nhau.",
    "Có thể sự tương đồng trong dải âm khiến tiếng trầm bị lấp.",
])
def test_no_unmeasured_frequency_diagnosis(line:str):
    p=replace(packet(),intent="sidechain")
    assert validate(p,dict(valid(p),hypothesis="Có thể hai tiếng khó tách ra lúc trống vào."))
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),hypothesis=line))


@pytest.mark.parametrize("a,b",[("gần","xa"),("xa","gần")])
def test_two_bar_contrast_requires_direction_in_score_order(a:str,b:str):
    from coach.teacher15 import payload
    early="1 → 0" if a=="gần" else "0 → 1"
    late="2 → 0" if b=="gần" else "0 → 2"
    measured=(f"Mốc chính A 3.0 s · Ô 8, phách 1, nốt 42 · {late} tick, {b} lưới hơn 2 tick. "
              f"Đối chiếu A 0.5 s · Ô 4, phách 2, nốt 48 · {early} tick, {a} lưới hơn 1 tick.")
    p=replace(packet(),intent="MIDI",basis="midi",facts=(measured,"MIDI"))
    desc=payload(p)["generationConfig"]["responseJsonSchema"]["properties"]["explanation"]["description"]
    assert f"ô trước {a}" in desc and f"ô sau {b}" in desc
    prompt=instruction(p)
    assert f"ô trước {a}" in prompt and f"ô sau {b}" in prompt
    assert "ô nhịp nào" in prompt
    assert validate(p,dict(valid(p),explanation=f"So với A ở ô đầu B {a} lưới hơn còn ở ô sau B {b} lưới hơn."))
    for line in ["Hai ô đều lệch một chút so với lưới.",
                 f"Ô đầu nằm {a} lưới hơn vạch nhịp, còn ô sau xuất hiện {b} lưới hơn mốc này.",
                 f"Ô sau {a} lưới hơn còn ô trước {b} lưới hơn.",
                 f"Ở ô đầu B {b} lưới hơn còn ô sau B {a} lưới hơn."]:
        with pytest.raises(ValueError,match="scope"):
            validate(p,dict(valid(p),explanation=line))
    one=replace(p,facts=(measured.replace("Ô 8","Ô 4"),"MIDI"))
    assert validate(one,valid(one))
    parts=dict(reference="So với A",subject="đầu nốt",version="ở bản B",early=a,
               anchor="lưới hơn",first="ở ô trước",link="nhưng",late=b,
               second_anchor="lưới hơn",second="ở ô sau")
    prop=payload(p)["generationConfig"]["responseJsonSchema"]["properties"]["explanation"]
    assert prop["type"]=="object" and set(parts)==set(prop["required"])
    for key in ("early","late"):
        assert set(prop["properties"][key]["enum"])=={"gần","xa"}
    lesson=validate(p,dict(valid(p),explanation=parts))
    assert lesson.explanation==f"So với A, đầu nốt ở bản B {a} lưới hơn ở ô trước nhưng {b} lưới hơn ở ô sau."
    for bad in (dict(parts,early=b),dict(parts,late=a),dict(parts,subject="nốt sáng hơn"),
                dict(parts,first="ở ô sau"),dict(parts,extra="x"),dict(parts,reference=None)):
        with pytest.raises(ValueError,match="scope"):
            validate(p,dict(valid(p),explanation=bad))
    with pytest.raises(ValueError):
        validate(one,dict(valid(one),explanation=parts))


@pytest.mark.parametrize("line",[
    "Mỗi tiếng trống thể hiện một sắc thái riêng khi thay đổi lực đánh.",
    "Tiếng trống sẽ đổi âm sắc theo lực đánh.",
])
def test_velocity_requires_listening_before_a_tone_claim(line:str):
    p=replace(packet(),intent="FL Studio",steps=("force kick +1 selection","force hi-hat -1 selection"))
    with pytest.raises(ValueError,match="scope"):
        validate(p,dict(valid(p),explanation=line))
    assert validate(p,dict(valid(p),uncertainty="Chưa biết nhạc cụ có đáp ứng lực đánh hay không."))


@pytest.mark.parametrize("field",["explanation","hypothesis","exercise","self_check","follow_up","uncertainty"])
@pytest.mark.parametrize("phrase",["lệch pha","sai pha","độ lệch về pha","ngược pha","phase shift"])
def test_note_onset_does_not_measure_phase(field:str,phrase:str):
    from coach.teacher15 import ScopeViolation
    p=replace(packet(),intent="MIDI",basis="midi")
    line=f"Có thể đầu nốt bị {phrase} so với tiếng đếm"+("?" if field=="follow_up" else ".")
    with pytest.raises(ScopeViolation) as fault:
        validate(p,dict(valid(p),**{field:line}))
    assert (fault.value.field,fault.value.category)==(field,"midi_audio")


def test_g4_compares_versions_within_the_same_bar():
    from coach.teacher15 import payload
    p=replace(packet(),intent="MIDI",basis="midi")
    correct="Ô đầu gần lưới hơn, ô sau xa lưới hơn khi so B với A."
    assert validate(p,dict(valid(p),explanation=correct)).explanation==correct
    assert validate(p,dict(valid(p),hypothesis="Có thể đầu nốt lệch phách để tạo độ nhún."))
    prompt=instruction(p)
    assert "B với A trong cùng ô" in prompt and "pha âm thanh" in prompt
    desc=payload(p)["generationConfig"]["responseJsonSchema"]["properties"]
    assert "sớm hay muộn" in desc["self_check"]["description"]
    assert "từng ô" in desc["explanation"]["description"]


def test_velocity_listening_check_targets_accents_not_thickness():
    from coach.teacher15 import payload
    p=replace(packet(),intent="FL Studio",steps=("force kick +1 selection","force hi-hat -1 selection"))
    desc=payload(p)["generationConfig"]["responseJsonSchema"]["properties"]
    assert "điểm nhấn" in desc["self_check"]["description"]
    assert "kick" in instruction(p) and "hi-hat" in instruction(p)
    assert "chưa biết" in desc["uncertainty"]["description"].lower()
    assert "nhạc cụ" in desc["uncertainty"]["description"]
    assert "lực đánh" in desc["uncertainty"]["description"]
    assert "bắt đầu bằng chưa biết" in instruction(p).lower()
    assert validate(p,dict(valid(p),uncertainty="Chưa biết nhạc cụ có phản ứng với lực đánh hay không."))
    for unsafe in ("Chưa biết bạn có tăng lực đánh không.","Chưa biết phải chỉnh plugin hay không."):
        with pytest.raises(ValueError,match="claim"):
            validate(p,dict(valid(p),uncertainty=unsafe))
    assert validate(p,dict(valid(p),self_check="Hãy gõ theo điểm nhấn khi nghe cả nhịp."))
    for line in ("Hãy nghe tiếng nào đầy hơn khi phát cùng nhau.",
                 "Hãy so xem tiếng nào nghe dày hơn khi nghe chung."):
        with pytest.raises(ValueError,match="scope"):
            validate(p,dict(valid(p),self_check=line))
