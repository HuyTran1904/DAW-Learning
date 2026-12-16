from pathlib import Path

import streamlit as st
from .ui.components import render_item_card, render_page_header

from .assessments import review_summary
from .curriculum import SKILLS
from .progress import LessonProgress, load_progress


def practice_page(path: Path) -> None:
    render_page_header("Bài tập và tiến độ kỹ năng", "Xem checklist và bằng chứng thực hành của từng kỹ năng.", "LỘ TRÌNH HỌC TẬP", "learn")
    entries = load_progress(path)
    evidence = review_summary(path)
    stage = st.selectbox("Lọc bài", ["Tất cả","Có thể luyện","Đã có bản đánh giá","Đã xác nhận thành thạo"])
    ready = {s.id for s in SKILLS if all(entries.get(p,LessonProgress()).steps == 3 for p in s.prerequisites)}
    rows = []
    for skill in SKILLS:
        total, independent, confirmed = evidence.get(skill.id,(0,0,False))
        if stage == "Có thể luyện" and skill.id not in ready:
            continue
        if stage == "Đã có bản đánh giá" and not total:
            continue
        if stage == "Đã xác nhận thành thạo" and not confirmed:
            continue
        rows.append({"Kỹ năng":skill.title, "Mức":skill.level, "Checklist":f"{entries.get(skill.id,LessonProgress()).steps}/3",
                     "Bản đánh giá":total, "Bản tự thực hiện":independent, "Đã xác nhận":confirmed})
    if not rows:
        st.info("Chưa có bài phù hợp bộ lọc này.")
        return
    with render_item_card("practice-progress", "Tiến độ theo kỹ năng"):
        st.dataframe(rows, hide_index=True)
    titles = {s.title:s for s in SKILLS}
    with render_item_card("practice-lesson"):
        selected = st.selectbox("Bài muốn luyện", [r["Kỹ năng"] for r in rows])
        skill = titles[selected]
        st.write(skill.assignment)
        st.caption(skill.assessment)

        def open_lesson() -> None:
            st.session_state["selected_skill"] = skill.id
            st.session_state["page"] = "Cây kỹ năng"

        st.button("Mở bài và ghi minh chứng", on_click=open_lesson)
