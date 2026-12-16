from io import BytesIO
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header
import soundfile as sf
from streamlit.components.v1 import html
from streamlit.runtime.uploaded_file_manager import UploadedFile

from .ab_player import loop_html
from .audio import analyze, Report
from .grade_cases import digest, line, make_case, save_case, stored, validate
from .grading import Exercise, GENRES, RUBRICS, grade
from .grading_library import citation, ensure_index, retrieve
from .history import database, snapshot
from .reference import matching_gains
from .preferences import model_name
from .tutor import LocalOllama
from .time_views import waveform
from .studio_ui import CHART_STYLE


def read_upload(file: UploadedFile) -> Report:
    return analyze(file.getvalue())


def mark_sections(report: Report, identity: str) -> tuple[float, ...]:
    duration = len(report.samples) / report.rate
    keys = [f"marker-{identity}-{i}" for i in range(4)]
    st.caption("Kéo trên dạng sóng rồi gán vùng cho verse hoặc chorus. Bạn cũng có thể nhập giây bên dưới.")
    chart = {
        **CHART_STYLE,
        "mark":{"type":"area","color":"#52d9ae","opacity":.8}, "height":120,
        "params":[{"name":"region","select":{"type":"interval","encodings":["x"],"zoom":False,
                                             "mark":{"fill":"#bc9aff","fillOpacity":.45}}}],
        "encoding":{
            "x":{"field":"start","type":"quantitative","title":"Giây","scale":{"domain":[0,duration],"nice":False}},
            "y":{"field":"low","type":"quantitative","title":"FS"},
            "y2":{"field":"high"},
        },
    }
    event = st.vega_lite_chart(pd.DataFrame(waveform(report,0.,duration)),chart,
                               key="mark-"+identity,use_container_width=True,on_select="rerun")
    selection = event.selection.get("region",{}).get("start",[])
    if len(selection) == 2:
        start,end = sorted(max(0.,min(duration,t)) for t in selection)
        st.caption(f"Đang chọn {start:.3f}–{end:.3f} s")
        for i,(column,name) in enumerate(zip(st.columns(2),("verse","chorus"))):
            if column.button("Gán cho "+name):
                st.session_state[keys[2*i]] = start
                st.session_state[keys[2*i+1]] = end
    values = []
    for i,label in enumerate(("Verse bắt đầu (s)","Verse kết thúc (s)","Chorus bắt đầu (s)","Chorus kết thúc (s)")):
        if i % 2 == 0:
            columns = st.columns(2)
        values.append(columns[i%2].number_input(label,min_value=0.,step=.01,format="%.3f",key=keys[i]))
    return tuple(values)


def comparison(a: Report, b: Report, window: list[float] | None, key: str) -> list[float] | None:
    common = min(len(r.samples)/r.rate for r in (a,b))
    if window and window[1] > common:
        st.warning("B thiếu một phần đoạn được đánh dấu. Xuất lại B cùng vùng Playlist để so đoạn này.")
        return None
    start,stop = window or (0.,common)
    end = min(start+8,stop)
    if stop-start > 8:
        start = st.slider("Đầu vòng lặp 8 giây (s)",start,stop-8,start,step=.01,key="loop-"+key)
        end = min(stop,start+8)
    gains = matching_gains(a,b)
    html(loop_html(a,b,start,gains or (0.,0.),end=end),height=95)
    level = "Đã cân loudness" if gains else "Chưa đo đủ LUFS để cân mức"
    st.caption(f"{level} · {start:.3f}–{end:.3f} s")
    return [start,end]


def grading_page(path: Path) -> None:
    render_page_header("Chấm bài sản xuất", "Gia sư dùng số đo trên máy và ghi chú có nguồn. Bạn quyết định lựa chọn âm nhạc sau khi nghe.", "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    with database(path) as conn:
        ensure_index(conn)
        with st.expander("Tra cứu tài liệu trên máy"):
            query = st.text_input("Tìm nguyên tắc hoặc thao tác",max_chars=300,placeholder="Ví dụ · đuôi bass")
            if query.strip():
                hits = retrieve(conn,query,limit=3)
                if not hits:
                    st.info("Chưa tìm thấy mục phù hợp. Thử tên thao tác hoặc kỹ năng.")
                for column, (index, source) in card_grid(list(enumerate(hits))):
                    with column, render_item_card(f"source-{index}", description=source["note"]):
                        st.link_button(source["author"]+" · "+source["section"], citation(source),
                                       use_container_width=True)
        with st.expander("Ca đã lưu trên máy"):
            history = stored(conn)
            if history:
                n = st.selectbox("Dự án và take", range(len(history)), format_func=lambda i: history[i]["project"]+" · "+history[i]["take"])
                previous = history[n]
                with render_item_card("stored-grade", "Ưu tiên nghe lại", previous["grade"]["priority"]):
                    if previous["revision"]:
                        st.text(previous["revision"].get("choice") or "Chưa ghi lựa chọn")
                    if previous["reflection"]:
                        st.text(previous["reflection"])
                with render_item_card("stored-practice", "Bài luyện tiếp theo", previous["grade"]["next_exercise"]):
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
    if skill == "arrangement" and st.checkbox("Tôi đã đánh dấu verse và chorus",key="sections-"+assets["mix"]):
        task.sections = mark_sections(report,assets["mix"])
        if not task.sections[1] or not task.sections[3]:
            st.info("Đặt mốc cho cả verse và chorus để đối chiếu hai đoạn.")
            return
    if skill == "pocket":
        task.bpm = st.number_input("BPM",min_value=20.,max_value=400.,value=None,key="bpm-"+assets["mix"])
        task.origin = st.number_input("Vị trí một phách đã biết (s)",min_value=0.,value=None,key="origin-"+assets["mix"])
    if skill != "arrangement":
        names = {"pulse":"Bè chơi theo phách đen"} if skill == "pocket" else {"kick":"Kick","808":"808"}
        for role,label in names.items():
            f = st.file_uploader("Stem A · "+label,type=["wav"],key="grade_stem_"+role)
            if f:
                task.stems[role] = read_upload(f)
                assets[role] = digest(f.getvalue())
        task.aligned = st.checkbox("Các stem xuất cùng vùng Playlist với mix A" +
                                   (" và bè chơi theo phách đen" if skill == "pocket" else ""),
                                   key="stem-align-"+digest(str(assets).encode()))
    with st.spinner("Đang đối chiếu số đo và tài liệu…"):
        result = grade(conn,report,task)
    keep, priority = st.columns(2, gap="small")
    with keep:
        render_item_card("grade-keep", "Điểm nên giữ", result["keep"])
    with priority, render_item_card("grade-priority", "Ưu tiên nghe lại", result["priority"]):
        st.caption("Mục tiêu · "+goal)
    window = result["window_s"]
    if window:
        clip = BytesIO()
        first, last = (round(t * report.rate) for t in window)
        sf.write(clip, report.samples[first:max(first+1,last)], report.rate, format="WAV", subtype="FLOAT")
        with render_item_card("grade-listen", "Nghe lại đoạn đã chọn"):
            st.audio(clip.getvalue(),format="audio/wav")
            st.caption(f"Đoạn A · {window[0]:.2f}–{window[1]:.2f} s")
    for column, (key, title, description) in card_grid((
        ("grade-action", "Thử trong FL Studio", result["action"]),
        ("grade-check", "Kiểm tra bản B", result["check"]),
    ), 2):
        with column:
            render_item_card(key, title, description)
    with st.expander("Bằng chứng, giới hạn và tài liệu"):
        st.write(result["kind"], result["measurements"])
        st.write("**Nhận định cần nghe lại**",result["limitation"])
        for column, (index, source) in card_grid(list(enumerate(result["sources"])), 2):
            with column, render_item_card(f"grade-citation-{index}", description=source["note"]):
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
        b_id = digest(b.getvalue())
        pair = digest(str((assets,b_id,skill,task.sections,task.origin,task.bpm,task.aligned)).encode())
        aligned = st.checkbox("A và B cùng mốc bắt đầu",key="align-"+pair)
        loop = comparison(report,second,window,pair) if aligned else None
        revision = dict(sha256=b_id,measurements=snapshot(second),aligned=aligned,loop_s=loop)
        if aligned and task.skill == "arrangement" and task.sections:
            if task.sections[-1] <= len(second.samples)/second.rate and st.checkbox("B giữ nguyên các mốc verse và chorus",key="same-"+pair):
                other = grade(conn,second,task)["measurements"]
                revision["section_rms"] = {part:other[part] for part in ("verse_rms","chorus_rms")}
                st.bar_chart({"A":[result["measurements"][k] for k in revision["section_rms"]],
                              "B":list(revision["section_rms"].values()),"Đoạn":["Verse","Chorus"]},
                             x="Đoạn",y=["A","B"],stack=False,color=["#52d9ae","#b7a2f7"],
                             y_label="RMS (FS)")
        revision["choice"] = st.radio("Sau khi nghe A/B",["Giữ A","Chọn B","Chưa nghe rõ khác biệt"],
                                      index=None,horizontal=True,key="choice-"+pair)
        reflection = st.text_area("Vì sao bạn chọn như vậy?",key="reason-"+pair)
        if revision["choice"] and not reflection.strip():
            st.info("Ghi lý do để lưu lựa chọn cùng lượt nghe.")
            return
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
    render_item_card("next-exercise", "Bài luyện tiếp theo", result["next_exercise"])

