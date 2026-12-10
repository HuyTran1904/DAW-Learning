import os

import streamlit as st

from .audio import Report
from .tutor import LocalOllama, QuestionProvider, lesson_for, measurements


def tutor_panel(report: Report, provider: QuestionProvider | None = None) -> None:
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
        model = os.environ.get("COACH_OLLAMA_MODEL", "").strip()
        if model:
            if st.button("Gửi số đo cho Ollama trên máy để chọn câu hỏi"):
                try:
                    st.info((provider or LocalOllama()).choose(model, evidence, lesson))
                except ValueError as exc:
                    st.warning(str(exc))
        else:
            st.caption("Để dùng Ollama, đặt COACH_OLLAMA_MODEL thành tên model đã cài trên máy rồi khởi động lại ứng dụng.")
