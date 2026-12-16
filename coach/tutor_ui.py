import streamlit as st

from .audio import Report
from .feedback import INSUFFICIENT_EVIDENCE
from .tutor import LocalOllama, QuestionProvider, answers, lesson_for, measurements
from .ui.components import card_grid, render_item_card


def tutor_panel(report: Report, model: str, provider: QuestionProvider | None = None) -> None:
    lesson = lesson_for(report)
    evidence = measurements(report)
    with st.expander(f"Gia sư thực hành · {lesson.title}"):
        with render_item_card("tutor-observation", "Quan sát", lesson.observation):
            st.caption(f"Bằng chứng: peak {report.peak:.4g} FS · RMS {report.rms:.4g} FS · {report.rail_hits} mẫu chạm ngưỡng.")
            st.write("**Độ tin cậy.** Kết quả mô tả mẫu đã giải mã. Cần nghe và kiểm tra trong DAW để xác định nguyên nhân.")
        guidance = (
            ("cause", "Nguyên nhân có thể", lesson.cause),
            ("importance", "Ý nghĩa", lesson.importance),
            ("fix", "Cách kiểm tra", lesson.fix),
            ("exercise", "Bài tập", lesson.exercise),
            ("verify", "Kiểm chứng", lesson.verify),
            ("reflection", "Câu hỏi tự kiểm tra", lesson.questions[0]),
        )
        for column, (key, label, value) in card_grid(guidance):
            with column:
                render_item_card(f"tutor-{key}", label, value)
        topics = answers(report)
        with render_item_card("tutor-topics"):
            topic = st.selectbox("Điều bạn muốn hiểu về bản thu", list(topics))
            st.write(topics[topic])
        if model:
            local = provider or LocalOllama()
            question = st.text_input("Hỏi bằng lời của bạn", max_chars=500)
            if st.button("Gửi câu hỏi và số đo tới Ollama trên máy", disabled=not question.strip()):
                try:
                    routed = local.route(model, question, evidence, list(topics))
                    if routed is None:
                        st.info(f"{INSUFFICIENT_EVIDENCE}. Bạn có thể hỏi về peak, loudness hoặc phân bố phổ.")
                    else:
                        st.info(topics[routed])
                except ValueError as exc:
                    st.warning(str(exc))
            if st.button("Gửi số đo cho Ollama trên máy để chọn câu hỏi"):
                try:
                    st.info(local.choose(model, evidence, lesson))
                except ValueError as exc:
                    st.warning(str(exc))
        else:
            st.caption("Để bật Ollama, mở Dữ liệu và quyền riêng tư và chọn tên model local.")
