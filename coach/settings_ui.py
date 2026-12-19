import json
import sqlite3
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import streamlit as st
from .ui.components import render_item_card, render_page_header

from .history import database
from .first_pilot import FOLLOW_TEMPLATE, EXTENDED_TEMPLATE, evaluate
from .preferences import model_name, set_model
from .restore import inventory
from .tutor import LocalOllama
from .model_check import probe_model
from .question_eval import HEADER, LABELS, Score, counts, offline, parse_cases, raw_model


def checked_backup(path: Path) -> tuple[bytes, dict[str, int]]:
    with TemporaryDirectory() as folder:
        copy = Path(folder)/"practice.sqlite3"
        uri = path.resolve().as_uri()+"?mode=ro"
        with closing(sqlite3.connect(copy)) as target, closing(sqlite3.connect(uri, uri=True)) as conn:
            conn.backup(target)
            counts = inventory(target)
        return copy.read_bytes(), counts


def settings_page(path: Path) -> None:
    render_page_header("Dữ liệu và quyền riêng tư", "Audio được xử lý trong bộ nhớ trên máy. SQLite lưu số đo, mã kiểm tra tín hiệu, ghi chú, giáo trình, lịch, hồ sơ và đánh giá bạn chủ động lưu.", "HỆ THỐNG", "system")
    with render_item_card("local-storage", "Kho dữ liệu trên máy"):
        st.code(str(path), language=None)
        st.caption("Phiên ABX đã lưu gồm ngày lưu, mã phiên, nguồn, chỉ số, chế độ cân mức, mốc, gain và đáp án. "
                   "Bạn có thể tải hoặc xóa từng phiên trong Luyện tai → Lịch sử ABX. Bản sao cũ vẫn giữ dữ liệu tại ngày sao lưu.")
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
    with st.expander("Kiểm tra Ollama trên máy"):
        st.caption("Chỉ kết nối 127.0.0.1. Kiểm tra danh sách không gửi câu hỏi hay audio. "
                   "Phép thử dùng câu hỏi có sẵn và số đo từ sóng sin tạo trên máy.")
        if st.button("Kiểm tra kết nối và danh sách mô hình"):
            st.session_state.pop("detected_models", None)
            try:
                st.session_state["detected_models"] = LocalOllama().installed()
            except ValueError as exc:
                st.warning(str(exc))
        names = st.session_state.get("detected_models")
        if names == []:
            st.info("Đã kết nối Ollama. Chưa tìm thấy mô hình cục bộ. Gia sư offline vẫn hoạt động.")
        elif names:
            selected = st.selectbox("Mô hình muốn thử", names)
            cpu = st.checkbox("Chạy Ollama bằng CPU", value=selected.lower() == "qwen2.5:0.5b", key="probe-cpu")
            if st.button("Thử hai câu hỏi bằng dữ liệu tổng hợp"):
                try:
                    with st.spinner("Đang kiểm tra suy luận trên máy…"):
                        result = probe_model(selected, LocalOllama(cpu_only=cpu))
                except ValueError as exc:
                    st.warning(str(exc))
                else:
                    st.success(f"Đạt cả hai phép thử với {selected}. Mẫu thử có mức {result:.2f} LUFS.")
                    st.caption("Đây là kiểm tra kết nối và chọn chủ đề. Nhập tên mô hình ở trên và lưu nếu muốn sử dụng.")
    with render_item_card("local-backup", "Sao lưu dữ liệu"):
        st.caption("Để khôi phục, dừng máy chủ bằng Ctrl+C rồi mở restore.cmd và chọn bản sao của bạn. "
                   "Thư viện hiện tại sẽ được sao lưu riêng trước khi thay.")
        if st.button("Tạo bản sao SQLite"):
            try:
                with st.spinner("Đang sao lưu và kiểm tra dữ liệu…"):
                    data, counts = checked_backup(path)
            except (OSError, ValueError, sqlite3.Error) as exc:
                st.error(f"Không tạo được bản sao đã kiểm tra. {exc}")
            else:
                st.success("Đã kiểm tra bản sao SQLite.")
                st.caption(" · ".join(f"{name} ({count})" for name, count in counts.items()))
                st.download_button("Tải bản sao", data, "practice.sqlite3", "application/vnd.sqlite3",
                                   on_click="ignore")
    with st.expander("Nghiệm thu buổi đầu dành cho người quan sát"):
        pilot_panel()
    with st.expander("Đánh giá câu hỏi Analyzer"):
        question_panel(names or [])
    with st.expander("Đánh giá gia sư trên 60 câu độc lập"):
        if st.toggle("Mở bộ kiểm tra hành động đầu tiên", key="enable-holdout"):
            independent_panel()
    with st.form("erase_library", clear_on_submit=True):
        st.caption("Thao tác này chỉ xóa thư viện đang mở. Các bản sao tải về và tệp before-restore vẫn còn trên máy.")
        text = st.text_input("Để xóa toàn bộ dữ liệu học tập local, nhập XÓA DỮ LIỆU")
        if st.form_submit_button("Xóa thư viện local"):
            if text != "XÓA DỮ LIỆU":
                st.error("Nội dung xác nhận chưa khớp.")
            else:
                try:
                    erase_library(path)
                except sqlite3.Error:
                    st.error("Không thể xóa toàn bộ thư viện. Kiểm tra quyền ghi và đóng các cửa sổ đang sửa dữ liệu.")
                else:
                    st.success("Đã xóa dữ liệu học tập khỏi thư viện hiện tại.")


def independent_panel() -> None:
    from .goal_eval import HOLDOUT_HEADER, INTENTS, MANUAL_PAGES, evaluate as evaluate_actions
    from .grading_library import index
    from .retrieval_eval import source_catalog

    st.caption("Dùng mã nhóm family riêng cho dev và test. Tập test cần 40 câu có đáp án, "
               "10 câu cần hỏi lại và 10 câu ngoài phạm vi. Khóa SHA-256 trước khi chấm. "
               "Câu hỏi chỉ được xử lý trên máy, không ghi vào thư viện.")
    st.download_button("Tải CSV trống", (",".join(HOLDOUT_HEADER) + "\r\n").encode("utf-8-sig"),
                       "nhan-gia-su.csv", "text/csv", on_click="ignore")
    st.caption("Mã hành động · " + ", ".join(sorted(INTENTS)))
    with closing(sqlite3.connect(":memory:")) as conn:
        index(conn)
        catalog = source_catalog(conn) + "".join(f"manual,{page}\r\n" for page in sorted(MANUAL_PAGES)).encode()
        st.download_button("Tải danh mục ID và mục nguồn", catalog, "nguon-gia-su.csv",
                           "text/csv", on_click="ignore")
        digest = st.text_input("SHA-256 đã khóa", max_chars=64, key="holdout-digest").strip()
        labels = st.file_uploader("CSV đã khóa · tối đa 128 KiB", type=["csv"], key="holdout-labels")
        if not digest or labels is None:
            return
        if labels.getbuffer().nbytes > 128 * 1024:
            st.error("Tệp vượt 128 KiB.")
            return
        try:
            report = evaluate_actions(conn, labels.getvalue(), digest, independent=True)
        except ValueError as exc:
            st.error(str(exc))
            return
    names = {"action": "Hành động đầu tiên", "lesson": "Bài học đầu tiên", "clarify": "Hỏi lại",
             "outside": "Ngoài phạm vi", "fts_first_lesson": "Bài theo nguồn FTS đầu tiên",
             "source_top3": "Nguồn trong ba kết quả đầu"}
    st.table([{"Tiêu chí": names[key], "Đúng / tổng": f"{hits}/{total}" if total else "Chưa đánh giá"}
              for key, (hits, total) in report["counts"].items()])
    for key, description in (("failed_lines", "hành động hoặc bài"), ("source_failed_lines", "nguồn")):
        if report[key]:
            st.warning(f"Đối chiếu {description} ở dòng " + ", ".join(map(str, report[key])))
    st.info("Thử nghiệm · Cần người duyệt kiểm tra cách chia nhóm, nội dung trích dẫn, thao tác và mốc nghe.")
    st.download_button("Tải báo cáo không kèm câu hỏi", json.dumps(report, indent=2).encode(),
                       "ket-qua-gia-su.json", "application/json", on_click="ignore")


def pilot_panel() -> None:
    st.caption("Mỗi dòng là một mã phiên ẩn danh. Dùng nhánh mau hoặc tu_xuat. "
               "Nhập 1 khi đã lưu nhận xét A/B, 0 khi dừng và ghi lý do. Ghi số phút và số lần trợ giúp tại bốn bước.")
    st.caption("Sau 48 giờ, cập nhật phiếu gốc hoặc dùng phiếu riêng. Trên phiếu gốc, để trống nếu chưa đánh giá, "
               "nhập 0 nếu không quay lại, 1 nếu quay lại và ghi 0–3 bước tự làm.")
    st.caption("Mẫu mới nhận giay_nghe_dau tính từ lúc bắt đầu và buoc_dung (bat_dau, tiep_tuc, san_pham, so_sanh). "
               "Để trống nếu chưa quan sát được. Vẫn nhận mẫu cũ.")
    st.download_button("Tải phiếu CSV trống", EXTENDED_TEMPLATE, "buoi-dau.csv", "text/csv", on_click="ignore")
    st.download_button("Tải phiếu theo dõi 48 giờ", FOLLOW_TEMPLATE, "sau-48h.csv", "text/csv", on_click="ignore")
    pilot = st.file_uploader("Phiếu quan sát CSV tối đa 1 MiB", type=["csv"], key="pilot-start")
    if pilot is None:
        return
    data = pilot.getvalue()
    st.caption("Phiếu riêng chỉ gồm phiên có kết quả. Nếu quay lại, điền 1 cho thao tác tự làm, 0 nếu cần giúp "
               "hoặc chưa làm được. Nếu không quay lại, để trống cả ba thao tác.")
    follow = st.file_uploader("Phiếu 48 giờ tùy chọn · tối đa 1 MiB", type=["csv"],
                              key="pilot-follow-"+sha256(data).hexdigest())
    try:
        report = evaluate(data, follow.getvalue() if follow is not None else None)
    except ValueError as exc:
        st.error(str(exc))
        return
    if not report.branches:
        st.info("Chưa có phiên quan sát.")
        return
    st.markdown("**Buổi đầu và lần quay lại**")
    st.dataframe([{k: v for k, v in r.items() if not k.startswith("Trợ giúp ·")} for r in report.branches],
                 hide_index=True)
    st.caption("Tỷ lệ hoàn thành tính cả phiên dừng. Trung vị chỉ tính phiên hoàn thành. "
               "Tỷ lệ quay lại chỉ tính phiên đã có kết quả liên hệ.")
    st.markdown("**Các bước cần trợ giúp**")
    st.dataframe(report.help_by_stage, hide_index=True)
    st.caption("Một phiên có thể cần nhiều lần giúp và có thể dừng trước bước sau. Đối chiếu số phiên với phiếu gốc.")
    if any(row["Có phiếu chi tiết"] for row in report.branches):
        st.markdown("**Tự thực hiện sau 48 giờ**")
        st.dataframe(report.follow_up, hide_index=True)
    else:
        st.info("Chưa có phiếu chi tiết của phiên quay lại. Tổng số bước tự làm chưa cho biết đó là những bước nào.")
    st.caption("Thử lại trên dự án khác. Các nhánh có thể khác thiết bị và kinh nghiệm, chưa đủ để xác nhận thành thạo. "
               "JSON chỉ chứa số tổng hợp, không có mã phiên hoặc lý do dừng. Phiếu không được ghi vào SQLite.")
    st.download_button("Tải báo cáo buổi đầu JSON", report.download(), "buoi-dau.json",
                       "application/json", on_click="ignore")


def erase_library(path: Path) -> None:
    tables = ("grading_reviews","grade_cases","mastery","skill_reviews","listening_reviews","version_notes","version_signals","versions","syllabus","portfolio","lesson_progress",
              "lesson_minutes","practice_days","weekly_targets","week_goals","day_budgets","preferences",
              "first_session","abx_sessions","imitation_results","ear_attempts","quiz_days","lesson_checks")
    with database(path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        existing = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in tables:
            if table in existing:
                conn.execute(f"DELETE FROM {table}")


def question_panel(models: list[str]) -> None:
    st.caption("Mỗi dòng là một câu hỏi có một chủ đề. Nhờ người đánh giá ghi đáp án trước khi xem kết quả. "
               "Dùng outside cho câu ngoài phạm vi. Tránh đưa thông tin cá nhân vào tệp.")
    st.dataframe([{"Mã": code, "Chủ đề": name or "Ngoài phạm vi"} for code, name in LABELS.items()],
                 hide_index=True)
    st.download_button("Tải mẫu câu hỏi Analyzer", HEADER.encode("utf-8-sig"), "analyzer.csv",
                       "text/csv", on_click="ignore")
    file = st.file_uploader("Câu hỏi và nhãn CSV · tối đa 100 câu, 64 KiB", type=["csv"])
    if file is None:
        return
    try:
        cases = parse_cases(file.getvalue())
    except ValueError as exc:
        st.error(str(exc))
        return
    groups = {"Bộ lọc offline": offline(cases)}
    st.caption("Để thử riêng mô hình, kiểm tra danh sách Ollama ở trên. Khi bấm thử, chỉ câu hỏi, "
               "danh sách chủ đề và số đo sóng sin được gửi tới Ollama trên máy. Tối đa 20 câu.")
    if models:
        model = st.selectbox("Mô hình đánh giá câu hỏi", models)
        cpu = st.checkbox("Dùng CPU cho bộ câu hỏi", value=model.lower() == "qwen2.5:0.5b")
        if st.button("Thử riêng Ollama với câu hỏi CSV", disabled=len(cases) > 20):
            try:
                with st.spinner("Đang thử từng câu…"):
                    groups[f"Ollama · {model}"] = raw_model(cases, LocalOllama(cpu_only=cpu), model)
            except ValueError as exc:
                st.warning(str(exc))
    for name, rows in groups.items():
        show_scores(name, rows)
    st.caption("Chỉ tính đúng khi khớp duy nhất chủ đề mong đợi hoặc từ chối đúng. Kết quả đo cách chọn "
               "chủ đề trên bộ này. Kiểm tra lại các dòng sai và thử bộ mới trước khi kết luận.")
    payload = {"format": "analyzer-routing/1", "scores": {k: counts(v) for k, v in groups.items()}}
    st.download_button("Tải thống kê ẩn câu hỏi", json.dumps(payload, ensure_ascii=False, indent=2),
                       "analyzer-routing.json", "application/json", on_click="ignore")


def show_scores(name: str, rows: list[Score]) -> None:
    stats = counts(rows)
    st.write(f"{name} · đúng {stats['correct']}/{stats['total']}")
    st.caption(f"Nhận nhầm {stats['false_accept']} trong {stats['outside']} câu ngoài phạm vi. "
               f"Từ chối nhầm {stats['false_reject']} câu. Sai hoặc thừa chủ đề ở {stats['wrong_topics']} câu.")
    errors = [{"Dòng CSV": r.line, "Cần chọn": r.expected or "Từ chối",
               "Đã chọn": ", ".join(r.predicted) or "Từ chối"} for r in rows if not r.correct]
    if errors:
        st.dataframe(errors, hide_index=True)
