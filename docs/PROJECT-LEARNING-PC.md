# Học qua dự án trên Windows

Đây là bản thử cho máy cá nhân, chưa phát hành. Có thể học khi tắt AI. Để thử trên máy dùng chung, dùng hồ sơ trình duyệt riêng và tên sổ không định danh. Tên hồ sơ không phải mật khẩu.

## Chạy từ mã nguồn

Dùng Python 3.11, Node 22 và npm theo [hướng dẫn môi trường](v15/SETUP-WINDOWS.md). Khi đã có .venv và gói frontend, chạy trong PowerShell tại thư mục chứa start-v2.cmd.

```powershell
npm.cmd --prefix frontend run build
.\start-v2.cmd
```

Nếu chưa có gói frontend, dùng `npm.cmd --prefix frontend ci` trước khi build. Không cần nhập API key. Vào [Hôm nay](http://127.0.0.1:8765/today). Nếu cổng 8765 bận, kiểm tra phiên cũ trước, lưu các nháp đang mở, rồi dừng đúng cửa sổ máy chủ bằng Ctrl+C. Đừng chạy hai máy chủ trên cùng thư viện.

Muốn thử riêng mà không ghi vào sổ thật, mở cửa sổ PowerShell khác tại gốc dự án sau khi build. Lệnh sau chạy cổng 4173 với SQLite tạm, sẽ mất khi dừng. Dùng cửa sổ trình duyệt riêng và truy cập [bản thử](http://127.0.0.1:4173/today).

```powershell
Remove-Item Env:GEMINI_API_KEY,Env:GOOGLE_API_KEY -ErrorAction SilentlyContinue
$env:DAW_KB = Join-Path $env:TEMP ("daw-kb-" + [guid]::NewGuid())
.\.venv\Scripts\python.exe -m api.preview --test
```

## Ba hành trình để nghiệm thu

1. **Chưa dùng DAW.** Chọn **Thử làm nhạc ngay**. Hạ âm lượng, phát A, đếm bốn phách mỗi ô, bỏ tiếng vỗ cuối trong B rồi nghe lại. Dừng, đặt lại B và ẩn gợi ý, tự tạo biến thể riêng. Nhập mã hồ sơ và tên dự án, mở hoặc tạo, lưu phiên bản. Tải lại và kiểm bốn phách của B. Thử điều khiển bằng Tab, Enter, Space. Nghe lại bằng loa thật và xác nhận dừng khi rời trang. Luyện trong trình duyệt chưa chứng minh kỹ năng FL Studio.
2. **Có vòng lặp.** Chọn **Vòng lặp** ở Hôm nay và kiểm tra Học tập cũng dẫn tới P06.01. Mở **Demo 60–90 giây**, nhập đúng hai tên để dùng lại sổ hoặc chọn tên mới. Nếu đã có sổ, kiểm hai tên rồi chọn liên kết. Dùng từng bước để mở bài liên quan và quay lại dự án. Trước khi rời bước, lưu cả nháp. Ghi sơ đồ, tương phản, kết, bản A và mốc, nguồn góp ý, giả thuyết, thay đổi B và lý do giữ A hoặc B. Có thể so bản sửa bố cục khác độ dài. Nạp lại WAV sau khi tải trang để nghe lại. Số đo không thay việc nghe. Các bài yêu cầu cùng vùng giữ điều kiện riêng.
3. **Đã có bài.** Từ Hôm nay hoặc Portfolio vào **Phối cho ca sĩ · Mô phỏng**. Thử dùng bè thay thế và kiểm cảnh báo chưa đánh giá được lời. Điền yêu cầu, tự báo giá và xem trước. So A/B cùng mốc, lưu hướng đầu, kiểm yêu cầu sửa mới xuất hiện. Ghi quyết định rồi lưu bản C. Bỏ bản không giọng hoặc nhóm âm thanh đã hẹn để kiểm cảnh báo. Ghi kết quả mở từng bản. Xuất hai phiếu trống cho hai người nghe riêng và nhập nhận xét đúng số bản. Xem trước và xuất Portfolio Markdown sau khi lưu. Tệp xuất chỉ dùng lựa chọn cố định và mốc phút giây, không kèm tên hay ghi chú riêng. Không tự gửi tệp hoặc ghi tiền.

Mục **Portfolio** có hai sổ mốc thực tế tách biệt cho hợp tác miễn phí và việc trả phí. Chỉ điền những ngày đã xảy ra. Dữ liệu do người học khai, không có xác minh khách hàng. Phiếu nghe, nhật ký, đỉnh tín hiệu, bài nộp và lịch sử lưu đều không tự cấp thành thạo.

## Lưu và khôi phục

- Ghi lại mã hồ sơ, tên dự án và loại sổ. Bản mới lưu nối tiếp trong bảng project_v16 của tệp .songs.sqlite3 cạnh thư viện, không thay lịch sử tự học. Tên được chuẩn hóa chữ thường. Trình duyệt có thể nhớ sổ vừa mở. Không lưu âm thanh gốc trong sổ dự án.
- Nếu đã có hồ sơ ở Portfolio, mở sổ, bấm **Chọn hồ sơ từ Portfolio**, chọn đúng tên, **Xác nhận liên kết** và lưu phiên bản. Liên kết chỉ ghi tên tham chiếu trong sổ đang mở. Hai hồ sơ cùng tên dự án không tự nối. Có thể gỡ trong bản nháp và lưu thành bản mới.
- Nếu hai tab cùng sửa, giữ tab chưa lưu để đối chiếu. Đọc bản mới trong tab khác. Có thể lưu ý tưởng dưới tên khác. Với phiếu đã gắn số bản, giữ đúng sổ gốc. Chỉ bỏ thay đổi khi đã chép lại ghi chú cần giữ. Nếu chưa nhận được xác nhận, thử lưu lại khi kết nối đã phục hồi.
- Trong **Hồ sơ → Sao lưu thư viện và sổ học**, chọn **Tải bản sao**. Giữ ZIP riêng tư ngoài thư mục dự án. Giữ FLP, mẫu, WAV, MIDI và dữ liệu chỉ có trong trình duyệt riêng. ZIP có ghi chú và không mã hóa. Hãy dùng bản hiện tại để đọc ZIP có bảng dự án mới.
- Tại **Khôi phục sang thư viện mới**, chọn ZIP của chính mình, đối chiếu số lượt tự học, phiên bản sáng tác và phiên bản dự án. Xác nhận tạo bản riêng, dừng máy chủ bằng Ctrl+C rồi chạy `.\start-v2.cmd --copy MÃ` bằng mã ứng dụng đưa ra. Dùng đúng thư mục thư viện khi khôi phục. Mở sổ và so một nháp cùng bản trước nó. Dừng bản sao rồi chạy `.\start-v2.cmd` để về thư viện ban đầu. SQLite đơn cũ không bao gồm sổ phụ.

## Kiểm tra mã

Chạy trong PowerShell từ gốc với thư viện thử riêng. Playwright dùng Edge headless, tắt GPU và tạo thư viện riêng từng ca. Tránh chạy Vitest từ gốc vì có thể quét bản sao cũ.

```powershell
Remove-Item Env:GEMINI_API_KEY,Env:GOOGLE_API_KEY -ErrorAction SilentlyContinue
$env:DAW_RUN = Join-Path $env:TEMP ("daw-pc-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "test.sqlite3"
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:PC_STAGE = $env:DAW_RUN
.\.venv\Scripts\python.exe -m pytest -q tests/test_projects16.py tests/test_backup10.py tests/test_classroom.py tests/test_selfstudy.py tests/test_song38.py tests/test_self_catalog.py tests/test_depth91.py
Push-Location frontend
npm.cmd run lint
npm.cmd run test:unit -- --maxWorkers=2
npm.cmd run build
npm.cmd run test:e2e:pc -- project16.spec home10.spec home-resume10.spec song38.spec self-links.spec selfstudy.spec independent.spec projects.spec zoom-pc.spec session-pc.spec --workers=2
Pop-Location
```

## Phạm vi tự động hóa

| Ca | Nơi kiểm | Điều cần đối chiếu |
|---|---|---|
| T01 | work16.test, project16.spec | PCM trùng đến phách đổi, bật dừng, khôi phục biến thể |
| T02, T07, T08 | StudyHome.test, project16.spec, self-links.spec | Chọn điểm bắt đầu, bài nền, tổng giờ và bỏ lọc |
| T03, T09 | studyReview.test, StudyHome.test, project16.spec | Nháp, hẹn ôn, mốc trước và sau 48 giờ, 7 ngày, lưu lại ghi chú |
| T04 | project16.spec, session-pc.spec | Clap và ba lượt EQ chỉ tính khởi động |
| T05, T06 | StudyHome.test, project16.spec, song38.spec, test_song38 | Trạng thái chặng, đổi đích, lý do bỏ qua |
| T10, T11, T13 | project16.spec, work16.test, test_projects16 | Bản đầu, C, thiếu tệp, hai phiếu, nội dung tải xuống và tách loại việc |
| T12, T14 | test_projects16, test_backup10, project16.spec | Cùng tên khác hồ sơ, hai tab, phục hồi và ghi nối tiếp |
| T15 | project16.spec, home-resume10.spec, zoom-pc.spec | Ngắt yêu cầu và mô phỏng lỗi thiết bị, bàn phím, dừng, bố cục |

Không suy ra chất lượng đào tạo từ kiểm thử phần mềm. Dùng [phiếu thử nghiệm](PROJECT-TRIAL-PC.md) để thu bằng chứng khi có sự đồng ý.

## Kết quả kiểm tra ngày 30/12/2026

Nhánh làm việc `feature/project-learning-pc` bắt đầu từ `fix/daw-learning-15-0-1-coach-pc`, commit `17b1c77fc4d7bc050d32aefefcca3498bc241130`. Chưa phát hành. Dùng Windows, Python 3.11.9, Node 22.22, npm 10.9.4 và Edge headless. Không đổi tệp giáo trình. Kiểm kê được 350 bài, 35 học phần, 6 cấp và 65 kỹ năng.

| Trạng thái | Phạm vi | Bằng chứng |
|---|---|---|
| PASS | Python toàn dự án | 6.072 ca trong 15 phút 33 giây. Lượt này khởi chạy trước bốn ca kiểm tra sao lưu bổ sung. Hai cảnh báo API thư viện cũ ở Starlette/AnyIO và Streamlit/Altair |
| PASS | Python sau sửa cuối | 455 ca trong 13 tệp có liên quan, kể cả 4 ca bổ sung và hợp đồng API |
| PASS | React và TypeScript | Lint, tsc, build, Vitest 267/267 trong 31 tệp |
| PASS | Edge mở rộng | 31/31 trên 10 tệp, gồm mở 350 bài bằng bàn phím, các đường dẫn cũ, 1366×768 và 1920×1080, 100%, 125%, 150%, 200% |
| PASS | Edge sau sửa sao lưu | 12/12 trong project16.spec.ts, gồm 2 ca bổ sung chọn demo từ bảng câu hỏi và khôi phục ZIP qua Hồ sơ. Các lượt có ca trùng nhau |
| PASS | Tương thích | Tạo ZIP bằng mã sao lưu từ commit gốc trong thư viện tạm. Khôi phục, liên kết demo, xuất lại, khôi phục lần hai. Giữ đúng nháp và bản sáng tác. Máy chủ api.preview mở được 6 trang và đọc lại bản đã lưu |
| MOCK | Nhánh lỗi | Chủ động ngắt một yêu cầu và mô phỏng trình duyệt không tạo được AudioContext. Đồng hồ giả cho lịch ôn. WAV kiểm thử do bộ sinh PCM cục bộ tạo |
| FAIL | Lỗi phần mềm còn tái hiện trong nhóm đã kiểm | Không còn ca trượt đã biết. Lỗi sao lưu khi chưa mở trang chủ và lỗi dữ liệu dự án hỏng đã có kiểm tra hồi quy |
| NOT RUN | Nghiệm thu người thật | Chưa thử với 15 người, chưa mở dự án trong FL Studio để nghe trên thiết bị vật lý, chưa xác minh bàn giao hay thu nhập thực tế. Không chạy Gemini thật hoặc quy trình phát hành |

Tệp quan trọng gồm `frontend/src/studyDecision.ts` cho lựa chọn bài, `songCourse.ts` cho quy tắc chặng, `Project16.tsx`, `Trial16.tsx` và `Brief16.tsx` cho dự án. `api/projects16.py` ghi phiên bản, `api/backups.py` kiểm tra và phục hồi. Các ca mới nằm ở `tests/test_projects16.py`, `frontend/src/work16.test.ts`, `frontend/src/StudyHome.test.ts` và `frontend/e2e/project16.spec.ts`. Ảnh và log máy thử lưu cục bộ trong `.local-grading/pc16`, tách khỏi Git.
