from pathlib import Path
import pandas as pd
from .studio_ui import CHART_STYLE
import math
import streamlit as st
from .ui.components import render_item_card, render_page_header
import streamlit.components.v1 as components

from .audio import BAND_LIMITS, Report, analyze, supports_mp3
from .reference import matching_gains, preview, spectrum_pair
from .reference_passage_ui import comparison_cues, select_passages
from .time_views import spectrogram, waveform
from .acoustics import stereo
from .ab_player import loop_html


def time_views(reports: list[Report], gains: tuple[float, float]) -> None:
    duration = max(len(report.samples) / report.rate for report in reports)
    upper = min(20000, *(report.rate / 2 for report in reports))
    peak = max(0.001, *(r.peak * 10**(g / 20) for r, g in zip(reports, gains)))
    with render_item_card("reference-time-hint"):
        st.subheader("Dạng sóng và phổ theo thời gian")
        st.caption("Trục thời gian tính từ đầu vùng đo. Khoảng trống sau bản ngắn hơn là phần không có dữ liệu.")
    for column, name, report, gain in zip(st.columns(2), ("A", "B"), reports, gains):
        with column, render_item_card(f"reference-time-{name}"):
            for is_frequency in (False, True):
                data = spectrogram(report, gain, duration, upper) if is_frequency else waveform(report, gain, duration)
                encoding = {
                    "x": {"field": "start", "type": "quantitative", "title": "Thời gian (s)", "scale": {"domain": [0, duration]}},
                    "x2": {"field": "end"},
                    "y": {"field": "low", "type": "quantitative", "title": "Hz" if is_frequency else "FS",
                          "scale": {"domain": [0, upper] if is_frequency else [-peak, peak]}},
                    "y2": {"field": "high"},
                }
                if is_frequency:
                    encoding["color"] = {"field": "level", "type": "quantitative", "title": "dBFS²/Hz",
                                         "scale": {"domain": [-110, 0], "clamp": True, "scheme": "inferno"}}
                title = "Spectrogram" if is_frequency else "Waveform"
                st.vega_lite_chart(pd.DataFrame(data), {**CHART_STYLE,"title": f"{name} · {title}", "mark": "rect",
                                   "height": 165, "encoding": encoding}, use_container_width=True)
    with render_item_card("reference-time-method"):
        st.caption("Waveform bao phủ mẫu nhỏ nhất và lớn nhất ở mọi kênh. Màu phổ biểu diễn mật độ công suất trung bình trong từng ô; chi tiết ngắn có thể bị làm mờ.")


def reference_page(path: Path | None = None) -> None:
    render_page_header("So sánh tham chiếu", "Chọn hai đoạn cùng vai trò, ví dụ điệp khúc với điệp khúc. Bạn có thể đặt mốc riêng cho mỗi tệp.", "STUDIO & PHÂN TÍCH", "studio")
    formats = ["wav", "flac", "mp3"] if supports_mp3() else ["wav", "flac"]
    a_file = st.file_uploader("A · Bản của bạn", type=formats)
    b_file = st.file_uploader("B · Bản tham chiếu", type=formats)
    if a_file is None or b_file is None:
        return
    reports = []
    for label, upload in (("A", a_file), ("B", b_file)):
        try:
            reports.append(analyze(upload.getvalue()))
        except ValueError as exc:
            st.error(f"Bản {label}: {exc}")
            return
    selected = select_passages(reports[0], reports[1])
    if selected is None:
        return
    a, b, starts = selected
    trimmed = a is not reports[0] or b is not reports[1]
    reports = [a, b]
    gains = matching_gains(a, b)
    match = st.checkbox("Cân loudness khi nghe", value=gains is not None, disabled=gains is None)
    if gains is None:
        st.info("Giữ mức gốc vì ít nhất một đoạn chưa đo được integrated LUFS.")
    matched = match and gains is not None
    playback = gains if matched else (0.0, 0.0)
    for column, label, report, upload, gain in zip(st.columns(2), ("A", "B"), reports, (a_file, b_file), playback):
        with column, render_item_card(f"reference-audio-{label}"):
            loudness = "N/A" if report.lufs is None else f"{report.lufs:.1f} LUFS"
            st.markdown(f"**{label}** · {loudness} gốc · gain nghe {gain:+.1f} dB")
            st.audio(preview(report, gain) if matched or trimmed else upload.getvalue(),
                     format="audio/wav" if matched or trimmed else report.mime_type)
    show_cues = st.checkbox("Tìm và nghe mốc khác biệt")
    if show_cues:
        with render_item_card("reference-cues", "Đối chiếu theo thời gian"):
            comparison_cues(a, b, starts, playback, path=path, matched=matched)
    time_views(reports, playback)
    frequencies, left, right = spectrum_pair(a, b, playback)
    with render_item_card("reference-spectrum"):
        st.subheader("Phổ tần tại mức đang nghe")
        st.line_chart(pd.DataFrame({"A": left, "B": right}, index=frequencies),
                      color=["#2DD4BF","#AF9AF4"], x_label="Hz", y_label="PSD (dBFS²/Hz)")
        rows = []
        for band, first in a.bands.items():
            second = b.bands[band]
            upper_hz = BAND_LIMITS[band][1]
            comparable = upper_hz <= min(a.rate, b.rate)/2 and first is not None and second is not None
            rows.append({"Dải": band, "A (%)": first, "B (%)": second,
                         "A − B (điểm %)": first - second if comparable else None})
        st.dataframe(rows, hide_index=True)
        st.caption("Chênh lệch chỉ tính cho dải đo được đầy đủ ở cả hai bản. Chọn một dải khác biệt, nghe lại cùng câu nhạc rồi quyết định có cần chỉnh EQ.")
    with st.expander("Stereo và độ động"):
        st.dataframe([{"Bản": name, "Crest factor (dB)": 20*math.log10(r.peak/r.rms) if r.rms else None,
                       **stereo(r)} for name, r in zip(("A","B"), reports)], hide_index=True)
    if not show_cues and st.checkbox("Nghe A/B đồng bộ theo mốc giây"):
        with render_item_card("reference-ab", "Nghe A/B tại cùng mốc"):
            latest = min((len(r.samples)-1)/r.rate for r in reports)
            start = st.number_input("Bắt đầu đoạn lặp (giây)", 0., latest, 0.) if latest else 0.
            components.html(loop_html(a,b,start,playback), height=65)
            st.caption(f"Hai bản dùng chung đồng hồ phát, lặp tối đa 8 giây. Mốc gốc A {starts[0]+start:.3f} s · B {starts[1]+start:.3f} s.")
