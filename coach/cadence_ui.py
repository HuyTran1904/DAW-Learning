"""Interactive major cadence practice in the curriculum."""
import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .cadence_lab import KEYS, VOICES, Chord, Lesson, compare, listen, movement, package


def _notes(lesson: Lesson, chord: Chord) -> str:
    return " · ".join(lesson.note(n) for n in chord) or "—"


def _submission(lesson: Lesson) -> None:
    st.write("**Đối chiếu ba hợp âm từ Piano roll**")
    st.caption(f"Xuất MIDI ba ô 4/4 ở {lesson.bpm} BPM từ giây 0, giữ tempo và tách trống. "
               "Đánh đồng thời mỗi đầu ô trong khoảng ±150 ms. Tối đa 12 nốt mỗi ô, tệp 512 KiB.")
    choice = st.radio("Hợp âm mẫu để so", ("B", "A"), horizontal=True, key="cadence-reference")
    source = st.file_uploader("MIDI ba hợp âm", type=["mid", "midi"], key="cadence-upload")
    if source is None:
        return
    try:
        checks = compare(lesson, source.getvalue(), choice == "B")
    except ValueError as exc:
        st.warning(str(exc))
        return
    count = sum(r.actual == r.goal for r in checks)
    st.write(f"{count}/3 ô trùng số nốt MIDI với mẫu {choice}.")
    st.dataframe([{"Ô": i+1, "Mốc (s)": round(i*lesson.bar, 4), "So sánh": r.status,
                   "Mẫu": _notes(lesson, r.goal), "Bản chơi": _notes(lesson, r.actual),
                   "Thiếu so với mẫu": _notes(lesson, r.missing), "Thêm so với mẫu": _notes(lesson, r.added),
                   "Cách nhau từ nốt đầu đến cuối (ms)": r.spread_ms}
                  for i, r in enumerate(checks)], hide_index=True)
    selected = st.selectbox("Nghe lại phần nào", ("Cả vòng", "Ô 1", "Ô 2", "Ô 3"), key="cadence-part")
    rows = checks if selected == "Cả vòng" else (checks[int(selected[-1])-1],)
    pair = listen(lesson, tuple(r.goal for r in rows), tuple(r.actual for r in rows))
    with st.container(key="cadence-compare"):
        html(wav_loop_html(*pair, labels=("Mẫu", "Bản chơi")), height=100)
    st.caption("Nghe lại bằng âm tổng hợp đã căn đều đầu ô và cân RMS. Ô thiếu sẽ im lặng. "
               "Kiểm tra số MIDI và quãng tám trước khi sửa. Công cụ gộp mọi kênh, bỏ qua pedal, "
               "lực đánh và độ dài nốt. Nghe riêng hai bè dẫn trong DAW rồi xuất lại để kiểm tra. "
               "Kết quả không tự ghi vào tiến độ.")


def cadence_panel() -> None:
    if not st.checkbox("Mở phòng hòa âm ii–V–I", key="cadence-open"):
        return
    st.caption("Ba ô nhịp 4/4, mỗi ô một hợp âm. Nghe trọn vòng trước rồi tách từng bè ở hai ô cuối.")
    left, right = st.columns(2)
    key = left.selectbox("Giọng trưởng", KEYS, key="cadence-key")
    bpm = right.slider("Tempo vòng hợp âm", 60, 150, 100, key="cadence-tempo")
    mode = st.radio("Điều muốn nghe", ("Dẫn bè", "Thêm bậc chín"), horizontal=True, key="cadence-mode")
    lesson = Lesson(key, bpm, mode == "Thêm bậc chín")
    a, b = lesson.chords(False), lesson.chords(True)
    st.write(f"**A** · {' → '.join(lesson.names(False))}  \n**B** · {' → '.join(lesson.names(True))}")
    if lesson.ninths:
        st.write(f"B giữ nguyên bốn bè, thêm {_notes(lesson, tuple(c[-1] for c in b))} lần lượt ở ba ô.")
        st.caption("Hợp âm cuối là add9 vì không có bậc bảy. Tắt riêng bè Ninth trong MIDI rồi nghe lại "
                   "xem nốt thêm có che giai điệu của bạn không.")
    else:
        st.write(f"Ba bè trên đi tổng cộng {movement(a)} bán âm ở A và {movement(b)} bán âm ở B.")
        st.caption("Cộng độ dịch tuyệt đối của từng bè qua hai lần chuyển, không tính bass. "
                   "Quãng đường ngắn chưa quyết định cách xếp phù hợp với giai điệu.")
    st.write(f"Từ {lesson.bar:.3f} s tới {2*lesson.bar:.3f} s, B chuyển "
             f"{lesson.note(b[1][1])} → {lesson.note(b[2][1])} ở bè thấp và "
             f"{lesson.note(b[1][2])} → {lesson.note(b[2][2])} ở bè giữa.")
    voice = st.radio("Nghe riêng đường bè", ("Cả nhóm", *VOICES[:len(b[0])]),
                     horizontal=True, key="cadence-voice")
    if voice == VOICES[4]:
        st.info("A không có bè bậc chín nên sẽ im lặng khi nghe riêng.")
    index = None if voice == "Cả nhóm" else VOICES.index(voice)
    last = st.checkbox("Chỉ nghe V về I", key="cadence-end")
    clips = listen(lesson, a[int(last):], b[int(last):], index)
    with st.container(key="cadence-loop"):
        html(wav_loop_html(*clips), height=100)
    st.caption("A và B dùng âm tổng hợp cân RMS. Chuyển qua lại cùng mốc, rồi so với nhạc cụ trong DAW. "
               "Đánh số quãng tám theo C4 = MIDI 60.")
    st.dataframe([{"Ô": i+1, "Mốc (s)": round(i*lesson.bar, 4), "A": _notes(lesson, x),
                   "B": _notes(lesson, y), "MIDI B": " · ".join(map(str, y))}
                  for i, (x, y) in enumerate(zip(a, b))], hide_index=True)
    try:
        data = package(lesson)
    except ModuleNotFoundError:
        st.info("Cần thư viện mido để xuất và đọc MIDI.")
        return
    st.download_button("Tải vòng ii–V–I cho DAW", data, "Cadence.zip", "application/zip", on_click="ignore")
    st.caption("Gói chứa hai vòng đầy đủ, mỗi vòng có WAV và MIDI tách bè, kèm bảng nốt và hướng dẫn.")
    _submission(lesson)
