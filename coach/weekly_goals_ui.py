"""Weekly activity targets and navigation, separate from mastery and checklist data."""
from dataclasses import astuple
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

from .weekly_goals import LABELS, Review, Targets, history, load, preview, review, save, summary_csv


def _open(day: date, planner: bool = False) -> None:
    st.session_state["page"] = "Lịch học ngày" if planner else "Tổng kết tuần"
    st.session_state["budget-date" if planner else "journal-date"] = day


def _summary(row: Review) -> None:
    for measure in row.measures:
        st.progress(min(1., measure.recorded/measure.target),
                    text=f"{measure.label} · {measure.recorded}/{measure.target}")
    if row.today <= row.days[-1].day:
        for m in row.measures:
            if m.shortfall and m.label == LABELS[0]:
                st.caption(f"Còn thiếu {m.missing} phút. Quỹ Production đã lưu còn {m.available} phút, "
                           f"cần thêm {m.shortfall} phút nếu giữ chỉ tiêu. Đối chiếu lịch trước khi tăng quỹ.")
            elif m.shortfall and m.label == LABELS[1]:
                st.caption(f"Còn thiếu {m.missing} ngày thực học. Có {m.available} ngày chưa học còn quỹ Production.")
            elif m.shortfall:
                st.caption(f"{m.label} cần thêm {m.missing} ngày, chỉ còn {m.available} ngày có thể ghi nhận.")
        minutes = row.suggested().get(row.today, 0)
        if minutes:
            st.write(f"Hôm nay có thể dành thêm **{minutes} phút** trong quỹ Production đã lưu.")
    st.caption("Đối chiếu từng ngày trong Tổng kết tuần. Số ngày và số phút thể hiện hoạt động, "
               "chưa xác nhận mức thành thạo.")


def compact(path: Path, selected: date, today: date, key: str) -> None:
    if load(path, selected) == Targets():
        if key == "planner":
            st.button("Đặt chỉ tiêu tuần", on_click=_open, args=(selected,))
        return
    row = review(path, selected, today)
    st.markdown(f"**Chỉ tiêu tuần {row.monday:%d/%m} – {row.days[-1].day:%d/%m}**")
    _summary(row)
    st.button("Xem và chỉnh chỉ tiêu", on_click=_open, args=(selected,), key="targets-"+key)


def _reset() -> None:
    st.session_state.pop("target-source", None)
    st.session_state["target-generation"] = st.session_state.get("target-generation", 0)+1


def _edit(path: Path, row: Review) -> None:
    monday = row.monday
    snapshot = (monday, row.target)
    old = st.session_state.get("target-source")
    if old and old[0] == monday and old != snapshot:
        st.warning("Chỉ tiêu tuần đã thay đổi ở nơi khác. Nạp lại để tránh ghi đè.")
        st.button("Nạp lại chỉ tiêu", on_click=_reset)
        return
    st.session_state["target-source"] = snapshot
    generation = st.session_state.get("target-generation", 0)
    prefix = f"target-{monday}-{generation}"
    previous = load(path, monday-timedelta(days=7))
    draft = row.target
    if previous != Targets() and st.checkbox("Dùng chỉ tiêu tuần trước làm mẫu", key=prefix+"-copy"):
        draft = previous
        prefix += "-copy"
    with st.form(prefix):
        st.caption("Đặt 0 để bỏ một chỉ tiêu. Đặt tất cả về 0 để bỏ theo dõi tuần này. "
                   "Nhật ký, quỹ học và mục tiêu viết bằng chữ được giữ nguyên.")
        values = []
        for i, (name, value) in enumerate(zip(LABELS, astuple(draft))):
            if i in (0, 2):
                cols = st.columns(2 if i == 0 else 3)
            with cols[i if i < 2 else i-2]:
                values.append(st.number_input(name, 0, 10080 if i == 0 else 7, value,
                                              key=f"{prefix}-{i}"))
        if st.form_submit_button("Lưu chỉ tiêu tuần"):
            try:
                save(path, monday, Targets(*values), row.target)
            except ValueError as exc:
                st.error(str(exc))
            else:
                _reset()
                st.session_state["target-saved"] = monday
                st.rerun()


def _past(rows: list[Review], title: str) -> None:
    if not rows:
        return
    st.markdown(f"**{title}**")
    table = []
    for row in rows:
        values = {m.label: f"{m.recorded}/{m.target}" for m in row.measures}
        table.append({"Thứ Hai": row.monday, **{name: values.get(name, "—") for name in LABELS}})
    st.dataframe(table, hide_index=True)
    st.caption("Mỗi ô là số đã ghi / chỉ tiêu. Dấu gạch ngang là chưa đặt. "
               "Đối chiếu số ngày thực học cùng nhật ký trước khi điều chỉnh tuần tới.")
    st.download_button("Tải CSV chỉ tiêu tuần", summary_csv(rows), f"chi-tieu-{rows[0].monday}.csv",
                       mime="text/csv", on_click="ignore")


def month_panel(path: Path, last_day: date, today: date) -> None:
    rows = [r for r in history(path, last_day, today, 5) if r.monday >= last_day.replace(day=1)]
    if rows:
        _past(rows, "Chỉ tiêu các tuần bắt đầu trong tháng")
        st.caption("Tính đủ đến Chủ nhật, kể cả khi tuần kết thúc ở tháng sau.")
        chosen = st.selectbox("Tuần cần xem lại", [r.monday for r in rows], format_func=lambda d: d.strftime("%d/%m/%Y"))
        st.button("Xem tuần đã chọn", on_click=_open, args=(chosen,))


def editor(path: Path, selected: date, today: date) -> None:
    row = review(path, selected, today)
    st.subheader("Chỉ tiêu tuần")
    if st.session_state.pop("target-saved", None) == row.monday:
        st.success("Đã lưu chỉ tiêu tuần." if row.measures else "Đã bỏ theo dõi chỉ tiêu tuần này.")
    _edit(path, row)
    if row.measures:
        _summary(row)
        minutes = row.suggested()
        st.dataframe([{"Ngày": d.day, "Quỹ Production": d.budget, "Đã ghi": d.logged,
                       "Gợi ý thêm (phút)": minutes.get(d.day), "Luyện tai": d.ear,
                       "Quiz": d.quiz, "Bản xuất": d.exported} for d in row.days], hide_index=True)
        st.caption("Mỗi hoạt động tính tối đa một ngày dù lặp nhiều lần. Ngày thực học cần nhật ký trên 0 phút. "
                   "Luyện tai gồm trắc nghiệm và hát/gõ, các phiên ABX được thống kê riêng. Quiz tính theo bản câu hỏi hiện tại. "
                   "Bản xuất tính ngày lưu trên máy theo giờ Việt Nam. Bỏ qua dữ liệu sau hôm nay.")
        st.caption("Gợi ý chia số phút còn thiếu trong quỹ Production đã lưu, ưu tiên ngày chưa tập. "
                   "Phút này nằm trong lịch học, không cộng thêm vào lịch. Ngày trống chưa có quỹ đã lưu.")
        chosen = st.selectbox("Ngày cần đối chiếu", [d.day for d in row.days], index=selected.weekday(),
                              format_func=lambda d: d.strftime("%d/%m/%Y"))
        a, b = st.columns(2)
        a.button("Mở nhật ký ngày", on_click=_open, args=(chosen,))
        b.button("Điều chỉnh quỹ ngày", on_click=_open, args=(chosen, True))
    _past(history(path, selected, today), "Trong 8 tuần đến hết tuần đang xem")


def preview_panel(path: Path, draft: dict[date, int], today: date) -> None:
    rows = preview(path, draft, today)
    if not rows:
        return
    st.markdown("**Đối chiếu quỹ dự kiến với chỉ tiêu tuần**")
    st.dataframe([{"Tuần từ": r.monday, "Chỉ tiêu": m.label, "Đã ghi": m.recorded,
                   "Mục tiêu": m.target, "Còn có thể xếp": m.available,
                   "Thiếu sau khi dùng hết quỹ": m.shortfall}
                  for r in rows for m in r.measures if m.label in LABELS[:2]], hide_index=True)
    st.caption("Mỗi tuần tính từ thứ Hai đến Chủ nhật. Các ngày ngoài vùng chỉnh sửa giữ quỹ đã lưu. "
               "Đã trừ phút ghi hôm nay. Thời gian dự kiến không được tính là thực học.")
