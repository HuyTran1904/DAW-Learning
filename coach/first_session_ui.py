from pathlib import Path

import streamlit as st
from .ab_player import lesson_audio_uri
from .ui.components import render_page_header

from .first_session import LEVELS, STEPS, initial_goal, load_session, profile_minutes, save_session, starter_audio
from .starter_project import project_zip
from .curriculum import BY_ID
from .planner_ui import render_learning_path
from .progress import load_progress


def _choose_goal(path: Path, skill: str) -> None:
    save_session(path, {"target": skill})
    st.session_state["starter_target"] = skill


def first_session_page(path: Path) -> None:
    render_page_header("Buổi học đầu tiên", "Tạo hai ô nhịp, thử thay đổi tiếng kick và nghe lại hai phiên bản.", "Bắt đầu với FL Studio", "learn")
    saved = load_session(path)
    with st.expander("Hồ sơ và mục tiêu", expanded="minutes" not in saved):
        with st.form("starter_profile"):
            profile = {}
            for key, label in (("theory", "Nhạc lý"), ("piano", "Piano / keyboard"), ("daw", "Sử dụng DAW"), ("voice", "Thanh nhạc")):
                level = saved.get(key, "")
                profile[key] = st.selectbox(label, LEVELS, index=LEVELS.index(level) if level in LEVELS else 0)
            for key, label in (("genre", "Thể loại yêu thích"), ("gear", "Thiết bị hiện có"), ("short", "Mục tiêu tuần này"), ("long", "Mục tiêu dài hạn")):
                profile[key] = st.text_input(label, saved.get(key, ""), max_chars=300)
            profile["minutes"] = str(st.number_input("Phút học mỗi ngày", 1, 240, profile_minutes(saved.get("minutes", ""))))
            options = ["", *BY_ID]
            target = saved.get("target", "")
            profile["target"] = st.selectbox(
                "Kỹ năng đích", options, index=options.index(target) if target in BY_ID else 0,
                format_func=lambda key: BY_ID[key].title if key else "Chưa chọn",
                help="Ưu tiên các bài dẫn đến kỹ năng này trong lịch ngày. Chọn Chưa chọn để bỏ ưu tiên.",
                key="starter_target")
            if st.form_submit_button("Lưu hồ sơ"):
                save_session(path, profile)
                saved.update(profile)
                st.success("Đã lưu hồ sơ trên máy.")
    if saved.get("target") in BY_ID:
        render_learning_path(saved["target"], load_progress(path))
    elif "minutes" in saved:
        suggested, reason = initial_goal(saved)
        st.write(f"Gợi ý sau buổi đầu · **{BY_ID[suggested].title}** · {profile_minutes(saved['minutes'])} phút mỗi ngày")
        st.caption(f"{reason} Đây là gợi ý từ hồ sơ tự khai. Hãy thử bài trên dự án mới để kiểm tra. "
                   "Bạn có thể đổi hoặc bỏ mục tiêu trong hồ sơ.")
        st.button("Dùng lộ trình này cho lịch ngày", key="suggested-goal",
                  on_click=_choose_goal, args=(path, suggested))
        render_learning_path(suggested, load_progress(path))
    st.subheader("Từ pattern đến hai bản xuất · khoảng 20 phút")
    with st.expander("WAV thực hành và trợ giúp"):
        st.write("**Dự án mẫu · 120 BPM · 2 ô nhịp**")
        st.caption("Giải nén ZIP, kéo ba WAV trong Tracks vào Playlist từ cùng ô 1. "
                   "Mở Huong-dan.txt để dựng dự án và lưu thành FLP. MIDI dùng để sửa nốt.")
        try:
            kit = project_zip()
        except ImportError:
            st.info("Cập nhật mido theo README để tải dự án MIDI. Bạn vẫn có thể tải từng WAV bên dưới.")
        else:
            st.download_button("Tải dự án mẫu ZIP", kit, "Buoi-01.zip", "application/zip", on_click="ignore")
        st.write("Chưa cài FL Studio? Nghe hai WAV tự tổng hợp ở đây rồi tải xuống để làm hai bước cuối. Bạn có thể dùng và chia sẻ các mẫu này.")
        for revised, name in ((False, "A"), (True, "B")):
            data = starter_audio(revised)
            st.write(f"Bản {name}")
            st.audio(lesson_audio_uri(data), format="audio/wav")
            st.download_button(f"Tải WAV {name}", data, f"Buoi-01-{name}.wav", "audio/wav")
        st.write("Mất tiếng? Phát WAV A để thử đầu ra. Trong FL Studio, kiểm tra Options → Audio settings, thiết bị phát và meter Master. MIDI chưa nhận? Vào Options → MIDI settings, chọn thiết bị Input và bật Enable. Có thể vẽ nốt bằng chuột.")
    done = sum(saved.get(key) == "1" for key, _, _ in STEPS)
    st.progress(done / len(STEPS), text=f"Đã tự đánh dấu {done}/{len(STEPS)} bước")
    with st.form("starter_checklist"):
        changes = {}
        for key, title, instruction in STEPS:
            checked = st.checkbox(title, value=saved.get(key) == "1")
            st.caption(instruction)
            changes[key] = "1" if checked else "0"
        changes["reflection"] = st.text_area("Mốc nghe, bản đã chọn và lý do", saved.get("reflection", ""), max_chars=2000)
        if st.form_submit_button("Lưu buổi học"):
            save_session(path, changes)
            st.rerun()
