# Gemini trên PC · đối soát 27/12/2026

**PASS kỹ thuật 3/3 trên c0532ab.** Đã dùng hết ba lượt thử tự động. Không chạy lại. Giá ghi dưới đây là cấu hình đã đối chiếu ngày 26/12, dùng để kiểm lại số liệu của lần chạy. Không suy p95 hay tỷ lệ chính xác chung từ ba mẫu.

| Ca | Giờ Việt Nam | Token vào / ra / suy luận | Thời gian sinh và xử lý | Ước tính USD | Kết quả |
|---|---|---|---:|---:|---|
| L3 | 10:16:04 | 910 / 63 / 0 | 2359 ms | 0,0018375 | Agent tìm thêm bằng graph, dùng cả S1 và S0 |
| L2 | 10:16:10 | 987 / 44 / 0 | 2390 ms | 0,0018105 | b2-grid, so hai vị trí trái chiều và mã câu tự kiểm trên DOM |
| L1 | 10:16:17 | 849 / 62 / 0 | 2500 ms | 0,0017385 | Câu hỏi kick và bass, dùng fl-mixer và trap-potila |

REST HTTP 200, provider gemini, model gửi và nhận gemini-helium, mỗi ca một lượt, kết quả applied trên giao diện. Các trường áp dụng là evidence_ids, method và check. Tổng 2746 token vào, 169 token ra, 0 token suy luận được báo. Chi phí theo usage 0,0053865 USD, giữ 0 USD. Hạn mức tháng còn 4,9946135 USD tại thời điểm đọc sổ. Trần thử nghiệm theo số lượt đã hết dù tổng ước tính dưới 0,10 USD. Hóa đơn thực chưa xác minh.

Dùng lệnh chỉ đọc bên dưới tại checkout gốc để kiểm sổ với từng biên nhận. Lệnh không kết nối Google và không cập nhật SQLite.

~~~powershell
.\.venv\Scripts\python.exe -m tools.accept12
~~~

Đối chiếu [danh mục Google](https://ai.google.dev/gemini-api/docs/models) và [Gemini Helium](https://ai.google.dev/gemini-api/docs/models/gemini-helium). Chỉ dùng gemini-helium, không chuyển dự phòng sang model khác. Cửa sổ 1.048.576 token, đầu ra mặc định đến 65.536. Kiểm [models.get](https://ai.google.dev/api/models) trước lượt thử tự động, yêu cầu generateContent. REST v1beta dùng x-goog-api-key ở backend, [JSON Schema](https://ai.google.dev/gemini-api/docs/structured-output) LessonChoice, [suy luận minimal](https://ai.google.dev/gemini-api/docs/thinking), không dùng công cụ ngoài. Mỗi lượt giới hạn phần vào bằng kích thước UTF-8 cộng biên dự phòng 14.000 và đầu ra 1.280 token.

Theo [bảng giá chuẩn](https://ai.google.dev/gemini-api/docs/pricing#gemini-helium), 1,50 USD trên một triệu token vào và 7,50 USD trên một triệu token ra gồm suy luận. Ước tính bằng promptTokenCount và tổng candidatesTokenCount với thoughtsTokenCount, chỉ đối soát khi khớp tổng. Giữ 0,0306 USD khi chưa rõ. Tối đa ba lần gửi kể cả lần lỗi và 0,10 USD dự toán cộng dồn, áp dụng thêm hạn mức tháng. Kiểm [billing](https://ai.google.dev/gemini-api/docs/billing) theo đúng dự án. Không trừ tín dụng giả định.

Mỗi ca qua backend và DOM sản phẩm. L1 kiểm câu hỏi kick và bass cùng nguồn, L2 kiểm hai nốt hi-hat tự tạo tại tick 240 và 2160, độ lệch +30 → 0 và 0 → −24. Đọc tại server trước khi so mã câu tự kiểm với DOM vì Edge có thể bỏ bản sao phản hồi MIDI lớn. L3 yêu cầu hai ý, thay đổi công cụ và đủ nguồn. Trước mỗi lượt thật runner chạy mô phỏng độc lập rồi so dấu vân tay ngữ cảnh trước khi cho gửi. Phần model chọn thứ tự căn cứ, cách thử và câu hỏi tự kiểm bị giới hạn. Lời kết luận lấy từ ứng dụng. Không xác minh ngữ nghĩa tự do, không coi việc qua schema là thẩm định sư phạm.

## Phạm vi nghiệm thu

Bản dựng Edge có SHA-256 index 94021ba94c6a856894ea0e89723f03edc5d6c563bb6c285dd2eb49adc3f6e22d. Các biên nhận đã lọc nằm trong docs/v12/acceptance.json ở checkout gốc. tools.accept12 kiểm bản dựng, ID, digest preflight, thời điểm, trạng thái, token, phí và bằng chứng riêng từng ca. Ở L3, chapter trả về conflict, 0/2 ý. Agent gọi graph trong một bước bổ sung, đạt 2/2 từ fl-swing-mix và trap-potila rồi verify, finish. Gemini dùng cả hai nguồn. L2 xác nhận mã câu hỏi và vị trí ở máy, không lưu MIDI hoặc nguyên văn trả lời.

Sau c0532ab có sửa định tuyến và cách trình bày. tests/test_receipt_contract12.py so lại ba dấu vân tay của Context, dừng trước bước sinh. Cả ba trùng với lần thật. Không có lượt live mới trên mã đã sửa. Chưa thẩm định chuyên môn câu trả lời. Không chuyển trạng thái mô phỏng thành kết quả thật.

Nếu đã gửi nhưng không có usage đáng tin, giữ nguyên khoản dự phòng. Người vận hành cần kiểm tra dự án, thời gian và request ID trong chứng từ nhà cung cấp. Chỉ khi có xác nhận rõ không phát sinh phí mới dùng công cụ đối soát bên dưới với ID và tệp thực. Không lấy mã 403 hay log lỗi làm chứng từ. Công cụ lưu hash chống trùng, không xác minh được nội dung chứng từ thay con người. Không chỉnh SQLite tay.

~~~powershell
.\.venv\Scripts\python.exe -m tools.reconcile12 REQUEST_ID --proof DOCUMENT_PATH --confirmed-no-charge
~~~
