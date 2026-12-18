"""Record completed minutes explicitly, retaining the existing day note."""
from datetime import date, datetime
from pathlib import Path
import sqlite3

import streamlit as st

from .daily_practice import DailyPractice
from .curriculum import BY_ID
from .weekly import LOCAL_ZONE, add_minutes, assign, assigned


def _record(path: Path, day: date, expected: int | None, key: str) -> None:
    try:
        if day != datetime.now(LOCAL_ZONE).date():
            raise ValueError("Ngày đã đổi. Ghi buổi hôm qua trong Tổng kết tuần.")
        value = st.session_state[key]
        skill = st.session_state[key+"-skill"]
        total = add_minutes(path, day, value, expected, skill=skill)
        detail = f" · {BY_ID[skill].title}" if skill else ""
        result = (True, f"Đã cộng {value} phút. Nhật ký ngày {day:%d/%m} hiện có {total} phút{detail}")
    except ValueError as exc:
        result = (False, str(exc))
    except sqlite3.Error:
        result = (False, "Chưa ghi được nhật ký. Kiểm tra thư viện rồi thử lại.")
    st.session_state["session-result"] = result


def _journal(day: date) -> None:
    st.session_state["journal-date"] = day
    st.session_state["page"] = "Tổng kết tuần"


def quick_log(path: Path, day: date, plan: DailyPractice, page: str) -> None:
    result = st.session_state.pop("session-result", None)
    if result:
        (st.success if result[0] else st.warning)(result[1])
    with st.expander("Ghi nhanh buổi vừa học"):
        st.caption(f"Ngày {day:%d/%m/%Y} · Đã ghi {plan.logged or 0} phút. "
                   "Chỉ nhập số phút mới thực học. Ghi chú và quỹ dự kiến giữ nguyên.")
        key = f"minutes-{page}-{day}-{plan.logged}"
        with st.form("append-"+key, clear_on_submit=True):
            options = list(dict.fromkeys(["", *(task.skill for task, _ in plan.lessons), *BY_ID]))
            st.selectbox("Bài vừa học (tùy chọn)", options, key=key+"-skill",
                         format_func=lambda k: BY_ID[k].title if k else "Ghi chung, không gắn bài")
            st.number_input("Số phút vừa học thêm", min_value=1, max_value=1440, value=None, key=key)
            st.form_submit_button("Cộng vào nhật ký hôm nay", on_click=_record,
                                  args=(path, day, plan.logged, key))
        st.button("Xem và sửa nhật ký hôm nay", on_click=_journal, args=(day,))


def _allocate(path: Path, day: date, skill: str, key: str, previous: dict[str, int], total: int) -> None:
    try:
        assign(path, day, skill, st.session_state[key], previous, total)
        result = (True, f"Đã cập nhật {BY_ID[skill].title}. Tổng ngày vẫn là {total} phút.")
    except ValueError as exc:
        result = (False, str(exc))
    except sqlite3.Error:
        result = (False, "Chưa lưu được số phút theo bài. Kiểm tra thư viện rồi thử lại.")
    st.session_state["allocation-result"] = result


def lesson_log(path: Path, day: date, total: int | None) -> None:
    result = st.session_state.pop("allocation-result", None)
    if result:
        (st.success if result[0] else st.warning)(result[1])
    if not total:
        return
    current = assigned(path, day)
    spare = total-sum(current.values())
    with st.expander(f"Phân bổ phút theo bài · {spare}/{total} phút chưa gắn", expanded=bool(result)):
        st.caption("Chọn một bài và nhập tổng số phút đã học bài đó trong ngày đang xem. "
                   "Điền 0 để bỏ liên kết. Tổng phút trong nhật ký giữ nguyên.")
        if current:
            st.dataframe([{"Bài học": BY_ID[k].title, "Phút": v} for k, v in current.items()], hide_index=True)
        skill = st.selectbox("Bài cần phân bổ", list(BY_ID), key=f"assign-skill-{day}",
                             format_func=lambda k: BY_ID[k].title)
        value = current.get(skill, 0)
        key = f"assign-{day}-{skill}-{total}-{value}"
        with st.form("form-"+key):
            st.number_input("Tổng phút của bài trong ngày", 0, spare+value, value, key=key)
            st.form_submit_button("Lưu phân bổ theo bài", on_click=_allocate,
                                  args=(path, day, skill, key, current, total))
        st.caption("Lịch còn lại xét các phút đã gắn trong 7 ngày gần nhất. "
                   "Đối chiếu checklist và nghe lại sản phẩm để xác định phần cần luyện tiếp.")


def _analyze() -> None:
    st.session_state["page"] = "Audio Analyzer"


def _verify(skill: str) -> None:
    st.session_state["selected_skill"] = skill
    st.session_state["page"] = "Cây kỹ năng"


def goal_actions(plan: DailyPractice) -> None:
    if plan.logged:
        st.caption(f"Đã ghi {plan.logged} phút thực học. Quỹ Production còn {plan.remaining} phút.")
    if plan.ready:
        st.markdown("**Đủ thời lượng dự kiến · cần tự kiểm tra**")
        st.caption("Tính theo phút gắn với từng bài trong 7 ngày. Mở bài, đối chiếu sản phẩm và ghi minh chứng. "
                   "Checklist và trạng thái thành thạo vẫn giữ nguyên.")
        for task in plan.ready:
            st.button(f"Đối chiếu {BY_ID[task.skill].title} · {task.credited} phút",
                      key="verify-time-"+task.skill, on_click=_verify, args=(task.skill,))
    if plan.quiz_goal and plan.lessons:
        st.caption("Tuần này còn thiếu ngày làm quiz. Trong thời gian bài đã xếp, nghe mẫu rồi trả lời câu hỏi "
                   "và đối chiếu lời giải. Nhiều lần làm trong một ngày chỉ tính một ngày.")
    if plan.export_goal and (plan.free or plan.lessons):
        st.caption("Chưa đủ ngày lưu bản xuất. Nếu có bản mới, dùng thời gian trong buổi để so cùng câu nhạc "
                   "với lần trước. Lưu phiên bản chỉ ghi hoạt động, chưa chứng minh bản phối đã tốt hơn.")
        st.button("Mở Analyzer để kiểm tra bản xuất", on_click=_analyze)


def listening_reason(plan: DailyPractice) -> tuple[str, str]:
    if plan.listening is not None:
        return plan.listening.topic, f"Chỉ tiêu ngày luyện tai còn thiếu. {plan.listening.reason}."
    due, topic = plan.reviews[0]
    return topic, f"Đến hạn từ {due:%d/%m/%Y}."
