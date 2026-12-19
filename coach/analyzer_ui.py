"""Presentation of the Analyzer landing screen."""
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import soundfile as sf
import os
from pathlib import Path
import sqlite3
from time import monotonic

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header

from .history import latest_project_metrics
from .studio_ui import go_to
from .audio import MAX_UPLOAD_BYTES, MAX_UPLOAD_MIB, DIRECT_LIMIT, MAX_SAMPLES, analyze, inspect_audio, Report
from .exports import recent_exports, read_export
from .studio_ui import card, tags


def analyzer_header(formats: list[str]) -> None:
    render_page_header("Audio Analyzer", "Nghe bản xuất của bạn và kiểm tra mức âm, phổ tần cùng hình ảnh stereo.", "STUDIO & PHÂN TÍCH", "studio")
    st.html(tags([*(item.upper() for item in formats), f"Tối đa {MAX_UPLOAD_MIB} MiB"]))
    st.caption("Đo trực tiếp tối đa " + DIRECT_LIMIT + " WAV dài tối đa 5 phút có thể chọn đoạn. "
               "Chỉ lưu số đo và mốc. Bạn cần nạp lại âm thanh khi mở lại.")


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
        if item.size > MAX_UPLOAD_BYTES:
            action.caption(f"Vượt {MAX_UPLOAD_MIB} MiB")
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


@st.dialog("Cách chọn và lưu đoạn")
def _selection_guide() -> None:
    st.write("Chọn độ dài trước, rồi nhập thời điểm bắt đầu tính từ đầu bản gốc. "
             "Nhấn Enter để cập nhật hoặc chọn Nghe đoạn cuối.")
    st.write("Nghe lại và đối chiếu hai mốc trước khi lưu. Khi so A/B, dùng cùng mốc và độ dài.")
    st.info("Ứng dụng lưu số đo và mốc thời gian. Bạn cần nạp lại WAV để nghe trong phiên sau.")
    st.caption("Nhấn Esc để quay lại phần chọn đoạn.")


def analyze_selection(data: bytes) -> tuple[Report, bytes, str]:
    identity = sha256(data).hexdigest()
    info = inspect_audio(data)
    start, duration = 0., None
    if info.needs_selection and info.seconds < .5:
        raise ValueError("Tệp quá ngắn để chọn đoạn. Xuất lại WAV không kèm dữ liệu thừa.")
    if info.needs_selection:
        limit = min(info.seconds, MAX_SAMPLES // (info.channels * info.rate))
        st.info(f"Bản gốc {info.seconds:.3f} s · chỉ đo và phát đoạn đã chọn. LUFS của đoạn không đại diện toàn bài.")
        if st.button("Cách chọn và lưu đoạn"):
            _selection_guide()
        duration = st.number_input("Độ dài đoạn (giây)", .5, float(limit), min(10., float(limit)), .5,
                                   key="length-"+identity)
        latest = max(0., info.seconds-duration)
        if st.button("Nghe đoạn cuối"):
            st.session_state["start-"+identity] = latest
        if st.session_state.get("start-"+identity, 0.) > latest:
            st.session_state["start-"+identity] = latest
        start = st.number_input("Bắt đầu trên bản gốc (giây)", 0., latest, step=.1, key="start-"+identity)
    key = (identity, start, duration)
    cached = st.session_state.get("analysis_current")
    # Keep downstream expander positions stable on cached Streamlit reruns.
    progress_slot = st.container()
    if not cached or cached[0] != key:
        st.session_state.pop("analysis_current", None)
        with progress_slot, st.spinner("Đang đo âm thanh trên máy…"):
            report = analyze(data, start=start, duration=duration)
        clip = None
        if duration is not None:
            out = BytesIO()
            sf.write(out, report.samples, report.rate, format="WAV", subtype="PCM_24")
            clip = out.getvalue()
        st.session_state["analysis_current"] = (key, report, clip)
    _, report, clip = st.session_state["analysis_current"]
    if clip is None:
        st.caption(f"Toàn bài · 0–{info.seconds:.3f} s")
        return report, data, report.mime_type
    end = report.source_start + len(report.samples)/report.rate
    st.write(f"**Đoạn đã chọn** · {report.source_start:.3f}–{end:.3f} s trên bản gốc")
    st.caption("Mốc trong biểu đồ và nhận xét tính từ đầu đoạn. Bản nghe PCM24, đo trên mẫu gốc.")
    if report.peak_location:
        st.caption(f"Đỉnh mẫu trên bản gốc · {report.source_start + report.peak_location[0]/report.rate:.6f} s")
    return report, clip, "audio/wav"


def open_take(project: str, version: str) -> None:
    st.session_state["page"] = "Lịch sử dự án"
    st.session_state["studio_recent"] = (project, version)


def analyzer_empty(path: Path) -> None:
    try:
        recent = latest_project_metrics(path)[:3]
    except sqlite3.Error:
        recent = []
        st.warning("Chưa đọc được lịch sử. Bạn vẫn có thể phân tích âm thanh.")
    st.button("Dùng bản mẫu", on_click=go_to, args=("Phòng học",))
    with st.expander("Các phép đo trong Analyzer"):
        _capabilities()
    if recent:
        st.subheader("Phân tích gần đây")
        for column, (index, (project, version, _)) in card_grid(list(enumerate(recent))):
            with column, render_item_card(f"recent-take-{index}", project):
                st.button(f"{project} · {version}", key=f"recent-{project}", on_click=open_take,
                          args=(project, version), use_container_width=True)


def _capabilities() -> None:
    items = [
        ("◒", "Mức âm & loudness", "Đọc peak, RMS và loudness tích hợp.", "dBFS · LUFS"),
        ("≋", "Phổ & cân bằng âm sắc", "Xem năng lượng phân bố qua từng dải tần.", "Hz · PSD"),
        ("◫", "Stereo imaging", "Đối chiếu kênh trái, phải và tín hiệu mono.", "L / R"),
        ("♩", "Nhịp & cao độ", "Kiểm tra attack, beat grid và giai điệu đơn âm.", "BPM · Hz"),
    ]
    st.html('<div class="cap-grid">'+''.join(card(*item) for item in items)+'</div>')
