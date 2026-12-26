# Kiểm kê giáo trình

[LESSON_AUDIT.tsv](LESSON_AUDIT.tsv) ghi từng ID, kỹ năng nền, thời gian, quy định nộp, nhận xét 9.1 và giới hạn. Kiểm đồ thị, bước, phép kiểm, cách hoàn tác, đề và điều kiện. 159 tùy chọn WAV, 70 không dùng, 26 đơn, 89 cặp, 3 bộ ba, 2 sửa sau nộp, 1 thử nghiệm. Chưa coi kiểm cấu trúc là duyệt chuyên môn 10.0.

## Bằng chứng kiểm trên PC cho 350 mã

Dùng hàm verified_log của tools.depth91 để so SHA-256 tệp nhật ký, kết quả thực thi và số dòng đạt với biên nhận. Đối chiếu ID theo tập hợp và thời gian các tệp bài. v10depth đạt 696 ca trên Edge với ba worker. Có đủ 350 ca mở, lưu nháp và 346 ca nộp, tự kiểm, xem đề ôn, khởi động lại. Bộ rc10latest kiểm ba sổ Z01.08, P02.06, A01.10 và luồng riêng từ dự án trống tới portfolio R05.10. Hợp hai tập nộp đúng 350 mã khác nhau. Không cộng lần lặp vào số bài.

Ở rc10edge, Edge mở 350 bài từ gói thử. Tại 960×1080, 70 bài không yêu cầu WAV đã ẩn mục nghe, 212 bài có bước tự đối chiếu và phòng tập chung, 68 bài có lời nhắc và đường dẫn theo mục tiêu. [Danh sách cụ thể](LISTENING_LINKS.tsv) gồm 37 phép A/B, 11 tiếng nhạc cụ, 11 nhiệm vụ giọng với WAV riêng, chín phép thử trên bản phối. Mỗi hàng dùng mã bài, thao tác kiểm và URL nội bộ. Edge đi thực tế đến bốn loại công cụ từ F05.06, P03.05, I04.05 và R04.03. Không khẳng định người học đã thực hiện đủ từng phép nghe.

Trong LESSON_AUDIT.tsv, các cột rà UI, tương tác, Test 10 và nâng âm ghi tình trạng phần mềm. Cột rà nội dung giữ trạng thái theo 9.1. Đã đọc mục tiêu 35 nhóm, kiểm liên kết, mốc nghe và đầu ra bằng chương trình. Cần tiếp tục duyệt nội dung chi tiết và thiết bị cho từng bài với người có chuyên môn. Các cột FL, giáo viên và học viên để trống. Không có cấp chứng nhận tự động.

## Kiểm bổ sung bước nghe

pcEar10 kiểm đường vào của đủ 350 mã trên Edge 960×1080. 68 liên kết riêng giữ nguyên. Trong 212 bài có công cụ đối chiếu ngay trong sổ, 78 bài hiển thị cặp minh họa có hai dạng sóng, thử X và chuyển được sang WAV cá nhân. 134 bài dùng bản thu hay dự án do người học chọn với câu hỏi dự đoán, chỉ dẫn mốc và cách kiểm riêng. Không tạo giọng giả hoặc bản giao thay học viên. 70 bài không hiện bước nghe. [Danh sách các bản xuất và cách kiểm](CONTRASTS.tsv).

Kiểm tự động toàn danh mục xác nhận điều khiển và nội dung được kết nối đúng, không phát và nghe từng bài bằng tai. Các ca riêng có thử phát, xuất WAV/MIDI, chế độ Cạnh FL Studio, đổi cặp, tệp lỗi và hai WAV đã xuất từ FL Studio. Cần kiểm lại trong DAW, đánh giá hướng dẫn thực hành và nghe trên thiết bị thật trước khi duyệt từng bài.

Trên gói v10-listening, winEar10 mở từng bài trong 212 mã trên bằng Edge và nạp hai tệp từ FL Studio. Cả 212 bài chuyển được A/B/X. Đối chiếu số mẫu, tần số, thời điểm bắt đầu và mức đỉnh của 78 cặp ví dụ trong trình duyệt. Hai WAV kiểm chung chỉ xác minh đường phát tín hiệu và khoảng im, không dùng để chấm bài. Chưa chứng minh nội dung từng tệp cá nhân, nghe bằng tai hay các thiết bị âm thanh vật lý.
