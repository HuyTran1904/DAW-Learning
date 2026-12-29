# DAW Learning 15.0.1 · Sửa WAV sau đợt text-5

**Mốc lịch sử** · Bản sau đã [kiểm G5 và G6 với Gemini thật](GEMINI-LIVE-PC.md). Phần dưới chỉ mô tả việc chuẩn bị trên bản cũ.

[Kết quả thật trên 9516da9](GEMINI-TEXT-5.md) vẫn là G1–G4 đạt tích hợp, G5 bị loại ở phần giải thích, G6 chưa gửi. Máy không lưu phản hồi bị loại. Không có căn cứ xác định câu đó sai chuyên môn hay bộ lọc thiếu từ.

**Bản sửa `c791e6e` mới được kiểm ngoại tuyến.** Chưa có phản hồi Gemini thật theo định dạng mới. Không dùng biên nhận text-5 làm bằng chứng cho bản sửa.

## Thay đổi ở G5 và G6

- Chỉ áp dụng khi hai dạng sóng trùng trong sai số sau cân mức hoặc tín hiệu quá yếu. MIDI, một WAV riêng và cặp WAV có thay đổi khác vẫn dùng câu văn trực tiếp.
- Định dạng `level_words_v1` giới hạn từ vựng ngay trong yêu cầu sinh. Sáu trường đều do model viết, mỗi trường là một dãy tiếng Việt theo thứ tự đọc. Model chọn từng tiếng, không chọn cả câu có sẵn. Máy ghép bằng khoảng trắng, viết hoa chữ cái đầu và thêm dấu kết câu. Nội dung hiển thị vẫn là sáu trường văn bản. Phiếu bằng chứng không đổi.
- Từng trường được kiểm kiểu, số phần tử và vốn từ. Câu hoàn chỉnh vẫn phải phù hợp với phép đo, nhiệm vụ và giới hạn nghe. Ví dụ, câu khẳng định người học đã nghe ra khác biệt bị từ chối ngay cả khi mỗi từ riêng lẻ đều hợp lệ. Câu hỏi phải có dấu hiệu hỏi. Bài thử và bước tự kiểm phải hướng dẫn hành động. Không thay thế lời bị loại bằng câu gắn nhãn Gemini.
- Với G6, phiếu phải khớp G5 cùng đợt, bản dựng, định dạng, bằng chứng và mã đo. Lời giải thích và bài thử ngắn, tối đa 16 tiếng mỗi câu, không trùng câu trước. Nếu đã thử đảo thứ tự, hướng dẫn che tên và so cùng mốc. Tín hiệu yếu thì xuất lại đủ rõ rồi đo lại.
- [Tài liệu cấu trúc phản hồi của Google](https://aistudio.google.com/docs/structured-output#json-schema-support) mô tả các ràng buộc sử dụng. Kiểm JSON Schema trên máy chưa chứng minh nhà cung cấp chấp nhận độ phức tạp của schema hoặc viết tiếng Việt tự nhiên. Vốn từ có giới hạn có thể khiến câu thiếu tự nhiên. Cần đọc từng thẻ của lần kiểm thật kế tiếp.

## Bằng chứng trên PC

- Trước sửa, 7/7 ca định dạng mới trượt. Khi chuyển mô phỏng sang định dạng mới, 6/8 ca chưa đạt do thiếu tiếng và còn gợi ý đảo thứ tự sau khi đã thử. Sau sửa 8/8 đạt. Thêm 6 đối chứng, 5 ca ban đầu còn nhận câu cụt hoặc sai vai trò. Sau sửa 205/205 ca lọc nội dung và giảng lại qua.
- 509/509 Python liên quan qua tại `.local-grading/v151/9df5f178-6f1a-4f45-bb02-79a40cd9b399`. Trên commit chốt, nhóm hội thoại qua 119/119 Python, 4/4 Vitest, lint, TypeScript và build. Các nhóm có ca trùng.
- Đối chứng độc lập với JSON Schema Draft 2020-12 và bộ kiểm trên máy. Tám phiếu hợp lệ gồm cặp WAV ở hai chiều (−6,020612 dB RMS và +6,020612 dB RMS), lượt đầu, giải thích lại, đã đảo thứ tự và hai ca tín hiệu yếu. Từng phiếu được cài thêm từ “piano” lần lượt vào từng trường. Schema và bộ kiểm đều chặn 48/48 biến thể. Kích thước yêu cầu từ 9.562 đến 10.079 byte trước dự phòng, nằm trong giới hạn của ứng dụng.
- Edge headless một worker, 15/15 ca hội thoại và dự phòng, không skip hay retry. 6/6 MOCK PASS trên giao diện thật với bộ trả lời mô phỏng. Đối soát sáu mã yêu cầu, dấu vân tay lời giảng và SQLite. G5 và G6 cùng bằng chứng, khác lời giải thích và bài thử.
- Sổ thật sau thử nghiệm vẫn 0,019091 USD ước tính, không khoản treo, không còn quyền. Không đổi model, ngân sách, mã đợt đã thu hồi hay quyền hằng ngày. Chi phí thêm sau text-5 bằng 0 USD. Muốn nghiệm thu thật cần quyền riêng cho bản sửa. Không tiếp tục đợt đã đóng.

Thư mục kiểm cuối `.local-grading/v151/4fcca3a1-10b7-45c1-8267-03fe1a54a02c` có `coverage-00.json`, `word-schema-audit.json`, `post-live-checks.json` và ảnh. Không chạy build frontend trong lúc kiểm biên nhận. Mô phỏng ở `.local-grading/v15/dry-1798533040699633700`, SHA-256 mã chạy `8709832466957dce4244c1bfc15a605c3e4a9d81a12122d83e1f75d528eda2a9`. Kiểm nhanh từ gốc dự án trong PowerShell với môi trường riêng và tắt khóa API trong tiến trình thử.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_scope151.py tests/test_reteach151.py
.\tools\check15.ps1 -Suite focus -Slice dialogue -Flags 00 -Cases dialogue151.spec,fallback151.spec
.\.venv\Scripts\python.exe -m tools.live15 --dry-run
.\.venv\Scripts\python.exe -m tools.live15 --report
```
