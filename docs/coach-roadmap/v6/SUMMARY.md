# DAW Learning PC · bàn giao 5.7.1 đến 6.4

**Giữ bản beta ngoại tuyến. Không thuê GPU.** Bản ứng dụng đã qua kiểm thử PC. Còn thiếu 50.000 mẫu train đủ điều kiện. Kiểm định truy xuất kín trượt. Tổng chi dịch vụ 0 đồng.

| Mốc | Đã kiểm | Giới hạn |
|---|---|---|
| 5.7.1 | 9b91423 và f63b964. R01–R12, giữ trạng thái vòng, A/B, MIDI, WAV và sửa hồi quy phân loại | Mẫu tổng hợp, không suy ra chất lượng chơi của học viên |
| 5.8 | c65afb4. 136/136 ở bốn cấu hình sau sửa. 40 hội thoại, 16 đối chứng | Quy tắc xử lý toàn bộ lượt cuối. Chưa có lợi ích thực của model phân loại |
| 5.9 | 4a3a771. 62.500 dòng thử tải, 32 phần, khôi phục trùng fingerprint, nhập lại ghi 0 | Dữ liệu tải không tính vào train. Chưa chứng minh bắt mọi bản dịch hoặc diễn đạt lại |
| 6.0 | f145e27. 454 bản thảo cũ + 46 mới. 511 dòng metadata nguồn | 500 bản thảo cùng tác giả. Một nhóm, thiếu tối thiểu hai nhóm mỗi task. Dừng tăng lô theo quy định |
| 6.1 | b7b1353. Duyệt trên Edge, nghe 8 WAV tắt tiếng, chặn xuất khi thiếu quyền, đọc lại quyền và thu hồi | Chưa nhận phiếu người thật. Mã ẩn danh cần được xác minh độc lập |
| 6.2 | b5f960a. Tokenizer ba base, forward CPU thật, 8B dùng thêm đĩa. 126 bản thảo chỉ để đo độ dài | Chưa có pilot 4B hoặc 8B, so adapter, huấn luyện thật hay đánh giá chuyên môn |
| 6.3 | bd2236b. Tiny 12 bước, ngắt 6, tiếp tục Linux CPU trong Docker không mạng, nạp lại trên Windows | Chưa có quyền chuyển, giá và tốc độ GPU 24 GB. Không có dịch vụ thuê |
| 6.4 | a2089c7 khóa ứng viên. b226611 sửa tổng hợp và chạy lại bộ mở | Hai kiểm định kín trượt. Giữ kết quả gốc. Không xem ca để chỉnh câu trả lời |

## Phân bổ thực tế

| Task | Chờ quyền và duyệt | Train | Dev độc lập | Test độc lập | Chỉ tiêu train |
|---|---:|---:|---:|---:|---:|
| Intent | 24 | 0 | 0 | 0 | 10.000 |
| Teaching | 424 | 0 | 0 | 0 | 30.000 |
| Review | 52 | 0 | 0 | 0 | 10.000 |
| Tổng | 500 | 0 | 0 | 0 | 50.000 |

Ba nguyên nhân thiếu quyền, thiếu xác nhận chủ quyền, thiếu nhận xét chuyên môn cùng áp dụng cho 500 mục, không cộng ba lần. 120 mục ngoài phạm vi, 14 cần kiểm riêng tư và 2 thiếu xuất xứ nằm ngoài 500. 318 mục cũ còn thiếu thể loại. Chưa có cơ sở tăng lên 2.000. Duyệt thật 0/35 bài, 0/24 câu FL Studio. Bài học viên đồng ý kiểm tra 0/12. Chưa có dữ liệu về thực hành lại hôm sau.

## Truy xuất FTS5

| Bộ | Hit@1 | Hit@3 | MRR@5 | Kết quả |
|---|---:|---:|---:|---|
| Dev chung | 150/150 | 150/150 | 1,0000 | PASS |
| Dev FL Studio | 149/150 | 149/150 | 0,9933 | PASS |
| Kín chung | 128/150 | 140/150 | 0,8911 | FAIL MRR |
| Kín FL Studio | 126/150 | 139/150 | 0,8811 | FAIL Hit@1 và MRR |

Ngưỡng Hit@1 85%, Hit@3 92%, MRR@5 0,90. Không lệch thứ hạng, nguồn hoặc câu trả lời khi phát lại. Kết quả kín bằng mốc cũ. Không coi hai phép lọc DAW trên cùng ngân hàng kiểm tra là 300 câu độc lập. Đây là đánh giá truy xuất. Không tính vào dev/test của kho training. Chưa có đánh giá độc lập mức hỗ trợ của nguồn cho từng phát biểu.

## Chứng cứ và thao tác

- Mã đã kiểm b226611 trên nhánh feature/daw-learning-6-teacher-pc. Các tệp tài liệu bàn giao sau đó không đổi ứng dụng. Chạy `.\start-v2.cmd` trên PC. Giao diện giữ nhãn 5.7 beta. Xem [điều kiện và rollback](GPU-READINESS.md).
- Bằng chứng cục bộ trong .local-grading/road40/6.4. Lấy lượt mới nhất theo thời gian, xem run.json, head.txt và steps.jsonl. Kết quả cuối trong 20261223-202809-552855-reportFix64 và 20261223-202818-9caba2-blocked64. Lượt cũ state64 và gate64 có lỗi G02, không dùng hai báo cáo cũ để nhận diện base.
- [Hướng dẫn kiểm kho](DATA.md), [duyệt](REVIEW.md), [đo ba base](TRAINER.md), [diễn tập gói](RUNBOOK.md), [nhật ký QA](QA-REPORT.md) và [việc còn lại](NEXT.md).
