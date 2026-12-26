"""Practice choosing and checking vocal edits without modifying source files."""
import streamlit as st
from streamlit.components.v1 import html

from .ab_player import lesson_audio_uri, wav_loop_html
from .vocal_comp import Cut, Plan, Session, demo, jump, load, package, preview, quiet_point, recheck, render, restore, wav


def _apply(prefix: str, plan: Plan) -> None:
    st.session_state[prefix+"first"] = plan.first
    st.session_state[prefix+"count"] = len(plan.cuts)
    for i, cut in enumerate(plan.cuts):
        st.session_state[prefix+f"ms{i}"] = cut.ms
        st.session_state[prefix+f"fade{i}"] = cut.fade_ms


def _move(key: str, ms: int) -> None:
    st.session_state[key] = ms


def _inputs() -> Session | None:
    mode = st.radio("Nguồn hai take", ("Mẫu tổng hợp", "Tệp trên máy"), horizontal=True, key="comp-mode")
    if mode == "Mẫu tổng hợp":
        st.caption("Hai câu mô phỏng bằng dao động và nhiễu. Dùng để thử điểm nối, chưa mô phỏng cách phát âm thật.")
        a, b, bed = demo()
        with st.expander("Tải nguồn mẫu để thử trong DAW"):
            for name, data in (("Take-A", a), ("Take-B", b), ("Nen", bed)):
                st.download_button(f"Tải {name}", data, name+".wav", "audio/wav", on_click="ignore")
        return load(a, b, bed)
    st.caption("Xuất riêng từng take từ cùng vùng Playlist dài 1–15 giây, WAV hoặc FLAC, 8–96 kHz, "
               "tối đa 32 MiB mỗi tệp. Hai take cần cùng số kênh. Kiểm tra cùng điểm bắt đầu trong DAW.")
    first = st.file_uploader("Take A", type=["wav", "flac"], key="comp-a")
    second = st.file_uploader("Take B", type=["wav", "flac"], key="comp-b")
    bed_file = st.file_uploader("Nhạc nền để nghe thử (tùy chọn)", type=["wav", "flac"], key="comp-bed")
    if first is None or second is None:
        return None
    return load(first.getvalue(), second.getvalue(), bed_file.getvalue() if bed_file else None)


def _editor(session: Session, prefix: str) -> Plan:
    default = Plan("A", (Cut(session.duration_ms//4-40, 20), Cut(3*session.duration_ms//4-40, 20)))
    if prefix+"first" not in st.session_state:
        _apply(prefix, default)
    st.button("Đặt lại mốc ghép", on_click=_apply, args=(prefix, default))
    file = st.file_uploader("Mở lại comp.json", type=["json"], key="comp-reload")
    if file is not None:
        try:
            recovered = restore(session, file.getvalue())
        except ValueError as exc:
            st.warning(str(exc))
        else:
            st.button("Áp dụng mốc đã lưu", on_click=_apply, args=(prefix, recovered))
    left, right = st.columns(2)
    first = left.radio("Bắt đầu bằng take", ("A", "B"), horizontal=True, key=prefix+"first")
    count = right.number_input("Số điểm nối", 1, 4, key=prefix+"count")
    cuts = []
    for i in range(count):
        left, right = st.columns(2)
        ms_key = prefix+f"ms{i}"
        if ms_key not in st.session_state:
            previous = cuts[-1].ms if cuts else 0
            st.session_state[ms_key] = (previous+session.duration_ms)//2
        ms = left.number_input(f"Mốc {i+1} (ms)", 1, session.duration_ms-1, key=ms_key)
        fade = right.slider(f"Crossfade {i+1} (ms)", 0, 100, key=prefix+f"fade{i}")
        cuts.append(Cut(ms, fade))
    plan = Plan(first, tuple(cuts))
    plan.validate(session)
    return plan


def _listen(session: Session, plan: Plan, prefix: str) -> None:
    comp = render(session, plan)
    hard = render(session, plan, hard=True)
    rows = []
    for i, cut in enumerate(plan.cuts):
        frame = session.frame(cut.ms)
        rows.append({"Nối": f"{plan.source(i)} → {plan.source(i+1)}", "Mốc (ms)": cut.ms,
                     "Khung mẫu": frame, "Fade (ms)": cut.fade_ms,
                     "Chênh khi cắt thẳng": round(jump(hard, frame), 6),
                     "Chênh sau ghép": round(jump(comp, frame), 6)})
    st.dataframe(rows, hide_index=True)
    st.caption("Đo độ chênh biên độ tuyệt đối giữa hai mẫu sát tâm mốc, lấy kênh lớn nhất. "
               "Con số này không đủ xác nhận tiếng tách. Nghe cả hai đầu vùng chuyển.")
    index = st.radio("Điểm nối muốn nghe", range(len(plan.cuts)),
                     format_func=lambda i: f"Mốc {i+1}", horizontal=True, key=prefix+"index")
    cut = plan.cuts[index]
    best, before, after = quiet_point(session, plan, index)
    st.write(f"Vùng ±10 ms quanh {cut.ms} ms có RMS gộp hai take {before:.5f}. "
             f"Mốc nhỏ tiếng trong phạm vi ±80 ms là {best} ms, RMS {after:.5f}.")
    st.caption("Khoảng nhỏ tiếng vẫn có thể chứa phụ âm. Thử mốc mới rồi nghe lại từ trước điểm cắt.")
    if best != cut.ms and after < before:
        st.button(f"Thử chuyển tới {best} ms", on_click=_move, args=(prefix+f"ms{index}", best))
    modes = {"Cắt thẳng và ghép": ("fade", ("Cắt thẳng", "Bản ghép")),
             "Hai take gốc": ("takes", ("Take A", "Take B")),
             "Take A và ghép": ("A", ("Take A", "Bản ghép")),
             "Take B và ghép": ("B", ("Take B", "Bản ghép"))}
    mode, labels = modes[st.selectbox("Cặp nghe tại điểm nối", tuple(modes), key="comp-listen")]
    level = None
    if session.bed is not None and st.checkbox("Nghe cùng nhạc nền", key="comp-mix"):
        level = st.slider("Mức nhạc nền (dB)", -30, 0, -9, key="comp-gain")
    start, a, b = preview(session, plan, index, mode, level)
    st.write(f"Vòng lặp từ {start:.3f} s · mốc {cut.ms/1000:.3f} s · cùng gain hai bên.")
    with st.container(key="comp-loop"):
        html(wav_loop_html(a, b, labels=labels), height=105)
    st.caption("Bật và tắt nền, so nhịp thở, phụ âm và khoảng hụt tiếng. Crossfade tuyến tính có thể "
               "làm mỏng hai take lệch pha. Nghe lại bản ghép trọn câu trước khi xuất.")
    st.audio(lesson_audio_uri(wav(comp, session.rate)), format="audio/wav")
    st.caption("Bản ghép WAV 24-bit giữ tần số lấy mẫu gốc và không chứa nhạc nền. "
               "Gói ZIP có thêm CSV, comp.json và hướng dẫn. Giữ cả hai take gốc để mở lại.")
    st.download_button("Tải gói ghép vocal", package(session, plan), "Vocal-Comp.zip",
                       "application/zip", on_click="ignore")
    st.download_button("Tải mốc JSON", plan.recipe(session), "comp.json", "application/json", on_click="ignore")


def _recheck(session: Session, plan: Plan) -> None:
    st.write("**Kiểm tra bản xuất từ DAW**")
    st.caption("Xuất vocal riêng đúng vùng, giữ nguyên gain và số kênh. Tắt nền, normalize và hiệu ứng "
               "nếu muốn so đường ghép. Có thể nạp Comp.wav để kiểm tra trước.")
    upload = st.file_uploader("WAV hoặc FLAC sau khi ghép", type=["wav", "flac"], key="comp-check")
    if upload is None:
        return
    result = recheck(session, plan, upload.getvalue())
    whole = result.whole
    if whole.peak == 0:
        st.success("Tất cả mẫu âm trùng Comp.wav 24-bit ở cấu hình hiện tại.")
    else:
        st.write(f"Chênh lớn nhất {whole.peak:.8f} ở {whole.worst/result.rate:.6f} s, "
                 f"kênh {whole.channel+1} · RMS phần chênh {whole.rms:.8f}.")
    st.dataframe([{"Mốc (ms)": cut.ms, "Chênh lớn nhất": row.peak, "RMS chênh": row.rms,
                   "Khung mẫu lệch nhất": row.worst if row.peak else None}
                  for cut, row in zip(plan.cuts, result.cuts)], hide_index=True)
    st.caption("Mỗi hàng đo ±100 ms quanh mốc, giới hạn ở hai đầu tệp. "
               "So trực tiếp từng mẫu, không tự căn thời gian hay mức. Dither, đổi số bit hoặc xê dịch một mẫu "
               "đều có thể tạo chênh lệch. Số đo không cho biết bản nào nghe hay hơn.")
    points = {f"Mốc {i+1} · {cut.ms} ms": session.frame(cut.ms) for i, cut in enumerate(plan.cuts)}
    if whole.peak:
        points = {"Chênh lớn nhất toàn câu": whole.worst, **points}
    focus = st.selectbox("Đoạn đối chiếu", list(points), key="comp-check-point")
    start, a, b = result.clips(session, points[focus])
    st.caption(f"Phát từ {start:.4f} s. Đổi bên để so hơi thở và phụ âm, rồi kiểm tra lại mốc xuất trong Playlist.")
    with st.container(key="comp-check-loop"):
        html(wav_loop_html(a, b, labels=("Bản ghép", "Bản DAW")), height=105)
    st.download_button("Tải CSV đối chiếu vocal", result.csv(), "Vocal-check.csv", "text/csv", on_click="ignore")


def vocal_panel() -> None:
    if not st.checkbox("Mở bàn ghép hai take vocal", key="comp-open"):
        return
    st.caption("Mỗi mốc đổi sang take kia. Mốc tính từ đầu câu, crossfade trải đều hai phía. "
               "Đặt 0 ms để cắt thẳng. Tệp được xử lý trên máy và không tự ghi tiến độ.")
    try:
        session = _inputs()
        if session is None:
            return
        prefix = "vc-"+session.hashes[0][:12]+session.hashes[1][:12]+"-"
        st.write(f"{len(session.a)/session.rate:.3f} s · {session.rate} Hz · {session.a.shape[1]} kênh")
        plan = _editor(session, prefix)
        _listen(session, plan, prefix)
        _recheck(session, plan)
    except ValueError as exc:
        st.warning(str(exc))
