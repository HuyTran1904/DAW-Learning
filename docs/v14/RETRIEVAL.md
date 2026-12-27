# Đối chiếu 13.3 · PC ngoại tuyến

Ngày 27/12/2026. Bộ câu hỏi nội bộ đã dùng để phát triển từ dấu hiệu và dự đoán của từng bài. Không phải bộ chấm độc lập. Đối chiếu theo ID trong lesson-delta.csv, có vấn đề, phép kiểm, ba ứng viên FTS cũ và các bài đứng trên ở mỗi chỉ mục mới. coverage-by-lesson.csv và coverage-dense.csv chứa đầy đủ truy vấn kiểm và ứng viên. Không đưa vào gói phát hành. Đồ thị thực hành có 350 mục đã kiểm action/check và 350/350 đúng Top 3 khi biết học phần. Tìm bài không đồng nghĩa trả lời đúng.

|Tìm bài toàn khóa|FTS|MiniLM tùy chọn CPU|
|---|---:|---:|
|Top 1|275/350|277/350|
|Top 3 cũ|296/350|315/350|
|Top 3 mới|342/350|349/350|
|Top 3 thêm / mất|46 / 0|34 / 0|
|MRR@5|0,87352|0,88381|

Đã khôi phục Top 1 I03.03 bằng ngữ cảnh câu bè nhường đầu chữ. So với v13 không mất Top 1 hay Top 3. FTS giảm từ 2 xuống 3 ở A02.02, A06.10, A07.03. MiniLM giảm từ 2 xuống 3 ở A06.10 và P03.02. 33/34 bài từng hụt chung nay nằm trong Top 3 cả hai chế độ. FTS còn hụt A08.01, F03.07, I03.02, I06.01, I07.10, I08.10, P06.07, R02.06. MiniLM chỉ hụt I08.10. Ở 00 và 01 API gợi ý giáo trình trả danh sách trống theo cờ. Ở 10 và 11 kiểm 350 câu mỗi cấu hình khớp cách xếp hạng trên máy. Không dùng MiniLM ngầm khi chọn FTS. Khi model lỗi vẫn có FTS.

## Rà soát các ca cùng hụt

Bài học có tiêu đề thiên về mục đích, câu hỏi thường chỉ mô tả triệu chứng. Đã bổ sung nhóm khái niệm trong vocabulary14, tách một số từ đồng âm trước khi bỏ dấu, giữ điều kiện học phần và thao tác cụ thể. Không tra ID đề, đáp án hoặc nội dung kiểm trong mã vận hành. Độ tăng đo trên tập phát triển có khả năng lạc quan.

|Bài|Lý do ứng viên cạnh tranh và cách phân biệt|
|---|---|
|A02.09, R01.03|Nốt cao có thể nói về bè hoặc âm vực. Xét mục đích nâng tông so với dịch cho vừa quãng.|
|A03.07, A03.09|Phụ âm kéo về căn giọng, đổi tiếng kéo về groove. Tìm trọng âm hoặc lực ở đầu tiếng gõ.|
|A04.07, A04.09|Cùng bớt lớp, cùng có vang. Xét bỏ lớp giữ phách hay thống nhất khoảng cách các âm.|
|A05.01, A06.08|Lời hát dẫn sang chọn take hoặc cân mức. Tách chỉ đạo diễn xuất và vẽ mức để nhấn từ.|
|A08.07, A08.10|Mất nhịp khi nghe nhỏ và mất dấu nhận dạng giữa hai phong cách là hai mục tiêu khác nhau.|
|F04.07, I01.10|Nhát phụ dễ lẫn ghost note, nền hòa âm dễ lẫn voicing. So thời điểm với lực, nghe cả nền dưới lead.|
|I04.06, I04.09, I05.04|Tách hơi thở, chữ mất trong phối và che lấp bằng dấu hiệu khi solo hoặc thay mức.|
|I08.04, I08.07, I08.10|Cắt đoạn và giới thiệu hai phương án có mục đích khác nhau. I08.10 vẫn hụt do câu A/B thiên về âm lượng, thiếu bối cảnh bài giao tổng hợp.|
|P03.06, P04.10|Đuôi 808 có thể chồng dù nốt ngắn. So với khả năng nhớ câu khi lặp.|
|P05.06, P05.07, P05.10|Chuyển động nền, chồng lớp và đổi màu cả đoạn cùng nhắc độ dày. Xét số lớp và vai trò câu.|
|P06.01, P07.08|Lặp thêm vòng khác phát triển phần mới. Phản hồi tăng giọng cần tách nguyên nhân khỏi yêu cầu.|
|R01.02, R01.08, R01.10|Điểm tham gia của người nghe, phạm vi sửa lead và bản duyệt dễ lẫn câu hỏi về phối khí.|
|R02.03, R02.09|R02.03 từng xếp sau mixer, vang và đường thu. Tách nghe trực tiếp khỏi tiếng trễ qua máy đã khôi phục Top 3. Tên take và mốc đầu giúp tìm biên bản.|
|R03.07, R04.05|Bản xuất cũ không đi theo thay đổi dự án. Tách duyệt đoạn thử khỏi sửa vượt phạm vi.|
|R05.08, R05.10|Phân biệt bằng chứng đóng góp trong nhóm và tính thống nhất cả EP.|

MiniLM giữ cả 20 bài từng tìm thêm. Chi tiết từng hàng dense gain ghi rõ đối thủ. A02.05, F03.07, I03.02, I06.01 liên quan vai trò bè và khoảng ngắt. A04.04, A07.05, A07.06 liên quan đường tín hiệu và nghe kiểm. A04.10, A08.01, I04.03, I07.10, P06.05, P06.07 liên quan mục tiêu phiên thu hoặc cấu trúc. P07.02, P07.03, P07.07, R01.09, R02.06, R03.04, R04.04 liên quan quyết định khi bàn giao. Đổi chức năng dưới nốt chung từng bị hiểu là giữ riêng giai điệu. I01.07 nay đứng đầu ở cả hai.

## Truy vết nhánh Agent

Dùng nguồn có quyền trên máy, tách cửa sổ theo từng mệnh đề trước khi dò điều khiển. Hai ý có nhãn chung được kiểm lại trên cùng phiên bản KB. Khi chưa xác định plugin, chỉ chỉ dẫn phần có căn cứ rồi hỏi phần còn thiếu. Không gửi câu trả lời thiếu nguồn sang model. Ca Ctrl+A có kiểm DOM, không suy ra F9 từ chữ kênh. Chưa chứng minh lợi ích ròng trên 50 ca đa ý giữ kín. Giữ Graph và Agent tắt mặc định.
