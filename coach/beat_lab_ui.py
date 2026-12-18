"""Practice the groove lesson with a deterministic four-lane loop."""
import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .groove_review_ui import groove_panel
from .beat_lab import LANES, Pattern, eight_bars, kit, load_pattern, render, schedule


def reset_pattern(pattern: Pattern) -> None:
    st.session_state["beat-seed"] = pattern
    st.session_state["beat-version"] = st.session_state.get("beat-version", 0) + 1


def beat_panel() -> None:
    if not st.checkbox("Mở bộ tạo nhịp 16 bước", key="beat-open"):
        return
    st.write("**Một ô nhịp 4/4** · Mỗi nhóm bốn bước là một phách. Chọn lại số đang sáng để tắt tiếng ở bước đó.")
    st.caption("Thử một ô trước, rồi mở bài tám ô bên dưới. A giữ lưới thẳng. B giữ nguyên các nốt, dời bước chẵn theo swing rồi cộng độ trễ riêng của bass.")
    seed = st.session_state.get("beat-seed", Pattern())
    key = f"beat-{st.session_state.get('beat-version', 0)}"
    st.button("Về nhịp mẫu", on_click=reset_pattern, args=(Pattern(),))
    saved = st.file_uploader("Mở lại beat.json từ gói đã tải", type="json", key="beat-reload")
    if saved is not None:
        try:
            recovered = load_pattern(saved.getvalue())
        except ValueError as exc:
            st.warning(str(exc))
        else:
            st.button("Áp dụng nhịp đã tải", on_click=reset_pattern, args=(recovered,))
    tempo, swing, bass = st.columns(3)
    bpm = tempo.slider("Tempo (BPM)", 60, 160, seed.bpm, key=key+"-bpm")
    ratio = swing.slider("Swing (%)", 50, 65, seed.swing, key=key+"-swing")
    delay = bass.slider("Trễ bass (ms)", 0, 40, seed.bass_ms, key=key+"-lag")
    steps = []
    for i, name in enumerate(LANES):
        chosen = st.pills(name, list(range(1, 17)), selection_mode="multi", default=list(seed.steps[i]),
                          key=key+"-"+name)
        steps.append(tuple(sorted(chosen)))
    options = [0, *steps[3]]
    target = st.selectbox("Bước bass muốn dịch", options,
                          index=options.index(seed.bass_step) if seed.bass_step in options else 0,
                          format_func=lambda n: f"Bước {n}" if n else "Tất cả nốt bass",
                          key=key+"-target")
    pattern = Pattern(bpm, ratio, delay, tuple(steps), target or None)
    if not any(steps):
        st.info("Chọn ít nhất một bước để nghe.")
        return
    focus = st.radio("Bè muốn nghe", ("Cả nhóm", *LANES), horizontal=True, key=key+"-focus")
    lane = LANES.index(focus) if focus in LANES else None
    if lane is not None and not steps[lane]:
        st.info(f"{focus} đang trống. Chọn bước hoặc nghe cả nhóm.")
    session = render(pattern)
    if lane is None or steps[lane]:
        with st.container(key="beat-loop"):
            html(wav_loop_html(*session.pair(lane), labels=("A thẳng", "B đã chỉnh")), height=115)
        changes = [(a, b) for a, b in zip(schedule(pattern, False), schedule(pattern, True))
                   if (lane is None or a.lane == lane) and a.tick != b.tick]
        if changes:
            a, b = max(changes, key=lambda pair: pair[1].tick-pair[0].tick)
            st.write(f"{len(changes)} đầu nốt được dời. {LANES[a.lane]} bước {a.step} từ "
                     f"{pattern.seconds(a.tick):.3f} s đến {pattern.seconds(b.tick):.3f} s "
                     f"({1000*pattern.seconds(b.tick-a.tick):+.1f} ms).")
        else:
            st.info("Không có đầu nốt nào dịch trong phần đang nghe. Thử thêm hi-hat ở bước 2 và tăng swing.")
    st.caption("50% là chia đều từng cặp bước. Mốc trên lưới có thể khác lúc tai nghe rõ đầu âm. "
               "Đặt trễ bass về 0, so hi-hat A/B, rồi đưa swing về 50% để thử riêng bass. "
               "Bộ tạo nhịp cắt đuôi âm ở cuối ô.")
    with st.expander("Xem mốc từng tiếng và xuất cho DAW"):
        st.dataframe([{"Bè": LANES[a.lane], "Bước": a.step, "A (s)": round(pattern.seconds(a.tick), 4),
                       "B (s)": round(pattern.seconds(b.tick), 4),
                       "Dời (ms)": round(1000*pattern.seconds(b.tick-a.tick), 2)}
                      for a, b in zip(schedule(pattern, False), schedule(pattern, True))], hide_index=True)
        st.caption("Gói gồm cả bốn bè, hai mix, hai MIDI, bảng mốc và beat.json để mở lại. "
                   "Tải trước khi rời bài. Thử nghiệm này không thay đổi tiến độ học.")
        try:
            package = kit(session)
        except ModuleNotFoundError:
            st.info("Cần thư viện mido để xuất gói MIDI. Bạn vẫn có thể tải mẫu nhịp JSON.")
        else:
            st.download_button("Tải bộ nhịp A/B", package, "Groove-AB.zip", "application/zip", on_click="ignore")
        st.download_button("Tải nhịp JSON", pattern.config(), "beat.json", "application/json", on_click="ignore")
    if not st.checkbox("Thử dịch một nốt trong tám ô nhịp", key=key+"-song"):
        groove_panel(pattern, key)
        return
    if not steps[3] or not delay:
        st.info("Bật ít nhất một nốt bass và đặt độ trễ lớn hơn 0 ms.")
        return
    st.caption("Bài tám ô giữ cùng swing ở A và B. Chỉ một nốt bass ở ô đã chọn được dịch trong B. "
               "Phần nghe dưới đây phát cả nhóm, độc lập với nút nghe riêng phía trên.")
    bar = st.slider("Ô nhịp muốn sửa", 1, 8, 5, key=key+"-bar")
    step = st.selectbox("Nốt bass trong ô đã chọn", steps[3],
                        index=steps[3].index(target) if target else 0, key=key+"-song-step")
    try:
        exercise = eight_bars(pattern, bar, step)
    except ModuleNotFoundError:
        st.info("Cần thư viện mido để tạo bài tám ô có MIDI.")
        return
    st.write(f"Bass ô {exercise.bar}, bước {exercise.step} · A {exercise.before:.4f} s · "
             f"B {exercise.after:.4f} s · dịch {(exercise.after-exercise.before)*1000:+.2f} ms.")
    with st.container(key="beat-eight-bars"):
        html(wav_loop_html(*exercise.clips), height=95)
    st.caption("Đoạn lặp ngắn quanh nốt đã sửa. Khi gần cuối ô, đuôi âm có thể bị cắt. "
               "Nghe lại hai WAV đầy đủ, rồi ghi mốc và lý do chọn bản trong nhật ký thực hành.")
    st.download_button("Tải bài tám ô WAV và MIDI", exercise.package, "Groove-8.zip",
                       "application/zip", on_click="ignore")
    groove_panel(pattern, key+"-eight", (bar, step))
