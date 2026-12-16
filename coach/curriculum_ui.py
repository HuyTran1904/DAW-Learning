from datetime import datetime
import json
from pathlib import Path
import sqlite3
from textwrap import wrap

import streamlit as st
from .ui.components import card_grid, render_badges, render_item_card, render_page_header, render_task_card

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
        st.button(skill.title, key=f"open_{skill.id}", on_click=navigate, args=(skill.id,),
                  use_container_width=True)


def skill_graph(selected: str, progress: dict[str, LessonProgress]) -> None:
    done = {key for key, record in progress.items() if record.steps == 3}
    statements = [
        'graph [bgcolor="transparent", pad=.12, nodesep=.16, ranksep=.38]',
        'node [shape=box, style="rounded,filled", fillcolor="#151C2F", fontcolor="#F1F5F9", '
        'fontname="Be Vietnam Pro", fontsize=15, margin=".1,.07"]',
        'edge [color="#64748B", arrowsize=.7, penwidth=1.2]',
    ]
    for skill in SKILLS:
        label = json.dumps("\n".join(wrap(skill.title, width=21)), ensure_ascii=False)
        if skill.id in done:
            color = "#10B981"
        elif set(skill.prerequisites) <= done:
            color = "#22D3EE"
        else:
            color = "#475569"
        penwidth = 3 if skill.id == selected else 1.5
        statements.append(f'{skill.id} [label={label}, color="{color}", penwidth={penwidth}]')
        statements.extend(f"{parent} -> {skill.id}" for parent in skill.prerequisites)
    st.graphviz_chart("digraph { " + "; ".join(statements) + " }", use_container_width=True)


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
    with render_item_card("skill-checklist-summary"):
        st.caption(f"Bài này: {saved.steps}/3 bước · Toàn lộ trình: {complete}/{len(SKILLS)} bài đã hoàn tất checklist.")


def curriculum_page(path: Path) -> None:
    render_page_header("Cây kỹ năng", "Chọn kỹ năng để mở bài học và bài thực hành.", "LỘ TRÌNH HỌC TẬP", "learn")
    priorities = st.container()
    progress = {}
    try:
        progress = load_progress(path)
        courses = mappings(path)
    except sqlite3.Error:
        courses = None
    with render_item_card("skill-graph", "Sơ đồ kỹ năng"):
        render_badges(("Hoàn tất checklist", "emerald"), ("Sẵn sàng", "cyan"), ("Chưa mở", "slate"))
        st.caption("Bắt đầu với Đường đi tín hiệu. Mũi tên dẫn từ bài nên học trước tới bài sử dụng kiến thức đó. Viền đậm đánh dấu bài đang xem.")
        selected = st.selectbox("Khám phá kỹ năng", list(BY_ID), format_func=lambda key: BY_ID[key].title,
                                key="selected_skill")
        st.html('<p class="graph-scroll-note">Cuộn ngang trong sơ đồ để xem các nhánh.</p>')
        graph = st.container()
    current = BY_ID[selected]
    with render_item_card("selected-skill"):
        render_badges((current.level, "violet"))
        st.subheader(current.title)
        st.write(current.objective)
        if courses is not None:
            resources = [(lesson, resource, due) for lesson, skill_id, resource, due in courses if skill_id == selected]
            for column, (index, (lesson, resource, due)) in card_grid(list(enumerate(resources)), 2):
                with column, render_item_card(f"course-resource-{index}", lesson, resource or ""):
                    if due:
                        st.caption(due)
    for column, (key, title, description) in card_grid((
        ("assignment", "Bài thực hành", current.assignment),
        ("assessment", "Tự kiểm tra", current.assessment),
    ), 2):
        with column:
            render_item_card(key, title, description)
    before, after = st.columns(2)
    with before, render_item_card("skill-before", "Nên học trước"):
        if current.prerequisites:
            links([BY_ID[key] for key in current.prerequisites])
        else:
            st.write("Có thể bắt đầu từ bài này.")
    with after, render_item_card("skill-after", "Bài dùng kỹ năng này"):
        successors = next_skills(selected)
        if successors:
            links(successors)
        else:
            st.write("Đây là bài cuối trong lộ trình hiện tại.")
    if courses is None:
        st.error("Không thể mở nhật ký học tập trong practice.sqlite3.")
    else:
        practice_form(path, current, progress)
        try:
            assessment_panel(path, current)
        except sqlite3.Error:
            st.error("Không thể đọc hoặc ghi đánh giá của bài này.")
        with priorities:
            st.html('<h2 class="section-title">Nên luyện gì tiếp theo</h2>')
            try:
                takes = latest_project_metrics(path)
            except sqlite3.Error:
                takes = []
                st.caption("Chưa đọc được lịch sử dự án. Gợi ý hiện dựa trên checklist.")
            tasks = prioritize(progress, takes, deadlines(courses),
                               study_day=datetime.now(LOCAL_ZONE).date())
            for column, task in card_grid(tasks):
                skill = BY_ID[task.skill]
                with column, render_task_card(f"priority-{task.skill}", skill.title, task.action, task.reason, skill.level):
                    st.button(skill.title, key=f"priority_{task.skill}", on_click=navigate, args=(task.skill,),
                              use_container_width=True)
            if not tasks:
                render_item_card("priority-complete", description="Các checklist hiện tại đã hoàn tất. Hãy thử áp dụng chúng vào một bản thu mới.")
    with graph:
        skill_graph(selected, progress)
