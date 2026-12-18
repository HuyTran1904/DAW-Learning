"""Shared presentation for DAW Learning Studio."""
from html import escape
from pathlib import Path
import sqlite3

import streamlit as st
from .studio_search import Target, local_targets, search

ASSETS = Path(__file__).with_name("assets")
CHART_STYLE = {"background":"transparent","config":{"axis":{"gridColor":"rgba(255,255,255,0.06)",
               "labelFont":"JetBrains Mono, monospace","labelColor":"#94A3B8"},
               "view":{"stroke":None}}}
GROUPS = {
    "Studio & phân tích": ["Audio Analyzer","Phân tích stem","So sánh tham chiếu","Gia sư sản xuất nhạc"],
    "Lộ trình học tập": ["Buổi học đầu tiên","Khảo sát kiến thức","Luyện tai","Tổng quan","Lịch học ngày","Giáo trình của tôi","Bài tập và tiến độ","Cây kỹ năng"],
    "Sản xuất & đánh giá": ["Chấm bài sản xuất","Duyệt nhận xét","Tổng kết tuần","Tổng kết tháng","Lịch sử dự án","Portfolio"],
    "Hệ thống": ["Dữ liệu và quyền riêng tư"],
}


def studio_style() -> None:
    st.html("<style>"+(ASSETS/"studio.css").read_text(encoding="utf-8")+"</style>")


def open_target(item: Target) -> None:
    st.session_state["page"] = item.page
    st.session_state["studio_query"] = ""
    if item.page == "Cây kỹ năng" and item.key:
        st.session_state["selected_skill"] = item.key
    elif item.page == "Chấm bài sản xuất" and item.key:
        st.session_state["grading_skill"] = item.key
    elif item.category == "Portfolio":
        st.session_state["portfolio_create"] = False
        st.session_state["portfolio_project"] = item.key
    elif item.category == "Dự án":
        st.session_state["studio_recent"] = (item.key, item.detail)
    elif item.category == "Lượt chấm":
        st.session_state["studio_recent"] = (item.key, None)
        st.session_state["studio_take"] = item.detail


def navigation(path: Path) -> str:
    with st.sidebar:
        st.html('<div class="studio-brand"><b aria-hidden="true">≋</b><span>DAW Learning</span></div>')
        pages = [p for group in GROUPS.values() for p in group]
        query = st.text_input("Tìm trong Studio", key="studio_query", max_chars=120,
                              placeholder="Trang, kỹ năng, dự án…", help="Gõ có dấu hoặc không dấu rồi nhấn Enter.")
        if query.strip():
            try:
                hits = search(query, pages, local_targets(path))
            except sqlite3.Error:
                st.warning("Chưa đọc được giáo trình và dự án trên máy.")
                hits = search(query, pages)
            if hits:
                choice = st.selectbox("Kết quả tìm kiếm", hits, format_func=Target.label)
                st.button("Mở kết quả", on_click=open_target, args=(choice,))
                if len(hits) == 12:
                    st.caption("Hiện tối đa 12 mục. Gõ thêm từ để thu hẹp.")
            else:
                st.caption("Chưa có kết quả. Thử một phần tên bài hoặc dự án.")
        return st.radio("Không gian luyện tập", pages, key="page")


def tags(values: list[str]) -> str:
    return '<div class="format-tags">'+''.join('<span>'+escape(v)+'</span>' for v in values)+'</div>'


def card(icon: str, title: str, copy: str, units: str) -> str:
    return (f'<article class="studio-card"><div><b aria-hidden="true">{escape(icon)}</b>'
            f'<small>{escape(units)}</small></div><h3>{escape(title)}</h3><p>{escape(copy)}</p></article>')
