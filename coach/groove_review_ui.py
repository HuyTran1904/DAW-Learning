"""Local DAW round-trip for the 16-step lesson."""
from statistics import median

import streamlit as st
from streamlit.components.v1 import html

from .ab_player import wav_loop_html
from .beat_lab import LANES, NOTES, Pattern
from .groove_drill import drill
from .groove_review import Match, Review, audition, changes, common_errors, review, target


def _label(row: Match) -> str:
    a = row.anchor
    pos = f"ô {a.bar}, bước {a.step}" if a.step else "ngoài mẫu"
    delta = f" {row.ms:+.2f} ms" if row.ms is not None else ""
    return f"{LANES[a.lane]} · {pos} · {a.time:.4f} s · {row.status}{delta}"


def _summary(take: Review, title: str) -> None:
    st.write(f"**{title}** · Ghép {take.paired}/{len(take.reference.goals)} đầu nốt · "
             f"thiếu {take.missing} · thừa {take.extra} · bỏ qua {take.ignored} nốt ngoài bốn số đã chọn.")
    if take.ignored:
        st.warning("Một số nốt nằm ngoài bốn bè. Kiểm tra lại số MIDI trước khi nhận xét.")
    with st.expander(f"Chi tiết từng bè · {title}"):
        table = []
        for lane, name in enumerate(LANES):
            rows = [r for r in take.rows if r.anchor.lane == lane]
            errors = [r.ms for r in rows if r.ms is not None]
            table.append({"Bè": name, "Ghép": len(errors), "Thiếu": sum(r.played is None for r in rows),
                          "Thừa": sum(r.goal is None for r in rows),
                          "Trung vị lệch (ms)": round(median(errors), 2) if errors else None,
                          "Trung vị độ lệch tuyệt đối (ms)": round(median(map(abs, errors)), 2) if errors else None})
        st.dataframe(table, hide_index=True)
        st.caption("Số âm là sớm, số dương là muộn. Trung vị có dấu có thể che các lần sớm và muộn xen kẽ.")
    st.download_button(f"Tải CSV · {title}", take.csv(), "Groove-"+("1" if title == "Lần 1" else "2")+".csv",
                       "text/csv", on_click="ignore")


def _practice(take: Review, row: Match, key: str) -> None:
    if not row.goal or not st.checkbox("Tập lại ô này với phần đệm", key=key+"-drill"):
        return
    goal = row.goal
    speed = st.radio("Tốc độ tập", (100, 75), format_func=lambda n: f"{n}%",
                     horizontal=True, key=key+"-speed")
    lesson = drill(take.reference, goal.bar, goal.lane, speed)
    st.write(f"**Ô {goal.bar} · {LANES[goal.lane]} · {lesson.bpm:g} BPM**")
    st.caption(f"Đếm bốn phách rồi nghe mẫu. Ở bản Tự chơi, vào thay bè {LANES[goal.lane]} "
               f"lúc {2*lesson.bar_seconds:.3f} s và {4*lesson.bar_seconds:.3f} s. "
               "Chuyển về Đủ bè để kiểm tra ngay trên cùng nhịp.")
    with st.container(key="groove-drill"):
        html(wav_loop_html(lesson.guide, lesson.practice, labels=("Đủ bè", "Tự chơi")), height=105)
    st.download_button("Tải phần đệm và bè mẫu", lesson.package, "Groove-Tap.zip",
                       "application/zip", on_click="ignore")
    st.caption("Đổi tốc độ làm thay đổi cả độ trễ tính bằng ms. Các đuôi âm có thể bị cắt ở ranh giới ô. "
               "Khi nạp lại MIDI, thu toàn bài ở tempo gốc, bỏ ô đếm và phần lặp.")


def _listen(take: Review, key: str, previous: Review | None = None) -> None:
    voice = st.radio("Lọc mốc theo bè", ("Tất cả", *LANES), horizontal=True, key=key+"-lane")
    rows = [r for r in take.rows if voice == "Tất cả" or LANES[r.anchor.lane] == voice]
    if not rows:
        st.info("Bè này trống trong cả mẫu và bản chơi.")
        return
    rows.sort(key=lambda r: (r.ms is not None, -abs(r.ms or 0)))
    if previous:
        changed = {g for g, _, _ in changes(previous, take)}
        rows.sort(key=lambda r: r.goal not in changed)
    index = st.selectbox("Mốc cần nghe lại", range(len(rows)),
                         format_func=lambda i: f"{i+1}. {_label(rows[i])}", key=key+"-position")
    row = rows[index]
    a = row.anchor
    st.write(_label(row))
    if row.ms is not None and row.played and row.goal:
        st.caption(f"Mẫu {row.goal.time:.4f} s · bản chơi {row.played.time:.4f} s · "
                   f"velocity {row.goal.velocity} và {row.played.velocity}.")
    solo = st.checkbox("Chỉ nghe bè tại mốc này", key=key+"-solo")
    start, left, right = audition(take, a.time, a.lane if solo else None, previous)
    if previous:
        st.caption("Các mốc và gợi ý bên trên dựa trên lần 2 so với mẫu. Vòng lặp phát trực tiếp hai lần chơi.")
    with st.container(key="groove-audition"):
        html(wav_loop_html(left, right, labels=("Lần 1", "Lần 2") if previous else ("Mẫu", "Bản chơi")), height=105)
    st.caption(f"Vòng nghe bắt đầu ở {start:.4f} s. Hai bên dùng cùng âm tổng hợp, cùng lực đánh và gain. "
               "Khi nghe riêng, bên thiếu nốt có thể im lặng. MIDI không cho biết độ trễ của plugin hay đuôi âm thật.")
    if row.ms is None:
        check = "Kiểm tra nốt lân cận và số MIDI trước khi thêm hoặc xóa nốt."
    elif abs(row.ms) <= 1:
        check = "Giữ mốc này, nghe cùng kick và so với ô bên cạnh."
    else:
        direction = "sớm hơn" if row.ms > 0 else "muộn hơn"
        check = f"Nếu muốn bám mẫu, thử dời nốt {direction} {abs(row.ms):.2f} ms trong Piano roll."
    st.info(f"{check} Nghe lại ở cùng BPM, xuất MIDI từ đầu ô đầu tiên rồi nạp lần 2 để kiểm tra.")
    _practice(take, row, key)


def groove_panel(pattern: Pattern, key: str, exercise: tuple[int, int] | None = None) -> None:
    if not st.checkbox("Đối chiếu MIDI từ DAW", key=key+"-compare"):
        return
    bars = 8 if exercise else 1
    st.caption(f"Xuất riêng {bars} ô 4/4 từ giây 0 ở {pattern.bpm} BPM, kèm tempo. "
               "Giữ swing đã ghi trong nốt, tắt swing bổ sung. MIDI loại 0 hoặc 1, tối đa 512 KiB. "
               "Tệp được xử lý trên máy, kết quả không tự ghi vào tiến độ.")
    choice = st.radio("Mẫu đích", ("B", "A"), horizontal=True, key=key+"-variant")
    ref = target(pattern, choice == "B", exercise)
    st.caption(f"Mẫu {choice} · {bars} ô · {len(ref.goals)} đầu nốt. Ghép theo số MIDI trên mọi kênh, "
               f"trong ±{1000*ref.window:.2f} ms (45% một bước). Ngoài khoảng có thể hiện thành thiếu và thừa. "
               "Mốc ±1 ms chỉ dùng để hiển thị sai số nhỏ.")
    with st.expander("Đổi số nốt MIDI theo nhạc cụ"):
        mapping = tuple(st.number_input(name+" · MIDI", 0, 127, note, key=key+"-map-"+name)
                        for name, note in zip(LANES, NOTES))
    first = st.file_uploader("MIDI lần 1", type=["mid", "midi"], key="groove-first")
    if first is None:
        return
    try:
        one = review(ref, first.getvalue(), mapping)
    except ModuleNotFoundError:
        st.info("Cần thư viện mido để đọc MIDI.")
        return
    except ValueError as exc:
        st.warning(str(exc))
        return
    _summary(one, "Lần 1")
    second = st.file_uploader("MIDI lần 2 sau khi chỉnh", type=["mid", "midi"], key="groove-second")
    selected = one
    previous = None
    if second is not None:
        try:
            two = review(ref, second.getvalue(), mapping)
        except ValueError as exc:
            st.warning(str(exc))
        else:
            _summary(two, "Lần 2")
            stats = common_errors(one, two)
            if stats:
                count, before, after = stats
                st.write(f"**{count} mốc chung** · Trung vị độ lệch tuyệt đối từ {before:.2f} ms "
                         f"đến {after:.2f} ms.")
                st.caption("Chỉ tính các vị trí ghép được ở cả hai lần. Xem cả số nốt thiếu và thừa. "
                           "Bám sát mẫu là một mục tiêu luyện tập, lựa chọn groove còn phụ thuộc bản phối.")
            else:
                st.info("Chưa có mốc chung để so độ lệch. Kiểm tra số nốt, tempo và điểm xuất.")
            edits = changes(one, two)
            if edits:
                st.write(f"{len(edits)} vị trí mẫu đổi thời điểm hoặc trạng thái ghép.")
                st.dataframe([{"Bè": LANES[g.lane], "Ô": g.bar, "Bước": g.step, "Mẫu (s)": round(g.time, 4),
                               "Lần 1 (ms)": a, "Lần 2 (ms)": b} for g, a, b in edits], hide_index=True)
                st.caption("Ô trống là nốt chưa ghép được. Nốt thừa nằm trong CSV từng lần.")
            mode = st.radio("Cặp nghe lại", ("Mẫu và lần 2", "Mẫu và lần 1", "Lần 1 và lần 2"),
                            horizontal=True, key=key+"-take")
            if mode != "Mẫu và lần 1":
                selected = two
            if mode == "Lần 1 và lần 2":
                previous = one
    _listen(selected, key, previous)
