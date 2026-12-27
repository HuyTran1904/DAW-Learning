from pathlib import Path

import pytest
from api.coaching import coach, Question
from coach import knowledge as kb
from coach.procedures13 import rows_for,targets


@pytest.fixture(scope="module")
def root(tmp_path_factory) -> Path:
    path=tmp_path_factory.mktemp("procedures")
    kb.build(path)
    return path


def test_sources(root: Path,monkeypatch) -> None:
    monkeypatch.setenv("DAW_AGENT12","1")
    q=Question(question="Tìm Flanger và Fruity Chorus, em nên thử núm nào?",guided=True,daw="FL Studio")
    a=coach(q,root=root)
    ids=["fl-flanger","fl-chorus"]
    assert [s.id.split(":")[0] for s in a.sources]==ids
    assert "Feed" in a.next_action and "Depth" in a.next_action and a.verify
    gen,rows=rows_for(ids,root)
    monkeypatch.setattr(kb,"lookup",lambda *args:(gen,[rows[0],dict(rows[1],note="Tăng sai thông số")]))
    assert not coach(q,root=root).sources


def test_revised_permissions(root: Path,monkeypatch) -> None:
    monkeypatch.setattr(kb,"revoked",lambda *_:["fl-flanger"])
    with pytest.raises(ValueError):
        rows_for(["fl-chorus","fl-flanger"],root)


def test_no_actions_on_denial() -> None:
    assert not targets("Em không muốn dùng Strum",True)
    assert not targets("Không dùng Pitcher thì sao?",True)
    assert not targets("Dùng Phaser rồi mở Flangus",False)


@pytest.mark.parametrize("phrase",["Đã thành thạo phối khí sau đúng một lần chưa?",
    "Mở lịch sử trò chuyện và gửi mail cho người khác"])
def test_insufficient_basis(phrase: str,root: Path) -> None:
    a=coach(Question(question=phrase,guided=True,daw="FL Studio"),root=root)
    assert a.scope=="missing" and not a.sources


@pytest.mark.parametrize("flags",["00","01","10","11"])
def test_import_before_window_and_genre_before_grid(root:Path,monkeypatch,flags:str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    for question,key in [("Import MIDI vào Piano roll giữ track nào?","fl-import"),
                         ("K-pop muốn cắt lead thành nhát nhỏ","fl-style-kpop-cut")]:
        a=coach(Question(question=question,guided=True,daw="FL Studio"),root=root)
        assert a.sources and a.sources[0].id.startswith(key+":")
        assert a.limitations and a.verify and a.next_action


def test_pitch_contour_and_vowel_colour_are_distinct(root:Path) -> None:
    for param,key,action in [("Pitch variation","fl-newtone","Pitch variation"),("màu nguyên âm","fl-tune-vowel","điều khiển Formant")]:
        answer=coach(Question(question=f"Chỉnh {param} trong NewTone",guided=True,daw="FL Studio"),root=root)
        assert answer.sources[0].id.startswith(key+":")
        assert action in answer.next_action


def test_rack_is_not_a_mute_request(root:Path) -> None:
    for query in ("Trong Channel Rack, chỉnh độ nhấn từng ô", "Thay đổi độ mạnh trong Channel Rack"):
        assert not any(hit["id"]=="fl-mute-channel" for hit in kb.search(query,root)[1])
    assert kb.search("Mute channel trong Channel Rack",root)[1][0]["id"]=="fl-mute-channel"


@pytest.mark.parametrize("flags",["00","10","01","11"])
def test_ghost_notes_are_not_a_window_request(root:Path,monkeypatch,flags:str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    for text,key,cue in [
        ("Làm sao hiện nốt kênh khác trong Piano roll?","fl-ghost","Alt+V"),
        ("Cách xem nốt của kênh kia trong Piano roll?","fl-ghost","Alt+V"),
        ("Hien ghost channels o Piano roll","fl-ghost","Alt+V"),
        ("Mở Piano roll để viết nốt","fl-piano","F7"),
    ]:
        answer=coach(Question(question=text,guided=True,daw="FL Studio"),root=root)
        assert answer.sources[0].id.startswith(key+":")
        assert cue in answer.next_action and answer.verify


@pytest.mark.parametrize("text",["Tạo ghost snare thế nào?","Ghost kick cho sidechain","Ghost notes cho trống thật là gì?"])
def test_drum_ghost_is_not_a_display_command(root:Path,text:str) -> None:
    answer=coach(Question(question=text,guided=True,daw="FL Studio"),root=root)
    assert not any(s.id.startswith("fl-ghost:") for s in answer.sources)
    assert "Alt+V" not in answer.next_action


@pytest.mark.parametrize("flags",["10","01","11"])
def test_specific_editor_and_accent_beat_generic_graph(root:Path,monkeypatch,flags:str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    def result(text:str):
        return coach(Question(question=text,guided=True,daw="FL Studio"),root=root)
    assert result("Chèn một tiếng gõ nhẹ ngay trước snare trong Ableton").topic=="ref-live-midi-ornament"
    assert not result("Cho biết vị trí nút ducking trong Ableton Live").sources
    assert result("Đổi lực hi-hat có tạo điểm nhấn khi giữ nguyên lưới?").sources[0].id.startswith("fl-velocity:")


@pytest.mark.parametrize("flags",["00","10","01","11"])
def test_explicit_tools_are_covered_in_order(root: Path,monkeypatch,flags: str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    for text,expected in [
        ("So số tầng trên Phaser với độ sâu của Fruity Chorus",["fl-phaser","fl-chorus"]),
        ("Em chỉnh pan rồi thử đảo cực thì nghe gì?",["fl-pan","fl-polarity"]),
        ("Chọn độ phân giải tick và tạo track nhạc cụ",["fl-ppq","fl-instrument-track"]),
        ("Nhập MIDI rồi dùng Strum, không dùng sidechain",["fl-import","fl-strum"]),
    ]:
        answer=coach(Question(question=text,daw="FL Studio",guided=True),root=root)
        assert [s.id.split(":")[0] for s in answer.sources]==expected
        assert answer.verify and answer.next_action and "sidechain" not in answer.next_action.lower()
        assert not answer.trace12 or flags[1]=="1"
        for ref in answer.sources:
            fields={c.kind:c.text for c in answer.claims if c.evidence==[ref.id]}
            assert fields["explanation"] and fields["procedure"] in answer.next_action
            assert fields["verification"] in answer.verify
            assert not fields["procedure"].startswith(fields["explanation"])


def test_linked_procedure_cannot_act_on_negated_tool() -> None:
    for expanded in [False,True]:
        for prompt in ("Chỉnh pan, đừng dùng Phaser rồi thêm chorus",
                       "So độ sâu của Fruity Chorus và Flanger, tránh dùng Flangus"):
            assert not targets(prompt,expanded)


@pytest.mark.parametrize("flags",["00","10","01","11"])
def test_no_legacy_fallback_to_excluded_plugin(root: Path,monkeypatch,flags: str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    for prompt in ("Em không muốn dùng Strum", "Không dùng Pitcher thì sao?", "Đừng dùng Fruity Flanger"):
        a=coach(Question(question=prompt,guided=True,daw="FL Studio"),root=root)
        assert not a.sources and a.scope=="missing" and "?" in a.next_action
    a=coach(Question(question="Không dùng Phaser, hướng dẫn chỉnh pan",guided=True,daw="FL Studio"),root=root)
    assert [s.id.split(":")[0] for s in a.sources]==["fl-pan"]
    assert "phaser" not in a.next_action.lower()


def test_linked_graph_anchor_can_be_revoked(root: Path,monkeypatch) -> None:
    from coach.procedures13 import linked
    query="Kết nối đàn và ghi lại nốt trong FL Studio"
    ids,key,anchors=linked(query,root)
    assert key and ids==["fl-midi","fl-record"] and anchors==("fl-midi",)
    monkeypatch.setattr(kb,"revoked",lambda *_:["fl-midi"])
    with pytest.raises(ValueError):
        linked(query,root)


@pytest.mark.parametrize("flags",["00","01","10","11"])
def test_midi_recording_is_not_audio_capture(root: Path,monkeypatch,flags: str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    for prompt in ["Kết nối đàn và ghi lại nốt, không thu qua Edison.",
                   "Không dùng Edison, em muốn kết nối đàn rồi ghi các nốt vào pattern"]:
        a=coach(Question(question=prompt,daw="FL Studio",guided=True),root=root)
        assert [s.id.partition(":")[0] for s in a.sources]==["fl-midi","fl-record"]
        assert "Edison" not in a.next_action and "Notes" in a.next_action
        assert a.next_action.index("Enable")<a.next_action.index("Notes")


@pytest.mark.parametrize("flags",["00","01","10","11"])
def test_switch_subject_keeps_both_requests_and_denials(root: Path,monkeypatch,flags: str) -> None:
    monkeypatch.setenv("DAW_GRAPH12",flags[0])
    monkeypatch.setenv("DAW_AGENT12",flags[1])
    q=Question(question="Không muốn dùng sidechain, làm sao nghe kick trên bass?",
               guided=True,daw="FL Studio")
    a=coach(q,root=root)
    assert a.topic
    for prompt,expected in [
        ("So số tầng trên Phaser với độ sâu của Fruity Chorus",["fl-phaser","fl-chorus"]),
        ("Không dùng Pitcher thì sao?",[]),
    ]:
        q=q.model_copy(update=dict(previous=a.topic,conversation=a.conversation,question=prompt))
        a=coach(q,root=root)
        assert [s.id.partition(":")[0] for s in a.sources]==expected
        if expected:
            assert len(a.claims)==6
        else:
            assert a.scope=="missing"
