# Music Production Coach AI

A local Windows practice tool for measuring DAW exports, listening back and choosing the next revision. Analyze WAV, FLAC and locally supported MP3. All learning workflows run without a paid API.

## Run on Windows

From the repository root with 64-bit Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -c requirements-win311.lock -e ".[test]"
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m streamlit run app.py
```

Open http://127.0.0.1:8501 and select a WAV or MP3. Read peak, RMS, LUFS and the rail count, listen to the file, then inspect the spectrum before changing a single DAW setting. Clear the uploader to discard the current take. Stop the server with Ctrl+C.

## Scope

**Duyệt nhận xét** có ba bài mẫu tự tạo để thử nghe độc lập trên máy. Nhập mã người duyệt và lưu nhận xét để mở gợi ý của gia sư. Chọn **Báo cáo pilot** để xem các tiêu chí đã được đối chiếu. Bật tùy chọn ca tổng hợp để xem kết quả thử. Dùng **Lịch sử dự án** để mở lại lựa chọn A/B và ghi chú của bài đã nộp.

**Chấm bài sản xuất** nhận WAV A/B, marker verse–chorus cho Pop, stem đã căn với beat grid cho R&B và stem kick/808 cho Trap. Gia sư hiển thị số đo, mốc nghe, giới hạn, thao tác trong FL Studio và nguồn theo mục tài liệu. Lưu ca trong SQLite hoặc tải JSONL. [Hướng dẫn, bộ nguồn và kết quả nghiệm thu](docs/GRADING.md).

**Cây kỹ năng** contains 26 lessons across theory, keyboards, DAW, production, vocals, mixing and mastering. Each has a prerequisite path, a concrete deliverable and a listening criterion. **Giáo trình của tôi** accepts a CSV with the header `lesson,skill,resource,due`; the page lists valid skill IDs. Dates are ISO dates or blank. Reimporting updates matching lesson names. Deadlines propagate to unfinished prerequisite tasks within the daily budget. Overdue tasks and deadlines within seven days of the selected study date take priority over measured audio issues.

**Bài tập và tiến độ** summarizes assignments, checklist steps, reviewed performances and human-confirmed mastery. In a lesson, review execution and explanation on separately saved takes. Confirmation requires two independent-rated versions, an explicit reviewer decision and written evidence. The confirmation lists its two supporting takes. Editing their notes preserves the confirmation. Lowering either rating below independent performance or deleting a supporting review revokes it.

**Phòng phân tích nâng cao**, inside Audio Analyzer, offers mono/stereo diagnostics, interpolated peak, rolling loudness, linear and Mel spectrograms, onset timing with a user-set grid, and monophonic pitch and note estimates. Compare an aligned melody with a CSV containing `start_s,end_s,midi`. See [measurement assumptions and limits](docs/AUDIO_ANALYSIS_SPEC.md).

**Portfolio** lists existing analysis projects and accepts projects before their first export. Record type, genre, key, BPM, status, objective, file references and reflection. Use the same project name when saving analyzer versions. Download JSON to export the profile, measurements and reviews. Removing a profile preserves its analysis history.

**Tổng quan** combines today's budget, suggested practice and products marked for revision. **Tổng kết tuần** compares planned production minutes with minutes you enter and versions saved each day. Weeks start on Monday in Vietnam time. A blank entry means unreported time; enter zero for a rest day. Clear both daily fields and save to delete a log.

Open **Lịch học ngày**, choose a date, then save your available minutes and allocations for IT, piano and voice. Production uses the remainder. The planner fits up to three current priorities into that budget, with a maximum of 25 minutes per task and any unused minutes left free. Budgets are date-specific; the goal note is shared Monday through Sunday. Practice suggestions are recalculated from the current checklist and measurements.

At the top of **Cây kỹ năng**, **Nên luyện gì tiếp theo** shows up to three practice tasks. Only the most recently saved version of each project contributes measurement evidence. Silence and full-scale samples prompt a listening check, followed by unfinished lessons and newly available skills. Each suggestion opens its lesson.

In **Lịch sử dự án**, choose the original take as A and the revised take as B. The practice review uses A to identify the exercise and B to check the result. Listen in your DAW, enter a reflection and save it for this ordered pair. Clear the field and save to remove the note. Deleting either version also removes the associated reviews.

After analyzing a take, expand **Gia sư thực hành** for evidence, a practice task and a verification step. For optional natural-language questions, start Ollama and enter an installed model name in **Dữ liệu và quyền riêng tư** (or supply `COACH_OLLAMA_MODEL` as the environment default). Sending a question is explicit. The local model selects the relevant explanation and the application fills in the measurements. The settings page also exports a consistent SQLite backup and supports confirmed local study-data deletion.

Open **Phân tích stem** with two to nine tracks exported over the same timeline. The app compares original levels and per-track band shares and names up to three pairs to audition in your DAW. Each file follows the analyzer limits, with a combined limit of 96 MiB. Whole-file spectral overlap alone cannot establish audible masking.

Open **So sánh tham chiếu** to compare similar passages from two local files. Level matching applies constant preview gains. Compare both full-length players or enable synchronized A/B listening for an eight-second loop. The two loop sources share a Web Audio clock. Matching assumes a common export origin, not automatic beat alignment. Spectra follow playback gains; band percentages describe the share of each file's total power.

In the skill viewer, use **Nhật ký thực hành** to enter course references, mark practice steps and record evidence such as the project and take labels. Select **Lưu tiến độ** before switching lessons. To clear a lesson, uncheck all steps, clear both text fields and save.

Select **Cây kỹ năng** in the sidebar to explore the starter curriculum. Choose a skill to view its objective, practice assignment and self-assessment. The lesson buttons open its prerequisites or follow-up lessons.

After analysis, enter a project name and a unique version label and save the measurements. Open **Lịch sử dự án** in the sidebar to view the saved version. Save a second export under the same project to compare A and B. Differences are B minus A. You can delete individual versions after selecting the confirmation checkbox. Measurements are stored in `practice.sqlite3` beside `app.py`; this file is excluded from Git. Raw audio is not saved.

Uploads stay in process memory. The server listens on loopback. Audio uploads are limited to 32 MiB, 10 million channel samples and 8–192 kHz. See [measurement definitions](docs/AUDIO_ANALYSIS_SPEC.md), [planned features](TASKS.md) and [validation](docs/TESTING.md).
