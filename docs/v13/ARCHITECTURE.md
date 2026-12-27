# Đường đi của một lượt học

React gửi thao tác cho FastAPI. api/turn36 và coach/music_request phân tách mệnh đề, giữ trạng thái khi hỏi ý kiến. Bản thử mang revision riêng. Chỉ áp dụng theo lệnh rõ ràng. Đây là chặn lượt cũ trong UI, không phải cơ chế xác thực phiên giữa nhiều máy.

## Tra cứu trên máy

api/coaching → api/retrieval12 → coach/tasks13 hoặc coach/procedures13 và kho chương FL. Đối chiếu quyền, nội dung danh mục, phiên bản, trạng thái thu hồi. Nguồn kỹ thuật khác bài thử thẩm mỹ. Phép kiểm ngữ nghĩa dựa trên tác vụ, dấu hiệu điều khiển và điều cấm. Có thể thiếu ý trong câu tự do. Không cho model viết vào người học hoặc dự án.

Graph 12 cung cấp đường tác vụ tới chương. course13 liên kết bài tự học từ depth91 với tiền đề, hướng dẫn, bài tập và giới hạn. Snapshot kiểm bằng nội dung và chữ ký đầu vào. Chỉ mục FTS5 ưu tiên cụm có dấu và giữ từ đồng nghĩa không dấu. Cộng thêm tín hiệu hai từ gần nhau trong 16 từ cùng bước, giảm trọng số cặp gặp ở nhiều bài. Tăng ưu tiên đúng kỹ năng với yêu cầu thao tác trực tiếp, giữ tra theo nội dung khi người học hỏi giả định. MiniLM tùy chọn chạy CPU, xếp lại tối đa 20 bài. Đối chiếu cả câu với nội dung tổng quan, mệnh đề mở đầu với vấn đề, cả hai với cách luyện và ví dụ. Bộ nhớ đệm chỉ giữ vector của bài theo phiên bản mô hình và snapshot. Nếu không nạp được mô hình, dùng kết quả từ khóa. Kiểm lại snapshot và trạng thái thu hồi một lần cho cả danh sách trước khi trả. Tìm toàn kho và tìm có học phần chọn trước được đánh giá riêng. Dữ liệu chấm, câu dự đoán và dấu hiệu dùng để hỏi không làm trường chỉ mục.

Agent 12 có danh sách công cụ đọc, bộ kiểm fit13, tối đa 6 lượt công cụ, 2 lần đổi kế hoạch, 2 cạnh và 4 giây cho bộ điều phối. Công việc CPU đang chạy có thể kết thúc muộn, kết quả quá hạn bị loại. Tra chương trực tiếp là đường ngắn. Không coi trace là bằng chứng học viên tiến bộ.

## Số đo và giải thích

MIDI → api/studies75 → coach/rubric75 → cặp số đo khóa theo vị trí, đơn vị, revision. WAV xử lý cục bộ. Đo phổ chi tiết dùng đoạn 1–8 giây, cửa sổ Hann, không tách nguồn. api/lesson11 và api/review11 chỉ dùng trường được phép sau lọc. [Hợp đồng 13](LIVE-GEMINI.md) chọn hướng giải thích có căn cứ. Giữ hợp đồng 12 để đối chiếu. Mỗi thao tác tối đa một lần sinh, không lưu file nhạc vào sổ chi phí.

## Ôn lại

[PracticeMemory và api/memory13](MEMORY.md) ghi vào tệp SQLite riêng, không thay điểm hoặc báo cáo trước. Tên hồ sơ trùng nhau tương ứng cùng phân vùng. Việc ôn độc lập do người học khai và có bộ lọc bản mẫu. Chưa có bằng chứng dọc về hiệu quả học tập.

## Câu nhiều thao tác FL

procedures13 nhận cặp thao tác nêu rõ trong cùng lượt. Mỗi chương được đối chiếu danh mục, phiên bản và quyền, có giải thích, thao tác và phép thử gắn đúng một ID nguồn. Giao diện dùng hai cột so sánh khi đủ ba trường của cả hai chương. Nếu còn một cụm gián tiếp, Graph có thể tìm thêm chương đi kèm khi xác minh được tuyến từ thao tác đến nguồn. Gọi graph12.walk và checked cho tuyến đó, kiểm các chương còn lại bằng rows_for. Phần này dùng chỉ mục chương, không gắn nhãn toàn bộ câu là do Graph tạo. Agent có thể dò thêm biệt danh và từ chung trong cùng câu. Từ chối một plugin phải chặn cả kết quả dự phòng cũ. Trường hợp máy không xác định được mục đích thì hỏi lại.
