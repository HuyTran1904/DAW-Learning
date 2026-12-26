# QA-REPORT · DAW Learning 7 PC

## 6.4.1 · phủ định và kiểm kê · từ 611ce51

green641 181/181. web641 lint, typecheck, 54 unit và build qua. show641 preview và pc641 10/10 Edge. Tệp trong .local-grading/road40/6.4.1. Kiểm WAV dưới 2 sample và thời lượng MIDI dưới 20 micro giây, không có đuôi ngoài ô.

## 6.5 · Sửa lệnh nhiều lượt · từ d81c899

guard65/final65 316 qua, web65 54 unit, show65 app, pc65 12/12 gồm tải lại, hủy muộn và hai tab. bench65 hai chế độ đều đúng 120/120 chuỗi, 372/372 lượt, hỏi lại 30/30, không phát sai hay sửa sai. p50 23 ms, p95 29 ms. 20 cấu trúc × 6 nền, 60 chuẩn và 60 đối chứng. Không gọi model kể cả khi có qwen2.5:0.5b.

## 6.6 · Chín bài phối · từ 473736e

green66 177 qua, web66 lint/typecheck/54 unit/build, show66 chạy app, pc66 7/7. Đã xem ảnh Modern Pop. Đánh giá chuyên môn còn BLOCKED.

## 6.7 · Tìm nguồn và hỏi lại · từ 6e2cb65

regress67 54 qua, web67 54 unit/build, show67 app, pc67 13/13. open67 MRR 1 và 0,9933. rank67 0,93519, từ chối 15/15. Xem RETRIEVAL.md.

## 6.8 · Nộp lại bài 8 ô · từ 1e5d3bf

test68 4/4, regress68 152 qua, web68 54 unit/build, show68 app, pc68 3/3 Pop R&B, Trap, Modern Pop gồm gửi hỏng, tải lại và xóa. Xem ảnh clap.png. Pilot 0/12.

## 6.9 · Kho và kiểm tải · từ ef1a045

measure69 5, greenLoad69 1, guard69 22 và verify69 12 qua, web69 54 unit, show69 app. load69 cả 4 cỡ tới 62500 qua. forms69 60 đề cương.

## 7.0 · Ứng viên PC · từ ee2e5c3

guard70 65 qua, webRC lint/typecheck/54 unit/build/diff, showRC app Edge headless. Chưa dùng bài kín.

## 7.0 · Sửa hồi quy trước khóa · từ 5366846

fixContext70 163/163, pcContext70 7/7, restartClap70 3/3. Giữ cảnh báo thư viện Starlette và Streamlit trong log.

## 7.0 · Phân biệt nguồn và phiên bản · từ 64a07cc

full70 213244-31e3ad 3074 qua, web70 54 qua. Sau sửa sources70 40/40, webSources70 lint/typecheck/54 unit/build/diff, edgeSources70 thành công.

## Đối soát cuối tại 0b09abdab2819141d1852a2a99555a5dd8a1eba6

Windows Python 3.11.9, Edge 159.0.4402.78 headless render phần mềm, một worker, seed 0, FTS, preview mặc định tắt. Trong .local-grading/road40/7.0 tìm hậu tố và mã chạy dưới đây để xem run.json, head.txt, steps.jsonl và log. Không công bố tệp riêng.

| Mã | Kiểm tra | Kết quả |
|---|---|---|
|bc5ae1 full70|Python|3074 qua, 0 bỏ qua, 450,418 s, cảnh báo tương thích Starlette và Altair|
|f61dbd web70|lint, typecheck, test, build, diff|54 qua. JS chính 245,45 kB và vendor 328,87 kB, hết cảnh báo chunk >500 kB|
|401b6c pc70|Edge 1366, 1920, zoom 125 và 150%, hai WAV FL và phục hồi bài sau restart|172 qua, 0 bỏ qua, 720,913 s|
|92496e open70, 0a84f1 rank70|Dev + mở mới|PASS cả hai chế độ|
|8632a0 dialog70|Offline|120/120, 372/372, hỏi lại 30/30, p50 24,52 ms, p95 28,22 ms, 0 cuộc gọi model|
|26512b scale70|Thử tải|4 cỡ qua gồm 62500|
|dadd5f show70|App tách riêng|Today, Practice, Studio, D9, có ảnh|
|38441a launcher70|start-v2.cmd|Hai lượt khởi động, từ chối cổng bận, giải phóng cổng|
|94f215 clean70|Môi trường sạch từ cache|PASS trong 107,135 s|
|9835fb seal70|Khóa ứng viên|PASS|
|5724e2 finalGeneral70, 1dc1cc finalFl70|Kiểm định kín|Hai audit trả mã 1, xem RETRIEVAL.md|
|ed91b7 report70|Báo cáo phát hành|Mã con 2, DO_NOT_RENT|
|15e716 controls70|Bật riêng cờ thử nghiệm FL|1/1 qua, ngoài 172 ca mặc định|
|1ad0dd review70, 84440e finalPanel70 ở 5.7|Bản phiếu cuối|609 trường chưa ký, 0/35 và 0/24|
|2e2ba1 current69|Kiểm lại dữ liệu|Mã con 2, v4 không đổi|

So với 6.4 có 213 kiểm thử Python bổ sung ở 10 tệp cho lỗi ngôn ngữ, hội thoại, âm thanh, truy xuất, clap, kho và báo cáo. Số unit không đổi. Thêm 13 ca Edge gồm 6 phủ định, 1 hoàn tác, 3 phối và 3 nộp lại. Toàn bộ Python trước đây 458,197 giây, nay 450,418. Edge tăng từ 662,525 lên 720,913 giây cho bộ lớn hơn, trung bình từ 4,17 lên 4,19 giây mỗi ca. Không kết luận về tốc độ toàn hệ thống từ một lượt. p95 hội thoại 28,22 ms so với 29,12 ms ở bench65.

## 7.0 · Bàn giao beta PC 23/12/2026 · từ 0b09abd

full70 3074/3074, web70 54/54, pc70 172/172, controls70 1/1 riêng, clean70 và launcher70 qua. Dev MRR@5 1,0000 và 0,9933. Bộ mở bổ sung 0,93519. Kín 0,8911 và 0,8811. current69 chặn 0/50000. 0 đồng.
