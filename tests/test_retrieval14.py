"""Curriculum language, independent from FL chapter lookup."""
import pytest
from coach import course13 as course


@pytest.fixture(scope="module")
def engine():
    return course.index(course.compile_course(course.signature())[1])


@pytest.mark.parametrize("query,topic",[
    ("Nghe đôi khi vừa monitor trực tiếp vừa qua phần mềm trên máy tính","trong tai"),
    ("Đường phụ thay màu nguồn khi bật song song", "song song"),
    ("Bè đáp bị lấn, nghe không trọn đầu chữ sau nốt cuối", "đối đáp"),
    ("Giữ cao độ cùng vị trí khi đổi hợp âm, chức năng của nốt đổi thế nào?", "nốt chung"),
    ("Tìm lại cách tạo tiếng đã mất tên preset nhờ sổ ghi chép", "truy vết"),
    ("Tại sao tai nghe của ca sĩ bị tiếng đôi lúc monitor trực tiếp?", "trong tai"),
    ("Đuôi 808 dính nhau dù MIDI đã ngắt", "808 chồng"),
    ("Lấy hơi của người hát có nên giữ không?", "hơi thở"),
    ("Cách tổng kết buổi thu giúp tìm lại take", "biên bản"),
    ("Bài tập điều khiển cường độ nhấn phím", "lực đánh"),
    ("Giao cho khách một bản preview để duyệt", "nghe thử"),
])
def test_vocabulary(engine,query,topic):
    assert any(topic in engine.nodes[k]["goal"].lower() for k in engine.rank(query))


from test_review130 import http, ask


@pytest.mark.parametrize("mode",["01","11"])
def test_agent_preserves_supported_step(mode,monkeypatch,http):
    monkeypatch.setenv("DAW_GRAPH12",mode[0])
    monkeypatch.setenv("DAW_AGENT12",mode[1])
    result=ask(http,"Chỉnh pan cho guitar. Sau đó dùng plugin chưa biết tên để sửa tiếng.")
    assert [s["id"].partition(":")[0] for s in result["sources"]]==["fl-pan"]
    assert result["trace12"][-1]["covered"]==1 and result["trace12"][-1]["total"]==2
    assert result["trace12"][-1]["next"]=="ask"
    assert len(result["missing_inputs"])==1 and "?" in result["next_action"]


@pytest.mark.parametrize("mode",["01","11"])
def test_agent_resolves_two_editors(mode,monkeypatch,http):
    monkeypatch.setenv("DAW_GRAPH12",mode[0])
    monkeypatch.setenv("DAW_AGENT12",mode[1])
    result=ask(http,"Trong Delay 3 làm tối tiếng lặp bằng cutoff. Tiếp theo chỉnh độ rộng trong Reeverb 2.")
    assert [s["id"].partition(":")[0] for s in result["sources"]]==["fl-echo-filter","fl-room-width"]
    assert len(result["claims"])==6
    assert result["trace12"][-1]["covered"]==2
