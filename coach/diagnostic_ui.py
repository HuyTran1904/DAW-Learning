from pathlib import Path

import streamlit as st

from .curriculum import BY_ID
from .diagnostic import DOMAINS, practice_start
from .lesson_checks import CHECKS, responses, save_response
from .planner_ui import open_task
from .progress import load_progress


def select_domain(skill: str) -> None:
    st.session_state["diagnostic_domain"] = skill


def diagnostic_page(path: Path) -> None:
    st.title("Khảo sát kiến thức")
    st.write("Mỗi lĩnh vực có một câu lấy từ Cây kỹ năng. Bạn có thể dừng sau từng câu và tiếp tục ở phiên sau.")
    saved = responses(path)
    remaining = [skill for skill in DOMAINS if skill not in saved]
    answered = len(DOMAINS) - len(remaining)
    st.progress(answered / len(DOMAINS), text=f"Đã trả lời {answered}/{len(DOMAINS)} câu")
    st.session_state.setdefault("diagnostic_domain", remaining[0] if remaining else next(iter(DOMAINS)))
    selected = st.selectbox("Lĩnh vực muốn kiểm tra", list(DOMAINS), format_func=DOMAINS.__getitem__,
                            key="diagnostic_domain")
    check = CHECKS[selected]
    options = sorted((check.answer, check.alternative))
    with st.form(f"diagnostic-{selected}"):
        choice = st.radio(check.question, options,
                          index=options.index(saved[selected]) if saved.get(selected) in options else None)
        if st.form_submit_button("Lưu câu trả lời"):
            if choice is None:
                st.info("Chọn một đáp án trước khi lưu.")
            else:
                save_response(path, selected, choice)
                st.rerun()
    if selected in saved:
        if saved[selected] == check.answer:
            st.success("Đáp án đã lưu đúng.")
        else:
            st.info(f"Đáp án cần ôn. Câu trả lời đúng là “{check.answer}”.")
        st.write(check.explanation)
        if remaining:
            st.button("Câu chưa làm tiếp theo", on_click=select_domain, args=(remaining[0],))
    if answered:
        st.subheader("Bài nên thử tiếp")
        st.caption("Mỗi kết quả chỉ phản ánh một câu kiến thức. Mở bài, nghe demo và thử thao tác trong DAW để kiểm tra kỹ năng thực hành.")
        progress = load_progress(path)
        gaps = [skill for skill in DOMAINS if skill in saved and saved[skill] != CHECKS[skill].answer]
        if gaps:
            for skill in gaps:
                start = practice_start(skill, progress)
                reason = f"Câu cần ôn thuộc bài {BY_ID[skill].title}."
                if start != skill:
                    reason += f" Bắt đầu với bài tiên quyết {BY_ID[start].title}."
                st.write(reason)
                st.button(f"{DOMAINS[skill]} · Mở {BY_ID[start].title}", key=f"diagnostic-open-{skill}",
                          on_click=open_task, args=(start,))
        else:
            st.write("Các câu đã trả lời đều đúng. Chọn bài thực hành theo quỹ thời gian trong Lịch học ngày.")
