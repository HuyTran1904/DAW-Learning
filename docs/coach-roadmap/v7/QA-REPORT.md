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
