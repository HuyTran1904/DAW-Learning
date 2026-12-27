# Quay lại cấu hình cũ

1. Lưu bài và chọn nhà cung cấp ngoại tuyến trong Hồ sơ. Tắt gợi ý và lưu sổ nếu không muốn sử dụng. Xuất sổ JSON riêng và backup thư viện theo [hướng dẫn](../v10/MIGRATION.md). Dừng đúng máy chủ trước khi sao chép SQLite. Không dùng bản sao của sổ chi phí để gọi Gemini.
2. Trong PowerShell đang khởi chạy dùng `Remove-Item Env:DAW_GRAPH12,Env:DAW_AGENT12,Env:DAW_LESSON13 -ErrorAction SilentlyContinue`. Chạy lại start-v2.cmd. Việc này trả về tra cứu thường và hợp đồng cũ, vẫn giữ sửa lỗi của bản 13.
3. Để khôi phục graph trên bản sao, dùng `.\.venv\Scripts\python.exe -m coach.graph12 --activate HASH` với snapshot đã lưu cho đúng phiên bản KB. Không dùng lại khi KB hoặc quyền đã thay đổi. Chạy lại `python -m coach.graph12` nếu cần dựng mới. course13.select chỉ nhận snapshot khớp giáo trình hiện tại. Đổi lại bản mã cùng giáo trình nếu phục hồi snapshot cũ.
4. Để thử bản 12 nguyên gốc, dùng thư mục riêng ở 6398bd0, thư viện bản sao và chế độ ngoại tuyến. Phiên bản 12 bỏ qua tệp .practice13.sqlite3. Không ghi đè bản đang học. Bản sao nguyên sổ SQLite lúc đã dừng giữ đủ lịch sử. JSON nhập lại chỉ dùng tham khảo. Xóa kỹ năng hoặc cả sổ từ UI, tránh nạp lại bản sao cũ.
5. Giữ nguyên sổ .coach11.sqlite3 có lịch sử và khoản dự phòng. Không phục hồi hạn mức từ bản cũ hay chạy lại các ca thật đã dùng. Thiếu quyền thì giữ offline.

Một số tuyến đã đổi đích thực hành, ví dụ Velocity vào F04.02, Swing vào P02.03. Đường có đích cũ không được dùng để suy ra bài mới. Sau khi nâng từ bản cũ và sao lưu, chạy `python -m coach.graph12` trên bản sao kho khi muốn thử Graph. Muốn quay lại snapshot trước đó, dùng lại mã và kho đi cùng snapshot.
