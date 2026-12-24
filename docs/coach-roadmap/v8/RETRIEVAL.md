# Tìm nguồn PC

Bộ mở 73 do Codex soạn, không dùng để train hay đại diện chuyên gia. Mỗi dòng của tools/open73.tsv chỉ chấp nhận đúng ID ở cột đầu. Dấu trừ yêu cầu từ chối hoặc hỏi thêm. Cùng câu được thử hai cấu hình. Không cộng mẫu giữa hai cấu hình.

| Run | N | Đầu | Top 3 | MRR@5 | Nguồn trình bày đầu |
|---|---:|---:|---:|---:|---:|
| dev73 8f257c |150|150|150|1|150|
| dev73 FL |150|149|149|0,9933|149|
| old73 35b504 chung và FL |135|129|131|0,96481|129|
| base73 be9292 trước sửa |153|143|143|0,93464|143|
| rag73 fc2552 chung và FL |153|149|149|0,97386|148|
| dense73 f2d804 chung và FL |153|149|149|0,97386|148|

ablate73 trên open67 có MRR ban đầu 0,93519, đổi Arpeggiate 0,95, nhận .mid 0,94259, nhận Convolver 0,94259, kết hợp 0,96481. Bảo vệ phủ định và tách nhập CC. Chỉ mục b6d03e05. Trên bộ mới, 30/30 từ chối, 0 ID không hợp lệ, ba lượt thiếu nguồn dù có đáp án. Chưa xác nhận từng phát biểu đúng nghĩa. Các con số tra cứu không thay thế đánh giá chuyên gia hoặc tập kín.

rank73 thiếu onnxruntime và tự lùi FTS. dense73 dùng deps có sẵn, 6 lượt mỗi cấu hình thực dùng MiniLM. p95 35,00/33,35 ms, đỉnh 642 MB. Giữ FTS5 mặc định, p95 15,39/16,21 ms, 133 MB. Quyền nhúng giữ nguyên.
