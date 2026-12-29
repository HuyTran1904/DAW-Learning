# DAW Learning 15.0.1 · Nghiệm thu Gemini thật trên PC · text-5

**Chưa đạt toàn bộ.** G1–G4 qua kiểm tích hợp. G5 bị từ chối tại phần giải thích. Đã dừng, không gửi lại, không gửi G6 và đã thu hồi quyền. Đây là kết quả của bản `9516da9` trên nhánh `fix/daw-learning-15-0-1-coach-pc`. Không gán kết quả này cho thay đổi về sau.

## Biên nhận thật ngày 29/12/2026

Quyền riêng G1–G6 được kích hoạt tại Studio lúc 15:21:32 và xác minh thu hồi lúc 15:22:22 giờ Việt Nam. Metadata hợp lệ. Cả năm lượt dùng `gemini-3.1-flash-lite`. Chỉ gửi phiếu thử bằng văn bản. Các phép đo dùng tệp tổng hợp giống hệt ở mô phỏng và lần thật. Tệp ở lại máy. Không gửi câu hỏi, đường dẫn hoặc sổ học cá nhân. Quyền hằng ngày không đổi.

| Ca | Giờ | HTTP | Token vào / ra | ms | USD ước tính | Số trường áp dụng | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 · Bỏ chọn | 15:21:39 | 200 | 548 / 233 | 1.610 | 0,00048650 | 6 | LIVE PASS |
| G2 · Lực đánh | 15:21:46 | 200 | 552 / 234 | 3.079 | 0,00048900 | 6 | LIVE PASS |
| G3 · Kick và bass | 15:21:54 | 200 | 692 / 236 | 2.625 | 0,00052700 | 6 | LIVE PASS |
| G4 · MIDI | 15:22:02 | 200 | 824 / 371 | 8.187 | 0,00076250 | 6 | LIVE PASS |
| G5 · WAV | 15:22:16 | 200 | 919 / 269 | 2.547 | 0,00063325 | 0 | FAIL |
| G6 · Giảng lại | — | — | — | — | 0 | — | NOT RUN |

Đã so từng yêu cầu với SQLite, dấu vân tay bản dựng, mã model, token và giao diện. Tổng 3.535 token vào và 1.343 token ra. Không có trường token suy luận riêng. Tổng token khớp từng lượt. Theo [giá Standard của Google](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite), 0,25 USD mỗi triệu token vào dạng chữ và 1,50 USD mỗi triệu token ra gồm suy luận. Đợt này ước tính **0,00289825 USD**, gồm G5. Lịch sử trước đợt 0,01619275 USD. Tổng **0,01909100 USD**, dưới 0,10 USD. Sổ đã đóng, còn 0 lượt cấp quyền, 0 USD treo. Các con số là ước tính theo token, chưa phải hóa đơn.

## Rà từng thẻ trên Edge

- G1 có hướng dẫn giữ Ctrl, nhấp lưới trống rồi thả Ctrl và phím Ctrl+D trên thẻ của ứng dụng. Gemini còn dùng cụm “trạng thái tự nhiên” thiếu cụ thể. Khi thử trên bản sao, kiểm vùng chọn mất đi, số nốt, vị trí và trường độ không đổi. Màu nốt còn phụ thuộc giao diện.
- G2 dùng đúng tên kênh và tự kiểm điểm nhấn thay cho độ đầy. Nghe từng kênh rồi nghe chung ở cùng tempo. Kiểm nhạc cụ có đáp ứng lực đánh trước khi kết luận.
- G3 nói rõ chưa có bản thu, nêu che lấp như giả thuyết và hỏi về đầu vào ngoài của bộ nén. Lặp một ô với bass riêng rồi thêm kick, so lúc kick vào và giữa hai cú ở cùng mức. Chưa thể quy cho dải tần cụ thể.
- G4 lần này đã nêu đúng ô đầu gần lưới hơn, ô sau xa hơn, giữ giả thuyết độ nhún và không dùng “lệch pha”. Cách kiểm độc lập ở dưới.
- G5 có lỗi `format / scope / explanation / level_vocabulary / unclassified`. Chưa biết từ nào hoặc câu bị loại có đúng về chuyên môn hay không. Không lưu phản hồi thô. Edge giữ thẻ đo và hướng dẫn bật cân RMS, nghe cùng mốc và đảo thứ tự. Trên cặp WAV tổng hợp 48 kHz, B bằng khoảng nửa biên độ A, B trừ A khoảng −6,0206 dB RMS. Sau cân mức có thể nghe giống nhau. Phép đo chưa cho thấy thay đổi phối khí.
- G6 cần G5 được chấp nhận trong cùng đợt và cùng bản dựng. Không dùng lượt còn lại sau khi gặp lỗi. Chưa đánh giá được lời giảng lại thật hoặc kết quả học tập của học viên. Không tuyên bố đã nghe bằng tai trong FL Studio.

## Kiểm chứng trước khi gửi

- Trên PC, nhóm đầu về lực đánh và thời điểm đầu nốt có 32 ca mới trượt trước sửa. Sau sửa cả 251 ca liên quan qua. Lượt đầu về WAV có 20/34 ca trượt, gồm cả từ chối nhầm, bỏ lọt kết luận và thiếu chẩn đoán. Các câu đối chứng do nhóm phát triển viết. Chúng không tiết lộ câu G5 của text-4.
- Mỗi nốt thay đổi có nhãn so khoảng cách B và A tới lưới. Với mẫu PPQ 480, ở ô đầu B vào sớm hơn A 16 tick và gần mốc hơn. Ở ô sau B vào muộn hơn A 12 tick và xa mốc hơn. Với 55 → 65 tick, mốc gần nhất chuyển từ 0 sang 120. Hai khoảng cách bằng nhau dù B vào muộn hơn. Nếu tập độ nhún, gõ theo từng bản với click rồi tắt click để tự so. Các số đo này chưa cho biết âm sắc hay pha âm thanh.
- Bộ lọc kiểm cụm từ về so mức trong ngữ cảnh, ví dụ “so sánh hai bản một cách công bằng”. Không thêm quyền suy diễn nhạc cụ, khác biệt còn lại sau cân mức hoặc năng lực nghe. Giữ nguyên nội dung câu được chấp nhận. Khi gặp từ ngoài phạm vi, chỉ ghi trường, mã lỗi và nhóm từ vựng định sẵn, không lưu câu, từ cụ thể hay mã băm của câu bị loại. Nhóm từ chỉ báo hiệu cần rà lại. Biên nhận cũ thiếu nhóm vẫn hiển thị `unknown`.
- Giảng lại tập trung vào một mốc ngắn. Giữ phép đo và giới hạn, đối chiếu dấu vân tay của lời giải thích và bài thử, không gửi lại câu cũ. Ba câu hợp lệ cho G5 dài hơn 16 từ bị chặn đúng mã `simplify_length` ở G6. Kiểm lại cả câu ngắn tương đương.
- Mốc sửa `97094f2` qua 514/514 Python, 9/9 Vitest, lint, TypeScript, build và 20/20 Edge. Nhóm hội thoại riêng ban đầu qua 56/57 khi dựng giao diện đồng thời. Trong lần trượt, sổ mô phỏng có G5 và chưa có G6. Sau khi build ổn định, nguyên nhóm qua 57/57 và ca đơn qua thêm ba lần. Đối chứng chỉ trên thư mục tạm cho thấy khi thiếu hoặc thay trang vào giữa hai lượt, G6 dừng ở `context` trước khi gửi. Chưa đủ bằng chứng kết luận chính xác lỗi cũ do bước build. Các lần kiểm cuối chạy tuần tự.
- Bản `681abd2` chỉ đổi mã hợp đồng sang `15.0.1-text-5` và cập nhật tiến độ. Qua 243/243 Python trước khi chốt. Lượt đầu trên 681abd2 trượt một ca Edge ở bước xác nhận sau khi giảng lại (19/20). Ghi nhận tại `9e19fc68-7e40-4b23-9b60-953e668015df`. Lệnh dò đầu không thu được ca vì đứng sai thư mục. Chạy lại từ frontend đã tái hiện được việc tiêu đề lấy mất tiêu điểm của nút xác nhận trước khi nhấn Enter (`a508dadf-9f7c-44fc-afcc-0e22c249f439`). Sửa để tiêu đề nhận tiêu điểm lúc React gắn nội dung mới, trước khi người dùng di chuyển. Ca hồi quy và ca cũ cùng qua ba lần liên tiếp (`ff552409-4378-41ec-8337-2210fced6a8f`), giữ nguyên thời hạn chờ. Toàn bộ bước này thực hiện trước khi kích hoạt quyền.
- Bản khóa `9516da9` qua 105/105 Python, 4/4 Vitest, lint, TypeScript và build. Edge headless dùng một worker, tắt GPU, 21/21 ca trong bốn tệp, gồm 1366×768, 1536×864, 1920×1080 và zoom 125%. Không thử lại, không bỏ qua. Các nhóm Python có ca trùng. Có cảnh báo AnyIO cũ trong Starlette, chỉ thị `use client` của React Router khi build và cờ màu của Node.
- 6/6 ca mô phỏng qua trên bản khóa. Chỉ đánh giá tích hợp mô phỏng ở bước này. Không chạy lại toàn bộ Edge, không đóng gói hoặc phát hành.

### Đối chiếu cục bộ

| Việc kiểm | Mã trong `.local-grading/v151` |
|---|---|
| Giao diện và bằng chứng trên 97094f2 | `e0a610c7-5d2a-4de3-a6de-7412d7e0252c` |
| Lần hội thoại trượt và chạy lại | `ac299935-0852-442d-9810-42abbc95b12f`, `09a6fd2d-2477-49b4-ba5a-dfb1098cd1e9` |
| Ba lần ca đơn và đối chứng thay trang | `0ef3681a-025c-40d9-ae6f-575f4a8054e4`, `eca151d9-971d-4904-b1b1-e09bdbde52cd` |
| Quyền và bộ lọc trên text-5 | `06a70a43-6679-4c2e-ad03-83dc91343768` |
| Bản khóa, danh sách ca, ảnh và đối chiếu mô phỏng | `87cdb0aa-6466-469e-b674-2d85734f1e5f` |
| Kiểm quyền, thời gian và biên nhận đã lọc | `gemini-151-t5-e7d197f3-a207-42fb-ad54-4ccf7c560ee9/verification.json` |

Mô phỏng tại `.local-grading/v15/dry-1798532449065131500`. SHA-256 mã chạy `be3580e59df21c7efc569564ed64b916a058797f05678c44a6371cacdcc9a218`, trang vào frontend `6e407338acee83d61fc6554b9d2d67b1329f4ffe029b4e49c64fc8111f0172bb`. Không dùng lại quyền của đợt này.
