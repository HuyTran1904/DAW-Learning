from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header, render_task_card, render_tip_callout

from .curriculum import BY_ID
from .course import mappings, deadlines
from .history import latest_project_metrics
from .planner import Budget, load_plan, practice_blocks, save_plan
from .priorities import prioritize
from .progress import load_progress


def budget_summary(budget: Budget) -> None:
    allocations = (
        ("IT", budget.it, "it"),
        ("Piano", budget.piano, "piano"),
        ("Luyện thanh", budget.vocal, "vocal"),
        ("Music Production", budget.production, "production"),
    )
    segments = "".join(
        f'<span class="budget-{tone}" style="flex:{minutes}"></span>'
        for _, minutes, tone in allocations if minutes > 0
    )
    legend = "".join(
        f'<span class="budget-{tone}"><i aria-hidden="true"></i>{name} '
        f'<b class="mono">{minutes} phút</b></span>'
        for name, minutes, tone in allocations
    )
    with render_item_card("day-budget"):
        st.html(
            f'<div class="budget-total">Tổng quỹ học <span class="mono">{budget.total} phút</span></div>'
            f'<div class="budget-track" aria-hidden="true">{segments}</div>'
            f'<div class="budget-legend">{legend}</div>'
        )


def planner_page(path: Path) -> None:
    render_page_header("Lịch học ngày", "Phân bổ thời gian và chọn bài luyện cho hôm nay.", "LỘ TRÌNH HỌC TẬP", "learn")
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
    budget_summary(budget)
    st.subheader(f"Music Production · {budget.production} phút")
    tasks = prioritize(load_progress(path), latest_project_metrics(path), deadlines(mappings(path)), study_day=day)
    blocks = practice_blocks(budget, tasks)
    if not budget.production:
        render_item_card("no-production", description="Ngày này đã dành hết thời gian cho các phần khác.")
    elif not tasks:
        render_item_card("no-tasks", description="Các checklist đã hoàn tất. Bạn có thể dùng thời gian này cho dự án tự chọn.")
    for column, (task, minutes) in card_grid(blocks, 2):
        skill = BY_ID[task.skill]
        with column:
            render_task_card(task.skill, skill.title, task.action, task.reason, skill.level, minutes=minutes)
    if budget.piano and blocks:
        render_tip_callout("💡 Gợi ý liên kết buổi học",
                           "Thu một câu ngắn ở cuối phần piano rồi dùng chính bản thu đó cho bài Production.")
    free = budget.production - sum(minutes for _, minutes in blocks)
    if free and blocks:
        render_tip_callout("Thời gian còn lại", f"Còn {free} phút tự chọn hoặc nghỉ.")
