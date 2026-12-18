import numpy as np
import pandas as pd
import streamlit as st
from streamlit.components.v1 import html
from .ab_player import wav_loop_html
from .studio_ui import CHART_STYLE
from .ui.components import render_item_card

from .acoustics import acoustic_metrics, loudness_curve
from .audio import Report
from .harmony import NOTE_NAMES, sustained_triad
from .musical_analysis import pitch_contour, onset_times, fit_pulse, score_melody, score_intervals, note_events
from .musical_analysis import MIN_TARGET_MIDI, MAX_TARGET_MIDI
from .time_views import spectrogram
from .rhythm_preview import click_preview


def show_pitch_scores(scores: list[dict]) -> None:
    outside = sum(not row["in_pitch_range"] for row in scores)
    if outside:
        st.warning(f"Có {outside} nốt ngoài dải MIDI {MIN_TARGET_MIDI}–{MAX_TARGET_MIDI}. "
                   "Các dòng in_pitch_range = False để trống độ lệch vì máy dò có thể nhận nhầm quãng tám. "
                   "Solo các nốt này trên Piano roll và nghe lại cùng bản thu.")
    st.dataframe(scores, hide_index=True)


def midi_comparison(rows: list[dict], report: Report) -> None:
    try:
        from .midi_reference import audition, melody, midi_voices
    except ModuleNotFoundError:
        st.error("Thiếu thư viện MIDI. Cập nhật môi trường theo mục cài đặt trong README.md.")
        return
    st.caption("Xuất MIDI và WAV từ cùng điểm đầu Playlist. Chọn một bè chơi từng nốt. "
               "Phép so dùng thời điểm nhấn và thả phím, bỏ qua pedal, pitch bend và chỉnh cao độ của plugin.")
    upload = st.file_uploader("Giai điệu MIDI (.mid hoặc .midi)", type=["mid", "midi"])
    if upload is None:
        return
    duration = len(report.samples)/report.rate
    try:
        voices = midi_voices(upload.getvalue())
        voice = st.selectbox("Bè MIDI", list(voices), format_func=lambda item: item.label())
        offset = st.number_input("Dịch MIDI (giây)", value=0., step=.01, format="%.3f",
                                 help="Dương để MIDI đến muộn hơn, âm để MIDI đến sớm hơn so với WAV.")
        notes = melody(voices[voice], offset)
        if notes[0][0] >= duration:
            st.info("Mọi nốt MIDI đều bắt đầu sau bản thu. Kiểm tra mốc xuất hoặc giảm độ dịch.")
            return
        if notes[-1][1] > duration:
            st.warning("Giai điệu kéo dài quá bản thu. Các nốt cuối chỉ được đối chiếu ở phần có audio.")
        scores = score_intervals(rows, notes)
    except ValueError as exc:
        st.error(str(exc))
        return
    detected = sum(note["voiced_frames"] > 0 for note in scores)
    st.write(f"Có khung nhận diện cao độ ở {detected}/{len(scores)} nốt. "
             f"Nốt đầu trong vùng so sánh là MIDI {notes[0][2]} tại {notes[0][0]:.3f} s.")
    st.caption("Đối chiếu nốt đầu và cuối trên Piano roll. Nếu cả hai đều lệch cùng lượng thời gian, chỉnh độ dịch. "
               "Cột median_cents dương khi hát cao hơn nốt đích. Tỷ lệ trong ±50 cent chỉ tính trên khung có cao độ.")
    show_pitch_scores(scores)
    if st.checkbox("Nghe A/B với giai điệu MIDI"):
        start = st.number_input("Nghe giai điệu từ giây", min_value=0., max_value=(len(report.samples)-1)/report.rate,
                                value=max(0., notes[0][0]-.1), step=.1, format="%.3f")
        try:
            take, guide = audition(report, notes, start)
        except ValueError as exc:
            st.info(str(exc))
        else:
            st.caption("A là bản thu, B là âm sin theo nốt MIDI. Hai đoạn cân RMS và phát vòng lặp tối đa 8 giây. "
                       "So cao độ ở phần ngân, rồi kiểm tra lại cùng nốt trong Piano roll.")
            html(wav_loop_html(take, guide), height=80)


def laboratory(report: Report) -> None:
    with st.expander("Phòng phân tích nâng cao"):
        mode = st.selectbox("Chọn phép đo", ("Chọn chế độ", "Động học và stereo", "Bản đồ thời gian–tần số",
                                            "Nhịp và beat grid", "Cao độ đơn âm", "Hợp âm ba giữ đều"))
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
                times = onset_times(report)
                estimate = fit_pulse(times)
                if estimate:
                    st.write(f"Tempo ước lượng · {estimate.bpm:.1f} BPM")
                    st.write(f"{estimate.matched}/{len(times)} onset cách lưới dưới hoặc bằng "
                             f"{1000*estimate.tolerance_s:.0f} ms. Sai lệch tuyệt đối trung vị "
                             f"{1000*estimate.median_error_s:.1f} ms. Mốc đầu ước lượng {estimate.origin_s:.3f} s.")
                else:
                    st.info(f"Đã tìm thấy {len(times)} onset. Chưa đủ bằng chứng cho một lưới đều; bạn có thể đặt BPM và mốc thủ công.")
                st.caption("Dò bước tăng RMS theo khung 10 ms. Mẫu gõ đều có thể ứng với phách hoặc phân chia phách. "
                           "Bật metronome trong FL Studio rồi đếm thử ở tempo này, một nửa và gấp đôi.")
                bpm = st.number_input("BPM của grid", 20., 400., estimate.bpm if estimate else 120.)
                origin = st.number_input("Mốc phách đầu (giây)", min_value=0., max_value=(len(report.samples)-1)/report.rate,
                                         value=estimate.origin_s if estimate else 0., format="%.3f", step=.01)
                beats = np.rint((times-origin)*bpm/60)
                st.dataframe({"Onset (s)": times, "Phách gần nhất trên grid": np.where(beats >= 0, beats+1, np.nan),
                              "Lệch grid (ms)": np.where(beats >= 0, 1000*(times-origin-beats*60/bpm), np.nan)}, hide_index=True)
                if st.checkbox("Nghe thử với metronome"):
                    start = st.number_input("Nghe từ giây", min_value=0., max_value=(len(report.samples)-1)/report.rate,
                                            value=max(0., origin-.25), format="%.3f", step=.1)
                    st.audio(click_preview(report, bpm, origin, start), format="audio/wav")
                    st.caption("Click bắt đầu từ mốc phách đầu. Bản nghe dài tối đa 8 giây. "
                               "Thử đoạn đầu và đoạn cuối; nếu click trôi dần, chỉnh BPM. Nếu click luôn lệch cùng phía, chỉnh mốc đầu.")
                if len(times) > 2:
                    intervals = np.diff(times)
                    st.caption(f"Khoảng cách onset: trung vị {np.median(intervals):.3f} s; độ lệch chuẩn {np.std(intervals):.3f} s. Chỉ diễn giải như độ ổn định tempo với bài gõ đều.")
        elif mode == "Hợp âm ba giữ đều":
            with render_item_card("lab-triad", "Hợp âm ba giữ đều"):
                start = st.number_input("Bắt đầu đoạn hợp âm (giây)", min_value=0.,
                                        max_value=(len(report.samples)-1)/report.rate, value=0., step=.1, format="%.3f")
                stop = min(start+1, len(report.samples)/report.rate)
                chord = sustained_triad(report, start)
                if chord:
                    names = ", ".join(f"{NOTE_NAMES[n % 12]}{n//12-1} (MIDI {n})" for n in chord.notes)
                    st.write(f"Hợp âm gợi ý · {chord.root} {chord.quality}")
                    st.write(f"Từ {start:.3f} đến {stop:.3f} s, hai nửa đoạn cùng khớp các nốt {names}.")
                else:
                    st.info("Chưa tìm được bộ ba nốt trưởng hoặc thứ ổn định. Chọn ít nhất 0,6 giây ở phần ngân của hợp âm.")
                st.caption("Dùng riêng một bè đàn, A4 = 440 Hz. Nốt yếu, họa âm mạnh, hợp âm mở rộng hoặc đổi nốt giữa đoạn "
                           "có thể làm sai kết quả. Solo từng nốt trong Piano roll và so số MIDI, rồi nghe cả hợp âm.")
        elif mode == "Cao độ đơn âm":
            with render_item_card("lab-pitch", "Cao độ đơn âm"):
                st.caption("Dùng vocal hoặc nhạc cụ chơi từng nốt. Tự tương quan chuẩn hóa, khung 64 ms, khoảng 63–1000 Hz. Bỏ qua khung yếu hoặc không tuần hoàn; hòa âm và họa âm mạnh có thể gây lỗi quãng tám.")
                rows = pitch_contour(report)
                if not rows:
                    st.info("Chưa tìm được khung đơn âm đủ tuần hoàn.")
                    return
                frame = pd.DataFrame(rows).set_index("time_s")
                st.line_chart(frame[["f0_hz"]], x_label="Giây", y_label="Hz")
                st.write("Nốt ước lượng theo các khung liên tiếp")
                st.dataframe(note_events(rows), hide_index=True)
                if st.radio("Nguồn giai điệu tham chiếu", ("CSV", "MIDI"), horizontal=True) == "MIDI":
                    midi_comparison(rows, report)
                    return
                reference = st.text_area("Giai điệu tham chiếu theo giây (CSV, tùy chọn)", max_chars=60000,
                                         placeholder="start_s,end_s,midi\n0.0,0.5,69\n0.5,1.0,71")
                if reference.strip():
                    try:
                        show_pitch_scores(score_melody(rows, reference))
                    except (ValueError, TypeError) as exc:
                        st.error(str(exc))
                    st.caption("Độ chính xác ±50 cent tính trên các khung nhận ra cao độ. Nốt thiếu khung được để trống.")
                else:
                    target = st.number_input("Nốt đích MIDI cho bài ngân một nốt (A4 = 69)",
                                             MIN_TARGET_MIDI, MAX_TARGET_MIDI, 69)
                    cents = 1200*np.log2(frame.f0_hz/(440*2**((target-69)/12)))
                    st.write(f"Trung vị lệch nốt đích: {cents.median():+.1f} cent · Độ trải P90−P10: {cents.quantile(.9)-cents.quantile(.1):.1f} cent.")
                    st.dataframe(frame.assign(cents_from_target=cents))
