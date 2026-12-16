"""Presentation of the Analyzer landing screen."""
from pathlib import Path
import sqlite3

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header

from .history import latest_project_metrics
from .studio_ui import card, tags


def analyzer_header(formats: list[str]) -> None:
    render_page_header("Audio Analyzer", "Nghe bản xuất của bạn và kiểm tra mức âm, phổ tần cùng hình ảnh stereo.", "STUDIO & PHÂN TÍCH", "studio")
    st.html(tags([*(item.upper() for item in formats), "Tối đa 32 MiB"]))


def open_take(project: str, version: str) -> None:
    st.session_state["page"] = "Lịch sử dự án"
    st.session_state["studio_recent"] = (project, version)


def analyzer_empty(path: Path) -> None:
    items = [
        ("◒", "Mức âm & loudness", "Đọc peak, RMS và loudness tích hợp.", "dBFS · LUFS"),
        ("≋", "Phổ & cân bằng âm sắc", "Xem năng lượng phân bố qua từng dải tần.", "Hz · PSD"),
        ("◫", "Stereo imaging", "Đối chiếu kênh trái, phải và tín hiệu mono.", "L / R"),
        ("♩", "Nhịp & cao độ", "Kiểm tra attack, beat grid và giai điệu đơn âm.", "BPM · Hz"),
    ]
    st.html('<div class="cap-grid">'+''.join(card(*item) for item in items)+'</div>')
    try:
        recent = latest_project_metrics(path)[:3]
    except sqlite3.Error:
        return
    if recent:
        st.subheader("Phân tích gần đây")
        for column, (index, (project, version, _)) in card_grid(list(enumerate(recent))):
            with column, render_item_card(f"recent-take-{index}", project):
                st.button(f"{project} · {version}", key=f"recent-{project}", on_click=open_take,
                          args=(project, version), use_container_width=True)
