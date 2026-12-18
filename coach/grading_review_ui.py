"""Listen independently, then compare the locked observation with the local grade."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header

from .grade_cases import digest, stored
from .grading_examples import example, examples
from .grading_library import citation, ensure_index
from .retrieval_eval import blank_template, evaluate, source_catalog, summary as retrieval_summary
from .grading_reviews import (
    CRITERIA, DECISIONS, LABELS, RATINGS, bundle, case_id, history, import_bundles,
    FL_RESULTS, aggregate_report, pilot_report, reviewer_id, revoke_training, submit, summary,
)
from .history import database

DEMO_NAMES = {"arrangement":"Pop ballad · Verse và chorus", "pocket":"Pop R&B · Phách đen",
              "lowend":"Melodic trap · Kick và 808", "vocal":"V-Pop · Hai âm mô phỏng bè đôi",
              "voicing":"Pop ballad · Hợp âm ba", "melody":"Ballad · Giai điệu và MIDI",
              "selection":"Synth-pop · Chọn âm", "design":"Synth-pop · Envelope",
              "mastering":"Dance-pop · Kiểm tra đỉnh bản master", "mixing":"Synth-pop · Stereo và mono"}


@st.cache_data(show_spinner=False)
def demo_cases() -> list[dict]:
    with closing(sqlite3.connect(":memory:")) as conn:
        return [case for case in examples(conn) if case["take"] == "context"]


def listen(case: dict, demo: bool) -> bool:
    st.subheader("Nghe bản A")
    st.text(case["goal"])
    st.caption(" · ".join([*case["genres"],case["stage"]]))
    if case["sections_s"]:
        a,b,c,d = case["sections_s"]
        st.caption(f"Verse {a:g}–{b:g} s · Chorus {c:g}–{d:g} s")
    if case["bpm"] is not None:
        origin = case["grid_origin_s"]
        st.caption(f"{case['bpm']:g} BPM" + (f" · Mốc phách {origin:g} s" if origin is not None else ""))
    sounds = {}
    if demo:
        _, mix, _, stems = example(case["skill"])
        sounds = {"mix":mix,**stems}
        if "midi" in case["inputs"]:
            from .midi_reference import octave_example
            sounds["midi"] = octave_example()
    for role, expected in case["inputs"].items():
        label = {"mix":"Mix A","pulse":"Bè phách đen","kick":"Kick","808":"808",
                 "lead":"Giọng chính","double":"Bè đôi","keys":"Đàn","patch":"Nhạc cụ riêng",
                 "solo":"Giai điệu đơn âm","midi":"MIDI tham chiếu"}.get(role,role)
        if demo:
            st.caption(label)
        else:
            upload = st.file_uploader(label,type=["mid","midi"] if role=="midi" else ["wav"],key=f"review-{role}-{expected}")
            if upload:
                sounds[role] = upload.getvalue()
        if role in sounds:
            if digest(sounds[role]) != expected:
                st.error(f"{label} khác tệp đã dùng để chấm. Chọn lại đúng WAV.")
                return False
            if role == "midi":
                st.text(case["grade"]["measurements"].get("midi_voice", ""))
                st.download_button("Tải MIDI để đối chiếu", sounds[role], "reference.mid", "audio/midi")
            else:
                st.audio(sounds[role],format="audio/wav")
    if len(sounds) != len(case["inputs"]):
        st.info("Chọn đủ các tệp gốc để nghe. Ứng dụng đối chiếu mã kiểm tra từng tệp.")
        return False
    return True


def blind_form(conn: sqlite3.Connection, case: dict, name: str, key: str) -> None:
    st.subheader("Nhận xét độc lập")
    st.caption("Phiếu đầu tiên được giữ nguyên sau khi mở gợi ý của gia sư.")
    with st.form("listen-"+key):
        label = st.selectbox("Bạn nghe thấy gì so với mục tiêu?",LABELS,index=None,key="blind_label"+key)
        left,right = st.columns(2)
        start = left.number_input("Bắt đầu (s)",min_value=0.,value=None,step=.01)
        end = right.number_input("Kết thúc (s)",min_value=0.,value=None,step=.01)
        st.caption("Để trống cả hai mốc nếu chưa định vị được.")
        note = {"label":label, "window_s":None if start is None and end is None else [start,end],
                "evidence":st.text_area("Bằng chứng nghe được",max_chars=2000),
                "limitation":st.text_area("Giới hạn của nhận xét",max_chars=2000),
                "check":st.text_area("Cách kiểm tra lại trong FL Studio",max_chars=2000)}
        if st.form_submit_button("Lưu phiếu nghe",type="primary"):
            submit(conn,case,name,note,None,0)
            st.rerun()


def audit_form(conn: sqlite3.Connection, case: dict, name: str, rows: list[dict], key: str) -> None:
    note = rows[0]["note"]
    st.subheader("Đối chiếu với gia sư",divider="violet")
    left,right = st.columns(2)
    with left, render_item_card("audit-listener", "Phiếu nghe của bạn"):
        st.text(note["label"])
        if note["window_s"]:
            st.caption("–".join(map(str,note["window_s"]))+" s")
        for field in ("evidence","limitation","check"):
            st.text(note[field])
    with right, render_item_card("audit-tutor", "Gợi ý của gia sư"):
        grade = case["grade"]
        if grade["window_s"]:
            st.caption("–".join(map(str,grade["window_s"]))+" s")
        for field in ("keep","priority","limitation","action","check"):
            st.text(grade[field])
        from .grading_ui import display_grade_context
        display_grade_context(grade)
        for source in grade["sources"]:
            st.link_button(source["author"]+" · "+source["section"],citation(source))
    last = rows[-1]["audit"]
    with st.form(f"audit-{key}-{len(rows)}"):
        decision = st.selectbox("Kết luận",DECISIONS,index=DECISIONS.index(last["decision"]) if last else None,
                                key="audit_decision"+key)
        reason = st.text_area("Vì sao bạn chọn kết luận này?",last["reason"] if last else "",
                              max_chars=2000,key="audit_reason"+key)
        other = st.text_area("Cách xử lý khác nếu có",last["alternative"] if last else "",max_chars=2000)
        ratings = {}
        for field,title in CRITERIA.items():
            default = RATINGS.index(last["ratings"][field]) if last else 2
            ratings[field] = st.radio(title,RATINGS,index=default,horizontal=True)
        trial = last.get("fl_trial", {}) if last else {}
        st.write("**Thực hành trong FL Studio**")
        st.caption("Quan sát người học thử thao tác được gợi ý trên cùng đoạn. "
                   "Giữ nguyên các yếu tố khác rồi nghe lại A/B ở cùng mức phát. "
                   "Nếu chỉ đọc hướng dẫn, chọn Chưa quan sát.")
        result = st.radio("Kết quả người học thực hiện", FL_RESULTS,
                          index=FL_RESULTS.index(trial.get("result", FL_RESULTS[0])), horizontal=True)
        observation = st.text_area("Điều quan sát được trong FL Studio", trial.get("observation", ""),
                                   placeholder="Ghi bước đã làm, chỗ cần giúp và cách thử lại. Bỏ thông tin cá nhân.",
                                   max_chars=2000)
        if st.form_submit_button("Lưu đối chiếu",type="primary"):
            audit = dict(decision=decision,reason=reason,alternative=other,ratings=ratings)
            if result != FL_RESULTS[0] or observation.strip():
                audit["fl_trial"] = dict(result=result, observation=observation.strip())
            submit(conn,case,name,note,audit,len(rows))
            st.rerun()


def review_page(path: Path) -> None:
    render_page_header("Duyệt nhận xét", "Nghe bản A và ghi phiếu trước khi đối chiếu với gia sư.", "SẢN XUẤT & ĐÁNH GIÁ", "produce")
    with database(path) as conn:
        try:
            review_panel(conn)
        except ValueError as exc:
            st.error(str(exc))


def retrieval_panel(conn: sqlite3.Connection) -> None:
    st.subheader("Đánh giá truy xuất nguồn")
    st.write("Ghi câu hỏi của người học và mục nguồn chấp nhận được trước khi chạy tra cứu. "
             "Lặp một câu trên nhiều dòng nếu có nhiều đáp án. Để trống cả ID và mục cho câu ngoài phạm vi.")
    ensure_index(conn)
    with st.expander("Danh mục ID và mục nguồn"):
        st.table([{"source_id": source, "section": section} for source, section in
                  conn.execute("SELECT id,section FROM grade_sources ORDER BY id,section")])
    st.code("question,source_id,section", language=None)
    left, right = st.columns(2)
    left.download_button("Tải mẫu câu hỏi CSV", blank_template(), "questions.csv", "text/csv", on_click="ignore")
    right.download_button("Tải danh mục nguồn CSV", source_catalog(conn), "sources.csv", "text/csv", on_click="ignore")
    upload = st.file_uploader("Câu hỏi đã gán nhãn (CSV UTF-8)", type=["csv"])
    if upload is None:
        return
    results = evaluate(conn, upload.getvalue())
    report = retrieval_summary(results)
    known, outside = report["known"], report["outside"]
    a, b, c = st.columns(3)
    a.metric("Đúng mục đầu tiên", f"{report['top1']}/{known}" if known else "Chưa có câu")
    b.metric("Đúng trong ba mục đầu", f"{report['top3']}/{known}" if known else "Chưa có câu")
    c.metric("Trả rỗng đúng", f"{report['correctly_empty']}/{outside}" if outside else "Chưa có câu")
    st.download_button("Tải kết quả truy xuất JSON", json.dumps(report, indent=2), "retrieval.json",
                       "application/json", on_click="ignore")
    st.caption("JSON lưu số liệu tổng hợp và mã phiên bản chỉ mục. Câu hỏi và đáp án chỉ hiển thị trong phiên này.")
    if st.checkbox("Chỉ xem câu cần kiểm tra lại"):
        results = [item for item in results if (item.rank != 1 if item.expected else bool(item.returned))]
        if not results:
            st.info("Không còn câu cần kiểm tra lại trong tệp này.")
            return
    st.dataframe([{"Câu hỏi": item.query,
                   "Mục chấp nhận": " | ".join(f"{key} · {section}" for key, section in item.expected) or "Ngoài phạm vi",
                   "Kết quả theo thứ tự": " | ".join(f"{key} · {section}" for key, section in item.returned) or "Trống",
                   "Hạng đúng đầu tiên": item.rank} for item in results], hide_index=True)
    st.caption("Tỷ lệ tính trên câu hỏi khác nhau trong tệp này. Khi thay danh mục hoặc thuật toán, chạy lại cùng CSV rồi thử thêm câu mới.")


def review_panel(conn: sqlite3.Connection) -> None:
    with st.expander("Nhập phiếu từ máy khác"):
        files = st.file_uploader("Gói phiếu duyệt JSONL", type=["jsonl"], accept_multiple_files=True)
        if files and st.button("Nhập ca và lịch sử duyệt"):
            count = import_bundles(conn, (file.getvalue() for file in files))
            st.success(f"Đã xử lý {count} gói. Chọn ca trong thư viện để xem lại.")
    source = st.radio("Nguồn bài",["Ca mẫu","Ca đã lưu","Báo cáo pilot","Đánh giá truy xuất nguồn"],horizontal=True)
    if source == "Đánh giá truy xuất nguồn":
        retrieval_panel(conn)
        return
    demos = demo_cases()
    saved = stored(conn)
    if source == "Báo cáo pilot":
        st.subheader("Độ phủ và kết quả duyệt")
        include_demo = st.checkbox("Bao gồm ca tổng hợp")
        cases = [case for case in saved if include_demo or case["provenance"] != "synthetic"]
        if not cases:
            st.info("Chưa có ca phù hợp. Lưu ca từ màn hình chấm bài để bắt đầu.")
            return
        totals,details = pilot_report(conn,cases)
        with render_item_card("pilot-totals"):
            st.caption("Mỗi mã đóng góp một phiếu mới nhất trên mỗi ca. Tỷ số tính trên các phiếu đã đánh giá tiêu chí. "
                       "Dấu — nghĩa là chưa có đánh giá. Cột cuối đếm số lần bắt lỗi oan trên các phiếu xác nhận bài đã ổn.")
            st.dataframe(totals,hide_index=True,use_container_width=True)
            st.caption("Trung vị giao / hợp chỉ tính phiếu có cả hai đoạn, kể cả khi không trùng nhau. "
                       "Tỷ lệ tự làm chỉ tính phiếu có quan sát trong FL Studio. "
                       "Nhiều người có thể cùng ghi nhận một lượt thử. Kết quả chưa xác nhận thành thạo.")
            st.download_button("Tải báo cáo tổng hợp JSON",
                               json.dumps(aggregate_report(totals, include_demo), ensure_ascii=False, indent=2),
                               "pilot-report.json", "application/json")
        if details:
            with render_item_card("pilot-details", "Tra cứu phiếu"):
                st.caption("Giao / hợp là tỷ lệ thời gian hai đoạn trùng nhau trên tổng vùng được đánh dấu. "
                           "Ô trống nghĩa là thiếu ít nhất một mốc. Dùng dự án và take để mở lại ở Ca đã lưu.")
                st.dataframe(details,hide_index=True,use_container_width=True)
        return
    demo = source == "Ca mẫu"
    if demo:
        case = st.selectbox("Bài luyện",demos,format_func=lambda c:DEMO_NAMES[c["skill"]])
        st.caption("Audio tổng hợp để thử quy trình. Các phiếu này thuộc tập thử.")
    elif saved:
        case = st.selectbox("Dự án và take",saved,format_func=lambda c:c["project"]+" · "+c["take"])
        demo = case in demos
    else:
        st.info("Lưu một lượt ở Chấm bài sản xuất hoặc nhập gói phiếu duyệt.")
        return
    if case["rights"] == "training-authorized" and st.button("Thu hồi quyền huấn luyện trên máy"):
        revoke_training(conn,case)
        st.rerun()
    name = st.text_input("Mã người duyệt",max_chars=80,placeholder="Mỗi người dùng một mã riêng")
    with render_item_card("review-listen"):
        ready = listen(case,demo)
    if not name.strip():
        st.caption("Nhập mã để ghi phiếu nghe độc lập.")
        return
    name = reviewer_id(name)
    key = case_id(case)+name
    records = history(conn,case)
    own = records.get(name,[])
    if not own:
        if ready:
            blind_form(conn,case,name,key)
        return
    if ready:
        audit_form(conn,case,name,own,key)
    if own[-1]["audit"]:
        report = summary(records)
        st.success(f"Đã lưu · {report['completed']} người hoàn tất · {report['agreement']}")
        with st.expander("Lịch sử và các ý kiến khác"):
            completed = [(reviewer, entries) for reviewer, entries in records.items() if entries[-1]["audit"]]
            for column, (index, (reviewer, entries)) in card_grid(list(enumerate(completed)), 2):
                with column, render_item_card(f"review-log-{index}", reviewer):
                    st.json(entries,expanded=False)
            st.json(report["ratings"],expanded=False)
        if case["rights"] == "local-only" and case["review"] == "draft":
            st.download_button("Xuất ca và phiếu duyệt",bundle(case,records),"phieu-duyet.jsonl",
                               "application/x-ndjson")
