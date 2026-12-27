# PC14 · Kiểm tra quyền và chi phí Gemini

**LIVE BLOCKED.** Không có quyền chi cho 14.0. Biên nhận 13 không được dùng lại. Chế độ mặc định ngoại tuyến của đợt thử và pytest không gửi dữ liệu. Hợp đồng 14 chỉ bật trong tiến trình chiến dịch riêng. Bật DAW_LESSON14 đơn lẻ không cấp quyền gọi. Không chỉnh cài đặt nhà cung cấp cá nhân.

## Thử trên máy

Trong PowerShell ở thư mục dự án, sau khi build frontend bằng npm.cmd --prefix frontend run build

```powershell
.\.venv\Scripts\python.exe -m tools.live14 --report
.\.venv\Scripts\python.exe -m tools.live14 --dry-run
```

Report chỉ đọc SQLite. Dry-run dùng thư mục tạm, sổ riêng, Edge headless và HTTP MockTransport. Dòng PASS ở chế độ mock chỉ chứng minh kiểm tra hợp đồng và DOM. Không có hóa đơn thật. Cờ --run dành cho tiếp tục chiến dịch đã được chủ máy duyệt. Đề xuất riêng cho chủ máy, chưa chạy và không đưa vào CI, là đối số `--approve-and-run PC14-H1-H6-6calls-USD0.10` của tools.live14. Cần kiểm lại giá, model, quyền sử dụng và bản dựng khóa ngay trước khi cân nhắc cấp phép. Không chạy tự động khi có key.

Theo [bảng giá Gemini Helium](https://aistudio.google.com/docs/pricing#gemini-helium) đối chiếu 27/12/2026, mức tính dự phòng đầu vào 1,50 USD và đầu ra kể cả suy luận 7,50 USD mỗi triệu token. Trần yêu cầu 6.800 token vào (ước lượng chặn theo byte gồm schema và dự phòng), 832 token ra. Dự phòng 0,01644 USD/lượt, tối đa sáu lượt 0,09864 USD, chịu thêm hạn mức tháng thấp hơn. Đây là trần nội bộ, không thay thế hóa đơn. Khi không có usage xác thực, giữ nguyên khoản dự phòng. Không tự gọi lại. Khóa duy nhất theo mã ca và mã yêu cầu trong transaction BEGIN IMMEDIATE. Ràng buộc model, epoch, chiến dịch, revision và digest trước khi gửi. Kiểm tra lại trạng thái nguồn ngay khi nhận.

|Tình huống|Ngoại tuyến|13.1|14.0 thử nội bộ|
|---|---|---|---|
|H1 hỏi ý kiến|Giữ bản 88 BPM|Chặn sửa khi tư vấn sau fix|Giữ tại máy|
|H2 dài hơn và lực nhẹ hơn|Kéo phải, hạ cột lực|Chọn chiến lược hữu hạn|Gắn từng thao tác với dữ kiện, chọn thứ tự, bài thử, giải thích và câu tự kiểm|
|H3 loại plugin|Hỏi công cụ thay thế|Thiếu bằng chứng|Giữ tại máy|
|H4 MIDI|Ô sau xa, ô đầu gần hơn|Giữ cả hai chiều|Giữ cả hai ô và cách tự kiểm độc lập|
|H5 hai WAV kiểm chuẩn|Đỉnh phổ hai bản 440 Hz|Dữ kiện số|Đối chiếu từng nguồn, giới hạn và chuyển bài|
|H6 chưa có WAV|Xin dữ liệu|Không có số liệu|Giữ tại máy|

Bảng mô tả hành vi thiết kế và dry-run v14. Chưa có so sánh chất lượng live giữa hai phiên bản trên cùng đầu vào. Câu chữ tự do bị giới hạn ở tổ hợp đã kiểm chứng để tránh bịa hướng, số đo và menu. Chưa có thẩm định sư phạm độc lập.
