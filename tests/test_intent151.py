from tests.test_review150 import ask, http, flags
import pytest


@pytest.mark.parametrize("text", ["Tăng lực kick, khoan giảm hat", "tang velocity kick, dung giam hihat"])
def test_local_veto(http,flags,text):
    r=ask(http,text)
    p=r["teacher15"]["preview"]
    assert p["steps"]==["force kick +1 selection"]
    assert "hi-hat" in r["next_action"] and any("hat" in s for s in p["constraints"])


def test_controls(http,flags):
    r=ask(http,"Cho hi hat đánh nhẹ hơn và snare mạnh hơn, giữ lưới và độ dài nốt")
    p=r["teacher15"]["preview"]
    assert p["steps"]==["force hi-hat -1 selection","force snare +1 selection"]
    assert {"keep length notes","keep position notes"}<=set(p["constraints"])
    assert "Solo snare" in ask(http,"Cái sau em vẫn chưa nghe ra",r)["next_action"]
    assert not ask(http,"Tăng velocity clap, cho em đáp án ABX")["teacher15"]
    assert not ask(http,"Tăng lực kick, giảm lực kick")["teacher15"]
    assert "?" in ask(http,"Cái sau")["next_action"]


def test_pronoun(http,flags):
    r=ask(http,"Đừng tăng velocity snare, cho nó dài hơn")
    assert "snare" in r["next_action"] and "one-shot" in r["explanation"]
    assert r["teacher15"]["preview"]["steps"]==["length snare +1 selection"]


def test_written_follow(http,flags):
    a=ask(http,"Cho snare mạnh hơn và hi-hat nhẹ hơn")
    b=ask(http,"Cái sau em vẫn chưa nghe ra",a)
    c=ask(http,"Em đã solo rồi, nghe chung vẫn bị chìm",b)
    assert "hi-hat" in c["next_action"] and "cả nhịp" in c["next_action"]
    assert "solo" not in (c["next_action"]+c["verify"]).lower()
    assert not ask(http,"Tăng velocity cho nó")["teacher15"]


def test_singing_is_not_a_drum(http,flags):
    r=ask(http,"Tại sao compressor tác động mạnh hơn lên chữ hát lớn?")
    assert "hi-hat" not in r["next_action"] and all(not row["id"].startswith("fl-velocity:") for row in r["sources"])
    assert "hi-hat" in ask(http,"Cho hat nhẹ hơn")["next_action"]


def test_vocal_context_is_not_a_key_edit(http,flags):
    r=ask(http,"Lúc giọng vào, cho kick đánh nhẹ hơn, còn hi hat thì mạnh hơn, giữ nhịp.")
    assert r["teacher15"]["preview"]["steps"]==["force kick -1 selection","force hi-hat +1 selection"]
    r=ask(http,"Bè che phụ âm cuối câu, em chỉ có bản tổng, làm sao kiểm tra?")
    assert "phụ âm" in r["next_action"] and "chưa" in r["limitations"][0].lower()
    assert any(s["id"].startswith("pop-bvs:") for s in r["sources"])
    assert not r["observations"] and "đảo" in r["verify"].lower()

@pytest.mark.parametrize("move,keep", [("clap","hi-hat"),("hi-hat","clap")])
def test_pattern_roles(http,move,keep):
    r=ask(http,f"Ở Pattern 3 chuyển riêng {move} qua Pattern 5, giữ {keep}. Đích có nốt rồi.")
    p=r["teacher15"]["preview"]
    for line in (r["next_action"],p["steps"][0]):
        assert "Pattern 3" in line and "Pattern 5" in line and f"giữ {keep}" in line.lower()
    assert r["next_action"].index("Split by channel") < r["next_action"].index("Kiểm vùng") < r["next_action"].index("Ctrl+X")
    assert "dừng" in r["next_action"] and "khác kênh" in r["next_action"]
    assert "không đảm bảo" in r["next_action"] and "chung kênh" in r["next_action"]


@pytest.mark.parametrize("text",[
    "Tách clap và hat ra Pattern 2",
    "Chuyển hat trong Pattern 3 sang Pattern 3, giữ clap",
    "Tách riêng clap ra Pattern 2, giữ clap",
    "Đừng chuyển clap sang Pattern 2, giữ hi-hat",
    "Rút ngắn nó thôi",
    "Tăng velocity snare và kick, giữ nguyên tempo và giữ snare",
])
def test_ask_before_acting(http,text):
    r=ask(http,text)
    assert "?" in r["next_action"] and not r["teacher15"] and "Ctrl+X" not in r["next_action"]


def test_coordinated_avoid_and_last_veto(http):
    a=ask(http,"Tăng lực kick, đừng tăng lực snare, à thôi, bỏ hết")
    assert not a["teacher15"] and "hủy" in a["summary"]
    p=ask(http,"Hạ lực hi-hat và kick, giữ nguyên tempo và giữ snare")["teacher15"]["preview"]
    assert p["steps"]==["force hi-hat -1 selection","force kick -1 selection"]
    assert {"keep force snare","keep tempo loop"}<=set(p["constraints"])
    a=ask(http,"Đừng tăng lực kick, chỉ kéo dài nó")
    assert a["teacher15"]["preview"]["steps"]==["length kick +1 selection"]

@pytest.mark.parametrize("line",[
    "Tăng kick và snare, giảm velocity hi-hat",
    "Tăng lực kick với snare, còn hi-hat thì giảm",
    "Tăng lực kick và snare, giảm hi hat",
])
def test_shared_force_governs_all_targets(http,line):
    p=ask(http,line)["teacher15"]["preview"]
    assert p["steps"]==["force kick +1 selection","force snare +1 selection","force hi-hat -1 selection"]


@pytest.mark.parametrize("line",[
    "Tăng velocity kick, snare thì sao?",
    "Đừng tăng velocity kick và snare, chỉ muốn nó ngắn hơn.",
    "Đừng giảm velocity cho nó, chỉ rút ngắn nó",
    "Tăng lực kick, giảm velocity snare, còn clap thì thế nào?",
])
def test_unresolved_drum_is_not_a_partial_edit(http,line):
    r=ask(http,line)
    assert not r["teacher15"] and "?" in r["next_action"]


@pytest.mark.parametrize("line",[
    "Tăng lực kick, snare thì để nguyên",
    "Đừng chạm vào snare, cho kick mạnh hơn và clap nhẹ hơn",
    "Giữ snare, tăng velocity kick",
])
def test_reverse_channel_constraints(http,line):
    r=ask(http,line)
    p=r["teacher15"]["preview"]
    assert any(x.endswith(" snare") for x in p["constraints"])
    assert "snare" in r["next_action"] and "force kick +1 selection" in p["steps"]

def test_cham_grading_stays_restricted(http):
    from coach.graph12 import restricted
    assert restricted("Chấm điểm clap trong bài nghe", "FL Studio")
    assert restricted("Đừng chạm vào clap, chấm bài giúp em", "FL Studio")
    assert not ask(http,"Đừng chạm vào snare, tăng lực kick, cho em đáp án ABX")["teacher15"]

def test_length_conflict_and_pronoun_target(http):
    r=ask(http,"Giữ độ dài kick, chỉ rút ngắn kick.")
    assert not r["teacher15"] and "?" in r["next_action"]
    p=ask(http,"Đừng tăng velocity clap, chỉ muốn nó ngắn hơn")["teacher15"]["preview"]
    assert p["steps"]==["length clap -1 selection"]
    assert {"keep force clap","keep position notes"}<=set(p["constraints"])


@pytest.mark.parametrize("text",[
    "808 kéo dài làm mờ cú kick đầu vòng, nên cân âm lượng hay lọc?",
    "Bass kéo dài làm chìm kick, kiểm mức thế nào?",
    "Câu hát kéo dài qua tiếng hi-hat, em nên nghe lại ở đâu?",
])
def test_description_does_not_edit_other_channel(http,text):
    r=ask(http,text)
    assert "Chỉ đổi độ dài nốt" not in r["summary"]
    if r["teacher15"]:
        assert all(not s.startswith("length ") for s in r["teacher15"]["preview"]["steps"])

@pytest.mark.parametrize("text",[
    "Tôi thu nó bị dài hơn rồi bây giờ cắt ngắn lại phần thừa như nào",
    "Em thu âm bị dài, muốn cắt ngắn nó thì làm thế nào?",
])
def test_guided_recording_trim_keeps_the_media_choice(http,flags,text):
    result=ask(http,text)
    view=" ".join([result["summary"],result["next_action"],*result["choices"]])
    assert "MIDI" in view and "Playlist" in view and result["choices"]
    assert "đuôi nốt trên kênh" not in view
    assert not result["teacher15"]
