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

## Ứng viên c845f42 · giữ kết quả kín

| Nhóm | Hit@1 | Hit@3 | MRR@5 | Nguồn đầu | Kết quả |
|---|---:|---:|---:|---:|---|
| dev | 150/150 | 150/150 | 1 | 150 | PASS |
| dev FL | 149/150 | 149/150 | 0,9933 | 149 | PASS |
| mở 67 chung và FL | 129/135 | 131/135 | 0,96481 | 129 | PASS |
| mở 73 chung và FL | 149/153 | 149/153 | 0,97386 | 148 | PASS |
| kín chung 787886 | 128/150 | 140/150 | 0,8911 | 126 | FAIL |
| kín FL 43af29 | 126/150 | 139/150 | 0,8811 | 124 | FAIL |

Ngưỡng 85%, 92% và 0,90. Cả hai bộ kín thiếu MRR, FL thiếu thêm hai câu ở vị trí đầu. ID không xác định bằng 0, lệch khi phát lại bằng 0. Chưa có kiểm định quan hệ từng câu với tài liệu bởi giáo viên. Không đọc hoặc trích từng câu kín, không dùng lại lượt đo của ứng viên. P95 chung/FL trên mở 67 là 34,68/24,89 ms và mở 73 là 24,70/25,65 ms, đỉnh khoảng 132 MB.

Sau kiểm định, research80 648568 chỉ dùng open67 và open73. Thử phân biệt cấu trúc hỏi có … không và lưu MIDI thay vì thu âm. Điểm mở thử lần lượt 0,97222 và 0,98693, cải thiện một và hai câu xếp đầu, chưa kiểm khả năng tổng quát hóa. Giữ phép thử ngoài bản ứng viên. Cần kiểm thêm câu phủ định, tên phần mềm và nhãn tương đương trước quyết định tiếp theo.
