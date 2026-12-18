import json
from pathlib import Path
import sqlite3

import streamlit as st
from .ui.components import render_item_card, render_page_header
from streamlit.components.v1 import html

from . import history
from .version_notes import delete_note, excerpt, project_notes, save_note
from .ab_player import loop_html
from .audio import Report, analyze
from .grade_cases import digest, stored
from .reference import matching_gains
from .reassessment import reassess
from .mono_check import describe_mono
from .version_ui import history_trend, pair_panel, point_panel


def save_form(path: Path, report: Report) -> None:
    with st.form("save_version"):
        st.subheader("Lưu phiên bản")
        project = st.text_input("Tên dự án", max_chars=100)
        version = st.text_input("Phiên bản", placeholder="Ví dụ: V1", max_chars=100)
        if st.form_submit_button("Lưu kết quả"):
            try:
                history.save(path, project, version, report)
            except ValueError as exc:
                st.error(str(exc))
            except sqlite3.Error:
                st.error("Không thể ghi vào cơ sở dữ liệu. Hãy kiểm tra quyền ghi và thử lại.")
            else:
                st.success(f"Đã lưu {project.strip()} · {version.strip()}.")


def grading_history(cases: list[dict]) -> None:
    st.subheader("Lượt chấm và bài luyện tiếp theo")
    case = st.selectbox("Lượt chấm", cases, format_func=lambda item:item["take"], key="history_take")
    grade = case["grade"]
    revision = case["revision"]
    summary, next_step = st.columns(2, gap="small")
    with summary, render_item_card("history-grade", "Ưu tiên nghe lại", grade["priority"]):
        st.caption(case["goal"])
        from .grading_ui import display_grade_context
        st.caption(grade["limitation"])
        display_grade_context(grade)
        st.write("**Thao tác đã đề xuất**")
        st.text(grade["action"])
        if case["skill"] == "mastering":
            from .grading_ui import display_master
            display_master(grade["measurements"], revision["measurements"] if revision else None)
        if revision:
            if case["skill"] == "mixing" and "mono_check" in revision["measurements"]:
                st.text("Bản B cùng mốc · "+describe_mono(revision["measurements"]["mono_check"]))
                st.caption(grade["check"])
            if case["skill"] == "arrangement" and "section_rms" in revision:
                from .grading_ui import display_sections
                display_sections(grade["measurements"], revision["section_rms"])
            if "stem_recheck" in revision:
                from .grading_ui import display_recheck
                display_recheck(case["skill"], grade, revision["stem_recheck"]["measurements"])
            st.write("**Lựa chọn sau khi nghe**")
            st.text(revision.get("choice") or "Chưa ghi lựa chọn")
            if case["reflection"]:
                st.text(case["reflection"])
    with next_step, render_item_card("history-practice", "Luyện tiếp"):
        if not revision:
            st.text(grade["check"])
        elif revision.get("choice") == "Chưa nghe rõ khác biệt":
            st.text("Nghe lại đúng đoạn ở mức tương đương, đổi A/B và ghi một chi tiết bạn nhận ra.")
            st.text(grade["check"])
        else:
            st.text(grade.get("next_exercise", grade["check"]))
    if not revision:
        return
    with st.expander("Nghe lại cặp WAV gốc"):
        st.caption("Chọn lại WAV từ máy. Bạn vẫn xem được kết quả và ghi chú khi thiếu tệp.")
        reports = []
        for label,expected in (("A",case["inputs"]["mix"]),("B",revision["sha256"])):
            upload = st.file_uploader(f"Bản {label} gốc",type=["wav"],key=f"history-{label}-{expected}")
            if upload:
                data = upload.getvalue()
                if digest(data) != expected:
                    st.warning(f"Bản {label} khác tệp đã lưu mã kiểm tra.")
                    continue
                try:
                    reports.append(analyze(data))
                except ValueError as exc:
                    st.error(str(exc))
                    continue
                st.audio(data,format="audio/wav")
        if len(reports) == 2 and revision.get("aligned"):
            a,b = reports
            loop = revision.get("loop_s") or grade["window_s"]
            common = min(len(r.samples)/r.rate for r in reports)
            start,stop = loop or [0.,common]
            if not 0 <= start < stop <= common:
                st.info("Hai tệp không bao phủ cùng đoạn đã đánh dấu.")
                return
            gains = matching_gains(a,b)
            html(loop_html(a,b,start,gains or (0.,0.),end=min(start+8,stop)),height=95)
            st.caption("Đã cân loudness." if gains else "Phát mức gốc vì thiếu số đo LUFS.")


def note_panel(path: Path, project: str, version: str, version_id: int) -> None:
    with history.database(path) as conn:
        notes = {n["id"]: n for n in project_notes(conn, project) if n["version"] == version}
        signal = conn.execute("SELECT digest FROM version_signals WHERE version_id=?", (version_id,)).fetchone()
    st.subheader("Ghi chú theo thời gian")
    st.caption(f"{version} · Ghi điều bạn nghe được, thay đổi muốn thử và cách nghe lại.")
    saved = st.session_state.pop("note_saved", None)
    if saved and saved[0] == version_id and saved[1] in notes:
        st.session_state[f"cue_{version_id}"] = saved[1]
        st.success("Đã cập nhật ghi chú.")
    selected = None
    if notes:
        def label(key: int) -> str:
            if key == 0:
                return "Thêm ghi chú"
            n = notes[key]
            return f"{n['seconds']:.3f} s · {n['note'][:70]}"

        selected = st.selectbox("Mốc đã lưu", [0, *notes], format_func=label, key=f"cue_{version_id}") or None
    item = notes.get(selected)
    key = f"note_{version_id}_{selected}"
    with st.form(key):
        seconds = st.number_input("Mốc nghe (giây)", min_value=0., value=item["seconds"] if item else 0.,
                                  step=.1, format="%.3f", key=key+"_seconds")
        text = st.text_area("Ghi chú phiên bản", value=item["note"] if item else "", max_chars=4000,
                            key=key+"_text", placeholder="Ví dụ: Kick bị mờ khi 808 vào. Solo hai bè rồi bật lại mix.")
        if st.form_submit_button("Cập nhật ghi chú" if item else "Lưu ghi chú"):
            try:
                with history.database(path) as conn:
                    saved_id = save_note(conn, version_id, seconds, text, selected)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.session_state["note_saved"] = (version_id, saved_id)
                st.rerun()
    if not item:
        return
    if signal:
        with st.expander("Nghe từ mốc đã lưu"):
            st.caption("Chọn lại đúng bản xuất để nghe tối đa 5 giây. Ứng dụng chỉ lưu mã kiểm tra tín hiệu.")
            upload = st.file_uploader("Bản xuất của phiên bản này", type=["wav","flac","mp3"],
                                      key=f"note_audio_{version_id}")
            if upload:
                try:
                    clip = excerpt(analyze(upload.getvalue()), signal[0], item["seconds"])
                except ValueError as exc:
                    st.warning(str(exc))
                else:
                    st.audio(clip, format="audio/wav")
    else:
        st.caption("Bản lưu cũ chưa có mã kiểm tra tín hiệu. Nghe lại mốc này trong DAW.")
    confirmed = st.checkbox("Xác nhận xóa ghi chú này", key=key+"_confirm")
    if st.button("Xóa ghi chú", disabled=not confirmed, key=key+"_remove"):
        with history.database(path) as conn:
            delete_note(conn, version_id, selected)
        st.rerun()


def history_page(path: Path) -> None:
    render_page_header("Lịch sử dự án", "Mở lại các take, số đo và lựa chọn A/B.", "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    with history.database(path) as conn:
        cases = stored(conn)
    if any(c["provenance"] == "synthetic" for c in cases) and not st.checkbox("Hiện cả bài thực hành tổng hợp"):
        cases = [c for c in cases if c["provenance"] != "synthetic"]
    names = sorted(set(history.projects(path)) | {case["project"] for case in cases})
    take = st.session_state.pop("studio_take", None)
    if not names:
        st.info("Phân tích một bản WAV và chọn Lưu kết quả để tạo phiên bản đầu tiên.")
        return
    recent = st.session_state.pop("studio_recent", None)
    if recent and recent[0] in names:
        st.session_state["history_project"] = recent[0]
    project = st.selectbox("Dự án", names, key="history_project")
    graded = [case for case in cases if case["project"] == project]
    if graded:
        if take and recent and recent[0] == project:
            match = next((case for case in graded if case["take"] == take), None)
            if match:
                st.session_state["history_take"] = match
        grading_history(graded)
    entries = {row["version"]: row for row in history.versions(path, project)}
    if not entries:
        if not graded:
            st.info("Dự án này hiện chưa có phiên bản.")
        return
    names = list(entries)
    if recent and recent[1] in names:
        st.session_state["history_version"] = recent[1]
    with render_item_card("history-versions", "Số đo phiên bản"):
        selected = st.selectbox("Phiên bản B", names, key="history_version")
        row = entries[selected]
        st.caption(f"Thời điểm lưu (UTC) · {row['saved']}")
        after = json.loads(row["metrics"])
        if "Source start (s)" in after:
            offset = after["Source start (s)"]
            st.write(f"Đoạn đã chọn · {offset:.3f}–{offset+after['Duration (s)']:.3f} s trên bản gốc {after['Source duration (s)']:.3f} s")
            st.caption("Khi nghe lại, nạp đúng đoạn này. Các mốc đo bên dưới tính từ đầu đoạn.")
        others = [name for name in names if name != selected]
        if others:
            baseline = st.selectbox("So với phiên bản A", others)
            before = json.loads(entries[baseline]["metrics"])
            if before.get("Source start (s)", 0) != after.get("Source start (s)", 0):
                st.warning("Hai bản bắt đầu ở mốc gốc khác nhau. Hãy chọn cùng vùng trước khi kết luận.")
            st.dataframe(history.compare(before, after), hide_index=True)
            st.caption("B − A là thay đổi từ A sang B. Với LUFS, chênh lệch tính bằng LU; với tỷ lệ năng lượng, bằng điểm phần trăm.")
        else:
            st.dataframe([{"Chỉ số": key, "Giá trị": value} for key, value in after.items()], hide_index=True)
            st.caption("Lưu thêm một phiên bản cùng tên dự án để so sánh.")
        st.caption("Ô trống biểu thị giá trị không xác định, kể cả mức dBFS khi tín hiệu bằng 0.")
    if others:
        title, result = reassess(before, after)
        with render_item_card("history-reassessment", f"Kiểm tra lại bài tập · {title}"):
            st.write(result)
        pair = (entries[baseline]["id"], row["id"])
        with st.form(f"review_{pair[0]}_{pair[1]}"):
            note = st.text_area("Nhận xét sau khi nghe A và B", history.review_note(path, *pair),
                                max_chars=4000, placeholder="Bạn sửa gì, nghe thấy gì và chọn giữ phiên bản nào?")
            if st.form_submit_button("Lưu nhận xét"):
                try:
                    history.save_review(path, *pair, note)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    st.success("Đã cập nhật nhận xét cho cặp phiên bản này.")
    note_panel(path, project, selected, row["id"])
    point_panel(after, row["id"])
    history_trend(project, entries)
    if others:
        pair_panel(path, entries[baseline], row)
    with render_item_card("history-remove"):
        st.caption("Xóa phiên bản cũng xóa ghi chú theo thời gian và nhận xét A/B liên quan.")
        confirm = st.checkbox(f"Xác nhận xóa {project} · {selected}", key=f"delete-{row['id']}")
        if st.button("Xóa phiên bản", key="delete_version", disabled=not confirm):
            history.delete(path, row["id"])
            st.rerun()
