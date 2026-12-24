# STATUS · DAW Learning 8 PC

## 7.0.1 · Đo trước sửa · từ 8b1b27f

8b1b27f, v4 khớp 4edfd16141fdaedf8808e019d9fff75c980c36faa979de8e9cc2ec03f881cb93 sau BEGIN IMMEDIATE, backup8, restore8, check8. queue8 có 500 phiếu chờ, một nhóm, 0 train/dev/test.

## 7.0.1 · Sửa lỗi đã tái hiện · từ 8b1b27f

Đã tách lượt nghe tạm khỏi phiên bản đã lưu, sửa phủ định, phép lịch sự, thay đổi nhiều bước, nhãn hợp âm và duyệt các nốt clap xấu đi. Kiểm nhãn sau chuyển A/B bổ sung ở 7.4.

## 7.1 · Bài học có nguồn · từ 510acc0

AI mặc định tắt. Khi bật, giao diện dùng CPU mặc định, hiển thị trường được áp dụng và lỗi ngoại tuyến.

## 7.2 · Ý định và ngữ cảnh · từ 74bf6d4

Mở rộng hợp đồng bước có revision, chỉ cho model đề xuất nghe lại hoặc giải thích trong phạm vi vòng hiện tại. Sửa lệnh gián tiếp, giữ bản trước, nghe riêng lớp và hoàn tác. Bộ tự soạn 40 họ × 3 bối cảnh, chưa kiểm độc lập.

## 7.3 · Tìm nguồn · từ 0d1b2d6

FTS5 đạt ngưỡng bộ mở. Phiếu claims73 609 trường và panel73b 35 bài, 24 câu FL chưa ký. Chưa kiểm định kín.

## 7.4 · Chín bài nghe · từ 9baca11

Câu hỏi từ vùng thay đổi, lời giải sau lựa chọn và chặn lộ MIDI khi nghe mù. Kiểm hiển thị C, C7 rồi D7 sau đổi giọng. Thẩm định âm nhạc bởi giáo viên BLOCKED.

## 7.5 · Ba bài nộp MIDI · từ 92c35ea

Trang Làm bài có ba rubric theo mục tiêu. Dùng mẫu có sẵn, đọc tệp và nghe từng ô. Chưa kiểm FL reimport. Chỉ so đúng bốn ô và kênh của bài. Chưa nhận dạng 808 từ âm thanh.

## 7.6 · Hỏi lại và chấm qua lần nộp · từ fe626c4

Edge dùng Qwen 4B CPU cho ba mục tiêu. Phản hồi chọn ID đo và thao tác nghe, ghép số từ server. Tự chọn lưu lịch ôn tối đa 12 lượt trên cùng trình duyệt. Không dùng train, không XP. Hiệu quả học BLOCKED.

## 7.7 · Sàng lọc lô đầu · từ 508d026

Train/dev/test 0/0/0. Cả 500 bản thiếu quyền, owner, teacher. Một nhóm, thiếu ít nhất hai nhóm mỗi task. Tạo desk77b, phiếu mở lại và research77, không nhập lại GMD.

## 7.8 · Cổng snapshot và tải · từ 9bc4464

Chặn lệch phiên bản, số lượng, ID trùng, sai split hoặc hết hạn khi ghi và đọc. Dữ liệu thật 0/0/0. Không huấn luyện, không chi phí.

## 7.9–8.0 · Đang chạy · từ 2a22be0

Đã khóa 60 ca theo digest 8ff1c2c4, đầu ra 4 chế độ tách biệt. Nhánh feature/daw-learning-8-teacher-pc. Chưa chốt phiên bản kiểm định.

## 7.9 · Khóa đề trước suy luận · từ 2a22be0

Khóa 8ff1c2c4 gồm 20 intent, 20 bài giảng, 20 bài đo. A ngoại tuyến, B 0,5B, C 4B, D lỗi tách riêng. Chấm mù và hiệu quả học viên chờ người độc lập.

## 8.0 · Ứng viên beta · từ b2d0143

Đối chứng ade79a 240 lượt. B dùng 44/52, C dùng 50/52, 0 sửa đúng thêm, 0 làm sai thêm. Giữ ngoại tuyến mặc định. Tách khóa theo catalog và thuật toán, kiểm biên nhận theo ứng viên.

## 8.0 · Hồi quy mở · từ 1a53f94

Giữ commit ứng viên 1a53f94. Không sửa code trong khi các lượt kiểm định đang chạy.

## 8.0 · Sửa hồi quy nghe mù · từ 1a53f94

Phát hiện lời nhắc phía trên hiển thị mốc 20/70 ms khi giấu đáp án. Thay bằng hướng dẫn trung tính trong toàn bộ lượt nghe mù. Không sửa test hay tăng timeout.

## 8.0 · Ứng viên c845f42 · từ c845f42

Kiểm lại toàn bộ bằng thư mục thử mới sau khi sửa lỗi che mốc nghe.

## 8.0 beta · Chốt c845f42 · từ c845f42

7 PASS, 1 FAIL truy xuất kín, 7 BLOCKED. Train/dev/test 0/0/0, 500 chờ, không thuê GPU, 0 đồng. Đã lưu bảng kiểm và khóa. Không phát hành chính thức.
