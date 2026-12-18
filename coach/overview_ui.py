from datetime import datetime, timedelta
from pathlib import Path

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header

from .curriculum import BY_ID
from .daily_practice import daily_practice
from .ear_training import listening_totals
from .history import practice_patterns
from .planner import load_plan
from .planner_ui import open_review, open_task, render_learning_path, render_practice
from .month_review import MonthReview, month_review
from .first_session import load_session
from .portfolio import catalog
from .progress import load_progress
from .weekly import LOCAL_ZONE, month, record_day, week
from . import weekly_goals_ui
from .session_ui import lesson_log, quick_log


def go(page: str) -> None:
    st.session_state["page"] = page


def open_learner_report() -> None:
    st.session_state["practice_view"] = "Hồ sơ học tập"
    go("Bài tập và tiến độ")


def dashboard(path: Path) -> None:
    render_page_header("Tổng quan luyện tập", "Xem lịch hôm nay và dự án cần chỉnh sửa.", "LỘ TRÌNH HỌC TẬP", "learn")
    today = datetime.now(LOCAL_ZONE).date()
    days = week(path, today)
    current = days[today.weekday()]
    budget, goal = load_plan(path, today)
    if goal:
        render_item_card("weekly-goal", "Mục tiêu tuần", goal)
    progress = load_progress(path)
    a, b, c = st.columns(3)
    a.metric("Checklist hoàn tất", f"{sum(p.steps == 3 for p in progress.values())}/{len(BY_ID)}")
    b.metric("Bản xuất đã lưu tuần này", sum(len(d.exports) for d in days))
    c.metric("Production hôm nay", f"{current.budget.production} phút" if current.budget else "Chưa lên lịch")
    weekly_goals_ui.compact(path, today, today, "dashboard")
    st.subheader("Buổi học hôm nay")
    if current.budget is None:
        st.caption("Gợi ý theo quỹ mặc định. Mở Lịch học ngày để chỉnh và lưu thời gian của bạn.")
    plan = daily_practice(path, today, budget)
    render_practice(plan)
    with render_item_card("day-links"):
        if not budget.production:
            st.write("Hôm nay chưa dành phút nào cho Music Production.")
        elif plan.remaining and not plan.lessons and not plan.reviews and not plan.listening and not plan.ready:
            st.write("Bạn đã hoàn tất các checklist hiện có. Chọn một dự án để áp dụng lại kỹ năng.")
        st.button("Mở lịch học ngày", on_click=go, args=("Lịch học ngày",))
        st.button("Xem tổng kết tuần", on_click=go, args=("Tổng kết tuần",))
        st.button("Xem tổng kết tháng", on_click=go, args=("Tổng kết tháng",))
        st.button("Xem hồ sơ học tập", on_click=open_learner_report)
    quick_log(path, today, plan, "overview")
    render_learning_path(load_session(path).get("target", ""), progress)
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
            st.caption("Tính trên các bản có số đo tương ứng. Nhiều phiên bản có thể ghi nhận cùng một sự kiện. "
                       "Mức giảm mono 6 dB là mốc gợi ý kiểm tra. Mở Lịch sử dự án, nghe stereo và mono "
                       "ở cùng mốc rồi kiểm tra lại bằng meter trong DAW.")


def weekly_page(path: Path) -> None:
    render_page_header("Tổng kết tuần", "Đối chiếu thời gian thực hành với kế hoạch trong tuần.", "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    today = datetime.now(LOCAL_ZONE).date()
    st.session_state.setdefault("journal-date", today)
    day = st.date_input("Chọn ngày trong tuần", key="journal-date")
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
    lesson_log(path, day, days[day.weekday()].actual)
    weekly_goals_ui.editor(path, day, today)


def _open_week() -> None:
    st.session_state["plan-seven"] = True
    go("Lịch học ngày")


def _compare_months(report: MonthReview) -> None:
    st.subheader("Đối chiếu với tháng trước")
    st.dataframe([{"Từ ngày": p.start, "Đến ngày": p.end, "Ngày có nhật ký": p.logged_days,
                   "Phút đã ghi": p.minutes, "Bản xuất": p.exports}
                  for p in (report.previous, report.current)], hide_index=True)
    st.caption("Tháng đang học tính tới hôm nay và cùng ngày tháng trước nếu có. "
               "Ô phút trống nghĩa là chưa ghi nhật ký. Các tháng có thể khác số ngày.")
    for kind, title in (("quiz", "Câu hỏi bài học"), ("ear", "Luyện tai trắc nghiệm"),
                        ("performance", "Hát và gõ theo mẫu")):
        rows = [r for r in report.rows if r.kind == kind]
        if not rows:
            continue
        st.write(f"**{title}**")
        st.dataframe([{"Nội dung": BY_ID[r.skill].title if kind == "quiz" else r.topic,
                       "Mức": r.level, "Tháng trước": f"{r.previous_passed}/{r.previous_days}" if r.previous_days else "—",
                       "Tháng chọn": f"{r.passed}/{r.days}" if r.days else "—",
                       "Ngày sửa được": r.recovered, "Ngày gần nhất trong kỳ": r.last}
                      for r in rows], hide_index=True)
    if report.rows:
        st.caption("Mỗi ô ghi số ngày đạt trên số ngày đã thử. Quiz tính ngày không sai lần nào. "
                   "Luyện tai và hát/gõ tính lần đầu trong ngày ở từng mức. Ngày sửa được là ngày "
                   "chưa đạt theo cách tính này nhưng kết thúc đúng. Dấu — nghĩa là chưa có lượt. "
                   "So cùng mức và thử lại vào ngày khác trước khi kết luận.")
    pending = report.suggestions()
    if pending:
        st.write("**Ôn lại từ kết quả cuối kỳ đã chọn**")
        st.caption("Lượt cuối của các nội dung này chưa đạt trong kỳ. Có thể bạn đã ôn ở tháng sau.")
        chosen = st.selectbox("Nội dung muốn ôn", pending, format_func=lambda r:
                              BY_ID[r.skill].title if r.kind == "quiz" else f"{r.topic} · mức {r.level}")
        st.write(f"Lần cuối trong kỳ · {chosen.last:%d/%m/%Y}")
        if chosen.kind != "quiz":
            st.button("Luyện lại chủ đề", on_click=open_review, args=(chosen.topic,))
            st.caption("Mức của lượt mới phụ thuộc lịch sử luyện tập hiện tại.")
        st.button("Mở bài liên quan", on_click=open_task, args=(chosen.skill,))
    st.button("Xếp lịch ôn 7 ngày từ hôm nay", on_click=_open_week)
    st.caption("Lịch dùng hạn ôn hiện tại của tất cả chủ đề, kể cả khi bạn đang xem tháng cũ.")
    st.download_button("Tải báo cáo tháng JSON", report.download(),
                       f"Hoc-tap-{report.current.start:%Y-%m}.json", "application/json", on_click="ignore")
    st.caption("Tệp gồm số liệu tổng hợp theo ngày và chủ đề, không chứa âm thanh, tên dự án hay ghi chú.")


def monthly_page(path: Path) -> None:
    render_page_header("Tổng kết tháng", "Đối chiếu quỹ Production với nhật ký và các lần luyện tai đã lưu.",
                       "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    selected = st.date_input("Chọn ngày trong tháng", datetime.now(LOCAL_ZONE).date())
    days = month(path, selected)
    listening = listening_totals(path, days[0].day, days[-1].day + timedelta(days=1))
    budgets = [d.budget.production for d in days if d.budget is not None]
    actuals = [d.actual for d in days if d.actual is not None]
    exports = sum(len(d.exports) for d in days)
    st.subheader(f"Tháng {selected:%m/%Y}")
    report = month_review(path, selected, datetime.now(LOCAL_ZONE).date())
    if not (budgets or actuals or exports or listening or (report and any(r.days for r in report.rows))):
        st.info("Tháng này chưa có lịch đã lưu, nhật ký, bản xuất, quiz hoặc lượt luyện tai.")
        if report and (report.rows or report.previous.logged_days or report.previous.exports):
            _compare_months(report)
        weekly_goals_ui.month_panel(path, days[-1].day, datetime.now(LOCAL_ZONE).date())
        return
    a, b, c = st.columns(3)
    a.metric("Production đã lên lịch", f"{sum(budgets)} phút" if budgets else "Chưa lên lịch")
    b.metric("Thực học đã ghi", f"{sum(actuals)} phút" if actuals else "Chưa ghi")
    c.metric("Bản xuất đã lưu", exports)
    st.caption(f"Có nhật ký cho {len(actuals)} ngày. Ngày ghi 0 phút được tính là một ngày có nhật ký.")
    active = [d for d in days if d.budget is not None or d.actual is not None or d.exports]
    if active:
        st.dataframe([{"Ngày": d.day, "Dự kiến (phút)": d.budget.production if d.budget else None,
                       "Thực học (phút)": d.actual, "Nhật ký": d.note,
                       "Bản xuất": ", ".join(f"{p} · {v}" for p, v in d.exports)} for d in active],
                     hide_index=True)
    st.subheader("Lượt luyện tai trong tháng")
    if listening:
        st.table([{"Chủ đề": topic, "Đã trả lời": total, "Đúng": correct, "Sai": total-correct}
                  for topic, total, correct in listening])
        st.caption("Số lượt đúng phụ thuộc dạng câu và độ khó. Mở Luyện tai, chọn cùng chủ đề để thử lại bằng một câu mới.")
    else:
        st.caption("Chưa có lượt luyện tai trong tháng đã chọn.")
    if report:
        _compare_months(report)
    weekly_goals_ui.month_panel(path, days[-1].day, datetime.now(LOCAL_ZONE).date())
