# Thư viện âm thanh 10.0 trên PC

Mở **Studio → Phòng nghe nhạc cụ** để so A/B/X ở mức nhỏ. Trống và phím, bass dùng A làm đối chứng 9.1, B là tiếng mô phỏng mới. Riêng Synth dùng A là tín hiệu sin. Đây là tín hiệu tạo trên máy. Không kèm bản ghi ca sĩ, SoundFont, sample hoặc preset của FL Studio.

[AUDIO_ASSETS.tsv](AUDIO_ASSETS.tsv) liệt kê 193 cấu hình hoặc hàm dựng, gồm 78 cặp trong bài. SHA-256 và kích thước tính trên tệp TypeScript nguồn UTF-8 chuẩn LF. Nhiều tiếng thuộc cùng tệp nên trùng mã kiểm là bình thường. Tệp âm thanh người dùng tải xuống phụ thuộc tham số, không có mã kiểm cố định. Không suy từ bảng này ra quyền phát hành công khai. Chạy `.venv\Scripts\python.exe -m tools.assets10` ở gốc để đối chiếu. Chỉ dùng `--write` sau khi đã rà thay đổi nguồn và quyền. Kiểm tra phần mở rộng tệp độc lập chưa thể phát hiện nội dung nhúng hoặc xác minh quyền tác giả.

| Nhóm | Thiết kế và cách nghe lại | Giới hạn |
|---|---|---|
| 12 pad, 12 bộ | So cùng lực gõ và bộ. Kick và Sub hạ cao độ khác nhau. Snare có dây, Clap dùng nhiều xung. Giữ Hat mở rồi gõ Hat kín để kiểm đuôi. So Rim, Snap, Shaker, Tom, Bell và tiếng điểm theo bộ. | Một số tiếng dùng chung giữa nhiều bộ. Tai người cần phân biệt cả 12 pad trên loa và tai nghe. |
| 11 lựa chọn phím | Thử cùng MIDI 60 ở hai lực gõ, thêm giữ vang, nghe hài cao và đuôi. Có Grand, Upright, Soft, hai phím điện, Organ, Synth Keys, Lo-fi, Music Box, Mallet và sine. | Mô hình hài và xung búa, không có bộ thu nhiều micro, vang cộng hưởng bàn đàn hoặc nửa pedal. |
| 10 bass | Thử MIDI 36, so glide và thêm hài khi nghe loa nhỏ. Gồm Sub, 808, Clean Electric, Finger, Pick, Synth, Pluck, Reese, Warm R&B và Acoustic. | Gợi ý vùng trầm, không đo đáp tuyến đầu ra. |
| 14 preset synth | Thử nguồn sóng và một thông số mỗi lần. So stereo với mono. | Các nhãn guitar, dây, đồng, gỗ và gõ là màu mô phỏng. |
| 17 hướng phối | 1, 4, 8, 16 hoặc 24 ô. MIDI và năm WAV chung đầu, tải từng bè gốc hoặc bản đang nghe. | Bài tập tiết tấu, không đại diện đầy đủ đặc trưng thể loại. |
| 22 bài A/B/X và 15 thao tác giọng | Chọn **Sơ đồ FL Studio và bài nghe**. Chế độ giọng dùng WAV của bạn, gộp mono và đọc hai giây đầu. | Các bài cần hai lượt thu phụ thuộc việc chọn đúng nguồn và căn thời gian. Không suy ra micro hay tự sửa cao độ. |

## Phiếu thẩm định

Nghe cùng thiết bị, ghi cấu hình thiết bị và mức nghe, kiểm tra A/B ở cùng mốc, thử X nhiều lượt rồi dùng **Ghi phiếu nghe cá nhân**. Khi so động học, tắt cân mức. Khi so stereo, nghe cả hai loa rồi thử mono. Điền chín tiêu chí có thể đánh giá và tải JSON cá nhân về máy. Một lần chọn X đúng không xác nhận thành thạo. Hiện chưa có phiếu nghe thực tế được chấp nhận.

## Nghe A/B/X trong bài

Mở F03.02, vào **Nghe thử** rồi chọn **Nghe A**. Giữ mức nhỏ. Sau hai giây, chuyển sang B và nghe lại điểm đổi hợp âm. Sau khi thử X, mở lưới để kiểm nốt Đô từ 60 lên 72. Ở A03.06, đếm năm móc đơn mỗi ô và tìm nhấn thứ hai. Hai ví dụ có thể tải từng bản WAV mono 24 bit 48 kHz cùng MIDI. Đặt hai WAV ở cùng đầu ô trong FL Studio. MIDI lưu nốt và lực gõ, cần chọn tiếng tương ứng khi nhập. Các ví dụ là bài tập ngắn được tổng hợp tại máy.

Trong bước Nghe thử của 212 bài, chọn **Dùng WAV của tôi** nếu có ví dụ hoặc chọn trực tiếp tệp trên máy. So hai mốc cùng tệp hoặc chọn hai bản. Với bài ba tệp và bài sửa, có thể đổi cặp sang A/C hoặc B/C. Chọn đoạn dài 0,25 đến 12 giây và bấm **Mở hai đoạn**. Các nút A và B trên máy nghe ứng với nguồn bên trái và bên phải theo thứ tự đã chọn. Đặt cùng một sự kiện ở hai mốc nếu cần so thời điểm. WAV RIFF mono hoặc stereo từ 8 đến 96 kHz, PCM 16/24/32 bit hoặc float 32 bit. Đoạn nháp không được lưu khi đổi bước. Tệp không đi theo sổ hoặc bản sao lưu.

Cân RMS hạ bản có năng lượng lớn hơn trong toàn đoạn đã mở. Nó không thay thế đánh giá độ lớn bằng tai. Khi học chênh mức, giữ mức gốc. Nếu một đoạn im, kiểm mốc trước khi chỉnh âm lượng. Với hai nguồn cùng tần số lấy mẫu, nếu sau xử lý không còn chênh lệch mẫu trên 0,000001 trong vùng lặp, máy khóa nút trả lời X. Tín hiệu khác nhau vẫn có thể khó phân biệt. Chốt số lượt nghe trước, dùng **Chưa chắc** khi cần. Đổi mốc lặp, cân mức, mono hay tốc độ sẽ đếm lại. Kết quả chỉ dùng trong phiên, không tự xác nhận kỹ năng.
