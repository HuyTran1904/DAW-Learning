# Thực hành FL Studio trên Windows · v21.15–v21.19

Nhánh feature/project-learning-pc ở 10d25f6 trùng origin. Đã lấy 32 tệp nghiệp vụ, tài liệu và kiểm thử v21.14 từ git archive của 3ce505a đang có trên máy. Giữ 12 tệp thay đổi UI ở nhánh riêng. Không merge. Thư viện tạm và log dưới .local-grading/dawPractice. FL64.exe 26.2.1.5875 có trên máy. Không chạy hoặc điều khiển ngầm.

## v21.15 · Xuất vùng
Từ Bản 16 ô hoặc Sản xuất → Thực hành trong FL Studio. api/midi.py, dawExchange.ts, DawPractice.tsx. pytest tests/test_daw_practice.py 5 đạt, Vitest dawExchange 1 đạt, build và Playwright daw-practice 1 đạt sau sửa danh sách tên ZIP để nhận .mid. Đối chiếu hướng dẫn [nhập Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_midi.htm) và [xuất](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm). Chưa chạy FL tương tác.

## v21.16 · Trả bản
DawReturn, dawCompare. Vitest src/daw 7 đạt, build và Playwright daw-practice 2 đạt. Dùng phách quy đổi từ PPQ, nghe theo tempo từng tệp và ghép thủ công. MIDI/WAV ở IndexedDB của đúng origin, siêu dữ liệu nằm trong sổ SQLite. Nghe bằng tiếng cục bộ, kiểm lại nốt chồng và ghép suy đoán. Chỉnh kích thước checkbox sau xem ảnh.

## v21.17 · Sáu buổi
DawLessons, SessionFocus, nối lựa chọn thời lượng và mở lại theo ID lần xuất. Build, 8 Vitest src/daw, 3 Playwright daw-practice đạt. Kiểm âm thanh khác mẫu gốc khi thay groove, bass, hợp âm và bố cục. Ghi nhận web là tự khai, không xác nhận người làm.

## v21.18 · Nghe mix
DawMix và dawMixing. Bốn biến đổi tín hiệu và một đối chứng, stem do người học chọn, xác nhận căn trước khi ghép. Build, 10 Vitest src/daw và 4 Playwright daw-practice đạt. Tệp khác sample rate cần xuất lại cùng tần số nếu muốn ghép.


## Chạy trên Windows

Sau cài đặt theo README, chạy `cd frontend`, `npm.cmd run build`, `cd ..`, `.\start-v2.cmd`. Dùng cùng địa chỉ 127.0.0.1 và cổng để giữ liên kết IndexedDB. Sao lưu SQLite bảo toàn lịch sử và dấu kiểm tệp. Tự giữ thêm WAV, MIDI và ZIP gốc. Không xóa dữ liệu trang nếu chưa lưu bản sao.

1. Mở Học tập → Nhạc lý từ đầu → Bản 16 ô. Đặt bass ở vùng đang chọn, lưu nháp. Chọn **Thực hành trong FL Studio**. Hoặc từ **Sản xuất** chọn một phiên bản đã lưu.
2. Chọn buổi. Mở **Làm trên web**, dự đoán, nghe và ghi mốc. Khi đã có bản đủ dài, thử ô 7–10 và giữ ô 3–4. Nếu không có nốt, chọn nguồn tại Sản xuất → Dùng WAV riêng rồi lưu. Tọa độ của WAV dựa vào BPM người học nhập.
3. Với luồng DAW, xác nhận quyền sử dụng, xuất gói, giữ A. Hôm nay đưa về lần xuất. Mở đúng lần trong Lịch sử thực hành để nộp B hoặc C. Không đổi vùng của lần xuất nếu đang muốn ghép B. Thay vùng bắt đầu nháp mới. Dữ liệu so chỉ có ý nghĩa khi khớp nguồn, lớp và mốc.
4. Thử **Nghe ẩn tên**, sau đó **ghép stem** trên nguồn riêng. Chỉ đối chiếu đáp án ở tín hiệu có lỗi đã cài. Phản hồi tự nghe không phải số đo. Mở Sản xuất để lưu hai bản cắt video và góp ý rồi quay lại đề nhận việc.
5. Trong **Nhận việc độc lập** lưu đề, chọn bản đầu và hai bản giao. Ghi chú khách đi cùng tệp. Các trường lập kế hoạch ở lại sổ. Khi thiếu nguồn tách lớp, chọn **Cần xin project hoặc stem**, ZIP vẫn là nháp. Kiểm ở **Tiến độ → Sổ thực hành DAW**.

## Phiếu T15 · Chưa quan sát trên FL Studio

Máy có FL64.exe 26.2.1.5875. Phiên thực thi không có công cụ tương tác cửa sổ DAW. Không suy đoán từ phần mềm đã cài hay kết quả Edge.

| Thao tác trên project mới | Mong đợi | Kết quả thực tế |
|---|---|---|
| Giải nén practice.zip. Xem manifest.json, phieu.html, reference.wav, control.wav và practice.mid nếu có nốt | Xác nhận 4/4, tempo và bản A | |
| Đặt tempo, chọn nhạc cụ, nhập track Bass vào Piano roll trống. Kiểm kênh 2 và tắt Realign events khi cần giữ nghỉ đầu | Đặt Pattern tại ô 1. Vùng trích 7–10 ở 96 BPM có ô 9 tại giây 5 | |
| Rút cạnh phải một nốt 1/4 phách. Lưu FLP riêng. Xuất WAV đúng vùng ở Song mode, kiểm lựa chọn đuôi. Nếu cần MIDI hãy xuất trên bản sao theo hướng dẫn Image-Line | Không thay A hoặc đối chứng. WAV mở được ở project sạch | |
| Nhập B tại lần xuất đúng, ghép kênh nếu cần, nghe A/B rồi đối chứng | Nếu chỉ rút một nốt và tái xuất MIDI giữ nguyên các sự kiện khác, chỉ có một thay đổi trường độ. Không suy ra nốt từ WAV | |

Nếu lệch, so nhịp, vị trí Pattern, khoảng im đầu, độ dài đuôi rồi điều chỉnh mốc nghe riêng. Không nộp FLP. Phiếu hai nhóm ở [FOUNDATION-PILOT.md](FOUNDATION-PILOT.md).


## v21.19 · Đề nhận việc và sổ bằng chứng
DawJob, videoDelivery, DawLedger, api/production.py. Đề gốc và biến thể, kế hoạch và thay đổi, trợ giúp theo phần, gói 30/15 giây, bản bỏ dẫn chỉ dựng từ nốt. Gói thiếu stem giữ trạng thái nháp. Tiến độ mở đúng nguồn, gợi ôn của Hôm nay theo chính sách hiện hành. Phiếu người học ở docs/FOUNDATION-PILOT.md. Đã mở ZIP trong thư mục trống và so từng byte, chọn lại bản 2 sau bản 3. Đã phục hồi sổ từ api tại 3ce505a hai lần. Python 174 đạt, Vitest 305 đạt. Đã tái hiện và xử lý hủy tải WAV khi rời trang, trả 499, không ghi bản dở.


## Tái kiểm cục bộ trên Windows

Dùng bản cài PC có Edge và thư viện kiểm thử của dự án. Từ PowerShell ở gốc, mở phiên riêng. E2E tạo thư viện tạm cho từng ca. Lượt khôi phục xuyên phiên bản dùng đường dẫn giải nén của `git archive 3ce505a api` trong DAW_LEGACY_SOURCE. Không đặt biến này trỏ vào thư viện cá nhân.

```powershell
$env:GEMINI_API_KEY=$null
$env:GOOGLE_API_KEY=$null
$env:DAW_GEMINI="0"
$env:DAW_OLLAMA="0"
$env:PYTHONUTF8="1"
$env:DAW_RUN=Join-Path $env:TEMP ([guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_LIBRARY=Join-Path $env:DAW_RUN "test.db"
$env:DAW_KB=Join-Path $env:DAW_RUN "kb"
$env:DAW_LEGACY_SOURCE=Join-Path $env:DAW_RUN "old"
New-Item -ItemType Directory -Path $env:DAW_LEGACY_SOURCE | Out-Null
git archive --format=tar -o "$env:DAW_RUN/old.tar" 3ce505a api
tar -xf "$env:DAW_RUN/old.tar" -C $env:DAW_LEGACY_SOURCE
$p=(Resolve-Path .venv/Scripts/python.exe).Path
& $p -c "from api.contracts import models;from tools.audit_foundation import audit;from pathlib import Path;import os;assert models()==Path('frontend/src/models.ts').read_text('utf8');assert not audit(Path(os.environ['DAW_RUN'])/'audit.md')"
& $p -m pytest -q (Get-ChildItem tests/test_foundation*.py).FullName tests/test_production_learning.py tests/test_backup10.py tests/test_song38.py tests/test_selfstudy.py tests/test_classroom.py tests/test_delivery.py tests/test_evidence17.py tests/test_projects16.py tests/test_project_handoff.py tests/test_starter_project.py tests/test_audio_export35.py tests/test_exports.py tests/test_keyboard_practice.py tests/test_study_navigation35.py tests/test_classroom_starter.py tests/test_study_catalog35.py tests/test_learning_delivery.py tests/test_daw_practice.py
Set-Location frontend
npm.cmd run lint
npm.cmd run test:unit -- --maxWorkers=2
$env:DAW_PC_ISOLATED_BUILD="1"
npm.cmd run build -- --outDir "$env:DAW_RUN/pc-dist"
node node_modules/@playwright/test/cli.js test daw-practice.spec learning-delivery.spec production.spec foundation.spec foundation-path.spec demo10.spec project16.spec project17.spec song38.spec selfstudy.spec home10.spec home-resume10.spec --workers=2 --output="$env:DAW_RUN/results"
```

### Đối chiếu kịch bản

| Mã | Bằng chứng |
|---|---|
| T01 | Sổ trắng, chặn mạng ngoài và AI, thao tác trên web rồi lưu, quay lại từ Hôm nay |
| T02 | Clip ưu tiên lưới, đảo hợp âm, ngoài giọng, lệch tick, nốt chồng, đọc SMF và so bản nguồn |
| T03 | 360/480 và 720/960, đổi thứ tự và tên track |
| T04 | Bốn thay đổi riêng và thêm trường hợp cao độ. Ghép một lần mỗi nốt |
| T05 | 96 BPM, ô 9 ở giây 20 toàn bài và 5 trong vùng. Xuất tempo cố định, đọc tempo thay đổi ở bản trả về |
| T06 | Tệp rỗng, hỏng, thiếu note-off, SMF 2 và không có nốt. Giữ lần xuất |
| T07 | Trùng tên, khác nội dung, trùng mẫu, đổi sổ và mở lại bản đã lưu |
| T08 | Stereo không tạo MIDI. Kiểm khác gốc, trễ, nghe ghép, hoàn tác |
| T09 | Giữ thứ tự khi tải lại cả lượt sau. Lỗi thiết bị không chấm, đối chứng giống nhau |
| T10 | Đoạn ngắn hơn không nhận mốc 22 s, căn WAV thủ công, đọc bản đồ tempo |
| T11 | Chọn lại bản 2, hồ sơ và WAV khớp, thiếu stem vẫn nháp |
| T12 | Đọc lại từ thư mục sạch, so từng byte, phục hồi sổ và chạy migrate lặp lại |
| T13 | Kiểm một giây trước, đúng và sau từng mốc, chất liệu lặp không tạo lịch mới |
| T14 | 1280×720 và 1440×900, bàn phím, chuyển trang, nguồn Web Audio dừng, mở lại tọa độ |
| T15 | Có gói kiểm chuẩn bị bằng Edge. Chưa chạy thao tác thủ công trong FL Studio |



### Tệp kiểm đã xuất

Gói cục bộ `.local-grading/dawPractice/FL-Studio-96-BPM.zip` do Edge xuất từ sổ thử. Đã kiểm CRC, SHA-256 từng mục và đọc WAV với wave, MIDI với mido. Lớp bass kênh 2 có nốt tại tick 0, 3360, 3840, 5760. WAV tham chiếu dài 480.000 khung, đối chứng 240.000 khung, đều stereo 48 kHz 24 bit. Gói thử nằm ngoài thư viện và ngoài Git. Muốn thử luồng nộp lại trong sổ cá nhân, tạo lần xuất ngay từ sổ đó.

### Giới hạn đo

So MIDI 4/4 loại 0/1, tối đa 1 MiB và 4.096 nốt. Không tự suy ra nghĩa của plugin hay automation. MIDI có thể không xác định duy nhất cách ghép khi nhiều nốt cùng kênh và cao độ chồng lên nhau. Dùng thứ tự mở trước, đóng trước và báo khi không biểu diễn lại chính xác được. Ở WAV tổng và bản cắt theo giây, gói luyện chỉ mang audio. Khi cần nốt, dùng bản sản xuất trước khi cắt. Cân RMS chỉ phục vụ nghe. Hai nguồn cùng mức RMS chưa chắc được cảm nhận to bằng nhau.

Chưa quan sát thao tác trong FL Studio, chưa kiểm chất lượng qua tai người học. Lịch ôn dựa trên nguồn đã lưu khác nhau và lời tự nhận xét, không xác nhận được độc lập nếu người học không khai. Kết quả kỹ thuật, cảm nhận và khả năng làm nghề cần xem riêng.


### Kết quả chốt v21.15–v21.19

PASS tự động T01–T14. Kiểm kê 350 bài, 35 học phần, 6 cấp, 65 liên kết kỹ năng. Hợp đồng API đồng bộ, lint và build TypeScript/Vite đạt. Pytest 174/174, Vitest 306/306. Edge headless 92 ca khác nhau đạt qua các lượt, đối chiếu theo tên tệp và tên ca, lấy kết quả cuối. Lượt rộng 89 ca, sau đó bổ sung 3 ca. Bản trước trượt T08 WAV 24 kHz. Đã sửa bộ ghi trích đoạn để giữ sample rate đầu vào, giữ quy chuẩn giao khách. Kiểm lại 15/15 ca bị ảnh hưởng trên bản dựng cuối. Log tại .local-grading/dawPractice/{regression,vitAll,full,final,manual,release,verified}.log. Còn cảnh báo chunk Vite và thư viện TestClient cũ.

MOCK chỉ có kiểm tra hợp đồng giáo viên cũ trong hồi quy project17. Các luồng DAW mới dùng backend nội bộ. NOT RUN T15 thao tác trực tiếp trong FL Studio và hai nhóm học viên. Phiếu ở docs/DAW-PRACTICE-V21.md và docs/FOUNDATION-PILOT.md. Không gọi API trả phí, không push hoặc merge.

### Bổ sung T07 và T12 · mở sổ trên trình duyệt mới

DawReturn.tsx tách việc đọc từng MIDI, WAV và đối chứng. Mở lịch sử → Nối lại tệp của lần này. Chọn tệp gốc đã giải nén và bản đã nộp, có thể chọn từng phần. Kiểm theo nội dung, từ chối tệp không khớp. Không tạo lần nộp khác. Cần giữ bản sao tệp ngoài trình duyệt.

Ca mới trong daw-practice.spec.ts trượt trên bản cũ, đạt trên bản sửa. Edge kiểm bằng hồ sơ sạch với hai MIDI trùng tên, chọn sai, nối từng phần, tải lại và kiểm số bản. Kiểm ảnh 1440×900. Build, lint, Vitest 306/306, Edge daw-practice 8/8 đạt. Log relinkBefore.log, relinked.log và linkUnit.log. T15 vẫn chưa chạy trong FL Studio 26.2.1.5875.
