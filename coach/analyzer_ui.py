"""Presentation of the Analyzer landing screen."""
from datetime import datetime
import os
from pathlib import Path
import sqlite3
from time import monotonic

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header

from .history import latest_project_metrics
from .audio import MAX_AUDIO_BYTES
from .exports import recent_exports, read_export
from .studio_ui import card, tags


def analyzer_header(formats: list[str]) -> None:
    render_page_header("Audio Analyzer", "Nghe bản xuất của bạn và kiểm tra mức âm, phổ tần cùng hình ảnh stereo.", "STUDIO & PHÂN TÍCH", "studio")
    st.html(tags([*(item.upper() for item in formats), "Tối đa 32 MiB"]))


@st.fragment(run_every=4)
def export_list(folder: Path, formats: list[str]) -> None:
    st.subheader("Bản xuất từ FL Studio")
    st.text(str(folder))
    st.caption("10 tệp mới nhất · Cập nhật mỗi 4 giây. Chờ FL Studio xuất xong trước khi mở.")
    try:
        files = recent_exports(folder, formats)
    except OSError:
        st.session_state.pop("export_seen", None)
        st.warning("Không đọc được thư mục. Kiểm tra ổ đĩa hoặc dùng nút tải tệp ở trên.")
        return
    if not files:
        st.info("Chưa có bản xuất phù hợp. Hãy xuất WAV trực tiếp vào thư mục này.")
    previous = st.session_state.get("export_seen", {})
    now = monotonic()
    seen = {item: previous.get(item, now) for item in files}
    st.session_state.export_seen = seen
    for item in files:
        label, action = st.columns([3, 1], vertical_alignment="center")
        label.text(item.path.name)
        try:
            stamp = datetime.fromtimestamp(item.modified_ns / 1e9).strftime("%d/%m %H:%M:%S")
        except (ValueError, OverflowError, OSError):
            stamp = "Chưa rõ thời gian xuất"
        label.caption(f"{stamp} · {item.size / 2**20:.2f} MiB")
        if item.size > MAX_AUDIO_BYTES:
            action.caption("Vượt 32 MiB")
        elif not item.size or now - seen[item] < 3:
            action.caption("Đang chờ tệp")
        elif action.button("Mở", key=f"export-{item.path.name}-{item.modified_ns}-{item.size}-{item.inode}"):
            try:
                data = read_export(item)
            except OSError:
                st.warning("Tệp đang bị khóa hoặc đã di chuyển. Kiểm tra bản xuất rồi thử lại.")
            except ValueError as exc:
                st.warning(str(exc))
            else:
                st.session_state.export_take = (item.path.name, stamp, data)
                st.rerun()


def analyzer_input(formats: list[str]) -> bytes | None:
    folder = os.environ.get("COACH_EXPORT_DIR")
    if folder and "export_take" in st.session_state:
        name, stamp, data = st.session_state.export_take
        st.text(f"Đang nghe bản xuất {stamp} · {name}")
        st.caption("Đang dùng bản sao trong phiên. Nếu vừa xuất lại, hãy đóng và mở tệp mới.")
        if st.button("Đóng bản xuất"):
            del st.session_state.export_take
            st.rerun()
        return data
    with st.container(key="analyzer-drop"):
        upload = st.file_uploader(f"Chọn bản thu {' / '.join(formats).upper()} mono hoặc stereo", type=formats)
    if upload is not None:
        return upload.getvalue()
    if folder:
        export_list(Path(folder), formats)
    else:
        st.caption("Muốn tự nhận bản xuất từ FL Studio? Chạy start-exports.cmd và chọn thư mục.")
    return None


def open_take(project: str, version: str) -> None:
    st.session_state["page"] = "Lịch sử dự án"
    st.session_state["studio_recent"] = (project, version)


def analyzer_empty(path: Path) -> None:
    st.caption("Chưa có bản thu? Chọn Buổi học đầu tiên ở thanh bên để nghe và tải hai WAV thực hành.")
    items = [
        ("◒", "Mức âm & loudness", "Đọc peak, RMS và loudness tích hợp.", "dBFS · LUFS"),
        ("≋", "Phổ & cân bằng âm sắc", "Xem năng lượng phân bố qua từng dải tần.", "Hz · PSD"),
        ("◫", "Stereo imaging", "Đối chiếu kênh trái, phải và tín hiệu mono.", "L / R"),
        ("♩", "Nhịp & cao độ", "Kiểm tra attack, beat grid và giai điệu đơn âm.", "BPM · Hz"),
    ]
    st.html('<div class="cap-grid">'+''.join(card(*item) for item in items)+'</div>')
    try:
        recent = latest_project_metrics(path)[:3]
    except sqlite3.Error:
        return
    if recent:
        st.subheader("Phân tích gần đây")
        for column, (index, (project, version, _)) in card_grid(list(enumerate(recent))):
            with column, render_item_card(f"recent-take-{index}", project):
                st.button(f"{project} · {version}", key=f"recent-{project}", on_click=open_take,
                          args=(project, version), use_container_width=True)
