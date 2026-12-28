# Kiến trúc PC15

React lấy kết quả trước qua /mix-coach hoặc /inspect14. X-Teacher15 preview chỉ tạo phiếu trong RAM. /teacher15/send nhận ID phiếu và epoch, không nhận lời nhắc, model, giá hay bằng chứng do trình duyệt dựng lại. /teacher15/follow giữ revision khi cần cách giải thích khác. Server lấy lại quyền nguồn, giữ chi phí bằng giao dịch BEGIN IMMEDIATE, gọi đúng một lần, kiểm schema, từng mảng dữ kiện và phiên bản trước khi hiển thị. Hạn mức ngày và kiểm thử dùng chung tổng tháng theo thư viện. Không tự thử lại.

Các tệp chính gồm coach/clauses14, api/drums15, api/windows14, coach/focus15, coach/teacher15, coach/quota15, api/teacher15 và frontend/src/Teacher15. Phép đo tách khỏi React. Text model có giới hạn từ vựng, không chứng minh đúng ngữ nghĩa với mọi câu. Câu trả lời kỹ thuật lấy từ nguồn local. Chưa khẳng định hiệu quả dạy học.

Đối chiếu MIDI đòi hỏi cùng PPQ, tempo, nhịp, thứ tự phím, kênh, phách và không vượt nửa bước 1/16. Không ghép khi thiếu điều kiện. WAV dùng phần dư chuẩn hóa RMS với biên phụ thuộc lượng tử và số mẫu, chặn đột biến cục bộ và báo chưa chắc khi tín hiệu yếu.
