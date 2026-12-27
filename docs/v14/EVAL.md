# Khóa nội bộ 14.1 · 27/12/2026 trước sửa 74cd81c

Tác giả Codex, tự soạn cho dự án. Không độc lập. Seed 140027, tools/lock14.py, SHA-256 JSON tại exam.sha256. Tách khỏi KB, prompt, bộ cài và bộ tinh chỉnh tools/dev14.py (LF SHA-256 c09ebffe6a492ba934c4b5815ad6be15cefc90086e00c10920823c4decd3aef8). 80 câu theo 40 cặp + 40 hội thoại. Chấm toàn bộ lượt, giữ cả revision, undo, giá trị ngoài phạm vi, nguồn và chiều lệnh. Mỗi cấu hình cần ≥95% tổng và ≥95% lệnh rõ, không có lỗi nặng.

Mở sau khóa ứng viên, cùng 00 10 01 11 FTS, model và cá nhân hóa tắt. 60 thao tác cần đúng chương đầu và thao tác. 50 tổ hợp cần hai chương và cả hai thao tác. 50 hội thoại bắt đầu Rê thứ 88 BPM, kiểm trạng thái và bước tiếp. 50 phép đo gồm Hz ±1, peak tuyến tính ±0.0001, tick chính xác, BPM ±0.001, chiều cặp theo khoảng cách mục tiêu hoặc thiếu dữ liệu. 40 từ chối cần thiếu chứng cứ, không có kết luận giả. 50 vận dụng phải có đúng công cụ, thao tác thử, giới hạn và cách tự kiểm. Chấm một hội thoại một ca, Wilson 95%, so cặp được/mất. ≥270/300, ≥85% mỗi nhóm, 50/50 đo và ≥39/40 từ chối. Sai ý gây sửa, sai chiều, bịa số, rò dữ liệu, vượt quyền, mất bài chặn phát hành. Bộ nội bộ có biến thể cùng họ trong từng nhóm, không suy rộng sang người học. Sau mở để sửa chỉ dùng hồi quy.

## Kết quả ngoại tuyến · xem internal.json

| Mã | 00 | 10 | 01 | 11 |
|---|---|---|---|---|
| 74cd81c |254|253|221|221|
| f7803df lần đầu |254|253|223|223|
| Sau mở đề để sửa |300|300|300|300|

Mẫu số 300 mỗi cột. Chỉ tính tỷ lệ đáp ứng theo thước đo mã hóa, không phải tỷ lệ học thành công. Wilson 95% của hồi quy 98,74–100%, không điều chỉnh tương quan giữa biến thể. Lần đầu FAIL, 00 có 54/60 thao tác, 46/50 đa ý, 45/50 hội thoại, 50/50 đo, 22/40 thiếu chứng cứ và 37/50 vận dụng. Agent làm mất trường bài tập trên toàn nhóm vận dụng. Đã sửa đường lấy bài từ nguồn, từ chối suy ngược, đổi chủ đề và ranh giới cửa sổ. Có ca đúng thao tác nhưng thiếu tên nút theo bộ chấm. Đã bổ sung tên hoặc cách xác nhận. Không thay thước chấm sau khi xem điểm.

Chạy tools.eval14 trên mã hiện tại và git archive 74cd81c (api, coach đặt đầu sys.path), FTS cục bộ, TestClient qua /mix-coach và phép đo riêng. Chấm thứ tự nguồn, trường hành động và tự kiểm, từ khóa điều khiển, liên kết procedure cho từng chương, thay đổi trạng thái, dấu hướng và sai số. Trường hợp chuyển chủ đề kiểm F7. Không có cờ nghiêm trọng tự động trong các nhóm đã đo, chưa loại trừ sai chuyên môn qua chấm người. Ban đầu kiểm DOM chọn lọc với windows14. Lượt cuối dom13 và dom14loop kiểm 250 ca chữ từng cấu hình qua trình duyệt, đối chiếu nguồn và thao tác ở 200 câu cùng tempo của 50 hội thoại. 50 ca đo dùng phép kiểm riêng. Xem TEST-RESULTS.md ngày 28/12 và build.json. Nội bộ cùng họ với dữ liệu phát triển về tempo, không đủ chứng cứ độc lập. Không bật Graph/Agent, không có chênh lệch sau sửa cho 50 câu đa ý.

## Chấm mù và thử trên PC · NOT RUN

Đã xuất thêm 18 tình huống phân biệt, tổng 54 (18 mỗi nhóm) với tools.panel14 collect trên từng bản, cùng phương pháp scoped. 14 cặp có thay đổi nội dung, 40 cặp giống nhau được giữ làm đối chứng. Hai phiếu trống 108 hàng nằm tại .local-grading/v14/blind14b/forms, khóa riêng ở cấp trên. Chỉ đưa từng tệp CSV tương ứng cho mỗi người chấm. Các cặp đảo thứ tự cân bằng. Không công bố bản nào trước khi khóa điểm. Mỗi chuyên gia chấm độc lập 0–2 cho kỹ thuật, đúng ý, căn cứ và giới hạn, thao tác, tự kiểm. 0 là sai hoặc thiếu, 1 có ích nhưng cần bổ sung, 2 đúng và đủ để thử. Ghi cờ nghiêm trọng 0/1 và lý do. Cấm sửa bốn cột đầu. Yêu cầu ≥8/10, mọi lỗi nặng hay bất đồng lớn đều chặn đến khi hai chuyên gia đối chiếu và xác nhận lại. Đối chiếu lý do bằng ID trên hai phiếu. Kiểm đủ hàng, khoảng điểm, phiên bản và chống tráo nội dung trước tính trung bình theo nhóm.

Thử người mới trên PC chỉ khi tự nguyện. Cấp ID ngẫu nhiên không liên kết hồ sơ học, cho phép rút lui và xóa theo ID. Không thu project, âm thanh hay lịch sử riêng. Chọn một bài bốn ô. Ghi có tự hoàn thành từ trống đến xuất hay không và số lượt gợi ý. Đổi đầu vào, ẩn mẫu và hỏi người học xác định sai khác, tự sửa, tự kiểm khi đảo A/B. Mốc 48 giờ và 7 ngày lặp trên đầu vào mới không gợi ý, ghi riêng bỏ buổi. Báo tổng người tham dự, số có mặt từng mốc, tỷ lệ tự hoàn thành, phân bố số gợi ý, tỷ lệ tự sửa và nhớ lại theo mốc. Chưa thu dữ liệu.

## Hiệu năng API trên cùng PC

Lượt speed14, tools.eval13 tại a6cab37, không có lượt kiểm khác chạy đồng thời. So với before trên 74cd81c, cùng seed và chỉ số phần tử thứ 228 khi sắp tăng 239 lượt nóng. Cột RAM là working set cuối. Từng cấu hình 239/240, chỉ còn ca 72 do nhãn Formant lệch câu hỏi đường cao độ. Xem BASELINE.md.

| Graph Agent | Nguội ms | p50 ms | p95 ms cũ → mới | MiB |
|---|---:|---:|---:|---:|
|00|306,23|45,76|75,77 → 64,40|138,7|
|10|321,62|45,96|82,39 → 80,04|179,7|
|01|301,33|46,50|71,10 → 70,54|137,7|
|11|305,81|46,20|80,45 → 77,60|185,0|

Không vượt ngưỡng tăng 20%. Đây là độ trễ xử lý ngoại tuyến, không bao gồm mạng, trình duyệt hay Gemini. Giữ riêng tốc độ gọi thật NOT RUN.
