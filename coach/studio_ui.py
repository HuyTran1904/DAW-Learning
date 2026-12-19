"""Shared presentation for DAW Learning Studio."""
from html import escape
from pathlib import Path
import sqlite3

import streamlit as st
from streamlit.components.v1 import html
from .studio_search import Target, local_targets, search

ASSETS = Path(__file__).with_name("assets")
CHART_STYLE = {"background":"transparent","config":{"axis":{"gridColor":"rgba(255,255,255,0.06)",
               "labelFont":"JetBrains Mono, monospace","labelColor":"#94A3B8"},
               "view":{"stroke":None}}}
GROUPS = {
    "Hôm nay": ["Phòng học", "Tổng quan", "Buổi học đầu tiên", "Lịch học ngày", "Gia sư sản xuất nhạc"],
    "Học & luyện tai": ["Cây kỹ năng", "Giáo trình của tôi", "Luyện tai", "Khảo sát kiến thức", "Bài tập và tiến độ"],
    "Phân tích & chấm bài": ["Audio Analyzer", "Chấm bài sản xuất", "Phân tích stem", "So sánh tham chiếu"],
    "Dự án": ["Lịch sử dự án", "Portfolio", "Tổng kết tuần", "Tổng kết tháng"],
    "Cài đặt": ["Dữ liệu và quyền riêng tư", "Duyệt nhận xét"],
}


def go_to(page: str) -> None:
    st.session_state["page"] = page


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
        st.html('<div class="studio-brand"><b aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></b><span>DAW Learning</span></div>')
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
        with st.expander("Chuyển nhanh ↑ ↓"):
            page = st.radio("Không gian luyện tập", pages, index=pages.index("Phòng học"), key="page")
        if not query.strip():
            for group, destinations in GROUPS.items():
                st.subheader(group, anchor=False)
                for destination in destinations:
                    if destination == "Duyệt nhận xét":
                        st.caption("Nâng cao · dành cho người duyệt")
                    st.button(destination, key="studio-page-"+destination, use_container_width=True,
                              type="primary" if destination == page else "tertiary",
                              on_click=go_to, args=(destination,))
        # Streamlit keeps the previous scroll position on a widget rerun.
        # Reset only on entering the room or a different lesson, never while editing.
        location = (page, st.session_state.get("selected_skill") if page == "Cây kỹ năng" else None)
        previous = st.session_state.get("last-location")
        if previous and location != previous and page in ("Phòng học", "Cây kỹ năng"):
            html(f"""<!-- {pages.index(page)} -->
                <script>
                try {{
                  const main = window.parent.document.querySelector('[data-testid="stMain"]');
                  main?.scrollTo({{top:0,behavior:'instant'}});
                }} catch {{ /* The page is still usable inside a restricted iframe. */ }}
                </script>""", height=0, tab_index=-1)
        st.session_state["last-location"] = location
        return page


def tags(values: list[str]) -> str:
    return '<div class="format-tags">'+''.join('<span>'+escape(v)+'</span>' for v in values)+'</div>'


def card(icon: str, title: str, copy: str, units: str) -> str:
    return (f'<article class="studio-card"><div><b aria-hidden="true">{escape(icon)}</b>'
            f'<small>{escape(units)}</small></div><h3>{escape(title)}</h3><p>{escape(copy)}</p></article>')
