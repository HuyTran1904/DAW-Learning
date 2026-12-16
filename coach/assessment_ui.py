from pathlib import Path

import streamlit as st

from .ui.components import render_item_card
from . import assessments, history
from .curriculum import Skill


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
        if confirmed:
            st.success(f"Đã xác nhận thành thạo qua thực hành: {confirmed[0]['rationale']}")
            st.table([{"Dự án": row["project"], "Phiên bản": row["version"],
                       "Minh chứng": row["evidence"]} for row in confirmed])
            if st.button("Thu hồi xác nhận", key=f"revoke_{skill.id}"):
                assessments.revoke_mastery(path, skill.id)
                st.rerun()
        elif len(eligible) >= 2:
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
            st.dataframe([{"Dự án": r["project"], "Phiên bản": r["version"], "Thực hiện": r["execution"],
                           "Giải thích": r["explanation"], "Minh chứng": r["evidence"]} for r in records],
                         hide_index=True)
        with render_item_card("rubric-context", "Điều cần nghe", skill.assessment):
            st.caption("Chấm từng bản sau khi nghe. Để kiểm tra khả năng lặp lại, thử một take mới hoặc ứng dụng vào đoạn nhạc khác.")
            project = st.selectbox("Dự án thực hành", names)
            takes = {r["id"]: r["version"] for r in history.versions(path, project)}
            if not takes:
                return
            take = st.selectbox("Phiên bản để đánh giá", list(takes), format_func=takes.get)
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
