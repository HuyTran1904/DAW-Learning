from io import BytesIO
from pathlib import Path
import sqlite3

import streamlit as st
import soundfile as sf
from streamlit.components.v1 import html
from streamlit.runtime.uploaded_file_manager import UploadedFile

from .ab_player import loop_html
from .audio import analyze, Report
from .grade_cases import digest, line, make_case, save_case, stored, validate
from .grading import Exercise, GENRES, RUBRICS, grade
from .grading_library import citation, ensure_index
from .history import database, snapshot
from .reference import matching_gains
from .preferences import model_name
from .tutor import LocalOllama


def read_upload(file: UploadedFile) -> Report:
    return analyze(file.getvalue())


def grading_page(path: Path) -> None:
    st.title("Chấm bài sản xuất")
    st.caption("Gia sư dùng số đo trên máy và ghi chú có nguồn. Bạn quyết định lựa chọn âm nhạc sau khi nghe.")
    with database(path) as conn:
        with st.expander("Ca đã lưu trên máy"):
            history = stored(conn)
            if history:
                n = st.selectbox("Dự án và take", range(len(history)), format_func=lambda i: history[i]["project"]+" · "+history[i]["take"])
                previous = history[n]
                st.write(previous["grade"]["priority"])
                st.download_button("Xuất ca đã lưu", line(previous)+"\n", "ca-da-luu.jsonl")
            else:
                st.caption("Chưa lưu ca chấm nào.")
        try:
            panel(conn, model_name(path))
        except ValueError as exc:
            st.error(str(exc))


def panel(conn: sqlite3.Connection, model: str) -> None:
    tags = st.multiselect("Thể loại", GENRES, default=["Mainstream pop"])
    skill = st.selectbox("Kỹ năng", list(RUBRICS), format_func=RUBRICS.get)
    col1,col2 = st.columns(2)
    stage = col1.selectbox("Giai đoạn", ["Demo","Arrangement","Mix","Master"])
    goal = col2.text_input("Mục tiêu của lần sửa", RUBRICS[skill], key="goal_"+skill)
    with st.expander("Ngôn ngữ và thị trường"):
        language = st.text_input("Ngôn ngữ lời hát")
        market = st.text_input("Thị trường", placeholder="V-Pop, C-Pop…")
    a = st.file_uploader("Bản A · WAV",type=["wav"],key="grade_a")
    if a is None:
        st.info("Tải bản A để nghe và bắt đầu chấm.")
        return
    report = read_upload(a)
    st.audio(a.getvalue(),format="audio/wav")
    task = Exercise(skill,tags,goal,stage,market,language)
    assets = {"mix": digest(a.getvalue())}
    if skill == "arrangement" and st.checkbox("Tôi đã đánh dấu verse và chorus"):
        task.sections = tuple(st.number_input(label, min_value=0.,step=.1,value=0.) for label in
                              ("Verse bắt đầu (s)","Verse kết thúc (s)","Chorus bắt đầu (s)","Chorus kết thúc (s)"))
    if skill == "pocket":
        task.bpm = st.number_input("BPM",min_value=20.,max_value=400.,value=None)
        task.origin = st.number_input("Vị trí một phách đã biết (s)",min_value=0.,value=None)
    if skill != "arrangement":
        names = {"pulse":"Bè chơi theo phách đen"} if skill == "pocket" else {"kick":"Kick","808":"808"}
        for role,label in names.items():
            f = st.file_uploader("Stem A · "+label,type=["wav"],key="grade_stem_"+role)
            if f:
                task.stems[role] = read_upload(f)
                assets[role] = digest(f.getvalue())
        task.aligned = st.checkbox("Các stem xuất cùng vùng Playlist với mix A" +
                                   (" và bè chơi theo phách đen" if skill == "pocket" else ""))
    with st.spinner("Đang đối chiếu số đo và tài liệu…"):
        ensure_index(conn)
        result = grade(conn,report,task)
    st.subheader("Điểm nên giữ")
    st.write(result["keep"])
    st.subheader("Ưu tiên nghe lại")
    st.write(result["priority"])
    st.caption("Mục tiêu · "+goal)
    window = result["window_s"]
    if window:
        clip = BytesIO()
        first, last = (round(t * report.rate) for t in window)
        sf.write(clip, report.samples[first:max(first+1,last)], report.rate, format="WAV", subtype="FLOAT")
        st.audio(clip.getvalue(),format="audio/wav")
        st.caption(f"Đoạn A · {window[0]:.2f}–{window[1]:.2f} s")
    st.write("**Thử trong FL Studio**",result["action"])
    st.write("**Kiểm tra bản B**",result["check"])
    with st.expander("Bằng chứng, giới hạn và tài liệu"):
        st.write(result["kind"], result["measurements"])
        st.write("**Nhận định cần nghe lại**",result["limitation"])
        for source in result["sources"]:
            st.write(source["note"])
            st.markdown(f"[{source['author']} · {source['title']} · {source['section']}]({citation(source)})")
    if model:
        with st.expander("Hỏi gia sư về lượt chấm này"):
            question = st.text_input("Câu hỏi cho Ollama trên máy", max_chars=500)
            if st.button("Gửi câu hỏi và bằng chứng", disabled=not question.strip()):
                topics = {"Bằng chứng cho mục tiêu":result["priority"], "Giới hạn phép đo":result["limitation"],
                          "Thử trong FL Studio":result["action"], "Kiểm tra bản B":result["check"]}
                evidence = {"rubric":result["rubric"], "goal":goal, "observation":result["priority"],
                            "measurements":snapshot(report),"notes":[s["note"] for s in result["sources"]]}
                try:
                    topic = LocalOllama().route(model,question,evidence,list(topics))
                    st.info(topics.get(topic,"Chưa đủ dữ liệu để đánh giá câu hỏi này."))
                except ValueError as exc:
                    st.warning(str(exc))
    st.subheader("Đối chiếu bản B", divider="violet")
    b = st.file_uploader("Bản B · WAV",type=["wav"],key="grade_b")
    revision = None
    reflection = ""
    if b:
        second = read_upload(b)
        st.audio(b.getvalue(),format="audio/wav")
        aligned = st.checkbox("A và B cùng mốc bắt đầu")
        start = window[0] if window else 0.
        if aligned and start < min(len(r.samples)/r.rate for r in (report,second)):
            gains = matching_gains(report,second)
            html(loop_html(report,second,start,gains or (0.,0.)),height=95)
            st.caption("Vòng lặp A/B đã cân loudness." if gains else "Chưa đo đủ LUFS để cân mức vòng lặp.")
        revision = dict(sha256=digest(b.getvalue()),measurements=snapshot(second),aligned=aligned)
        if aligned and task.skill == "arrangement" and task.sections:
            if task.sections[-1] <= len(second.samples)/second.rate and st.checkbox("B giữ nguyên các mốc verse và chorus"):
                other = grade(conn,second,task)["measurements"]
                revision["section_rms"] = {part:other[part] for part in ("verse_rms","chorus_rms")}
                st.bar_chart({"A":[result["measurements"][k] for k in revision["section_rms"]],
                              "B":list(revision["section_rms"].values()),"Đoạn":["Verse","Chorus"]},
                             x="Đoạn",y=["A","B"],stack=False,color=["#52d9ae","#b7a2f7"],
                             y_label="RMS (FS)")
        reflection = st.text_area("Sau khi nghe A/B, bạn chọn bản nào và vì sao?")
    with st.expander("Lưu và xuất ca chấm",expanded=True):
        project = st.text_input("Dự án")
        work = st.text_input("Bài gốc",help="Dùng cùng ID cho mọi take, stem và remix của bài.")
        take = st.text_input("Tên lượt so sánh",placeholder="Demo 01")
        provenance = st.selectbox("Nguồn audio",["user-submission","self-produced"],
                                  format_func=lambda s: "Bản nộp local" if s=="user-submission" else "Audio tự tạo")
        if all(s.strip() for s in (work,project,take)):
            case = make_case(work,project,take,task,result,assets,revision,reflection,provenance)
            validate([case])
            if st.button("Lưu ca trên máy", type="primary"):
                save_case(conn,case)
                st.success("Đã lưu bản nháp.")
            st.download_button("Xuất ca đánh giá JSONL",line(case)+"\n","ca-cham.jsonl","application/x-ndjson")
        else:
            st.caption("Nhập dự án, bài gốc và tên lượt để lưu hoặc xuất JSONL.")
    st.write("**Bài luyện tiếp theo**",result["next_exercise"])

