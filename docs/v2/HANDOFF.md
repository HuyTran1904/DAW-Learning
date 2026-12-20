# DAW Learning 3.0 trên PC

Đọc mục P7 ở cuối, [hướng dẫn 3.0](../COACH-3.md) và [kết quả kiểm thử](../coach-3-evidence.json) trước khi tiếp tục. Các mốc và PID trong lịch sử dưới đây chỉ để đối chiếu.

# DAW Learning 2.2 trên PC · 19/12/2026

Cập nhật giai đoạn 3–5 từ 5ce38bd. Đã tải lại preview cổng 8765 và xác nhận HTTP 200 ở /today cùng hai trường rewards.eq_correct và rewards.eq_total tại /api/v1/home. Chỉ đọc thêm kết quả EQ có sẵn, không đổi schema SQLite. Để quay lại bản ngay trước đợt sửa Loop dùng mốc 5ce38bd trong thư mục riêng và bản sao thư viện như hướng dẫn dưới. Chạy npm.cmd --prefix frontend run test:e2e:pc -- --workers=3. 47 ca PC đạt, xem mục cuối ACCEPTANCE.md để chạy lại kiểm tra đồng thời và xem ảnh. Chưa thẩm âm thủ công. Hoãn mobile.

Nhánh feature/daw-learning-2-frontend. Mốc trước nâng cấp f33743a, sửa nghiệp vụ 2.1.1 tại fa147f8. Không thay launcher mặc định V1. Giữ ba prompt chưa theo dõi trong docs. Các PID ghi trong lịch sử bên dưới không còn là căn cứ để dừng dịch vụ.

- Mở http://127.0.0.1:8765/today nếu preview đã chạy. Khi chưa chạy, dùng .\start-v2.cmd từ thư mục dự án. Sau khi đổi backend phải chạy lại đúng phiên V2. Nếu tự build, dùng npm.cmd --prefix frontend run build trước khi mở. Phiên local 2.2 trong đợt này đã khởi động lại bằng launcher V2, cổng 8765. Không khởi chạy thêm bản thứ hai trên cùng cổng.
- Sao lưu từ Hồ sơ → Tải bản sao. Khôi phục bằng Kiểm tra bản sao → Xác nhận tạo bản phục hồi riêng. Đóng phiên V2 trước khi chạy .\start-v2.cmd --copy ID với mã hiện trên trang. Mở lại không tham số để về thư viện trước. Thư viện preview mặc định là .local-grading/v2/preview.sqlite3. Không ghi đè tệp gốc.
- Để kiểm tra phiên bản cũ, dùng thư mục Git riêng tại fa147f8 hoặc f33743a, cài theo README, build lại frontend và dùng DAW_LIBRARY trỏ tới một bản sao riêng tương ứng phiên bản. Bản 2.1 đếm cả lịch sử ABX chưa xác minh. Không dùng bản cũ ghi tiếp vào thư viện mới.
- Xem ACCEPTANCE.md phần 2.1.1 và 2.2 để chạy bộ PC. Ảnh .local-grading/pc-2.1.1-2.2/compare-pc.png đối chiếu Hôm nay, clap và nhiệm vụ. Bộ cũ ngoài PC giữ lại, hoãn đến khi có yêu cầu. Chưa nghiệm thu cảm nhận nghe hoặc theo dõi học viên dài hạn.

---

# Bàn giao DAW Learning 2.1 · 19/12/2026

## Giao diện chung · 19/12/2026

Commit 431e4d2 trên feature/daw-learning-2-frontend. Dùng start-v2.cmd rồi mở http://127.0.0.1:8765/today và lần lượt chuyển qua năm tab. Kiểm tra /practice bằng cách đặt điểm đầu ở 0,5 giây rồi tiến nửa giây, so với ảnh .local-grading/glow-seek-1366.png. Lượt kiểm tra và giới hạn được ghi ở đầu ACCEPTANCE.md. Các prompt vẫn nằm ngoài commit. Chưa push hoặc đổi launcher.

---

Nhánh feature/daw-learning-2-frontend. Mốc c78d36e và bd1de1b. Hai prompt 2.0 và 2.1 trong docs do người dùng thêm, chưa theo dõi. Chạy git status -sb và đọc AGENTS.md cùng docs/DAW-Learning-2.1-Design-Prompt.md. Lệnh start-v2.cmd, mở http://127.0.0.1:8765/practice. Phiên thử gần nhất dùng .local-grading/v2/preview.sqlite3, PID 25824 và launcher 14016. Kiểm tra tiến trình thực trước khi thao tác. V1 vẫn mặc định.

Sáu vùng, EQ, âm pad, lượt mù, lịch sử, kiểm tra hai tab, khôi phục và UTC+7 đã có trong mã. Không cấp XP cho ABX. Chi tiết số ca, giới hạn và ảnh trong ACCEPTANCE.md. npm.cmd run build trong frontend trước khi mở lại. Test Edge dùng DB tạm qua api.e2e. Chưa đóng lại ZIP 2.1, gói dist/starter thuộc 2.0.

Đã nhận ảnh gốc và đối chiếu bố cục qua Edge trong đợt chỉnh sau 62b7e22. Xem ảnh daily-1366.png và daily-390.png trong .local-grading. Cần thử zoom gốc 200%, bàn phím ảo và người học thật. Kiểm tra thủ công các trang phụ, nhất là chuyển từ bài khác về bài clap đang dở. Nếu tiếp tục phạm vi V1 xem PARITY.md. Không có thay đổi AI, không push.

# Ghi chép lịch sử 2.0 · 19/12/2026

Nhánh feature/daw-learning-2-frontend. Commit kỹ thuật gần nhất f44469a sau 44f4ea6. Đọc AGENTS.md, docs/DAW-Learning-2.0-Codex.md, TASKS.md, docs/v2/ACCEPTANCE.md và PARITY.md. Kiểm tra git status -sb và git log -5. Khi viết chỉ còn HANDOFF.md và tài liệu gốc docs/DAW-Learning-2.0-Codex.md chưa theo dõi do người dùng thêm. Không stage tài liệu gốc. Không push, không đổi mặc định, không mở DB cá nhân bằng fixture, không thêm AI.

P0 đối chiếu 20 trang, 65 bài, 481 điều khiển, backup và phục hồi sang thư viện mới. P1–P3 có giao diện, API và dữ liệu thật. P4 đạt ca clap. P5–6 có hành trình, XP, chuỗi, 4 thành tích, 3 bài roll, 5 nhiệm vụ, WAV/MIDI và phản hồi. P7 đã có công cụ học, lịch và chỉ tiêu, nhật ký, đề cương, Portfolio, Analyzer, so sánh, ABX, snapshot và /learn/start dùng dữ liệu first_session V1. P8 mới có gói thử. Chưa đạt điều kiện thay V1.

Bản React tại http://127.0.0.1:8765/today dùng .local-grading/v2/preview.sqlite3. Khởi động bằng start-v2.cmd nếu chưa chạy. Lần mở này Uvicorn PID 25644, launcher 30480, kiểm tra lại trước khi thao tác, không dừng theo PID cũ. V1 dùng start.cmd và practice.sqlite3 cạnh app.py. E2E cấp DB tạm qua api.e2e, cổng động. Không sửa dữ liệu hoặc tắt phiên người dùng đang thao tác.

Tích hợp d99c215 có 815 pytest đạt trên git archive, 2 launcher chạy riêng, 2 Vitest, 31 Edge và V1 --full đạt. Gói 44f4ea6 đạt 22 pytest và 31 Edge. Sau P7g đã chạy 16 pytest liên quan, lint, build và 2 Vitest, 33/33 Edge, 23 pytest và 2 Edge buổi đầu trên bản cài mới. Xem .local-grading/starter-full.log, install-starter-v2.log và kit-starter-v2.log cùng ACCEPTANCE.md. Lỗi hai ca hành trình do liên kết mới dùng chung lớp với bài học đã sửa. Đôi khi có WinError 10054 lúc trình duyệt đóng kết nối. Máy thiếu Tcl/Tk, hai tiện ích V1 có --console. Dùng .NET hoặc Expand-Archive để giải nén đường dẫn Unicode. Bản có buổi đầu ở dist/starter/DAW-Learning-2-preview-win64.zip. Gói ở dist cấp trên cũ hơn một mốc.

Tiếp theo P7, ưu tiên đọc coach/assessments.py và giao diện V1 Duyệt nhận xét, đối chiếu lưu, mở và xuất ca, kiểm thử với SQLite tạm và không suy diễn thành thạo từ một lần nộp. Tiếp tục phần tài nguyên và minh chứng, gia sư hiện có, phân tích và cấu hình theo PARITY.md. Chạy .venv/Scripts/python -m api.contracts khi đổi schema, trong frontend chạy npm.cmd run build và npm.cmd run test:e2e. Sau khi hoàn thành bảng đối chiếu cần thử thiết bị MIDI, zoom gốc, máy ngắt mạng, cài mới và quay lui, kiểm tra luồng trên dữ liệu đã sao lưu. Chưa thử với người học, không báo đã nghe hoặc CI từ xa.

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
