# Ứng viên PC 12.0

Bản kiểm tra kỹ thuật nội bộ, chưa phát hành. Gemini thật BLOCKED L1, L2, L3. Thẩm định giáo viên NOT RUN. Xem [bảng truy xuất](EVAL.md), [lịch sử](PROGRESS.md) và [hợp đồng live](LIVE-GEMINI.md).

- PASS 11.5.1 sau khi tái hiện 2 đạt, 7 trượt ở phụ lục. Kiểm sai chiều A/B, giải thích EQ sai dù trích dẫn hợp lệ, phủ định và bảo toàn trạng thái.
- PASS 11.8 py8 181 ca, pc8b 8 ca sau khi sửa nội dung trùng.
- PASS 11.9 py9 89 ca, pc9b 5 ca. PC 1366×768 và 1920×1080, một worker. Bộ tình huống 24/24 kiểm tra tự động trên đường đã nâng cấp, phiếu chấm chưa thẩm định.
- PASS lint, typecheck, unit 233/233 và build. Edge liệt kê 943 ca trong 106 tệp. Chưa tính kết quả toàn bộ đến khi tiến trình kết thúc.

Những lượt chạy con không cộng dồn vào tổng. Thư mục bằng chứng riêng .local-grading/v12.

## Bản thử 20c3d47

- PASS lệnh `& $py -m pytest -q --tb=short` tại all12, 3748/3748 trong 532,23 giây. Hai cảnh báo phụ thuộc, không có ca bỏ qua. PASS matrix12 với rerank 24/24. PASS qwen2.5:0.5b, một lượt review76.guide thật bằng CPU, ưu tiên b4-grid, 7146 ms gồm tải 4310 ms.
- PASS gói .local-grading/v12/kit12/DAW-Learning-2-preview-win64.zip. SHA-256 `c984940ea18507721e09bf18ce24bf8f9e060ec4e372a6a8aab71d6a7af498e5`. 905 tệp, 350 bài, index đúng SHA. Kiểm tên tệp và mẫu khóa đã biết trong mã, không thấy khóa, sổ thật, DB, log hay phiên cá nhân. Không quét bên trong wheel. Gói dùng hai thư mục wheel v10-wheels và v2-wheels, không phát hành.
- PASS cài sạch install.cmd --no-pause tại kit12/trial, 72/72 kiểm thử cài đặt và nghiệp vụ. Lần gọi sớm khi pip chưa xong thiếu FastAPI. Sau khi cài xong start-v2.cmd --test chạy đúng trên 4173. GET health 200, trang today trùng bản dựng, 2 mẫu hats, 3 truy vấn ngoại tuyến đều đủ fl-swing-mix và trap-potila, 309 / 63 / 55 ms. Đã dừng backend thử và xác nhận cổng trống. Xem kit12/audit.json và boot12b/boot.json.
