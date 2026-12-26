# Kiểm chứng 2.1 · Windows, Edge, Python 3.11

## Giao diện năm tab · 431e4d2

Edge với SQLite tạm. Lượt đầy đủ đạt 44/44 (glowfinal.log). Sau khi chỉnh thanh tua và khoảng cách Studio, chạy lại npm.cmd run test:e2e -- daily visual.spec studio.spec trong frontend, đạt 13/13 (glowseek.log). Build gồm TypeScript, lint và 2/2 Vitest đạt. Ở giây thứ 1, thanh tua hiển thị 25% trên cả 7 kích thước. Đáy vùng luyện tập cuối cùng ở y=726 cho 1344 × 756 và 1366 × 768, y=860 cho 1440 × 900. Không tràn ngang trên năm tab tại 1366 và 390 px.

Xem .local-grading/base21-today-1366.png và glow-today-1366.png, thay today bằng learn, practice, studio, progress hoặc thay 1366 bằng 390. Ảnh glow-seek-1366.png ghi thời điểm tua. Đây là kiểm tra bằng Edge, chưa nghiệm thu cảm nhận với người học hoặc thiết bị di động thật. Không chạy lại toàn bộ Python cho đợt frontend này.

---

Đối chiếu ảnh gốc sau 62b7e22. Lượt đầu ngày luyện đếm cả tổng kết tuần là vùng thứ bảy và ảnh cho thấy phần dưới bị cắt. Chuyển tổng kết thành footer và chỉnh khoảng cách. Sau cùng chạy npm.cmd run test:e2e -- daily transport lesson.spec profile.spec đạt 17/17 (ref3.log), thêm daily.spec -g 1344 đạt 1/1 (refexact.log). Kiểm tra thao tác tua ±0,5 giây, chọn 0,75×, chuyển A/B/X, lặp, EQ, pad, lưu và mở lại. Sáu vùng nằm trong khung, đáy y=722 trên 1344 × 756 và 1366 × 768, y=860 trên 1440 × 900. Ảnh .local-grading/daily-1344.png, daily-390.png và eq-explore.png. Các số đo dùng thư viện trống. Lint, typecheck, build và 2 Vitest đạt. Không chạy lại toàn bộ Python vì đợt này chỉ sửa frontend. Chưa đo cảm nhận của người học.

Sau c78d36e, pytest tests/test_classroom_daily.py đạt 2/2 gồm 23:59 → 00:00 UTC+7 bằng đồng hồ thử và phục hồi sang tệp khác, giữ X và thống kê. npm.cmd run build, lint và npm.cmd run test:e2e -- daily profile.spec đạt 10/10 trên Edge, gồm hai tab trả lời khác nhau cùng ID (.local-grading/p5sync.log). Sau khi chuyển liên kết tệp riêng lên thanh nghe và căn mốc tần số theo log, đáy 6 vùng ở y=720 trên 1366 và 771 trên 1440 với DB trống. Ảnh mới nhất daily-1366.png, daily-390.png, eq-explore.png. Chưa chạy lại toàn bộ hai bộ test sau thay đổi này.

Từ 86fd3c8 trên feature/daw-learning-2-frontend. Mỗi máy chủ api.e2e dùng SQLite tạm. Ảnh và log dưới .local-grading, không đưa vào Git.

- P0 và P1 chạy npm.cmd run test:e2e -- lesson.spec trong frontend. Mỗi lượt 5/5. Ảnh p0-390.png, p1-390.png và hai ảnh 1366 cùng tên. Trang đầu trên 1366 có nút nghe trong bài ở y=269 px sau thay đổi.
- P2 chạy daily.spec. Lần đầu thanh tua chưa gắn ref, có 3 lỗi khi đang thay bản build. Chạy độc lập lại 6/6 đạt (p2fix.log). tests/test_classroom_daily.py so RMS với sai số tương đối 0,0001, tỷ lệ phổ 2,5 kHz so 55 Hz giảm 6 dB ±0,1 dB. Kiểm tra cùng X, gửi lặp, 409 và tự học. Phép đo không thay cho nghe.
- P3 chạy lesson, journey, rewards, studio đạt 11/11 (p3design.log), sửa trễ 150 ms về 0 ms, mở lại, đi tiếp và kiểm tra CTA. Ảnh today-390.png và studio-390.png.
- P4 pytest -q -rs trên bản sao mã cô lập đạt 818, bỏ qua 2 launcher do thiếu .venv, 2 cảnh báo (p4python.log). Chạy riêng test_install.py đạt 7/7 gồm 2 launcher. Edge đạt 36/39 lần đầu. Hai ca profile thấy XP lặp và transport phát hiện mở AudioContext ngay khi vào trang. Đã bỏ dòng lặp và dùng OfflineAudioContext để giải mã. Ảnh 390 cho thấy nhãn che bước 9 nên tách hẳn tên hàng ra ngoài vùng cuộn.
- P5 chạy lại npm.cmd run test:e2e, 39/39 trong 2,6 phút (p5design.log). Thử thêm daily-controls.spec riêng 1/1 (p5controls.log), so đoạn PCM đầu của 12 pad, Tap Tempo, Swing, kéo EQ và đặt lại. npm.cmd run lint, typecheck, build, test:unit 2/2 đạt. Sau khi bổ sung level chạy lại api.contracts và 17/17 pytest classroom, rewards, starter, daily và v2_baseline, một cảnh báo Starlette (p5python.log). Chưa chạy lại toàn bộ Python sau bổ sung level.
- Sáu vùng đều nằm trong màn 1366 × 768 (đáy 755) và 1440 × 900 (đáy 805). Kiểm tra thêm 1024 × 768, 768 × 1024, 390 × 844 và 720 × 450. Ảnh before-practice-1366.png và after-practice-1366.png dùng gói 2.0 starter và bản mới, tương tự với 390. Xem playing-1366.png, correct-1366.png, wrong-1366.png, eq-explore.png, lanes-390.png. 720 × 450 với DPR 2 mô phỏng không gian hiển thị khi zoom, chưa thử zoom gốc 200% hoặc bàn phím ảo thật.
- Đối chiếu độ sáng tương đối sRGB. Chữ chính trên panel 13,72:1, phụ trên Coach 7,38:1, chữ trên nền đào 9,44:1, đường điều khiển trên nền nâng 4,43:1, sóng A trên panel 7,68:1. Chưa kiểm toán mọi trạng thái từng trang. Ảnh gốc được gửi sau lần đo này, xem phần cập nhật trên. Chưa thử người học, MIDI thật hoặc CI từ xa.

# Kiểm chứng 2.0 · Windows 11, Python 3.11, Node 22.22.0, Edge

## P7g · buổi học đầu tiên trên 44f4ea6

Đặt DAW_TEST_ROOT đến thư mục Bản cài 2.0 starter/DAW-Learning-2-preview-win64 đã cài, chạy npm.cmd run test:e2e -- starter. Cả 2 ca đạt (.local-grading/kit-starter-edge.log).

Chạy lại npm.cmd run test:e2e, 33/33 đạt sau 2,1 phút (.local-grading/starter-full.log), có WinError 10054 khi đóng kết nối. Cài từ gói mới qua install.cmd --no-pause tại Bản cài 2.0 starter, pip check đạt, pytest như dưới cộng tests/test_install.py đạt 23/23 với một cảnh báo Starlette (.local-grading/install-starter-v2.log và kit-starter-v2.log).

Python 3.11 với tests/test_classroom.py, tests/test_classroom_rewards.py, tests/test_classroom_starter.py và tests/test_v2_baseline.py đạt 16/16, một cảnh báo Starlette (.local-grading/firstpython.log). Fixture gồm 30 phút, beat đã chọn và trường ngoài biểu mẫu. Đọc lại bằng V1 sau khi sửa, giữ trường riêng, ghi lặp thành công, tab cũ trả 409 và khóa lạ trả 422. PCM trong hai WAV khớp từng byte với Reference trong dự án ZIP. Đây là phép đối chiếu với bộ tạo âm V1, chưa nghe bởi người học.

Trong frontend chạy npm.cmd run lint, run build và run test:unit đạt (2/2). Edge ở 390 và 1366, mở Học tập → Buổi học đầu tiên. Ban đầu audio chưa hiện thời lượng trước khi phát. Sau khi tải metadata, cả hai hiển thị 0:04 và phát B dừng A. Đánh dấu bước đầu, nhập ghi chú và tải lại còn dữ liệu. Ảnh .local-grading/starter-390.png và starter-1366.png. Lượt chạy chung đầu tiên 4 đạt, 2 lỗi do công cụ vào danh sách bài. Tách nhóm công cụ, giữ nguyên assertion hành trình.

Gói riêng dist/starter/DAW-Learning-2-preview-win64.zip có SHA256 d2556f09950f5277a3043250bb95c4f3126541865bb0eb191f83a80c3919ea6c, 136127435 byte, 364 mục, 60 wheel. Đã kiểm CRC và loại trừ tệp SQLite, WAV, .env, node_modules, .venv, .local-grading. Gói được tạo trước khi ghi kết quả vào tài liệu này.

## P8 · bản thử đóng từ d99c215 với launcher và khóa wheel bổ sung

Đặt DAW_TEST_ROOT trỏ tới thư mục đã cài, chạy npm run test:e2e từ frontend, Edge đạt 31/31 trong 1,9 phút (.local-grading/kit-edge.log). Mỗi ca khởi động api.e2e trên DB tạm.

Trên git archive d99c215, pytest -q -rs đạt 815, bỏ qua 2 launcher do thiếu .venv trong bản sao, 2 cảnh báo. Edge V1 --full đạt. npm ci, lint, typecheck, Vitest 2/2, build và Edge 31/31 đạt. Xem .local-grading/release-check-*.log. Không chạy CI từ xa.

Đóng theo README. SHA256 f1eb2d07e238ac6e803743189e7335477a58080c6d89dbb6f02f2c3bba8c1e54, 136122383 byte. ZipFile.testzip và kiểm kê 362 mục đạt, gồm 60 wheel, không có SQLite, WAV hay .env. tar.exe gặp lỗi tên thư mục có dấu. Giải nén bằng .NET vào Bản cài 2.0 final, chạy install.cmd --no-pause với --no-index và kiểm tra hash. pip check đạt. Thiếu Tcl/Tk cho hai tiện ích GUI V1, dùng --console. Pytest classroom, rewards, baseline và install đạt 22/22 gồm cả launcher, 1 cảnh báo Starlette. Xem .local-grading/install-final-v2.log và kit-final-v2.log. Khi 8765 đang dùng, DAW_OPEN_BROWSER=0 và start-v2.cmd trả 1 kèm báo cổng bận, phiên đang dùng vẫn phục vụ 65 bài. Trên source, pytest tests/test_release_windows.py tests/test_install.py đạt 13/13 gồm từ chối WAV trong assets. Chưa thử rút mạng hoặc nhấp đúp trên máy sạch.

## P7f · sau 94cc74d

30 pytest liên quan đến API, kế hoạch, lịch, bàn giao, tìm kiếm và workspace đạt (.local-grading/portfolio-python.log). Build đạt. Hai ca Edge -- projects ban đầu chọn trùng đoạn mô tả và nút. Dùng vai trò button, chạy lại 2/2 đạt. Nhập đề cương CSV, mở đúng pulse, tạo và tải lại Portfolio, lập phiếu JSON từ WAV tổng hợp và kiểm tra khớp tệp tại 1366 và 390 (.local-grading/projects.log). Chưa kiểm tra xóa và liên kết toàn bộ lịch sử.

## P7e · sau c14bc14

17 pytest test_classroom và test_weekly_goals đạt. Build và hai ca Edge -- calendar đạt, 1366 và 390 px. Ghi 30 phút kèm ghi chú, đổi mục tiêu và chỉ tiêu 90 phút, tải lại vẫn hiện 30/90, xuất CSV 8 tuần. Xem .local-grading/calendar.log và calendar-390.png. Chưa đối chiếu đầy đủ màn tổng kết tháng.

## Tích hợp P0–P7d tại d075855

- git archive d075855 giải nén vào .local-grading/v2-check-d075855 không chứa DB gốc. Python 3.11 chạy -X utf8 -m pytest -q -rs --tb=short. 815 đạt, 0 lỗi, 2 bỏ qua do thiếu launcher ngay trong bản sao. Hai cảnh báo Starlette và Altair. Chạy lại tests/test_install.py -k windows_console_exit_status tại checkout có .venv, cả hai đạt. Xem .local-grading/final-python.log.
- Sau Prettier, npm run lint, typecheck, test:unit (2/2), build, test:e2e (27/27 trong 1,7 phút) đều đạt. Log .local-grading/final-*.log. Nút nghe ở y=336 và 291 px tại 1366 và 390, 2 thao tác. Edge thật, kích thước và cảm ứng mô phỏng. Chưa xác minh zoom trình duyệt gốc hay người học.
- Khởi chạy riêng api.preview trên loopback 8765, kiểm tra HTTP 200 trang /today, health schema 1, home trả 65 bài. Không dùng DAW_LIBRARY, chỉ dùng .local-grading/v2/preview.sqlite3 mới. Không đổi start.cmd, không push GitHub hoặc phát hành. P8 chưa chạy.

## P7d · sau e564671

pytest test_ear_round và test_classroom đạt 15, build và test:e2e -- practice đạt 2/2. Dùng chung lời dẫn cho 39 chủ đề. Trên 1366 và 390 phát mẫu Cao độ, trả lời và tải lại, xem câu tiếp, lưu khảo sát, phân tích hai WAV pulse và signal_flow. .local-grading/practice.log và stems-*.png. Chưa kiểm tra toàn bộ chủ đề qua UI, thu âm, bài nhại, A/B stem và phát lặp theo vùng.

## P7c · sau 8c0d520

27 pytest (test_classroom, test_restore, test_v2_baseline, test_classroom_rewards) đạt. Dùng lại checked_backup đã tách sang coach.restore, kiểm tra inventory và model mới, xác nhận theo digest. Test tạo bản riêng sau khi đổi mục tiêu trên DB đang mở, đọc bản phục hồi rồi so DB gốc từng byte. Edge test:e2e -- profile đạt 2/2, tải snapshot có XP, phục hồi, từ chối tệp hỏng, vẫn mở được Hôm nay. Log .local-grading/profile.log. Chỉ kiểm tra trên thư viện tạm.

## P7b · sau 0fb30ff

npm run build, test:e2e -- compare đạt 2/2 ở 1366 và 390. WAV pulse và signal_flow, nghe A/B/X ở mỗi lượt, chọn 8 lần, lưu bằng coach.abx_history, tải CSV rồi nhập lại không tăng số phiên. Kiểm tra tên tệp ẩn trong thử thách. .local-grading/compare.log. Chưa đối chiếu tất cả biểu đồ, mốc và phím tắt V1 hoặc xác nhận tai người.

## P7a · sau a8eedd1

pytest -k analyzer đối chiếu toàn bộ snapshot của mẫu gain, so bằng tuyệt đối vì cùng hàm Python. npm run build và test:e2e -- analyzer đạt 2/2 sau khi dùng hai đường dẫn WAV riêng và định vị combobox theo tên trợ năng. Edge nhận tệp PCM16 120 giây, PCM24 300 giây, trả HTTP 200, hiển thị 290–300 s, phát HTML audio, lưu và mở lại lịch sử. Mobile thử 10 giây cuối của nguồn 12 giây. .local-grading/analyzer.log và history-v2-*.png. Chưa xác minh mẫu cuối qua đầu ra thiết bị, chưa đủ tính năng Analyzer V1.

## P6b · sau c1a928f

Edge trên build thật test:e2e đạt 17/17 trong 58,9 giây. Thử 5 nhiệm vụ R&B tại 1366 và 390, đổi PAT/SONG, kiểm tra nộp và tải lại, xuất WAV mono PCM16 dài 9,6 s có tín hiệu sau giây 8, MIDI và mở lại bốn clip. Ảnh .local-grading/studio-390.png. Mobile đã tách thanh điều hướng khỏi vùng cuộn. pytest -k studio kiểm tra cả R&B và Trap, so tick, độ dài, pitch, velocity và chống cộng lại XP. Hai test bổ sung -- transport đạt 2/2 sau khi sửa truy vấn combobox, đo 20 lần quay playhead và 20 lần đóng AudioContext (.local-grading/transport.log). Không thay thế phép đo click tại điểm nối hoặc thử thiết bị thật.

## P6a · sau 44c8279

npm run build, test:e2e -- roll đạt 2/2 ở 1366 và 390. Dựng hợp âm, cắt bass, nghe, nộp và mở lại, tải MIDI và chọn nhập. Xem .local-grading/triad-390.png, thanh dưới che một phần lưới trên ảnh toàn trang. Test API -k roll ban đầu khác thứ tự nốt, so lại tất cả trường theo thứ tự thời gian MIDI đạt, kể cả tick 7 ngoài lưới, velocity 51, tệp hỏng và quá 64 KiB. Chưa xác minh MIDI vật lý. Hỗ trợ một ô 4/4 và kênh giới hạn ghi tại màn hình.

## P5b · sau 16114cc

Checkout sao chép không DB vào .local-grading/suite-d81_pjp4. python -X utf8 -m pytest -q -rs --tb=short đạt 811, 2 launcher bỏ qua, 2 cảnh báo Altair và Starlette (.local-grading/python-v2.log). Test API duyệt 65 ID, kiểm tra thứ tự bài nền, câu hỏi, bài tập, xung đột ghi chú. Build, lint và 2 Vitest đạt. Playwright 11 đạt, 2 lỗi checkbox khi gợi ý đổi vị trí. Chuyển gợi ý xuống dưới và phân biệt key theo component. Chạy lại curriculum --repeat-each=2 đạt 4/4 (.local-grading/course-*.png), phát WAV pulse qua HTML Audio, trả lời, đánh dấu một bước, lưu và trở về qua Hôm nay. Chưa đo hết tài nguyên hoặc xác minh với người học.

## P5a · sau 93eaa9e

pytest tests/test_classroom.py tests/test_classroom_rewards.py đạt 8. Lượt sửa thật và khác đề gốc mới tính ngày. Cố định 23:59 và 00:01 UTC+7, 5 sai + 5 sửa đúng + 0 gửi lặp + 0 luyện lại + 5 ôn đúng sau hai ngày. Khôi phục 15 XP và bốn thành tích. Kiểm tra hai luồng, ngày nghỉ, trigger SQLite chặn ghi thưởng hoàn tác cả lượt, sự kiện và nháp. npm run build và test:e2e đạt 11/11 trong 37 giây, gồm hai ca kiểm tra lịch sử và 10 XP sau reload ở 1366 và 390 (.local-grading/rewards-*.png). Lịch thực hành clap riêng áp dụng khoảng cách INTERVALS của coach.lesson_checks. Chưa có thưởng cho DAW.

## P4 · sau 73591f3

npm run build, npm run test:e2e đạt 9/9 trong 32,4 giây. Đọc trực tiếp AudioBuffer ở Edge khi phát, RMS > 0,01 và dài 2,4 giây. Kéo 14 → 13, hoàn tác → 14, làm lại → 13, chuyển về Hôm nay xác nhận AudioContext đóng. Tại 5 kích thước nộp sai, tải lại, sửa, nghe, nộp, đo 150 ms → 0 ms, tải lại. Desktop 1366 và mobile 390 đã xem ảnh. Test Python kiểm tra biên ±10 ms, sớm, trễ, pitch, thừa và trống. Giới hạn bài đầu là lưới 1/16, chỉ sửa vị trí clap thứ hai. Chưa nghe bằng tai.

## P3 · sau 9a6ff92

pytest tests/test_classroom.py tests/test_v2_baseline.py đạt 8, gồm DB chỉ đọc, so OpenAPI với models.ts, daily_tasks, toàn bộ tiên quyết, chống thêm phút lặp. npm run typecheck và lint đạt. Playwright lần đầu 5 đạt, 3 lỗi do bộ chọn trùng và phím gửi lúc đang lưu. Chọn theo vai trò link, đợi nút bật, xác nhận bước 13, chạy lại đạt 8/8 trong 30,1 giây. Hai ca mới tại 1366 và 390 kiểm tra bass_808, tìm không dấu, Back, ID hỏng, tải lại, ghi 15 phút chung và 15 phút theo bài. Workflow Windows thêm job classroom chưa chạy từ xa.

## P2 · sau f5a7293

pytest tests/test_classroom.py đạt 3, cảnh báo Starlette. So ID, đường bass_808, tiến độ, khôi phục, draft và submission chống trùng, DB hỏng. Build thật trên Uvicorn, mỗi ca Playwright dùng thư mục và cổng tạm. 5/5 kích thước qua tải lại sai → sửa → nghe → nộp đúng → tải lại. 390 px khởi động lại Python. Chạy riêng test:e2e -- recovery đạt 1/1, dừng backend khi sửa, thử lại, tab cũ bị từ chối, làm rơi phản hồi sau commit rồi gửi lại vẫn 1 bản ghi. Log .local-grading/react.log ghi đè mỗi lần. Nút nhãn bè đã bỏ cố định để tránh che nốt. Chưa kiểm tra zoom gốc, thử người thật, CI hay installer.

## P1 · thử trong bộ nhớ trên 31146a2

Trong frontend, npm ci, npm run typecheck, lint, build, test:unit (2 đạt), test:e2e (5 đạt). 1440×900, 1366×768, 768×1024, 390×844 cảm ứng và 720×450 DPR 2 mô phỏng không gian 200%. Chưa đo zoom gốc. Hai thao tác từ Hôm nay, y nút nghe 315 và 264 px ở 1366 và 390. Thử sai +150 ms, sửa bằng nút và nộp đúng qua Edge. Đo PCM 48 kHz 115200 mẫu. Xem ảnh 390 trước và sau tự cuộn, nốt 14 hiện ra nhưng nhãn cố định che một phần bước 9. Xem DESIGN.md cho đường dẫn. Chưa đo tương phản toàn bộ.

## P0 · e7e3b93

- git archive HEAD giải nén trong .local-grading/v2-base, không có practice.sqlite3. Dùng Python của .venv gốc chạy python -X utf8 -m pytest -q -rs. 800 đạt, 0 lỗi, 2 bỏ qua do bản sao thiếu launcher .venv, 1 cảnh báo Altair (.local-grading/v2-base.log). Chạy riêng tests/test_install.py và tests/test_v2_baseline.py tại checkout với tmp_path, 9 đạt gồm cả 2 launcher.
- DB trống và schema thiếu updated có ghi chú tiếng Việt. checked_backup → restore sang thư mục khác → đọc và ghi tiếp bằng coach.progress V1. So toàn bộ ID, trường, thời gian và inventory, snapshot cắt còn 35 byte bị từ chối và đích giữ nguyên từng byte. Chưa chuyển DB cá nhân.
- Trên bản sao, python tests/browser_abx.py lần lượt --capture before, --full, --weekly, --long, --questions đều exit 0 (.local-grading/v2-browser.log và v2--*.log). Full kiểm tra xuất và khôi phục. Long đo PCM 120/300 giây và giữ mốc 290 giây. Không kiểm tra mô hình.
- Chạy thêm --capture before với đo DOM trên profile tạm. 24 ảnh .local-grading/before-{home,course,lesson,ear,analyzer,history}-{1440,1366,768,390}.png và v2-metrics.log. Nghe nhanh từ Phòng học 1 lần bấm. Tại 1366 và 390, nút phát y=549/492 px. Cây kỹ năng cao 2189/2946 px, lưu y=1696/2223 px. Không tìm thấy nút Web Audio #play trên Cây kỹ năng.
- Chưa xác minh với người học, chưa nghe bởi người thử. Kịch bản thử là mở Hôm nay, nghe, sửa clap, mô tả thay đổi, mở lại. Ghi giây tới nghe, phút tới kết quả, điểm vướng và số lần trợ giúp. Mục tiêu 30 giây và 3–5 phút.

## 2.1.1 · Phạm vi PC

Tại f33743a, cùng bản ghi clap/1 đã cấp 10 XP nhưng nhiệm vụ dùng khóa clap. Hai ca clap-pc thất bại với 0/1 cả sau F5. guess-pc bấm chọn A ở ba ID chưa phát và được tính 3/3, tình cờ đúng cả ba. Đối chiếu before.log trong .local-grading/pc-2.1.1-2.2. Không suy ra tỷ lệ đúng từ tiến độ ngày.

Dùng LOCAL_ZONE khi cấp thưởng và đọc kết quả đúng đã lưu. Giữ ID clap/1 của 2.1. Thêm bảng daily_playback nếu chưa có, không đổi hàng daily_eq_v1. Mỗi nguồn chỉ lưu một lần khi đạt 500 ms. Đây là ngưỡng kỹ thuật để loại bấm lướt, không phải đo tai người. Clock của AudioContext đo khi phát và có gain, giới hạn đoạn không lặp theo độ dài còn lại chia tốc độ. Tua và dừng chốt khoảng cũ. Phần dưới mốc chưa lưu mất khi tải lại. API tin vào báo cáo của client cục bộ, kiểm tra ID đã mở, nguồn, ngưỡng và trạng thái chưa trả lời. Không chống giả mạo client chủ động. Lượt cũ thiếu bằng chứng chỉ giữ lịch sử. Bản 2.1 không biết lọc bảng mới, nên phục hồi bằng bản sao riêng khi cần quay lại.

Chạy npm.cmd --prefix frontend run test:e2e:pc -- --list trước khi chạy bộ PC. Playwright lọc tag @pc, giữ @compact cho đợt khác. Mỗi ca dùng server cổng động và SQLite tạm. Xem tests/test_classroom_daily.py để lặp đo RMS và tỷ lệ 2,5 kHz so với 55 Hz. Đó là phép kiểm tra chênh lệch tương đối của bộ lọc, không đo chất lượng cảm nhận.

## 2.2 · Nghiệm thu PC ngày 19/12/2026

Máy Windows build 26300, Edge 159.0.4402.55, Node 22.22.0, npm 10.9.4, Python 3.11.9. HEAD đầu f33743a, mốc sửa nghiệp vụ fa147f8. Lệnh chạy từ gốc trong PowerShell.

```powershell
.\.venv\Scripts\python.exe -m api.contracts
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e:pc -- --list
$env:PC_STAGE="repeat"
npm.cmd --prefix frontend run test:e2e:pc -- --workers=3
git diff --check
```

Chạy với SQLite tạm trên cổng động, không ghi bài vào thư viện cá nhân. Ảnh, số đo và log nằm trong .local-grading/pc-2.1.1-2.2. Vòng 0 before.log có 3 ca đỏ theo dự kiến. Giai đoạn 1 pyclap và clap đạt 16 Python, 4 Edge. Giai đoạn 2 p2py đạt 824 Python, v211 đạt 30 Edge, 4 Vitest. Giai đoạn 3 p3py và p3 đạt 18 Python và 12 Edge. Giai đoạn 4 p4 đạt 12 Edge. Các nhóm có ca trùng, không cộng dồn. Ca đến hạn dùng phản hồi home thay ngày trên trình duyệt, bộ Python kiểm tra cấp thưởng theo lịch riêng.

Dùng before- và pc22- kèm today, practice, clap, result, quest rồi -1366.png hoặc -1920.png để đối chiếu trước sau. Thử với cùng dữ liệu khởi tạo, không so pixel động hoặc suy luận đáp án ngẫu nhiên. Ca controls-pc kiểm tra cả đúng và sai bằng cách đối chiếu bộ đệm X với A từ phía kiểm thử. Bộ thử tín hiệu 12 pad đo các đoạn PCM đầu khác nhau và so chuột với phím. Cần người nghe kiểm tra âm sắc và thiết bị phát. Không có kết luận về khả năng học lâu dài.

Kiểm tra ma trận ở 100% đo bằng CSS pixel. Khung 1280 × 640 chỉ yêu cầu thao tác nghe và trả lời, cuộn tới công cụ dưới. Các khung 1280 × 720, 1344 × 756, 1366 × 768, 1440 × 900, 1536 × 864, 1920 × 1080 đo đủ sáu bảng và kiểm tra giao nhau. Zoom dùng cấu hình mặc định của Edge trong profile tạm với cửa sổ ngoài rộng 1920, xác minh devicePixelRatio 1,25 và 1,5 và đo lần lượt 1517 × 790 và 1264 × 659 trên máy thử. Đây là zoom trình duyệt. Không dùng giả lập cảm ứng. Đo sáu cặp chữ/nền từ computed style và viền ô nhập, không phải kiểm định mọi trạng thái hay mọi điểm chuyển sắc.

Các lỗi tìm thấy khi chạy lại gồm liên kết ôn trùng bài ưu tiên, màu nền nút nộp bị ghi đè và bộ lắng nghe bàn phím gắn sau khi pad đã hiện. Giữ kiểm tra 12 âm và đổi sang gắn phím trước lần vẽ đầu. Dùng Page.captureScreenshot của Edge để lấy toàn bề mặt khi zoom vì thao tác chụp theo CSS pixel đã cắt mép phải. Kiểm tra thêm vị trí Coach và nút nghe lại. Giữ lại log cũ để đối chiếu.

Kết quả giai đoạn 5. pytest -q đạt 825 với hai cảnh báo deprecation Starlette và Altair (finalpy.log), trong đó có khôi phục bản sao dựng đúng cấu trúc bảng EQ 2.1, chạy migration hai lần và kiểm tra XP. Lint, typecheck, build và 4 Vitest đạt. Sau các lượt 42/43 ở final.log và accepted.log, lượt pc22.log đạt 43/43, 0 bỏ qua. zoomfinal.log kiểm tra lại 2/2 sau khi đổi cách chụp. Hình compare-pc.png và zoom-and-session.png nằm trong thư mục chứng cứ. Có WinError 10054 khi đóng kết nối của server tạm, không mất bài ở ca recovery. Tương phản chữ đo 8,60–13,50:1 trên sáu cặp, viền ô nhập 4,43:1. Đáy sáu bảng tại 1280 × 720 là 678,125 px. Màn thấp và zoom cho phép cuộn dọc.

## Kiểm tra bổ sung 2.2 PC từ mốc 5ce38bd

Các log và ảnh dưới đây nằm trong .local-grading/pc-2.1.1-2.2/. Dùng Windows, Edge 159.0.4402.55 và cơ sở dữ liệu thử riêng.

- Giai đoạn 3. Từ Hôm nay làm bài clap, nghe lại hai lần nộp, trả lời ba lượt ABX rồi tải lại Tiến độ. Kiểm tra 4/4 bước trong ngày riêng với số đúng trên mẫu EQ đã xác minh, độ lệch clap gần nhất và phút tự ghi. Không suy ra năng lực chung từ XP. Trước đó thiếu số liệu EQ trên Tiến độ và thao tác nghe lại tại kết quả. 19 ca Python đạt. Edge ban đầu 8 đạt và 1 lỗi do lặp nhãn hướng dẫn. Sửa nội dung rồi chạy lại 2/2, toàn nhóm đạt trong post.log. Xem post-gallery.png.
- Giai đoạn 4. loop-before.log có ba ca đỏ trước sửa. Chọn B, đặt đoạn 0,5–1,5 s, qua ba vòng tắt lặp giữa đoạn ở 0,75× và 1,25×. Âm thanh vẫn đi tiếp nhưng onended và hàm vẽ đưa kim về trái. Nay lưu vị trí trước khi đổi chế độ và giữ ở 1,50 s (37,5% mẫu) đến lần phát tiếp. So post-end-0.75.png và post-end-1.25.png. Sau Xem lời giải, rê chuột lên Lượt mới. Quy tắc hover đổi nền khiến màu chữ cũ khó đọc. Đặt cả cặp màu, đo trên Edge từ 1,14:1 lên 12,32:1.
- Đèn pad cũ dùng hiệu ứng bấm và ánh sáng cả khi nghỉ. Nay nghỉ không glow, hover nền xanh, giữ tím nhạt, phát xanh lục theo đồng hồ Web Audio. Kiểm tra giữ phím, nhả, Escape và mất focus trong loop-pc. Xem loop-pads.png. studiofix.log đạt 11/11. Chạy npm.cmd --prefix frontend run test:e2e:pc -- daily-controls.spec controls-pc --fully-parallel --workers=4 --repeat-each=5 đạt 20/20, gồm 10 lượt kiểm tra âm 12 pad. Ảnh lặp tách theo chỉ số lần chạy. pads4.log chỉ phản ánh mẫu thử trên máy này.
- Giai đoạn 5. postpy.log đạt 825/825, hai cảnh báo thư viện như lần trước. Lint, typecheck, build, Vitest 4/4 đạt. npm.cmd --prefix frontend run test:e2e:pc -- --workers=3 đạt 47/47, không lỗi hoặc bỏ qua (post.log). Đã xem post-pc.png và post-zoom.png theo ma trận trên, zoom thật 125% và 150%, cuộn dọc khi thiếu chiều cao. Cả hai phiên 1366 và 1920 đạt. Chưa thẩm âm qua thiết bị ngoài hoặc quan sát người học thực tế. Mobile tạm hoãn.

### 3.0 PC · P0
20/12/2026 · feature/daw-learning-3-coach-pc từ 3c366a8133d61fc7fe01e1e89954c91cde8f4eac, 4 prompt chưa theo dõi. Windows Python 3.11.9 Node 22.22.0, lockfile npm hiện có, 12 luồng, RAM 34,14 GB, Ollama qwen2.5:0.5b. Không có ZIP Coach. FTS5 afc804de5363c31cfd2d93ffb55ffbf5d142a2dda6a571ab6184f802b79d53ed đạt 24/24 top1, 4/4 từ chối, 30 mục 29 URL và 65 liên kết bài. .local-grading/coach-3/ có list, base.build, base.log (47/47 PC), base.pylog (824 đạt, một AppTest quá 3 s khi chạy song song, chạy lại riêng đạt trong retry). Ảnh .local-grading/pc-2.1.1-2.2/v3base*.png. Tiếp theo sửa bốn lỗi FE theo red.log và red2.log.

### 3.0 PC · P1
Trước sửa, /learn và /studio giữ 650 và 630 px (red2.log). Session lưu kết quả ABX khi CTA cần lượt mới, Hôm nay chọn signal_flow sau clap, thiếu bản đồ. Đã khôi phục cuộn theo lịch sử, focus main, kiểm tra đáp án đã lưu trước khi mở lượt, dùng nextAction và cây bài nền. Xem plan.png. Edge path.log 8/8, Vitest 13/13. today-pc giả lập đến hạn sau 3 lượt theo ưu tiên mới. Đang chạy fe.log toàn PC. Tiếp theo đo WAV cục bộ.

### 3.0 PC · P2
fe.log 51/51 PC. Tự triển khai vì thiếu ZIP. API không lưu WAV, sử dụng lại analyze, weakest_mono và mono_measurement. tests/test_mix_coach.py và nhóm liên quan 26/26, dsp.log 3/3 Edge. Ảnh v3dspmix1366.png xác nhận 4,000–4,500 s, RMS mono A bằng 0, B 0,34527 FS. Chủ đích căn mốc do người dùng xác nhận, chưa thẩm âm. Chưa nối nguồn và suy luận. Tiếp theo sổ quyền, thu thật và index riêng.

### 3.0 PC · P3 · thu thật
.local-grading/coach-3/collection.json ghi 31 URL, 27 metadata có locator, ba 404 và một robots. Đã thay URL latest bằng 0.11.0, 26 bài thử tự viết / 7 đơn vị, 1 trang mục lục chỉ metadata. Không cấp quyền nội dung gốc. 7 test thu đạt. Thiếu nguồn chuyên sâu các nhánh R&B, V-Pop, C-Pop và thẩm định độc lập. Khóa trước khi chỉnh truy xuất 60 validation + 60 test do Codex soạn, SHA256 test theo byte Windows ae2e10032d5eacb10966a5ed01fa23c2ee51f82e2d5137836238090069d2066a. Tiếp theo xây index.

### 3.0 PC · P4
Index FTS5 c1bf13de4fb3 (56 mục, không embedding). tests/test_knowledge.py cùng retrieval_eval và question_eval 20/20. CLI evaluate legacy 24/24 và 4/4. Validation cũ Hit@3 28/40, mới 40/40, Hit@1 38/40 và từ chối 10/10. Xem .local-grading/coach-3/val.json. Chưa dùng test giữ riêng. Tiếp theo tích hợp sinh phản hồi có ràng buộc.

### 3.0 PC · P5
API mix-coach nhận câu hỏi và WAV cục bộ, không lưu câu hỏi hoặc RAW. Bộ sinh giới hạn câu hướng dẫn theo ghi chú và ID đã duyệt, ghép câu hỏi nghe lại, không sinh số đo. 7 test coaching. GPU hết 90 s ở MIDI, tự dùng offline. CPU thực 9,05 s và 3,94 s cho MIDI và kick (cpu.log). Đổi sang CPU. Ảnh source.png cho thấy chữ dọc, đã sửa và đo lại chiều cao, xem coach.png. grounded.log 11/12 do Playwright xử lý hai lần lệnh hủy, cancel.log 2/2. ai.log 12/12 gồm hai phiên trọn vẹn. Chỉnh xếp hạng dựa trên validation, index 4b50dd7dd722. validation 40/40 top1 và 10/10 ngoài phạm vi. Tiếp theo đo tập test đóng băng.

### 3.0 PC · P6 · khóa lượt đánh giá bổ sung
Bộ test đầu có 40/40 nguồn đầu và 40 lượt model thật. Ví dụ LUFS cũng liệt kê nguồn phụ về cấu trúc Pop. Do đã sửa cách hiển thị trích dẫn, chuyển bộ này thành hồi quy và chỉ giữ nguồn cần cho chỉ dẫn. Thêm adapter nhập cục bộ PDF có quyền, RSS và JSON. 22/22 test lõi đạt. Khóa 60 câu mới trong coach_holdout.json SHA256 Windows 425214af824fced32bce3925e7cbf0b01e7333d0ca54388504f0db7b7d77a5ff. Câu mới vẫn dùng chung lĩnh vực và nguồn, chưa có chuyên gia độc lập. Chạy python -m tools.coach_eval --split holdout và thêm --local để so sánh.

### 3.0 PC · P6 · kiểm tra lại từ chối
Lượt holdout đầu Hit@3 39/40, ngoài phạm vi 8/10 do khớp một từ phổ thông. Chuyển thành hồi quy. Không mở rộng alias theo test. Giảm trọng số từ chung bằng bộ lọc từ dừng, ưu tiên cụm kỹ thuật trong trường chủ đề và đúng DAW, kiểm lại validation 40/40 và legacy 24/24. Khóa bộ blind bổ sung 40 câu cho 40 mục khác nhau + 20 câu âm tính, SHA256 Windows cb425ee956ecda2a989750d57299fb64ab175663a0bc26a67b7947f36dc42800. Lệnh tiếp theo tools.coach_eval --split blind --local. Có trùng kỹ năng giữa các tập, không coi là kiểm chứng ngoài dự án.

### 3.0 PC · P6–P7 · đánh giá cuối và chạy ứng dụng
Nhánh feature/daw-learning-3-coach-pc từ 3c366a8. Kho a625dd38f271, 56 mục / 54 URL. .local-grading/coach-3/blind-model.json và blind-offline.json có 39/40 đúng nguồn đầu, 40/40 top3, 10/10 ngoài và 10/10 từ chối an toàn. Câu 2 ưu tiên Fruity Balance thay vì mục Automation Clip. CPU qwen2.5:0.5b thực 40 lượt. Xem docs/COACH-3.md, có cả lệnh rollback và giới hạn. Đã chạy start-v2.cmd với DAW_LIBRARY riêng, đường dẫn lưu ở preview-path.txt, /studio/analyze trên 8765 khớp JS B3VcSK9y CSS CSsALRtW, có API, Edge trả đúng fl-midi khi chặn mạng ngoài (live.png). 13 Vitest, build, lint, typecheck và 54/54 PC đạt (final.log, matrix.png, coach.png). Có lỗi đóng socket 10054 ở server tạm. Python all.pylog 848 đạt 2 cảnh báo. Thêm kiểm tra index tăng dần và khôi phục sau lỗi, chạy nhóm 24 đạt, chờ finish.pylog toàn bộ. Hoãn mobile. Chưa thẩm âm và chưa có đối chứng người học hay producer.

### 3.0 PC · P7 · kết quả cuối 20/12/2026
Mốc kỹ thuật 27ef9ea. Python finish.pylog 849/849, hai cảnh báo thư viện. Sau đợt Edge 54/54, chạy riêng mix-coach và session-pc với DAW_KB mới, cold.log 5/5. Kiểm tra xóa fl-midi trong clean-test rồi rollback vẫn giữ cấm. collect --resume tiếp tục đúng 31 URL, không thêm bản trùng. Kết quả từng ca trong docs/coach-3-evidence.json và lệnh trong docs/COACH-3.md. Mở http://127.0.0.1:8765/studio/analyze. Chưa push. Giữ bốn prompt chưa theo dõi.
Tiếp nhận tiếp theo ưu tiên kiểm tra quyền từng nguồn, tìm ví dụ có credit và locator cho các thể loại còn thiếu, kiểm tra người nghe mù trên bản thu được cấp phép. Khi đổi cách xếp hạng, giữ blind như hồi quy và chuẩn bị tập độc lập khác. Kiểm tra .venv/Scripts/python -m tools.coach_kb query "Đầu đoạn breakdown muốn volume nhỏ dần bằng automation clip" để tái hiện ca 2. Chưa có embedding hay kiểm thử máy mới hoàn toàn. Không bật mobile.
