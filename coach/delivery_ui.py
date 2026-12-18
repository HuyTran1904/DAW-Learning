"""Release worksheet. Uploaded files stay in the current local session."""
import streamlit as st

from .delivery import delivery_kit, identify, manifest, verify


LABELS = {"name": "Tên tệp", "sha256": "SHA-256", "size": "Số byte", "rate": "Tần số lấy mẫu",
          "channels": "Số kênh", "frames": "Số khung mẫu", "container": "Định dạng", "subtype": "Mã hóa"}


def delivery_panel(project: str) -> None:
    with st.expander("Lập và kiểm tra phiếu bàn giao"):
        st.caption("Tệp chỉ dùng trong phiên này. JSON chứa mã SHA-256 và thông tin bạn nhập. "
                   "Lưu riêng phiếu và audio. Bài tập mẫu dùng tên và điều kiện giả lập.")
        st.download_button("Tải bộ bàn giao mẫu", delivery_kit(), "Ban-giao.zip", "application/zip")
        st.caption("Với tệp lớn hơn 32 MiB, dùng python -m coach.delivery_cli trên máy theo mục bàn giao trong README.")
        upload = st.file_uploader("Bản xuất cần kiểm tra", type=["wav", "flac", "mp3"],
                                  key=f"delivery-audio-{project}")
        if upload is None:
            return
        try:
            asset = identify(upload.name, upload.getvalue())
        except ValueError as exc:
            st.error(str(exc))
            return
        st.text(f"{asset.name} · {asset.container} {asset.subtype} · {asset.rate} Hz · "
                f"{asset.channels} kênh · {asset.frames / asset.rate:.3f} giây")
        st.code(asset.sha256, language=None)
        st.caption("Mã trùng chỉ xác nhận dữ liệu trùng với phiếu. Đối chiếu người duyệt, nguồn và "
                   "nghe lại đầu, cuối tệp trước khi giao.")
        action = st.radio("Thao tác với phiếu", ["Đối chiếu JSON", "Lập phiếu mới"], horizontal=True)
        if action == "Đối chiếu JSON":
            sheet = st.file_uploader("Phiếu bàn giao JSON", type=["json"], key=f"sheet-{project}")
            if sheet is None:
                return
            try:
                fields, changes = verify(asset, sheet.getvalue())
            except ValueError as exc:
                st.error(str(exc))
                return
            st.text(f"{fields['project']} · {fields['version']}\nCredit · {fields['credits']}\n"
                    f"Nguồn · {fields['sources']}\nDuyệt · {fields['reviewer']}")
            if fields["project"] != project:
                st.warning("Tên dự án trên phiếu khác hồ sơ đang mở.")
            if changes:
                st.warning("Khác phiếu ở các mục sau. " + ", ".join(LABELS[k] for k in changes))
            else:
                st.success("Tệp khớp mã SHA-256, tên và thông số trên phiếu.")
        else:
            st.text(f"Dự án · {project}")
            values = [st.text_input(label, max_chars=2000, key=f"sheet-{i}-{project}-{asset.sha256}")
                      for i, label in enumerate(("Phiên bản giao", "Credit và vai trò",
                                                 "Mã nguồn và phạm vi sử dụng", "Người duyệt và trạng thái"))]
            if all(v.strip() for v in values):
                st.download_button("Tải phiếu bàn giao JSON", manifest(asset, project, *values),
                                   "delivery.json", "application/json")
            else:
                st.info("Điền đủ bốn mục. Ghi rõ phần còn chờ xác nhận.")
