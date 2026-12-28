# DAW Learning 15.0.1 · Nghiệm thu Windows PC

Nguồn `202f76bb2531254b1a20725503d735879ee3311d` → bản kỹ thuật `b1b1b629a86d784d776a2f7f844e6cc0758b3f23` trên `fix/daw-learning-15-0-1-coach-pc`. Xem [nhật ký từng mốc](PROGRESS.md), [cách thực hành trong FL Studio](../v15/SETUP-WINDOWS.md). Chỉ kiểm trên máy, chưa phát hành.

## Kết luận độc lập

Bàn giao tạm lúc 23:55 ngày 28/12/2026 (giờ Việt Nam). Đây là trạng thái lúc ghi sổ. Hãy đọc log của lượt đang chạy trước khi tiến hành kiểm thêm.

| Phạm vi | Trạng thái | Bằng chứng và phần còn lại |
|---|---|---|
| Bản vá PC | **IN PROGRESS** | 5594/5594 Python gồm 165 ca cũ và 38 ca phụ lục. Lint, 258/258 Vitest và build qua. Edge và bộ cài đang chạy. |
| Gemini thật | **LIVE BLOCKED** | Quyền 15.0 đã đóng. Sổ đọc ở bản khóa cho thấy 0 lượt được phép, 0 lượt mới, 0 USD chi thêm. Chi phí lịch sử ước tính 0,008467 USD. Sáu ca mô phỏng trên bản khóa này còn chờ. |
| Khả năng tự học | **NOT RUN** | Chưa thực hành trên FL Studio thật, nghe bằng tai, đo hiệu quả học hoặc nhận đủ hai phiếu chấm mù. |

## Những gì đã thay đổi

| Hiện tượng ở 15.0 | Cách kiểm lại ở 15.0.1 |
|---|---|
| Đổi tempo rồi hủy vẫn sửa vòng | Hủy hết giữ Rê thứ 88 BPM. Đổi sang Mi thứ rồi giảm 4 BPM cho 84 BPM. Nói là phương án giữ bản cũ. |
| Lược từ hoặc đổi kênh làm đảo hướng, nhầm chỉnh lực với kéo dài | Mệnh đề có kiểu dùng chung cho thao tác, hướng dẫn và phiếu. Đổi thứ tự kick và hi-hat, kiểm cả hai hướng, điều kiện giữ snare, lưới và tempo. Giữ velocity khi kéo dài và nghe kiểm nếu sample one-shot không đổi. |
| Clap bị chặn cả ở câu hỏi thường | Cho xem trước thao tác lực và tách Pattern. Chặn đáp án ABX. Mở phiếu chưa gửi. |
| Hỏi tiếp một lần và lặp hướng dẫn | Phiên do server giữ trong RAM, tối đa 64 phiên, 600 giây, mỗi lượt dùng phiếu riêng. Sau “cái sau” bám hi-hat. Sau khi học viên báo đã solo, chuyển sang nghe trên nền. Với WAV chuyển từ đảo thứ tự sang che tên. |
| WAV B bằng nửa A vẫn có thể bị giảng là thêm lớp | Đo −6,0206 dB RMS, đối chiếu chiều ngược, im lặng, tín hiệu nhỏ, clipping, sai mốc và khác dạng. Kiểm cả sáu trường ở server, gồm câu hỏi và lượt sau. Chỉ dẫn cân RMS, đảo thứ tự, nói rõ giới hạn và cho phép nghe giống nhau. |
| MIDI nói ô 1 nhưng mốc nghe ở ô 3 | Chọn cùng một hàng cho chữ, ô, phách và mốc. Với 4, 5, 26 tick, kiểm ô 3 trên thẻ, bảng và phiếu. Có đối chứng đổi tempo, hòa điểm, cải thiện và đổi phía lưới. |
| Hồi quy tìm thấy trong lúc kiểm | Bảo toàn vòng khi nói “cái trước”, giữ dấu “hát” để tránh nhận thành hat. “Lúc giọng vào” cho phép chỉnh trống. Với bè và một bản tổng, kiểm phụ âm trên đoạn lặp, chưa xác định kênh che lấp. |

Hợp đồng `15.0.1-text-1` giữ nhãn do server xác thực, mã nguồn và revision. So JSON thực của từng lượt qua đường gửi mô phỏng với phiếu hiển thị. Mỗi lượt đòi xác nhận riêng. Đã thử nhầm tab, gửi trùng, phản hồi muộn, đổi tệp hoặc mục tiêu, thu hồi nguồn, dừng quyền, timeout và thiếu key. Bài đo, tệp nhạc, lời hỏi thô và sổ học ở trên máy. Chỉ các dữ kiện được duyệt mới đi vào phiếu. Phiên mới vô hiệu hóa phiếu cũ.

## Độ chính xác và chất lượng học

- Phụ lục giữ nguyên SHA-256 `2f2362a25d4fdef901956abdb9711c28b3a37315c90ed8d18518af90d375425e`. Ban đầu 165/165 cũ và 12/38 mới. 26 lượt lỗi gồm 16 lượt ý định, 8 lượt clap và 2 lượt WAV/MIDI. Sau mốc 1 đạt 36/36 theo phạm vi, sau mốc 3 đạt 38/38.
- Bộ chuyển tình huống nội bộ `tools/transfer151.py` khóa trước khi sửa, SHA-256 `12426828fcabdbd08e760c37df3f8e63fba427b9993380c8cd766647379f7573`. Từ 6/12 lên 12/12. Sáu lỗi ban đầu là M0–M4 và D0. Đây là bài kiểm của nhóm phát triển.
- `tools.eval15` giữ từng ID đã đạt ở 00, 10, 01, 11. Cả bốn đều **239/240 theo thước đo cũ**. ID 3 tìm chuỗi `quantizer` trong tiền tố mã nguồn, còn bài Sensitivity mang mã `fl-quant-zone`. Ở 10 từng ưu tiên nhầm Start time, đã chỉnh thứ tự truy xuất. Theo [Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm), Sensitivity chọn nốt theo khoảng cách đến đích, còn Start time điều khiển lượng căn thời điểm. Tiêu chí bổ sung `source151` kiểm mã, tác giả, URL, mục, thao tác, giới hạn và cách kiểm, có ca âm tính. **240/240 theo tiêu chí bổ sung** ở từng cấu hình. Giữ nguyên [điểm lịch sử](../v15/internal-delta.csv).
- Trong Studio, dự đoán → đo A → sửa trên bản sao → so B → tự giải thích → vận dụng sang C. R&B kiểm một chữ, Trap đối chiếu lực và thời điểm, Pop nghe lại khi cân mức. Có đường tập bằng tay khi chưa xuất được tệp. Sổ lưu tự nhận xét riêng theo hồ sơ khi bật lưu. Kiểm lịch 48 giờ và 7 ngày bằng đồng hồ thử. Kết quả này chưa đo việc ghi nhớ của học viên.
- 36 cặp của bộ PC15 cũ cho câu trả lời giống nhau. Đã tạo thêm 36 cặp nội bộ gồm 18 đối chứng và 18 tình huống sát thay đổi. Hai bản nhận cùng đầu vào. Có 14 cặp khác và 22 giống. Hai phiếu 72 dòng chưa chấm trong `.local-grading/v151/blind3/forms`, nhãn đã ẩn, đảo có seed, đáp án riêng ngoài thư mục. Chỉ đưa từng CSV cho từng người khi có phép. Hai người có chuyên môn chấm độc lập 0–2 cho đúng kỹ thuật, đúng ý, căn cứ, làm theo và tự kiểm. Mục tiêu trung bình ≥ 8/10 và giải quyết mọi bất đồng nghiêm trọng. Đây là phản hồi ngoại tuyến. Chưa gửi phiếu ra ngoài.

## Kiểm tra và thời gian

Máy Windows x64, Python 3.11.9, Node 22.22, npm 10.9.4, Edge 159.0.4402.78 headless, một worker, tắt GPU. SQLite, KB, ảnh và log riêng. Tắt model cục bộ, bỏ key và cờ live ở tiến trình con, BLAS một luồng, FTS mặc định 00.

Lượt `-Suite final` đang chạy trên `b1b1b62` trong `.local-grading/v151/4f3f2427-2cfb-4a61-832b-02bc77ae8158`. Kết quả đến 23:55 gồm lập danh sách 3,08 s, Python 640,33 s, lint 3,53 s, Vitest 30,31 s, build 10,40 s, tạo KB 0,51 s. Có hai cảnh báo thư viện Starlette và Altair. Đã đối chiếu 979 ID Edge lịch sử, không mất ID, thêm 12, không trùng. Lúc ghi sổ có **434/991** lượt chính qua, chưa có lượt trượt trong tệp thời gian. Còn chạy các ca chính và 52 lượt mỗi cấu hình 00, 10, 01, 11. Chưa kết luận tổng thời gian hay cấp PASS cho bản khóa.

`dialogue151.spec` kiểm ba kích thước PC 1366×768, 1536×864, 1920×1080 ở zoom CSS 100% và 125%, focus, cuộn và xác nhận bằng phím. Đã kiểm các hành trình trong giai đoạn phát triển. Cần đối chiếu kết quả đầy đủ trên bản khóa.

### Vòng sửa nhanh

Thời gian dưới đây là tổng thời gian tường các lệnh có bộ đếm trong `times`, tính cả lượt trượt. Không tính thời gian viết mã, đọc ảnh hay đợi người chấm. Các lượt ngoài bộ đếm ghi riêng.

| Mốc | Giây | Nhóm đo |
|---|---:|---|
| 0 | 84,12 | baseline, phụ lục, chuyển tình huống, 17 Edge |
| 1 | 100,88 | ý định và đối chứng |
| 2 | 108,66 | phiên, hợp đồng, Vitest, Edge, kiểm riêng |
| 3 | 148,18 | âm thanh, MIDI, nguồn và đánh giá |
| 4 | 123,78 | luồng học và sửa sau khi xem ảnh, chưa cộng xuất phiếu |
| 5 | 240,41 | runner, resume, đo nhóm chung và kiểm trực tiếp |
| Sửa sau kiểm toàn bộ | 77,09 + 59,28 | giữ vòng, hát/hat, lúc giọng vào, bản tổng |
| Đánh giá trên bản khóa | 38,61 | bốn cấu hình × 240 |

- Cùng 17 ID ở `windows15.spec` và `journeys15.spec` đều qua trên cùng PC. Trước 60,76 s. Lần đầu sau sửa 63,76 s khi có tác vụ khác. Đo riêng 55,56 s, cộng 0,54 s tạo chỉ mục riêng thành 56,11 s theo số gốc. Tiết kiệm **4,65 s (7,7%)**. Một lần đo riêng chưa chứng minh mức tăng ổn định. Bỏ thêm một lần kiểm kiểu riêng từng tốn 7,74 s khi build đã chạy `tsc --noEmit`.
- Bốn mốc 1–4 chạy nhóm liên quan, tránh 4 lượt toàn bộ trung gian. Vòng `focus` cho bài học mất 42,69 s với 25 Python, 13 Vitest, 4 Edge. `tools.resume151` mất 44,51 s để kiểm tiếp tục, sai hash, đổi tệp hoặc cờ, marker dở và lọc rỗng.
- Ba lần khởi động kiểm toàn bộ. Trên `4df1694`, 2/5586 Python trượt nên ngắt khi đã chạy 11 Edge (797,16 s). Trên `749a1c1`, 5590 Python, 258 Vitest và 991 + 208 Edge qua trong 9440,78 s. Đọc lại phiếu phát hiện hai tình huống ngoài bộ cũ, thêm bốn kiểm thử và kiểm toàn bộ từ đầu trên bản khóa. Chỉ dùng kết quả đầy đủ của bản khóa để nghiệm thu.

### Lệnh từ thư mục gốc

```powershell
$py = ".\.venv\Scripts\python.exe"
# Chọn intent, dialogue, evidence hoặc teaching. Bỏ -Cases để kiểm cả nhóm Edge tương ứng.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\check15.ps1 -Suite focus -Slice teaching -Cases teaching151.spec
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\check15.ps1 -Suite final
if ($LASTEXITCODE -eq 0) { & $py -m tools.live15 --dry-run }
```

Nếu gián đoạn, chạy lại cùng lệnh với `-RunId` và GUID mà lệnh ban đầu in ra. Giữ nguyên tham số, mã và môi trường. Công cụ đối chiếu HEAD, nội dung checkout kể cả tệp chưa commit ngoài ignore, manifest và thông tin tệp phụ thuộc, Edge, cờ, build, KB và log. Build, tạo chỉ mục và đối chiếu ID lại. Không dùng kết quả dở hoặc lỗi. Nếu thay đổi đầu vào kể cả tài liệu, bỏ `-RunId` để có lượt mới.

Chạy trong cửa sổ PowerShell riêng cho đánh giá ngoại tuyến. Đóng cửa sổ sau khi xong.

```powershell
$py = ".\.venv\Scripts\python.exe"
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE,Env:DAW_LIVE13,Env:DAW_LIVE14,Env:DAW_LIVE15 -ErrorAction SilentlyContinue
$env:DAW_RUN = Join-Path $PWD (".local-grading/v151/" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_KB = "$env:DAW_RUN/kb"
$env:DAW_LIBRARY = "$env:DAW_RUN/db.sqlite3"
$env:DAW_RETRIEVAL = "fts"
$env:DAW_GRAPH12 = $env:DAW_AGENT12 = $env:DAW_OPEN_BROWSER = "0"
$env:DAW_DISABLE_LOCAL_MODEL = $env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = "1"
& $py -m tools.eval15 "$env:DAW_RUN/score"
& $py -m tools.transfer151
# Chỉ chấm khi đã nhận đủ hai phiếu độc lập
# & $py -m tools.panel151 grade .local-grading\v151\blind3\forms
```

### Điều kiện kiểm Gemini thật

`tools.live15 --report` chỉ đọc sổ. Không có quyền cho bản này. Giữ model `gemini-3.1-flash-lite`, không dùng quyền hằng ngày. Chỉ sau khi chủ tài khoản đồng ý cấp mới đúng mã, phạm vi và chi phí, trong bản nguồn mở Studio → Gemini · gia sư → Quyền và chi phí → Duyệt riêng G1–G6. Tối đa 6 lượt trong 24 giờ, trần chiến dịch 0,10 USD có tính phần đã chi và giới hạn tháng.

Trong môi trường backend có key, kiểm `.\.venv\Scripts\python.exe -m tools.live15 --preflight`. Chỉ khi lệnh thành công và phạm vi cho phép, dùng `.\.venv\Scripts\python.exe -m tools.live15 --run`. Nếu bị ngắt dùng `--resume` cho các ca chưa gửi. Không tự thử lại ca đã gửi. Trước khi kết luận phải đối chiếu model, mã bản dựng, phiên bản, HTTP, mã yêu cầu đã băm, DOM, token và sổ chi.

## Tiếp tục sau bàn giao

1. Đọc `git status -sb`, `git log -3 --oneline` và `git diff --name-only b1b1b62 HEAD`. Commit bàn giao chỉ cập nhật tài liệu. Xác minh `revision` của lượt trên chứa SHA ban đầu và dấu vân tay đầu vào `b6569bc39c6143311370672835d7b75405416dcc31eb064e3fed065b63864b02`. Không gán kết quả cho HEAD khác. Nếu cần chạy lại trên HEAD mới, dùng GUID mới.
2. Kiểm tiến trình và log trước, tránh khởi động trùng. Trên máy hiện tại, phiên kiểm toàn bộ có mã 50470, phiên bộ cài có mã 37183. Nếu mất phiên công cụ, vẫn đọc được `status.jsonl`, `*.out`, `*.err`, `edge*.time`, `coverage*.json` và ảnh trong thư mục GUID. Đối chiếu mã thoát, ID, cấu hình, bỏ qua, thử lại, flaky, lỗi callback và tiến trình còn sót. Giữ log cục bộ. Chỉ lưu kết quả tổng hợp đã lọc vào `docs/v15.0.1/validation.json` sau khi xác minh.
3. So toàn bộ `frontend/dist` với `build.sha256`. SHA-256 của index là `5e6a139221517e3865790cb8c68b33d8d71346b9d16e80fb86a37aafdae89099`. Mã runtime từ `coach.quota15.build()` là `7ebce143602948657a62a5ca3eb3e15559f6c6ccec175a82b674df87e406f622`. Khi kiểm toàn bộ thành công, chạy riêng `tools.live15 --dry-run`, đối chiếu sáu biên nhận mô phỏng và DOM đúng mã runtime. Không dùng kết quả G1–G6 của 15.0 hoặc của `749a1c1`.
4. ZIP mới ở `.local-grading/v151/kit3` có 912 tệp, 60 wheel, SHA-256 `2a58c6ef26bb0f0099b1c7bb5261ed8bc05a5fe19a77f4ae4010c80bedc46227`. Cài ngoại tuyến thành công. Máy thử thiếu Tcl/Tk, dùng `restore.cmd --console` và `start-exports.cmd --console`. Đọc `install.log`, `pytest.log` và kết quả `tools.kit14` cho bốn lần khởi động, lưu và phục hồi. Nếu không lấy được kết quả khởi động, kiểm riêng phần đó trong thư mục thử mới.
5. Trên bản cài thử, chạy `tools.upgrade15` với đường dẫn `.local-grading/v151/kit3/Máy thử/DAW-Learning-2-preview-win64` và DAW_RUN mới dưới `.local-grading/v151` theo môi trường ngoại tuyến ở trên. Mã cũ để đối chiếu nằm tại `.local-grading/v151/source15`. Lệnh cần cổng 8765 trống. Không đóng ứng dụng cá nhân. Khi quay về 15.0, dùng bản sao sổ luyện trước nâng cấp do 15.0 chưa đọc dòng tự nhận xét mới. Giữ sổ chi phí hiện hành theo [hướng dẫn phục hồi](../v15/ROLLBACK.md).
6. Khi có kết quả, sửa lỗi trong phạm vi và cập nhật báo cáo này, `TASKS.md` và `PROGRESS.md`. Giữ nguyên nhãn riêng cho nghiệm thu kỹ thuật, Gemini thật và học viên.
