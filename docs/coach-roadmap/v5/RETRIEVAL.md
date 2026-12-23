# Truy xuất · đóng băng cấu hình 5.7 trên tập mở

Chọn FTS5 ngoại tuyến, giữ bộ lọc theo DAW. Không bật MiniLM mặc định. Đo bằng tools.retrieval57, run 20261223-150842-598cfa-compare57. Mỗi ô lần lượt là số đúng đầu, số đúng trong ba vị trí đầu và MRR@5.

Tập | N | FTS5 | MiniLM | Kết hợp | Xếp lại | Có bộ lọc | p95 so sánh (s)
---|---|---|---|---|---|---|---
dev | 150 | 150 / 150 / 1.0000 | 0 / 0 / 0.0000 | 150 / 150 / 1.0000 | 24 / 24 / 0.1600 | 150 / 150 / 1.0000 | 0.0506
devFL | 150 | 149 / 149 / 0.9933 | 0 / 0 / 0.0000 | 149 / 149 / 0.9933 | 24 / 24 / 0.1600 | 149 / 149 / 0.9933 | 0.0482
panel | 24 | 21 / 21 / 0.8750 | 1 / 2 / 0.0625 | 21 / 21 / 0.8750 | 15 / 15 / 0.6250 | 21 / 21 / 0.8750 | 0.0541

Index `b6d03e050216f597e143bf2d8c40b982069fb23727911e8311e9c384825605fe`, encoder `2c4055b12046f11709e9df2c122e59ffbdc2f900`. Chỉ 59 chương được phép nhúng. Không có nguồn đích chung trên dev và devFL, chỉ 2/24 trên panel. Trong hai câu đó, FTS5 đúng đầu 2/2 và MiniLM 1/2. Thiếu độ phủ khiến không thể kết luận chất lượng tương đối của encoder. p95 tính cho phép so sánh, không phải thời gian phản hồi toàn ứng dụng.

- dev có 150 nguồn chính đúng, 0 lượt không nguồn, 0 lượt hỏi lại và 0 nhận xét ngoài dự kiến.
- devFL có 149 nguồn chính đúng, 1 lượt không nguồn, 1 lượt hỏi lại và 0 nhận xét ngoài dự kiến.
- panel có 21 nguồn chính đúng, 1 lượt không nguồn, 1 lượt hỏi lại và 0 nhận xét ngoài dự kiến.

Panel FL trong tools/open_fl57.tsv do dự án biên soạn, chưa được thẩm định độc lập. Khớp nguồn chưa chứng minh nội dung giảng đúng. Kiểm phát biểu với nguồn và người dạy chấm câu lệch ý đều NOT_RUN. Tách các kết quả này khỏi hai phép đo khóa.

## Hai phép đo sau đóng băng · 60b0340

Chỉ xem báo cáo tổng hợp của finalGeneral và finalFL. Mỗi lượt 150 câu, ngưỡng tương ứng 85%, 92%, 0,90. Mã kiểm nguồn và phát lại đạt cả hai. Không sửa nhãn hoặc tiếp tục điều chỉnh theo điểm khóa.

Cấu hình | Hit@1 | Hit@3 | MRR@5 | Nguồn chính đúng | Không nguồn | Kết quả
---|---|---|---|---|---|---
Chung | 128 | 140 | 0,8911 | 126 | 6 | FAIL MRR
FL Studio | 126 | 139 | 0,8811 | 124 | 5 | FAIL Hit@1 và MRR

Không có mã nguồn lạ hoặc lệch thứ tự, trích dẫn, câu trả lời khi phát lại. Chỉ số không đổi so với 4.0. Chưa đủ bằng chứng về giảng dạy.

## Đối chiếu vị trí nguồn ngày 23/12

Lượt checkedSources57 trên 510 mục, 398 URL, 23 tên miền. Công cụ tools.sources57 kiểm giới hạn URL, robots, tối đa 3 tên miền đồng thời, tối thiểu 2 giây giữa truy vấn cùng tên miền, không lưu thân trang. Trạng thái và checksum ở sources.json. Cache metadata theo URL và phiên bản mục trong thư mục source-audit cục bộ. Trạng thái MATCH chỉ xác nhận chuỗi định vị có trong văn bản đã chuẩn hóa. Không chứng minh nguồn hỗ trợ mọi câu hay tự cấp quyền train.

- Đọc được 502 mục, khớp vị trí 501. Với Image-Line có 184/188 khớp tự động. 9 mục còn lại gồm 1 thiếu cụm từ, 3 trang trống khi phân tích, 4 bị chặn và 1 PDF. Đã đối chiếu riêng các ngoại lệ qua nguồn chính thức hoặc đoạn được lập chỉ mục, không ghi đè lỗi máy.
- [Audio Clips](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/playlist_audioclip.htm) xác nhận kéo giãn ở mép, nhân bản mẫu độc lập và chuyển mức khi chồng clip. [Blood Overdrive](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/plugins/Fruity%20Blood%20Overdrive.htm) ghi Pre Amp có dấu cách và Post Gain ở phía sau. Tài liệu trực tuyến chưa chứng minh mọi phiên bản có cùng giao diện.
- Tài liệu SciPy về [ước lượng Welch](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html), [đổi tốc độ lấy mẫu](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.resample_poly.html) và [độ nổi của đỉnh](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html) hỗ trợ các nguyên tắc kỹ thuật. Chưa khẳng định phát hiện đúng nhịp bằng một đỉnh.
- [Phỏng vấn Palladino](https://www.allaboutjazz.com/pino-palladino-the-craftsman-from-wales) và [đoạn trang 64 của Toledo](https://roam.macewan.ca/server/api/core/bitstreams/ecd50794-32b7-484a-b542-cb9bed405b6c/content#page=64) bàn về vị trí tương đối của nhạc cụ so với phách. Chỉ đọc được đoạn đã lập chỉ mục của Toledo, không kiểm toàn văn PDF. Đây là ví dụ thẩm mỹ, không đặt ra mức trễ bắt buộc.
- Tính cả 3 mục đã đối chiếu trước, có 11 đối chiếu nội dung trực tiếp, 1 đối chiếu qua trích đoạn, 498 mục mới kiểm vị trí. Đánh giá độc lập và đối chiếu đầy đủ từng phát biểu chưa thực hiện.

## Thử nghiệm điều khiển FL Studio sau khi chốt · chỉ tập mở

Cờ DAW_FL_CONTROLS_PREVIEW=1 theo từng tiến trình, mặc định tắt. Không đổi scorer, nhãn hay cấu hình đã công bố. Tách mốc bài trên Playlist khỏi yêu cầu nghe một vùng không xác định. Phân biệt dời cả nốt với kéo một mép. Khi nêu rõ Start time, ưu tiên mức tác động của Quantizer thay vì độ nhạy chọn nốt. Khi câu có chỉ dẫn về thao tác khác, phần mềm khác hoặc số đo, ưu tiên luồng tương ứng. Không dùng điểm khóa để thiết kế hoặc điều chỉnh các thay đổi này.

Đã đối chiếu thao tác với [Playlist](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/playlist.htm), [Piano roll](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/pianoroll.htm) và [Quantizer](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/pianoroll_qnt.htm) của Image-Line. Chỉ dùng lời giải cụ thể khi phản hồi có đúng một nguồn đang hoạt động, đúng mục và câu hỏi phù hợp. Chưa xác minh trực tiếp thao tác chuột và bàn phím trong mọi phiên bản FL Studio. Thử trên bản sao, so vị trí đầu nốt, độ dài hoặc vị trí phát trước và sau.

Lượt openPreview và finalOpen57, cấu hình FTS5, cùng chỉ mục b6d03e05. Dữ liệu sau khi sửa lời giải ở .local-grading/road40/5.7/20261223-160135-1e36d1-finalOpen57/summary.json.

Tập mở | Nguồn đúng ở đầu | MRR@5 | Nguồn chính trong phản hồi | Không có nguồn
---|---|---|---|---
dev | 150/150 | 1,0000 | 150/150 | 0
devFL | 149/150 | 0,9933 | 149/150 | 1
24 câu thử FL | 24/24 | 1,0000 | 24/24 | 0

Trên devFL, câu thiếu nguồn có đích aud-norm của Audacity. Bộ lọc FL Studio giữ câu hỏi làm rõ. Vẫn tính trượt. Bộ 24 câu đã được dùng để tìm lỗi. Kết quả tăng từ 21 lên 24 không phải số liệu đánh giá độc lập. Chưa bật mặc định. Hai báo cáo khóa trước vẫn FAIL. Không chạy lại tập khóa để chọn cấu hình.

## Duyệt độc lập trên PC

Trong PowerShell, dùng môi trường ứng dụng. Chạy bằng thư mục kết quả mới, không đặt biến toàn hệ thống.

```powershell
$env:DAW_FL_CONTROLS_PREVIEW='1'
$env:DAW_RETRIEVAL='fts'
.venv/Scripts/python -m tools.road40 5.7 currentPanel57 catalog,probe tools.panel57
```

Lượt có sẵn ở .local-grading/road40/5.7/20261223-160111-7792b8-currentPanel57. Bản lessons.html hiển thị 35 bài và 24 câu hỏi mở mà không đưa nhãn nguồn đích hoặc điểm số cho người chấm. Dùng phiếu review.csv cùng thư mục. Không phát tán bài hoặc điền sẵn quyết định. Đối với phần tự làm, cần thử thực tế trước khi chấm. Mỗi bài có digest ràng buộc vào chỉ mục, nội dung, tệp minh họa của dự án nếu có. Dùng mã reviewer riêng, date dạng YYYY-MM-DD, đánh dấu source, correct, repeatable, understandable, serious_error bằng yes, no hoặc unsure. Điền outcome bằng pass, revise hoặc unsure và note cụ thể. Chỉ ghi pass khi bốn tiêu chí đầu đều yes và không có lỗi nghiêm trọng.

Kiểm lại bằng `python -m tools.road40 5.7 panelCheck57 catalog,probe tools.panel57 --check <thư-mục-phiếu>` với cùng cấu hình. Lệnh kiểm tra đối chiếu cả lessons.html với nội dung dựng lại và mã từng dòng CSV. Khi đổi bài hoặc gỡ nguồn, không dùng lại phiếu cũ. Đối chiếu người duyệt thật riêng, công cụ chỉ kiểm hình thức. Không tự xác nhận nghiệm thu hay cấp quyền huấn luyện.
