# DAW Learning 15.0.1 · Báo cáo sáng 29/12/2026

**Phạm vi lịch sử** · Các kết quả dưới đây thuộc bản khóa qua đêm. Xem [nghiệm thu Gemini thật G1–G6 trên bản mới](GEMINI-LIVE-PC.md), [thay đổi sau nghiệm thu](POST-LIVE.md), [Gemini thật text-5](GEMINI-TEXT-5.md) và [kiểm ngoại tuyến trên bản sửa WAV](WAV-AFTER-TEXT-5.md).

**Bản PC đã qua nghiệm thu kỹ thuật trên Windows.** Các ca G1–G6 dùng mô phỏng nội bộ. Chi phí Gemini phát sinh bằng 0. Chưa có điểm của người học hay đánh giá chất lượng giảng của Gemini thật trên bản này.

Nhánh `fix/daw-learning-15-0-1-coach-pc` · mã đã kiểm `a1ad174a2097444cf743b2e7b2e871ac7cad2b26`. Từ 00:11:24 đến 05:51:25 giờ Việt Nam, mất khoảng 5 giờ 40 phút để kiểm và đối chiếu kết quả. Commit bàn giao sau bản khóa chỉ cập nhật tài liệu. Xem [số liệu theo từng lượt](validation.json), [nhật ký sửa lỗi](PROGRESS.md) và [hướng dẫn Windows, FL Studio](../v15/SETUP-WINDOWS.md).

| Phạm vi | Kết quả | Bằng chứng |
|---|---|---|
| Ứng dụng PC | **PASS** | 5.696 Python, lint, 258 Vitest, TypeScript, build, tạo chỉ mục. Edge 996/996 và thêm 57/57 trong từng cấu hình 00, 10, 01, 11. |
| Bộ cài ngoại tuyến | **PASS** | 350 bài, 1.699/1.699 kiểm thử đi kèm, lưu và khôi phục sau bốn lần khởi động, hai lần chạy launcher và đọc sổ hai chiều. |
| G1–G6 | **MOCK PASS** | Sáu biên nhận khớp bản dựng, mỗi lần hiển thị sáu trường, sáu mã yêu cầu khác nhau. |
| Gemini thật | **LIVE BLOCKED** | Quyền cũ đã đóng, còn 0 lượt được phép. Không cấp quyền mới, không gọi API. Chi phí 0,008467 USD là ước tính lịch sử. |
| Nghe và thực hành độc lập | **NOT RUN** | Chưa có hai người chấm độc lập, chưa nghe bằng tai hoặc làm bài trên FL Studio thật. |

## Thử trên máy

Từ thư mục gốc chạy `.\start-v2.cmd`, mở [Studio](http://127.0.0.1:8765/studio/analyze) ở chế độ ngoại tuyến. Chọn **Đo trên máy · WAV A/B hoặc MIDI** → **Bài thực hành** → **Trap · Điểm nhấn kick và hi-hat**. Ghi dự đoán trước khi đo. Chỉ xác nhận khi MIDI kênh 10 thực sự dùng kick 36, hi-hat 42, snare 38. Với ánh xạ khác hoặc khi chưa xuất tệp, chọn **Chưa xuất được tệp · tập bằng tay**.

1. Giữ A, sửa một bản sao B. Thử tăng lực kick, giảm lực hi-hat, giữ snare, vị trí và độ dài. Nếu snare cũng đổi, khôi phục rồi so lại trước khi thử C.
2. Nghe cùng đoạn ở hai thứ tự. Nếu lực thay đổi mà chưa nghe khác, kiểm nhạc cụ có phản ứng với velocity. MIDI cho biết sự kiện, chưa cho biết âm thanh thực tế.
3. Trong phần hỏi kiến thức, thử “Chuyển riêng clap ra Pattern 2, giữ hi-hat trong Pattern 1”. Đối chiếu hướng chuyển, kênh giữ và cảnh báo đích đã có nốt. Xem trước phiếu không làm phát sinh yêu cầu gửi.

## Điều đã thay đổi

Phụ lục qua đêm được trích nguyên văn. Trên `2f1442c` chỉ 8/38 lượt qua, 30 lượt trượt gồm 7 tình huống ngôn ngữ × 4 cấu hình và 2 tình huống bằng chứng. Sau sửa đạt **38/38**, gồm nhóm A 32/32, B 2/2 và C 4/4. Bộ 165 ca lịch sử và 38 ca của `test_review150.py` cũng qua. Tổng **241/241** đã nằm trong 5.696 ca Python. Tỷ lệ này chỉ mô tả các bộ kiểm đã nêu.

| Vấn đề | Kiểm chứng sau sửa và giới hạn |
|---|---|
| Đảo clap và hi-hat, cắt nhầm kênh | Hành động và phiếu cùng lấy hướng từ bộ phân tích. Đã thử hai chiều, cùng và khác kênh. Kiểm trên bản sao, dừng khi đích có nốt. F4 tìm Pattern trống tiếp theo. Cảnh báo Split by channel và kiểm vùng sáng nằm trước Ctrl+X. |
| Hủy vẫn đổi bản nháp, sót kênh, nhầm lực với độ dài | Hủy cả lượt giữ Rê thứ 88 BPM và trạng thái trước đó. Loại trừ một vế vẫn giữ các yêu cầu hợp lệ. Nhận nhiều đích chung động từ. Mâu thuẫn hoặc thiếu tiền ngữ thì hỏi lại. Rút đuôi nốt giữ đầu nốt và lực. Kiểm phản ứng của sample one-shot. |
| Phiếu Trap từng giống nhau khi snare sai | Máy chủ kiểm mục tiêu và ánh xạ, tính chênh từng nốt. A 70/85/90 sang B 84/76/86 phải báo snare −4 và chặn C. B 84/76/90 giữ snare. Đối chứng khác trên Edge cho −6 và 0, hai revision riêng. Thẻ và phiếu thống nhất, không gợi ý dịch nốt hay chỉnh 808. |
| Suy nhạc cụ từ thay đổi mức | Với B bằng nửa A và trùng dạng sóng sau cân mức, B trừ A khoảng −6,0206 dB RMS. Kiểm cả sáu trường, lời giảng lại và câu hỏi. Suy thêm piano, guitar hoặc lớp âm thanh sẽ bị loại. Thẻ trên máy giữ căn cứ, nêu lý do. So cùng mốc, cân mức và đảo A/B. Có đối chứng tín hiệu yếu và khác dạng. |
| Gõ tiếp mất mạch | Thử ba lượt trong cùng phiên bằng nút, gõ, và đổi cách giữa chừng. “Cái sau” có tiền ngữ giữ hi-hat. Sau báo cáo đã solo, chuyển sang nghe trên nền. Phân biệt tự khai và phép đo. Thử đổi chủ đề, tab, phiên, thu hồi, phản hồi muộn và sửa thông tin. Phiếu mới cần xác nhận từng lần. |
| Tập và tự đánh giá | R&B, Trap và Pop qua cả đường đo và tập tay. Kiểm lịch 48 giờ và 7 ngày với đồng hồ thử. Dữ liệu này chưa đo được khả năng ghi nhớ hay làm chủ kỹ năng. |

**Kiểm chéo.** Công cụ chuyển tình huống xác nhận 12/12 ID duy nhất, có test khi thiếu, trùng hoặc False. Với Graph/Agent 00, 10, 01, 11, từng ID khớp [thang điểm cũ](../v15/internal-delta.csv). Mỗi cấu hình giữ **239/240**. ID 3 về Quantizer chỉ đạt khi đối chiếu nguồn theo tiêu chí bổ sung `source151`, khi đó **240/240**. Hai điểm được lưu riêng.

## Bằng chứng chạy và các lần trượt

| Bản hoặc nhóm | Thời gian | Kết quả độc lập |
|---|---:|---|
| `b1b1b62` đang chạy khi tiếp quản | 7.526,30 s cả lượt | PASS sau khi theo dõi đến hết. 5.594 Python, 258 Vitest, 991 Edge và 4 × 52. Kit3 kiểm riêng. Giữ nguyên thư mục cũ. |
| Hội thoại trước sửa | 122,31 s | FAIL 3/21 Edge ở 125%. Ví dụ bước chân trong lời giảng mô phỏng vượt phạm vi phép đo. Đổi lời giảng theo cân mức, giữ bộ lọc. Sau sửa 21/21. |
| `daaf7ab` | 623,20 s | FAIL 1/5.685 Python. Mô tả đuôi 808 bị hiểu là lệnh kéo dài kick. Bộ chạy lưu log rồi dừng trước build và Edge. Đã giới hạn động từ theo đúng đối tượng. |
| `7a88939` | 7.364,40 s | FAIL 4/996 Edge và 3/57 ở mỗi cấu hình. Nhầm cắt phần thu với đuôi nốt và thiếu cảnh báo ở bước thao tác. Sau sửa, hai spec 11/11 trong 41,17 s. |
| `a1ad174` | **7.285,47 s** | **PASS**. GUID `30c4bf03-48a8-496a-9441-0e16f4063980`. Python 584,82 s, build 9,60 s, Edge chính 5.777,68 s, bốn nhóm khoảng 873 s. Mỗi bản khóa dùng GUID mới. |

Dùng Windows x64, Python 3.11, FTS, tắt model nội bộ, cô lập SQLite, KB và đầu ra. Việc kiểm chạy nối tiếp tại phần dùng chung `frontend/dist`. Trong khi chờ lượt cũ, các sửa đổi ở thư mục riêng. Tám tài liệu đầu vào chưa được Git theo dõi vẫn ở nguyên trạng.

Đã kiểm `revision`, fingerprint, SHA-256 đầu vào và build, marker, thời gian, stdout, stderr và ID trong từng báo cáo. Giữ đủ 991 ca cũ và thêm 5, giữ 52 ca mỗi cấu hình và thêm 5. Không thiếu, trùng, skip, retry, flaky, gián đoạn hay lỗi callback. Cảnh báo Starlette, Altair, chỉ thị React Router và màu log Node vẫn còn. Lỗi đăng nhập sandbox Windows 1909 trong lúc theo dõi đã hết, không đổi thiết lập máy.

Đã xem sáu ảnh `third.png` ở 1366×768, 1536×864, 1920×1080, zoom CSS 100% và 125%. Nút xác nhận có viền focus, nhãn đọc được, Enter kích hoạt đúng lượt. Ở 1536×864 mức 100%, nút nằm sát đáy sau khi cuộn. Ảnh hai hướng Pattern và hai kết quả snare cũng khớp dữ kiện. Toàn bộ kiểm trình duyệt dùng Edge headless, một worker.

## Gemini, bộ cài và chứng cứ riêng

- `python -m tools.live15 --dry-run` mất 13,60 s. Trong `dry-1798497863555342100`, G1–G6 mỗi ca một lần qua transport mô phỏng, HTTP 200. So ID hiển thị, digest, revision, mã giao diện và runtime với biên nhận `15.0.1-text-2`. Số lượt mô phỏng còn lại giảm từ 5 về 0. Kiểm riêng phản hồi vượt căn cứ trở về thẻ local và hội thoại ba lượt. Không dùng G6 đơn lẻ để kết luận về trí nhớ.
- Gói thử cục bộ tại `.local-grading/v151/4946fa26-02ae-4c8d-9f54-99a73c545b20/DAW-Learning-2-preview-win64.zip`. SHA-256 `0016686907b3a30fc84d9040dc58a7fe478ccac4bfc140b545180f2849a5db18`. 912 tệp, 850 hash trong `pc15.json`, 60 wheel khớp lock. Đối chiếu 350 ID bài học với tệp chiều sâu. Không phát hiện key, bản thu, phiếu, sổ hay log riêng trong gói.
- Giải nén vào `Máy thử`, chạy `install.cmd --no-pause`, `pip check` và pytest của kit. Dựng, cài và kiểm mất 347,72 s, trong đó pytest mất 262,30 s. Runtime khớp mã đã kiểm. Máy thiếu Tcl/Tk, hai tiện ích cũ dùng `restore.cmd --console` và `start-exports.cmd --console`. Thông báo 65 bài trong bước kiểm Streamlit là bộ cũ.
- `tools.kit14` 10,71 s và `tools.upgrade15` 9,49 s sử dụng sổ thử riêng. Đối chiếu 755 tệp nguồn 15.0 tại `202f76bb`. Đọc sổ schema 2 từ 15.0 sang 15.0.1 rồi đọc lại bằng 15.0. Giữ nguyên bản sao lưu ban đầu. Kiểm launcher khi cổng 8765 trống. Không đụng thư viện học cá nhân.
- Hai phiếu mới ở `.local-grading/v151/c0beac9a-fb0f-4c07-a1c7-faff60970346/forms`, 72 dòng mỗi phiếu, 36 cặp gồm 15 khác và 21 giống. Một câu trả lời thay đổi so với bộ `blind3` đã giữ lại. Đáp án và seed ở ngoài thư mục phiếu, chưa gửi đi. Chờ hai người có chuyên môn chấm độc lập 0–2 cho đúng kỹ thuật, đúng ý, căn cứ, làm theo và tự kiểm. Mục tiêu trung bình ≥ 8/10 và xử lý mọi bất đồng nghiêm trọng.

## Tiếp tục

Không nối lại GUID đã xong. Chỉ khi đủ hai phiếu độc lập mới tổng hợp bằng lệnh dưới đây.

```powershell
.\.venv\Scripts\python.exe -m tools.panel151 grade ".local-grading\v151\c0beac9a-fb0f-4c07-a1c7-faff60970346\forms"
```

Nếu mã hoặc tài liệu thay đổi, dùng lượt kiểm mới. Nhật ký dở dang trước đây chỉ dùng để truy nguyên. Không có thao tác push, merge hay phát hành trong phiên này.
