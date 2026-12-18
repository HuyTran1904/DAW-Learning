# Verification

## Studio trên thư viện tạm

Với Node 22 và Edge, dùng `.\.venv\Scripts\python tests/browser_abx.py --full`. Lệnh mở máy chủ riêng trên loopback, dùng thư mục xuất và SQLite tạm, dừng máy chủ rồi đối chiếu số bản ghi sau khi phục hồi. Thêm `--ollama` khi dịch vụ cục bộ đã có qwen2.5:0.5b. Hai lần chạy riêng không cờ và với `--weekly` kiểm tra chi tiết các bản ghi ABX và lịch tuần. Chỉ dùng lệnh Node trực tiếp bên dưới với bản ứng dụng thử riêng vì các thao tác có thể ghi dữ liệu.

The optional FFmpeg comparison also runs ebur128 with peak=true on the two synthetic mastering examples at 16 kHz. On Windows with FFmpeg 7.1 the A and B peaks were +1.0 and −1.9 dBFS. The local 4× interpolator returned +0.9994 and −1.9230 dBFS. The check allows 0.1 dB on these two examples. Meter calibration requires additional validation.

## Milestone 1: core meter cross-check (2026-12-14)

The local baseline at commit `556c578` passed 69 tests on Windows x64 with Python 3.11.9. Its [Windows acceptance workflow](https://github.com/HuyTran1904/DAW-Learning/actions/runs/48553658534) also passed. The revised Analyzer passed 70 tests on the same host. Edge 159.0.4402.55 verified WAV playback, the FL Studio guidance, and the A/B output sequence 440 Hz → 880 Hz → 440 Hz → silence. Playback was measured in the browser with its audio output muted.

Run `python tests/compare_ffmpeg.py /path/to/ffmpeg` from the installed workspace. The script feeds identical 48 kHz, one-second PCM16 WAV bytes to the app and to FFmpeg. FFmpeg runs [astats and ebur128](https://ffmpeg.org/ffmpeg-filters.html) with no gain, channel conversion or sample-rate override. The optional `imageio-ffmpeg==0.6.0` wheel supplied FFmpeg 7.1 Essentials for this Windows run. FFmpeg is not a runtime or CI dependency.

| Synthetic WAV | App peak / RMS (dBFS) | FFmpeg peak / RMS (dBFS) | App / FFmpeg integrated (LUFS) |
| --- | --- | --- | --- |
| A: 1 kHz mono, peak 0.5 FS | −6.020600 / −9.030881 | −6.020335 / −9.030616 | −9.066 / −9.0 |
| B: same samples with −6 dB gain, rounded to PCM16 | −12.021078 / −15.031148 | −12.020813 / −15.030883 | −15.066 / −15.0 |
| A duplicated to stereo, right polarity inverted | −6.020600 / −9.030881 | −6.020335 / −9.030616 | −6.055 / −6.0 |
| All zeros | −∞ / −∞ | −∞ / −∞ | unavailable / −70.0 (summary floor) |

Peak is the maximum absolute decoded sample. RMS pools squared samples over both frames and channels. Convert both by `20 log10(amplitude / FS)`. A sine at 0.5 FS has an ideal peak near −6.021 dBFS and RMS near −9.031 dBFS. App B−A is −6.00048 dB peak and −6.00027 dB RMS. Stereo inversion leaves pooled RMS unchanged, while summing weighted channel energy adds about 3.01 LU to the mono reading. The 0.001 dB comparison tolerance allows for the PCM16 full-scale convention (32767 versus 32768 changes the result by about 0.00027 dB) and reporting precision. The 0.2 LU tolerance applies to these steady fixtures and allows for FFmpeg's 0.1 LU summary steps and K-weighting implementation differences. Observed maxima were 0.000265 dB and 0.066 LU. This comparison does not establish conformance for gated programme material or true peak.

The analytic suite also checks a three-sample PCM16 vector with hits at both rails, a non-silent clip shorter than the 400 ms LUFS block, all-zero input, DC, malformed and truncated WAV, and opposite-polarity stereo. The 440/1000 Hz test allows one Welch bin (48,000 / 4,096 ≈ 11.72 Hz) because the FFT samples a discrete frequency grid. Rail counts indicate a listening check, not proof of audible distortion.

Pitch and BPM remain estimates. Two generated stress probes document current failure modes without using external recordings. A 220 Hz tone at amplitude 0.01 plus a dominant 440 Hz harmonic at amplitude 0.23 yielded about 440.01 Hz. An evenly spaced synthetic click every 0.25 s, intended as eighth notes of 120 BPM, yielded 240 BPM. The intended pulse is ambiguous without an accent pattern or a user-set grid. This slice does not validate either estimator on labelled real performances.

Workspace tests cover discovery of existing snapshots, independent deletion of profiles and versions, and both UTC boundaries of a Vietnam-local week. A Streamlit flow saves a reflection, opens the dashboard, follows its weekly-review action and reopens the saved practice log in a fresh session.

History tests use a temporary database. Saving two synthetic takes at a 2:1 amplitude ratio must give approximately +6.02 dB RMS and +6.02 LU. A fresh UI session must reopen the comparison, require confirmation to delete B and preserve A.
Run python -m pytest. Generate audio in memory, serialize WAV and pass through the same decoder as the UI. Check a known sine peak/RMS, dominant frequency, gated loudness, channel independence, rail counts, invalid input and silence. Streamlit AppTest exercises rendering. Server health confirms startup; listening quality requires human review.

The MP3 test encodes a known 440 Hz tone, decodes it through the production analyzer and checks its spectrum, duration, feedback and player rendering. A separate test covers the WAV-only uploader on systems without the codec.

## Browser audio acceptance

Start Streamlit locally and run `node tests/browser_audio_smoke.cjs` from the repository in a second terminal with Node 22 or later. The script waits for the server health endpoint, then opens a temporary browser profile. Set `COACH_PORT` if the app uses another port. Set `COACH_BROWSER` to a Chrome, Chromium or Edge executable when it is outside the default location. The previous `COACH_EDGE` setting is also supported.

The test uploads a synthetic WAV and waits for the HTML audio playhead to advance. It then loads separate 440 Hz and 880 Hz files into the reference comparison, starts the loop and switches A → B → A. A passive Web Audio analyser measures the dominant frequency after the player's gain stages and checks silence after stopping. Playback runs muted. This validates the browser signal path. Physical speakers, headphones and perceived listening quality require a separate listening session.

Verified on Linux with Chromium 158.0.8127.0 and Node 24.22.3.

## Windows acceptance workflow

Pull requests and manual dispatches run the Python suite on Windows with Python 3.11, followed by the browser audio smoke test with Node 22 and Edge. The workflow starts Streamlit, waits for its health endpoint and shuts it down after the browser exits. The GitHub run result is the Windows acceptance record for each revision.

## Optional tutor acceptance

Run `python tests/live_ollama.py MODEL` with a running local Ollama service and installed weights. On Linux, Ollama 0.6.8 and qwen2.5:0.5b passed both inference requests. The generated 440 Hz fixture measured −17.72 LUFS and the router selected the loudness topic.

The browser smoke test also opens the starter session, ear training and skill tree. On each page it plays the local lesson demo and waits for the HTML audio playhead to advance. Run against a temporary copy of app.py with the repository on PYTHONPATH to keep test data separate from your study database.

The MIDI smoke case uploads a synthetic 440 Hz take and a one-second MIDI 57 reference. It checks the loop switch from 440 Hz to 220 Hz in the browser. For an independent check, download the octave lesson WAV and MID, compare at zero offset, then listen for 220 Hz followed by 440 Hz at 2.25 s. These fixtures do not cover FL Studio plugin delay or pitch automation.

For the export discovery smoke case, set COACH_EXPORT_DIR to the same empty temporary directory for Streamlit and Node. Set COACH_TEST_EXPORTS=1 for Node. The test creates a uniquely named WAV in that directory, waits for automatic detection, opens the audio and closes it before testing manual upload. Use a disposable folder because the generated WAV remains there after the run. The native folder picker is mocked in pytest. To verify it manually on Windows, cancel once, relaunch start-exports.cmd and select a local folder with a Vietnamese name. Export twice under the same name and check that playback changes only after closing and reopening.

The starter project suite rebuilds A and B from the three PCM tracks, checks clap and kick timing against the MIDI grid, and compares Keys.wav to the Keys track in the pitch analyzer. The archive is a portable set of assets. Native FLP creation and render settings still need a manual FL Studio check.

Ear training tests measure rendered audio independently of the answer labels. Run python -m pytest tests/test_ear_harmony.py tests/test_ear_rhythm.py to check pitch offsets, seventh chord intervals, V7 resolutions, tempo, subdivisions and offbeat accents. The two-second rhythm clips can end between beats. Use the spacing inside the clip when checking tempo. Accuracy on synthetic tones does not establish learner progress on real recordings.

Run python tests/benchmark_audio.py on the installed project. Windows 17/12/2026, mono 48 kHz PCM16, 220 Hz decaying pulses every 500 ms. Median milliseconds across five runs after one warmup per length.

| Duration | analyze | pitch_contour | onset_times |
|---|---:|---:|---:|
| 4 s | 12.96 | 20.78 | 1.36 |
| 30 s | 103.90 | 165.57 | 9.99 |
| 120 s | 388.50 | 599.59 | 39.48 |

The script checks median pitch and onset count. These results cover local DSP on this machine. Browser rendering, microphone latency, stereo mixes and model inference need separate measurements.

## Studio search on local libraries

Run `python tests/benchmark_search.py` in the installed environment. Each temporary SQLite library contains ten versions and one grading record per project. The benchmark checks the returned count and the identity of the single match. It measures the complete Python search including the read-only connection, built-in lessons, rubrics and local queries. Each value is the median in milliseconds of five runs after one warmup on Windows, 17 December 2026.

| Local rows | Query | Before | After |
|---:|---|---:|---:|
| 1,100 | dem mua he | 15.26 | 3.52 |
| 1,100 | 00001 phoi 7 | 16.02 | 4.92 |
| 1,100 | khongtimthay | 15.83 | 5.24 |
| 11,000 | dem mua he | 89.81 | 29.63 |
| 11,000 | 00001 phoi 7 | 122.40 | 38.47 |
| 11,000 | khongtimthay | 125.42 | 37.88 |

Search now reuses up to 512 normalized strings during one query. The fixture repeats version names and uses short synthetic grading records. Long JSON payloads, libraries with mostly distinct names and slower drives may give different results. Timings exclude rendering and opening the selected page. Recheck navigation separately with `python -m pytest tests/test_studio_search.py`.

## Backup and restore checks

Run `python -m pytest tests/test_restore.py tests/test_version_notes.py -q` against temporary libraries. The tests compare the destination bytes before and after cancellation or rejection, exercise restoration and undo, and check that a missing optional table in an older library does not block the preview. The Windows confirmation test mocks Tk. The isolated Edge smoke test with `COACH_TEST_EXPORTS=1` creates a version and note, checks the displayed count and downloads a file with the SQLite header.

Validation checks SQLite integrity, existing foreign keys, the version columns, numeric measurement values, time annotations, and the basic JSON structure of saved grading cases and review records. It cannot verify audio identity without the original files or prove the musical accuracy of a review. A structurally readable previous library with malformed measurement JSON can still be preserved during recovery. Its recovery copy retains the malformed records and may require repair before it can be used as a restore source.

## Windows clean installation

On 17 December 2026, a separate temporary folder with spaces in its name contained the source, launchers, tests, configuration and dependency files. It started without .venv or practice.sqlite3. Run `install.cmd --no-pause` with Python 3.11 x64 available, then `.venv\Scripts\python.exe -m pytest -q`. Verify that the installer exits successfully without creating practice.sqlite3. The installer checks package compatibility, the 28 lesson IDs, 30 library entries, CSS, a generated WAV, MIDI decoding and in-memory SQLite indexing.

The clean environment and the development environment each passed 267 tests with one Altair warning. Edge exercised the development environment using a temporary database. The fresh install reused the machine's Python installation and could use pip's cache. A separate Windows host and interactive Tk dialogs still require verification.

## Daily mentor

Run `python -m pytest tests/test_mentor_day.py tests/test_lesson_checks.py -q`. The scheduled fixture starts with 30 minutes, reserves five for IT and five for a due listening topic, then splits 20 minutes between two lessons. A learner targeting piano triads starts with pulse. The test changes the answer from incorrect to correct, checks the explanation after each save and verifies that answering leaves the practice checklist untouched. A separate zero-minute case opens the planner.

For a browser check use a temporary library. Save a 20-minute profile with **Hợp âm ba trên piano** as the target. In **Gia sư sản xuất nhạc → Luyện theo lịch hôm nay**, verify that **Phách và nhịp 4/4** has ten minutes, play the sample and open the lesson. The sample is synthetic. Playback and navigation checks cannot measure whether a learner retained the rhythm.

## Frequency and mono listening trials

Run `python -m pytest tests/test_ear_mixing.py tests/test_ear_training.py -q`. For each level, compare the six rendered FFT peaks in B with their counterparts in A and subtract the median gain change. Check every possible boosted frequency against the answer, within 0.01 dB. For stereo trials, compare the decoded PCM channels, verify the mono preview against their arithmetic mean and measure the upper tone relative to the lower tone. Expected relative changes for the stereo clip are −11.74, −3.84 and −0.85 dB after summing. The identical-channel clip stays at 0 dB relative difference. These tests verify synthesis and playback data. They do not establish audibility on a particular listening system.

## Learner progress report

Run `python -m pytest tests/test_learner_report.py -q`. Check that all 65 lesson IDs occur once across eight areas, that two reviews for the same skill count as one reviewed lesson and that deleting supporting evidence revokes confirmation. Compare the seven-day and 28-day periods at midnight in UTC+7. The test includes a day with zero logged minutes, a missing day and a future entry. The browser smoke test reads the downloaded JSON and checks the area count and the separation of listening and performance trials. The report describes recorded activity. It cannot infer practice on days without records.

## Retrieval regression fixture

Run `python -m pytest tests/test_retrieval_eval.py tests/test_grade_cases.py -q`. Use `tests/retrieval_queries.csv` in the review screen to reproduce the section ranking on the shipped catalog. On 17 December 2026 the original ranking placed 19 of 24 labelled sections first and 21 within the first three. Three of four unrelated questions returned no suggestions. After expanding the Vietnamese aliases and weighting metadata in free search, the corresponding results were 24/24, 24/24 and 4/4. The fixture was used for tuning. These numbers measure regression coverage, not general accuracy on unseen questions. Collect independently labelled learner questions before accepting retrieval quality.

## Combined upgrade verification on 17 December 2026

Run `python -m pytest -q` from the installed environment. Windows passed 381 tests with one Altair deprecation warning from Streamlit. The installation check counted 58 skills and 30 library sections. The complete Edge run used an isolated temporary database and export folder with COACH_TEST_EXPORTS enabled. It verified an English mentor question, the fictional delivery exercise, JSON creation and recheck, the mastering workbook, and a round trip from the sidechain lesson through the listening quiz. No real tracks were used.

Run `python -m tests.benchmark_search` to repeat the search measurement above with the bilingual lesson vocabulary. For 1,100 rows the three medians in the same query order were 5.20, 6.12 and 4.71 ms. For 11,000 rows they were 26.82, 39.66 and 36.71 ms. Other test processes ran concurrently, so these figures describe this run only.

- `tests/test_delivery.py` compares stem sums with actual PCM, verifies a 33 MiB export in blocks, changes one byte, tests truncation, and verifies refusal to overwrite a sheet.
- `tests/test_lesson_resources.py` checks ordering, checklist count, coverage, invalid graph edges and missing references.
- `tests/test_ear_practice.py` checks the waveform against each answer at each level and tests adaptive history. The stimuli are synthesized.
- `tests/test_quiz_schedule.py` verifies due dates across a year boundary, same-day corrections, old records without dates, rollback, restore, erasure and the hidden answer state.
- `tests/test_lesson_search.py` checks phrase routing in both languages and fallback when the source index is unavailable. These are development queries. Independent learner queries and real listening evaluations remain open.

## Verified playback and local inference on Windows, 17 December 2026

Run `python -m tests.benchmark_versions` for mono-compatible 48 kHz stereo fixtures with a 6 dB edit at 1 second and a tone change at 2 seconds. Both positions are asserted. The median of three measured runs after warm-up was as follows. Decoding, UI and SQLite writes are excluded. Ollama was loading during this run, so repeat locally before treating these figures as a baseline.

| Duration | Extra metrics for one version | A/B cue selection |
| --- | ---: | ---: |
| 4 s | 46.86 ms | 24.26 ms |
| 30 s | 306.37 ms | 116.86 ms |
| 90 s | 923.29 ms | 353.26 ms |

For optional inference, run `python -m tests.live_ollama --list` and `python -m tests.live_ollama qwen2.5:0.5b --cpu`. The installed 397 MB model passed question selection and loudness routing with the synthetic 440 Hz signal at −17.72 LUFS. The first automatically selected GPU request timed out at 90 seconds. CPU was verified separately. No existing preference was modified.

Run `python -m tests.live_questions` only with this model installed and local Ollama running. On seven authored questions the raw model selected three expected topics or abstentions. The local phrase filter plus constrained topic selection returned the five expected topics and abstained twice. These are development fixtures, not estimates for unseen questions. A filtered request may have only one eligible answer. The model did not independently solve all seven cases.

Run `python -m pytest tests/test_alignment.py tests/test_version_pair.py` for signed export delays, 44.1/16 kHz clocks, polarity, different gains, repetitive material, rendered clips and original timestamps. The envelope estimate uses a 5 ms grid and a 25 ms moving average. It requires at least 60% overlap of the shorter envelope, a correlation of 0.75 and a lead of 0.08 over alternatives at least 100 ms away. These are heuristic thresholds. Check both ends by ear before relying on the offset.

On Windows, `python -m tests.benchmark_versions` measured median delay search times of 3.20, 16.84 and 46.17 ms for 4, 30 and 90 seconds of stereo audio. This constant-tone test checks abstention and excludes decoding.

### Analyzer routing review

Use a held-out UTF-8 CSV with the header `question,topic`. Label each single-intent question before running the tool, including requests that should be declined. Keep the labelled file local. The report includes aggregate counts only. For each method, total equals correct plus false_accept, false_reject and wrong_topics. The outside count includes correct abstentions. Extra topics count as wrong. A provider failure aborts its run so it cannot count as an abstention.

The three development rows in `tests/analyzer_queries.csv` exercise the settings UI. In a local CPU run the offline filter matched 3/3 and qwen2.5:0.5b alone matched 1/3 with one false acceptance and one wrong topic. This probe offers all eight topics and uses a synthetic gain demo. The seven-case live_questions experiment uses a different option set. Neither is independent validation. Recheck with `python -m pytest tests/test_question_eval.py tests/test_analyzer_questions.py` and the optional live browser run.

### Interleaved ear training

Run `python -m pytest tests/test_ear_round.py tests/test_ear_training.py`. The fixtures cover review dates at local midnight, five distinct multiple-choice topics, separate difficulty histories, no duplicate writes on rerender, wrong-answer review, and the most recent 20 answers grouped by level and direction. The contrast test renders every choice for a fixed trial index in each of the 30 topics at all three level indices. The answer matching the original must reproduce it byte for byte. Different choices must yield distinct WAVs. This checks reproducibility, not perceptual discrimination.

To check by ear, miss a pitch-direction trial. Open the comparison, play both complete sequences, then switch during the second note. Compare the first and second frequencies with a tuner. The first note should match between versions and the second should move in opposite directions. Check that the next trial number is unchanged after playback.

### First daily attempts and performance traces

Run `python -m pytest tests/test_imitation.py tests/test_learner_report.py`. Compare the first saved trial per topic, level and Vietnam day, ordered by UTC timestamp then trial number. The 7/28-day JSON field `ear_days` uses one-based levels. Only topics and levels observed in the current period appear. The previous period is adjacent and equally long. The prior attempt day used for recovery may precede both windows. Same-day retries never increase these daily counts. These are descriptive counts with variable practice intervals.

The pitch fixture checks a 440 Hz opposite-polarity stereo take against 220 Hz, a silent gap, and the signed cent trace. The tapping fixture delays the fourth hit by 160 ms and verifies the aligned reference within 11 ms. With a missing hit, both target and error fields remain blank. In Edge the test downloads the trace CSV before saving, plays both previews, then checks the first-day pitch result in the profile JSON. Synthetic tones do not establish performance on polyphonic or noisy recordings.

### Synchronized stem listening and kick/808 revision

Run `python -m pytest tests/test_stems.py tests/test_stem_loop.py tests/test_grade_cases.py`. The loop reads a maximum of four seconds from two previously validated uploads. For complete 250 ms windows the selected band uses Hann-windowed FFT bins, with power summed across channels. Both sum scenarios use the original separate powers as a common reference. Ratios below −120 dB display at the floor. The power test omits measurements below −60 dBFS in either band or across different sample rates. A mono source paired with stereo is duplicated. A common gain bounds the sum of sample peaks at 0.85 before browser playback.

Equal coherent tones yield +3.01 dB, opposite tones reach the display floor, and separate 100 Hz and 160 Hz tones approach 0 dB in the 60–250 Hz band. These figures describe summation only. The Edge smoke test monitors the player output for two solos, simultaneous 100 Hz and 200 Hz playback, a 3 dB reduction of the second tone within 0.25 dB and silence after stopping.

The grading fixture uses a separate whole-band RMS comparison. The 808 amplitude changes from 0.15 to 0.12 with kick unchanged over 0.50–1.00 s, giving about −1.94 dB. The fixed-window test also places a louder bass passage outside the selected time and checks that a silent stem inside the window prevents a comparison. Use the same exports and compare the attack by ear in the full mix.

### Quarter-note stem revision

Run `python -m pytest tests/test_pocket.py tests/test_pulse_grid.py tests/test_grade_cases.py`. A known constant grid associates attacks with their nearest quarter note starting at the supplied beat. The first three consecutive unambiguous beats define a window with up to half a beat of margin on each side, capped at 750 ms per side. B must have exactly one detected attack per original beat inside that window. The click uses the same time origin and common gain for the two stem previews. Switching it off keeps the source levels.

The 120 BPM fixture moves three attacks from +30 ms to +10 ms. Verify that the first attack is still audible after switching to B. A second fixture moves attacks before the grid at 44.1 kHz. Missing or doubled hits must prevent a matched result. Test saving the case, opening it in project history and rejecting modified offsets. Detection uses roughly 10 ms frames. Check with isolated percussive stems and confirm against Piano roll before applying to a real performance.

### Arrangement transition

Run `python -m pytest tests/test_grade_cases.py -k arrangement`. A 14-second fixture has verse 0–2 s, a louder gap from 2–8 s and chorus 8–14 s. The preview must span 4–12 s while the two selected sections differ by 6.02 dB. A silent verse suppresses the dB ratio. In the sample kit A and B, lowering only the verse amplitude from 0.10 to 0.07 increases the contrast by 3.10 dB. Compare against the stored case and listen through the transition before attributing the change to instrumentation. The test does not assess hook quality.

The arrangement review keeps `grade.window_s` at the marked chorus for overlap scoring with the independent reviewer. `grade.measurements.transition_s` is the listening preview, and `revision.loop_s` records the selected comparison range. The three preview choices are checked separately. The Edge smoke harness also accepts `COACH_ONLY_POCKET=1` for the isolated quarter-note test against a running app with temporary local storage.

### Four-beat MIDI practice

Run `python -m pytest tests/test_keyboard_practice.py`. Both bars from all 16 paired scores should round-trip through the MIDI reader. The selected voice uses MIDI tempo events to obtain seconds and the learner's constant BPM to locate quarter notes. The comparison uses the multiset of note-on pitches per half-open beat window. Repeated pitches count separately. A 50 ms early C4 should start 800 samples before the reference at 16 kHz. The monitor uses equal note lengths and common gain. Notes at or above Nyquist leave the table available without synthesized playback. Missing notes, extra notes, rests, invalid MIDI, dense clusters and out-of-window notes have separate checks. Edge reimports the downloaded sample chopping MIDI and switches playback. This fixture checks the application and does not assess a learner's playing technique.

### Keyboard touch

Run `python -m pytest tests/test_keyboard_touch.py tests/test_keyboard_practice.py tests/test_midi_reference.py`. Check all 16 paired scores, the per-bar exercise generator and the three lesson WAV/MIDI pairs. A hand-encoded track changes from 120 to 60 BPM while the pedal is down. A velocity-zero Note On releases the key at 500 ms and CC64 falls to 63 another 1000 ms later. Another channel must not release that note. Test missing releases and overlapping notes of identical pitch without inventing durations. Compare audio after release in dry and sustained previews and verify the 100/80 and 60/80 amplitude ratios in the velocity preview. Edge downloads a single-bar exercise, imports it and checks a CSV row and pedal playback.

### Kiểm tra Groove

Chạy `python -m pytest tests/test_beat_lab.py -q`. Đối chiếu MIDI và WAV từ 60 đến 160 BPM, cộng bốn stem PCM16 ở cùng mức và so với mix trong sai số lượng tử. Bài tám ô kiểm tra đúng một đầu nốt bass thay đổi, kể cả bước 16 ô cuối. Với hai bước bass 2 và 3 ở 160 BPM, swing 65%, dịch riêng bước 2 thêm 40 ms, sự kiện nhả phải được ghi trước sự kiện đánh kế tiếp dù trùng tick.

Trong Edge, thử tắt bước bass đầu tiên rồi tải ZIP và JSON, đặt lại và nạp JSON. Kiểm tra còn 11 đầu nốt dời ở mẫu này. Mở bài tám ô và kiểm tra ô 5 bước 7, tải hai bản WAV/MIDI. Dùng DAW để đối chiếu mốc trong hướng dẫn ở cùng BPM. Kiểm tra tự động không đánh giá cảm giác groove hay âm sắc của nhạc cụ ngoài.

#### Đối chiếu và luyện lại MIDI

Chạy `python -m pytest tests/test_beat_lab.py tests/test_groove_review.py tests/test_groove_drill.py -q`. Các mẫu bao gồm MIDI loại 0 và 1, nốt trùng, nốt ngoài bảng, thiếu nốt, độ lệch trái dấu, hai nốt gần nhau ở swing cao và dữ liệu không hợp lệ. Ghép theo thứ tự, ưu tiên số cặp tối đa rồi giảm tổng độ lệch tuyệt đối.

Trong Edge, dùng mẫu mặc định bỏ bước bass đầu tiên, chọn ô 5 bước 7. Tải gói tám ô, lấy A.mid làm lần 1 và B.mid làm lần 2 với mẫu đích B. Có 200 mốc chung, một thay đổi từ −30 ms về 0 tại giây 8,78. Kiểm tra CSV và nghe hai lần trực tiếp. Ở 75%, tempo còn 90 BPM, lượt tự chơi bắt đầu khoảng 5,333 và 10,667 giây. Cộng ba WAV Click, Dem và Be-mau tại cùng gốc để so với Mau trong sai số PCM16. So Tap với Click cộng Dem ở ô 3 và 5. Đây là phép kiểm tra mốc tổng hợp, chưa đánh giá độ trễ thiết bị hay lựa chọn nghệ thuật.

### Hòa âm ii–V–I và luyện tai

Chạy `python -m pytest tests/test_cadence_lab.py tests/test_ear_practice.py -q`. Kiểm tra tên nốt và lớp cao độ ở 12 giọng, so các đỉnh phổ với MIDI đọc lại ở 60, 97 và 150 BPM. Với F♯ trưởng, bè giữa phải đi E♯4 lên F♯4. Thử cả ô trống, nốt nhân đôi và đầu nốt lệch 151 ms. Ở bài thêm bậc chín, A phải im lặng khi solo bè mới.

Edge tìm bài không dấu, tải ZIP, nạp B.mid và kiểm tra đủ ba hợp âm trước khi đổi bên phát. Khi kiểm tra trong DAW, tắt chuyển giọng tự động. Solo hai bè ở ô 2 và 3, xem số MIDI thay đổi −1 và +1 trong bản B. Phép so này chỉ áp dụng cho cách xếp mẫu.

Ba bài tai dùng tín hiệu tổng hợp hai giây mỗi đoạn. Kiểm tra đáp án ở từng mức bằng khoảng cách đỉnh phổ, hướng nốt cao nhất và thành phần phổ còn lại sau khi trừ tín hiệu tham chiếu đã chỉnh mức. Kiểm tra thêm việc lưu ba lượt, đổi mức và mở đúng bài từ lịch sử. Các mẫu chưa đại diện cho mọi âm sắc hoặc thế đảo.

### Ghép vocal và đối chiếu bản xuất

Chạy `python -m pytest tests/test_vocal_comp.py tests/test_ear_practice.py -q`. Bài ghép dùng fixture hai mức trái dấu để kiểm tra từng mẫu ở cả hai hướng chuyển, 8–96 kHz. Kiểm tra cả hai kênh, khoảng nghỉ chung, mốc sát mép, JSON đảo nguồn, tệp cụt và cực đại sai khác chỉ có ở kênh phải. Mốc khung mẫu bắt đầu từ 0. Vùng crossfade lấy đầu trái và loại đầu phải.

Edge phát cặp mẫu có nhạc nền, đổi sang hai WAV mono 16 kHz dài một giây, tải gói và mở lại JSON. Nạp lại Comp.wav rồi kiểm tra RMS chênh bằng 0 trong CSV. Tại mốc 210 ms, cửa sổ ±100 ms bao gồm khung 1760 tới trước khung 4960. Thử ngoài DAW với hai take có phụ âm ở gần mốc, nghe solo và trong nền ở cùng mức. Mốc RMS thấp nhất có thể làm mất một phần chữ.

Để đo hiệu năng, tạo ba mảng stereo 15 giây ở 96 kHz bằng `np.random.default_rng(1701).uniform(-.25, .25, (1440000, 2))` với cùng bộ sinh liên tiếp. Mã hóa WAV PCM24. Dùng take A trước, bốn mốc 3, 6, 9, 12 giây và fade 35 ms. Đo riêng đọc nguồn kèm tìm mốc thứ hai và nghe nền −9 dB, xuất ZIP và đối chiếu Comp.wav. Không tính thời gian tạo fixture hay trình duyệt.

Bộ kiểm thử tai đo bước nhảy ở giây 1, công suất nhiễu 4,8–7,2 kHz so với phần thấp và thời điểm xuất hiện bè mô phỏng. Đối chiếu cả ba mức và kiểm tra đường trở về đúng bài sau ba câu đúng.

### Đánh giá thực hành và lộ trình

Chạy `python -m pytest tests/test_practical_followup.py tests/test_assessments.py tests/test_learner_report.py tests/test_study_week.py`. Kiểm tra cặp bản sao, dữ liệu cũ thiếu mã, thay đổi mức của bản trước, bản mới còn cần hỗ trợ, gỡ đánh giá và đổi dự án. Đối chiếu lịch ngày và tuần với cùng quỹ. Xác nhận JSON không có tên dự án, mã âm thanh hoặc lời nhận xét.

Trong bài Phách và nhịp, lưu hai bản xuất cùng đoạn dưới một dự án. Đánh giá A, chọn B và bật nghe lại. Thử nạp sai thứ tự, sau đó đổi lại đúng tệp. Kiểm tra mốc trên B trong Lịch sử dự án. Kiểm tra lại cả hai tiêu chí sau khi nghe. Mốc nghe không tự xác nhận thành thạo.

### Xếp lịch bảy ngày

Chạy `python -m pytest tests/test_study_week.py tests/test_review_calendar.py`. Kiểm tra ngày nghỉ, quỹ dưới 5 phút, hạn qua năm mới, bài chung tiên quyết và cập nhật đồng thời từ hai cửa sổ. Thử ghi 12 phút Production qua trang tháng rồi mở lại lịch ngày. So tổng thời gian với quỹ các phần còn lại và mục tiêu hai tuần. Kiểm tra ICS có ngày kết thúc loại trừ, giữ chữ tiếng Việt và bỏ mục chưa xếp. Tệp xuất không chứa nhật ký cá nhân.

### Đối chiếu tháng học

Chạy `python -m pytest tests/test_monthly.py tests/test_month_review.py -q`. Kiểm tra tháng chỉ có quiz, tháng nhuận, giao năm, mốc 17 giờ UTC, nhiều lần cùng ngày, đổi mức và mở lại chủ đề từ trang tháng. Dùng thư viện tạm, ghi một ngày 0 phút và để trống ngày khác. Kiểm tra JSON phân biệt số 0 với giá trị thiếu và không đưa ghi chú vào tệp. Đối chiếu lượt cuối kỳ với lịch sử trước khi chọn bài ôn vì người học có thể đã sửa trong tháng sau.

### Synth, MIDI và phối lớp

Chạy `python -m pytest tests/test_synth_lab.py tests/test_ear_practice.py -q`. Kiểm tra tỷ lệ hài của bốn dạng sóng, giảm dải cao khi hạ tần số cắt, mức nhả sớm, thời điểm vào lớp và sai số cộng hai stem PCM24. Mẫu 4000 Hz chỉ giữ hài đến bậc năm ở 44,1 kHz. Mẫu có Attack 440 ms giữ phím 220 ms phải nhả từ 50%. Thử 1000 ms và kiểm tra câu gốc không đổi.

Edge tải B.mid từ bài ii–V–I thêm chín ở 100 BPM, nạp vào bàn synth, so 15 nốt với mốc chia 3,45 giây, tải ZIP và khôi phục JSON. Tách nốt 38 rồi đổi thời lượng giữ từ 2100 xuống 1000 ms. WAV riêng có 52921 khung mẫu kể cả phần nhả và đệm cuối. Kiểm tra nghe thật trong DAW với normalize tắt, so lớp chính và tổng hai lớp.

Đo hiệu năng riêng cho render và package bằng hai mẫu Pad dài và Thêm lớp ở nửa sau. Câu tải cao có 128 nốt, nốt i từ 0 đến 127 vào ở 0,12 × i giây, giữ 0,65 giây, MIDI 48 + (i mod 24), velocity 90. Thời gian đo không gồm khởi động ứng dụng hoặc trình duyệt.

### Đối chiếu hai đoạn có điểm bắt đầu khác nhau

Chạy `python -m pytest tests/test_reference.py tests/test_reference_windows.py tests/test_audio.py -q`. Thử mốc lệch 1 giây giữa hai tệp 16 và 48 kHz, đoạn im lặng, stereo ngược cực, đuôi ngắn, gain nghe và sửa vùng vượt giới hạn. Với ứng dụng cục bộ đang chạy trên cổng 8501, mở PowerShell và chạy

```powershell
$env:COACH_ONLY_REFERENCE = '1'
try { node tests/browser_audio_smoke.cjs } finally { Remove-Item Env:COACH_ONLY_REFERENCE }
```

Edge đo 440 Hz ở A từ 0 đến 0,5 giây và 880 Hz ở B từ 0,5 đến 1 giây. Nửa đầu B im lặng. CSV phải có bốn mốc tương ứng. Phép thử chỉ đo Web Audio. Để nghiệm thu nghe, chọn hai câu cùng nhịp, đặt mốc vào phách mạnh, cân LUFS và chuyển A/B ở cả đầu và cuối câu. Nếu lệch phách ở cuối, rút ngắn đoạn và căn lại trước khi so dải trầm.

Chế độ COACH_ONLY_REFERENCE cũng kiểm tra tám lượt ABX. Edge đo tần số đầu ra X sau khi phát đủ A, B và X. Với mẫu A 440 Hz và B 880 Hz, bài thử chọn đúng ở lượt lẻ và sai ở lượt chẵn. Kiểm tra điểm 4/8, so từng dòng abx.csv với tần số đã đo và thử lại từ lượt 1. Chuỗi X ngẫu nhiên, kết quả mong đợi cố định. Đây là kiểm thử trình phát và cách tính điểm. Nghiệm thu bằng tai cần hai lần xuất khác một thông số, cân mức và lặp lại trên câu nhạc mới.

### Lưu, ôn và khôi phục ABX

Chạy `python -m pytest -q tests/test_abx_history.py tests/test_reference_windows.py tests/test_restore.py`. Kiểm tra phiên cũ, ngày ở hai biên, tổng theo nguồn, tệp thiếu lượt hoặc sai điểm, tải lại CSV và từ chối khôi phục bản sao hỏng. Định danh trình phát dựa trên mẫu giải mã trong vùng nghe, chế độ và thông số, vì tiêu đề PEAK của WAV FLOAT có dấu thời gian thay đổi.

Với Node và Edge có sẵn, chạy `python tests/browser_abx.py`. Lệnh tự mở Streamlit trên loopback với thư viện tạm, tải hai WAV tổng hợp, kiểm tra X và CSV, lưu trực tiếp, nhập lại tệp rồi phát bài ôn. Sau khi dừng máy chủ, đối chiếu một phiên 4/8 trước và sau khôi phục. Tránh đặt COACH_TEST_ABX_HISTORY trên thư viện cá nhân vì chế độ này thực hiện ghi. Lệnh trên thiết lập biến cho tiến trình con trong thư mục tạm.

### Chỉ tiêu tuần và dự kiến quỹ học

Chạy `python -m pytest tests/test_weekly_goals.py tests/test_study_week.py tests/test_restore.py -q`. Mốc UTC 17 giờ bắt đầu một ngày mới tại Việt Nam. Thử nhiều lượt trùng ngày, sự kiện sau ngày đối chiếu, thay đổi lịch ở cửa sổ khác, tuần giao năm và bản sao có ngày bắt đầu sai. Xem lại bằng cách ghi ngày 0 phút rồi sửa thành 25 phút. Số ngày có nhật ký giữ nguyên, số ngày thực học tăng một.

Chạy `python tests/browser_abx.py --weekly` với Edge và Node. Lệnh dùng một bản ứng dụng tạm. Kiểm tra chỉ tiêu 90 phút, 3 ngày, nhật ký 25 phút, tệp CSV còn thiếu 65 phút và 2 ngày, xem trước lịch rồi đối chiếu Tổng quan. Thử phục hồi sang SQLite mới và so hoạt động từng ngày. Chế độ này ghi dữ liệu thử nên chỉ dùng trên thư viện tạm. Đối chiếu với lịch học thực tế trong một tuần để biết gợi ý phân bổ có phù hợp hay không.

### Ghi nhanh và xếp bài theo số phút còn lại

Chạy `python -m pytest tests/test_daily_sessions.py tests/test_mentor_day.py tests/test_daily_practice.py -q`. Kiểm tra hai cửa sổ cùng ghi, giữ nội dung ghi chú, không cộng trùng sau khi chạy lại, không vượt 1440 phút và không tự sửa quỹ. Thử ngày chưa có chủ đề đến hạn, ngày có chủ đề trễ và buổi dưới 5 phút.

Lệnh `python tests/browser_abx.py --weekly` tiếp tục từ nhật ký 25 phút sang Gia sư, cộng 5 phút vào quỹ mặc định 45 phút và đối chiếu 15 phút còn lại. Bài thử chọn một đáp án tổng hợp trong Luyện tai rồi kiểm tra đúng một ngày luyện tai trên Tổng quan và sau khôi phục. Việc có câu trả lời chỉ chứng minh hoạt động đã được ghi.

### Phần bài còn lại trong lịch 7 ngày

Chạy `python -m pytest tests/test_study_week.py -q`. Đối chiếu tổng phút đã xếp và còn chờ với thời lượng từng bài trong lesson_checks.tsv. Kiểm tra các phần liên tục, không vượt quỹ, ôn đúng hạn và không đưa việc còn chờ vào ICS.

Trong `python tests/browser_abx.py --weekly`, bài nền Phách dài 15 phút. Quỹ nháp ngày đầu 35 phút, đã ghi 25, sáu ngày sau mỗi ngày 45 phút. Kế hoạch còn 280 phút. CSV và ICS phải ghi hai phần 10 và 5 phút trên hai ngày. Bỏ chọn chế độ trừ nhật ký cho tổng 305 phút. Chuyển trang khi chưa lưu quỹ nháp để xác minh Gia sư vẫn dùng 45 phút ban đầu. Bài thử phát WAV trước khi chuyển bước để phát hiện lỗi tải âm thanh.

### Gắn thời gian với bài cụ thể

Chạy `python -m pytest tests/test_lesson_minutes.py -q`. Thử biên 7 ngày, chuyển năm, ghi chung xen ghi theo bài, phân bổ lại mà giữ tổng, xung đột chỉnh sửa và bản sao có số phút theo bài vượt tổng ngày. Kiểm tra cả chế độ toàn quỹ lẫn chế độ còn lại, không thay đổi trạng thái kỹ năng.

Với `python tests/browser_abx.py --weekly`, chọn Phách và nhịp 4/4 khi ghi thêm 5 phút trong Gia sư. Xác minh lịch còn 10 phút bài Phách và 30 phút đã học trong ngày. Bản khôi phục phải giữ đúng 5 phút của bài và tổng 30. Bảng lesson_minutes chỉ lưu ngày, mã bài và số phút. Thư viện cũ chưa có bảng vẫn khôi phục được.

### Kiểm tra học tiếp trong ngày và tính toàn vẹn của thư viện

Chạy `python -m pytest tests/test_lesson_minutes.py tests/test_daily_practice.py tests/test_mentor_day.py tests/test_abx_history.py -q`. Kiểm tra ngày thứ tám sau khi ghi phút, câu sai, kỳ ôn, phần thời gian nhường cho bài kế tiếp và mở Cây kỹ năng mà không thay đổi tiến độ. Trên Edge, `python tests/browser_abx.py --weekly` phải hiển thị tiếp từ phút 6 trong 10 phút sau khi ghi 5 phút cho Phách, rồi đối chiếu với lịch 7 ngày.

Ca kiểm thử xóa thư viện dùng SQLite tạm. Một trigger giả lập lỗi khi xóa phiên ABX sau khi xử lý nhật ký. Kiểm tra giao dịch khôi phục số phút và mục tiêu ban đầu, bỏ trigger và kiểm tra lại trên cơ sở dữ liệu tạm. Đối chiếu bản sao trước đó để xác nhận không bị ảnh hưởng.

### Đối chiếu phiếu quan sát buổi đầu

Chạy `python -m pytest tests/test_first_pilot.py -q` để thử các trường hợp thiếu dữ liệu, trùng mã, mâu thuẫn giữa hai tệp, giữ phiếu cũ và ẩn báo cáo lỗi. Lệnh `python tests/browser_abx.py --weekly` cũng tải hai mẫu CSV trong Dữ liệu và quyền riêng tư. Edge nhập hai phiên tổng hợp, một hoàn thành, một dừng, có một phiếu chi tiết sau 48 giờ. Xác minh tỷ lệ hoàn thành 50%, hai phiên cần giúp và ba lượt giúp ở bước Tiếp tục, từng thao tác 0/1/1 và JSON không có chuỗi đánh dấu riêng tư. Đây là kiểm thử công cụ. Nghiệm thu với người học vẫn cần thực hiện theo FIRST_SESSION_PILOT.md.
