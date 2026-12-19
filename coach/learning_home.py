"""Learning-first entry point. The library stays the source of progress."""
from datetime import date, datetime
from html import escape
from pathlib import Path
import sqlite3

import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .curriculum import BY_ID
from .daily_practice import daily_tasks
from .history import latest_decision, latest_project_metrics
from .lesson_checks import CHECKS
from .planner_ui import open_task
from .progress import LessonProgress, load_progress
from .starter_project import starter_audio
from .studio_ui import go_to
from .ui.cover import cover
from .weekly import LOCAL_ZONE, StudyDay, add_minutes, recent_minutes, week


def ask_now() -> None:
    query = st.session_state["quick-question"].strip()
    if query:
        st.session_state["goal-context"] = ""
        st.session_state["incoming-question"] = query
    go_to("Gia sư sản xuất nhạc")


def reopen_decision(project: str, take: str) -> None:
    st.session_state["studio_recent"] = (project, None)
    st.session_state["studio_take"] = take
    go_to("Lịch sử dự án")


def choose_lesson(progress: dict[str, LessonProgress], ranked: list[str]) -> str | None:
    """Resume the most recent unfinished lesson before suggesting a new one."""
    return next((k for k, row in progress.items() if row.steps < 3), ranked[0] if ranked else None)


def feature(skill: str | None, progress: dict[str, LessonProgress], minutes: dict[str, int]) -> None:
    if skill is None:
        st.success("Bạn đã hoàn tất các bước trong lộ trình. Thử áp dụng vào một bản thu của riêng bạn.")
        st.button("Chọn bài thực hành", type="primary", on_click=go_to, args=("Chấm bài sản xuất",))
        return
    lesson = BY_ID[skill]
    entry = progress.get(skill, LessonProgress())
    resume = skill in progress and entry.steps < 3
    review = entry.steps == 3
    label = "Đang học" if resume else "Ôn lại" if review else "Bài học gợi ý"
    description = {
        "signal_flow": "Tắt từng kênh trong Mixer và nghe xem tiếng nhạc đi đến Master bằng đường nào.",
        "pulse": "Gõ theo tiếng kick, đếm bốn phách và thử giữ nhịp khi tắt metronome.",
    }.get(skill, lesson.objective)
    duration = CHECKS[skill].minutes
    time_label = f"{duration} phút"
    if not review and minutes.get(skill):
        left = max(0, duration - minutes[skill])
        time_label = f"Còn khoảng {left} phút" if left else "Đã đủ thời lượng dự kiến"
    steps = [("Kiến thức", entry.studied), ("Thực hành", entry.practiced), ("Tự kiểm tra", entry.reviewed)]
    if resume:
        description = f"Bước tiếp theo · {next(name for name, done in steps if not done)}. {lesson.objective}"
    with st.container(key="lesson-cover"):
        st.html(f'<style>.st-key-lesson-cover::before{{background-image:url("{cover()}")}}</style>'
                f'<div class="lesson-meta"><b>{label}</b><span>{escape(lesson.level)}　·　{time_label}</span></div>'
                f'<h2 class="cover-title">{escape(lesson.title)}</h2><p class="cover-copy">{escape(description)}</p>')
        if resume:
            updated = ""
            if entry.updated:
                try:
                    stamp = datetime.fromisoformat(entry.updated).astimezone(LOCAL_ZONE)
                    updated = f" · Cập nhật {stamp:%H:%M %d/%m} (UTC+7)"
                except ValueError:
                    pass  # A legacy record can still be opened without a valid date.
            st.caption(f"Đã đánh dấu {entry.steps}/3 bước{updated}")
        st.button("Học tiếp" if resume else "Ôn lại bài" if review else "Bắt đầu học", key="studio-resume",
                  type="primary", on_click=open_task, args=(skill,))


@st.dialog("Ghi thời gian học")
def record_session(path: Path, today: date, previous: int | None) -> None:
    st.caption(f"Ngày {today:%d/%m} đã ghi {previous or 0} phút. Chỉ cộng thời gian vừa học thêm.")
    with st.form("home-session"):
        minutes = st.number_input("Số phút vừa học", 1, 1440, value=None, placeholder="Ví dụ 15")
        skill = st.selectbox("Bài đã học", ["", *BY_ID], format_func=lambda k: BY_ID[k].title if k else "Ghi chung")
        if st.form_submit_button("Lưu thời gian"):
            if datetime.now(LOCAL_ZONE).date() != today:
                st.warning("Ngày đã đổi. Hãy dùng Tổng kết tuần để ghi lại hôm qua.")
                return
            try:
                add_minutes(path, today, minutes, previous, skill=skill)
            except ValueError as exc:
                st.warning(str(exc))
            except sqlite3.Error:
                st.error("Chưa ghi được buổi học. Hãy kiểm tra thư viện.")
            else:
                st.session_state["home-logged"] = minutes
                st.rerun()


def week_card(path: Path, days: list[StudyDay], today: date, finished: int) -> None:
    total = sum(d.actual or 0 for d in days)
    cells = []
    for label, day in zip(("T2", "T3", "T4", "T5", "T6", "T7", "CN"), days, strict=True):
        active = bool(day.actual)
        state = ("current " if day.day == today else "") + ("active" if active else "")
        tip = f"{day.day:%d/%m} · " + (f"{day.actual} phút" if day.actual is not None else "Chưa ghi")
        cells.append(f'<span class="{state}" title="{tip}">{label}<b>{"✓" if active else day.day.day}</b></span>')
    with st.container(key="home-week"):
        st.html(f'<h2 class="card-title">Tuần của bạn</h2><div class="week-days">{"".join(cells)}</div>'
                f'<div class="week-count"><strong>{total}</strong> phút đã ghi <i>·</i> <strong>{sum(bool(d.actual) for d in days)}</strong> ngày luyện</div>'
                f'<div class="pace"><span>Bài đã hoàn tất các bước</span><b>{finished} / {len(BY_ID)}</b></div>'
                f'<progress class="course-meter" aria-label="Checklist đã hoàn tất" value="{finished}" max="{len(BY_ID)}"></progress>')
        if st.button("Ghi thời gian học", key="home-log", use_container_width=True):
            record_session(path, today, days[today.weekday()].actual)


def listen_card(today: date) -> None:
    # Alternate the position of the quieter take. The comparison never awards mastery.
    softer = "A" if today.toordinal() % 2 else "B"
    with st.container(key="home-listen"):
        st.html('<div class="card-heading"><h2 class="card-title">Thử thách luyện tai</h2><b class="sample-length">120 BPM</b></div>'
                '<p class="listen-task">Bản nào có tiếng kick nhỏ hơn?</p>')
        html(wav_loop_html(starter_audio(softer == "A"), starter_audio(softer == "B"), waveform=True), height=78)
        st.html('<div class="listen-hint">Chuyển giữa A và B rồi chọn đáp án.</div>')
        with st.container(key="listen-choices"):
            for value in ("A", "B"):
                if st.button(f"Bản {value}", key=f"answer-{value}", use_container_width=True):
                    st.session_state["kick-answer"] = (today, value)
        answered, choice = st.session_state.get("kick-answer", (None, None))
        if answered == today and choice:
            note = f"Bản {softer} hạ riêng tiếng kick. Nghe tiếng trầm ngay ở đầu vòng lặp."
            if choice == softer:
                st.success("Chính xác! " + note)
            else:
                st.info("Thử lại nhé. " + note)
            st.button("Luyện thêm với âm thanh khác", key="home-ear", on_click=go_to, args=("Luyện tai",))


def learning_home(path: Path) -> None:
    today = datetime.now(LOCAL_ZONE).date()
    weekday = ("Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy", "Chủ nhật")[today.weekday()]
    st.html(f'<div class="home-heading"><h1>Phòng học</h1><span>{weekday}, {today:%d/%m/%Y}</span></div>')
    try:
        progress = load_progress(path)
        ranked = [task.skill for task in daily_tasks(path, today)]
        days = week(path, today)
        minutes = recent_minutes(path, today)
        recent = latest_project_metrics(path)
        decision = latest_decision(path)
    except sqlite3.Error:
        st.warning("Chưa đọc được dữ liệu học. Bạn vẫn có thể nghe hai bản mẫu.")
        listen_card(today)
        return
    if logged := st.session_state.pop("home-logged", None):
        st.toast(f"Đã cộng {logged} phút vào nhật ký hôm nay.")
    feature(choose_lesson(progress, ranked), progress, minutes)
    with st.container(key="home-row"):
        left, right = st.columns([1.35, 1], gap="medium")
        with left:
            listen_card(today)
        with right:
            week_card(path, days, today, sum(row.steps == 3 for row in progress.values()))
    with st.form("ask-studio"):
        prompt, submit = st.columns([4, 1.25], vertical_alignment="bottom")
        prompt.text_input("Bạn muốn hỏi gì về FL Studio?", placeholder="Ví dụ · Làm sao biết 808 đúng tông?",
                          key="quick-question", max_chars=500)
        submit.form_submit_button("Tìm cách xử lý", on_click=ask_now, use_container_width=True)
    with st.container(key="home-explore"):
        st.html('<h2 class="card-title">Học theo chủ đề</h2>')
        for col, (name, key) in zip(st.columns(3), (("Nhịp và groove", "groove"), ("Hợp âm trên đàn", "piano_triads"),
                                                ("Chỉnh tông 808", "bass_808")), strict=True):
            col.button(name, key=f"explore-{key}", on_click=open_task, args=(key,), use_container_width=True)
    if recent:
        project, version, metrics = recent[0]
        st.subheader("Bản xuất gần đây")
        st.text(f"{project} · {version}")
        st.caption(f"So cùng đoạn từ {metrics.get('Source start (s)', 0):.3f} s. Bạn cần nạp lại hai bản âm thanh.")
        st.button("So sánh A/B", on_click=go_to, args=("So sánh tham chiếu",))
    if decision:
        st.button("Xem quyết định A/B, lý do và bài luyện tiếp theo", key="last-decision",
                  on_click=reopen_decision, args=decision)
