from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st

from .curriculum import BY_ID
from .course import mappings, deadlines
from .history import latest_project_metrics
from .planner import Budget, load_plan, practice_blocks, save_plan
from .priorities import prioritize
from .progress import load_progress


def planner_page(path: Path) -> None:
    st.title("Lịch học ngày")
    day = st.date_input("Ngày học", datetime.now(timezone(timedelta(hours=7))).date())
    budget, goal = load_plan(path, day)
    with st.form(f"budget_{day.isoformat()}"):
        st.caption("Nhập số phút thực sự rảnh sau khi dành thời gian nghỉ ngơi. Phần còn lại sau IT, piano và luyện thanh dành cho Music Production.")
        total = st.number_input("Quỹ học trong ngày (phút)", 0, 1440, budget.total)
        cols = st.columns(3)
        it = cols[0].number_input("IT (phút)", 0, 1440, budget.it)
        piano = cols[1].number_input("Piano (phút)", 0, 1440, budget.piano)
        vocal = cols[2].number_input("Luyện thanh (phút)", 0, 1440, budget.vocal)
        objective = st.text_input("Mục tiêu tuần", goal, max_chars=500)
        if st.form_submit_button("Lưu lịch"):
            proposed = Budget(total, it, piano, vocal)
            try:
                save_plan(path, day, proposed, objective)
            except ValueError as exc:
                st.error(str(exc))
                return
            budget = proposed
            st.success("Đã lưu quỹ thời gian và mục tiêu tuần.")
    st.subheader(f"Music Production · {budget.production} phút")
    tasks = prioritize(load_progress(path), latest_project_metrics(path), deadlines(mappings(path)), study_day=day)
    blocks = practice_blocks(budget, tasks)
    if not budget.production:
        st.write("Ngày này đã dành hết thời gian cho các phần khác.")
    elif not tasks:
        st.write("Các checklist đã hoàn tất. Bạn có thể dùng thời gian này cho dự án tự chọn.")
    for task, minutes in blocks:
        st.write(f"**{minutes} phút · {BY_ID[task.skill].title}**")
        st.write(task.action)
        st.caption(task.reason)
    if budget.piano and blocks:
        st.caption("Gợi ý nối hai buổi: thu một câu ngắn ở cuối phần piano rồi dùng chính bản thu đó cho bài Production.")
    free = budget.production - sum(minutes for _, minutes in blocks)
    if free and blocks:
        st.caption(f"Còn {free} phút tự chọn hoặc nghỉ.")
