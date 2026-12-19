from itertools import combinations

import streamlit as st
from streamlit.components.v1 import html
import soundfile as sf
from .ui.components import card_grid, render_item_card, render_page_header, render_tip_callout
import pandas as pd

from .ab_player import wav_loop_html
from .audio import DIRECT_LIMIT, BAND_LIMITS, analyze, supports_mp3
from .stem_loop import stem_loop
from .stems import Stem, listening_checks, summarize, timed_checks


def stems_page() -> None:
    render_page_header("Phân tích stem", "Xuất từng track từ cùng điểm bắt đầu đến cùng điểm kết thúc và giữ mức âm lượng trong bản phối.", "STUDIO & PHÂN TÍCH", "studio")
    formats = ["wav", "flac", "mp3"] if supports_mp3() else ["wav", "flac"]
    st.caption("Stem là tệp âm thanh riêng của một bè. Tổng tối đa 96 MiB. Mỗi tệp tối đa " + DIRECT_LIMIT)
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
    loop_panel(stems, [file.getvalue() for file in uploads])


def loop_panel(stems: list[Stem], sources: list[bytes]) -> None:
    st.subheader("Nghe và thử cân mức hai stem")
    if not st.checkbox("Các stem cùng mốc bắt đầu trên Playlist"):
        st.caption("Kiểm tra vùng xuất và độ trễ plugin trước khi nghe. Tệp lệch thời gian có thể làm đổi kết quả cộng.")
        return
    pairs = [(a, b) for a, b in combinations(range(len(stems)), 2)
             if min(stems[a].duration, stems[b].duration) >= .25]
    if not pairs:
        st.info("Cần ít nhất hai stem có 0,25 giây chung.")
        return
    i, j = st.selectbox("Cặp stem", pairs, format_func=lambda p: f"{stems[p[0]].name} + {stems[p[1]].name}")
    if st.checkbox("Đổi vai A và B"):
        i, j = j, i
    a, b = stems[i], stems[j]
    st.text(f"A · {a.name}\nB · {b.name}")
    bands = [name for name, (_, hi) in BAND_LIMITS.items() if hi <= min(a.rate, b.rate)/2]
    suggestions = timed_checks([a, b], max_band_hz=250) or timed_checks([a, b])
    start = 0.
    band = bands[1]
    if suggestions:
        cue = suggestions[0]
        start, band = cue.start, cue.band
        st.write(f"Gợi ý {cue.start:.2f}–{cue.end:.2f} s · {band} · "
                 f"trung bình tỷ lệ nhỏ hơn của hai stem đạt {cue.share:.1f}%.")
        st.caption("Ưu tiên dải trầm tới 250 Hz. Tỷ trọng chung chưa xác định được âm nào bị che.")
    else:
        st.caption("Chưa có mốc chung theo ngưỡng. Chọn đoạn muốn nghe trong cả hai tệp.")
    band = st.selectbox("Dải để đo khi cộng", bands, index=bands.index(band))
    common = min(a.duration, b.duration)
    start = st.number_input("Bắt đầu lặp (giây)", min_value=0., max_value=common-.25,
                            value=start, step=.25, format="%.3f")
    length = st.select_slider("Độ dài tối đa (giây)", [.25, .5, 1., 2., 4.], value=2.)
    end = min(start + length, common)
    try:
        result = stem_loop(sources[i], sources[j], start, end, band)
    except (ValueError, sf.LibsndfileError):
        st.warning("Không đọc được đoạn lặp. Kiểm tra hai tệp và chọn lại mốc chung.")
        return
    st.caption(f"Lặp {start:.3f}–{end:.3f} s toàn phổ. Gain chung {result.gain_db:+.2f} dB. "
               "Stem mono được phát ở cả hai bên khi ghép với stereo.")
    with st.container(key="stem-pair-loop"):
        html(wav_loop_html(*result.clips, labels=("Riêng A", "Riêng B"), stem_mix=True), height=175)
    st.write("Nghe riêng A và B, sau đó nghe cùng nhau. Thử giảm B 3 dB và kiểm tra lại trong toàn bản phối ở mức nghe tương đương.")
    if not result.rows:
        st.info("Hai tệp khác tần số lấy mẫu. Để đo khi cộng, xuất lại cùng tần số và cùng điểm bắt đầu.")
        return
    st.caption(f"Số đo trong {band} theo từng 0,25 giây trọn vẹn. Mốc 0 dB là tổng công suất riêng của "
               "hai stem gốc trong dải. Giá trị âm ở cột A + B cho biết công suất khi cộng thấp hơn mốc này. "
               "Hiện tượng này phụ thuộc pha và thời điểm, chưa đủ để kết luận lỗi mix.")
    def show(value: float | None) -> str:
        if value is None:
            return "—"
        return "≤ −120" if value <= -120 else f"{value:+.2f}"

    st.dataframe([{"Từ (s)": round(row.start, 3), "A + B (dB)": show(row.original_db),
                   "Giảm B 3 dB (dB)": show(row.trimmed_db)} for row in result.rows], hide_index=True)
    st.caption("Dấu — khi một stem dưới −60 dBFS trong dải. Hai cột dùng cùng mốc gốc. "
               "Kiểm tra bằng cách lặp đúng cửa sổ trên Playlist và bật tắt stem B.")
