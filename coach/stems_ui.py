import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header, render_tip_callout
import pandas as pd

from .audio import analyze, supports_mp3
from .stems import listening_checks, summarize, timed_checks


def stems_page() -> None:
    render_page_header("Phân tích stem", "Xuất từng track từ cùng điểm bắt đầu đến cùng điểm kết thúc và giữ mức âm lượng trong bản phối.", "STUDIO & PHÂN TÍCH", "studio")
    formats = ["wav", "flac", "mp3"] if supports_mp3() else ["wav", "flac"]
    uploads = st.file_uploader("Chọn 2–9 stem", type=formats, accept_multiple_files=True)
    if len(uploads) < 2:
        return
    if len(uploads) > 9 or sum(file.size for file in uploads) > 96 * 1024**2:
        st.error("Chọn tối đa 9 stem, tổng dung lượng tối đa 96 MiB.")
        return
    stems = []
    for index, file in enumerate(uploads, start=1):
        try:
            stems.append(summarize(f"{index}. {file.name}", analyze(file.getvalue())))
        except ValueError as exc:
            st.error(f"{file.name}: {exc}")
            return
    if max(s.duration for s in stems) - min(s.duration for s in stems) > 0.05:
        st.warning("Thời lượng các stem khác nhau. Hãy kiểm tra vùng export trước khi so sánh mức trung bình.")
    with render_item_card("stems-level", "Mức tín hiệu gốc"):
        st.dataframe([{"Stem": s.name, "Thời lượng (s)": s.duration, "RMS (dBFS)": s.rms_dbfs,
                       "Peak (dBFS)": s.peak_dbfs, "Integrated LUFS": s.lufs} for s in stems], hide_index=True)
    with render_item_card("stems-bands", "Năng lượng trong từng dải (%)"):
        st.dataframe([{"Stem": s.name, **s.bands} for s in stems], hide_index=True)
        st.caption("Tỷ lệ tính riêng trên toàn phổ mỗi stem. Ô trống là giá trị không đo được.")
    st.subheader("Kiểm tra bằng tai")
    with st.expander("Stereo và mật độ phối khí"):
        st.dataframe([{"Stem": s.name, **s.stereo_metrics} for s in stems], hide_index=True)
        levels = pd.DataFrame({s.name: pd.Series(s.level_curve) for s in stems})
        levels.index = levels.index * .25
        st.line_chart(levels, x_label="Giây", y_label="RMS dBFS")
        st.line_chart((levels >= -60).sum(axis=1).rename("Stem hoạt động"), x_label="Giây")
        st.caption("Đếm stem có RMS từ −60 dBFS trong mỗi 0,25 giây. Stereo chỉ đo khi tệp có hai kênh.")
    with render_item_card("stem-check-method"):
        st.caption("Chọn tối đa ba cặp có từ 20% năng lượng mỗi stem trong cùng một dải. Đây là ngưỡng gợi ý nghe; phép đo toàn đoạn không xác định hai âm có vang cùng lúc hay che lấp nhau.")
    checks = listening_checks(stems)
    for column, (index, check) in card_grid(list(enumerate(checks))):
        with column, render_item_card(f"stem-check-{index}", f"{check.first} và {check.second}"):
            st.markdown(f"`{check.band}` · Lần lượt {check.first_share:.1f}% và {check.second_share:.1f}% năng lượng.")
    if checks:
        render_tip_callout("Kiểm tra trong DAW",
                           "Nghe hai stem cùng nhau rồi mute luân phiên. Ghi lại thời điểm một âm trở nên khó nghe. Thử đổi fader trước và so lại trong bản phối đầy đủ.")
    else:
        st.info("Không có cặp nào đạt ngưỡng gợi ý. Hãy chọn đoạn bạn thấy khó nghe để kiểm tra trong DAW.")
    st.subheader("Đoạn nên nghe trong DAW")
    with render_item_card("stem-interval-method"):
        st.caption("Mốc giây tính từ đầu mỗi tệp. Trong từng cửa sổ 0,25 giây, cả hai stem phải đạt −60 dBFS RMS và có ít nhất 20% năng lượng trong cùng dải. Ưu tiên đoạn liên tục dài nhất của mỗi cặp.")
    intervals = timed_checks(stems)
    for column, (index, item) in card_grid(list(enumerate(intervals))):
        with column, render_item_card(f"stem-interval-{index}", f"{item.first} và {item.second}"):
            st.markdown(f"`{item.start:.2f}–{item.end:.2f} s` · {item.band}")
    if intervals:
        render_tip_callout("Kiểm tra đoạn lặp",
                           "Đặt loop theo mốc trên rồi mute từng stem. Hai âm có thể xuất hiện ở hai thời điểm khác nhau trong cùng cửa sổ.")
    else:
        st.info("Chưa tìm thấy cửa sổ chung đủ 0,25 giây đạt cả hai ngưỡng.")
