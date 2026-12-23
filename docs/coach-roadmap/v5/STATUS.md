# STATUS · PC 5.x

## Kết luận mới nhất · 23/12/2026 · 5.7 beta

[Kiến trúc và phục hồi](ARCHITECTURE.md) · [Kiểm thử](QA-REPORT.md) · [Tiếp tục](NEXT.md). Các mục ghi theo SHA bên dưới là lịch sử từng thời điểm.

Mốc | Bằng chứng hiện có | Còn thiếu
---|---|---
5.0 | Bảo vệ ghi chú, lựa chọn CPU, rà đủ 35 bài. 14 bài dùng 13 cặp, 21 bài tự làm. | 0/35 được người thật duyệt. Xem [LABS](LABS.md).
5.1 | Đo ngoại tuyến, 0.5B, 4B và 8B. 4B có giám sát đạt 82/82 trạng thái hoặc nguồn, 9/17 phân loại riêng. | Chưa xác nhận chất lượng giảng, chưa chọn model mới. Xem [MODELS](MODELS.md).
5.2 | Lập vòng, đổi tham số và nghe lại. Hai mức giải thích đúng đường giáo án. | Cần chuyên gia đánh giá diễn giải tiếng Việt.
5.3 | 510 chương, 398 URL, 508 bài tập. 454 chờ quyền gồm 80 bản mới, 136 loại hoặc cách ly. 501/510 khớp vị trí tự động. Đã xem riêng 9 trường hợp ngoại lệ, xem RETRIEVAL.md. | [Hai lượt khóa đều FAIL](RETRIEVAL.md). Bản thử nghiệm chọn đúng nguồn 24/24 câu FL mở. Chưa chấm độc lập.
5.4 | CLI, schema, kiểm quyền, chia nhóm, tokenizer và baseline. | 0 đủ quyền. Train/dev/test sản phẩm 0/0/0. Chưa chạy fit sản phẩm.
5.5 | LoRA CPU và QLoRA NF4 RTX 5060, mỗi đường 12 bước trên mô hình thử cực nhỏ. Kiểm resume, reload và rollback. | Linux NOT_RUN. DATA_READY, RENTAL_PACKAGE_READY BLOCKED. MODEL_ACCEPTED NOT_RUN. [Chi phí ngoài máy 0 đồng](GPU-READINESS.md).
5.6 | Đo và nghe lại, phân biệt bằng chứng với lựa chọn âm nhạc, công cụ nghe giấu nhãn. | [Pilot thật 0/12](PILOT.md), chưa kiểm thiết bị phát qua winsound.
5.7 | Ghi nhớ có chọn lọc, ôn theo nhiều ngày, xóa qua hai tab, kiểm launcher và cài sạch Windows. | Đã xác minh xuất WAV thật bằng 3OSC. Chưa có học viên độc lập.



## 5.0 · từ 4d92e2a

PASS mục tiêu bảo vệ bản nháp, chọn thiết bị theo yêu cầu, 13 cặp cho 14 bài. Bản beta, xem LABS.md.

## 5.1 · từ 5c3b92b

Bộ mở 62 câu và 20 lượt nối, 17 quyết định có cấu trúc. FTS5 77/82, giữ cấu hình cũ.

## 5.2 · từ 725a833

PASS 126 ca mục tiêu trước phần trích dài và 6/6 Edge music52 sau sửa selector. Bảo toàn mode, tempo, độ dài qua lượt và dự án cũ. Model chỉ được đề xuất ý định, nốt do công cụ quyết định.

## 5.2 · sự cố hiển thị · từ aa6ed68

Đã dừng GPU và cài CUDA. Xem DISPLAY.md và MODELS.md. Đã đồng nhất kích thước ngữ cảnh và chặn benchmark GPU mặc định.

## 5.3 · CPU · từ 6ae6a5e

PASS nhập kho cục bộ, 374 ứng viên cách ly, 0 đủ quyền, 3 cặp đối chứng. Xem DATA.md. FTS5 dev MRR@5 1,0000, devFL 0,9933.

## 5.4–5.5 · chỉ CPU · từ 22d095b

Đã triển khai kiểm tra lô, metadata và dự toán. DATA_READY, RENTAL_PACKAGE_READY BLOCKED. Pipeline huấn luyện, CUDA và đánh giá model NOT_RUN.

## 5.6 · CPU · từ ee6d884

Thêm ưu tiên nghe nốt lệch nhất, lựa chọn A/B trong phiên và quay lại ô chọn tệp để đo lại. Chỉ so lịch sử studio-1 cùng mục tiêu.

## 5.7 · PC beta · từ 5c9cd71

Đã thêm bài ôn dựa trên số đo nhiều ngày và bảo vệ xóa hồ sơ giữa hai tab. Chưa đủ bằng chứng phát hành. Chi phí ngoài máy 0 đồng.

## 5.7 · GPU có giám sát · từ 4f8c5dd

Chủ máy cho phép sử dụng lại. Đã chạy riêng 0.5B và 4B, giải phóng sau từng lượt, không nạp 8B. Cài lại .ml5 xong, pip check PASS.

## 5.5 · diễn tập sau cấp phép · từ 8ae348e

PIPELINE_VERIFIED và LOCAL_QLORA_VERIFIED PASS trên fixture. Đã chạy LoRA CPU, QLoRA 4-bit RTX 5060 và rollback. DATA_READY và RENTAL_PACKAGE_READY BLOCKED. MODEL_ACCEPTED NOT_RUN.

## 5.7 · kiểm dữ liệu · từ 9187b2c

Đã kiểm quyền từng nguồn, các nhóm liên thông và đường xuất chỉ dùng cục bộ. Thêm 24 câu FL độc lập với bộ chấm cũ, chờ thẩm định.

## 5.7 · giao diện và truy xuất · từ d116b50

Giữ FTS5, ưu tiên FL Studio. Thêm cảnh báo 8B ở chế độ tự động và nút chuyển CPU, cập nhật nhãn 5.7 beta.

## 5.7 · PC và huấn luyện ngoại tuyến · từ 60b0340

Đã xác minh base 0.5B, template, loss đối chứng CPU, gói diễn tập sạch, GPU doctor. Không có mẫu đủ quyền. Kết quả khóa FAIL cả hai cấu hình, xem RETRIEVAL.md.

## 5.6–5.7 · nghe giấu nhãn · từ 0011812

Đã chuẩn bị phiếu 12 bài và lệnh nghe riêng từng vai trò trên Windows. Xem PILOT.md. Không phát âm thanh cá nhân hoặc tạo quyền giả.

## 5.7 · cách ly model và sửa đường giảng bài · từ e364bea

Bộ phân loại sáng tác bỏ qua các yêu cầu đã xác định là ngoài tác vụ sáng tác. Hỏi khái niệm giữ lượt gọi cho giáo án. Không thay đổi truy xuất hoặc đường FTS5 đã đo.

## 5.7 · xác minh trực tiếp · từ ab37a02

Backend PASS 2765/2765, gồm toàn bộ 191 tệp kiểm thử đã theo dõi. Chuỗi 7 lượt đạt cả ngoại tuyến và Qwen 4B. start-v2.cmd mở đúng ứng dụng cổng 8765 trong thư viện tách biệt. Đã dừng tiến trình tạo riêng.

## 5.7 · bàn giao Windows beta · từ 61fc074

Cài sạch Windows và xác minh giao diện cuối PASS. Xem ARCHITECTURE.md. Giữ beta, chưa thuê, không phát hành adapter. Chi phí ngoài máy bằng 0 đồng.

## 5.7 · xuất WAV FL Studio 2026 · từ ac24c4e

Đã xác minh FL Studio 26.2.1.5875 xuất WAV có âm thanh và tải vào Coach. Tách âm thanh có tín hiệu khỏi trường hợp im lặng.

## 5.3 · biên soạn bổ sung và đối chiếu nguồn · từ cbe4632

454 bản thảo gồm 40 ca sửa MIDI và 40 hội thoại mới, không dùng nội dung riêng. 0 lượt duyệt, 0 train. Kiểm vị trí của 510 mục.

## 5.7 · Giảng thao tác FL Studio và kiểm phiếu độc lập · từ 249522a

Đã sửa ba nhóm thao tác trên bản thử nghiệm riêng. Bản mặc định tiếp tục dùng FTS5. Đã tạo phiếu cho 35 bài và 24 câu FL mở, chưa nhận phiếu. Giữ beta.
