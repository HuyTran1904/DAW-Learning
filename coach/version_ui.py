"""Presentation of stored numeric evidence. Reading a version never reloads device files."""
from dataclasses import asdict
import json
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit.components.v1 import html

from .alignment import align, estimate_delay
from .ab_player import wav_loop_html
from .history import database
from .version_notes import save_note
from .version_pair import comparison_cues, fingerprints, preview_gains, render_pair, verified_report

from .curriculum import BY_ID
from .lesson_resources import RESOURCES
from .planner_ui import open_task
from .version_analysis import CREST, HOT, LUFS, PEAK, SAMPLE, Metrics, listening_points


def point_panel(metrics: Metrics, version_id: int, *, mentor: bool = False) -> None:
    points = listening_points(metrics)
    if not points:
        st.caption("Chưa đủ dữ liệu đặt mốc tự động. Phân tích lại tệp gốc và lưu với tên phiên bản mới.")
        return
    with st.expander("Mốc nghe từ số đo của bản B", expanded=mentor):
        st.caption("Thời gian tính từ đầu tệp. Mở đoạn quanh từng mốc trên Playlist để kiểm tra.")
        for point in points:
            st.markdown(f"**{point.title} · {point.start:.3f}–{point.end:.3f} s**")
            st.write(point.evidence)
            st.caption(point.limitation)
            st.write(point.check)
            if mentor:
                ref = RESOURCES[point.skill]
                st.caption(f"Tài liệu thực hành · {ref.title}")
                st.button(f"Mở bài {BY_ID[point.skill].title}", key=f"point-{version_id}-{point.skill}",
                          on_click=open_task, args=(point.skill,))


def history_trend(project: str, entries: dict[str, sqlite3.Row]) -> None:
    with st.expander("Diễn biến qua các phiên bản"):
        rows = []
        for version, row in reversed(entries.items()):
            metrics = json.loads(row["metrics"])
            rows.append({"version": version, "saved_utc": row["saved"], "measurements": metrics,
                         "points": [asdict(p) for p in listening_points(metrics)]})
        st.caption("Theo thứ tự lưu từ cũ đến mới. Số đo toàn tệp có thể thay đổi vì khác vùng xuất "
                   "hoặc phối khí. So cùng đoạn ở mức nghe tương đương trước khi đánh giá.")
        measures = [SAMPLE, PEAK, LUFS, CREST, HOT]
        columns = [key for key in measures if any(r["measurements"].get(key) is not None for r in rows)]
        if len(rows) >= 2 and columns:
            selected = st.radio("Chỉ số theo thứ tự lưu", columns, horizontal=True, key="trend-metric")
            table = pd.DataFrame([{"Lượt": i, "Phiên bản": item["version"],
                                   selected: item["measurements"].get(selected)}
                                  for i, item in enumerate(rows, 1)])
            if table[selected].count() >= 2:
                st.line_chart(table, x="Lượt", y=selected)
            st.dataframe(table, hide_index=True)
        else:
            st.caption("Cần ít nhất hai phiên bản có số đo để xem thay đổi.")
        st.download_button("Tải số đo và mốc nghe JSON",
                           json.dumps({"schema": "daw-timeline/1", "project": project, "versions": rows},
                                      ensure_ascii=False, indent=2, allow_nan=False),
                           "moc-nghe.json", "application/json", on_click="ignore")


def pair_panel(path: Path, first: sqlite3.Row, second: sqlite3.Row) -> None:
    key = f"listen-{first['id']}-{second['id']}"
    with st.expander("Nghe A/B theo mốc thay đổi"):
        st.caption("Chọn lại hai bản xuất của cùng đoạn nhạc. Studio kiểm tra tín hiệu giải mã "
                   "với mã đã lưu. Audio chỉ dùng trong phiên này.")
        same = st.checkbox("Hai bản cùng mốc bắt đầu trên Playlist", key=key+"-aligned")
        if not same and not st.checkbox("Căn hai bản bị lệch thời điểm bắt đầu", key=key+"-offset"):
            return
        hashes = fingerprints(path, first["id"], second["id"])
        if not hashes:
            st.info("Thiếu mã tín hiệu. Lưu lại cả hai bản trong Analyzer với tên phiên bản mới.")
            return
        if hashes[0] == hashes[1]:
            st.info("Hai phiên bản có cùng dữ liệu âm thanh đã giải mã. Chọn một cặp khác để so thay đổi.")
            return
        reports = []
        for prefix, row, expected in zip(("A", "B"), (first, second), hashes):
            upload = st.file_uploader(f"Bản {prefix} · {row['version']}", type=["wav", "flac", "mp3"],
                                      key=key+"-"+prefix)
            if upload is not None:
                try:
                    reports.append(verified_report(upload.getvalue(), expected))
                except ValueError as exc:
                    st.warning(f"Bản {prefix} · {exc}")
        if len(reports) != 2:
            return
        a, b = reports
        common = min(len(r.samples)/r.rate for r in reports)
        if common < .5:
            st.info("Cần ít nhất 0,5 giây chung để chọn mốc.")
            return
        st.success("Đã xác minh đúng hai bản xuất.")
        delay = 0
        if not same:
            result = estimate_delay(a, b)
            st.write(result.evidence)
            st.caption(result.limitation)
            st.write(result.check)
            st.caption("Số dương khi B trễ hơn A. Ví dụ cùng tiếng kick tại A 1,0 s và B 1,2 s thì nhập 200 ms.")
            if result.delay_ms is not None:
                st.write(f"Gợi ý B so với A · {result.delay_ms:+d} ms")
            else:
                st.info("Chưa có gợi ý. Đo trên Playlist rồi nhập độ lệch thủ công.")
            delay = st.number_input("Độ lệch B so với A (ms)", value=result.delay_ms or 0,
                                    step=1, key=key+"-ms")
            if not st.checkbox(f"Áp dụng độ lệch {delay:+d} ms để nghe thử", key=key+f"-apply-{delay}"):
                return
        try:
            pair = align(a, b, delay)
        except ValueError as exc:
            st.warning(str(exc))
            return
        common = pair.duration
        key += f"-shift-{delay}"
        st.caption(f"Bắt đầu ở A {pair.a.origin:.3f} s và B {pair.b.origin:.3f} s. "
                   f"Đoạn chung dài {common:.3f} s. "
                   "Xét các cửa sổ 0,5 giây có tín hiệu từ −60 dBFS RMS, gồm cả cửa sổ cuối.")
        matchable = a.lufs is not None and b.lufs is not None
        match = st.checkbox("Cân LUFS toàn tệp trước khi nghe", value=matchable, disabled=not matchable,
                            key=key+"-match")
        if not matchable:
            st.caption("Thiếu LUFS. Giữ chênh lệch mức gốc và giảm chung nếu cần tránh quá tải.")
        gains = preview_gains(a, b, match)
        st.caption(f"Gain nghe thử · A {gains[0]:+.2f} dB · B {gains[1]:+.2f} dB")
        options = comparison_cues(pair.a, pair.b, gains)
        labels = [f"{p.name} · {p.start:.3f} s" for p in options] + ["Tự chọn mốc"]
        label = st.radio("Đoạn muốn đối chiếu", labels, key=key+"-cue")
        if label == labels[-1]:
            mark = st.number_input("Mốc chung (giây)", min_value=0., max_value=common-.01,
                                   step=.1, format="%.3f", key=key+"-mark")
        else:
            point = options[labels.index(label)]
            mark = point.start
            st.write(f"{point.start:.3f}–{point.end:.3f} s · {point.evidence}")
            st.caption(point.limitation)
            st.write(point.check)
        mono = st.checkbox("Nghe cả A và B ở mono", key=key+"-mono", disabled=a.samples.shape[1] == b.samples.shape[1] == 1)
        if mono:
            st.caption("Đang lấy trung bình hai kênh. Số đo phía trên vẫn dựa trên các kênh gốc.")
        start = max(0., mark - 1)
        stop = min(common, mark + 2)
        a_time, b_time = pair.times(mark)
        st.write(f"Mốc trên tệp gốc · A {a_time:.3f} s · B {b_time:.3f} s")
        clips = render_pair(pair.a, pair.b, start, stop, gains, mono)
        st.caption(f"Lặp đồng bộ từ {start:.3f} đến {stop:.3f} s. Đổi A/B tại cùng vị trí.")
        with st.container(key="verified-versions"):
            html(wav_loop_html(*clips), height=90)
        with st.form(key+f"-note-{mark:.6f}", clear_on_submit=True):
            note = st.text_input("Ghi lại điều nghe được trên B", max_chars=4000)
            if st.form_submit_button("Lưu mốc nghe trên B"):
                try:
                    with database(path) as conn:
                        note_id = save_note(conn, second["id"], b_time, note)
                except (ValueError, sqlite3.Error) as exc:
                    st.error(str(exc))
                else:
                    st.session_state["note_saved"] = (second["id"], note_id)
                    st.rerun()
