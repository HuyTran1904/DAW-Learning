from dataclasses import asdict
from datetime import datetime
import json
from pathlib import Path

import streamlit as st
from .ui.components import render_item_card, render_page_header

from .assessments import practice_evidence
from .abx_ui import MODES, ORIGINS, PAGE as ABX_PAGE
from .reference_windows import METRICS
from .curriculum import BY_ID, SKILLS
from .ear_training import TOPICS
from .imitation import LESSONS
from .learner_report import learner_report
from .planner_ui import open_review, open_task
from .weekly import LOCAL_ZONE
from .progress import LessonProgress, load_progress
from .lesson_checks import CHECKS, responses, review_schedule


def report_panel(path: Path) -> None:
    days = st.radio("Khoảng thời gian luyện tập", [7, 28], format_func=lambda n: f"{n} ngày",
                    horizontal=True, key="profile_days")
    report = learner_report(path, datetime.now(LOCAL_ZONE).date(), days)
    st.caption(f"Nhật ký và luyện tai từ {report.start} đến {report.end} · Giờ Việt Nam")
    a, b, c = st.columns(3)
    a.metric("Ngày đã ghi", f"{report.logged}/{days}")
    b.metric("Ngày có luyện", report.active if report.logged else "—")
    c.metric("Phút đã ghi", report.minutes if report.logged else "—")
    st.caption("Ngày có luyện là ngày bạn ghi trên 0 phút trong Tổng kết tuần. Ngày để trống chưa có dữ liệu.")
    st.subheader("Luyện tai trong kỳ")
    if not report.listening and not report.imitation and not any(r.sessions for r in report.abx or []):
        st.info("Chưa có lượt luyện tai trong kỳ này.")
    for title, totals, result in (("Trắc nghiệm", report.listening, "Trả lời đúng"),
                                  ("Hát và gõ lại", report.imitation, "Đạt ngưỡng")):
        if totals:
            st.write(f"**{title}**")
            st.dataframe([{"Chủ đề": topic, "Lượt": count, result: correct}
                          for topic, count, correct in totals], hide_index=True)
    topics = [topic for topic, _, _ in report.listening + report.imitation if topic in TOPICS or topic in LESSONS]
    if topics:
        topic = st.selectbox("Chủ đề muốn nghe lại", topics)
        st.button("Mở lịch sử luyện tai", on_click=open_review, args=(topic,))
        st.caption("Độ khó và ngưỡng đo thay đổi theo bài. Nghe lại từng lượt để đối chiếu đáp án.")

    if report.abx is None:
        st.warning("Không đọc được dữ liệu ABX. Kiểm tra thư viện trước khi dùng báo cáo.")
    elif report.abx:
        st.write("**ABX theo ngày lưu**")
        st.dataframe([{"Chỉ số": METRICS[r.metric][0] if r.metric else "CSV cũ",
                       "Mức nghe": MODES[r.matched], "Nguồn": ORIGINS[r.origin],
                       "Ngày lưu": r.days_saved, "Phiên": r.sessions,
                       "Đúng / lượt": f"{r.correct}/{8*r.sessions}" if r.sessions else "—",
                       "Kỳ trước": f"{r.previous_correct}/{8*r.previous_sessions}" if r.previous_sessions else "—"}
                      for r in report.abx], hide_index=True)
        st.caption(f"Kỳ trước gồm {days} ngày liền kề. CSV tính theo ngày nhập. Độ khó và cặp âm thanh "
                   "có thể khác nhau. Hãy thử lại cùng một thay đổi trên câu mới, giữ nguyên cách cân mức.")
        st.button("Xem các phiên ABX", on_click=open_review, args=(ABX_PAGE,))
    if report.ear_days:
        with st.expander("Lượt đầu ngày theo mức khó"):
            st.caption(f"So với {days} ngày liền trước. Mỗi chủ đề và mức chỉ tính lượt đầu tiên "
                       "trong ngày. Đạt nghĩa là chọn đúng hoặc hát, gõ trong ngưỡng của bài.")
            st.dataframe([{"Chủ đề": row.topic, "Mức": row.level,
                           "Đạt / ngày tập": f"{row.first_pass}/{row.days}",
                           "Kỳ trước": f"{row.previous_first_pass}/{row.previous_days}" if row.previous_days else "—",
                           "Đạt khi quay lại sau lần sai": f"{row.recovered}/{row.after_miss}" if row.after_miss else "—"}
                          for row in report.ear_days], hide_index=True)
            st.caption("Cột cuối xét ngày tập kế tiếp ở cùng mức sau một ngày có lượt đầu sai, "
                       "kể cả khi ngày sai nằm trước kỳ. Dấu — nghĩa là chưa có lượt để so. "
                       "Mẫu và khoảng nghỉ thay đổi nên chưa thể kết luận thành thạo. "
                       "Thử lại vào ngày khác trước khi nghe lời giải, rồi đối chiếu cùng mức.")
            missed = [r for r in report.ear_days if r.first_pass < r.days]
            if missed:
                target = st.selectbox("Chủ đề có lượt đầu chưa đạt", list(dict.fromkeys(r.topic for r in missed)))
                st.button("Luyện lại chủ đề này", on_click=open_review, args=(target,))
                st.caption("Lượt mới dùng mức thích ứng hiện tại của chủ đề.")

    st.subheader("Tiến độ tích lũy theo lĩnh vực")
    st.caption("Bảng dùng toàn bộ lịch sử. Mỗi bài chỉ được đếm một lần trong từng cột. "
               "Câu đúng tính theo đáp án mới nhất trên số bài đã trả lời.")
    st.dataframe([{"Lĩnh vực": row.area, "Bài": row.lessons, "Đã đọc": row.studied,
                   "Đã thực hành": row.practiced, "Câu đúng": f"{row.correct}/{row.answered}" if row.answered else "—",
                   "Có đánh giá": row.reviewed, "Có bản tự làm": row.independent,
                   "Đã xác nhận": row.confirmed} for row in report.areas], hide_index=True)
    st.caption("Đã đọc và thực hành do bạn tự đánh dấu. Một bản được đánh giá tự làm chưa đủ để xác nhận "
               "thành thạo. Cần hai phiên bản độc lập và xác nhận có minh chứng.")
    pending = {key: "Câu hỏi cần ôn" for row in report.areas for key in row.revisit}
    if report.practical:
        st.subheader("Đánh giá thực hành qua các phiên bản")
        st.caption("Tích lũy mọi dự án theo thứ tự lưu bản xuất. Hai cột trước bỏ qua bản sao đã nhận diện. "
                   "Mức tự đánh giá có thể thay đổi theo độ khó của dự án.")
        st.dataframe([{"Bài": BY_ID[r.skill].title, "Thực hiện trước": r.previous_execution,
                       "Thực hiện mới": r.execution, "Giải thích trước": r.previous_explanation,
                       "Giải thích mới": r.explanation, "Bản trùng": r.copies,
                       "Thiếu mã": r.unverified, "Hướng tiếp theo": r.focus}
                      for r in report.practical], hide_index=True)
        for row in report.practical:
            if row.needs_practice or not row.confirmed:
                pending[row.skill] = (pending[row.skill]+" · " if row.skill in pending else "")+row.focus
    for row in report.areas:
        for key in row.awaiting_review:
            pending[key] = "Cần ôn và bổ sung đánh giá" if key in pending else "Cần bổ sung đánh giá"
    if pending:
        skill = st.selectbox("Bài cần xem lại", list(pending),
                             format_func=lambda key: f"{BY_ID[key].title} · {pending[key]}")
        st.write(BY_ID[skill].assessment)
        detail = next((r for r in report.practical if r.skill == skill), None)
        if detail:
            st.info(detail.action)
        st.button("Mở bài cần xem lại", on_click=open_task, args=(skill,))
    else:
        st.caption("Chưa có câu sai hoặc bài đã đánh dấu thực hành nhưng thiếu đánh giá.")
    st.subheader("Ôn kiến thức trong kỳ")
    if report.quizzes:
        st.dataframe([{"Bài": BY_ID[row.skill].title, "Ngày trả lời": row.days,
                       "Không sai": row.clean, "Sửa đúng trong ngày": row.corrected,
                       "Cuối ngày còn sai": row.unresolved,
                       "Ngày ôn không sai / ngày ôn": f"{row.clean_repeats}/{row.repeats}" if row.repeats else "—"}
                      for row in report.quizzes], hide_index=True)
        st.caption("Mỗi bài tính một lượt mỗi ngày. Ngày ôn là ngày trả lời sau ngày đầu đã ghi, "
                   "kể cả nếu ngày đầu ở ngoài kỳ. Đáp án không sai chưa chứng minh khả năng thực hành. "
                   "Thử lại bài tập với một bản thu khác rồi lưu minh chứng.")
    else:
        st.caption("Chưa có câu trả lời ghi ngày trong kỳ này. Đáp án cũ chỉ được tính ở bảng tích lũy.")
    st.download_button("Tải hồ sơ tiến độ JSON", json.dumps(asdict(report), ensure_ascii=False, indent=2),
                       "tien-do.json", "application/json", on_click="ignore")


def practice_page(path: Path) -> None:
    render_page_header("Bài tập và tiến độ kỹ năng", "Xem checklist và bằng chứng thực hành của từng kỹ năng.", "LỘ TRÌNH HỌC TẬP", "learn")
    if st.radio("Chế độ xem", ["Theo kỹ năng", "Hồ sơ học tập"], horizontal=True,
                key="practice_view") == "Hồ sơ học tập":
        report_panel(path)
        return
    entries = load_progress(path)
    practical = practice_evidence(path)
    choices = responses(path)
    reviews = review_schedule(path)
    today = datetime.now(LOCAL_ZONE).date()
    stage = st.selectbox("Lọc bài", ["Tất cả","Có thể luyện","Đã có bản đánh giá","Đã xác nhận thành thạo",
                                     "Câu hỏi cần ôn","Đến lịch ôn kiến thức","Đã thực hành, chưa có đánh giá",
                                     "Cần luyện lại theo đánh giá", "Cần thêm lần luyện độc lập",
                                     "Có hai bản để đối chiếu"])
    ready = {s.id for s in SKILLS if all(entries.get(p,LessonProgress()).steps == 3 for p in s.prerequisites)}
    rows = []
    for skill in SKILLS:
        detail = practical.get(skill.id)
        total, independent, confirmed = (detail.versions, detail.independent, detail.confirmed) if detail else (0, 0, False)
        if stage == "Cần luyện lại theo đánh giá" and not (detail and detail.needs_practice):
            continue
        if stage == "Cần thêm lần luyện độc lập" and not (detail and not detail.needs_practice and independent == 1 and not confirmed):
            continue
        if stage == "Có hai bản để đối chiếu" and not (independent >= 2 and not confirmed):
            continue
        entry = entries.get(skill.id, LessonProgress())
        review = reviews.get(skill.id)
        if stage == "Đến lịch ôn kiến thức" and (not review or review.due > today):
            continue
        if stage == "Câu hỏi cần ôn" and choices.get(skill.id, CHECKS[skill.id].answer) == CHECKS[skill.id].answer:
            continue
        if stage == "Đã thực hành, chưa có đánh giá" and (not entry.practiced or total):
            continue
        if stage == "Có thể luyện" and skill.id not in ready:
            continue
        if stage == "Đã có bản đánh giá" and not total:
            continue
        if stage == "Đã xác nhận thành thạo" and not confirmed:
            continue
        rows.append({"Kỹ năng":skill.title, "Mức":skill.level, "Checklist":f"{entry.steps}/3",
                     "Đã đọc":entry.studied, "Đã thực hành":entry.practiced, "Đã tự kiểm tra":entry.reviewed,
                     "Câu hỏi kiến thức": ("Chưa làm" if skill.id not in choices else
                                          "Đúng" if choices[skill.id] == CHECKS[skill.id].answer else "Cần ôn"),
                     "Ngày ôn kiến thức":review.due.isoformat() if review else "",
                     "Số ngày trả lời":review.days if review else 0,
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
        if skill.id in practical:
            st.info(practical[skill.id].action)
        st.write(skill.assignment)
        st.caption(skill.assessment)

        def open_lesson() -> None:
            st.session_state["selected_skill"] = skill.id
            st.session_state["page"] = "Cây kỹ năng"

        st.button("Mở bài và ghi minh chứng", on_click=open_lesson)
