"""Optional practice panel used only for scored four-beat lessons."""
from hashlib import sha256

import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .keyboard_practice import Comparison, compare, preview
from .keyboard_touch import touch_csv, touch_example, touch_preview, touches
from .lesson_audio import SCORES, TOUCH_LESSONS, touch_parameters
from .midi_reference import KeyEvent, PedalEvent, midi_performances


def names(notes: tuple[int, ...]) -> str:
    pitch = ("C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B")
    return " · ".join(f"{pitch[n%12]}{n//12-1} ({n})" for n in notes) or "—"


def practice_panel(kind: str) -> None:
    if not st.checkbox("Đối chiếu MIDI theo từng phách", key="keys-open-"+kind):
        return
    part = st.radio("Mẫu muốn chơi", ("A", "B"), horizontal=True, key="keys-part-"+kind)
    bar = SCORES[kind][int(part == "B")]
    st.caption("Quy ước C4 là MIDI 60. Nếu DAW hiển thị tên quãng tám khác, đối chiếu bằng số MIDI.")
    st.table([{"Phách": i, "Nốt cần chơi": names(notes) if notes else "Nghỉ"}
              for i, notes in enumerate(bar, 1)])
    st.caption("Thu riêng một ô nhịp trên một kênh, giữ tempo đều và xuất MIDI trước khi chỉnh lưới. "
               "Bạn cũng có thể nạp tệp A/B mẫu để thử cách đọc bảng.")
    if kind in TOUCH_LESSONS:
        params = [touch_parameters(kind, int(part == "B"), i) for i in range(4)]
        st.caption(f"Mẫu {part} ở 120 BPM · Velocity {', '.join(str(v) for v, _, _ in params)} · "
                   f"Giữ {params[0][1]/.96:.0f} ms · Ngân thêm {params[0][2]/.96:.0f} ms. "
                   "Dùng tệp MIDI khớp WAV phía trên và mở phần chi tiết sau khi nạp.")
    else:
        st.download_button("Tải MIDI thử velocity và pedal", touch_example(bar),
                           f"{kind}-{part}-pedal.mid", "audio/midi", on_click="ignore")
        st.caption("Tệp thử pedal chỉ có ô nhịp đang chọn. Dùng 120 BPM và mốc 0 giây. "
                   "Mỗi nốt giữ 250 ms rồi ngân thêm 125 ms theo CC64.")
    upload = st.file_uploader("Bản chơi MIDI · tối đa 512 KiB", type=["mid", "midi"], key="keys-file-"+kind)
    if upload is None:
        return
    data = upload.getvalue()
    key = f"keys-{kind}-{sha256(data).hexdigest()}"
    try:
        voices = midi_performances(data)
        voice = st.selectbox("Bè MIDI cần đối chiếu", list(voices), format_func=lambda v: v.label(),
                             key=key+"-voice")
        bpm = st.number_input("Tempo bản chơi (BPM)", 40., 240., 120., step=1., key=key+"-tempo")
        full = part == "B" and st.checkbox("Dùng mốc B trong tệp mẫu A/B (2,25 s)", key=key+"-full")
        origin = 2.25 if full else st.number_input("Mốc phách một trong tệp (giây)", min_value=0.,
                                                  step=.01, format="%.3f", key=key+"-origin")
        events = voices[voice]
        result = compare(bar, [e for e in events if isinstance(e, KeyEvent)], bpm, origin)
    except ValueError as exc:
        st.warning(str(exc))
        return
    st.write(f"Khớp nốt ở {result.matched}/4 phách, tính cả phách nghỉ.")
    st.dataframe([{"Phách": b.number, "Mốc (s)": round(b.time, 4), "Nốt đã chơi": names(b.played),
                   "Lệch (ms)": " · ".join(f"{ms:+.1f}" for ms in b.offsets_ms) or "—",
                   "Thiếu": names(b.missing), "Thừa": names(b.extra)} for b in result.beats],
                 hide_index=True)
    st.caption(f"Mỗi đầu nốt được ghép với phách gần nhất trong phạm vi nửa phách mỗi bên. "
               f"Có {result.outside} đầu nốt ngoài vùng. Số dương là muộn, số âm là sớm, theo thứ tự nốt. "
               "Khớp nốt chỉ xét cao độ, kể cả nốt lặp, chưa đánh giá độ đều, độ dài, lực hay cách dùng ngón.")
    if st.checkbox("Xem độ dài nốt, velocity và pedal", key=key+"-touch"):
        touch_panel(events, result, key, kind, part)
        return
    st.write("Đổi qua lại ở phách cần kiểm tra. Trong Piano roll, sửa một đầu nốt rồi xuất lại để so.")
    try:
        clips = preview(result)
    except ValueError as exc:
        st.info(str(exc))
    else:
        with st.container(key="keys-comparison"):
            html(wav_loop_html(*clips, labels=("Mẫu", "Bản chơi")), height=95)
        st.caption("Hai đoạn dùng cùng âm tổng hợp và độ dài nốt. Mẫu giữ thời điểm vào theo lưới, "
                   "bản chơi giữ thời điểm vào MIDI. Kết quả chỉ hiện trong phiên này.")


def touch_panel(events: list[KeyEvent | PedalEvent], result: Comparison, key: str, kind: str, part: str) -> None:
    rows = touches(events, result)
    st.caption("Velocity là giá trị MIDI khi nhấn phím. Thời gian giữ tính tới lúc nhả phím. "
               "Cột ngân thêm ước tính từ lúc nhả phím tới lúc nhả pedal CC64 trên cùng track và kênh.")
    st.dataframe([{"Phách": r.beat, "Nốt": names((r.note,)), "Vào (s)": round(r.start, 4),
                   "Velocity": r.velocity, "Giữ (ms)": r.hold_ms, "Ngân thêm (ms)": r.sustain_ms,
                   "Ghi chú": r.issue} for r in rows], hide_index=True)
    st.caption("Ô trống là chưa đủ dữ liệu. CC64 từ 64 trở lên được tính là đạp pedal. "
               "Nhạc cụ có thể xử lý pedal, độ ngân và velocity khác nhau. MIDI không đo lực ngón tay.")
    st.download_button("Tải bảng nốt MIDI CSV", touch_csv(rows), "not-piano.csv", "text/csv",
                       key=key+"-csv", on_click="ignore")
    mode = st.radio("Chi tiết muốn nghe", ("Velocity", "Pedal", "Độ dài nốt"), horizontal=True,
                    index={"piano_pedal": 1, "piano_gate": 2}.get(kind, 0), key=key+"-mode")
    pedal = mode == "Pedal"
    hold_ticks = None
    if pedal:
        st.write("Nghe lúc nhả phím rồi bật pedal ở cùng mốc. Kiểm tra khoảng nghỉ và thử nhả pedal sớm hơn trong DAW.")
    elif mode == "Độ dài nốt":
        hold_ticks = touch_parameters(kind, int(part == "B"), 0)[1] if kind in TOUCH_LESSONS else 480
        st.write(f"So thời gian giữ chuẩn {result.period*hold_ticks/480*1000:.1f} ms ở tempo đã nhập "
                 "với từng lần nhả phím. Nghe khoảng nghỉ rồi thử kéo ngắn một nốt trong Piano roll.")
    else:
        st.write("So mức cố định 80 với velocity đã ghi. Chỉnh một nốt trong Piano roll rồi xuất lại để kiểm tra.")
    try:
        clips = touch_preview(rows, result, pedal=pedal, hold_ticks=hold_ticks)
    except ValueError as exc:
        st.info(str(exc))
        return
    labels = ("Bỏ pedal", "Theo CC64") if pedal else ("Đều 80", "Theo MIDI")
    if hold_ticks is not None:
        labels = ("Độ dài mẫu", "Theo MIDI")
    with st.container(key="keys-touch"):
        html(wav_loop_html(*clips, labels=labels), height=100)
    st.caption("Âm sin dùng biên độ tỷ lệ với velocity và giữ đều tới lúc nhả. "
               "Chỉ phát các nốt trong bảng, cắt đuôi tại cuối phách bốn. "
               "Chỉ chế độ Pedal dùng CC64. Bỏ chọn phần chi tiết để nghe lại mẫu bài học.")
