# QA-REPORT · DAW Learning 8 PC

## 7.0.1 · Đo trước sửa · từ 8b1b27f

pre8data mã con 2, pre8dialog 120/120 offline, pre8rag 125/135, 127/135, MRR 0,93519. Ollama 0.40.25, live4b hai lượt thật, 3034065140 byte, VRAM 0. red701 16 lỗi trước sửa.

## 7.0.1 · Sửa lỗi đã tái hiện · từ 8b1b27f

red701 16 lỗi, edgeRed701 12 lỗi trước sửa. guard701 PASS 247 (gồm chặn 49998/1/1). web701 PASS 54, show701 PASS, pc701 PASS 29/29 Edge. first action đợi tải và cập nhật React trước khi kiểm link, 5/5 lần chạy riêng qua. Chưa xác định nguyên nhân hai lỗi lịch sử.

## 7.1 · Bài học có nguồn · từ 510acc0

red71 lỗi → guard71 23 PASS. web71 lỗi TypeScript trường tùy chọn → web71b PASS, show71b, pc71b, cold71, warm71, fallback71 PASS. Suy luận bài D9 trên UI 2/2 áp dụng.

## 7.2 · Ý định và ngữ cảnh · từ 74bf6d4

red72 lỗi kiểu unit, unit72 48/120. modes72 4b1c7a đạt 120/120 và 372/372 mỗi chế độ tắt, lỗi và Qwen. Lượt thật 12/12 áp dụng, 339 quy tắc, 21 hỏi lại. Không cải thiện hay làm sai thêm so với tắt. dialog72 giữ 120/120. guard72 263 PASS, web72, show72, pc72 2, real72 1 PASS.

## 7.3 · Tìm nguồn · từ 0d1b2d6

guard73 71 PASS, web73, show73, pc73 PASS. dev73 1/0,9933 MRR, old73 0,96481, rag73 0,97386. panel73 thiếu catalog, đã tạo lại với catalog,probe. rank73 thiếu môi trường ONNX, dense73 chạy thật CPU và không tăng độ đúng.

## 7.4 · Chín bài nghe · từ 9baca11

red74 thiếu lời giải và sai biên do dùng độ dài PCM làm tròn thay vì thời gian MIDI. redEdge74 lộ hai link. music74 95 PASS gồm 45 cấu hình. web74, show74, pc74 7 PASS, đã xem ảnh guided.

## 7.5 · Ba bài nộp MIDI · từ 92c35ea

red75 thiếu module → pairs75 31 PASS. guard75 44 PASS. web75b, show75b PASS. pc75 trùng React key, pc75b ba clap PASS, ba bài mới trượt do chọn nhầm hai nút Dừng. pc75c 3 PASS sau giới hạn vùng chọn.

## 7.6 · Hỏi lại và chấm qua lần nộp · từ fe626c4

red76 thiếu feedback → guard76 50 PASS. web76, show76, pc76 3 PASS, live76 0a0c04 3 PASS. Hai lượt mỗi bài, 6/6 áp dụng. Sau khi rút gọn bảng số liệu, web76b, show76b và pc76b 3 PASS.

## 7.7 · Sàng lọc lô đầu · từ 508d026

guard77 16 PASS, web77, show77, pc77 PASS. research77 897 train, 896 tệp duy nhất, 3 phiếu đo. audit77 mã con 2 do cổng dữ liệu BLOCKED.

## 7.8 · Cổng snapshot và tải · từ 9bc4464

scale78 3333c7 1k/10k/50k/62,5k PASS, nhập lại 0 ghi, restore được. guard78 45/46 do bộ đọc cũ, guard78c 46 PASS sau sửa. guard78b khởi động cả bộ ngoài dự kiến, theo dõi riêng. web78, show78 và pc78 PASS. project78 kiểm tokenizer 126 bản nháp, 0 lỗi ở 1024, 0 được duyệt. dry78 mã 2 BLOCKED.

## 7.9–8.0 · Đang chạy · từ 2a22be0

red80 thiếu module, receipts80 20 PASS. guard78b ngoài dự kiến vẫn đang chạy toàn bộ Python. Đợi tiến trình kết thúc trước contrast79. Không đánh giá kín trong giai đoạn chuẩn bị.

## 7.9 · Khóa đề trước suy luận · từ 2a22be0

guard79 23 PASS. web79 và web79b PASS. show79b, pc79b 3 PASS, xác nhận đúng viewport và zoom. Danh sách PC 192 ca nếu có cả hai WAV xuất FL riêng.

## 8.0 · Ứng viên beta · từ b2d0143

guard78b 3214 PASS, 2 cảnh báo thư viện. receipts80 20 PASS. verify_traces kiểm đúng 240 lượt. Danh sách Edge 192 với hai tệp FL. Chưa chốt bộ kín.

## 8.0 · Hồi quy mở · từ 1a53f94

web80, show80, launcher80, open80, rank80, more80, dialog80, chains80 và scale80 đã xác thực biên nhận. Hai bộ hội thoại 120/120 mỗi bộ. full80 đang chạy.

## 8.0 · Sửa hồi quy nghe mù · từ 1a53f94

1a53f94 full80 3226 PASS, pc80 191 PASS 1 FAIL trong 19,3 phút. webfix80, showfix80 và pcfix80 3 PASS sau sửa.

## 8.0 · Ứng viên c845f42 · từ c845f42

web80 36de3c, show80 af9993, launcher80 2744ed, open80 bee5bf, rank80 f9731f, more80 9f5de8, dialog80 da57b8, chains80 9d24bd và scale80 b253a2 mã 0.

## Lượt chốt c845f42

Windows PC, seed 0 cho Python, 5001 cho Ollama, CPU, headless Edge một worker. Thời gian là tổng các bước được runner ghi. Mã của hàng có nhiều bước theo thứ tự chạy. Không cộng số ca giữa các lượt chồng lấn.

| Nhãn | Run | Giây | Mã con | Số qua / trượt / bỏ qua nếu có |
|---|---|---:|---|---|
| web80 | 36de3c | 36.2 | 0, 0, 0, 0, 0 | 54 / 0 / 0 |
| show80 | af9993 | 7.1 | 0 |  |
| open80 | bee5bf | 56.2 | 0, 0, 0, 0, 0 |  |
| launcher80 | 2744ed | 22.7 | 0 |  |
| rank80 | f9731f | 15.8 | 0 |  |
| more80 | 9f5de8 | 17.1 | 0 |  |
| dialog80 | da57b8 | 16.5 | 0 |  |
| chains80 | 9d24bd | 17.9 | 0 |  |
| scale80 | b253a2 | 32.6 | 0 |  |
| full80 | 24ba7f | 679.5 | 0, 0 | 3226 / 0 / 0 |
| pc80 | f6865b | 1182.6 | 0 | 192 / 0 / 0 |
| clean80 | e16dcb | 176.5 | 0 |  |
| model80 | 1f1adf | 325.6 | 0 |  |
| finalGeneral80 | 787886 | 25.6 | 0, 1 |  |
| finalFl80 | 43af29 | 24.4 | 0, 1 |  |
| report80 | a4c74d | 4.3 | 2 |  |
| live80 | 7be243 | 85.1 | 0 | 5 / 0 / 0 |
| fallback80 | 70d48e | 9.5 | 0 | 1 / 0 / 0 |
| research80 | 648568 | 13.0 | 0 |  |

Hai cảnh báo AnyIO BlockingPortal và Altair themes trong Python. Đã kiểm trên 1366×768, 1920×1080 và 125% với hồ sơ riêng. Ở zoom, ảnh viewport Playwright có thể bị cắt bên phải, đã kiểm chiều rộng cuộn, khả năng bấm và mức zoom riêng. FL Studio là DAW chính. Hai WAV FL được kiểm ở export57. MIDI quay vòng qua FL và hiệu quả học thực tế chưa đo.

Mọi lượt đến report80 bám cùng commit. research80 chỉ là phép thử bổ sung trong thư mục cục bộ. Cần giữ nguồn tại c845f42 khi đối chiếu biên nhận. Commit bàn giao tài liệu không dùng để cấp lại khóa.

## 8.0 beta · Chốt c845f42 · từ c845f42

full80 3226 PASS, unit 54, pc80 192, clean80 PASS. model80 94/104 áp dụng. live80 5 PASS với 8/8 lượt áp dụng, fallback80 PASS. Kín 0,8911 chung và 0,8811 FL. report80 a4c74d mã con 2. Xem READINESS và QA-REPORT.
