# Kho v4 · BLOCKED

Có 636 ứng viên vật lý, gồm 500 bản chờ, 120 ngoài phạm vi, 14 cần kiểm riêng tư và 2 thiếu nguồn. Có 1.408 bản ghi nguồn. Trong 500 bản chờ có 24 intent, 424 teaching và 52 review, một nhóm liên thông. Cả 500 thiếu bằng chứng quyền, owner và teacher. Có 318 bản chưa xác định thể loại. Chưa có đánh giá đủ điều kiện để ước lượng tỷ lệ duyệt hoặc thời gian thu thập.

Train/dev/test 0/0/0. Cần thêm tối thiểu hai nhóm độc lập cho mỗi nhiệm vụ. Lô đầu thiếu 20/60/20 train. Mốc cuối thiếu 10.000/30.000/10.000 train, 6.250 dev và 6.250 test. Giao giữa từng task và 17 chủ đề đã xác minh đều bằng 0. Xem DATA-STATUS.json để đối chiếu các chỉ tiêu, trạng thái loại trừ và lý do phụ chồng lấn. Không quy đổi phiếu, phép đo hay dòng thử tải thành đơn vị đã duyệt.

## Tải kỹ thuật · 1a53f94 · scale80 6f1402

| Dòng fixture | Toàn luồng, giây | Dòng/giây toàn luồng | Đỉnh MiB | Đĩa MiB | Digest đầu |
|---:|---:|---:|---:|---:|---|
| 1000 | 0.57 | 1747.5 | 49.9 | 8.2 | 81a8f6751f22 |
| 10000 | 2.70 | 3703.2 | 63.7 | 79.4 | ebb0b040cc94 |
| 50000 | 12.85 | 3891.3 | 99.6 | 396.7 | 440221eb814d |
| 62500 | 19.28 | 3241.0 | 107.5 | 496.0 | 3294787a236e |

Các lượt đều ghi 0 khi nhập lặp, phục hồi được và chặn bản hỏng, hết đĩa mô phỏng. Tốc độ tính trên số dòng đầu vào duy nhất chia cho toàn bộ thời gian bài thử. Không dùng làm dự báo tốc độ train.

project78 chiếu 126 bản thảo nguyên tác (24 intent, 50 teaching, 52 review). Kiểm tokenizer trên tệp cục bộ, giới hạn 1024, không nạp model 8B. Mốc dài nhất lần lượt 317, 317, 321 token cho 0,5B, 4B, 8B. Đây là kiểm tra bản thảo, số token đủ duyệt train vẫn bằng 0. dry78 bị chặn do thiếu dữ liệu và bằng chứng trainer.
