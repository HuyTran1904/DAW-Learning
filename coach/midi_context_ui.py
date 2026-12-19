"""Optional MIDI-only checks, separated from WAV grading and its evidence."""
from hashlib import sha256

import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .harmony import NOTE_NAMES
from .midi_context import Event, chord_at, chord_clips, hat_bar
from .midi_reference import KeyEvent, performance_map


def _chords(events: list[Event], key: str) -> None:
    starts = sorted({e.seconds for e in events if isinstance(e, KeyEvent) and e.pressed})
    if not starts:
        st.info("Chưa có nốt bật ở kênh này.")
        return
    a, b = st.columns(2)
    first = a.number_input("Mốc hợp âm đầu (s)", 0., value=starts[0], step=.01, format="%.3f", key=key+"-a")
    second = b.number_input("Mốc tiếp theo (s)", 0., value=next((s for s in starts if s-starts[0] > .08), None),
                             step=.01, format="%.3f", key=key+"-b")
    chords = []
    for time in (first, second):
        if time is None:
            continue
        chord = chord_at(events, time)
        chords.append(chord)
        bass = chord.notes[0]
        st.write(f"**{time:.3f} s** · MIDI {', '.join(map(str, chord.notes))} · "
                 f"Trầm nhất {NOTE_NAMES[bass%12]} ({bass}) · cao nhất {chord.notes[-1]}")
        st.write("Tên có thể phù hợp · " + (" hoặc ".join(chord.names) or "Ngoài bộ hợp âm đủ nốt đang hỗ trợ"))
        if chord.pedal:
            st.warning("Có nốt còn ngân do pedal CC64. Thử mốc sau khi nhả pedal.")
    st.caption("Đối chiếu tập nốt đủ thành phần, kể cả thế đảo. Thiếu gốc, bỏ bậc, pitch bend hoặc tách bè sang "
               "kênh khác có thể đổi cách gọi. Nốt thấp nhất chưa chắc là gốc. Kiểm tra từng nốt trong Piano roll.")
    if second is None:
        st.info("Chọn mốc thứ hai để nghe chuyển bè.")
        return
    if second <= first or any(len(c.notes)<2 for c in chords):
        st.info("Chọn hai mốc theo thứ tự, mỗi mốc có ít nhất hai nốt.")
        return
    x, y = chords
    st.write(f"Thay đổi nốt ngoài · trầm {y.notes[0]-x.notes[0]:+d}, cao {y.notes[-1]-x.notes[-1]:+d} bán âm.")
    st.caption("Các bè có thể đổi chỗ. Nghe A rồi B bỏ nốt thấp nhất ở mỗi mốc. Hát theo nốt cao và kiểm tra "
               "cách bass làm đổi cảm giác hòa âm. Mỗi hợp âm tổng hợp kéo dài một giây.")
    html(wav_loop_html(*chord_clips(x, y), labels=("A · Đủ nốt", "B · Bỏ bass")), height=110)


def _hats(events: list[Event], tempos: list[tuple[float, float]], key: str) -> None:
    pitches = sorted({e.midi for e in events if isinstance(e, KeyEvent) and e.pressed})
    midi = st.selectbox("Xác nhận nốt hi-hat", pitches, index=None, key=key+"-hat")
    start = st.number_input("Mốc đầu ô 4/4 (s)", 0., step=.01, key=key+"-origin")
    bpm = next((tempo for t, tempo in reversed(tempos) if t <= start), None)
    if bpm is None:
        st.info("Chưa có tempo tại mốc này. Xuất MIDI có tempo từ dự án.")
        return
    if any(start < t < start+240/bpm-1e-8 and tempo != bpm for t,tempo in tempos):
        st.info("Tempo đổi giữa ô. Hãy chọn ô có tempo ổn định.")
        return
    st.caption(f"Tempo MIDI {bpm:.2f} BPM · {start:.3f}–{start+240/bpm:.3f} s. Kiểm tra phách đầu trong Playlist.")
    if midi is None:
        st.info("Chọn nốt theo nhạc cụ trong dự án. Chỉ từ mix chưa xác định được hi-hat.")
        return
    beat = st.selectbox("Phách thử chia đều", [1,2,3,4], key=key+"-beat")
    pattern = hat_bar(events,bpm,start,midi,beat-1)
    st.dataframe([{"Mốc gốc (s)":round(start+h.start,5), "Velocity":h.velocity,
                   "Giữ (ms)":None if h.length is None else round(h.length*1000,2),
                   "Đến nốt sau (ms)": round(pattern.gaps_ms[i],2) if i<len(pattern.gaps_ms) else None}
                  for i,h in enumerate(pattern.hits)], hide_index=True)
    st.write(f"**{len(pattern.hits)} lần gõ** · khoảng chia ba {20000/bpm:.1f} ms · chia bốn {15000/bpm:.1f} ms.")
    st.caption("Khoảng gõ không đều có thể là swing, roll hoặc triplet. Ô giữ trống khi thiếu mốc nhả rõ ràng. "
               "Nghe A theo vị trí MIDI rồi B chia bốn đều trên một phách, lặp lực đánh nếu cần. "
               "Kick và clap là nền mẫu. Hi-hat phát một lần mỗi nốt, không mô phỏng độ dài âm trong DAW. "
               "Kiểm tra lại với snare thật và chọn bản dễ gõ theo.")
    html(wav_loop_html(*pattern.clips, labels=("A · MIDI", "B · Chia đều")), height=110)


def midi_panel(skill: str) -> None:
    title = "Hòa âm mở rộng và chuyển bè" if skill == "voicing" else "Hi-hat và roll"
    if not st.toggle(title+" · thử bằng MIDI", key="context-"+skill):
        return
    st.caption("Thử nghiệm cục bộ · Chỉ đọc MIDI đã chọn. Không dùng để chấm WAV hay lưu vào hồ sơ.")
    upload = st.file_uploader("MIDI có nhãn bè · tối đa 512 KiB", type=["mid", "midi"], key="context-midi-"+skill)
    if not upload:
        return
    try:
        data = upload.getvalue()
        voices, tempos = performance_map(data)
        key = skill+"-"+sha256(data).hexdigest()
        voice = st.selectbox("Bè MIDI cần kiểm tra", list(voices), format_func=lambda v:v.label(), key=key)
        key += f"-{voice.track}-{voice.channel}"
        if skill == "voicing":
            _chords(voices[voice],key)
        else:
            _hats(voices[voice],tempos,key)
    except ValueError as exc:
        st.warning(str(exc))
