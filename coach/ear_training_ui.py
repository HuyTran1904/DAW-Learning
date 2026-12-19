from datetime import datetime
from pathlib import Path
import sqlite3

import streamlit as st
from streamlit.components.v1 import html

from .curriculum import BY_ID
from . import abx_ui
from .ui.components import render_page_header
from .ear_round import Answer, Item, confusions, next_question, plan
from .weekly import LOCAL_ZONE
from .ab_player import lesson_audio_uri, wav_loop_html
from .ear_practice import EXERCISES
from .ear_training import CHOICES, TOPICS, Trial, attempt_history, contrast_example, difficulty, make_trial, record, trial_choices
from .planner_ui import open_task
from .imitation import (LESSONS, PITCH, Exercise, Result, assess, comparison_audio, evidence,
                        exercise, save_result, trace_csv)


def trial_player(trial: Trial, label: str) -> None:
    if st.checkbox(label):
        html(wav_loop_html(*trial.wav_pair()), height=80)
        st.caption("Nhấn Phát vòng lặp rồi đổi A hoặc B. Hai đoạn dùng chung đồng hồ phát.")
    else:
        st.audio(lesson_audio_uri(trial.audio), format="audio/wav")


def imitation_page(path: Path, topic: str) -> None:
    history = attempt_history(path, topic)
    index = max(history, default=-1)+1
    task = exercise(topic, index, difficulty(list(history.values())))
    st.subheader(f"Lượt {index+1} · Mức {task.level+1}")
    if topic == PITCH:
        st.write(f"Nghe rồi ngân cùng nốt trong 2 giây. Mục tiêu là ít nhất 75% khung có cao độ trong ±{task.tolerance} cent.")
        st.caption("Số dương là cao hơn mẫu. Tiếng bè và họa âm có thể gây nhầm quãng tám. Thu riêng giọng rồi nghe xen kẽ với mẫu.")
    else:
        st.write(f"Nghe rồi gõ lại {len(task.target)} tiếng. Sau khi căn tiếng đầu, từng tiếng cần nằm trong ±{task.tolerance} ms.")
        st.caption("Số dương là gõ muộn. Tiếng vang có thể tạo thêm mốc. Gõ trên mặt bàn ít vang rồi so khoảng cách giữa các tiếng.")
    st.audio(lesson_audio_uri(task.wav()), format="audio/wav")
    key = f"imitate-{topic}-{index}"
    source = st.radio("Cách nộp", ("Tải bản thu", "Thu tại chỗ"), horizontal=True, key=key)
    if source == "Thu tại chỗ":
        take = st.audio_input("Thu sau khi mẫu dừng", key=key+"-mic")
    else:
        take = st.file_uploader("Bản thu tối đa 12 giây", type=["wav", "flac"], key=key+"-file")
    if take is not None:
        data = take.getvalue()
        if source == "Tải bản thu":
            st.audio(data, format="audio/flac" if take.name.lower().endswith(".flac") else "audio/wav")
        try:
            result = assess(task, data)
        except ValueError as exc:
            st.warning(str(exc))
        else:
            st.write(("**Đạt ngưỡng lượt này.** " if result.passed else "**Thử lại.** ") + result.evidence)
            detail_panel(task, result, data, key)
            if st.button("Lưu số đo và sang lượt tiếp", key=key+"-save"):
                save_result(path, task, result)
                st.rerun()
    if history:
        details = evidence(path, topic)
        with st.expander("Lịch sử thực hành", expanded=True):
            past = st.selectbox("Nghe lại mẫu", list(reversed(history)), format_func=lambda i: f"Lượt {i+1}",
                                key=f"previous-{topic}-{index}")
            level, answer, correct = history[past]
            st.write(("Đạt ngưỡng. " if answer == correct else "Cần ôn. ") + details.get(past, ""))
            st.audio(lesson_audio_uri(exercise(topic, past, level).wav()), format="audio/wav")
    skill = LESSONS[topic]
    st.button(f"Mở bài {BY_ID[skill].title}", on_click=open_task, args=(skill,))


def ear_page(path: Path) -> None:
    render_page_header("Luyện tai", "Nghe trước, chọn câu trả lời rồi thử lại với gợi ý.", "Học & luyện tai", "learn")
    mixed = "Ôn xen kẽ 5 câu"
    topic = st.selectbox("Chọn bài nghe", [*CHOICES, *LESSONS, mixed, abx_ui.PAGE], key="ear_topic",
                         help="Chọn Ôn xen kẽ 5 câu để luyện theo lịch và những câu vừa nhầm.")
    if topic == mixed:
        round_page(path)
        return
    clear_round()
    if topic == abx_ui.PAGE:
        abx_ui.library(path)
        return
    if topic in LESSONS:
        imitation_page(path, topic)
        return
    history = attempt_history(path, topic)
    if history:
        with st.expander("Nghe lại câu đã làm", expanded=True):
            past = st.selectbox("Câu muốn nghe lại", list(reversed(history)),
                                format_func=lambda index: f"Câu {index+1}",
                                key=f"ear-replay-{topic}-{len(history)}")
            level, answer, correct = history[past]
            previous = make_trial(topic, past, level)
            st.write(f"Bạn chọn **{CHOICES[topic][answer]}**. Đáp án là **{CHOICES[topic][correct]}**.")
            st.write(previous.explanation)
            trial_player(previous, "Lặp A/B của câu đã chấm")
            if topic == "Mono và stereo" and st.checkbox("Nghe cả hai đoạn sau khi cộng mono"):
                with st.container(key="ear-fold-down"):
                    html(wav_loop_html(*previous.wav_pair(mono=True), labels=("A mono", "B mono")), height=80)
                    st.caption("Mỗi đoạn phát trung bình hai kênh trái và phải, giữ nguyên mức sau khi cộng.")
            st.download_button("Tải WAV của câu đã chấm", previous.audio,
                               f"ear-{TOPICS[topic].seed}-{past+1}.wav", "audio/wav")
    level = difficulty(list(history.values())) if topic != "Hòa âm" else 0
    index = max(history, default=-1) + 1
    trial = make_trial(topic, index, level)
    st.subheader(f"Câu {index+1} · Mức {level+1}")
    prompt(topic, level)
    trial_player(trial, "Lặp A/B tại cùng vị trí")
    with st.form(f"ear-{topic}-{index}"):
        choice = st.radio("Bạn nghe thấy gì?", trial_choices(topic, level), index=None)
        if st.form_submit_button("Kiểm tra"):
            if choice is None:
                st.info("Chọn một đáp án sau khi nghe.")
            else:
                record(path, topic, index, level, CHOICES[topic].index(choice), trial.correct)
                st.rerun()
    if history:
        with st.expander("Lịch sử chủ đề"):
            st.table([{"Câu": i+1, "Mức": lv+1, "Kết quả": "Đúng" if a == c else "Ôn lại"}
                      for i,(lv,a,c) in history.items()])
        st.caption("Kết quả mô tả lần nghe trên tín hiệu tổng hợp. Hãy thử xác định lại bằng nhạc cụ của bạn.")
    contrast_panel(topic, history)
    skill = TOPICS[topic].lesson
    st.button(f"Mở bài {BY_ID[skill].title}", on_click=open_task, args=(skill,))


def prompt(topic: str, level: int) -> None:
    if topic == "Cao độ":
        st.caption("Nghe hai nốt liên tiếp. So độ cao của nốt sau với nốt đầu.")
    elif topic == "Hòa âm":
        st.caption("Nghe nốt gốc rồi hợp âm. Tập trung vào nốt bậc ba để phân biệt trưởng và thứ.")
    elif topic == "Tiết tấu":
        st.caption("Gõ theo hai chuỗi click. So khoảng cách giữa các tiếng liên tiếp.")
    elif topic == "Cân bằng âm sắc":
        st.caption("Nghe phần trầm so với nốt cao trong từng đoạn, rồi đối chiếu hai đoạn.")
    elif topic in EXERCISES:
        st.caption(EXERCISES[topic].prompt)
    elif topic == "Nhận diện quãng":
        st.caption("Nghe lần lượt hai nốt rồi chọn tên quãng giữa chúng. Ở mức 3, nốt sau có thể đi xuống.")
    elif topic == "Thế đảo hợp âm":
        st.caption("Nghe nốt gốc, sau đó nghe hợp âm và tìm nốt trầm nhất." if level < 2 else
                   "Nghe cùng một hợp âm hai lần. Xác định thế đảo từ các quãng giữa ba bè.")
    elif topic == "Bass và phách":
        st.caption("A có bass trùng click. Trong B, nghe vị trí bass so với tiếng click cao.")
    elif topic == "Swing":
        st.caption("Gõ theo tiếng phách thấp ở cả A và B. So thời điểm xuất hiện của nốt cao chen giữa các phách.")
    elif topic == "Tương phản động":
        st.caption("Mỗi đoạn có bốn nốt mạnh, nhẹ xen kẽ. Nghe khoảng chênh giữa các nốt trong B so với A.")
    elif topic == "Đuôi delay":
        st.caption("Nghe các tiếng vọng sau nốt đầu. So tốc độ nhỏ dần của tiếng vọng trong B với A.")
    elif topic == "Nhận diện tần số":
        st.caption("A gồm sáu âm sin. Trong B, một âm nổi lên so với các âm còn lại. Chọn tần số của âm đó.")
    elif topic == "Mono và stereo":
        st.caption("Dùng tai nghe hoặc hai loa và tắt chế độ mono của thiết bị. Đoạn nào có hai kênh giống nhau?")
    elif topic == "Vị trí stereo":
        st.caption("Dùng tai nghe hoặc hai loa trái/phải. A nằm giữa. Chọn phía bạn nghe thấy ở B.")
    elif topic == "Attack của compressor":
        st.caption("So đầu nốt mạnh của B với A. Attack càng ngắn, compressor càng nhanh hạ mức sau khi tín hiệu vượt ngưỡng.")
    elif topic == "Release của compressor":
        st.caption("So tốc độ âm nền hồi lại sau mỗi nốt mạnh trong B với A. Hai đoạn đã cân RMS.")
    elif topic == "EQ dải giữa":
        st.caption("Mỗi đoạn có ba âm sin. So mức của âm giữa với hai âm còn lại khi chuyển từ A sang B.")
    elif topic == "Saturation":
        st.caption("Nghe các họa âm phía trên nốt gốc. Chọn mức drive ở B so với A.")
    elif topic == "Đuôi reverb":
        st.caption("Nghe phần vang sau tiếng gõ. So thời gian tiếng vang nhỏ dần trong B với A.")
    elif topic == "Độ lệch cao độ":
        st.caption("Ngân theo A và giữ nốt khi B vang lên. B có thể trùng A hoặc lệch chưa tới một bán âm.")
    elif topic == "Hợp âm bảy":
        st.caption("A là nốt gốc. Trong B, nghe khoảng cách từ gốc đến nốt ba, năm và bảy của hợp âm.")
    elif topic == "Chuyển hợp âm sau V7":
        st.caption(("A là hợp âm chủ I. " if level == 0 else "A là hợp âm ii7. ") +
                   "Trong B, nghe V7 rồi xác định hợp âm cuối. Ở mức 3, hai đáp án có cùng nốt trầm.")
    elif topic == "Xác định BPM":
        st.caption("A là mốc 120 BPM. Gõ theo B và chọn tốc độ của B. Khi lặp, bỏ qua khoảng nối cuối đoạn.")
    elif topic == "Chia phách":
        st.caption("A đánh phách bằng tiếng thấp. Trong B, đếm số tiếng cao trong một phách, kể cả tiếng trùng đầu phách.")
    elif topic == "Nhấn lệch phách":
        st.caption("A có các tiếng cao đều nhau. Trong B, nghe tiếng cao mạnh hơn nằm ở đâu so với tiếng phách thấp.")


def clear_round() -> None:
    for key in ("ear_plan", "ear_answers", "ear_feedback"):
        st.session_state.pop(key, None)


def round_page(path: Path) -> None:
    state = st.session_state
    if "ear_plan" not in state:
        state.ear_plan = plan(path, datetime.now(LOCAL_ZONE).date())
        state.ear_answers = []
        state.ear_feedback = False
    items: tuple[Item, ...] = state.ear_plan
    answers: list[Answer] = state.ear_answers
    st.caption("Ưu tiên câu đến hạn, rồi chủ đề vừa nhầm. Mỗi lần kiểm tra sẽ lưu vào lịch sử chủ đề. "
               "Đổi bài nghe sẽ kết thúc lượt ôn.")
    st.progress(len(answers) / len(items), text=f"Đã trả lời {len(answers)}/{len(items)} câu")
    if state.ear_feedback:
        result = answers[-1]
        q = result.question
        trial = make_trial(q.topic, q.index, q.level)
        labels = CHOICES[q.topic]
        st.subheader(f"Câu {len(answers)} · {q.topic}")
        st.write(f"Bạn chọn **{labels[result.selected]}**. Đáp án là **{labels[result.correct]}**.")
        st.write(trial.explanation)
        st.caption("Mẫu tổng hợp chỉ kiểm tra khác biệt trong câu này. Đổi A/B rồi tái tạo trên nhạc cụ của bạn.")
        trial_player(trial, "Nghe lại A/B sau khi chấm")
        label = "Câu tiếp theo" if len(answers) < len(items) else "Xem kết quả lượt ôn"
        if st.button(label, key=f"advance-{q.topic}-{q.index}"):
            state.ear_feedback = False
            st.rerun()
        return
    if len(answers) == len(items):
        correct = sum(r.selected == r.correct for r in answers)
        st.subheader(f"Kết quả lượt ôn · đúng {correct}/{len(items)}")
        st.table([{"Chủ đề": r.question.topic, "Mức": r.question.level+1,
                   "Bạn chọn": CHOICES[r.question.topic][r.selected],
                   "Đáp án": CHOICES[r.question.topic][r.correct],
                   "Kết quả": "Đúng" if r.selected == r.correct else "Ôn lại"} for r in answers])
        st.caption("Kết quả năm câu chưa xác nhận thành thạo. Ngày mai hãy thử mẫu mới và so lại ở cùng mức.")
        for result in answers:
            if result.selected != result.correct:
                topic = result.question.topic
                st.button(f"Luyện lại · {topic}", key=f"retry-{topic}",
                          on_click=state.update, args=({"ear_topic": topic},))
        st.button("Bắt đầu lượt ôn mới", on_click=clear_round)
        return
    item = items[len(answers)]
    topic = item.topic
    q = next_question(path, topic)
    trial = make_trial(topic, q.index, q.level)
    st.subheader(f"Câu {len(answers)+1}/5 · {topic} · Mức {q.level+1}")
    st.caption(item.reason)
    prompt(topic, q.level)
    trial_player(trial, "Lặp A/B tại cùng vị trí")
    with st.form(f"round-{topic}-{q.index}"):
        choice = st.radio("Bạn nghe thấy gì?", trial_choices(topic, q.level), index=None)
        if st.form_submit_button("Kiểm tra"):
            if choice is None:
                st.info("Chọn một đáp án sau khi nghe.")
                return
            selected = CHOICES[topic].index(choice)
            try:
                saved = record(path, topic, q.index, q.level, selected, trial.correct)
            except sqlite3.Error:
                st.error("Không lưu được lượt nghe. Kiểm tra thư viện rồi thử lại.")
                return
            if not saved:
                st.warning("Câu này đã được lưu ở phiên khác. Tải lại trước khi tiếp tục.")
                return
            answers.append(Answer(q, selected, trial.correct))
            state.ear_feedback = True
            st.rerun()


def contrast_panel(topic: str, history: dict[int, tuple[int, int, int]]) -> None:
    pairs = confusions(history)
    if not pairs:
        return
    labels = CHOICES[topic]
    with st.expander("So sánh những đáp án đã nhầm"):
        st.caption(f"Xét {min(len(history), 20)} câu gần nhất. Mẫu số là số lần gặp cùng đáp án đúng "
                   "ở cùng mức. Ít lượt nghe chưa đủ để kết luận về kỹ năng.")
        st.table([{"Mức": p.level+1, "Đáp án": labels[p.correct], "Đã chọn": labels[p.selected],
                   "Số lần nhầm": f"{p.count}/{p.opportunities}", "Câu gần nhất": p.latest+1}
                  for p in pairs])
        selected = st.selectbox("Câu để đối chiếu", [p.latest for p in pairs],
                                format_func=lambda i: f"Câu {i+1}", key=f"contrast-{topic}-{len(history)}")
        level, answer, correct = history[selected]
        if not st.checkbox("Nghe mẫu gốc và mẫu theo lựa chọn", key=f"hear-{topic}-{selected}"):
            return
        original = make_trial(topic, selected, level)
        if original.correct != correct or answer not in range(len(trial_choices(topic, level))):
            st.warning("Không tái tạo được đáp án của câu cũ. Hãy thử một câu mới.")
            return
        other = contrast_example(topic, selected, level, answer)
        st.write(f"**Gốc · {labels[correct]}**")
        st.write(original.explanation)
        st.write(f"**Bạn chọn · {labels[answer]}**")
        st.write(other.explanation)
        st.caption("Mỗi nút phát cả câu gồm hai đoạn. Đổi nút ở cùng vị trí rồi nghe trọn từng câu. "
                   "Mẫu thứ hai được tổng hợp theo lựa chọn của bạn. Nghe lại không ghi điểm.")
        with st.container(key="ear-contrast"):
            html(wav_loop_html(original.audio, other.audio, labels=("Gốc", "Bạn chọn")), height=95)


def detail_panel(task: Exercise, result: Result, data: bytes, key: str) -> None:
    pitch = task.topic == PITCH
    with st.expander("Soi từng mốc và nghe đối chiếu"):
        if pitch:
            st.caption("Mỗi chấm là tâm khung 64 ms có cao độ được nhận diện. Khoảng trống chưa có số đo. "
                       "Âm bội có thể gây nhầm quãng tám. So chỗ lệch với nốt chuẩn, rồi thu lại riêng một nốt.")
            st.scatter_chart([{"Giây": p.time_s, "Lệch (cent)": p.error,
                               "Trong ngưỡng": "Có" if abs(p.error) <= task.tolerance else "Không"}
                              for p in result.points if p.error is not None],
                             x="Giây", y="Lệch (cent)", color="Trong ngưỡng")
            st.caption("Nốt chuẩn chỉ phát ở các khung đo được. Mốc 0 cent là đúng tần số đích.")
        else:
            st.dataframe([{"Tiếng": i, "Thu (s)": round(p.time_s, 4),
                           "Đích (s)": round(p.target, 4) if p.target is not None else None,
                           "Lệch (ms)": round(p.error, 1) if p.error is not None else None}
                          for i, p in enumerate(result.points, 1)], hide_index=True)
            st.caption("Căn mẫu theo tiếng đầu phát hiện được. Mốc có độ phân giải khoảng 10 ms. "
                       "Nếu đếm khác số tiếng, không gán sai lệch từng tiếng. Nghe lại từ đầu và đếm cùng mẫu.")
        st.download_button("Tải số đo từng mốc CSV", trace_csv(task, result), "moc-luyen-tai.csv",
                           "text/csv", key=key+"-csv", on_click="ignore")
        st.caption("Tải trước khi sang lượt mới. Lịch sử chỉ giữ kết quả và nhận xét tóm tắt.")
        if st.checkbox("So bản thu với mẫu chuẩn", key=key+"-compare"):
            clips = comparison_audio(task, result, data)
            with st.container(key="imitation-compare"):
                html(wav_loop_html(*clips, labels=("Bản thu", "Mẫu chuẩn")), height=95)
            st.caption("Nghe kênh có năng lượng lớn nhất. Hai đoạn được cân theo đỉnh, "
                       "độ to cảm nhận có thể khác. Đổi qua lại tại cùng mốc rồi thu lại.")
