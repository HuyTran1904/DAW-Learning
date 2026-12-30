# DAW Learning 15.0.1 · Kiểm thử Gemini thật trên PC

Dùng trực tiếp trong Codex tại thư mục gốc của DAW Learning. Đây là phần bổ sung cho phiên qua đêm đã hoàn thành. Phần này thay thế yêu cầu không cấp quyền Gemini ở mục 1 và chỉ chạy mô phỏng ở mục 5, bước 3 của prompt cũ, trong phạm vi duy nhất dưới đây. Không chạy lại toàn bộ phiên qua đêm.

> Tôi cho phép bạn kích hoạt và chạy kiểm thử Gemini thật trên phiên bản 15.0.1, tối đa 6 lượt trong 24 giờ, giữ tổng chi phí dưới 0,10 USD. Chỉ sử dụng dữ liệu kiểm thử, không gửi dữ liệu cá nhân.

## Phạm vi được duyệt

- Tự thực hiện một đợt G1–G6 trên Windows PC, Edge headless, nhánh `fix/daw-learning-15-0-1-coach-pc`, mốc `06dfe14`, hợp đồng `15.0.1-text-2`. Kiểm đúng mã 15.0.1 đã nghiệm thu theo `docs/v15.0.1/validation.json`. Chỉ dùng `gemini-3.1-flash-lite`, giá Standard, văn bản. Không đổi model, bật quyền hằng ngày, thay đổi thanh toán, push hay phát hành.
- Sáu lượt là tổng số yêu cầu sinh nội dung thật, tính cả lần lỗi, bị từ chối hoặc mất kết nối sau khi gửi. Mỗi mã ca tối đa một lần. Cộng dồn các lần tiếp tục, không tự gia hạn, không tính lại từ đầu sau 24 giờ. Kiểm tra metadata riêng của công cụ không sinh nội dung. Không chạy đồng thời hai tiến trình live.
- Dùng bộ câu hỏi mặc định và dữ liệu MIDI/WAV tổng hợp của `tools/live15.py`. Chỉ gửi phiếu văn bản cấu trúc đã kiểm tra. Tệp và phép đo thô ở lại máy. Không dùng câu hỏi riêng, bản thu, lịch sử học, thông tin cá nhân, đường dẫn máy hay tệp dự án thật. Khóa `GEMINI_API_KEY` chỉ dùng tại backend để xác thực. Không in, chép hoặc lưu khóa vào báo cáo, frontend hay Git.
- Không thêm công cụ trả phí, tìm kiếm, lưu cache trả phí hoặc API khác. Không thay đổi số dư, sổ quyền, đồng hồ, phiên bản hợp đồng hay giới hạn để vượt kiểm tra.

## Ngân sách trước khi gửi

Đọc `docs/v15/LIVE-GEMINI.md`, `coach/quota15.py`, `coach/teacher15.py` và `tools/live15.py`. Đối chiếu với [giá Google](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite). Với 0,25 USD/triệu token đầu vào văn bản và 1,50 USD/triệu token đầu ra bao gồm suy luận, dự phòng cho 16.000 token vào và 2.048 token ra là **0,007072 USD/lượt**, tức **0,042432 USD/6 lượt**. Đây là ước tính theo token.

Dùng sổ `matrix` mặc định của dự án. Đọc `spent` và `held` cho cả chiến dịch, kể cả hợp đồng cũ. Trước từng lần gửi, yêu cầu `spent + held + dự phòng lượt kế tiếp < 0,10 USD`, đủ hạn mức tháng, còn lượt và còn thời gian. Nếu giá thay đổi làm sai dự toán, số đã chi không xác minh được hoặc xuất hiện khoản treo chưa rõ nguồn gốc, dừng phần live và báo lý do. Không cộng lại số lịch sử trong tài liệu nếu sổ đã tính.

## Trình tự thực hiện

1. Xác minh nhánh, mã runtime, build frontend và phiên bản hợp đồng. Nếu thiếu build thì dựng lại từ mã đã kiểm và đối chiếu trước khi cấp quyền. Không ghi đè thay đổi cục bộ. Không chạy lại toàn bộ bộ kiểm PC, đóng gói hoặc nâng cấp ứng dụng.
2. Tại PowerShell trên PC, đọc sổ và chạy mô phỏng trước. Kiểm từng mã thoát. Nếu 6 ca mô phỏng chưa đạt, dừng trước khi cấp quyền thật.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m tools.live15 --report
& $py -m tools.live15 --dry-run
```

3. Dùng cơ chế chính thức của Studio trên đúng bản nguồn và thư viện mặc định. Mở **AI Coach → Gemini · gia sư → Quyền và chi phí → Duyệt riêng G1–G6**. Có thể tự thao tác giao diện bằng Edge headless. Không bấm duyệt dùng hằng ngày. Nếu quyền đúng đợt còn hiệu lực, giữ hạn gốc. Không mở đợt mới khi quyền của đợt này đã hết hạn. Nếu không có khóa hoặc không thể xác nhận quyền hợp lệ, ghi `LIVE BLOCKED` và nguyên nhân. Không yêu cầu dán khóa vào chat.
4. Đọc lại sổ và kiểm tra model. Chỉ tiếp tục khi `active` đúng, `remaining` dương, metadata `ready`, ngân sách đủ và tiến trình kiểm trả về mã 0.

```powershell
& $py -m tools.live15 --report
& $py -m tools.live15 --preflight
```

5. Với đợt hoàn toàn mới, gửi riêng G1 rồi đọc lại sổ. Nếu đã có ca gửi ở đúng đợt thì bỏ qua lệnh `--run`, đối chiếu biên nhận đã có trước khi tiếp tục.

```powershell
& $py -m tools.live15 --run --cases G1
& $py -m tools.live15 --report
```

6. Chỉ khi G1 hợp lệ, lần lượt thử G2 đến G6 bằng `--resume --cases` kèm **một mã chưa gửi**. Ví dụ dưới đây dùng cho G2. Lặp lại với mã kế tiếp sau khi kiểm tra sổ, hạn và biên nhận. G6 cần G5 đã áp dụng trên cùng build. Không gửi lại ca cũ nếu lệnh trả lỗi hoặc không rõ yêu cầu đã đến Google hay chưa.

```powershell
& $py -m tools.live15 --resume --cases G2
& $py -m tools.live15 --report
```

7. Dừng khi hết lượt, hết thời gian, chạm điều kiện ngân sách, có lỗi xác thực, lỗi mạng, phản hồi không hợp lệ hoặc chuyển sang trả lời cục bộ. Ghi rõ ca trượt và ca chưa chạy. Khi đóng đợt, kể cả khi lỗi, thực hiện **Thu hồi G1–G6** trong khối dọn dẹp và chạy lại `--report` để xác nhận `active=False`. Giữ nguyên quyền sử dụng hằng ngày. Nếu không xác minh được việc thu hồi, báo ngay.

## Bàn giao

Báo cáo ngắn bằng tiếng Việt. Nêu mã đã thử, model thực nhận, thời gian, từng G1–G6, số lần gửi, HTTP, token vào/ra/suy luận, USD ước tính riêng đợt này, tổng của sổ, khoản treo và trạng thái thu hồi. Lưu bằng chứng đã lọc tại thư mục kiểm thử cục bộ. Không công khai nhật ký thô.

Chỉ ghi `LIVE PASS` cho ca có biên nhận Gemini thật với một lần gửi, đúng model và build, HTTP 200, usage đối soát được, đủ sáu trường được áp dụng và hiển thị khớp giao diện. Tách `MOCK PASS`, `FAIL`, `BLOCKED` và `NOT RUN`. Chấm riêng chất lượng hướng dẫn, nhất là suy diễn vượt phép đo ở G5–G6. Sáu ca xác nhận tích hợp chưa đủ để kết luận về toàn bộ năng lực giảng dạy.
