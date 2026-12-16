import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import streamlit as st
from .ui.components import render_item_card, render_page_header

from .history import database
from .preferences import model_name, set_model


def settings_page(path: Path) -> None:
    render_page_header("Dữ liệu và quyền riêng tư", "Audio được xử lý trong bộ nhớ trên máy. SQLite lưu số đo, giáo trình, lịch, hồ sơ và đánh giá bạn chủ động lưu.", "HỆ THỐNG", "system")
    with render_item_card("local-storage", "Kho dữ liệu trên máy"):
        st.code(str(path), language=None)
        st.caption("Mô hình local chỉ nhận câu hỏi hoặc số đo khi bạn nhấn nút gửi. Ứng dụng không cần tài khoản hoặc API trả phí.")
    with st.form("local_model"):
        model = st.text_input("Model Ollama trên máy (để trống để tắt)", model_name(path), max_chars=150,
                              placeholder="qwen2.5:0.5b")
        if st.form_submit_button("Lưu tùy chọn gia sư"):
            try:
                set_model(path, model)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.success("Đã lưu tùy chọn.")
    with render_item_card("local-backup", "Sao lưu dữ liệu"):
        if st.button("Tạo bản sao SQLite"):
            with TemporaryDirectory() as folder:
                copy = Path(folder)/"practice.sqlite3"
                target = sqlite3.connect(copy)
                try:
                    with database(path) as conn:
                        conn.backup(target)
                finally:
                    target.close()
                st.download_button("Tải bản sao", copy.read_bytes(), "practice.sqlite3", "application/vnd.sqlite3")
    with st.form("erase_library"):
        text = st.text_input("Để xóa toàn bộ dữ liệu học tập local, nhập XÓA DỮ LIỆU")
        if st.form_submit_button("Xóa thư viện local"):
            if text != "XÓA DỮ LIỆU":
                st.error("Nội dung xác nhận chưa khớp.")
            else:
                erase_library(path)
                st.success("Đã xóa dữ liệu học tập khỏi thư viện hiện tại.")


def erase_library(path: Path) -> None:
    tables = ("grading_reviews","grade_cases","mastery","skill_reviews","listening_reviews","versions","syllabus","portfolio","lesson_progress",
              "practice_days","week_goals","day_budgets","preferences")
    with database(path) as conn:
        existing = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in tables:
            if table in existing:
                conn.execute(f"DELETE FROM {table}")
