from pathlib import Path
import streamlit as st
from .ui.components import csv_columns, render_item_card, render_page_header

from .course import import_course, mappings, remove_lesson
from .curriculum import SKILLS


def course_page(path: Path) -> None:
    render_page_header("Giáo trình của tôi", "Gắn từng bài trong đề cương CSV với một kỹ năng. Hạn học và tài liệu có thể để trống.", "LỘ TRÌNH HỌC TẬP", "learn")
    with st.expander("Tra mã kỹ năng"):
        st.dataframe([{"skill": s.id, "Kỹ năng": s.title} for s in SKILLS], hide_index=True)
    with st.form("syllabus"):
        csv_columns()
        source = st.text_area("Đề cương CSV", max_chars=200000,
            placeholder="lesson,skill,resource,due\nBài 1,pulse,Chương 1,2027-01-10")
        if st.form_submit_button("Nhập hoặc cập nhật bài"):
            try:
                count = import_course(path, source)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.success(f"Đã lưu {count} bài.")
    rows = mappings(path)
    if rows:
        with render_item_card("course-lessons", "Bài trong đề cương"):
            st.dataframe([dict(zip(("Bài","Kỹ năng","Tài liệu","Hạn"), r)) for r in rows], hide_index=True)
            name = st.selectbox("Bài cần gỡ khỏi đề cương", [r[0] for r in rows])
            if st.button("Gỡ bài đã chọn"):
                remove_lesson(path, name)
                st.rerun()
