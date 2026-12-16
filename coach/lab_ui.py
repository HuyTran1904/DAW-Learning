import numpy as np
import pandas as pd
import streamlit as st
from .studio_ui import CHART_STYLE
from .ui.components import render_item_card

from .acoustics import acoustic_metrics, loudness_curve
from .audio import Report
from .musical_analysis import pitch_contour, transients, score_melody, note_events
from .time_views import spectrogram


def laboratory(report: Report) -> None:
    with st.expander("Phòng phân tích nâng cao"):
        mode = st.selectbox("Chọn phép đo", ("Chọn chế độ", "Động học và stereo", "Bản đồ thời gian–tần số",
                                            "Nhịp và beat grid", "Cao độ đơn âm"))
        if mode == "Động học và stereo":
            with render_item_card("lab-dynamics", "Động học và stereo"):
                st.json(acoustic_metrics(report))
                st.caption("Peak nội suy 4× là ước lượng, chưa hiệu chuẩn true peak. Stereo dùng tương quan Pearson và năng lượng mid/side; độ tương quan thấp cần kiểm tra bằng tai khi gộp mono.")
                series = {}
                for seconds in (.4, 3.):
                    times, levels = loudness_curve(report, seconds)
                    if len(times):
                        series[f"{seconds:g} s"] = pd.Series(levels, index=times)
                if series:
                    st.line_chart(pd.DataFrame(series).sort_index(), x_label="Giây", y_label="LUFS")
                if "3 s" in series:
                    valid = series["3 s"].dropna()
                    valid = valid[valid > -70]
                    if len(valid):
                        gate = 10*np.log10(np.mean(10**(valid/10)))-20
                        gated = valid[valid >= gate]
                        if len(gated) >= 2:
                            st.write(f"Khoảng loudness ước lượng P95−P10: {gated.quantile(.95)-gated.quantile(.1):.1f} LU.")
                st.caption("Momentary 0,4 giây và short-term 3 giây dùng cửa sổ K-weighted đủ dài; đoạn im lặng có thể để trống.")
        elif mode == "Bản đồ thời gian–tần số":
            with render_item_card("lab-spectrogram", "Bản đồ thời gian–tần số"):
                mel = st.checkbox("Dải lọc Mel")
                data = spectrogram(report, 0, len(report.samples)/report.rate, min(20000, report.rate/2), mel=mel)
                st.vega_lite_chart(pd.DataFrame(data), {**CHART_STYLE,"mark": "rect", "encoding": {
                    "x": {"field":"start","type":"quantitative","title":"Giây"}, "x2":{"field":"end"},
                    "y": {"field":"low","type":"quantitative","title":"Hz"}, "y2":{"field":"high"},
                    "color":{"field":"level","type":"quantitative","title":"dBFS²/Hz","scale":{"scheme":"inferno"}}}})
        elif mode == "Nhịp và beat grid":
            with render_item_card("lab-grid", "Nhịp và beat grid"):
                times, tempo = transients(report)
                st.write(f"Tempo ước lượng: {tempo:.1f} BPM" if tempo else "Chưa tìm thấy chuỗi onset đủ đều để ước lượng BPM.")
                st.caption("Dò bước tăng RMS theo khung 10 ms. Một onset có thể là phách, phân chia phách hoặc âm nhấn. Grid dưới đây do bạn đặt.")
                bpm = st.number_input("BPM của grid", 20., 400., tempo if tempo and 20 <= tempo <= 400 else 120.)
                origin = st.number_input("Mốc phách đầu (giây)", min_value=0., value=0.)
                beats = np.rint((times-origin)*bpm/60)
                st.dataframe({"Onset (s)": times, "Phách gần nhất trên grid": beats+1,
                              "Lệch grid (ms)": 1000*(times-origin-beats*60/bpm)}, hide_index=True)
                if len(times) > 2:
                    intervals = np.diff(times)
                    st.caption(f"Khoảng cách onset: trung vị {np.median(intervals):.3f} s; độ lệch chuẩn {np.std(intervals):.3f} s. Chỉ diễn giải như độ ổn định tempo với bài gõ đều.")
        elif mode == "Cao độ đơn âm":
            with render_item_card("lab-pitch", "Cao độ đơn âm"):
                st.caption("Dùng vocal hoặc nhạc cụ chơi từng nốt. Tự tương quan chuẩn hóa, khung 64 ms, khoảng 63–1000 Hz. Bỏ qua khung yếu hoặc không tuần hoàn; hòa âm và họa âm mạnh có thể gây lỗi quãng tám.")
                rows = pitch_contour(report)
                if not rows:
                    st.info("Chưa tìm được khung đơn âm đủ tuần hoàn.")
                    return
                frame = pd.DataFrame(rows).set_index("time_s")
                st.line_chart(frame[["f0_hz"]], x_label="Giây", y_label="Hz")
                target = st.number_input("Nốt đích MIDI cho bài ngân một nốt (A4 = 69)", 0, 127, 69)
                cents = 1200*np.log2(frame.f0_hz/(440*2**((target-69)/12)))
                st.write(f"Trung vị lệch nốt đích: {cents.median():+.1f} cent · Độ trải P90−P10: {cents.quantile(.9)-cents.quantile(.1):.1f} cent.")
                st.dataframe(frame.assign(cents_from_target=cents))
                st.write("Nốt ước lượng theo các khung liên tiếp")
                st.dataframe(note_events(rows), hide_index=True)
                reference = st.text_area("Giai điệu tham chiếu theo giây (CSV, tùy chọn)", max_chars=60000,
                                         placeholder="start_s,end_s,midi\n0.0,0.5,69\n0.5,1.0,71")
                if reference.strip():
                    try:
                        st.dataframe(score_melody(rows, reference), hide_index=True)
                    except (ValueError, TypeError) as exc:
                        st.error(str(exc))
                    st.caption("Độ chính xác ±50 cent tính trên các khung nhận ra cao độ. Nốt thiếu khung được để trống.")
