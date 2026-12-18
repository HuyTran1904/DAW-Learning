"""Local ABX player handoff and opt-in practice history."""
from hashlib import sha256
from pathlib import Path
import sqlite3

import streamlit as st
import streamlit.components.v1 as components

from .abx_history import MAX_BYTES, TOPICS, Entry, Session, guidance, history, parse, remove, save
from .audio import Report
from .reference_windows import METRICS

PAGE = "Lịch sử ABX"
MODES = {"1": "Cân loudness", "0": "Mức gốc", "": "Chưa rõ"}
ORIGINS = {"player": "Trình phát", "csv": "CSV"}
_player = components.declare_component("abx_player", path=str(Path(__file__).parent/"assets"/"abx_bridge"))


def _open_history() -> None:
    st.session_state["page"] = "Luyện tai"
    st.session_state["ear_topic"] = PAGE


def player_key(a: Report, b: Report, start: float, end: float, metric: str, matched: bool,
               cue: tuple[float, float, float, float, float]) -> str:
    # FLOAT WAV headers carry a changing PEAK timestamp. Identify the decoded excerpts instead.
    digest = sha256(repr((metric, matched, cue)).encode())
    for report in (a, b):
        frames = report.samples[round(start*report.rate):round(end*report.rate)]
        digest.update(repr((report.rate, frames.shape)).encode())
        digest.update(frames.tobytes())
    return "abx-"+digest.hexdigest()


def player(path: Path, key: str, html: str, metric: str, matched: bool,
           cue: tuple[float, float, float, float, float]) -> None:
    report = _player(player=html, identity=key, key=key, default=None)
    if isinstance(report, str) and len(report) <= MAX_BYTES:
        try:
            raw = report.encode()
            session = parse(raw)
            if (session.metric != metric or session.matched != str(int(matched))
                    or session.cue != cue):
                raise ValueError("Phiên không khớp mốc và chế độ nghe hiện tại.")
            if st.session_state.get("abx_receipt") != session.token:
                inserted = save(path, raw, "player")
                st.session_state["abx_receipt"] = session.token
                st.success(f"{'Đã lưu' if inserted else 'Đã có'} phiên ABX · {session.score}/8 lượt đúng.")
        except ValueError as exc:
            st.error(str(exc))
        except sqlite3.Error:
            st.error("Chưa lưu được. Tải CSV rồi nhập lại trong Luyện tai.")
    st.button("Mở lịch sử ABX", on_click=_open_history)


def _label(session: Session) -> str:
    return METRICS[session.metric][0] if session.metric else "CSV cũ"


def _row(entry: Entry) -> dict[str, str | float | int]:
    s = entry.session
    return {"Lưu lúc (GMT+7)": entry.saved.strftime("%d/%m/%Y %H:%M:%S"),
            "Nguồn": ORIGINS[entry.origin], "Chỉ số": _label(s), "Mức nghe": MODES[s.matched],
            "Đúng / 8": s.score, "A (s)": s.cue[0], "B (s)": s.cue[1], "Dài (s)": s.cue[2]}


def _answers(s: Session) -> None:
    st.caption(f"Gain nghe A {s.cue[3]:+.2f} dB · B {s.cue[4]:+.2f} dB. "
               f"Đã chọn A {sum(guess=='A' for _,guess in s.answers)} lần trong 8 lượt.")
    st.dataframe([{"Lượt": i, "X": x, "Đã chọn": guess, "Kết quả": "Đúng" if x == guess else "Sai"}
                  for i, (x, guess) in enumerate(s.answers, 1)], hide_index=True)


def _open_topic(topic: str) -> None:
    st.session_state["ear_topic"] = topic


def _reference() -> None:
    st.session_state["page"] = "So sánh tham chiếu"


def library(path: Path) -> None:
    st.subheader(PAGE)
    st.caption("Thư viện lưu mốc, gain, đáp án và lựa chọn. Không lưu âm thanh hay tên tệp. "
               "Ngày lưu theo giờ Việt Nam có thể khác ngày thực hành.")
    st.button("Mở So sánh tham chiếu", on_click=_reference)
    with st.expander("Nhập CSV kết quả ABX"):
        uploaded = st.file_uploader("Chọn abx.csv có 8 lượt", type=["csv"], key="abx-upload")
        if uploaded is not None:
            try:
                if uploaded.size > MAX_BYTES:
                    raise ValueError("CSV ABX vượt 8 KiB.")
                raw = uploaded.getvalue()
                session = parse(raw)
                st.write(f"{_label(session)} · {MODES[session.matched]} · đúng {session.score}/8")
                if not session.metric:
                    st.caption("CSV cũ thiếu mã phiên. Hai tệp trùng mốc, gain và câu trả lời được tính một lần.")
                _answers(session)
                if st.button("Nhập phiên vào thư viện"):
                    if save(path, raw):
                        st.success("Đã nhập phiên ABX.")
                    else:
                        st.info("Phiên đã có trong thư viện.")
            except ValueError as exc:
                st.error(str(exc))
    try:
        records = history(path)
    except ValueError:
        st.error("Không đọc được lịch sử ABX. Kiểm tra bản sao thư viện.")
        return
    if not records:
        st.info("Chưa có phiên. Chọn Tìm và nghe mốc khác biệt ở So sánh tham chiếu, bật ABX và lưu sau 8 lượt.")
        return
    left, right = st.columns(2)
    with left:
        metric = st.selectbox("Lọc theo chỉ số", ["Tất cả", *dict.fromkeys(_label(r.session) for r in records)])
    with right:
        mode = st.selectbox("Lọc theo mức nghe", ["Tất cả", *dict.fromkeys(MODES[r.session.matched] for r in records)])
    group = [r for r in records if metric in ("Tất cả", _label(r.session))
             and mode in ("Tất cả", MODES[r.session.matched])]
    if not group:
        st.info("Không có phiên khớp hai bộ lọc.")
        return
    st.write(guidance(group))
    st.caption("Đoán ngẫu nhiên trung bình đúng 4/8. Chỉ số dùng để chọn đoạn, chưa chứng minh bạn nghe ra "
               "riêng yếu tố đó. Cặp âm thanh và độ khó có thể khác nhau. Điểm ABX không xác nhận thành thạo.")
    st.dataframe([_row(e) for e in group], hide_index=True)
    def label(i: int) -> str:
        entry = group[i]
        return f"{i+1} · {entry.saved:%d/%m/%Y %H:%M:%S} · {_label(entry.session)} · {entry.session.score}/8"
    selected = group[st.selectbox("Xem từng lượt", range(len(group)), format_func=label)]
    s = selected.session
    _answers(s)
    if s.metric:
        st.caption(METRICS[s.metric][3])
        topic = TOPICS[s.metric]
        st.button(f"Luyện thêm · {topic}", on_click=_open_topic, args=(topic,))
    st.download_button("Tải lại CSV phiên này", s.export().encode(), "abx.csv", mime="text/csv")
    with st.expander("Quản lý phiên đã chọn"):
        confirm = st.checkbox("Tôi muốn xóa phiên này khỏi thư viện", key="forget-"+s.token)
        if st.button("Xóa phiên đã chọn", key="delete-"+s.token, disabled=not confirm):
            remove(path, selected)
            st.rerun()
