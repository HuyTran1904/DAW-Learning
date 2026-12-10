import json
from pathlib import Path
import sqlite3

import streamlit as st

from . import history
from .audio import Report
from .reassessment import reassess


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


def history_page(path: Path) -> None:
    st.title("Lịch sử dự án")
    names = history.projects(path)
    if not names:
        st.info("Phân tích một bản WAV và chọn Lưu kết quả để tạo phiên bản đầu tiên.")
        return
    project = st.selectbox("Dự án", names)
    entries = {row["version"]: row for row in history.versions(path, project)}
    if not entries:
        st.info("Dự án này hiện chưa có phiên bản.")
        return
    names = list(entries)
    selected = st.selectbox("Phiên bản B", names)
    row = entries[selected]
    st.caption(f"Thời điểm lưu (UTC) · {row['saved']}")
    after = json.loads(row["metrics"])
    others = [name for name in names if name != selected]
    if others:
        baseline = st.selectbox("So với phiên bản A", others)
        before = json.loads(entries[baseline]["metrics"])
        st.dataframe(history.compare(before, after), hide_index=True)
        st.caption("B − A là thay đổi từ A sang B. Với LUFS, chênh lệch tính bằng LU; với tỷ lệ năng lượng, bằng điểm phần trăm.")
        title, result = reassess(before, after)
        st.subheader(f"Kiểm tra lại bài tập · {title}")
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
    else:
        st.dataframe([{"Chỉ số": key, "Giá trị": value} for key, value in after.items()], hide_index=True)
        st.caption("Lưu thêm một phiên bản cùng tên dự án để so sánh.")
    st.caption("Ô trống biểu thị giá trị không xác định, kể cả mức dBFS khi tín hiệu bằng 0.")
    confirm = st.checkbox(f"Xác nhận xóa {project} · {selected}", key=f"delete-{row['id']}")
    if st.button("Xóa phiên bản", key="delete_version", disabled=not confirm):
        history.delete(path, row["id"])
        st.rerun()
