# Sổ lỗi PC

| Phạm vi | Tình trạng | Cách kiểm tra lại và giới hạn |
| --- | --- | --- |
| Hồ sơ, dự án, tệp, yêu cầu cũ | Đã sửa | isolation-pc và coach-storage-pc. Kiểm tra cả hai tab. Không suy rộng sang đồng bộ thiết bị. |
| Mất MIDI khi đổi genre | Đã sửa | Thay R&B bằng Trap sau khi nộp. Giữ số đo, thay gợi ý. |
| Nhảy sai đoạn | Đã sửa các mẫu đã biết | test_scope35 so mốc nghe, WAV và quan sát. Hai mốc rời cần hỏi lại. Ô nhịp văn bản chỉ dùng tempo cố định. |
| Event cùng tick | Đã sửa | test_music35 đảo thứ tự và kiểm tra pedal. Tên hợp âm chỉ là khả năng theo các nốt đang vang. |
| Tên thể loại và mục tiêu | Đã sửa các mẫu đã biết | test_scope35, test_music35, test_grade_cases. Không thay tham số vật lý theo tên quốc gia. |
| Nhãn bị cắt, khung lịch sử đè lên nội dung | Đã sửa | workspace35 kiểm tra elementFromPoint. Mở ảnh preview/live1366.png. |
| Nhầm chuẩn BS.1770 với thời gian | Đã sửa | Hai lỗi test và holdout trước sửa. Xem probe35 và test_scope35. |
| Nhiều sai khác trong cùng một bản MIDI | Đã thêm so velocity | compositeRed 30 lỗi trước sửa. Lực nhấn không quyết định chắc chắn âm lượng. |
| Truy xuất tiếng Việt tự nhiên | FAIL | complete35/held.json. Cần thêm đánh giá độc lập sau các lần thay đổi. |
| Hủy lượt suy luận | IN_PROGRESS | Đã chặn giao diện nhận phản hồi muộn. Chưa có tín hiệu hủy tới tiến trình Ollama. |
| Nhận xét học thuật | BLOCKED | Chưa có thẩm định bởi giáo viên hoặc người mới học thực tế. |


- Kiểm tra hủy sau đợt sửa kết nối · tools.live_cancel35 quan sát socket của đúng worker đóng sau 656 ms, lượt tiếp trả Qwen và hai nguồn. Không có tín hiệu xác nhận thời điểm mô hình giải phóng CPU.
- Khởi động bản cũ · prepare kiểm tra tính toàn vẹn, cập nhật khi đổi từ vựng và tôn trọng rollback được ghim từ bản này.

## P5 · Trùng mã tài liệu

Hỏi về Ableton Simpler rồi hỏi vì sao đã trả lời từ Operator. Cả hai có cùng ID live-instruments. Phân giải mục theo cặp ID và section trong coach/knowledge.py. Nếu khóa cũ không duy nhất thì yêu cầu hỏi lại, áp dụng thu hồi như cũ. sectionRed 4 ca lỗi gồm hai lỗi truy xuất Web Audio, sectionGreen 39/39. sectionPreview/live.log xác nhận Simpler ở cả hai lượt qua Edge.
