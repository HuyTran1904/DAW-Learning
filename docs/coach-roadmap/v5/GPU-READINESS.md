# Quyết định trước thuê · chưa thuê

Ngân sách được phép 0 đồng, đã chi 0 đồng. Báo cáo máy đọc được trong GPU-READINESS.json. Không tự khởi động lại CUDA, fine-tuning hoặc benchmark GPU. Xem DISPLAY.md.

Điều kiện | Trạng thái | Bằng chứng còn thiếu
---|---|---
PIPELINE_VERIFIED | NOT_RUN | Chưa diễn tập học, lưu, resume, nạp lại và rollback
LOCAL_QLORA_VERIFIED | NOT_RUN | Ollama chạy suy luận trước sự cố. Chưa thử QLoRA
DATA_READY | BLOCKED | 374 đề xuất cách ly, chưa có grant, người duyệt và ba tập độc lập
RENTAL_PACKAGE_READY | BLOCKED | Thiếu quyền chuyển dữ liệu, cấu hình đã khóa và kiểm chứng Linux
MODEL_ACCEPTED | NOT_RUN | Chưa có adapter và đánh giá độc lập

Công cụ hiện chỉ có doctor đọc metadata CPU, prepare/audit/export kiểm lô cách ly và chặn xuất, readiness tính dự toán. Mỗi lần tạo thư mục riêng trong runs5. Mã 2 là lô bị chặn, 1 là lỗi đầu vào. Không có chương trình fit hoặc resume được nghiệm thu. Không dùng môi trường .ml5 bị ngắt lúc cài.

## Kịch bản riêng 100.000 đồng

Điền prices.json riêng cho 3090 và 4090, mỗi máy 24 GB. Đơn giá USD/giờ, VND/USD, ba khoản phí VND, năm khoảng thời gian tính bằng phút, nguồn và ngày. Không có báo giá đã xác minh. Chạy `.venv/Scripts/python -m tools.train5 readiness` để cập nhật báo cáo cục bộ. Không gọi nhà cung cấp.

Tổng dự toán bằng 1,2 lần tổng phí và chi phí giờ máy cho mọi giai đoạn. Thời gian train tối đa trừ cả chi phí cố định và thời gian ngoài train trước khi làm tròn xuống. Chưa có token hợp lệ nên chưa thể tính bước tối ưu. Không dùng tốc độ 5060 ước lượng cho máy khác. Nếu sau này được cấp ngân sách, phải có giới hạn cứng cả tiền lẫn giờ, dừng đúng hạn, kiểm checksum và nạp thử checkpoint trước khi hủy máy, kiểm cả phí đĩa sau hủy. Chưa có quyền thuê.
