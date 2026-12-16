from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd
import streamlit as st

from coach.audio import analyze, Report, supports_mp3
from coach.feedback import level_check, loudness_note
from coach.history_ui import history_page, save_form
from coach.curriculum_ui import curriculum_page
from coach.reference_ui import reference_page
from coach.stems_ui import stems_page
from coach.planner_ui import planner_page
from coach.tutor_ui import tutor_panel
from coach.lab_ui import laboratory
from coach.course_ui import course_page
from coach.settings_ui import settings_page
from coach.practice_ui import practice_page
from coach.preferences import model_name
from coach.portfolio_ui import portfolio_page
from coach.overview_ui import dashboard, weekly_page
from coach.grading_ui import grading_page
from coach.grading_review_ui import review_page
from coach.studio_ui import navigation, studio_style
from coach.analyzer_ui import analyzer_header, analyzer_empty
from coach.ui.components import render_item_card


def db(value: float) -> str:
    return f"{20 * np.log10(value):.2f} dBFS" if value else "−∞ dBFS"


def display(report: Report, model: str) -> None:
    x = report.samples
    with render_item_card("analyzer-metrics"):
        st.caption(f"{report.subtype} · {report.rate:,} Hz · {x.shape[1]} kênh · {len(x)/report.rate:.3f} s")
        st.subheader("Số đo")
        for column, label, value in zip(st.columns(4), ["Sample peak", "RMS", "Loudness tích hợp", "Mẫu chạm ngưỡng"],
                                         [db(report.peak), db(report.rms), "Chưa đo được" if report.lufs is None else f"{report.lufs:.1f} LUFS", report.rail_hits]):
            column.metric(label, value)
        st.caption("Peak là biên độ mẫu lớn nhất. RMS là mức hiệu dụng trên mọi mẫu và kênh. "
                   "Cả hai lấy toàn thang (FS) làm mốc. Loudness tích hợp dùng BS.1770-4 có gating.")
    with render_item_card("analyzer-listen"):
        st.subheader("Gợi ý cần nghe lại")
        check = level_check(report)
        st.markdown(f"**{check.title}**")
        st.write(f"**Bằng chứng.** {check.evidence}")
        st.write(f"**Giới hạn.** {check.limitation}")
        st.write(f"**Kiểm tra trong FL Studio.** {check.action}")
    with st.expander("Đọc số đo loudness"):
        st.write(loudness_note(report))
    step = max(1, int(np.ceil(len(x) / 1200)))
    starts = np.arange(0, len(x), step)
    envelope = {}
    for channel in range(x.shape[1]):
        signal = x[:, channel]
        envelope[f"CH{channel+1} min"] = np.minimum.reduceat(signal, starts)
        envelope[f"CH{channel+1} max"] = np.maximum.reduceat(signal, starts)
    with render_item_card("analyzer-waveform", "Waveform"):
        st.line_chart(pd.DataFrame(envelope, index=starts/report.rate), x_label="Thời gian (s)", y_label="FS")
    with render_item_card("analyzer-spectrum"):
        st.subheader("Ước lượng phổ tần số")
        st.line_chart(pd.DataFrame({"PSD": 10*np.log10(np.maximum(report.power, 1e-16))}, index=report.frequencies),
                      x_label="Hz", y_label="dBFS²/Hz")
        st.caption("Welch · cửa sổ Hann · trung bình công suất các kênh · sàn hiển thị −160 dB.")
        st.table(pd.DataFrame({"Dải tần": report.bands.keys(), "Năng lượng (%)": report.bands.values()}))
        st.caption("Tỷ lệ tính trên toàn phổ. Các dải kết thúc ở Nyquist nếu sample rate thấp. "
                   "Nếu một dải nổi bật, thử solo rồi mute từng track trong FL Studio để tìm nguồn. "
                   "Tỷ lệ năng lượng không xác định dải nào cần chỉnh EQ.")
    tutor_panel(report, model)


st.set_page_config(page_title="DAW Learning Studio", layout="wide")
studio_style()
history_path = Path(__file__).resolve().with_name("practice.sqlite3")
pages = {"Chấm bài sản xuất": grading_page, "Duyệt nhận xét": review_page,
         "Tổng quan": dashboard, "Portfolio": portfolio_page, "Tổng kết tuần": weekly_page,
         "Giáo trình của tôi": course_page, "Bài tập và tiến độ": practice_page,
         "Dữ liệu và quyền riêng tư": settings_page}
page = navigation()
if page in pages:
    try:
        pages[page](history_path)
    except sqlite3.Error:
        st.error("Không thể truy cập dữ liệu luyện tập trong practice.sqlite3.")
    st.stop()
if page == "Lịch học ngày":
    try:
        planner_page(history_path)
    except sqlite3.Error:
        st.error("Không thể truy cập lịch học trong practice.sqlite3.")
    st.stop()
if page == "Phân tích stem":
    stems_page()
    st.stop()
if page == "So sánh tham chiếu":
    reference_page()
    st.stop()
if page == "Cây kỹ năng":
    curriculum_page(history_path)
    st.stop()
if page == "Lịch sử dự án":
    try:
        history_page(history_path)
    except sqlite3.Error:
        st.error("Không thể truy cập lịch sử. Hãy kiểm tra quyền truy cập tệp practice.sqlite3.")
    st.stop()
formats = ["wav", "flac", "mp3"] if supports_mp3() else ["wav", "flac"]
analyzer_header(formats)
with st.container(key="analyzer-drop"):
    upload = st.file_uploader(f"Chọn bản thu {' / '.join(formats).upper()} mono hoặc stereo", type=formats)
if upload is None:
    analyzer_empty(history_path)
if upload is not None:
    try:
        report = analyze(upload.getvalue())
    except ValueError as exc:
        st.error(str(exc))
    else:
        st.audio(upload.getvalue(), format=report.mime_type)
        try:
            model = model_name(history_path)
        except sqlite3.Error:
            model = ""
        display(report, model)
        laboratory(report)
        save_form(history_path, report)
