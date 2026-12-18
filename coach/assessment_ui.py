from pathlib import Path

import streamlit as st

from .ui.components import render_item_card
from . import assessments, history
from .curriculum import Skill
from .version_ui import pair_panel


def assessment_panel(path: Path, skill: Skill) -> None:
    with st.expander("Đánh giá qua các lần thực hành"):
        names = history.projects(path)
        if not names:
            st.caption("Lưu bản thực hành trong Audio Analyzer để đánh giá theo phiên bản.")
            return
        records = assessments.reviews(path, skill.id)
        confirmed = assessments.mastery_evidence(path, skill.id)
        eligible = {r["take"]: f"{r['project']} · {r['version']}" for r in records
                    if r["execution"] == r["explanation"] == assessments.RATINGS[-1]}
        distinct = {r["digest"] or r["take"] for r in records if r["take"] in eligible}
        if len(distinct) < len(eligible):
            st.warning("Có phiên bản trùng tín hiệu. Các bản sao chỉ tính một lần khi xét khả năng lặp lại.")
        if any(r["digest"] is None for r in records):
            st.caption("Một số bản cũ thiếu mã đối chiếu. Hãy nghe lại và kiểm tra chúng thuộc hai lần luyện riêng.")
        if confirmed:
            st.success(f"Đã xác nhận thành thạo qua thực hành: {confirmed[0]['rationale']}")
            st.table([{"Dự án": row["project"], "Phiên bản": row["version"],
                       "Minh chứng": row["evidence"]} for row in confirmed])
            if st.button("Thu hồi xác nhận", key=f"revoke_{skill.id}"):
                assessments.revoke_mastery(path, skill.id)
                st.rerun()
        elif len(distinct) >= 2:
            with st.form(f"confirm_{skill.id}"):
                attempts = st.multiselect("Hai bản thu từ hai lần luyện riêng biệt", list(eligible),
                                          format_func=eligible.get, max_selections=2)
                why = st.text_input("Minh chứng có thể lặp lại kỹ năng", max_chars=2000)
                if st.form_submit_button("Xác nhận thành thạo"):
                    if len(attempts) != 2 or not why.strip():
                        st.error("Chọn hai bản và ghi minh chứng trước khi xác nhận.")
                    else:
                        try:
                            assessments.confirm_mastery(path, skill.id, *attempts, why)
                        except ValueError as exc:
                            st.error(str(exc))
                        else:
                            st.rerun()
        if records:
            status = assessments.practice_evidence(path)[skill.id]
            st.write(f"**{status.focus}** · {status.reason}")
            st.info(status.action)
            st.caption("So hai lần luyện ở cùng mức nghe và ghi một mốc để kiểm tra lại. "
                       "Hai tín hiệu khác nhau vẫn có thể cùng xuất từ một lần thu.")
            st.dataframe([{"Dự án": r["project"], "Phiên bản": r["version"], "Thực hiện": r["execution"],
                           "Giải thích": r["explanation"], "Minh chứng": r["evidence"]} for r in records],
                         hide_index=True)
        with render_item_card("rubric-context", "Điều cần nghe", skill.assessment):
            st.caption("Chấm từng bản sau khi nghe. Để kiểm tra khả năng lặp lại, thử một take mới hoặc ứng dụng vào đoạn nhạc khác.")
            recent = records[0]["project"] if records else None
            project = st.selectbox("Dự án thực hành", names, index=names.index(recent) if recent in names else 0,
                                   key=f"assessment-project-{skill.id}")
            rows = {r["id"]: r for r in history.versions(path, project)}
            takes = {i: r["version"] for i, r in rows.items()}
            if not takes:
                return
            take = st.selectbox("Phiên bản để đánh giá", list(takes), format_func=takes.get,
                                key=f"assessment-version-{skill.id}-{project}")
        previous = next((r for r in records if r["take"] == take), None)
        levels = assessments.RATINGS
        with st.form(f"rubric_{skill.id}_{take}"):
            execution = st.radio("Thực hiện được bài tập", levels, index=levels.index(previous["execution"]) if previous else None)
            explanation = st.radio("Giải thích và kiểm chứng được lựa chọn", levels,
                                   index=levels.index(previous["explanation"]) if previous else None)
            evidence = st.text_area("Mốc nghe, quan sát và điều muốn thử lần sau", previous["evidence"] if previous else "",
                                    max_chars=2000)
            if st.form_submit_button("Lưu đánh giá"):
                try:
                    assessments.save(path, skill.id, take, execution, explanation, evidence)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    st.rerun()
        if previous and st.button("Xóa đánh giá của phiên bản này", key=f"remove_rubric_{skill.id}_{take}"):
            assessments.remove(path, skill.id, take)
            st.rerun()
    earlier = [r for r in records if r["take"] in rows and r["take"] < take]
    if not earlier or not st.checkbox("Nghe lại với bản đã đánh giá trước", key=f"compare-{skill.id}-{take}"):
        return
    options = {r["take"]: r for r in earlier}
    first = st.selectbox("Bản A đã đánh giá", list(options), format_func=takes.get,
                         key=f"previous-{skill.id}-{take}")
    st.write(f"**Bản B đang đánh giá** · {takes[take]}")
    for label, record in (("A", options[first]), ("B", previous)):
        if record:
            st.text(f"{label} · {record['execution']} / {record['explanation']} · {record['evidence']}")
    st.caption("Chọn hai lần xuất cùng đoạn. Ghi mốc trên B rồi quay lại phần đánh giá để mô tả cách kiểm tra. "
               "Ghi chú thuộc phiên bản và không tự thay đổi mức đánh giá.")
    saved = st.session_state.get("note_saved")
    if saved and saved[0] == take:
        st.session_state.pop("note_saved")
        st.success("Đã ghi mốc nghe vào bản B.")
    with history.database(path) as conn:
        cues = conn.execute("SELECT seconds,note FROM version_notes WHERE version_id=? ORDER BY seconds",
                            (take,)).fetchall()
    for seconds, note in cues:
        st.text(f"B · {seconds:.3f} s · {note}")
    pair_panel(path, rows[first], rows[take])
