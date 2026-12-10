from pathlib import Path

import streamlit as st

from . import assessments, history
from .curriculum import Skill


def assessment_panel(path: Path, skill: Skill) -> None:
    with st.expander("Đánh giá qua các lần thực hành"):
        names = history.projects(path)
        if not names:
            st.caption("Lưu bản thực hành trong Audio Analyzer để đánh giá theo phiên bản.")
            return
        records = assessments.reviews(path, skill.id)
        if records:
            st.dataframe([{"Dự án": r["project"], "Phiên bản": r["version"], "Thực hiện": r["execution"],
                           "Giải thích": r["explanation"], "Minh chứng": r["evidence"]} for r in records],
                         hide_index=True)
        st.write(skill.assessment)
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
