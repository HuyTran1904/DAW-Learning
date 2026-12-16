from dataclasses import asdict
import json
from pathlib import Path

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header

from .history import project_reviews, versions
from .portfolio import Profile, STATUSES, TYPES, catalog, delete_profile, save_profile


def portfolio_page(path: Path) -> None:
    render_page_header("Portfolio", "Theo dõi mục tiêu và bản xuất của từng dự án.", "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    entries = catalog(path)
    create = st.checkbox("Tạo dự án mới", value=not entries)
    if create:
        project = st.text_input("Tên dự án mới", max_chars=100).strip()
        if not project:
            return
        if project in entries:
            st.info("Tên này đã có. Bỏ chọn tạo mới để chỉnh sửa hồ sơ hiện tại.")
            return
    elif entries:
        project = st.selectbox("Dự án", list(entries))
    else:
        st.info("Tạo một dự án hoặc lưu phiên bản trong Audio Analyzer.")
        return
    profile = entries.get(project) or Profile()
    saved = versions(path, project)
    reviews = project_reviews(path, project)
    if saved:
        with render_item_card("portfolio-versions", project):
            st.caption(f"{len(saved)} phiên bản đã phân tích · Mới nhất: {saved[0]['version']}")
            with st.expander("Phiên bản và nhận xét đã lưu"):
                for column, (index, row) in card_grid(list(enumerate(saved))):
                    with column, render_item_card(f"portfolio-version-{index}", row["version"]):
                        st.caption(f"{row['saved']} UTC")
                if reviews:
                    st.markdown("**Nhận xét A/B**")
                for column, (index, review) in card_grid(list(enumerate(reviews)), 2):
                    with column, render_item_card(
                        f"portfolio-review-{index}", f"{review['baseline']} → {review['revision']}", review["note"]
                    ):
                        pass
    with st.form(f"profile_{project}"):
        a, b = st.columns(2)
        kind = a.selectbox("Loại sản phẩm", TYPES, index=TYPES.index(profile.kind))
        status = b.selectbox("Trạng thái", STATUSES, index=STATUSES.index(profile.status))
        genre = st.text_input("Thể loại", profile.genre, max_chars=100)
        bpm = a.number_input("BPM", min_value=0.01, max_value=999.0, value=profile.bpm)
        key = b.text_input("Tông", profile.musical_key, max_chars=50)
        objective = st.text_area("Mục tiêu luyện tập", profile.objective, max_chars=4000)
        refs = st.text_area("Bản tham chiếu", profile.references, max_chars=4000)
        files = st.text_area("Tên hoặc đường dẫn tệp dự án", profile.files, max_chars=4000)
        reflection = st.text_area("Bài học và phần cần sửa", profile.reflection, max_chars=4000)
        if st.form_submit_button("Lưu hồ sơ"):
            edited = Profile(kind, status, genre, bpm, key, objective, refs, files, reflection)
            try:
                save_profile(path, project, edited)
            except ValueError as exc:
                st.error(str(exc))
            else:
                profile = edited
                st.success(f"Đã lưu hồ sơ {project}.")
                entries[project] = profile
    if entries.get(project):
        document = {"project": project, "profile": asdict(profile), "reviews": reviews,
                    "versions": [{"version": r["version"], "saved_utc": r["saved"],
                                  "measurements": json.loads(r["metrics"])} for r in saved]}
        with render_item_card("portfolio-actions"):
            st.download_button("Xuất hồ sơ JSON", json.dumps(document, ensure_ascii=False, indent=2),
                               file_name="portfolio-project.json", mime="application/json")
            confirmed = st.checkbox("Xác nhận xóa hồ sơ portfolio", key=f"confirm_profile_{project}")
            if st.button("Xóa hồ sơ", disabled=not confirmed):
                delete_profile(path, project)
                st.rerun()
