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


## Lượt đầu · 76d70d2

Quyền riêng 24 giờ, 6 lần sinh, tổng 0,10 USD do chủ máy phê duyệt. Khóa runtime f58fe83839ea1401c7a554c35d00ca9dadb110b679d5ed95550aacd7ef97a832. Chạy trên Edge headless bằng cổng ứng dụng tạm, cùng màn hình và API gửi thường ngày. G1 nhập câu ngoài danh mục cố định về bỏ chọn nốt sau Ctrl+A. Chỉ gửi ý định, thao tác và phép đo thử. Chạy qua sổ kiểm thử riêng. Chưa kiểm chi thật bằng sổ hằng ngày.

|Ca|HTTP|Token vào / ra|ms|USD ước tính|DOM và rà soát|
|---|---:|---|---:|---:|---|
|G1|200|540 / 250|3375|0,00051000|FAIL format, không áp dụng. Ảnh chụp lúc còn đang chờ nên không dùng làm bằng chứng fallback.|
|G2|200|544 / 229|2296|0,00047950|Hiện đủ sáu trường, khớp sổ. FAIL sư phạm vì hỏi về tín hiệu ngoài khi bài là lực trống.|
|G3|200|549 / 231|2156|0,00048375|FAIL ở bước kiểm lời văn, giữ ngoại tuyến.|
|G4|200|669 / 294|3500|0,00060825|Hiện sáu trường, nói về hai vị trí MIDI. Chênh lệch từng ô nằm ở thẻ đo cục bộ.|
|G5|200|680 / 296|3469|0,00061400|FAIL ở bước kiểm lời văn, thấy thông báo chuyển ngoại tuyến.|
|G6|—|—|—|—|BLOCKED vì G5 không áp dụng được.|

Tổng 5 lần gọi, 3 lần chuyển ngoại tuyến, 2 lần hiển thị, 0,00269550 USD theo token. Cả năm có ID phản hồi và đúng phiên bản model. Không có trường token suy luận riêng trong biên nhận. Tổng token khớp. Không còn khoản giữ chỗ, đã thu hồi quyền. ID, chi phí và digest ở các thư mục riêng live-1798441450125067600, live-1798441506303716200, live-1798441522638730700, live-1798441538776778500. Không lưu nội dung bị loại. Chưa kết luận từ cụ thể nào gây lỗi G3 hoặc G5. Không suy diễn kết quả thử sang hợp đồng khác.

## Lệnh của người kiểm thử

Chỉ chạy sau khi có quyền dành riêng cho đúng hợp đồng và build. Xem --report và --preflight trước mỗi đợt. Nếu bị ngắt, kiểm lại sổ và chỉ chạy --resume cho các ca chưa gửi. Không dùng --run để thử lại lỗi.

```powershell
.\.venv\Scripts\python.exe -m tools.live15 --run --cases G1 --g1-question "Trong Piano roll em lỡ bấm Ctrl+A, làm sao bỏ chọn mà vẫn giữ đủ nốt vừa gõ?"
.\.venv\Scripts\python.exe -m tools.live15 --resume --cases G2 G3 G4 G5 G6
```

Hợp đồng 15.0-text-2 giữ chung tổng 0,10 USD cho phần kiểm thử kể cả tiền đã chi ở hợp đồng trước. count và cases theo hợp đồng, spent và held cho toàn bộ chiến dịch kiểm thử. Phải phê duyệt lại khi thay đổi bản dựng. Lệnh --report chỉ đọc.

## Đợt hai · d6dc7c4

Chủ máy duyệt tối đa 6 lượt cho bản sửa, 24 giờ, trần chung 0,10 USD. Trước khi gửi, thay đổi khóa React để đóng được hộp thoại Workshop, kiểm lại preflight trên ef75214a21c903a640bd28f17c0f8c856120550d597247db4a0ff7911c873c94, giữ hạn hết quyền ban đầu. Không gửi lại ca trượt trong cùng đợt.

|Ca|HTTP|Token vào / ra|ms|USD ước tính|Kết quả|
|---|---:|---|---:|---:|---|
|G1|200|402 / 249|3219|0,00047400|Loại lời giảng, không áp dụng.|
|G2|200|404 / 231|2062|0,00044750|Loại ở câu giải thích. Khớp chuỗi tang sau bỏ dấu.|
|G3|200|434 / 238|2281|0,00046550|Hiện đủ sáu trường, còn hỏi về bộ nén thay vì xác định công cụ hiện có. Câu tự kiểm ngầm giả định kết quả nghe.|
|G4|200|530 / 271|2453|0,00053900|Hiện đủ sáu trường, đề nghị gõ và đếm, chỉ hai ô ở thẻ.|
|G5|200|539 / 331|2515|0,00063125|Loại ở câu giải thích. Khớp chuỗi nang sau bỏ dấu.|
|G6|—|—|—|—|BLOCKED sau G5.|

Tổng đợt 0,00255725 USD. Cộng cả hai 0,00525275 USD. Đã thu hồi quyền, không bật sử dụng hằng ngày. Xem live-1798449967681636100, live-1798449999060388800, live-1798450012804467700. Hai chuỗi mất dấu không đủ xác định từ gốc. Kiểm bằng câu độc lập tái hiện được từ đồng hình khi bỏ dấu. Không lưu lời giảng bị loại. Bản 15.0-text-3 phân biệt một số danh từ có dấu, kiểm lệnh sau đoạn miêu tả và chặn việc đoán người học đã nghe ra. Chỉ lưu mã lỗi theo loại, chỉ số trường và biên nhận đã lọc. Không áp dụng biên nhận đợt hai cho đợt ba.

## Đợt cuối · 4aed897

Chủ máy cho phép đợt cuối tối đa 6 lượt, 24 giờ, cùng trần 0,10 USD cho cả ba đợt. Phiên bản 15.0-text-3. Đã xác minh 6 ID ứng dụng, 6 ID nhà cung cấp khác nhau, sáu trường của mỗi phản hồi khớp DOM và chi phí SQLite, model yêu cầu và model trả về cùng là gemini-3.1-flash-lite, HTTP 200, không fallback. Không có trường token suy luận riêng. Dùng tổng usage trả về. Sổ xác nhận không còn chi phí dự phòng. Đã thu hồi quyền sau G6. Cả hai quyền đều tắt khi hoàn tất.

|Ca|Token vào / ra|ms|USD ước tính|Lượt còn lại|Đã quan sát trong Edge|
|---|---:|---:|---:|---:|---|
|G1|490 / 227|1937|0,00046300|5|Câu mới về Ctrl+A. Nguồn fl-edit, hướng dẫn tự kiểm màu và vùng chọn. Ví dụ khá chung.|
|G2|484 / 236|2531|0,00047500|4|Nguồn fl-velocity. Kênh kick lên, hi-hat xuống và giữ tempo do máy chỉ. Lời giảng nêu nghe riêng rồi nghe chung.|
|G3|518 / 229|2281|0,00047300|3|Hỏi đang có bộ nén nào nhận tín hiệu ngoài. Không yêu cầu mở Limiter.|
|G4|610 / 276|2172|0,00056650|2|MIDI hai vị trí 24 → 8 và 6 → 18 tick ở thẻ cục bộ. Model đề nghị gõ theo nhịp và lưu ý độ nhún.|
|G5|619 / 308|2969|0,00061675|1|A/B WAV ở cùng mốc sau cân mức, nghe đổi thứ tự. Không kết luận bản to hơn hay hơn.|
|G6|650 / 305|2484|0,00062000|0|Cùng phép đo, giải thích khác, gõ nhịp rồi nghe lại. Giới hạn sư phạm ở dưới.|

Nguồn thử là dữ liệu tổng hợp trên máy. Mỗi ca mở một phiên Edge riêng. G6 tái lập đúng cặp thử và tùy chọn của G5, nhấn yêu cầu dễ hơn bằng giao diện. Kiểm cùng revision và hash giải thích khác nhau. Không suy ra model nhớ lịch sử hội thoại. G1 qua giao diện hỏi thường ngày với quyền của chiến dịch. Không cấp quyền gửi từ sổ sử dụng hằng ngày.

Đợt cuối 3371 token vào, 1581 token ra, tổng 0,00321425 USD theo giá chuẩn. Cả ba đợt gửi 16 lượt, 6 lần bị loại về ngoại tuyến ở hai đợt đầu, 10 lần áp dụng. Tổng 0,008467 USD ước tính, không phải hóa đơn. Không mở thêm quyền. Xem receipts.json chỉ có hash ID và trường kiểm chứng, build.json cho SHA, KB và tài sản. Biên nhận riêng và ảnh nằm tại live-1798450230602788300 và live-1798450245179510000. Không đưa vào gói.

### Giới hạn khi học

G6 đưa ra giả thuyết về cách xếp lớp dù bản thử chỉ khác gain. Không có dữ kiện xác nhận thay đổi phối khí. G5 dùng cách nói tuyệt đối về thói quen nghe, không dùng làm đánh giá năng lực học viên. Khi thẻ đo cho biết hai dạng sóng trùng trong sai số, hãy cân mức, đổi thứ tự A/B ngay cùng mốc và chấp nhận có thể không nghe ra khác biệt. Để kiểm việc đổi lớp nhạc, tạo bản mới chỉ tắt một lớp trong FL rồi xuất cùng khoảng, cân mức và so lại. Kết quả live xác nhận đường gửi và hiển thị. Chất lượng giảng dạy độc lập vẫn cần chấm.
