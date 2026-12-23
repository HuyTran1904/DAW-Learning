# Nguồn bài và cách ly 5.3

Chạy trong PowerShell ở thư mục gốc, dùng môi trường ứng dụng độc lập.

```powershell
.venv/Scripts/python -m tools.road40 5.3 intake probe tools.corpus53
.venv/Scripts/python -m tools.road40 5.3 controls probe tools.fixtures53
```

Trong thư mục kết quả của intake, review/records.json kiểm kê theo cặp ID và section, review/queue.json ghi một lý do cho mỗi hàng, manifest.json lưu checksum. Mở review/review.html ngoại tuyến. Thử nghiệm dùng chỉ mục FTS5 trong thư mục riêng có kiểm checksum, cache và rollback. Thu hồi trong bản nhập này chỉ tác động tới chỉ mục cách ly. Không ghi lên thư viện người học.

Lượt review53 có 510 chương với 509 ID, 398 URL và 508 bài tập. Đối chiếu lại ba mục trong hướng dẫn Image-Line về [mốc Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm), [tạo Automation Clip](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_automationclip.htm) và [phạm vi xuất Song](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm). 507 mục khác chưa được đối chiếu lại đợt này. Chưa xác nhận phiên bản FL cụ thể.

374 đề xuất lấy từ các bài tập do Codex soạn sẵn trong dự án, không phải 374 bài mới. 72 FL, 73 hòa âm, 167 sản xuất, 62 mix. 120 mục ngoài phạm vi, 14 cần kiểm tra riêng tư, 2 thiếu nguồn bài tự soạn. Một tác giả và một dự án liên thông nên không thể tạo ba tập độc lập. Chưa đạt phân bổ về sửa bài và hội thoại. Không có dữ liệu học viên. Chưa có quyền train hoặc chuyển đi.

Phiếu quyết định JSON có item, digest từ trang duyệt, role (teacher hoặc owner), reviewer (mã ẩn danh), verdict (accept, reject, revoke), reason, day theo ISO và version 5.3.1. Dùng `.venv/Scripts/python -m tools.corpus53 --folder <đường-dẫn-review> --decision <phiếu.json>`. Ghi nhận theo từng revision. Chấp nhận trên phiếu chưa cấp quyền pháp lý. Thu hồi chặn sử dụng lại, đánh dấu nguồn liên quan và trả về base. Không có adapter đã phát hành. Chưa xuất JSONL.

Ba cặp MIDI/WAV tổng hợp là đối chứng độc lập. Giá trị chờ là bass trễ 25 ms, lực hat chẵn từ 89 xuống 42 và nốt cao nhất từ 60 lên 64. Kiểm tra MIDI đã ghi, thời lượng, biên độ và RMS của WAV. Mỗi cặp cần nghe đảo nhãn để quyết định nghệ thuật. Không tính vào 12 bài pilot.
