"""Controls for manually aligned reference clips and local comparison cues."""
import math
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from .ab_player import loop_html
from .abx_ui import player, player_key
from .audio import Report, excerpt
from .reference_windows import LIMIT, METRICS, compare_windows, ranked, window_csv


def select_passages(a: Report, b: Report) -> tuple[Report, Report, tuple[float, float]] | None:
    lengths = (len(a.samples)/a.rate, len(b.samples)/b.rate)
    if min(lengths) < .5:
        st.caption("Cần ít nhất 0,5 giây ở mỗi bản để chọn đoạn.")
        return a, b, (0., 0.)
    mode = st.radio("Phạm vi đo và nghe", ["Toàn bộ tệp", "Chọn hai đoạn cùng độ dài"], horizontal=True)
    if mode == "Toàn bộ tệp":
        return a, b, (0., 0.)
    st.caption(f"A dài {lengths[0]:.3f} s · B dài {lengths[1]:.3f} s. Đặt mốc ở cùng phách đầu của hai câu nhạc.")
    left, right, span = st.columns(3)
    with left:
        first = st.number_input("Mốc gốc A (s)", min_value=0., step=.1, format="%.3f")
    with right:
        second = st.number_input("Mốc gốc B (s)", min_value=0., step=.1, format="%.3f")
    available = min(lengths[0]-first, lengths[1]-second)
    with span:
        length = st.number_input("Độ dài chung (s)", min_value=.5, step=.5, format="%.3f",
                                 value=min(8., math.floor(min(lengths)*1000)/1000))
    if available + 1e-10 < length:
        st.warning(f"Hai bản còn chung {max(0., available):.3f} s. Giảm độ dài hoặc đưa mốc về trước.")
        return None
    st.caption(f"Đang đo A {first:.3f}–{first+length:.3f} s và B {second:.3f}–{second+length:.3f} s. "
               "Mốc 0 trên đồ thị và trình phát là đầu mỗi đoạn. Không tự căn nhịp hay đổi tốc độ.")
    return excerpt(a, first, length), excerpt(b, second, length), (first, second)


def comparison_cues(a: Report, b: Report, starts: tuple[float, float], gains: tuple[float, float],
                    *, path: Path | None = None, matched: bool = False) -> None:
    duration = min(len(r.samples)/r.rate for r in (a, b))
    if duration < .5:
        st.info("Cần ít nhất 0,5 giây ở cả hai bản để tìm mốc.")
        return
    widths = [v for v in (.5, 1., 2., 4., 8.) if v <= duration]
    left, right = st.columns(2)
    with left:
        metric = st.selectbox("Chỉ số muốn nghe", list(METRICS), format_func=lambda k: METRICS[k][0])
    with right:
        width = st.selectbox("Cửa sổ (s)", widths, index=min(2, len(widths)-1))
    windows = compare_windows(a, b, gains, width)
    choices = ranked(windows, metric)
    name, unit, delta, check = METRICS[metric]
    ceiling = min(20000, a.rate/2, b.rate/2)
    st.caption(f"{LIMIT} Tỷ lệ trầm tính trên dải 20–{ceiling:g} Hz. Side cần hai bản stereo. "
               "Bỏ qua phần đuôi dưới 0,5 s và loại mốc có bản dưới −60 dBFS RMS khỏi xếp hạng.")
    st.download_button("Tải CSV tất cả mốc đo", window_csv(windows, starts, gains, ceiling),
                       file_name="moc-tham-chieu.csv", mime="text/csv")
    if not choices:
        st.info("Chưa có mốc đủ dữ liệu. Kiểm tra số kênh, vùng im lặng hoặc chọn chỉ số khác.")
        return
    chart = pd.DataFrame([{"Giây trong đoạn": w.start, "A": getattr(w.a, metric),
                           "B": getattr(w.b, metric)} for w in windows])
    st.bar_chart(chart, x="Giây trong đoạn", y=["A", "B"], stack=False, y_label=f"{name} ({unit})",
                 color=["#2DD4BF", "#AF9AF4"], height=220)

    def label(i: int) -> str:
        w = choices[i]
        return (f"A {starts[0]+w.start:.3f} s · B {starts[1]+w.start:.3f} s"
                f" · A − B {w.difference(metric):+.2f} {delta}")

    index = st.selectbox("Mốc gốc theo độ chênh giảm dần", range(len(choices)), format_func=label)
    chosen = choices[index]
    st.markdown(f"**{name}** · A {getattr(chosen.a, metric):.2f} {unit} · "
                f"B {getattr(chosen.b, metric):.2f} {unit} · vòng lặp {chosen.end-chosen.start:.3f} s")
    st.caption(check)
    blind = st.checkbox("Luyện nghe ABX tại mốc này")
    if blind:
        st.caption("Bấm Phát rồi nghe lần lượt A, B và X, mỗi nút ít nhất nửa giây. "
                   "X được chọn ngẫu nhiên từ A hoặc B ở mỗi lượt. Chọn đáp án rồi phát lượt tiếp theo. "
                   "Lưu hoặc tải CSV sau lượt 8 trước khi đổi mốc. Chỉ lưu mốc, gain, chỉ số và kết quả.")
    linked = blind and path is not None
    html = loop_html(a, b, chosen.start, gains, chosen.end, abx_offsets=starts if blind else None,
                     abx_context=(metric, matched) if linked else None)
    if linked and path is not None:
        cue = (round(starts[0]+chosen.start, 6), round(starts[1]+chosen.start, 6),
               round(chosen.end-chosen.start, 6), gains[0], gains[1])
        key = player_key(a, b, chosen.start, chosen.end, metric, matched, cue)
        player(path, key, html, metric, matched, cue)
    else:
        components.html(html, height=280 if blind else 65, scrolling=blind)
    if blind:
        st.caption(f"Giữ nguyên gain nghe A {gains[0]:+.2f} dB và B {gains[1]:+.2f} dB. "
                   "Chênh lệch âm lượng hoặc nhạc cụ có thể giúp đoán X. Kết quả chỉ áp dụng cho cặp này. "
                   "Thử lại với hai lần xuất cùng bản phối, chỉ thay một thông số và bật cân loudness.")
