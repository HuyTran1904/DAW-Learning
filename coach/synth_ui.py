"""Sound design and layering panel for the production curriculum."""
from dataclasses import asdict

import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .synth_lab import (LAYER_MODES, PRESETS, RATE, SHAPES, Patch, Session, demo, isolate, measure, package,
                        read_midi, render, restore, settings)


def _apply(a: Patch, b: Patch) -> None:
    st.session_state["synth-ref"] = a
    for key, value in asdict(b).items():
        st.session_state["synth-"+key] = value


def _editor(a: Patch) -> Patch:
    preset = st.selectbox("Âm sắc mẫu cho B", tuple(PRESETS), key="synth-preset")
    left, right = st.columns(2)
    left.button("Nạp mẫu vào B", on_click=_apply, args=(a, PRESETS[preset]))
    right.button("Trả B về A", on_click=_apply, args=(a, a))
    source = st.file_uploader("Mở lại hai âm sắc từ synth.json", type=["json"], key="synth-load")
    if source:
        try:
            saved = restore(source.getvalue())
        except ValueError as exc:
            st.warning(str(exc))
        else:
            st.button("Khôi phục âm sắc A/B", on_click=_apply, args=saved)
    st.write("**Chỉnh âm sắc B**")
    left, right = st.columns(2)
    wave = left.selectbox("Dạng sóng chính", SHAPES, key="synth-wave")
    cutoff = right.slider("Lọc thông thấp (Hz)", 100, 12000, key="synth-cutoff")
    attack = left.slider("Attack · lên đỉnh (ms)", 2, 800, key="synth-attack")
    decay = right.slider("Decay · giảm sau đỉnh (ms)", 5, 1000, key="synth-decay")
    sustain = left.slider("Sustain · mức giữ (%)", 0, 100, key="synth-sustain")
    release = right.slider("Release · sau nhả (ms)", 5, 1500, key="synth-release")
    layer = st.radio("Lớp bổ sung", LAYER_MODES, horizontal=True, key="synth-layer")
    left, right = st.columns(2)
    off = layer == "Tắt"
    shape = left.selectbox("Dạng sóng lớp thêm", SHAPES, disabled=off, key="synth-shape")
    octave = right.selectbox("Quãng tám so với lớp chính", (-1, 0, 1), disabled=off, key="synth-octave")
    cents = left.slider("Lệch cao độ (cent)", -25, 25, disabled=off, key="synth-cents")
    level = right.slider("Mức lớp thêm (dB)", -30, 0, disabled=off, key="synth-level")
    b = Patch(wave, cutoff, attack, decay, sustain, release, layer, shape, octave, cents, level)
    st.button("Dùng B làm mốc A", on_click=_apply, args=(b, b))
    return b


def _comparison(session: Session) -> None:
    parts = {"Bản phối": "Mix", "Lớp chính": "Main", "Lớp bổ sung": "Layer"}
    part = parts[st.radio("Phần muốn nghe", tuple(parts), horizontal=True, key="synth-part")]
    if part == "Layer":
        st.caption("Bên tắt lớp hoặc không có nốt mới sau mốc chia sẽ im lặng khi solo.")
    with st.container(key="synth-loop"):
        html(wav_loop_html(*session.pair(part), labels=("A gốc", "B chỉnh")), height=105)
    rows = []
    for name, tracks in zip("AB", session.tracks):
        for label, x in zip(parts, (tracks.sum(axis=0), *tracks)):
            m = measure(x)
            rows.append({"Bản": name, "Phần": label, "RMS": round(m.rms, 5), "Đỉnh": round(m.peak, 5),
                         "Từ 2 kHz (%)": round(m.high_percent, 3) if m.high_percent is not None else None,
                         "Bắt đầu (ms)": m.first_ms, "Kết thúc (ms)": m.last_ms})
    st.dataframe(rows, hide_index=True)
    st.caption("Mốc đầu và cuối tính tại 1% đỉnh riêng từng hàng. Tỷ lệ năng lượng từ 2 kHz tính trên cả câu. "
               "Âm sáng hơn chưa chắc hợp bản phối. Giữ nguyên nốt, hạ tần số lọc rồi so lại lớp chính và cả hai lớp.")
    st.download_button("Tải âm sắc JSON", settings(*session.patches), "synth.json", "application/json",
                       on_click="ignore")
    if st.checkbox("Chuẩn bị gói synth cho DAW", key="synth-export"):
        try:
            content = package(session)
        except ModuleNotFoundError:
            st.info("Cần thư viện mido để xuất MIDI mẫu.")
        else:
            st.download_button("Tải hai bản và các lớp WAV", content, "Synth-AB.zip", "application/zip",
                               on_click="ignore")
            st.caption("Mỗi bản có Mix, Main và Layer ở 44,1 kHz, mono 24-bit. Cộng Main và Layer ở cùng gain "
                       "rồi so với Mix. Gói có MIDI khi dùng câu mẫu. Giữ riêng MIDI đã nạp để mở lại.")


def _inspect(session: Session) -> None:
    if not st.checkbox("Tách một nốt và xem đường bao", key="synth-isolate"):
        return

    def label(i: int) -> str:
        n = session.notes[i]
        return f"{i+1}. MIDI {n.pitch} · {n.start:.3f} s · giữ {(n.stop-n.start)*1000:.1f} ms"

    index = st.selectbox("Nốt muốn tách", range(len(session.notes)), format_func=label, key="synth-note")
    hold = None
    if st.checkbox("Thử đổi thời gian giữ phím", key="synth-try-hold"):
        hold = st.slider("Giữ thử (ms)", 2, 4000, 1000, key="synth-hold")
    item = isolate(session, index, hold)
    hz = 440*2**((item.note.pitch-69)/12)
    st.write(f"MIDI {item.note.pitch} · {hz:.2f} Hz · velocity {item.note.velocity} · "
             f"nhả ở {item.held_frames*1000/RATE:.2f} ms.")
    st.line_chart(item.trace(), x="Thời gian (ms)", y=["A", "B"], y_label="Mức đường bao (%)", height=220)
    for name, curve, extra in zip("AB", item.curves, item.extra):
        st.write(f"**{name}** · Đỉnh {curve.max()*100:.1f}% · lúc nhả {curve[item.held_frames]*100:.1f}% · "
                 f"{'có' if extra else 'không có'} lớp bổ sung.")
    st.caption("Đồ thị mô tả đường bao trước bộ lọc và velocity. Khi hai đường trùng, chỉ thấy một nét. "
               "Thử giữ 1000 ms rồi quay về thời lượng gốc để nghe xem nốt ngắn có kịp lên đỉnh không.")
    with st.container(key="synth-note-loop"):
        html(wav_loop_html(*item.clips, labels=("Nốt A", "Nốt B")), height=100)
    st.caption("Hai nốt dùng cùng gain, giữ điều kiện thêm lớp theo vị trí gốc. "
               "Thay đổi thời lượng ở đây chỉ tác động tới hai WAV riêng.")
    for name, clip in zip("AB", item.clips):
        st.download_button(f"Tải WAV nốt {name} · giữ {item.held_frames*1000/RATE:.2f} ms",
                           clip, f"Synth-{name}-{item.note.pitch}.wav",
                           "audio/wav", on_click="ignore")


def synth_panel() -> None:
    if not st.checkbox("Mở bàn synth và phối lớp", key="synth-open"):
        return
    st.caption("A là mốc nghe, B là âm đang chỉnh. Thử tăng riêng Attack lên 330 ms rồi so bass ngắn và "
               "hợp âm giữ hai phách. Cả hai lớp dùng chung đường bao âm lượng và bộ lọc.")
    upload = st.file_uploader("Chơi MIDI riêng (tùy chọn)", type=["mid", "midi"], key="synth-midi")
    notes = demo()
    if upload is None:
        st.write("Câu mẫu 120 BPM · bass và hợp âm lặp lại từ giây 4.")
    else:
        try:
            notes = read_midi(upload.getvalue())
        except (ValueError, ModuleNotFoundError) as exc:
            st.warning(str(exc) if isinstance(exc, ValueError) else "Cần thư viện mido để đọc MIDI.")
            return
    st.caption("MIDI tối đa 512 KiB, 16 giây, 128 nốt từ 24 đến 96. Giữ tempo và velocity. "
               "Bỏ kênh trống 10, pedal và pitch bend. Xử lý trên máy, không tự ghi tiến độ.")
    if "synth-wave" not in st.session_state:
        _apply(Patch(), PRESETS["Thêm lớp ở nửa sau"])
    a = st.session_state["synth-ref"]
    b = _editor(a)
    with st.expander("Đối chiếu thông số A và B"):
        st.dataframe([{"Bản": name, "Sóng": p.wave, "Lọc (Hz)": p.cutoff,
                       "A / D / S / R": f"{p.attack} / {p.decay} / {p.sustain}% / {p.release}",
                       "Lớp": p.layer, "Sóng phụ": p.shape, "Quãng tám": p.octave,
                       "Cent": p.cents, "dB": p.level} for name, p in zip("AB", (a, b))], hide_index=True)
    balance = st.checkbox("Cân RMS hai bản phối", value=True, key="synth-balance")
    session = render(notes, a, b, balance)
    st.write(f"{len(notes)} nốt · mốc nửa câu {session.midpoint:.3f} s.")
    st.caption("Chế độ Nửa sau thêm lớp cho nốt bắt đầu từ mốc này. Khi cân RMS, gain của cả hai lớp "
               "trong mỗi bản thay đổi cùng nhau. Tắt cân RMS để so trực tiếp mức âm.")
    _comparison(session)
    _inspect(session)
