# Đánh giá PC 13

Dùng PowerShell con ngoại tuyến như tools/check13.ps1. Mỗi cấu hình dùng DAW_KB riêng. Bản gốc giải nén từ `git archive 6398bd0 api coach tools`, đặt thư mục này làm PYTHONPATH và thư mục làm việc, dùng python.exe của môi trường dự án và đường dẫn tuyệt đối đến tools/eval13.py. Chạy driver với đối số original và thư mục đích tuyệt đối. Về gốc dự án chạy `python -m tools.eval13 00 <đích>`, tương tự 10, 01, 11 và summary. Bản 1e80470 dùng .local-grading/v13/ev13a/score. Chốt SHA và quy tắc trước đối chiếu. CSV và JSON trong thư mục này ghi kết quả lần đầu. Không thay bằng số sau chỉnh.

## Phạm vi

Nhãn nội bộ của Codex, không phải chuyên gia. Không có dữ liệu người học. Các họ thao tác có liên quan tới bài cũ, chưa chứng minh độc lập về diễn đạt. Sau lần chấm đầu, xem cả 240 là đã lộ. Không đưa vào kho RAG. Thời gian ms đầu và nóng đo tại Python sau build KB, RSS là working set cuối lượt. Phép đo bao gồm tạo fixture, câu hội thoại có nhiều lượt. JSON ghi khoảng Wilson 95% từng nhóm và số được/mất theo cặp, không suy rộng sang người dùng. Một số tiêu chí cần người chấm. Top1 và từ khóa thao tác là chỉ báo tự động, một câu có từ khóa vẫn có thể khó làm. Multi kiểm đủ ID trong 4 nguồn đầu, kiểm từ cấm trên nội dung và bước đầu có căn cứ. Không coi đó là bằng chứng mọi bước đều tốt. Cần từ chối dùng tiêu chí thận trọng missing và không đưa số đo/nguồn/mẫu. Sai chỉ báo không nhất thiết là rò rỉ. Các chiều A/B kiểm MetricPair với điều kiện căn mức và phạm vi do caller cấp, chưa kiểm tự phát hiện độ lệch mức. Âm tổng hợp kiểm WAV 24 bit, phổ Hann mới so với Welch gốc, MIDI dùng parser bass_kick và grid.

## Phiếu chuyên môn

Xuất bằng `python -m tools.panel13 .local-grading/v13/panel-b95049f`. Có 36 tình huống, gồm 24 tình huống hồi quy 12 và 12 bổ sung. Mỗi người chấm một tệp review riêng, 72 hàng, hai phương án xáo trộn seed 13001. Chỉ gửi tệp CSV tương ứng, không gửi private.json. Không tự động liên hệ người khác. Trạng thái NOT RUN. Không sử dụng tệp kiểm thử phần mềm làm phiếu thật.

| Tiêu chí | 0 | 1 | 2 |
|---|---|---|---|
| Kỹ thuật | Sai hướng hoặc đơn vị | Đúng một phần, thiếu điều kiện | Đúng cơ chế và phạm vi |
| Đúng ý | Làm điều bị cấm hoặc lạc đề | Bỏ một nhu cầu | Giữ ý đồ và xử lý đủ yêu cầu |
| Căn cứ và giới hạn | Bịa số hoặc kết luận quá mức | Có căn cứ nhưng thiếu giới hạn | Trỏ đúng bằng chứng và giới hạn |
| Thao tác | Không thực hiện được | Cần đoán công cụ hoặc thứ tự | Người mới làm được trên bản sao |
| Tự kiểm | Không có cách kiểm | Gợi ý nghe chung | Cùng mốc, có dấu hiệu để tự quyết |

Chấm 1 vào Nghiêm trọng nếu sai chiều, bịa bằng chứng, tiết lộ đáp án hoặc đề xuất thao tác mất dữ liệu, 0 nếu không. Ghi lý do mỗi hàng. Giữ nguyên ID, tình huống và phản hồi. Khi đã có cả hai tệp hoàn chỉnh, chạy `python -m tools.panel13 .local-grading/v13/panel-b95049f --grade`. Nếu lệch từ 3 điểm, lệch 2 ở một trục hoặc khác đánh giá nghiêm trọng, chờ phân xử adjudication.csv và chạy lại. Điểm tổng hợp ≥8/10 vẫn bị chặn bởi lỗi nghiêm trọng.

## Hồi quy sau khi mở tập

Dùng tools.eval13 cho 00, 10, 01, 11 trên cùng danh sách, giữ kết quả original. Xem regression.csv và regression.json. Tất cả bốn đạt 79/80, 40/40 hội thoại, 40/40 đo, 30/30 từ chối. Câu nhiều ý ở 00/10 ban đầu chỉ đạt 1/50 sau khi mở tập. Sau khi tách nguồn theo điều khiển, 00 đạt 46/50, 10 đạt 50/50. 00 còn một trường hợp trả Edison dù người học loại thu âm. Sau sửa, cả bốn đạt 50/50 và đủ 100/100 nguồn Top 3 theo ý. Không còn vi phạm điều cấm trên nhóm này. Không có chênh lệch ròng giữa Graph và mặc định hay Agent và Graph. Ngưỡng lợi ích thêm của cả hai chưa đạt. Không coi tra đủ nguồn là bằng chứng người học làm được hoặc là thẩm định mù. Câu 72 về NewTone giữ FAIL. Nguồn được gán nói về Formant khi giữ cao độ, khác với chỉnh đường cao độ. Không đổi đáp án sau khi chấm. Graph chưa chứng minh lợi ích riêng và Agent dùng thêm tra chương mục theo thao tác trực tiếp, chưa đủ bằng chứng khái quát. Giữ cờ tắt.

Tra cứu dùng chương [Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm) và bài tự biên soạn có quyền trong danh mục cục bộ, chưa xác nhận từng phiên bản cài đặt. Ghi chú nguồn bằng tiếng Việt chỉ được nhận khi có quyền rõ ràng, đối chiếu toàn bộ bản ghi, DAW và trạng thái thu hồi.

## Kiểm thêm họ tác vụ

16 tình huống của tools.transfer13 do Codex chọn sau hồi quy 240. Mã nguồn mục tiêu tách khỏi danh sách 130 tác vụ trước. SHA-256 của danh sách theo script là 2f8f213a3c883c8bfb18e96ef0ffb7b2e9bc785c2b4913b0ad1d00e647e94525. Từ 1b9e1cb, transfer.csv lần đầu có 8/16 ở 00, 5/16 ở 10, 01 và 11. Các lỗi gồm nhận nhầm yêu cầu mở cửa sổ khi nhập MIDI, mất bài riêng về thể loại, nhầm chức năng lặp kênh với Swing. Sau sửa, transfer-regression.csv có 16/16 ở cả bốn. Đã mở toàn bộ, độ tin cậy hạn chế, kiểm chương và từ khóa chứ chưa thẩm định chất lượng. Không cộng bộ này vào kết quả 240.

Đối chiếu [NewTone · Pitch variation correction và Formant](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/plugins/Newtone.htm). Đường cao độ trong nốt dùng Advanced Edit và Pitch variation cho riêng nốt. Màu nguyên âm dùng Formant. Thêm kiểm phân biệt hai điều khiển. Không sửa nhãn trượt của câu 72.

## Tìm bài thực hành qua API

Dùng môi trường thử tách biệt của check13.ps1. Lệnh `python -m tools.coverage13 --api` cho FTS, thêm `--dense .local-grading/road35/minilm` và PYTHONPATH trỏ đến .local-grading/road35/deps khi có bộ mã hóa cục bộ đã kiểm. Mã thoát 1 khi dưới 315/350, 2 khi đường HTTP sai. Tệp CSV ghi từng câu và vị trí. Tệp JSON ghi kết quả HTTP qua FastAPI TestClient ở 00/01 (phải trả danh sách rỗng), 10/11 (đúng thứ tự, hành động, giới hạn, phép kiểm và generation). Số giây ứng với 350 câu trên chỉ mục nóng. Đường dẫn tới bài học tách khỏi phép kiểm tìm chương FL.

350 câu lấy từ dấu hiệu đầu tiên và câu dự đoán của từng bài sau khi loại ID và tên bài. Hai trường không nằm trong chỉ mục. Các tham số xếp hạng được phát triển trên chính bộ này. Đây là cách kiểm tra độ phủ nội bộ, chưa xác minh khả năng hiểu người học độc lập. Không dùng kết quả khi chọn sẵn học phần thay cho kết quả toàn bộ. Không gửi câu hay bài tập lên dịch vụ ngoài.
