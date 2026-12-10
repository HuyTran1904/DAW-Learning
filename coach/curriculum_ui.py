from datetime import datetime
import json
from pathlib import Path
import sqlite3

import streamlit as st

from .curriculum import BY_ID, SKILLS, Skill, next_skills
from .progress import LessonProgress, load_progress, save_progress
from .history import latest_project_metrics
from .priorities import prioritize
from .assessment_ui import assessment_panel
from .weekly import LOCAL_ZONE
from .course import mappings, deadlines


def navigate(skill_id: str) -> None:
    st.session_state["selected_skill"] = skill_id


def links(skills: list[Skill]) -> None:
    for skill in skills:
        st.button(skill.title, key=f"open_{skill.id}", on_click=navigate, args=(skill.id,))


def practice_form(path: Path, skill: Skill, progress: dict[str, LessonProgress]) -> None:
    saved = progress.get(skill.id, LessonProgress())
    with st.form(f"practice_{skill.id}"):
        st.markdown("**Nhật ký thực hành**")
        resources = st.text_area("Tài liệu của bài", saved.resources, max_chars=4000,
                                 placeholder="Mỗi dòng một bài giảng, đường dẫn hoặc chương sách.")
        studied = st.checkbox("Đã học phần kiến thức", saved.studied)
        practiced = st.checkbox("Đã thực hiện bài tập", saved.practiced)
        reviewed = st.checkbox("Đã tự kiểm tra kết quả", saved.reviewed)
        evidence = st.text_area("Minh chứng và ghi chú", saved.evidence, max_chars=4000,
                                placeholder="Ghi tên dự án, phiên bản đã so sánh và điều bạn nghe thấy.")
        if st.form_submit_button("Lưu tiến độ"):
            entry = LessonProgress(studied, practiced, reviewed, resources, evidence)
            try:
                save_progress(path, skill.id, entry)
            except (sqlite3.Error, ValueError):
                st.error("Chưa lưu được tiến độ. Hãy kiểm tra quyền ghi và thử lại.")
            else:
                progress[skill.id] = saved = entry
                st.success("Đã lưu tiến độ của bài.")
    complete = sum(record.steps == 3 for record in progress.values())
    st.caption(f"Bài này: {saved.steps}/3 bước · Toàn lộ trình: {complete}/{len(SKILLS)} bài đã hoàn tất checklist.")


def curriculum_page(path: Path) -> None:
    st.title("Cây kỹ năng")
    priorities = st.container()
    st.caption("Bắt đầu với Đường đi tín hiệu. Mũi tên dẫn từ bài nên học trước tới bài sử dụng kiến thức đó.")
    selected = st.selectbox("Khám phá kỹ năng", list(BY_ID), format_func=lambda key: BY_ID[key].title,
                            key="selected_skill")
    nodes = []
    edges = []
    for skill in SKILLS:
        label = json.dumps(skill.title, ensure_ascii=False)
        style = ', penwidth=3, color="#52b995"' if skill.id == selected else ""
        nodes.append(f'{skill.id} [label={label}{style}]')
        edges.extend(f"{parent} -> {skill.id}" for parent in skill.prerequisites)
    st.graphviz_chart("digraph { node [shape=box]; " + "; ".join(nodes + edges) + " }")
    current = BY_ID[selected]
    st.subheader(current.title)
    st.caption(current.level)
    st.write(current.objective)
    st.markdown("**Bài thực hành**")
    st.write(current.assignment)
    st.markdown("**Tự kiểm tra**")
    st.write(current.assessment)
    before, after = st.columns(2)
    with before:
        st.markdown("**Nên học trước**")
        if current.prerequisites:
            links([BY_ID[key] for key in current.prerequisites])
        else:
            st.write("Có thể bắt đầu từ bài này.")
    with after:
        st.markdown("**Bài dùng kỹ năng này**")
        successors = next_skills(selected)
        if successors:
            links(successors)
        else:
            st.write("Đây là bài cuối trong lộ trình hiện tại.")
    try:
        progress = load_progress(path)
        courses = mappings(path)
    except sqlite3.Error:
        st.error("Không thể mở nhật ký học tập trong practice.sqlite3.")
    else:
        for lesson, skill_id, resource, due in courses:
            if skill_id == current.id:
                st.text(" · ".join(x for x in (lesson,resource,due) if x))
        practice_form(path, current, progress)
        try:
            assessment_panel(path, current)
        except sqlite3.Error:
            st.error("Không thể đọc hoặc ghi đánh giá của bài này.")
        with priorities:
            st.markdown("**Nên luyện gì tiếp theo**")
            try:
                takes = latest_project_metrics(path)
            except sqlite3.Error:
                takes = []
                st.caption("Chưa đọc được lịch sử dự án. Gợi ý hiện dựa trên checklist.")
            tasks = prioritize(progress, takes, deadlines(courses),
                               study_day=datetime.now(LOCAL_ZONE).date())
            for task in tasks:
                st.button(BY_ID[task.skill].title, key=f"priority_{task.skill}", on_click=navigate, args=(task.skill,))
                st.write(task.action)
                st.caption(task.reason)
            if not tasks:
                st.write("Các checklist hiện tại đã hoàn tất. Hãy thử áp dụng chúng vào một bản thu mới.")
