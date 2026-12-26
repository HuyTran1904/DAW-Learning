# Gemini trên PC · 26/12/2026

**BLOCKED** cho tài khoản thật. Cờ DAW_GEMINI_LIVE chưa bật. Không có sổ xác nhận đồng ý tại đường dẫn mặc định. Chưa dùng khóa để truy vấn metadata. Chưa gửi suy luận. Không xác nhận hóa đơn hoặc tín dụng. L1, L2 và L3 chỉ qua mô phỏng HTTP với Edge. Biên nhận trong .local-grading/v12/receipts phân biệt rõ mock và live. Tổng mẫu live không dùng để suy p95 hoặc chứng nhận chất lượng.

Đối chiếu [danh mục Google](https://ai.google.dev/gemini-api/docs/models) và [Gemini Helium](https://ai.google.dev/gemini-api/docs/models/gemini-helium). Chỉ dùng gemini-helium, không chuyển dự phòng sang model khác. Cửa sổ 1.048.576 token, đầu ra mặc định đến 65.536. Kiểm [models.get](https://ai.google.dev/api/models) trước lượt thử tự động, yêu cầu generateContent. REST v1beta dùng x-goog-api-key ở backend, [JSON Schema](https://ai.google.dev/gemini-api/docs/structured-output) LessonChoice, [suy luận minimal](https://ai.google.dev/gemini-api/docs/thinking), không dùng công cụ ngoài. Mỗi lượt giới hạn phần vào bằng kích thước UTF-8 cộng biên dự phòng 14.000 và đầu ra 1.280 token.

Theo [bảng giá chuẩn](https://ai.google.dev/gemini-api/docs/pricing#gemini-helium), 1,50 USD trên một triệu token vào và 7,50 USD trên một triệu token ra gồm suy luận. Ước tính bằng promptTokenCount và tổng candidatesTokenCount với thoughtsTokenCount, chỉ đối soát khi khớp tổng. Giữ 0,0306 USD khi chưa rõ. Tối đa ba lần gửi kể cả lần lỗi và 0,10 USD dự toán cộng dồn, áp dụng thêm hạn mức tháng. Kiểm [billing](https://ai.google.dev/gemini-api/docs/billing) theo đúng dự án. Không trừ tín dụng giả định.

Mỗi ca qua backend và DOM sản phẩm. L1 kiểm câu hỏi kick và bass cùng nguồn, L2 kiểm hai nốt hi-hat tự tạo tại tick 240 và 2160, độ lệch +30 → 0 và 0 → −24. Đọc tại server trước khi so mã câu tự kiểm với DOM vì Edge có thể bỏ bản sao phản hồi MIDI lớn. L3 yêu cầu hai ý, thay đổi công cụ và đủ nguồn. Trước mỗi lượt thật runner chạy mô phỏng độc lập rồi so dấu vân tay ngữ cảnh trước khi cho gửi. Phần model chọn thứ tự căn cứ, cách thử và câu hỏi tự kiểm bị giới hạn. Lời kết luận lấy từ ứng dụng. Không xác minh ngữ nghĩa tự do, không coi việc qua schema là thẩm định sư phạm.

## Thao tác từ checkout đã build

Chạy lệnh xem sổ trước. Dry-run không cần khóa, dùng HTTP mô phỏng và sổ tạm. Có thể chọn riêng --case L1, L2 hoặc L3.

~~~powershell
.\.venv\Scripts\python.exe -m tools.live12 --report
.\.venv\Scripts\python.exe -m tools.live12 --dry-run
~~~

Chỉ chủ máy có quyền bật DAW_GEMINI_LIVE cho cửa sổ PowerShell mới sau khi xem dự toán, cấu hình GEMINI_API_KEY bên ngoài terminal, chọn Gemini và xác nhận hạn mức trong Hồ sơ. Khi đã bật, lệnh dưới đây có thể phát sinh phí. Không thay đổi DAW_LIBRARY. Mỗi lượt tra metadata trước khi gửi và dừng nếu quyền, giá trần hoặc preflight không khớp. Hết suất thì giữ thứ tự L3, L2, L1. Không cấp lại suất đã gửi.

~~~powershell
try {
  .\.venv\Scripts\python.exe -m tools.live12 --run --resume
} finally {
  Remove-Item Env:DAW_GEMINI_LIVE -ErrorAction SilentlyContinue
}
~~~

Nếu đã gửi nhưng không có usage đáng tin, giữ nguyên khoản dự phòng. Người vận hành cần kiểm tra dự án, thời gian và request ID trong chứng từ nhà cung cấp. Chỉ khi có xác nhận rõ không phát sinh phí mới dùng công cụ đối soát bên dưới với ID và tệp thực. Không lấy mã 403 hay log lỗi làm chứng từ. Công cụ lưu hash chống trùng, không xác minh được nội dung chứng từ thay con người. Không chỉnh SQLite tay.

~~~powershell
.\.venv\Scripts\python.exe -m tools.reconcile12 REQUEST_ID --proof DOCUMENT_PATH --confirmed-no-charge
~~~

## Đối chiếu cuối

L1, L2, L3 mô phỏng đã qua trên SHA df24afa với index 94021ba9. Xem [biên nhận đã lọc](acceptance.json). Không lấy chi phí mô phỏng làm usage thật. Sổ gốc chưa có consent, cờ chưa bật. BLOCKED 0/3 ca thật đã chạy, 0 request đã gửi, không có token hoặc ước tính do gửi thử, giữ 0 USD. Trần thử còn tối đa 3 lượt và 0,10 USD, phụ thuộc quyền và hạn mức tháng. Chưa kiểm hóa đơn. Nếu chỉ có một suất, ưu tiên L3.
