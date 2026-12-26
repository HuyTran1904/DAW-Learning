# Kiểm âm kỹ thuật

Ở Studio → Phân tích, gõ “Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM”. So A/B Nghe hòa âm để kiểm độ ngân chung, rồi chọn Xếp bè, Nốt màu, Rải hợp âm. Đổi Trap thử Cụm hi-hat, Nhấn nhẹ và Khoảng trống. Đổi Modern Pop thử Điểm vào hook, Đón phách, Chừa chỗ. Tua ô 4, bật lặp và chuyển A/B. Có thể nghe riêng, nghe mù hoặc tải cả hai MIDI. Các ứng dụng giao thoa là gợi ý nghe thử.

Ba nền kiểm ở tests/test_style66.py, chín bài mỗi nền. So sự kiện PPQ 480 từng nốt, kênh, velocity, nốt tắt, không treo, sai số 10 µs so với tempo MIDI đã làm tròn và dưới một sample WAV mono float 16 kHz. Kiểm tín hiệu đầu, đuôi, đỉnh ≤0,91, độ tương quan với bản dựng, RMS có trọng số K lệch dưới 0,05 dB. Đây là so sánh năng lượng toàn đoạn, thiếu gate và true peak. Chưa kết luận bằng tai, đặc biệt với đoạn ngắn. Thử nghe riêng và đổi thứ tự. Cần người thẩm định kiểm lại cả cảm nhận và cách giải thích.

Đo quãng di chuyển tổng ba bè trên, giữ bass, kiểm hai onset hi-hat mới cuối ô và PCM sau phần thay đổi. Kiểm bổ sung độ dài khoảng trống trên Piano roll. Mẫu trên 32 giây chỉ lấy các ô nguyên, tối đa 16. Không áp dụng nhãn phong cách cho bài chung.
