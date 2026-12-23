# Truy xuất trên máy

Giữ FTS5. baseline base67 và open67 đều 150/150, 150/150, 1,0000 chung và 149/150, 149/150, 0,9933 khi lọc FL. Cùng ngân hàng. Không tra đáp án kín. Chưa dùng embedding hoặc nhãn chuyên gia.

Bộ mở mới tools/open67.tsv do Codex viết, 45 họ × 3 câu, thêm 15 câu thiếu căn cứ. Một số câu mang ngữ cảnh lượt tiếp nhưng được đo riêng lẻ. SHA LF 8f26171578945792f5cfdf5e08bd0a57be65d6d28414401bcae25e2bc1a4e4ee. before67 trượt kiểm checksum do CRLF, đã chuẩn hóa. initial67 123/135, 127/135, 0,92654, trả lời sai 6/15 ca thiếu căn cứ. guardBank67 giữ hạng và xử lý đúng 15/15, đỉnh tiến trình 132378624 byte. rank67 thêm trọng số tiêu đề mục nhiều từ trên CPU đạt 125/135, 127/135, 0,93519 cho cả hai, p95 16,15 và 14,41 ms, đỉnh 131629056 byte. Không có ID ngoài kho hoặc bị thu hồi trong bộ này. Quy tắc hỏi lại về phiên bản FL theo năm có thể từ chối cả câu hỏi chung kèm năm.

Xem misses trong open67.json. Ví dụ các mục con Quantizer cạnh tranh cùng nguồn, Graph Editor chưa chắc là câu trả lời cho velocity trong Piano roll, cách gọi .mid hoặc lưu nốt chưa rõ, Arpeggiate có thể trỏ sang Live, IR quá ngắn. Không sửa nhãn theo thứ hạng. Nguồn có thật không bảo đảm suy luận đúng. Tiếp tục thẩm định 609 trường trong claims67 và nghe 9 cặp, kiểm 35 bài cùng 24 câu trong currentPanel70. Hiện chưa có phiếu độc lập.
