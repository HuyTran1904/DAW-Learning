import streamlit as st

from .audio import Report
from .analyzer_questions import candidates, explain, resolve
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
            position = report.peak_location
            if position is not None:
                frame, channel = position
                seconds = frame / report.rate
                end = min(len(report.samples) / report.rate, seconds + 1)
                st.write(f"Sample peak xuất hiện lần đầu ở {seconds:.3f} s trên kênh {channel+1}. "
                         f"Nghe từ {max(0, seconds-1):.3f} đến {end:.3f} s rồi kiểm tra cùng đoạn trong Mixer.")
                st.caption("Mốc này xác định biên độ mẫu lớn nhất. Tiếng méo và nguyên nhân cần được kiểm tra bằng tai.")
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
        question = st.text_area("Hỏi bằng lời của bạn", max_chars=500,
                                placeholder="Thử hỏi về peak, LUFS, RMS, phổ, gộp mono hoặc bài tập.")
        matches = candidates(question)
        routed = None
        if model:
            cpu = st.checkbox("Chạy Ollama bằng CPU", value=model.lower() == "qwen2.5:0.5b", key="tutor-cpu")
            local = provider or LocalOllama(cpu_only=cpu)
            if st.button("Gửi câu hỏi và số đo tới Ollama trên máy", disabled=not matches):
                try:
                    routed = local.route(model, question, evidence, list(matches))
                except ValueError as exc:
                    st.warning(str(exc))
        if question.strip():
            guidance = resolve(question, routed)
            st.caption(guidance.source)
            if not guidance.topics:
                st.info(f"{INSUFFICIENT_EVIDENCE}. Hãy thử một câu cụ thể về peak, RMS, LUFS hoặc mono.")
            for item in guidance.topics:
                st.write(f"**{item}**")
                st.info(explain(report, item))
        if model:
            if st.button("Gửi số đo cho Ollama trên máy để chọn câu hỏi"):
                try:
                    st.info(local.choose(model, evidence, lesson))
                except ValueError as exc:
                    st.warning(str(exc))
        else:
            st.caption("Để bật Ollama, mở Dữ liệu và quyền riêng tư và chọn tên model local.")
