# Kiểm thử DAW Learning 11 trên Windows PC

Đối chiếu main 1778e6f, Python 3.11.9, Node 22.22.0, Edge headless 159.0.4402.78, một worker, tắt GPU. Các lượt dùng DAW_RUN, DAW_KB và DAW_LIBRARY riêng dưới .local-grading/v11, không ghi thư viện cá nhân. Không thay đổi cài đặt màn hình. Các thư mục log và ảnh chỉ ở máy thử.

## Đo lường và hội thoại

Phụ lục tại mốc gốc đạt 1 và trượt 6. Sau khi sửa đạt 7/7. WAV PCM24 dài hai giây theo test_v11.py và welch11.spec.ts. So cách lấy 240 điểm cũ với cực đại trong mỗi dải trên cùng phổ đầy đủ. Kiểm bằng đỉnh gần nhất trong một bin và 1 dB. Không phát tín hiệu thử.

| Tín hiệu Hz | Tần số lấy theo mã cũ | Welch và nhãn mới Hz | Mật độ dB/Hz |
|---|---:|---:|---:|
| 6000 và 440 yếu hơn 20 dB |445,312|6000|−23,419|
| 12000 |0|12000|−23,419|
| 5000 và 440 tại 44,1 kHz |430,664|4995,703|−23,952|
| 1001 và 8000 tại 48 kHz |1007,812|996,094|−24,412|

Tín hiệu im lặng có nhãn riêng. Toàn bộ bốn bộ chỉ số API trùng snapshot DSP, gồm sample peak và LUFS. Đỉnh phổ không xác định nốt gốc. Có thể kiểm lại bằng cách nạp cùng tệp vào Studio, bấm đo và đối chiếu với số đo của Coach.

[Trước](baseline.json) và [sau](offline.json) ghi nguồn và nội dung thật ở chế độ ngoại tuyến. EQ chuyển từ câu hỏi về 2 kHz sang giải thích vùng tần số. Sidechain nêu đường kick điều khiển máy nén trên bass. Câu nhiều ý so mức hai đoạn trước khi thử tách giọng và kiểm kick. Thiếu stem thì hướng dẫn A/B cùng mốc. Đã bắt lỗi giữ 88 BPM nhưng giao nhầm bài hát nốt kết, sửa sang kiểm metronome và swing. Chỉ thị chèn không được phép đổi điểm hay vòng hợp âm. Lượt tăng thêm 5 BPM sau đó cho 93.

## Mô phỏng và giới hạn

Dùng httpx.MockTransport với khóa mồi và dữ liệu tự tạo để kiểm schema, che bí mật, hạn mức, hủy, kết quả muộn, lỗi mạng, sai phiên bản, mất usage và thay lời giảng. Ca WAV verse và hook xác nhận −6,02 dB vẫn còn khi mất kết nối. Ba bài MIDI kiểm vị trí, đổi A/B và từ chối revision cũ. Hai lần dùng cùng bản chơi cuối trong hai cặp khác nhau chỉ tính một lần. Số đo không xác nhận sở thích thẩm mỹ hoặc thành thạo.

Máy có biến khóa. Cờ DAW_GEMINI_LIVE của chủ máy chưa bật. Không kiểm tra danh mục bằng tài khoản, không suy luận thật, 0 token và 0 USD. Nút kiểm tra trên Edge chỉ thử đường thiếu khóa trong tiến trình con. Xem [thiết lập](SETUP-WINDOWS.md) và [đánh giá truy xuất](EVAL.md). Chưa kiểm chứng khả năng truy cập model, hóa đơn, độ trễ thực, chất lượng giảng dạy trực tiếp hay thẩm định bởi giáo viên và học viên với thiết bị nghe thật.

## Cách chạy lại

Dùng thư mục trống cho từng đợt. Trong PowerShell từ thư mục dự án, khi đã cài các dependency theo README, có thể chạy như sau. Các lệnh này không bật kiểm tra trả phí.

```powershell
$env:DAW_RUN = Join-Path $PWD (".local-grading/v11/" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
.\.venv\Scripts\python.exe -m pytest -q --tb=short
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit -- --maxWorkers=2
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --grep-invert 'Depth |Solo [ZFPIAR]0[1-8]\.'
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 depth91.spec
git diff --check
```


## Lượt tích hợp

- Pytest toàn dự án qua các mốc full1, full2, full3 đạt lần lượt 3680, 3697 và 3703 ca, mỗi lượt có hai cảnh báo thư viện. Mỗi lượt trên mã tại thời điểm bắt đầu, không cộng các lần chạy lại. Sau khi bổ sung ca chuyển câu hỏi từ hợp âm sang nhịp, nhóm test_v11, test_gemini11, test_graph11 và test_context70 đạt 65/65. Kiểm đóng gói và cài đặt đạt 14/14.
- Frontend front6 đạt lint, typecheck và 233/233 Vitest sau khi sửa kiểu tùy chọn trong ca kiểm tra nguồn. Dựng nov11 thành công.
- Edge accept11 chạy 238 ca trên build khi bắt đầu tích hợp. 237 đạt, 1 trượt tại Z01.02. Ca cũ đóng lại nhóm mục lục đang mở khi quay lại. Sửa kiểm trạng thái nhóm, giữ xác nhận tiêu đề và mục tiêu nghe, thêm kiểm focus sau từng lượt về. Ca auditions10 riêng đã mở liên kết học liệu của cả 350 ID. Đã thử ABX, nộp bản B, mất phản hồi, khôi phục, zoom và bản nháp cũ.
- Edge nov11 đạt cả 5 luồng mới. Kiểm hội thoại bằng giao diện thật, khởi động lại và tắt Gemini không khóa, tự kiểm clap dừng giữa chừng, khôi phục tìm kiếm bằng Back và liên kết mục lục, tách ghi nhớ MIDI theo hồ sơ. Ảnh hai khổ PC trong các thư mục results của blind11 dưới .local-grading/v11.
- Windows kit5 kiểm SHA-256, cài vào thư mục mới và đạt 72/72 ca của chín tệp kiểm cài đặt, lớp học, sao lưu và điều hướng. Có cảnh báo Tcl/Tk cho tiện ích cũ. Chưa thử trên một PC thứ hai.

- Mốc mã 1c1e753 đạt 3704/3704 pytest trong 538,47 giây với hai cảnh báo deprecation, 0 trượt, 0 bỏ qua. Edge catalog-final đạt 4/4 trong đó mở đủ 350 bài, kiểm focus sau mỗi lượt, có 35 ảnh cuối học phần. Edge focus-final kiểm lại 40/40 trên bản dựng sau sửa gồm tự kiểm, nghe, Coach, hạn mức, hồ sơ, MIDI, chống ghi đè và khôi phục sổ. Đếm theo ca duy nhất, toàn bộ 243 ca ngoài depth91.spec đã qua trong các nhóm trên.
- Gói Windows kit-final từ 1c1e753 đạt kiểm SHA-256, cài riêng thành công, không hỏng dependency, 72/72 ca trong 23,31 giây với một cảnh báo Starlette. ZIP nằm trong .local-grading/v11/kit-final, mã SHA-256 là 25281c4da85ab767df088b104148e6102ffc30e23e7bbd67fcccad5f8b905cd5. Tiện ích cũ thiếu Tcl/Tk nên dùng chế độ console. Chưa phát hành.


## Đối chiếu cuối theo từng ca Edge

Cùng mã ứng dụng 1c1e753. So danh sách `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --list` với từng cặp tên tệp và tiêu đề ca đạt trong ba log cuối dưới .local-grading/v11. Đã bỏ số dòng, nhãn @pc và thời gian khi đối chiếu. Tổng 939 ca trong 104 tệp. Khớp 939, thiếu 0, trùng 0. Đây là kết quả theo nhóm sau kiểm lại.

| Nhóm | Môi trường | Đạt | Trượt | Chưa chạy |
|---|---|---:|---:|---:|
| depth-final | Build nguồn, depth91.spec, khoảng 70 phút |696|0|0|
| kit-edge | Gói Windows cài riêng, trừ depth91.spec, 24,7 phút |240|1|2|
| kit-retest | Gói Windows, riêng listening-pc.spec, 15,8 giây |3|0|0|
| Sau đối chiếu | Từng ca duy nhất |939|0|0|

- Depth kiểm bài học, lưu nháp và tự làm cho cả 350 mã. Có 350 ảnh cuối luồng. Solo kiểm nộp, nhận xét, ôn và khởi động lại cho 346 mã. Bốn mã Z01.08, P02.06, A01.10, R05.10 có bài kiểm riêng trong selfstudy và independent.
- Để lặp nhóm kit-edge, đặt DAW_TEST_ROOT tới thư mục đã giải nén và cài kit-final rồi chạy lệnh có --grep-invert ở trên. Tệp frontend/dist trong gói khớp bản dựng trên máy nguồn. Máy chủ api.e2e của từng ca chạy trong gói với thư viện tạm. Lượt đầu trượt ở beforeAll của R&B do tools.listening_pack chỉ có trong kho nguồn. Hai ca còn lại của tệp chưa được chạy. Sửa thư mục làm việc của công cụ tạo WAV kiểm thử, giữ nguyên máy chủ đích, kiểm tra kiểu thành công và tạo 24 WAV. Chạy lại bằng `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 listening-pc.spec` trên đúng bản cài, đạt cả R&B, Trap và Pop.
- Mốc kiểm này không bao gồm nghe thẩm định hay xác thực tài khoản Gemini. Chỉ đối chiếu được đường gọi cục bộ, hợp đồng và xử lý sự cố bằng mô phỏng. Gói thử giữ nguyên mã ứng dụng cùng tài liệu tại thời điểm đóng gói. Nhật ký và kết quả chi tiết cuối nằm trong kho nguồn.
