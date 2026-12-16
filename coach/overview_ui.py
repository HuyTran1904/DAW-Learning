from datetime import datetime
from pathlib import Path

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header, render_task_card

from .curriculum import BY_ID
from .course import mappings, deadlines
from .history import latest_project_metrics, practice_patterns
from .planner import load_plan, practice_blocks
from .portfolio import catalog
from .priorities import prioritize
from .progress import load_progress
from .weekly import LOCAL_ZONE, record_day, week


def go(page: str) -> None:
    st.session_state["page"] = page


def dashboard(path: Path) -> None:
    render_page_header("Tổng quan luyện tập", "Xem lịch hôm nay và dự án cần chỉnh sửa.", "LỘ TRÌNH HỌC TẬP", "learn")
    today = datetime.now(LOCAL_ZONE).date()
    days = week(path, today)
    current = days[today.weekday()]
    _, goal = load_plan(path, today)
    if goal:
        render_item_card("weekly-goal", "Mục tiêu tuần", goal)
    progress = load_progress(path)
    takes = latest_project_metrics(path)
    tasks = prioritize(progress, takes, deadlines(mappings(path)), study_day=today)
    a, b, c = st.columns(3)
    a.metric("Checklist hoàn tất", f"{sum(p.steps == 3 for p in progress.values())}/{len(BY_ID)}")
    b.metric("Bản xuất đã lưu tuần này", sum(len(d.exports) for d in days))
    c.metric("Production hôm nay", f"{current.budget.production} phút" if current.budget else "Chưa lên lịch")
    st.subheader("Buổi học hôm nay")
    durations = dict((task.skill, minutes) for task, minutes in practice_blocks(current.budget, tasks)) if current.budget else {}
    scheduled = [task for task in tasks if not current.budget or task.skill in durations]
    for column, task in card_grid(scheduled):
        skill = BY_ID[task.skill]
        with column, render_task_card(f"today-{skill.id}", skill.title, task.action, task.reason, skill.level,
                                      minutes=durations.get(skill.id)):
            pass
    with render_item_card("day-links"):
        if not tasks:
            st.write("Bạn đã hoàn tất các checklist hiện có. Chọn một dự án để áp dụng lại kỹ năng.")
        elif current.budget and not durations:
            st.write("Hôm nay chưa dành phút nào cho Music Production.")
        st.button("Mở lịch học ngày", on_click=go, args=("Lịch học ngày",))
        st.button("Xem tổng kết tuần", on_click=go, args=("Tổng kết tuần",))
    profiles = catalog(path)
    revisions = [(name, p) for name, p in profiles.items() if p and p.status == "Cần sửa"]
    if revisions:
        st.subheader("Sản phẩm cần sửa")
        for column, (index, (name, profile)) in card_grid(list(enumerate(revisions))):
            with column, render_item_card(f"revision-{index}", name, badges=(("Cần sửa", "amber"),)):
                st.write(profile.reflection or profile.objective or profile.kind)
    if profiles:
        with render_item_card("portfolio-link"):
            st.button("Xem portfolio", on_click=go, args=("Portfolio",))
    patterns = practice_patterns(path)
    if patterns:
        with render_item_card("practice-patterns", "Dấu hiệu lặp lại trong lịch sử"):
            st.dataframe(patterns, hide_index=True)
            st.caption("Tính trên phiên bản đã lưu. Nhiều phiên bản của cùng một bài có thể cùng ghi nhận một sự kiện.")


def weekly_page(path: Path) -> None:
    render_page_header("Tổng kết tuần", "Đối chiếu thời gian thực hành với kế hoạch trong tuần.", "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    day = st.date_input("Chọn ngày trong tuần", datetime.now(LOCAL_ZONE).date())
    days = week(path, day)
    current = days[day.weekday()]
    _, goal = load_plan(path, day)
    with st.form(f"log_{day.isoformat()}"):
        st.caption(f"{days[0].day:%d/%m/%Y} – {days[-1].day:%d/%m/%Y} · {goal or 'Chưa đặt mục tiêu tuần'}")
        minutes = st.number_input("Số phút Production thực học trong ngày", 0, 1440, value=current.actual)
        note = st.text_area("Đã làm được gì?", current.note, max_chars=2000)
        if st.form_submit_button("Lưu nhật ký ngày"):
            try:
                record_day(path, day, minutes, note)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.success("Đã cập nhật nhật ký.")
                days = week(path, day)
    a, b, c = st.columns(3)
    a.metric("Đã lên lịch", f"{sum(d.budget.production for d in days if d.budget)} phút")
    actuals = [d.actual for d in days if d.actual is not None]
    b.metric("Thực học đã ghi", f"{sum(actuals)} phút" if actuals else "Chưa ghi")
    c.metric("Bản xuất đã lưu", sum(len(d.exports) for d in days))
    with render_item_card("week-log", "Nhật ký trong tuần"):
        st.dataframe([{"Ngày": d.day, "Production dự kiến (phút)": d.budget.production if d.budget else None,
                       "Thực học (phút)": d.actual, "Phiên bản": ", ".join(f"{p} · {v}" for p, v in d.exports),
                       "Nhật ký": d.note} for d in days], hide_index=True)
        st.caption("Số phút thực học do bạn nhập. Các bản xuất được xếp theo thời điểm lưu ở múi giờ Việt Nam.")
