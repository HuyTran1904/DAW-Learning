import streamlit as st

from .audio import Report
from .tutor import LocalOllama, QuestionProvider, answers, lesson_for, measurements


def tutor_panel(report: Report, model: str, provider: QuestionProvider | None = None) -> None:
    lesson = lesson_for(report)
    evidence = measurements(report)
    with st.expander(f"Gia sư thực hành · {lesson.title}"):
        st.write(lesson.observation)
        st.caption(f"Bằng chứng: peak {report.peak:.4g} FS · RMS {report.rms:.4g} FS · {report.rail_hits} mẫu chạm ngưỡng.")
        st.write("**Độ tin cậy.** Kết quả mô tả mẫu đã giải mã. Cần nghe và kiểm tra trong DAW để xác định nguyên nhân.")
        for label, value in (("Nguyên nhân có thể", lesson.cause), ("Ý nghĩa", lesson.importance),
                             ("Cách kiểm tra", lesson.fix), ("Bài tập", lesson.exercise), ("Kiểm chứng", lesson.verify)):
            st.write(f"**{label}.** {value}")
        st.write(lesson.questions[0])
        topics = answers(report)
        topic = st.selectbox("Điều bạn muốn hiểu về bản thu", list(topics))
        st.write(topics[topic])
        if model:
            question = st.text_input("Hỏi bằng lời của bạn", max_chars=500)
            if st.button("Gửi câu hỏi và số đo tới Ollama trên máy", disabled=not question.strip()):
                try:
                    routed = LocalOllama().route(model, question, evidence, list(topics))
                    st.info(topics[routed])
                except ValueError as exc:
                    st.warning(str(exc))
            if st.button("Gửi số đo cho Ollama trên máy để chọn câu hỏi"):
                try:
                    st.info((provider or LocalOllama()).choose(model, evidence, lesson))
                except ValueError as exc:
                    st.warning(str(exc))
        else:
            st.caption("Để bật Ollama, mở Dữ liệu và quyền riêng tư và chọn tên model local.")
