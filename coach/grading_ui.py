from io import BytesIO
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st
from .ui.components import card_grid, render_item_card, render_page_header
import soundfile as sf
from streamlit.components.v1 import html
from streamlit.runtime.uploaded_file_manager import UploadedFile

from .ab_player import loop_html, wav_loop_html
from .audio import analyze, Report
from .bass_pitch import compare_sustain
from .grade_cases import digest, line, make_case, save_case, stored, validate
from .grading import section_contrast, RECHECK_SKILLS, Exercise, GENRES, RUBRICS, STEM_LABELS, grade, recheck_stems, master_metrics
from .grading_library import citation, ensure_index, retrieve
from .grading_examples import contains_example, practice_files
from .history import database, snapshot
from .mono_check import mono_measurement, mono_preview, describe_mono
from .rhythm_preview import click_preview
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


def play_patch(stem: Report, window: list[float], label: str) -> None:
    first, last = (round(t*stem.rate) for t in window)
    clip = BytesIO()
    sf.write(clip, stem.samples[first:last], stem.rate, format="WAV", subtype="FLOAT")
    st.caption(f"Nghe riêng nhạc cụ {label} · {window[0]:.3f}–{window[1]:.3f} s")
    st.audio(clip.getvalue(), format="audio/wav")


def revision_panel(skill: str, report: Report, result: dict, revision: dict, pair: str,
                   original: dict[str, Report]) -> None:
    stems, hashes = {}, {}
    for role, label in STEM_LABELS[skill].items():
        upload = st.file_uploader("Stem B · "+label, type=["wav"], key=f"revision-{role}-{pair}")
        if upload is not None:
            hashes[role] = digest(upload.getvalue())
            stems[role] = read_upload(upload)
    if len(stems) != len(STEM_LABELS[skill]):
        st.info("Nạp đủ stem B để đo lại đoạn A.")
        return
    if not st.checkbox("Các stem B cùng vùng xuất với mix B", key="same-stems-"+pair+digest(str(hashes).encode())):
        return
    try:
        other = recheck_stems(skill, result["window_s"], report, stems, result["measurements"].get("midi"),
                              reference=result["measurements"])
    except ValueError as exc:
        st.warning(str(exc))
        return
    revision["stem_recheck"] = dict(inputs=hashes, measurements=other)
    if "patch" in stems:
        play_patch(stems["patch"], result["window_s"], "B")
    display_recheck(skill, result, other)
    if skill == "pocket":
        with_click = st.checkbox("Bật click khi đổi bè A/B", value=True, key="pulse-click-"+pair)
        a, b = original["pulse"], stems["pulse"]
        start, end = result["window_s"]
        peak = max(a.peak, b.peak)
        clips = [click_preview(r, other["grid_bpm"], other["grid_origin_s"], start,
                               end=end, common_peak=peak, click_enabled=with_click) for r in (a, b)]
        with st.container(key="pulse-revision"):
            html(wav_loop_html(*clips, labels=("Bè A", "Bè B")), height=95)
        st.caption("Cùng mức giảm và cùng lưới. So vị trí đầu nốt với click rồi tắt click để nghe groove. "
                   "Bỏ qua chỗ nối vòng lặp.")


def display_sections(before: dict, after: dict | None = None) -> None:
    start, verse_end, chorus, stop = before["sections_s"]
    st.caption(f"Verse {start:.3f}–{verse_end:.3f} s · Chorus {chorus:.3f}–{stop:.3f} s.")
    if chorus > verse_end:
        st.caption(f"Khoảng giữa dài {chorus-verse_end:.3f} s được giữ khi nghe qua chỗ chuyển "
                   "và loại khỏi phép đo hai đoạn.")
    values = [("A", before)]
    if after is not None:
        values.append(("B", after))
    for name, entry in values:
        delta = section_contrast(entry)
        if delta is None:
            st.write(f"{name} · Có đoạn im lặng nên chưa tính được chênh lệch dB.")
        else:
            st.write(f"{name} · RMS chorus so với verse {delta:+.2f} dB.")
    if after is not None:
        a, b = section_contrast(before), section_contrast(after)
        if a is not None and b is not None:
            st.write(f"Thay đổi độ tương phản từ A sang B · {b-a:+.2f} dB.")
    st.caption("RMS đo toàn bộ hai vùng đã đánh dấu. Độ tương phản mức âm chưa cho biết hook có nổi bật. "
               "Nghe qua đầu chorus rồi so riêng từng đoạn để kiểm tra nhạc cụ nào thay đổi.")


def display_recheck(skill: str, result: dict, other: dict) -> None:
    before = result["measurements"]
    start, end = other["window_s"]
    st.caption(f"Đo cùng đoạn {start:.2f}–{end:.2f} s ở A và B. {result['limitation']}")
    if skill == "pocket":
        st.write(f"Trung vị trên ba phách · A {before['window_median_ms']:+.0f} ms · "
                 f"B {other['window_median_ms']:+.0f} ms.")
        st.dataframe([{"Phách (s)": round(beat, 4), "A (ms)": round(a, 1),
                       "B (ms)": round(b, 1), "B trừ A (ms)": round(b-a, 1)}
                      for beat, a, b in zip(before["beats_s"], before["errors_ms"], other["errors_ms"])],
                     hide_index=True)
        st.caption("Dương là sau phách, âm là trước phách. Gần lưới hơn chưa chắc hợp ý đồ hơn.")
    elif skill == "melody":
        st.write(f"MIDI {before['midi']} · Độ lệch trung vị A {before['median_cents']:+.1f} cent, "
                 f"B {other['median_cents']:+.1f} cent. Tỷ lệ trong ±50 cent từ "
                 f"{before['within_50_cents_pct']:.0f}% đến {other['within_50_cents_pct']:.0f}%.")
    elif skill in ("selection", "design"):
        from .sound_checks import sound_text
        st.write(f"A · {sound_text(skill,before)}. B · {sound_text(skill,other)}.")
    elif skill == "lowend":
        a, b = before["bass_minus_kick_db"], other["bass_minus_kick_db"]
        st.write(f"RMS 808 so với kick · A {a:+.2f} dB · B {b:+.2f} dB · thay đổi {b-a:+.2f} dB.")
        st.caption("Đo toàn phổ trong vùng đã chọn. Đổi nốt hoặc độ dài tiếng cũng làm đổi RMS. "
                   "So từng stem trước khi kết luận về thay đổi fader.")
    elif skill == "vocal":
        a, b = before["double_minus_lead_db"], other["double_minus_lead_db"]
        st.write(f"Bè đôi so với giọng chính · A {a:+.2f} dB · B {b:+.2f} dB · thay đổi {b-a:+.2f} dB.")
    else:
        st.write(f"MIDI · A {before['chord_midi']} · B {other['chord_midi']}. "
                 f"Khoảng cách hai bè ngoài từ {before['span_semitones']} đến {other['span_semitones']} bán âm.")
    st.caption(result["check"])


def play_mono(report: Report, window: list[float], label: str) -> None:
    st.caption(f"Bản {label} · So cùng đoạn, giữ nguyên chênh lệch mức khi cộng hai kênh.")
    html(wav_loop_html(*mono_preview(report, window), labels=("Stereo", "Mono")), height=95)


def display_master(a: dict, b: dict | None = None) -> None:
    rows = []
    for key, label in (("Sample peak (dBFS)", "Đỉnh mẫu (dBFS)"), ("peak_4x_dbfs", "Đỉnh nội suy 4× (dBFS)"),
                       ("peak_4x_s", "Mốc đỉnh nội suy (s)"), ("peak_channel", "Kênh có đỉnh"),
                       ("Integrated loudness (LUFS)", "Loudness (LUFS)"), ("crest_db", "Crest (dB)"),
                       ("Rail hits (samples)", "Mẫu chạm ngưỡng")):
        row = {"Số đo": label, "A": a.get(key)}
        if b is not None:
            row["B"] = b.get(key)
        rows.append(row)
    st.dataframe(rows, hide_index=True)
    st.caption("Số đo tính trên toàn bộ từng WAV gốc. Ô trống khi không đo được. "
               "Hai bản có thể đạt đỉnh ở hai thời điểm khác nhau. Kiểm tra lại bằng đồng hồ true peak.")
    if b is not None and abs(a["Duration (s)"]-b["Duration (s)"]) > .001:
        st.warning("A và B khác thời lượng. Xuất lại cùng vùng trước khi so loudness và crest.")


def display_grade_context(result: dict) -> None:
    if result.get("confidence"):
        st.caption("Độ tin cậy · " + result["confidence"])
    if result.get("window_s"):
        st.caption("Giả thuyết cần nghe · dùng đoạn đánh dấu để kiểm tra theo mục tiêu của bạn.")
    if result.get("genre_checks"):
        st.write("**Nghe A/B theo thể loại**")
        st.caption("Giữ cùng mức nghe. Chọn câu hỏi phù hợp với các bè có trong bài của bạn.")
        for group, prompt in result["genre_checks"].items():
            st.write(f"**{group}** · {prompt}")


def bass_panel(task: Exercise, assets: dict[str, str]) -> None:
    with st.expander("Kiểm tông 808 · thử nghiệm"):
        if not task.aligned or "808" not in task.stems:
            st.info("Chưa xác định cao độ từ mix. Nạp stem 808 cùng mốc, xác nhận căn chỉnh rồi chọn nốt đích.")
            return
        key = digest(str(assets).encode())
        start = st.number_input("Đầu phần ngân 808 (giây)", min_value=0., step=.05, key="bass-start-"+key)
        target = st.number_input("Nốt đích MIDI (33 tương ứng 55 Hz)", 16, 51, value=None, key="bass-midi-"+key)
        if target is None:
            st.info("Cần số nốt tham chiếu từ Piano roll.")
            return
        try:
            result = compare_sustain(task.stems["808"], start, target)
        except ValueError as exc:
            st.info(str(exc))
            return
        st.write(f"Ước lượng · {start:.3f}–{start+.5:.3f} s · {result.hz:.2f} Hz · {result.cents:+.0f} cent so với MIDI {target}")
        st.caption("Bốn cửa sổ tự tương quan trên stem gộp mono. Hài mạnh, glide hoặc hai kênh ngược pha có thể làm sai kết quả. "
                   "Nghe A và nốt chuẩn B ở mức nhỏ, rồi thử đổi một nốt trong Piano roll và so với hợp âm. "
                   "Chỉ dùng để nghe thử, không ghi kết quả này vào điểm chấm.")
        html(wav_loop_html(result.original, result.reference, labels=("A · 808", "B · Nốt đích")), height=108)


def panel(conn: sqlite3.Connection, model: str) -> None:
    tags = st.multiselect("Thể loại", GENRES, default=["Mainstream pop"])
    skill = st.selectbox("Kỹ năng", list(RUBRICS), format_func=RUBRICS.get, key="grading_skill")
    st.download_button("Tải WAV mẫu A/B và hướng dẫn", practice_files(skill)[0],
                       f"Thuc-hanh-{skill}.zip", "application/zip", on_click="ignore")
    col1,col2 = st.columns(2)
    stage = col1.selectbox("Giai đoạn", ["Demo","Arrangement","Mix","Master"],
                           index={"mastering":3,"mixing":2}.get(skill,0))
    goal = col2.text_input("Mục tiêu của lần sửa", RUBRICS[skill], key="goal_"+skill)
    st.caption("Hãy lưu quyết định và lý do trước khi chuyển trang. Cần nạp lại WAV khi mở lại phiên.")
    with st.expander("Ngôn ngữ và thị trường"):
        language = st.text_input("Ngôn ngữ lời hát")
        market = st.text_input("Thị trường", placeholder="V-Pop, C-Pop…")
    from .audio import DIRECT_LIMIT
    st.caption("Mỗi bản và stem (tệp riêng của một bè) tối đa " + DIRECT_LIMIT)
    if skill in ("pocket", "voicing"):
        from .midi_context_ui import midi_panel
        midi_panel(skill)
    a = st.file_uploader("Bản A · WAV",type=["wav"],key="grade_a")
    if a is None:
        st.info("Tải bản A để nghe và bắt đầu chấm.")
        return
    report = read_upload(a)
    st.audio(a.getvalue(),format="audio/wav")
    task = Exercise(skill,tags,goal,stage,market,language)
    assets = {"mix": digest(a.getvalue())}
    if skill == "melody":
        from .midi_reference import midi_voices, melody
        midi = st.file_uploader("MIDI tham chiếu cùng mốc với mix A", type=["mid","midi"], key="grade_midi")
        if midi:
            voices = midi_voices(midi.getvalue())
            voice = st.selectbox("Bè MIDI đơn âm", list(voices), format_func=lambda v:v.label())
            task.notes = melody(voices[voice])
            task.midi_voice = voice.label()
            assets["midi"] = digest(midi.getvalue())
            st.caption(f"{len(task.notes)} nốt · Nốt đầu tại {task.notes[0][0]:.3f} s. Kiểm tra với Playlist.")
    if skill == "arrangement" and st.checkbox("Tôi đã đánh dấu verse và chorus",key="sections-"+assets["mix"]):
        task.sections = mark_sections(report,assets["mix"])
        if not task.sections[1] or not task.sections[3]:
            st.info("Đặt mốc cho cả verse và chorus để đối chiếu hai đoạn.")
            return
    if skill == "pocket":
        task.bpm = st.number_input("BPM",min_value=20.,max_value=400.,value=None,key="bpm-"+assets["mix"])
        task.origin = st.number_input("Vị trí một phách đã biết (s)",min_value=0.,value=None,key="origin-"+assets["mix"])
    if skill in ("selection", "design"):
        task.note_start = st.number_input("Đầu nốt cần nghe (s)", min_value=0., step=.01,
                                          format="%.3f", key="note-"+assets["mix"])
        st.caption("Chọn một nốt tách biệt. A và B dùng cùng 0,5 giây tính từ mốc này.")
    if skill == "voicing":
        task.chord_start = st.number_input("Bắt đầu hợp âm giữ đều (s)", min_value=0., step=.1,
                                           key="chord-"+assets["mix"])
    if skill == "vocal":
        st.caption("Giữ mức tương đối của giọng chính và bè đôi khi xuất. Tắt normalize từng stem.")
    if skill in STEM_LABELS:
        for role,label in STEM_LABELS[skill].items():
            f = st.file_uploader("Stem A · "+label,type=["wav"],key="grade_stem_"+role)
            if f:
                task.stems[role] = read_upload(f)
                assets[role] = digest(f.getvalue())
        task.aligned = st.checkbox("Các stem xuất cùng vùng Playlist với mix A" +
                                   (" và bè chơi theo phách đen" if skill == "pocket" else "")
                                   + (" và MIDI cùng mốc" if skill == "melody" else ""),
                                   key="stem-align-"+digest(str((assets,task.midi_voice)).encode()))
    if not tags:
        st.info("Chọn ít nhất một thể loại để xem gợi ý nghe.")
        return
    with st.spinner("Đang đối chiếu số đo và tài liệu…"):
        result = grade(conn,report,task)
    if skill == "lowend":
        bass_panel(task, assets)
    keep, priority = st.columns(2, gap="small")
    with keep:
        render_item_card("grade-keep", "Điểm nên giữ", result["keep"])
    with priority, render_item_card("grade-priority", "Ưu tiên nghe lại", result["priority"]):
        st.caption("Mục tiêu · "+goal)
        label = ("Thiếu dữ liệu" if result["confidence"].startswith("Chưa đủ") else
                 "Ước lượng" if result["kind"] == "Ước lượng" else "Đo trực tiếp")
        st.write(f"**{label}**")
        st.write("**Điều chưa biết** · " + result["limitation"])
    window = result["measurements"].get("transition_s", result["window_s"]) if result["window_s"] else None
    if window:
        clip = BytesIO()
        first, last = (round(t * report.rate) for t in window)
        sf.write(clip, report.samples[first:max(first+1,last)], report.rate, format="WAV", subtype="FLOAT")
        with render_item_card("grade-listen", "Nghe lại đoạn đã chọn"):
            st.audio(clip.getvalue(),format="audio/wav")
            st.caption(f"Đoạn A · {window[0]:.2f}–{window[1]:.2f} s")
            if skill == "arrangement":
                display_sections(result["measurements"])
                st.caption("Đoạn nghe giữ tối đa bốn giây mỗi bên mốc vào chorus.")
            if skill == "pocket":
                values = result["measurements"]
                st.write(f"Ba phách tại mốc nghe · {values['grid_bpm']:g} BPM")
                st.dataframe([{"Phách (s)": round(beat, 4), "Đầu nốt (s)": round(time, 4),
                               "Lệch (ms)": round(error, 1)}
                              for beat, time, error in zip(values["beats_s"], values["attacks_s"],
                                                           values["errors_ms"])], hide_index=True)
                st.caption("Lưới đều, độ phân giải khoảng 10 ms. Nghe cùng click để kiểm tra độ trễ.")
                st.audio(click_preview(task.stems["pulse"], values["grid_bpm"], values["grid_origin_s"],
                                       window[0], end=window[1]), format="audio/wav")
            if skill == "lowend":
                st.write(f"RMS toàn phổ của 808 so với kick · {result['measurements']['bass_minus_kick_db']:+.2f} dB.")
                st.caption("Chênh lệch mức chưa cho biết kick có bị che. So attack khi tắt rồi bật lại 808.")
            if skill == "mixing":
                play_mono(report, window, "A")
            if skill in ("selection", "design"):
                play_patch(task.stems["patch"], window, "A")
            if skill == "melody":
                from .midi_reference import audition
                try:
                    pair_audio = audition(task.stems["solo"], task.notes, window[0], window[1])
                except ValueError as exc:
                    st.info(str(exc))
                else:
                    st.caption("Nghe nốt đã chọn, tối đa 8 giây. A là stem đơn âm, B là nốt MIDI phát bằng âm sin.")
                    html(wav_loop_html(*pair_audio), height=85)
    for column, (key, title, description) in card_grid((
        ("grade-action", "Thử trong FL Studio", result["action"]),
        ("grade-check", "Kiểm tra bản B", result["check"]),
    ), 2):
        with column:
            render_item_card(key, title, description)
    display_grade_context(result)
    with st.expander("Bằng chứng, giới hạn và tài liệu"):
        st.write(result["kind"], result["measurements"])
        st.write("**Nhận định cần nghe lại**",result["limitation"])
        if skill == "melody":
            st.caption("Tài liệu gợi ý thao tác trên Piano roll và cách nghe câu hát. Độ lệch cent do ứng dụng đo trên máy.")
        for column, (index, source) in card_grid(list(enumerate(result["sources"])), 2):
            with column, render_item_card(f"grade-citation-{index}", description=source["note"]):
                st.markdown(f"[{source['author']} · {source['title']} · {source['section']}]({citation(source)})")
    if model:
        with st.expander("Hỏi gia sư về lượt chấm này"):
            cpu = st.checkbox("Chạy Ollama bằng CPU", value=model.lower() == "qwen2.5:0.5b", key="grade-cpu")
            question = st.text_input("Câu hỏi cho Ollama trên máy", max_chars=500)
            if st.button("Gửi câu hỏi và bằng chứng", disabled=not question.strip()):
                topics = {"Bằng chứng cho mục tiêu":result["priority"], "Giới hạn phép đo":result["limitation"],
                          "Thử trong FL Studio":result["action"], "Kiểm tra bản B":result["check"]}
                evidence = {"rubric":result["rubric"], "goal":goal, "observation":result["priority"],
                            "measurements":snapshot(report),"notes":[s["note"] for s in result["sources"]]}
                try:
                    topic = LocalOllama(cpu_only=cpu).route(model,question,evidence,list(topics))
                    st.info(topics.get(topic,"Chưa đủ dữ liệu để đánh giá câu hỏi này."))
                except ValueError as exc:
                    st.warning(str(exc))
    st.subheader("Đối chiếu bản B", divider="violet")
    b = st.file_uploader("Bản B · WAV",type=["wav"],key="grade_b")
    if not b and skill == "mastering":
        display_master(result["measurements"])
    revision = None
    reflection = ""
    if b:
        second = read_upload(b)
        st.audio(b.getvalue(),format="audio/wav")
        b_id = digest(b.getvalue())
        pair = digest(str((assets,b_id,skill,task.sections,task.origin,task.bpm,task.aligned,task.chord_start,task.note_start,task.midi_voice)).encode())
        aligned = st.checkbox("A và B cùng mốc bắt đầu",key="align-"+pair)
        region = window
        if aligned and skill == "arrangement" and task.sections:
            verse_start, verse_end, chorus_start, chorus_end = task.sections
            regions = {"Qua đầu chorus": window, "Verse": [verse_start, verse_end],
                       "Chorus": [chorus_start, chorus_end]}
            selected = st.radio("Vùng nghe A/B", list(regions), horizontal=True, key="region-"+pair)
            region = regions[selected]
        loop = comparison(report,second,region,pair) if aligned else None
        revision = dict(sha256=b_id,measurements=snapshot(second),aligned=aligned,loop_s=loop)
        if skill == "mixing" and window and loop:
            try:
                other = mono_measurement(second, window)
            except ValueError as exc:
                st.warning(str(exc))
            else:
                revision["measurements"]["mono_check"] = other
                st.write(f"Cùng mốc {window[0]:.2f}–{window[1]:.2f} s · A {describe_mono(result['measurements']['mono_check'])} "
                         f"· B {describe_mono(other)}.")
                play_mono(second, window, "B")
        if skill == "mastering":
            revision["measurements"].update(master_metrics(second))
            display_master(result["measurements"], revision["measurements"])
        if aligned and window and skill in RECHECK_SKILLS and st.checkbox(
                "Đo lại stem B tại mốc A", key="recheck-"+pair):
            revision_panel(skill, second, result, revision, pair, task.stems)
        if aligned and task.skill == "arrangement" and task.sections:
            if task.sections[-1] <= len(second.samples)/second.rate and st.checkbox("B giữ nguyên các mốc verse và chorus",key="same-"+pair):
                other = grade(conn,second,task)["measurements"]
                revision["section_rms"] = {part:other[part] for part in ("verse_rms","chorus_rms")}
                display_sections(result["measurements"], revision["section_rms"])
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
        inputs = set(assets.values())
        if revision:
            inputs.add(revision["sha256"])
            inputs.update(revision.get("stem_recheck", {}).get("inputs", {}).values())
        if contains_example(inputs):
            provenance = "synthetic"
            st.caption("Đã nhận diện WAV mẫu. Ca này sẽ thuộc nhóm tổng hợp trong báo cáo pilot.")
        else:
            provenance = st.selectbox("Nguồn audio",["user-submission","self-produced","synthetic"],
                                      format_func={"user-submission":"Bản nộp local","self-produced":"Audio tự tạo",
                                                   "synthetic":"Tín hiệu tổng hợp"}.get)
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

