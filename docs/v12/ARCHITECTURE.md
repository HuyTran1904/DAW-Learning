# Coach PC 12 · luồng kiểm chứng

## Từ câu hỏi đến câu trả lời

```text
Studio → kiểm riêng tư và mục đích → hướng dẫn tại máy
        → tra chương FTS5 (tùy chọn MiniLM CPU) → kiểm độ phủ
            ├ đủ → kiểm nguồn
            └ thiếu → đường graph hoặc tra lại mục cụ thể → kiểm nguồn
MIDI → rubric75 → MetricPair và revision → chọn finding
WAV → DSP tại máy → số đo theo đoạn → kiểm cặp cùng phạm vi
             ↓
Nguồn và số đo hợp lệ → tối đa 4 ghi chú + số đo → Context
             ↓ nếu chọn Gemini, còn ngân sách và đồng ý
Giữ khoản dự phòng → 1 generateContent → đối soát usage
             ↓
ID + phương pháp + câu tự kiểm cho phép → kiểm lại → kết quả PC
```

Mặc định vẫn dùng bộ dạy tại máy. Lệnh thay giọng, tempo, hoàn tác, phát lại đi riêng qua music_request và turn36. Coach không ghi composition, XP hay sổ học. ABX và clap bị loại khỏi đường truy xuất mới. Lượt tự làm lại trong Studies ẩn mẫu và số đo cũ, không kèm quyền gọi AI.

## Phạm vi từng công cụ

| Bước | Dữ liệu được đọc | Điều kiện dừng |
|---|---|---|
| chapter | Truy vấn và danh mục được duyệt theo DAW | Đủ nguồn thì chuyển thẳng sang verify |
| graph | Tối đa 6 ý, 2 cạnh mỗi đường, ID mục trong generation hiện hành | Cấm nguồn bị thu hồi hoặc chuyển generation |
| refine | ID mục theo ý còn thiếu, không nhận đường dẫn | Không tăng độ phủ thì dừng |
| finding | Cặp đo của báo cáo hiện hành, cùng revision, đơn vị và vùng | Thiếu B chỉ mô tả A. Swing chủ đích không xếp tốt xấu |
| verify | Nạp lại chương từ SQLite, đối chiếu quyền, digest, phiên bản và danh mục | Sai căn cứ thì bỏ kết quả |
| tổng hợp | Câu hỏi, mục tiêu, trình độ, giới hạn, ghi chú biên tập và số đo | Không gửi tệp, URL, sổ hay âm thanh. Một lần sinh, không sửa JSON bằng lượt mới |

Bộ điều phối Python dựa trên quy tắc. Trần mỗi lượt là 6 bước công cụ, 2 lần đổi hướng, 4 giây cho truy xuất. Deadline được kiểm trước và sau công cụ đồng bộ, không ngắt cưỡng bức hàm đang chạy. Thời gian chờ sinh tối đa 27 giây. Lịch sử bước có mã công cụ, độ phủ, ID và thời gian, không ghi nội dung hội thoại vào log agent. Chỉ lưu báo cáo đánh giá trên bài tổng hợp.

## Dữ liệu

Graph cục bộ nằm trong DAW_KB/graph12. Từng snapshot JSON liên kết ID bài, kỹ năng, điều kiện, giả thuyết, phép thử, ngoại lệ, rubric và đoạn nguồn. Cạnh consider là giả thuyết. Cạnh test dẫn tới kiểm tra. Kết luận đã đo chỉ có thể đến từ DSP hoặc rubric ngoài graph. Kiểm 350 ID và chu trình tiên quyết khi biên dịch. Nguồn vắng hoặc thu hồi không được cấp đường mới. Con trỏ active được thay nguyên tử sau khi kiểm hash. Cache phân tích JSON theo chính bytes và hash. Không cache câu trả lời Gemini. Chỉ dùng ghi chú biên tập gốc trong kho có quyền dùng nội bộ, không trích tài liệu gốc để gửi.

Mỗi số đo giữ đơn vị, tiêu chí và revision. Dấu lệch và khoảng cách đích là hai thông tin khác nhau. Dùng quy tắc target, range, higher, lower hoặc describe. Không tổng kết toàn bài từ một ô. Model được chọn thứ tự ID, cách luyện và câu hỏi trong tập cho phép. Backend dựng khẳng định từ dữ liệu cố định. Cách này chưa xác minh ngữ nghĩa mọi văn bản tự do.

Sổ ngân sách riêng cạnh SQLite. Xác nhận consent theo epoch. Giữ, đo, chưa gửi và xác nhận không thu phí có lịch sử riêng. HTTP lỗi không phải biên lai miễn phí. Xem [quy tắc thử thật](LIVE-GEMINI.md).
