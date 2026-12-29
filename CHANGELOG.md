## 15.0.1 · Ứng viên Windows PC
- Giữ tiêu điểm trên nút xác nhận khi chuyển nhanh bằng bàn phím. Với cặp WAV cùng dạng sóng hoặc quá yếu, giới hạn từ vựng ngay khi tạo câu và kiểm nghĩa trước khi hiển thị. [Bản sửa sau text-5](docs/v15.0.1/WAV-AFTER-TEXT-5.md) mới được kiểm ngoại tuyến.
- Bài lực trống tự kiểm điểm nhấn. Mỗi đầu nốt MIDI cho biết A hay B sát lưới hơn, kể cả khi khoảng cách bằng nhau. Coach chặn suy diễn pha từ vị trí nốt.
- Khi nghe hai bản WAV chỉ khác mức, Coach hiểu thêm các cụm tiếng Việt về so sánh công bằng và chặn kết luận thiếu căn cứ. Lượt giảng lại tập trung vào cùng mốc. Nếu lời giảng bị loại, thẻ ngoại tuyến gợi ý cách tự kiểm theo dữ kiện.
- Bài bỏ chọn trong Piano roll hướng dẫn giữ Ctrl và nhấp vùng trống. Khi chưa có bản thu, Coach hướng dẫn kiểm tra giả thuyết kick và bass che nhau.
- So MIDI theo từng ô nhịp, phân biệt hướng dịch thật và khoảng cách tới đường lưới gần nhất.
- Chẩn đoán từ chối lời giảng theo trường, giữ riêng dữ liệu và kiểm tra biên nhận khi giảng lại. Xem [kết quả kiểm sau sửa](docs/v15.0.1/POST-LIVE.md).
- Chuyển Pattern đúng chiều, hỏi lại khi chưa rõ, giữ nháp khi hủy. Gõ câu hỏi tiếp và bấm nút dùng chung phiên.
- Bài Trap cần xác nhận ánh xạ trước khi chấm lực. Phiếu và thẻ cùng chỉ ra nốt bị đổi ngoài mục tiêu. WAV chỉ khác mức có giới hạn riêng cho cả sáu trường giảng.
- Kiểm đủ các tình huống chuyển bài và dừng trước khi chạy Edge nếu bước tiền kiểm gặp lỗi.
- Coach phân biệt hủy toàn bộ và giữ một kênh. Phiếu xem trước hỗ trợ hai lượt hỏi tiếp trong cùng phiên, mỗi lượt xác nhận riêng.
- Thẻ WAV giới hạn nhận xét khi chỉ khác mức. Thẻ MIDI dùng cùng vị trí chính với danh sách nốt. Quantizer phân biệt vùng tác động và mức dịch.
- Studio có ba bài A/B/C và cách tập bằng tay. Sổ lưu lượt tự khai riêng, không tự chấm thành thạo.
- Bộ kiểm PC có bốn nhóm nhanh, đo thời gian và đối chiếu danh sách ca cho từng cấu hình. Xem docs/v15.0.1/REVIEW.md để biết giới hạn nghiệm thu.

## 15.0 · Ứng viên PC
- Ý định từng kênh, so WAV theo sai số lượng tử, kiểm A/B MIDI từng vị trí.
- Lời giảng Gemini có xem trước, xác nhận, hạn mức, thu hồi và chế độ dự phòng.
- Sổ học schema 2 tương thích 14, giữ riêng bộ nhớ ngắn và quyền chia sẻ.

# Nhật ký thay đổi

## 14.0 · Ứng viên PC ngoại tuyến

- Làm rõ phạm vi điều khiển FL Studio, tách hỏi ý kiến, nghe tạm và áp dụng. Khóa preview theo phiên.
- Bổ sung từ vựng tìm bài và bài tự kiểm từ nguồn đã xác minh. Hỏi lại khi thiếu WAV, MIDI hoặc stem phù hợp.
- Đo cục bộ, cân mức A/B, đọc nhịp và pedal. Hẹn ôn theo số đo, giữ riêng buổi bị lỡ. Sổ cũ được sao lưu trước lần ghi đầu tiên.
- Giữ nguyên 350 bài. Chưa bật mặc định Graph, Agent hay Gemini 14.

## 10.0 · Bản phát triển trên PC

- Gói sao lưu ZIP v1 giữ cả lịch sử lớp và sổ dự án. Có xem trước và khôi phục sang thư viện riêng. Tệp SQLite đơn cũ được cảnh báo nếu không mang theo sổ.
- Hôm nay ưu tiên bài trong sổ và hạn ôn. Lộ trình FL Studio bắt đầu ở Z01.01. Giữ 350 ID, sổ đầy đủ và 65 kỹ năng. Sửa nhãn biến mất, cảnh báo ở ngoài cửa sổ và hành vi rời trang khi đang lưu.
- Studio có phòng nghe A/B/X, 12 bộ trống, phím, bass, synth, phối năm bè và xuất WAV 24 bit. Thêm sơ đồ thao tác FL Studio và đối chiếu bản thu cục bộ. Giữ tín hiệu chuẩn để dạy và đánh giá.
- Tách tải một số màn hình và kết xuất nền. Bổ sung kiểm âm, kiểm kê học liệu, kiểm thử Edge và kiểm bản cài Windows.

Xem [nhật ký triển khai](docs/v10/PROGRESS.md), [nghiệm thu](docs/v10/ACCEPTANCE.md) và [hướng dẫn dữ liệu](docs/v10/MIGRATION.md). Chưa phát hành.

[Kết quả kiểm thử Windows](docs/v10/TEST_RESULTS.md) và [20 ảnh giao diện](docs/v10/screenshots/README.md).
