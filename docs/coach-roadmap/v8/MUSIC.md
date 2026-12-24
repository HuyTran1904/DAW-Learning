# Phạm vi nghe và đo

Chín bài phối dùng cặp Score hiện có. Lời giải suy từ tập sự kiện thay đổi. Lượt music74 kiểm 45 cấu hình giọng trưởng và thứ, dấu thăng và giáng, 2, 3, 4, 8 ô và mẫu cắt từ yêu cầu 32 ô. Đọc SMF độc lập qua mido, PCM qua soundfile. Kiểm cả cuối nốt, độ dài WAV bằng số mẫu làm tròn, sai khác tối đa 2e-6 ngoài các nốt thay đổi sau bù hệ số. K-weighted RMS chỉ là đại lượng so gần đúng trên đoạn ngắn. Chưa thẩm định cảm nhận.

## Bài nộp MIDI

Tải đề và đích trong Làm bài theo phong cách. Xác nhận nốt đầu, kênh, nhịp 4/4, 120 BPM riêng. Giữ nguyên bass trên kênh 2. Chỉ so bốn ô, PPQ dương quy đổi gần nhất về 480 tick, sai số tối đa 0,5 tick mỗi mốc. Bản B được so cùng ID của A. Có thể nghe lại từng ô. Từ chối dữ liệu thiếu, sustain, pitch bend, sai nền hoặc bản không căn được.

- R&B ghép ba bè theo cao độ tăng dần từng ô, xử lý đảo theo thứ tự mới. So số bán âm có dấu với mẫu đích, nốt chung và bước đi từ ô trước. Kiểm tăng quãng tám bè trên ở ô 3 rồi trả về. Không định giá sáng tạo.
- Trap đếm onset khác lưới, hi-hat 42 kênh 10. Phách 4 cuối có các mốc 0, 120, 240, 360. Xem velocity và khoảng nghỉ. Kiểm chia ba riêng bằng test, bản đích giao diện là chia bốn. Chưa có 808 tách và xác nhận.
- Pop đánh dấu lần hai của hợp âm trong ô 4. Từ tick 960 về 720 sớm 250 ms. Phải giữ ba ô đầu để tránh lệch toàn bài.

Chưa chạy vòng xuất lại trong FL. Dữ liệu kiểm phần mềm không đại diện cho học viên.
