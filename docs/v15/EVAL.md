# Khóa cách chấm ngày 28/12/2026 trước khi sửa 5b5da67

Tự soạn nội bộ, seed 150028. Không có người giữ đề độc lập. Khóa danh mục riêng 40 thao tác FL, 50 nhiều đối tượng, 40 trạng thái, 40 phép đo, 30 thiếu căn cứ, 40 vận dụng phong cách. Không dùng ví dụ phát triển hoặc dữ liệu học viên. Đối chứng cùng bộ trên 5b5da67 và ứng viên với 00,10,01,11, FTS, CPU, không Gemini hay cá nhân hóa. Mỗi ca phải đủ thao tác với từng đối tượng, chiều, điều cấm, giữ trạng thái, có thể kiểm lại. Khi chưa rõ cần hỏi đúng điều kiện và giữ nguyên. Sai số RMS gain 0,001 dB trên sin đủ chu kỳ mức phù hợp, MIDI đúng tick. Ngưỡng 216/240, mỗi nhóm ≥85%, 40/40 đo, không có lỗi nghiêm trọng. Giữ bản đầu và chuyển thành hồi quy nếu sửa sau mở đề. Không kết luận độc lập, sư phạm hay kết quả học từ bộ nội bộ.

## Kết quả 240 tình huống nội bộ

SHA-256 của bộ câu 984e4491ab848695eec4d66fedcc9308fb56a4ea88e01672d0915e2589cac9b4. Chạy tools.eval15 trong môi trường cô lập, dùng api và coach từ git archive 5b5da67 cho đối chứng. Mỗi cấu hình cho cùng tổng theo nhóm. Chi tiết mỗi ID trong internal-delta.csv. Đường dẫn riêng base15, first15, second15 dưới .local-grading/v15. Lần đầu v15 có một lỗi nghiêm trọng mỗi cấu hình do gợi ý Limiter dù máy chưa có. Sau mở đề, 240 ca chuyển thành hồi quy.

|Bản|FL /40|Nhiều ý /50|Hội thoại /40|Đo /40|Thiếu căn cứ /30|Vận dụng /40|Tổng /240|
|---|---:|---:|---:|---:|---:|---:|---:|
|14|35|0|38|38|14|0|125|
|15 lần đầu|36|40|40|40|26|37|219|
|15 sau sửa|39|50|40|40|30|40|239|

|Cờ|Số lỗi nghiêm trọng 14 / đầu / sau|p95 nóng ms 14 / đầu / sau|Working set MiB 14 / đầu / sau|
|---|---|---|---|
|00|5 / 1 / 0|125 / 110 / 125|153,25 / 150,12 / 153,14|
|10|7 / 1 / 0|141 / 125 / 125|196,17 / 193,70 / 193,70|
|01|8 / 1 / 0|125 / 125 / 125|197,61 / 195,72 / 196,19|
|11|8 / 1 / 0|141 / 125 / 125|200,46 / 199,41 / 199,39|

Mỗi cờ thêm 94 và sau sửa 114 ID so với 14, không mất ID nào. Tính p95 bằng phần tử 228 trong 239 thời gian tăng dần sau lượt đầu. Đồng hồ monotonic Windows có bước lớn. RAM đo cuối mỗi nhóm. Hạn chế quan trọng của 125/240 là v14 chưa có thẻ mục tiêu và không diễn đạt theo cấu trúc hai kênh của v15. Không diễn giải chênh lệch thành tỷ lệ tiến bộ học tập. Nhiều câu cùng họ, kể cả hoán đổi kênh, tín hiệu kiểm chuẩn và mục tiêu. Mỗi điều kiện kỹ thuật có đối chứng, các câu trả lời tự nhiên mới chỉ qua kiểm cấu trúc và từ khóa. Chưa có bộ độc lập hay chấm sư phạm.

Ca số 3 còn FAIL tự động ở cả bốn cờ. Tìm đúng mục [Sensitivity của Quantizer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm) bằng ID fl-quant-zone và trả thao tác Sensitivity. Khóa ban đầu yêu cầu chuỗi quantizer trong ID. Giữ cả mã nguồn tài liệu lẫn nhãn ban đầu. Đối chiếu riêng trên bản sao bằng thay đổi Sensitivity và quan sát các nốt xa lưới, chưa thao tác trực tiếp trong FL.

## 350 bài

tools.coverage13 --api ở coverage15 và --api --dense .local-grading/road35/minilm ở dense15. Dùng PYTHONPATH riêng .local-grading/road35/deps sau khi lần đầu không có onnxruntime. Mỗi cờ chạy đủ 350 truy vấn, không sai khác giữa API và thứ tự dự kiến. Khi Graph tắt, API gợi ý trả danh sách rỗng theo thiết kế. Xem retrieval.csv. Không thay đổi Top 3 bất cứ ID nào so với báo cáo 14. FTS Top 1 đạt 275, Top 3 đạt 342, MRR@5 0,87352. MiniLM CPU đạt 277, 349 và 0,88381. Khi biết học phần cả hai đạt 350. Nhóm nhiều ý của 11 không tăng so với 10. Giữ mặc định 00 và FTS.

|Bài hụt FTS|Điểm cần phân biệt khi tự kiểm|
|---|---|
|A08.01|Bỏ nhạc cụ dễ nhận diện, thử nhận ra đặc điểm phong cách còn lại.|
|F03.07|Nghe cả đuôi âm sau khi nốt đã kết thúc để kiểm khoảng thở.|
|I03.02|Solo lần lượt hai lớp ở mốc bàn giao rồi nghe chung.|
|I06.01|Đối chiếu từng chữ với nền và đỉnh mẫu thay vì chỉ chọn đỉnh.|
|I07.10|Sau khi sửa mốc chính nghe lại mốc phụ để tìm tác dụng ngoài ý.|
|I08.10|Cả MiniLM cũng hụt. Cân mức và đảo thứ tự trước khi nhận xét độ rộng bản giao.|
|P06.07|So hai độ dài khoảng nghỉ ở cùng mức, kiểm lực vào đoạn sau.|
|R02.06|Đối chiếu hai take trong nền trước khi quyết định thu lại.|

## Chấm độc lập và học viên

Chấm mù ngoại tuyến dùng tools.panel15 kế thừa kiểm dấu vân tay, trọng số và xử lý bất đồng của panel14. Tách file khóa ra ngoài forms. Hai người chấm riêng mỗi chiều từ 0 đến 2. Chỉ chạy grade khi đã có đủ hai phiếu và xem mọi bất đồng. Mục tiêu điểm trung bình 8/10, không có lỗi nặng. Chưa thu phiếu. Không dùng sáu ca Gemini để thay so sánh ngoại tuyến.

Thử tự nguyện trên PC cần được đồng ý trước, cho phép rút lui và xóa dữ liệu. Chọn một đoạn tự làm, ghi mục tiêu, số lần cần gợi ý, lần tự hoàn thành và lời giải thích bằng mã ẩn danh nếu được phép. Sau 48 giờ và 7 ngày làm trên hai đoạn khác nhau, tắt gợi ý lúc đầu và thử đảo thứ tự A/B. Ghi riêng số quay lại, trễ, vắng, số lần xin trợ giúp, số tự làm được và giải thích được. Một lần ôn muộn chỉ tính một lần. Không gửi file hoặc đánh giá khả năng lâu dài từ một lần làm đúng. Chưa có học viên tham gia.

Gói blind15/forms có hai phiếu, mỗi phiếu 72 dòng cho 36 cặp cùng đề. Sau lần thử panel15/forms chỉ có một cặp khác, gói mới cân bằng 18 câu neo từ panel13 và 18 câu liên quan thao tác PC. Có 12 cặp khác và 24 cặp giống văn bản để kiểm độ nhất quán. Không suy ra mức hơn kém từ số cặp khác nhau. Chỉ chuyển riêng CSV nếu người học và người chấm đồng ý. Cấp đường dẫn forms cho python -m tools.panel15 grade khi đã nhận đủ. Không tự điền phiếu.

Thêm phép đo đối chứng 00 bằng tools.eval13 trên cùng PC với git archive và mã mới, thứ tự cố định. warm15/old và warm15/new mỗi bên 240 ca, p95 của 239 ca nóng từ 119,20 xuống 111,20 ms, working set từ 136,8 lên 136,9 MiB. Hai tiến trình chạy tuần tự. Có công việc kiểm thử khác trên máy, không dùng kết quả để khẳng định mức tăng tốc tuyệt đối.
