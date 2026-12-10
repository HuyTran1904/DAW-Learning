# Music Production Coach AI

A local practice tool for measuring a DAW export, listening back and choosing the next revision. Analyze mono/stereo WAV and, when supported by the local decoder, MP3. No API key is required.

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

**Cây kỹ năng** now includes twelve lessons. Follow pulse and piano triads into voice leading, or combine rhythm and signal flow in a drum-and-bass exercise. Arrangement, vocal comping and EQ feed into a final Pop demo. In each lesson, open **Đánh giá qua các lần thực hành** to rate execution and explanation against that lesson's listening criterion. Select a saved project version and enter specific evidence. Return with a fresh take to compare reviews; editing the same take updates its existing review.

**Portfolio** lists existing analysis projects and accepts projects before their first export. Record type, genre, key, BPM, status, objective, file references and reflection. Use the same project name when saving analyzer versions. Download JSON to export the profile, measurements and reviews. Removing a profile preserves its analysis history.

**Tổng quan** combines today's budget, suggested practice and products marked for revision. **Tổng kết tuần** compares planned production minutes with minutes you enter and versions saved each day. Weeks start on Monday in Vietnam time. A blank entry means unreported time; enter zero for a rest day. Clear both daily fields and save to delete a log.

Open **Lịch học ngày**, choose a date, then save your available minutes and allocations for IT, piano and voice. Production uses the remainder. The planner fits up to three current priorities into that budget, with a maximum of 25 minutes per task and any unused minutes left free. Budgets are date-specific; the goal note is shared Monday through Sunday. Practice suggestions are recalculated from the current checklist and measurements.

At the top of **Cây kỹ năng**, **Nên luyện gì tiếp theo** shows up to three practice tasks. Only the most recently saved version of each project contributes measurement evidence. Silence and full-scale samples prompt a listening check, followed by unfinished lessons and newly available skills. Each suggestion opens its lesson.

In **Lịch sử dự án**, choose the original take as A and the revised take as B. The practice review uses A to identify the exercise and B to check the result. Listen in your DAW, enter a reflection and save it for this ordered pair. Clear the field and save to remove the note. Deleting either version also removes the associated reviews.

After analyzing a take, expand **Gia sư thực hành** for the measured evidence, possible cause, practice task and verification step. This works offline. To enable optional question selection, start your own local Ollama service and set `$env:COACH_OLLAMA_MODEL = "your-installed-model"` in PowerShell before launching Streamlit. The button sends a small metric summary, lesson title and two approved questions to the loopback service. Only the selected question is rendered. The application does not install models or require an API key.

Open **Phân tích stem** with two to nine tracks exported over the same timeline. The app compares original levels and per-track band shares and names up to three pairs to audition in your DAW. Each file follows the analyzer limits, with a combined limit of 96 MiB. Whole-file spectral overlap alone cannot establish audible masking.

Open **So sánh tham chiếu** to compare similar passages from two local files. Listen to each player in turn. The checkbox applies constant preview gains based on integrated LUFS and the higher adjusted sample peak. The chart follows the playback gains. Band percentages describe the share of each file's total power. File positions are independent.

In the skill viewer, use **Nhật ký thực hành** to enter course references, mark practice steps and record evidence such as the project and take labels. Select **Lưu tiến độ** before switching lessons. To clear a lesson, uncheck all steps, clear both text fields and save.

Select **Cây kỹ năng** in the sidebar to explore the starter curriculum. Choose a skill to view its objective, practice assignment and self-assessment. The lesson buttons open its prerequisites or follow-up lessons.

After analysis, enter a project name and a unique version label and save the measurements. Open **Lịch sử dự án** in the sidebar to view the saved version. Save a second export under the same project to compare A and B. Differences are B minus A. You can delete individual versions after selecting the confirmation checkbox. Measurements are stored in `practice.sqlite3` beside `app.py`; this file is excluded from Git. Raw audio is not saved.

Uploads stay in process memory. The server listens on loopback. Audio uploads are limited to 32 MiB, 10 million channel samples and 8–192 kHz. See [measurement definitions](docs/AUDIO_ANALYSIS_SPEC.md), [planned features](TASKS.md) and [validation](docs/TESTING.md).
