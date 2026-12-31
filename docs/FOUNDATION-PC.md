# DAW Learning PC · Nền tảng v18.1–19.4

Nhánh làm việc `feature/project-learning-pc` tại nền `3dfc5a5049f4aa86e4324fdbfd5a5c22b2a30882`. Các thay đổi Learn Studio có sẵn trong thư mục làm việc được giữ lại. Không nâng cấp AI, không cần API key. Không có thay đổi schema ở thư viện chính.

## Dùng trên Windows

Từ PowerShell ở thư mục dự án đã cài môi trường Python 3.11, Node và các gói V2, chạy `.\start-v2.cmd`. Nếu đang chạy bản cũ, lưu dự án trước khi khởi động lại. Để kiểm tra với thư viện trắng, mở một cửa sổ PowerShell và một hồ sơ trình duyệt thử riêng. Dùng các lệnh sau trong cửa sổ thử.

```powershell
$env:DAW_LIBRARY = Join-Path $PWD ".local-grading\foundation-pilot.sqlite3"
$env:GEMINI_API_KEY = $null
$env:GOOGLE_API_KEY = $null
$env:DAW_GEMINI = "0"
$env:DAW_OLLAMA = "0"
Set-Location frontend
npm.cmd run build
Set-Location ..
.\start-v2.cmd
```

Trong ứng dụng, mở **Học tập → Bổ trợ → Nền tảng**. Menu này cũng có lối vào thẳng Tự luyện và Bản 16 ô.

| Mục tiêu | Đường vào |
|---|---|
| Nghe rồi tự sửa một tiếng | [Hôm nay](http://127.0.0.1:8765/today) → Bạn đang có gì → Chưa cài → [Bốn ô nhịp](http://127.0.0.1:8765/learn/try) |
| Dùng FL Studio | [Buổi đầu](http://127.0.0.1:8765/learn/foundation) · dùng trình duyệt quay lại sau khi mở chẩn đoán |
| Học qua nghe | [Nghe thử](http://127.0.0.1:8765/learn/foundation/sound) hoặc các liên kết từ Z02.03, F01.03, F02.04, F02.07, F03.06, F05.08 |
| Chọn hợp âm | [F03.02](http://127.0.0.1:8765/learn/self/F03.02) → [Chọn hợp âm trong giọng](http://127.0.0.1:8765/learn/foundation/degree) → [Tự dựng bậc ii](http://127.0.0.1:8765/learn/foundation/practice?skill=chord) |
| Ôn | [Tự luyện](http://127.0.0.1:8765/learn/foundation/practice) → Lịch theo kỹ năng |
| Làm bài cuối | [Bản 16 ô](http://127.0.0.1:8765/learn/foundation/piece) → Lưới → Lưu nháp → Sửa và xuất → Nộp → Bằng chứng |

Hạ âm lượng trước khi nghe. Không có MIDI cũng có thể dùng Tab, Enter và Space. Trong Tự luyện, phím 1 và 2 chọn âm mẫu hoặc bản so. Esc dừng. Phím Space thực hiện nút đang có focus, ngoài nút dùng để phát hoặc dừng. Lịch dự án và sổ tự học cũ vẫn tách biệt.

### Làm bài đầu và bài cuối

- Nghe A, tắt một lớp rồi phát lại. Bỏ tiếng vỗ cuối ở ô 4, nghe B. Có thể hoàn tác và nghe chậm. Chọn bản giữ, mở sổ và lưu. Khi đổi tên sổ, kiểm tra tên trước khi lưu.
- Tự luyện và Bản 16 ô dùng sổ đã chọn ở mục **Sổ**. Nếu chưa chọn, ứng dụng dùng sổ dự án gần đây, sổ tự học hoặc **Cá nhân / Bản đầu**. Chọn đúng hồ sơ khi dùng máy chung. Tên chỉ phân tách dữ liệu trong ứng dụng, không phải cơ chế xác thực.
- Với bài cuối, nhập 4 ô kick/clap cùng tên sổ hoặc tự viết. Mỗi ô có bốn phách, trống, bass, một hợp âm theo bậc và giai điệu. Có thể nhân từ bốn lên tám rồi mười sáu nếu vùng đích còn trống. Có thể cố ý để nghỉ. Kiểm riêng từng lớp và tạo dấu hiệu đổi phần sau ô 8.
- Lưu A trước khi sửa, chọn vị trí và ghi lý do. Nghe trọn A và B để mở tự kiểm A/B. A tham chiếu bản nộp gần nhất hoặc nháp gần nhất nếu chưa nộp. Chọn lại WAV vừa xuất để đối chiếu byte và đo tại máy. Mở tệp bằng trình phát ngoài rồi tự xác nhận nghe lại. Sau sửa lưới, đo lại tệp mới. Nếu nộp khi thiếu bằng chứng, xem bài bù ở cột phải. Có thể nghe lại từng phiên bản.
- Mức hỗ trợ và thao tác FL là tự khai. Lưới phản ánh lệnh phát, WAV phản ánh tín hiệu giải mã. Trường hợp WAV đã được xử lý lại hoặc xuất từ DAW sẽ không được ghi khớp byte. Chưa thể kết luận từ WAV stereo về số lớp, tên hợp âm hay thẩm mỹ.

## Những phần đã thay đổi

- **18.1** · [CSV từng bài](audit/LESSON_AUDIT.csv) và [bản đồ kỹ năng](audit/FOUNDATION_MAP.md). Bộ kiểm tra rà mã, số mục theo học phần, liên kết kỹ năng, điều kiện, nguồn chi tiết và đường đọc/ghi. Điều kiện thao tác có kiểm chu trình riêng. Việc có đủ schema hay có lối ghi không chứng minh một bài dạy tốt. Cột UI chỉ đánh dấu phạm vi từng được kiểm bằng Edge cho đúng danh sách mã, mục tiêu và mốc nghe. Dấu vân tay thay đổi sẽ đưa cột này về chưa kiểm chứng.
- **18.2** · `TodayHeroCard.tsx`, `Trial16.tsx`, `Foundation.tsx`. Lối đi theo kinh nghiệm, thao tác nghe chậm và tách lớp, lưu lựa chọn vào sổ dự án hiện có. Thử sức bằng hai câu hỏi chỉ dùng để gợi ý.
- **18.3** · `api/foundation.py`, `FoundationSound.tsx` và tám tệp trong `coach/depth91`. Nghe thay đổi từng yếu tố, nhóm nhịp, quãng, tâm giọng, câu đáp, cân lớp và dựng hợp âm. F02.04 nối chính tả nốt với quãng bốn và năm. F02.06 bổ sung thứ tự nhiên trước khi đổi âm chủ. F03.02 vẫn dạy thế đảo. Trong F03.06 hai vế có chung một nền. F05.08 cho nghe đàn riêng, thêm trống rồi tăng lực đàn khi giữ nguyên trống.
- **19.0–19.1** · `api/foundation_drills.py`, `FoundationPractice.tsx`. Đề 0 có hướng dẫn, đề mới thay dữ kiện. Vị trí clap dựa trên lựa chọn thực. Chấm trường độ trên lưới, không chấm độ trễ tay trên thiết bị chưa hiệu chỉnh. Lỗi đầu tiên của âm giai được tính theo từng bước. Đảo bè và nốt lặp được chấp nhận khi phù hợp đề. Lượt tìm lỗi yêu cầu nghe cả trước và sau sửa.
- **19.2** · `api/foundation_journal.py`. Mỗi lượt ghi thao tác, thời điểm, hồ sơ, dự án, bài, kỹ năng, phiên bản, seed, lần thử, mức gợi ý và lỗi. Lịch dùng đồng hồ máy chủ và cấu hình Policy. Hai đề khác nhau tự làm đúng mới hẹn sau 48 giờ. Lần ôn đạt hẹn sau 7 ngày. Có thể hoãn 24 giờ. Khi sai, sửa đề rồi làm đề mới. Lượt nghe chưa kiểm, đề mẫu, đề đã mở gợi ý và lần sửa không cấp bằng chứng độc lập. Nhật ký giao diện hiện tối đa mười sự kiện gần nhất mỗi kỹ năng, SQLite giữ lịch sử. Không tự chuyển bài cũ sang đã thành thạo.
- **19.3** · `api/foundation_piece.py`, `FoundationPiece.tsx`, `foundationScore.ts`. Trình dựng giới hạn 4/4, 16 ô, bốn phách mỗi ô, năm âm chủ và hai loại âm giai. Dùng bộ phát sẵn có và xuất WAV mono PCM 24 bit, 44,1 kHz. Nộp, sửa, xem bằng chứng và quay lại bài ưu tiên. Đây là công cụ thực hành rút gọn.
- **19.4** · [Phiếu thử với 5 người](FOUNDATION-PILOT.md), kiểm thử và đối chiếu dữ liệu cũ. Không có kết quả người học trong báo cáo phần mềm.

## Dữ liệu và sao lưu

Dùng Hồ sơ để xuất bản sao đầy đủ trước khi chuyển máy. `foundation_log` và `foundation_piece` chỉ được tạo lúc ghi đầu tiên trong tệp sổ .songs.sqlite3. Không biến đổi hàng v18. Khi khôi phục ZIP cũ, số liệu đối chiếu chỉ lấy những bảng có trong bản sao. Khôi phục tạo bản riêng, kiểm sổ và các đường dẫn cũ ở bản đó trước khi dùng. Bản v18 có thể từ chối ZIP mới chứa bảng bổ sung, vì vậy cần giữ bản sao trước nâng cấp. WAV gốc và FLP do học viên giữ riêng. Tên sổ gần nhất trên trình duyệt không đi theo ZIP.

## Kiểm thử lại trên PC

Dùng thư viện thử. Các bài E2E tự chạy FastAPI và SQLite riêng với Edge headless tắt GPU. Không chạy build khác trong lúc Edge đọc dist.

```powershell
$p = (Resolve-Path .venv\Scripts\python.exe).Path
& $p -m tools.audit_foundation
& $p -m pytest -q --tb=short tests/test_foundation_audit.py tests/test_foundation_drills.py tests/test_foundation_journal.py tests/test_foundation_piece.py tests/test_selfstudy.py tests/test_depth91.py tests/test_study_catalog35.py tests/test_projects16.py tests/test_project_coach.py tests/test_project_handoff.py tests/test_backup10.py tests/test_song38.py
Set-Location frontend
npm.cmd run lint
npm.cmd run test:unit -- --maxWorkers=2
npm.cmd run build
node .\node_modules\@playwright\test\cli.js test foundation.spec home10.spec home-resume10.spec project16.spec project17.spec selfstudy.spec journey.spec --grep '@pc' --workers=2
Set-Location ..
git -c core.safecrlf=false diff --check
```

Giữ dấu nháy quanh `'@pc'` trong PowerShell. Lúc gọi thiếu dấu nháy, Playwright báo không tìm thấy bài kiểm thử. Lần gọi đó không được tính.

## Các vấn đề đã sửa khi kiểm thử

| Phạm vi | Quan sát | Cách xử lý |
|---|---|---|
| Nền ban đầu | 414 kiểm thử Python đã qua. Vitest qua 277/278, kiểm thử Learn Studio còn phần tử DOM từ ca trước | Dọn DOM sau mỗi ca rồi chạy lại |
| Buổi đầu | Nút lưu trùng tên, thiếu lối tiếp tục từ bản đồ học, đôi khi ưu tiên dự án bốn ô cũ | Tách nhãn, nối lại menu Bổ trợ, xét thời điểm lưu mới nhất |
| Điều hướng | Đã tái hiện chuyển nhầm sổ khi đi từ F03.02 tới Tự luyện rồi quay lại | Truyền sổ đang mở qua trạng thái điều hướng, kiểm bằng hai sổ khác nhau |
| Âm thanh | Kiểu dữ liệu cho phép thiếu BPM. Có nơi dùng mốc 100 BPM dù dự án đổi tốc độ | Dùng thông số bài, kiểm hai lượt 16 ô ở 160 BPM, mỗi lượt 24 giây |
| Ôn tập | Hai mã 1 và 7 đều hỏi quãng ba trưởng từ Rê. Sau vòng 16 câu nghe, mã 16 lặp đề mẫu | Nhận diện theo nốt gốc và khoảng cách có hướng. Bỏ qua đề đã làm, đã trợ giúp và mẫu khi chọn đề ôn. Khi hết bộ, lượt lặp chỉ để luyện, không tự cấp thêm bằng chứng |

Các tập kiểm thử giữa chặng có phần trùng nhau. Không cộng dồn số ca.

## Kết quả trên Windows

| Trạng thái | Bằng chứng và giới hạn |
|---|---|
| PASS | Kiểm kê 350 bài, 35 học phần, 6 cấp và 65 liên kết kỹ năng. Đọc và đối chiếu các phần học chính của 70 bài theo bản đồ. 280 bài sau chỉ kiểm cấu trúc, liên kết và hồi quy giao diện. |
| PASS | 454/454 pytest liên quan sau thay đổi cuối, gồm cả ca cố ý làm sai liên kết trên bản sao trong bộ nhớ. Một cảnh báo DeprecationWarning từ Starlette TestClient về AnyIO. |
| PASS | Lint, Vitest 281/281 trong 36 tệp, kiểm kiểu, build, đối chiếu `api.contracts.models()` với `frontend/src/models.ts` và `git diff --check`. |
| PASS | Edge headless 51/51 trong 4,5 phút trên bản dựng PC. Có thao tác bàn phím mở đủ 350 bài, kiểm tiêu đề, mốc nghe và trả focus. Đã xem ảnh 1280×720 và 1440×900. Sau sửa quy tắc chọn đề đã chạy lại 7/7 ca liên quan. Sau bổ sung bài nghe và nhạc lý đã chạy lại 2/2 ca liên quan. |
| PASS | Hành trình mới chạy với FastAPI, Web Audio và SQLite thử. Ca buổi đầu chặn truy cập ngoài máy trong trình duyệt, theo dõi yêu cầu AI. Bản 16 ô được xuất, đọc lại, đo và đối chiếu với lưới. Đã kiểm bản sao v18 trên hồ sơ thử, tách sổ và khôi phục lại. |
| FAIL | Không còn ca trượt trong các nhóm đã chạy lại. Chưa chạy toàn bộ kho kiểm thử của mọi phiên bản. |
| MOCK | Đồng hồ 48 giờ và 7 ngày, lỗi thiết bị phát và một nhánh hồi quy giáo viên giả lập của dự án cũ. Không gọi Gemini. |
| NOT RUN | Thao tác trực tiếp trong FL Studio, loa hoặc tai nghe vật lý và [thử với năm học viên](FOUNDATION-PILOT.md). Chưa có bằng chứng về khả năng tự học dài hạn. |

Nhật ký cục bộ ở `.local-grading/foundation/` gồm `pyconfirmed.log`, `verifiedunit.log`, `pc.log`, `journal-edge.log`, `topics.log` và `gallery.html`. Các tệp này chỉ có trên máy đã chạy. Muốn thử người học, mở phiếu thử, chuẩn bị hồ sơ riêng rồi quan sát buổi đầu trước khi hẹn hai lượt ôn thật.
