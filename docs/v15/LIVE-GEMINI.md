# Gemini trong Studio trên PC

Mở Studio → AI Coach → Gemini · gia sư. Hỏi như bình thường hoặc mở **Đo trên máy**. Kiểm thông tin trong **Xem dữ liệu gửi Google**. Duyệt dùng hằng ngày và gửi khi đồng ý. Mỗi lần sau vẫn cần xác nhận gửi. Kiểm nguồn bên trên lời giải thích, câu được áp dụng và ước tính cùng lượt còn lại. Khi chọn **Dừng gửi · về ngoại tuyến**, khoản đã gửi vẫn có thể tính phí. Kiểm quyền ở đúng thư viện đã dùng. Nhà cung cấp cũ trong Hồ sơ có đường gọi riêng. Chọn Ngoại tuyến tại đó nếu muốn ngừng cả đường cũ.

## Giới hạn

Ngày 28/12/2026 kiểm danh mục, GET model có khóa ở backend, [phiên bản ổn định và structured outputs](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite), [schema](https://ai.google.dev/gemini-api/docs/structured-output), [REST và usage](https://ai.google.dev/api/generate-content), [khóa](https://ai.google.dev/gemini-api/docs/api-key), [điều khoản](https://ai.google.dev/gemini-api/terms) và [giá chuẩn](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite). REST v1beta, gemini-3.1-flash-lite, x-goog-api-key chỉ tại backend. Chỉ gửi văn bản cấu trúc. Không gửi tệp hoặc câu nguyên bản. Gói miễn phí có thể dùng nội dung để cải thiện sản phẩm. Không suy ra quyền miễn phí từ key.

0,25 USD mỗi triệu token văn bản đầu vào và 1,50 USD mỗi triệu đầu ra gồm suy luận. Chặn đầu vào theo byte kể cả schema và dự phòng, tối đa 16.000 token dự toán. Đầu ra 2.048. Mỗi lượt dự phòng 0,007072 USD. Sáu lượt 0,042432 USD. Trần 0,10 USD, tối đa 6 lượt trong 24 giờ, cùng kiểm hạn mức tháng. Đối soát token theo giá chuẩn, chưa phải hóa đơn. Không tự gửi lại khi mất kết nối. Cần kiểm lại giá trước khi dùng nếu biểu phí thay đổi.

## Kiểm thử riêng của chủ máy

Duyệt tại **Gemini · gia sư → Quyền và chi phí → Duyệt riêng G1–G6** trên bản nguồn đã khóa. Chỉ dùng thư viện mặc định, không thay đổi quyền hằng ngày. Đọc sổ trước khi tiếp tục. Quyền cũ hoặc của build khác không áp dụng.

```powershell
.\.venv\Scripts\python.exe -m tools.live15 --report
.\.venv\Scripts\python.exe -m tools.live15 --preflight
.\.venv\Scripts\python.exe -m tools.live15 --dry-run
```

`--run` dành riêng cho chiến dịch đã duyệt chưa gửi. `--resume` chỉ xét ca chưa gửi. Hai lệnh này có thể phát sinh chi phí. Không chạy trong CI. Nếu preflight báo BLOCKED thì không có nghiệm thu thật. Chỉ đọc báo cáo đã lọc tại .local-grading/v15. Chỉ chấp nhận biên nhận có lượt thực, khớp sổ, build, usage, lời giảng và DOM.
