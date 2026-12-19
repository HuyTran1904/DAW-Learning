from datetime import datetime
import json
from pathlib import Path
import sqlite3

import streamlit as st

from .curriculum import BY_ID
from .curriculum_ui import knowledge_check
from .first_session import load_session
from .grading_library import citation, ensure_index
from .history import database, projects, review_note, versions
from .lesson_checks import LESSON_GUIDES
from .goal_eval import respond
from .lesson_resources import RESOURCES
from .mentor import mentor_day, planned_practice, practice_for, saved_skill
from .reassessment import reassess
from .planner import load_plan
from .planner_ui import open_review, open_task
from .weekly import LOCAL_ZONE
from .weekly_goals_ui import compact
from .session_ui import goal_actions, listening_reason, quick_log
from .version_ui import point_panel


def practice_panel(path: Path, skill: str) -> None:
    practice = practice_for(path, datetime.now(LOCAL_ZONE).date(), skill)
    if practice.goal:
        st.text(f"Mục tiêu đã lưu · {practice.goal}")
    if practice.skill != skill:
        st.write(f"Để luyện **{BY_ID[skill].title}**, bắt đầu từ **{BY_ID[practice.skill].title}** "
                 "theo checklist tiên quyết hiện tại.")
    st.write(practice.reason)
    st.write(practice.action)
    if practice.minutes or practice.ready:
        if practice.minutes:
            st.caption(f"Thời gian gợi ý trong quỹ hôm nay · {practice.minutes} phút")
        st.write(f"**Tự kiểm tra.** {practice.verify}")
        st.button(f"Mở bài {BY_ID[practice.skill].title}", key="mentor-open-lesson",
                  on_click=open_task, args=(practice.skill,))


def project_panel(path: Path) -> None:
    names = projects(path)
    if not names:
        st.info("Trong Audio Analyzer, chọn Lưu kết quả để gia sư đọc được số đo của phiên bản ở lần mở sau.")
        return
    project = st.selectbox("Dự án đã lưu", names)
    entries = {row["version"]: row for row in versions(path, project)}
    if not entries:
        st.info("Dự án này hiện chưa có bản xuất đã lưu.")
        return
    revision = st.selectbox("Bản muốn kiểm tra (B)", list(entries))
    row = entries[revision]
    metrics = json.loads(row["metrics"])
    skill = saved_skill(metrics)
    if skill is not None:
        peak = metrics.get("Sample peak (dBFS)")
        if "Sample peak (dBFS)" in metrics:
            st.write("Sample peak của B bằng 0 FS." if peak is None else f"Sample peak của B · {peak:.2f} dBFS")
        if metrics.get("Rail hits (samples)") is not None:
            st.write(f'Số mẫu chạm ngưỡng ở B · {metrics["Rail hits (samples)"]}')
        if metrics.get("First sample peak (s)") is not None and metrics.get("Sample peak channel") is not None:
            st.write(f'Nghe lại bản B quanh {metrics["First sample peak (s)"]:.3f} s '
                     f'trên kênh {metrics["Sample peak channel"]} rồi kiểm tra meter cùng vị trí trong Mixer.')
    point_panel(metrics, row["id"], mentor=True)
    others = [name for name in entries if name != revision]
    if others:
        baseline = st.selectbox("Bản đối chiếu (A)", others)
        first = entries[baseline]
        before = json.loads(first["metrics"])
        title, feedback = reassess(before, metrics)
        st.write(f"**{title}**")
        st.write(feedback)
        note = review_note(path, first["id"], row["id"])
        if note:
            st.text(f"Ghi chú nghe của bạn cho cặp A → B · {note}")
    else:
        st.caption("Lưu thêm một phiên bản cùng dự án để đối chiếu thay đổi.")
    st.caption("Gia sư đang dùng số đo đã lưu. Mở hai bản cùng đoạn ở mức nghe tương đương để kiểm tra âm sắc và tiếng méo.")
    if skill is None:
        st.info("Thiếu số đo peak hoặc mẫu chạm ngưỡng. Hãy phân tích lại WAV để chọn bài luyện mức âm.")
    else:
        practice_panel(path, skill)


def open_planner() -> None:
    st.session_state["page"] = "Lịch học ngày"


def daily_panel(path: Path) -> None:
    today = datetime.now(LOCAL_ZONE).date()
    context = mentor_day(path, today)
    plan = context.plan
    st.caption(f"{today:%d/%m/%Y} · Quỹ Production còn {context.available} phút")
    compact(path, today, today, "mentor")
    if context.target:
        st.write(f"**Kỹ năng đích** · {BY_ID[context.target].title}")
    if context.goal:
        st.text(f"Mục tiêu đã lưu · {context.goal}")
    goal_actions(plan)
    if not context.available and plan.logged:
        st.info("Đã dùng hết quỹ hôm nay. Kiểm tra nhật ký trước khi xếp thêm bài.")
    elif not context.available:
        st.info("Hôm nay chưa dành thời gian cho Production. Bạn có thể điều chỉnh lịch nếu còn thời gian.")
    elif not plan.lessons and not plan.review_minutes and not plan.ready:
        st.info("Chưa có bài đến lượt. Thử áp dụng một kỹ năng đã học trên dự án khác và ghi minh chứng.")
    if plan.review_minutes:
        topic, reason = listening_reason(plan)
        st.caption(f"Đã dành {plan.review_minutes} phút ôn tai · {reason} Nghe lại và đối chiếu đáp án.")
        st.button(f"Ôn tai · {topic}", on_click=open_review, args=(topic,), key="mentor-ear")
    if plan.lessons:
        slots = {task.skill: (task, minutes) for task, minutes in plan.lessons}
        selected = st.selectbox("Bài trong lịch hôm nay", list(slots),
                                format_func=lambda key: f"{BY_ID[key].title} · {slots[key][1]} phút")
        task, minutes = slots[selected]
        practice = planned_practice(task, minutes, context.goal)
        st.text(practice.reason)
        st.write(practice.action)
        if practice.action != task.action:
            st.text(f"Khi tiếp tục bài này · {task.action}")
        st.write(f"**Tự kiểm tra** · {practice.verify}")
        guide = LESSON_GUIDES[selected]
        st.write(f"**Thử trong dự án** · {guide.example}")
        st.caption(f"Điểm cần kiểm tra · {guide.mistake}")
        st.button("Mở bài và ghi minh chứng", key="mentor-daily-lesson", on_click=open_task, args=(selected,))
        st.caption("Kết quả câu hỏi được dùng để xếp lịch ôn. Bạn vẫn cần thực hành và đánh giá riêng.")
        knowledge_check(path, BY_ID[selected], in_schedule=True)
    st.button("Điều chỉnh lịch học ngày", on_click=open_planner)
    quick_log(path, today, plan, "mentor")


def _clear_question() -> None:
    st.session_state["goal-question"] = ""
    st.session_state.pop("goal-context", None)


def mentor_page(path: Path) -> None:
    st.title("Gia sư sản xuất nhạc")
    view = st.radio("Nội dung buổi học", ("Hỏi theo mục tiêu", "Luyện theo lịch hôm nay", "Xem lại bản xuất"), horizontal=True)
    if view == "Luyện theo lịch hôm nay":
        daily_panel(path)
        return
    if view == "Xem lại bản xuất":
        project_panel(path)
        return
    st.write("Hỏi về một thao tác sản xuất nhạc để tìm ghi chú có nguồn và bài thực hành liên quan.")
    profile = load_session(path)
    _, goal = load_plan(path, datetime.now(LOCAL_ZONE).date())
    if "incoming-question" in st.session_state:
        st.session_state["goal-question"] = st.session_state.pop("incoming-question")
    if "goal-question" not in st.session_state:
        st.session_state["goal-question"] = goal or profile.get("short", "") or profile.get("long", "")
    query = st.text_input("Bạn muốn luyện điều gì?",
                          key="goal-question", max_chars=500, placeholder="Ví dụ · đặt kick và bass hay dịch nốt sau phách")
    if not query.strip():
        st.caption("Bạn cũng có thể nhập mục tiêu tuần trong Lịch học ngày để dùng làm câu hỏi ban đầu.")
        return
    st.button("Xóa ngữ cảnh", on_click=_clear_question)
    context = st.session_state.get("goal-context", "")
    try:
        with database(path) as conn:
            ensure_index(conn)
            response = respond(conn, query, context)
    except (OSError, ValueError, sqlite3.Error):
        st.warning("Chưa mở được chỉ mục tài liệu. Bạn vẫn có thể tìm bài trong giáo trình cục bộ.")
        response = respond(None, query, context)
    action, skills, sources = response.action, response.lessons, response.notes
    st.session_state["goal-context"] = action.intent if action else ""
    if action:
        st.write(action.answer)
        if action.missing:
            st.info(action.missing)
        st.write(action.check)
        for page, url in zip(action.pages, action.sources):
            st.link_button(f"Image-Line · {page.replace('%20', ' ')}", url)
        if st.button("Chưa giải quyết được", key="goal-retry"):
            st.write(action.retry)
        if action.intent == "tune_808":
            from .studio_ui import open_target
            from .studio_search import Target
            st.button("Kiểm tông với stem 808", on_click=open_target,
                      args=(Target("Bài chấm", "808", "Chấm bài sản xuất", "lowend"),))
        if action.intent == "grade":
            from .studio_ui import go_to
            st.button("Mở Chấm bài sản xuất", on_click=go_to, args=("Chấm bài sản xuất",))
        if not action.lesson:
            return
    if not skills:
        st.info("Chưa tìm thấy mục liên quan. Thử nêu tên thao tác như chỉnh EQ, voicing hoặc điệp khúc.")
        return
    selected = st.selectbox("Chọn bài để áp dụng", skills, format_func=lambda key: BY_ID[key].title)
    lesson, guide, resource = BY_ID[selected], LESSON_GUIDES[selected], RESOURCES[selected]
    st.subheader(lesson.title)
    st.caption(f"Giáo trình cục bộ · {lesson.level} · {selected}")
    st.write(guide.theory)
    st.write(f"**Thử trong dự án** · {guide.example}")
    st.write(f"**Điểm cần kiểm tra** · {guide.mistake}")
    st.write(f"**Minh chứng** · {resource.evidence}")
    st.button("Xem bài và nghe mẫu A/B", key="mentor-preview", on_click=open_task, args=(selected,))
    with st.expander("Tài liệu thực hành của bài"):
        st.write(resource.title)
        st.write(resource.note)
        if resource.url:
            st.link_button("Mở mục tham khảo", resource.url)
    if sources:
        st.caption("Ghi chú tra theo câu hỏi ban đầu. Mở Audio Analyzer để kiểm tra bản thu cụ thể.")
        for source in sources:
            st.write(source["note"])
            st.link_button(f'{source["author"]} · {source["title"]} · {source["section"]}', citation(source))
    try:
        practice_panel(path, selected)
    except sqlite3.Error:
        st.warning("Chưa đọc được tiến độ. Bạn có thể mở bài và nghe thử ở trên.")
