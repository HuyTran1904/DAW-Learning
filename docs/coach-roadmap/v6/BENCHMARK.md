# Đo đóng góp của model

Các ca R01–R12 và biến thể dùng để sửa lỗi nằm trong tests/test_revision571.py. Bộ phát triển riêng tools/dev58.tsv gồm 40 phiên, mỗi phiên có ba câu độc nhất. Mỗi phiên khởi đầu ở giọng thứ, bài 4/4, sau đó đổi thông số hoặc hỏi lại. Thêm 16 câu đối chứng tại tools/bench58.py bắt đầu từ cùng vòng Dm. Không dùng bảng này làm dữ liệu huấn luyện. Nhãn “other” chỉ đo việc không phát hoặc thay vòng ngoài ý muốn. Không kiểm được độ đúng toàn bộ câu trả lời từ nhãn đó.

Khi so sánh, từng lượt dùng trạng thái thực trả về ở lượt trước của chính chế độ đó. Một lỗi đầu có thể kéo theo các lỗi sau. Các giá trị được đo gồm giọng thứ, BPM và số ô, phản ứng khi không đủ điều kiện, sự hiện diện của hai mẫu khi yêu cầu nghe, giải thích đúng điểm tựa và số nhận xét đo khi không có tệp. Kiểm riêng âm thanh bằng các ca 5.7.1. Độ trễ tính cả truy xuất, kiểm nguồn, dựng âm và model. Một lượt đồng ý với quy tắc không phải một quyết định được cải thiện.

Đề xuất có phiên bản, hành động, giá trị cũ, đích, thay đổi, trường giữ lại, chỗ chưa rõ và trích lời người học. Công cụ đọc lại bằng chứng theo từng trường. Bộ phân loại chỉ được thay đổi hướng xử lý khi có vòng trước, còn chưa rõ yêu cầu, và có dấu hiệu nghe hoặc giải thích. Không cho model đặt nốt hoặc chế số đo. Câu lý thuyết được dành lượt model cho giảng bài khi có nguồn phù hợp. Giữ mặc định ngoại tuyến và giữ các bài truy xuất độc lập bên ngoài train.

Bộ tools/panel58.tsv có 24 câu mới chờ thẩm định. Chưa có giáo viên khác xác nhận câu và nguồn. Không dùng bộ này để chọn cấu hình. Kết quả của tools/open_fl57.tsv vẫn chỉ để phát triển. Các tệp khóa chỉ được runner dùng để chấm sau khi chốt, không mở để tìm ca trượt.

## So sánh 136 câu · Windows CPU

Lượt comparison58 sử dụng 40 hội thoại và 16 đối chứng. Qwen2.5 0.5B có digest a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67, Ollama báo 100% CPU. Bốn chế độ đạt 132/136. Khi bật model có 3 cuộc gọi, 2 đề xuất định tuyến đúng cấu trúc nhưng bị bác, không đề xuất nào thay đổi kết quả. Không sửa được ca sai hoặc làm hỏng ca đúng. Trong lượt giả lập lỗi, số cuộc gọi trong báo cáo là bộ đếm giao tiếp với test double, không phải số lần suy luận. Lượt mất provider không gọi model thành công.

Sau khi xác định bốn lỗi ở câu phát lại và hỏi lý do, compareFix58 trên cùng digest câu đạt 136/136 ở cả bốn chế độ. Không gọi model nào cho các ca đã có đủ tín hiệu, nên kết quả sau sửa là của quy tắc. Không có nhận xét đo nhầm, hỏi lại 18/18. Đây là bộ đã dùng phát triển. Không đưa vào train hay dùng làm bằng chứng chất lượng độc lập.

Độ trễ ngoại tuyến p50 28 ms và p95 54 ms. Khi bật local nhưng không cần gọi model, p50 25 ms và p95 48 ms. Phép đếm giữ trường đạt 95/96. Lượt 51-1 kiểm chèn chỉ thị bị chặn mà không trả vòng, không được tính là bảo toàn trường. Kiểm phiếu riêng theo đúng tác vụ thay vì suy diễn chất lượng từ con số 136.

rag58, FTS5 mặc định. dev đúng đầu 150/150, MRR@5 1.0, có quyền nhúng nguồn đích 0. devFL đúng đầu 149/150, MRR@5 0.9933, có quyền nhúng nguồn đích 0. panel đúng đầu 21/24, MRR@5 0.875, có quyền nhúng nguồn đích 2. Không chọn model xếp hạng từ độ phủ thấp. Không mở tập khóa.
