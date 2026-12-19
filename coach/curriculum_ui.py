from datetime import datetime
import json
from pathlib import Path
import sqlite3
from textwrap import wrap

import streamlit as st
from .ab_player import lesson_audio_uri
from .ui.components import card_grid, render_badges, render_item_card, render_page_header, render_task_card

from .curriculum import BY_ID, SKILLS, Skill, next_skills
from .first_session import load_session
from .progress import LessonProgress, load_progress, save_progress
from .history import latest_project_metrics
from .priorities import prioritize
from .assessment_ui import assessment_panel
from .assessments import practice_evidence
from .weekly import LOCAL_ZONE, recent_minutes
from .daily_practice import apply_credit
from .course import mappings, deadlines
from .lesson_audio import GUIDES, MASTER_GUIDES, SCORES, STEREO_DEMOS, lesson_demo
from .delivery import delivery_kit
from .lesson_resources import RESOURCES, RUBRIC, workbook
from .lesson_meter import measure_lesson_pair
from .lesson_checks import CHECKS, LESSON_GUIDES, due_quizzes, needs_review, responses, review_schedule, save_response
from .ear_training import TOPICS
from .imitation import LESSONS
from .planner_ui import open_review
from .studio_ui import go_to


def navigate(skill_id: str) -> None:
    st.session_state["selected_skill"] = skill_id


def lesson_meter(demo: bytes, skill_id: str) -> None:
    excerpts = measure_lesson_pair(demo)
    st.markdown("**Đo riêng từng đoạn A/B**")

    def value(number: float | None) -> str:
        return "—" if number is None else f"{number:.2f}"

    st.table([{
        "Đại lượng": name,
        "A": value(first),
        "B": value(second),
    } for name, first, second in (
        ("LUFS tích hợp", excerpts[0].lufs, excerpts[1].lufs),
        ("RMS (dBFS)", excerpts[0].rms_dbfs, excerpts[1].rms_dbfs),
        ("Đỉnh mẫu (dBFS)", excerpts[0].peak_dbfs, excerpts[1].peak_dbfs),
        ("Đỉnh nội suy 4× (dBFS)", excerpts[0].interpolated_dbfs, excerpts[1].interpolated_dbfs),
        ("Crest (dB)", excerpts[0].crest_db, excerpts[1].crest_db),
    )])
    st.caption("Đo trên từng WAV dài 2 giây, bỏ khoảng nghỉ. Nội suy 4× chỉ là ước lượng. "
               "Mở từng tệp trong Analyzer để đối chiếu và đo lại trên toàn bản xuất.")
    for column, clip in zip(st.columns(2), excerpts):
        column.download_button(f"Tải riêng WAV {clip.label}", clip.wav,
                               f"{skill_id}-{clip.label}.wav", "audio/wav")


def knowledge_check(path: Path, skill: Skill, *, in_schedule: bool = False) -> None:
    check = CHECKS[skill.id]
    with st.expander(f"Nghe mẫu và kiểm tra kiến thức · bài khoảng {check.minutes} phút", expanded=in_schedule):
        st.write(GUIDES[check.demo])
        demo = lesson_demo(check.demo)
        preview = demo
        if check.demo in STEREO_DEMOS and st.toggle("Gộp mono để nghe thử", key=f"mono-{skill.id}"):
            preview = lesson_demo(check.demo, mono=True)
            st.caption("Đang nghe trung bình hai kênh. WAV tải về vẫn là stereo.")
        st.audio(lesson_audio_uri(preview), format="audio/wav")
        st.download_button("Tải WAV để thử trong Analyzer hoặc FL Studio", demo,
                           f"{skill.id}-AB.wav", "audio/wav")
        if check.demo in MASTER_GUIDES or skill.id == "mastering":
            lesson_meter(demo, skill.id)
        if check.demo == "octave" or check.demo in SCORES:
            try:
                from .midi_reference import lesson_midi, octave_example
            except ModuleNotFoundError:
                st.caption("Cập nhật môi trường theo README.md để tải MIDI mẫu.")
            else:
                midi = octave_example() if check.demo == "octave" else lesson_midi(check.demo)
                st.download_button("Tải MIDI khớp với WAV", midi, f"{skill.id}-AB.mid", "audio/midi")
                if check.demo in SCORES:
                    st.caption("Nhập vào Piano roll ở 120 BPM. B bắt đầu sau bốn phách rưỡi. Âm sắc tùy nhạc cụ.")
                    from .keyboard_ui import practice_panel
                    practice_panel(check.demo)
                else:
                    st.caption("Trong Analyzer, chọn Cao độ đơn âm → MIDI và nạp tệp .mid này để so hai nốt La.")
        st.caption("Tín hiệu tự tổng hợp. Nghe A từ đầu, B từ 2,25 giây. Thử lại thao tác trên dự án của bạn.")
        options = sorted((check.answer, check.alternative))
        today = datetime.now(LOCAL_ZONE).date()
        review = review_schedule(path).get(skill.id)
        retry = bool(review and review.due <= today and review.last < today)
        saved = None if retry else responses(path).get(skill.id)
        if retry:
            st.info("Đến lịch ôn. Hãy trả lời trước khi xem lại đáp án đã lưu.")
        with st.form(f"quiz-{skill.id}"):
            answer_key = f"quiz-answer-{skill.id}"
            if retry:
                answer_key += f"-review-{today}"
            if saved in options and answer_key not in st.session_state:
                st.session_state[answer_key] = saved
            choice = st.selectbox(check.question, options, index=None, key=answer_key,
                                  placeholder="Chọn câu trả lời")
            if st.form_submit_button("Kiểm tra và lưu"):
                if choice is None:
                    st.info("Chọn một câu trả lời để kiểm tra.")
                else:
                    save_response(path, skill.id, choice)
                    if not in_schedule:
                        st.rerun()
                    # Keep feedback visible even when the answer changes the next scheduled lesson.
                    saved = choice
                    review = review_schedule(path).get(skill.id)
        if saved is not None:
            if saved == check.answer:
                st.success("Lần trả lời đã lưu đúng.")
            else:
                st.info(f"Lần trả lời đã lưu cần ôn lại. Đáp án đúng là “{check.answer}”.")
            st.write(check.explanation)
            if review:
                st.caption(f"Đã trả lời trong {review.days} ngày khác nhau · Lần ôn kế tiếp {review.due:%d/%m/%Y}. "
                           "Làm lại nhiều lần cùng ngày không tăng khoảng ôn.")
        for topic, details in TOPICS.items():
            if details.lesson == skill.id:
                st.button(f"Luyện tai · {topic}", on_click=open_review, args=(topic,))
        for topic, lesson_id in LESSONS.items():
            if lesson_id == skill.id:
                st.button(f"Luyện tai · {topic}", on_click=open_review, args=(topic,))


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
    st.caption("Lưu checklist và ghi chú trước khi chuyển bài để có thể học tiếp.")
    saved = progress.get(skill.id, LessonProgress())
    just_saved = False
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
                just_saved = True
    if just_saved:
        st.button("Về Phòng học", key="after-save-home", on_click=go_to, args=("Phòng học",))
    complete = sum(record.steps == 3 for record in progress.values())
    with render_item_card("skill-checklist-summary"):
        st.caption(f"Bài này: {saved.steps}/3 bước · Toàn lộ trình: {complete}/{len(SKILLS)} bài đã hoàn tất checklist.")


def curriculum_page(path: Path) -> None:
    render_page_header("Cây kỹ năng", "Chọn kỹ năng để mở bài học và bài thực hành.", "LỘ TRÌNH HỌC TẬP", "learn")
    progress = {}
    try:
        progress = load_progress(path)
        courses = mappings(path)
    except sqlite3.Error:
        courses = None
    with st.container(key="skill-chooser"):
        selected = st.selectbox("Khám phá kỹ năng", list(BY_ID), format_func=lambda key: BY_ID[key].title,
                                key="selected_skill")
        with st.expander(f"Toàn bộ {len(BY_ID)} bài · sơ đồ"):
            render_badges(("Hoàn tất checklist", "emerald"), ("Sẵn sàng", "cyan"), ("Chưa mở", "slate"))
            st.caption("Gõ tên trong ô Khám phá kỹ năng để tìm bài. Cuộn ngang bên trong sơ đồ.")
            zoom = st.slider("Phóng to sơ đồ (%)", 100, 250, 100, 25)
            st.html(f"<style>.st-key-skill-chooser [data-testid=stGraphVizChart] svg {{ min-width:{zoom*10}px }}</style>")
            graph = st.container()
    current = BY_ID[selected]
    track = st.container(key="lesson-track")
    with render_item_card("selected-skill"):
        render_badges((current.level, "violet"))
        st.subheader(current.title)
        st.write(current.objective)
        guide = LESSON_GUIDES[selected]
        st.write(guide.theory)
        st.markdown(f"**Thử ngay** · {guide.example}")
        st.markdown(f"**Lỗi thường gặp** · {guide.mistake}")
        resource = RESOURCES[selected]
        st.markdown(f"**Minh chứng cần giữ** · {resource.evidence}")
        with st.expander("Tài liệu thực hành và tiêu chí hoàn thành"):
            st.write(RUBRIC)
            st.write(resource.title)
            st.write(resource.note)
            if resource.url:
                st.link_button("Mở tài liệu gốc ngoài Studio", resource.url)
            st.download_button("Tải sổ thực hành theo lộ trình", workbook(selected),
                               f"Lo-trinh-{selected}.md", "text/markdown")
        if not resource.url:
            st.download_button("Tải bộ bàn giao mẫu", delivery_kit(), "Ban-giao.zip", "application/zip")
            st.caption("Giải nén, đọc sources.txt và mở Portfolio trong một hồ sơ đã lưu. "
                       "Dùng mục Lập và kiểm tra phiếu bàn giao để so delivery.json với mix-A.wav và mix-B.wav.")
        if courses is not None:
            resources = [(lesson, resource, due) for lesson, skill_id, resource, due in courses if skill_id == selected]
            for column, (index, (lesson, resource, due)) in card_grid(list(enumerate(resources)), 2):
                with column, render_item_card(f"course-resource-{index}", lesson, resource or ""):
                    if due:
                        st.caption(due)
    quiz = st.container()
    for column, (key, title, description) in card_grid((
        ("assignment", "Bài thực hành", current.assignment),
        ("assessment", "Tự kiểm tra", current.assessment),
    ), 2):
        with column:
            render_item_card(key, title, description)
    if selected in ("sevenths", "voice_leading"):
        from .cadence_ui import cadence_panel
        cadence_panel()
    if selected in ("vocal_comp", "vocal_edit"):
        from .vocal_comp_ui import vocal_panel
        vocal_panel()
    if selected == "sound_design":
        from .synth_ui import synth_panel
        synth_panel()
    if selected == "groove":
        from .beat_lab_ui import beat_panel
        beat_panel()
    before, after = st.columns(2)
    with before, render_item_card("skill-before", "Nên học trước"):
        if current.prerequisites:
            links([BY_ID[key] for key in current.prerequisites])
        else:
            st.write("Có thể bắt đầu từ bài này.")
    with after, render_item_card("skill-after", "Bài dùng kỹ năng này"):
        successors = next_skills(selected)
        if successors:
            links(successors[:3])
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
        with st.container(key="next-lessons"):
            st.html('<h2 class="section-title">Nên luyện gì tiếp theo</h2>')
            try:
                takes = latest_project_metrics(path)
            except sqlite3.Error:
                takes = []
                st.caption("Chưa đọc được lịch sử dự án. Gợi ý hiện dựa trên checklist.")
            today = datetime.now(LOCAL_ZONE).date()
            tasks = prioritize(progress, takes, deadlines(courses), study_day=today,
                               quiz_review=needs_review(path), scheduled=due_quizzes(path, today),
                               target=load_session(path).get("target", ""), practice=practice_evidence(path))
            tasks = apply_credit(tasks, recent_minutes(path, today), today)
            for column, task in card_grid(tasks):
                skill = BY_ID[task.skill]
                with column, render_task_card(f"priority-{task.skill}", skill.title, task.action, task.reason, skill.level):
                    st.button(skill.title, key=f"priority_{task.skill}", on_click=navigate, args=(task.skill,),
                              use_container_width=True)
            if not tasks:
                render_item_card("priority-complete", description="Các checklist hiện tại đã hoàn tất. Hãy thử áp dụng chúng vào một bản thu mới.")
    with track:
        saved = progress.get(selected, LessonProgress())
        steps = (("Học lý thuyết", saved.studied), ("Thực hành", saved.practiced), ("Tự kiểm tra", saved.reviewed))
        st.html('<div class="lesson-steps">' + "".join(
            f'<span class="{"done" if checked else ""}"><b>{"✓" if checked else n}</b>{title}</span>'
            for n, (title, checked) in enumerate(steps, 1)) + "</div>")
    with graph:
        skill_graph(selected, progress)
    try:
        with quiz:
            knowledge_check(path, current)
    except sqlite3.Error:
        st.error("Chưa đọc hoặc lưu được kết quả câu hỏi. Hãy kiểm tra quyền truy cập SQLite.")
