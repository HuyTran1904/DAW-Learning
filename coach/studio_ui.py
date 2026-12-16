"""Shared presentation for DAW Learning Studio."""
from html import escape
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).with_name("assets")
CHART_STYLE = {"background":"transparent","config":{"axis":{"gridColor":"rgba(255,255,255,0.06)",
               "labelFont":"JetBrains Mono, monospace","labelColor":"#94A3B8"},
               "view":{"stroke":None}}}
GROUPS = {
    "Studio & phân tích": ["Audio Analyzer","Phân tích stem","So sánh tham chiếu"],
    "Lộ trình học tập": ["Tổng quan","Lịch học ngày","Giáo trình của tôi","Bài tập và tiến độ","Cây kỹ năng"],
    "Sản xuất & đánh giá": ["Chấm bài sản xuất","Duyệt nhận xét","Tổng kết tuần","Lịch sử dự án","Portfolio"],
    "Hệ thống": ["Dữ liệu và quyền riêng tư"],
}


def studio_style() -> None:
    st.html("<style>"+(ASSETS/"studio.css").read_text(encoding="utf-8")+"</style>")


def navigation() -> str:
    with st.sidebar:
        st.html('<div class="studio-brand"><b aria-hidden="true">≋</b><span>DAW Learning</span></div>')
        return st.radio("Không gian luyện tập",[p for pages in GROUPS.values() for p in pages],key="page")


def tags(values: list[str]) -> str:
    return '<div class="format-tags">'+''.join('<span>'+escape(v)+'</span>' for v in values)+'</div>'


def card(icon: str, title: str, copy: str, units: str) -> str:
    return (f'<article class="studio-card"><div><b aria-hidden="true">{escape(icon)}</b>'
            f'<small>{escape(units)}</small></div><h3>{escape(title)}</h3><p>{escape(copy)}</p></article>')
