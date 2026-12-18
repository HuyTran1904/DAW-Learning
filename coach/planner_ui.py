from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header, render_task_card, render_tip_callout

from .curriculum import BY_ID
from .weekly_goals_ui import compact, preview_panel
from .session_ui import goal_actions, listening_reason, quick_log
from .daily_practice import DailyPractice, daily_practice
from .learning_path import learning_path
from .review_calendar import calendar_csv, upcoming
from .lesson_checks import CHECKS
from .progress import LessonProgress
from .planner import Budget, load_plan, save_plan
from .study_week import Slot, remaining_slots, save_week, schedule, week_slots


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


def open_task(skill: str) -> None:
    st.session_state["selected_skill"] = skill
    st.session_state["page"] = "Cây kỹ năng"


def render_learning_path(target: str, progress: dict[str, LessonProgress]) -> None:
    route = learning_path(target)
    if not route:
        return
    remaining = [key for key in route if progress.get(key, LessonProgress()).steps < 3]
    done = len(route) - len(remaining)
    with render_item_card("learning-path", f"Lộ trình đến {BY_ID[target].title}"):
        st.progress(done / len(route), text=f"Hoàn tất checklist {done}/{len(route)} bài")
        if remaining:
            key = remaining[0]
            st.write(f"Bài tiếp theo trong lộ trình · **{BY_ID[key].title}**")
            st.caption("Lịch ngày có thể ưu tiên hạn gần, vấn đề trên bản xuất hoặc câu hỏi cần ôn.")
            st.button("Mở bài trong lộ trình", key="route-next", on_click=open_task, args=(key,))
        else:
            st.write("Bạn đã hoàn tất các checklist. Hãy áp dụng kỹ năng trên một dự án khác và ghi minh chứng.")
        with st.expander("Xem các bài và thời lượng dự kiến"):
            for i, skill in enumerate(route, 1):
                steps = progress.get(skill, LessonProgress()).steps
                st.write(f"{i}. {BY_ID[skill].title} · {CHECKS[skill].minutes} phút · {steps}/3 bước")
            st.caption("Thời lượng ước tính cho cả bài. Checklist do bạn tự đánh dấu, chưa xác nhận thành thạo.")


def open_review(topic: str) -> None:
    st.session_state["ear_topic"] = topic
    st.session_state["page"] = "Luyện tai"


def render_practice(plan: DailyPractice) -> None:
    goal_actions(plan)
    for column, (task, minutes) in card_grid(plan.lessons, 2):
        skill = BY_ID[task.skill]
        with column:
            render_task_card(task.skill, skill.title, task.action, task.reason, skill.level, minutes=minutes)
            st.button(f"Mở bài {skill.title}", key=f"planned-{task.skill}", on_click=open_task, args=(task.skill,))
    if plan.review_minutes:
        topic, reason = listening_reason(plan)
        with render_item_card("ear-review", f"Ôn {topic} · {plan.review_minutes} phút"):
            st.write(f"{reason} Nghe câu mới, chọn đáp án rồi đối chiếu lời giải.")
            st.button(f"Luyện {topic}", on_click=open_review, args=(topic,))
    pending = plan.reviews[1:] if plan.review_minutes else plan.reviews
    if pending:
        with st.expander("Chủ đề đến hạn ngoài quỹ đã phân bổ"):
            for due, topic in pending:
                st.button(f"Ôn {topic} · {due:%d/%m}", on_click=open_review, args=(topic,))
    if plan.free:
        render_tip_callout("Thời gian còn lại", f"Còn {plan.free} phút tự chọn hoặc nghỉ.")


def review_calendar(path: Path, day: date) -> None:
    items = upcoming(path, day)
    with st.expander(f"Lịch ôn 7 ngày và mục còn tồn · {len(items)} mục"):
        end = day + timedelta(days=6)
        st.caption(f"Hạn tính đến {end:%d/%m/%Y}, gồm các mục chưa ôn từ trước ngày đã chọn. "
                   "Mỗi kỹ năng chỉ lấy hạn giáo trình gần nhất chưa hoàn tất checklist. "
                   "Đây là các mốc hiện có, không cộng thêm phút vào lịch ngày.")
        if not items:
            st.info("Chưa có mục đến hạn. Lịch sẽ cập nhật sau khi làm câu hỏi, luyện tai hoặc nhập giáo trình.")
            return
        st.dataframe([item.row(day) for item in items], hide_index=True)
        index = st.selectbox("Mục muốn ôn", range(len(items)), format_func=lambda i:
                             f"{items[i].category} · {items[i].title} · {items[i].status(day)}")
        item = items[index]
        if item.topic:
            st.button("Mở bài luyện tai đã chọn", on_click=open_review, args=(item.topic,), key="calendar-ear")
        else:
            st.button(f"Mở {BY_ID[item.skill].title}", on_click=open_task, args=(item.skill,), key="calendar-lesson")
        st.download_button("Tải lịch ôn CSV", calendar_csv(items, day), f"On-tap-{day}.csv",
                           "text/csv", on_click="ignore")


def _reset_week() -> None:
    st.session_state.pop("week-source", None)
    st.session_state["week-generation"] = st.session_state.get("week-generation", 0)+1


def week_editor(path: Path, day: date) -> None:
    if not st.checkbox("Xếp lịch ôn theo quỹ 7 ngày", key="plan-seven"):
        st.session_state.pop("week-source", None)
        return
    current = week_slots(path, day)
    old = st.session_state.get("week-source")
    if old and old[0].day == day and old != current:
        st.warning("Quỹ ngày đã thay đổi. Nạp lại trước khi chỉnh tuần.")
        st.button("Nạp lại quỹ ngày", on_click=_reset_week)
        return
    st.session_state["week-source"] = current
    st.caption("Chỉnh phút Production từng ngày. Giá trị 0 dành cho ngày nghỉ. Khi lưu, tổng quỹ mỗi ngày "
               "bằng số phút mới cộng thời gian IT, piano và luyện thanh đang có. Mục tiêu tuần được giữ nguyên.")
    prefix = f"week-{day}-{st.session_state.get('week-generation', 0)}"
    draft = []
    for i, slot in enumerate(current):
        if i % 3 == 0:
            cols = st.columns(3)
        b = slot.budget
        other = b.it+b.piano+b.vocal
        with cols[i % 3]:
            count = st.number_input(f"{slot.day:%d/%m} · Production", 0, 1440-other, b.production,
                                    key=f"{prefix}-{i}")
            st.caption(f"{'Đã lưu' if slot.saved else 'Mặc định'} · Tổng mới {other+count} phút")
        draft.append(Slot(slot.day, Budget(count+other, b.it, b.piano, b.vocal), slot.saved))
    today = datetime.now(timezone(timedelta(hours=7))).date()
    rolling = st.checkbox("Chỉ xếp trong thời gian còn lại từ hôm nay", value=True, key="week-remaining")
    slots = remaining_slots(path, tuple(draft), today) if rolling else tuple(draft)
    if rolling:
        st.caption("Bỏ qua ngày đã qua và trừ phút thực học hôm nay. Bài giáo trình và kỹ năng đích "
                   "được trừ số phút gắn với bài trong 7 ngày gần nhất. Lưu quỹ vẫn dùng số phút đã nhập.")
    else:
        st.caption("Đang lập kế hoạch trên toàn bộ quỹ của 7 ngày, gồm cả ngày đã qua và thời gian đã học.")
    result = schedule(path, slots, as_of=today if rolling else None)
    if result.credited:
        st.markdown("**Thời lượng đã tính theo bài trong 7 ngày gần nhất**")
        for skill, used in result.credited:
            duration = CHECKS[skill].minutes
            st.write(f"{BY_ID[skill].title} · đã tính {used}/{duration} phút · còn {duration-used} phút")
            if used == duration:
                st.button(f"Kiểm tra lại · {BY_ID[skill].title}", on_click=open_task,
                          args=(skill,), key="timed-"+skill)
        st.caption("Số phút tự ghi được tính tối đa bằng thời lượng dự kiến của bài. Kiểm tra sản phẩm "
                   "và checklist riêng. Bài ôn đến hạn và yêu cầu thực hành lại vẫn giữ nguyên.")
    preview_panel(path, {s.day: s.budget.production for s in draft}, today)
    planned = [b for b in result.blocks if b.day]
    pending = [b for b in result.blocks if not b.day]
    st.write(f"**Dự kiến {sum(b.minutes for b in planned)}/{sum(s.capacity for s in slots)} phút** "
             f"· {len(planned)} phiên đã xếp · {sum(b.minutes for b in pending)} phút còn chờ")
    st.caption("Ôn 5 phút từ ngày đến hạn. Bài giáo trình có thể học trước, chia mỗi phiên 10–25 phút "
               "và cho phép phần cuối ngắn hơn. Số thứ tự phút là vị trí trong bài dự kiến.")
    st.dataframe([{"Ngày": s.day, "Quỹ": s.budget.production, "Có thể xếp": s.capacity,
                   "Đã xếp": result.used(s.day), "Còn lại": s.capacity-result.used(s.day),
                   "Nội dung": " · ".join(f"{b.title} ({b.minutes} phút)" for b in planned if b.day == s.day)}
                  for s in slots], hide_index=True)
    if pending:
        st.info("Phần còn chờ được giữ trong CSV. Kiểm tra ngày đến hạn và quỹ từng ngày trước khi "
                "chỉnh lịch. Chỉ các phiên có ngày học mới được đưa vào tệp lịch.")
    if result.blocks:
        st.dataframe([{"Ngày học": b.day, "Hạn": b.item.due, "Loại": b.item.category,
                       "Nội dung": b.item.title, "Bắt đầu từ": b.title, "Phút": b.minutes,
                       "Phần bài": b.segment, "Trạng thái": b.status} for b in result.blocks], hide_index=True)
        index = st.selectbox("Mở nội dung trong tuần", range(len(result.blocks)),
                             format_func=lambda i: " · ".join(filter(None, (
                                 f"{i+1}. {result.blocks[i].title}", result.blocks[i].segment,
                                 str(result.blocks[i].day or ""), result.blocks[i].status))))
        item = result.blocks[index].item
        if item.topic:
            st.button("Luyện chủ đề trong tuần", on_click=open_review, args=(item.topic,))
        else:
            st.button("Học bài trong tuần", on_click=open_task, args=(item.skill,))
    elif not result.credited:
        st.info("Chưa có mục đến hạn. Chọn kỹ năng đích hoặc làm một bài luyện để có lịch ôn.")
    st.download_button("Tải phân bổ 7 ngày CSV", result.csv(), f"Lich-7-ngay-{day}.csv",
                       "text/csv", on_click="ignore")
    if planned:
        st.download_button("Tải lịch cá nhân (.ics)", result.calendar(datetime.now(timezone.utc)),
                           f"Lich-hoc-{day}.ics", "text/calendar", on_click="ignore")
        st.caption("Mỗi ngày đã xếp có một sự kiện cả ngày, không chặn giờ bận. "
                   "Tệp không tự đồng bộ khi bạn đổi lịch hoặc làm xong bài.")
    st.caption("Tệp CSV giữ bản dự kiến hiện tại. Lưu quỹ chỉ cập nhật số phút của bảy ngày.")
    if st.button("Lưu quỹ Production cho 7 ngày"):
        try:
            save_week(path, current, tuple(s.budget.production for s in draft))
        except ValueError as exc:
            st.error(str(exc))
        else:
            _reset_week()
            st.session_state["week-saved"] = True
            st.rerun()


def planner_page(path: Path) -> None:
    render_page_header("Lịch học ngày", "Phân bổ thời gian và chọn bài luyện cho hôm nay.", "LỘ TRÌNH HỌC TẬP", "learn")
    today = datetime.now(timezone(timedelta(hours=7))).date()
    st.session_state.setdefault("budget-date", today)
    day = st.date_input("Ngày học", key="budget-date")
    budget, goal = load_plan(path, day)
    if st.session_state.pop("week-saved", False):
        st.success("Đã lưu quỹ Production cho 7 ngày.")
    with st.form(f"budget_{day.isoformat()}_{st.session_state.get('week-generation', 0)}"):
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
    compact(path, day, today, "planner")
    st.subheader(f"Music Production · {budget.production} phút")
    plan = daily_practice(path, day, budget)
    if not budget.production:
        render_item_card("no-production", description="Ngày này đã dành hết thời gian cho các phần khác.")
    elif plan.remaining and not plan.lessons and not plan.reviews and not plan.listening and not plan.ready:
        render_item_card("no-tasks", description="Các checklist đã hoàn tất. Bạn có thể dùng thời gian này cho dự án tự chọn.")
    if day != today:
        st.caption("Đang xem lịch ngày khác. Làm bài bây giờ sẽ ghi kết quả vào ngày hôm nay.")
    render_practice(plan)
    review_calendar(path, day)
    week_editor(path, day)
    if day == today:
        quick_log(path, today, plan, "planner")
    if budget.piano and plan.lessons:
        render_tip_callout("💡 Gợi ý liên kết buổi học",
                           "Thu một câu ngắn ở cuối phần piano rồi dùng chính bản thu đó cho bài Production.")
