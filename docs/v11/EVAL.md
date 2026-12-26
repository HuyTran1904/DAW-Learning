# Truy xuất trên PC · FL Studio

Lượt trước và sau chạy tools.open67, tools.open73 với thư mục DAW_KB và DAW_RUN riêng. Mã kho b6d03e05. So truy xuất cũ độc lập với lời giảng và thử nghiệm mở rộng. Top và MRR không đổi qua hai lượt.

| Tập · chế độ | Top 1 | Top 3 | MRR@5 | Từ chối sai | p95 trước → sau (ms) |
|---|---:|---:|---:|---:|---:|
| 67 FTS |129/135|131|0,96481|0|17,46 → 16,90|
| 73 FTS |149/153|149|0,97386|3|15,61 → 16,38|
| 67 MiniLM |127/135|131|0,95741|0|37,99 → 44,96|
| 73 MiniLM |149/153|149|0,97386|3|36,07 → 35,30|

Lần đầu thiếu tokenizers nên tự về FTS, không tính là MiniLM. Đo lại bằng PYTHONPATH=.local-grading/road35/deps, DAW_MINILM=.local-grading/road35/minilm, DAW_RETRIEVAL=rerank. ONNX CPU xếp lại 13 và 6 lượt có ứng viên. Giữ FTS mặc định.

## Thử nghiệm tools.graph11

30 câu tác giả chia ba nhóm bằng nhau, mỗi nửa gồm 12 câu có nguồn và 3 câu thiếu dữ kiện. Tách nhãn hold trước khi chạy. Đây là kiểm nội bộ, chưa phải thẩm định độc lập.

| Tập · chế độ | Top 1 | Top 3 | MRR@5 | Nhận sai | p95 ms |
|---|---:|---:|---:|---:|---:|
| dev FTS |1|4|0,2292|1|960,1|
| dev theo ý |2|5|0,2917|0|37,4|
| dev đồ thị |2|12|0,5278|0|49,4|
| hold FTS |1|5|0,2222|2|15,1|
| hold theo ý |1|5|0,2083|0|25,3|
| hold đồ thị |3|12|0,5417|0|36,6|

Lượt đầu có chi phí khởi tạo. Đồ thị giúp tìm thêm nguồn trong ba vị trí đầu, Top 1 còn thấp. Chỉ bật bằng DAW_GRAPH11=1. Đọc lại kho đã duyệt khi đi tối đa hai cạnh. Không lưu cache đường dẫn. Khi thu hồi nguồn đầu, kiểm lại cả đường thứ hai. Bộ câu hỏi không đo chất lượng câu trả lời Gemini.
