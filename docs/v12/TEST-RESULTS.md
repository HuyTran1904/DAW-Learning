# Ứng viên PC 12.0

Bản kiểm tra kỹ thuật nội bộ, chưa phát hành. Gemini thật BLOCKED L1, L2, L3. Thẩm định giáo viên NOT RUN. Xem [bảng truy xuất](EVAL.md), [lịch sử](PROGRESS.md) và [hợp đồng live](LIVE-GEMINI.md).

- PASS 11.5.1 sau khi tái hiện 2 đạt, 7 trượt ở phụ lục. Kiểm sai chiều A/B, giải thích EQ sai dù trích dẫn hợp lệ, phủ định và bảo toàn trạng thái.
- PASS 11.8 py8 181 ca, pc8b 8 ca sau khi sửa nội dung trùng.
- PASS 11.9 py9 89 ca, pc9b 5 ca. PC 1366×768 và 1920×1080, một worker. Bộ tình huống 24/24 kiểm tra tự động trên đường đã nâng cấp, phiếu chấm chưa thẩm định.
- PASS lint, typecheck, unit 233/233 và build. Edge liệt kê 943 ca trong 106 tệp. Chưa tính kết quả toàn bộ đến khi tiến trình kết thúc.

Những lượt chạy con không cộng dồn vào tổng. Thư mục bằng chứng riêng .local-grading/v12.
