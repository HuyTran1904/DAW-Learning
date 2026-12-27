# Nhật ký PC

## 74cd81c trước sửa

Thư mục con của .local-grading/v14, môi trường xem BASELINE. Thời lượng không đo riêng ghi —.

|Lượt|Lệnh|Exit|Kết quả|Thời gian|
|---|---|---:|---|---|
|red14/pytest.log|python -m pytest -v -q tests/test_review120.py tests/test_review130.py --tb=short|1|60/60 và 19/48, trượt 6/7/8/8, không bỏ qua|10.85 s|
|capture/responses.json|ASGI 48 ca lưu summary, action, verify, state|0|48 phản hồi|9.4 s|
|baseui|npm.cmd --prefix frontend run build, lint, typecheck|0 mỗi bước|đạt|—|
|baseui/test.log|npm run test|1|không có script test, sửa lệnh|—|
|baseui/unit.log|npm.cmd --prefix frontend run test:unit -- --maxWorkers=1|0|257/257|37.82 s|
|baseedge/test.log|npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 actions13.spec course13.spec memory13.spec journey13.spec|0|8/8|1 phút|
|before/score|tools.eval13 mỗi cấu hình|0|239/240 từng cấu hình, ca 72|—|
|40212b23-dc58-4569-a93e-99affd86cf3b/list.out|powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\check14.ps1 -Suite list|0|953 ca PC / 111 file. Gọi .ps1 trực tiếp bị chặn bởi chính sách, chỉ dùng tiến trình con.|1.76 s|

## 13.0.1 và 13.1 · sau 26701cf

Lệnh Python dùng python -m pytest -q --tb=short, gốc .local-grading/v14, log pytest.log từng thư mục. FTS, không Gemini. Hai fixture tự quét 00/10/01/11.

- extended-red test_actions14 (exit 1, 35.91 s) trượt 179/528. redparse chưa có module clauses14. firstfix còn 46/750 (57.51 s, exit 1). Bổ sung phân luồng FL, giới hạn từng mệnh đề, ưu tiên thao tác cụ thể và sửa phủ định dùng sidechain. secondfix 750/750, 60.98 s, exit 0.
- sessionred trượt 4/4 (3.81 s, exit 1) do mã phiên dùng lại giữa hai tab. Tạo gốc revision riêng. core14 trượt 6/941 (96.50 s, exit 1) khi hỏi lịch sự “Cho mình chuyển ... được không?”. longred 1/11 (2.26 s, exit 1) lẫn khoảng nghỉ với phần ngân. Sửa cả hai, bỏ suy đoán phím theo từ khóa.
- core14b exit 0, 942/942 trong 95.12 s, gồm tests/test_review120.py tests/test_review130.py tests/test_clauses14.py tests/test_actions14.py tests/test_actions13.py tests/test_remedy13.py tests/test_fit13.py tests/test_session14.py tests/test_dialogue65.py tests/test_release701.py tests/test_receipt_contract12.py tests/test_agent12.py tests/test_graph12.py tests/test_routing120.py. Một cảnh báo anyio. Trong đó 108/108 review và 120/120 tình huống phát triển mỗi cấu hình, gồm 41/41 lệnh sửa trực tiếp, 6/6 nghe thử, 13 giữ, 20 hướng dẫn và 40 chuỗi ba lượt. Kiểm đúng trạng thái và dấu hiệu chỉ dẫn bằng mã, chưa chấm mù.
- reg01 và reg01b tools.eval13, exit 0 từng cấu hình, 239/240 ×4, không mất ca đúng. Xem từng score/cases.csv. Không dùng các lần chạy đồng thời làm số hiệu năng.
- ui14a và ui14b build, lint, typecheck, test:unit -- --maxWorkers=1, test:e2e:pc -- --workers=1 windows14.spec actions13.spec, 00. Exit 0 mỗi lệnh. Cả hai lượt đều 257 Vitest và 5 Edge. ui14b lần lượt 15.70, 4.66, 10.55, 39.99, 36.34 s. SHA-256 dist/index.html 0a3a468487d4428f6be0f31521ac4f114100a7f0ae29f0efa4cf6b2d389aa31a. Ảnh results/*/direction.png và session.png. 1366×768, 1536×864 CSS 125%, 1920×1080. Nhấn đúp, trả lời muộn sau hủy, phục hồi. Đối chiếu FL-STUDIO.md.

matrix14a cùng build ui14b chạy actions13.spec windows14.spec lần lượt 10, 01, 11. Exit 0, 5/5 mỗi cờ, 38.2/34.2/38.7 s. Tổng duy nhất nhóm này 20/20 gồm 00.

## 13.2 · sau acfbe73

- dryred thiếu module, dry1 exit 0, 92/92 trong 8.97 s (test_teaching14, test_teaching13, test_gemini11). dry2 exit 1 với lỗi ghi ảnh khi ca địa phương không có ảnh. dry3 exit 1, H4 mất giới hạn khi tách payload, H5 tra nhầm chương sau đo, H6 không từ chối. evidencered 5/8 trượt (5.13 s, exit 1), evidencegreen 8/8 (3.75 s, exit 0).
- ui14c build 13.81 s, lint 4.58 s, typecheck 8.91 s, Vitest 257/257 trong 39.85 s, Edge windows14.spec coach11.spec 8/8 trong 51.66 s, mỗi exit 0. Trước sửa H4–H6 phía Python. dry4 trên cùng dist SHA-256 515e8572d5a4c708a100da00cadbcdbf80284d94e71ee79de564e65e5bc6f427 sau sửa qua Edge, exit 0. tools.live14 --dry-run, xem receipts/1798373242924524000. H1/H3/H6 LOCAL, H2/H4/H5 simulated, 3 request giả lập, 0 thật. H2 bật cả Graph và Agent. Đã xem ảnh H4 hai ô. --report quyền 0, chi phí và giữ chỗ 0 USD.
- teach14a pytest -q --tb=short tests/test_review120.py tests/test_review130.py tests/test_clauses14.py tests/test_actions14.py tests/test_actions13.py tests/test_remedy13.py tests/test_fit13.py tests/test_session14.py tests/test_dialogue65.py tests/test_release701.py tests/test_receipt_contract12.py tests/test_agent12.py tests/test_graph12.py tests/test_routing120.py tests/test_measured14.py tests/test_teaching14.py tests/test_teaching13.py tests/test_gemini11.py tests/test_accept12.py, exit 0, 1054/1054 trong 98.27 s. Không cộng lại các lần thử trước.

## 13.3 · sau ec8d2b3

- lexred 3/6 trượt (exit 1), lexcheck 25/25 sau sửa. splitred 4/4 trượt (exit 1), splitgreen 10/10 (exit 0). Kiểm thêm khi chữ delay của thiết bị này bị hiểu là tham số của thiết bị kia. r14 1083/1083 (84.73 s) và r14b 1083/1083 sau sửa tiếp, exit 0 trong 78.65 s. Lệnh pytest -q --tb=short tests/test_review120.py tests/test_review130.py tests/test_clauses14.py tests/test_actions14.py tests/test_actions13.py tests/test_remedy13.py tests/test_fit13.py tests/test_session14.py tests/test_dialogue65.py tests/test_release701.py tests/test_receipt_contract12.py tests/test_agent12.py tests/test_graph12.py tests/test_routing120.py tests/test_measured14.py tests/test_teaching14.py tests/test_teaching13.py tests/test_gemini11.py tests/test_accept12.py tests/test_retrieval14.py tests/test_course13.py.
- python -m tools.coverage13 --output DIR [--dense DIR_MODEL] [--api]. lex1 325, lex2 324, dense2 343, lex3 327. lex4 và dense4 exit 0, 328 và 347/350. Đối chiếu HTTP cả bốn chế độ, thời gian và chi tiết trong coverage-*.json. python -m tools.course_delta14 exit 0. Xem RETRIEVAL.
- python -m tools.phrasing14, ghi JSON từng cờ. phr1 exit 0 nhưng chỉ 96/100 đúng hành động cả bốn chế độ. Sửa bỏ sót hạ lực snare, đưa giới hạn Trial và nhánh cùng kênh vào thao tác đầu. phr2 100/100 mỗi cờ theo kiểm chương đầu, dấu hiệu thao tác, có giới hạn, có cách kiểm. MRR@5 chương 1, từ chối sai 0. p95 60.08/112.39/92.27/117.13 ms khi cùng chạy hồi quy, không dùng làm baseline.
- reg03 tools.eval13 vẫn 239/240 ×4. r14ui build ui14c cờ 11, windows14.spec course13.spec evidence12.spec 6/6 (32.3 s), exit 0. Ảnh evidence.png xác nhận 2/2 ý có nguồn, bước kiểm lại sau mở rộng.

## 13.4 · Đo trên máy

inspectred thiếu module, inspect1 lỗi cú pháp đã sửa. inspect-http 62/62 (2,39 s) gồm 20 + 20 + 20 ca giải tích khóa trước mã và hai kiểm tra ánh xạ, HTTP, lệch một mẫu. inspect-ui2 build, lint, typecheck, Vitest 257/257. Edge 3/3, 1366×768, 1536×864 CSS 125%, 1920×1080. Kiểm tín hiệu 400 Hz, chênh −6,0206 dB, chuyển A → B → A, trùng byte và phát tự động. Đã xem ảnh 1366. Nghe bằng tai NOT RUN. Chưa xác nhận bằng stem. Cùng đoạn do người học xác nhận và kiểm tương quan bảo thủ, có thể từ chối thay đổi lớn hoặc bỏ lọt tín hiệu tuần hoàn. Bản C đổi gain chưa chứng minh tự làm.

## 13.5 · Sổ và lịch ôn

mem14red 3 lỗi trước sửa. mem14b 85/85 trong 9,17 s, gồm test schema 1 → 2 khi ghi lần đầu, giao dịch lỗi rồi thử lại, tách bản sao trước nâng cấp, xóa cả bản sao, đồng hồ UTC, 409, bản nhập, không nhân mốc và kiểm riêng 5 tiêu chí. mem-ui1 lint, typecheck, build, 257 Vitest. Edge 8/8 trong 46,8 s gồm ba hành trình cũ, ba bài mới, sổ và lỗi đọc ban đầu. Chưa có bằng chứng học thật sau 2/7 ngày. Hồ sơ trùng tên phải dùng mã riêng. Tự làm do người học khai và chống nộp lại theo đặc trưng, không chứng minh độc lập.

## 13.6 · Nội bộ

Sau khóa f7803df, first14 dừng vì nhầm audit off là có gọi. Sửa bộ đo chỉ kiểm số calls rồi chấm first14b, đối chiếu base14. Xem EVAL và internal.json. recheck-red 120 lỗi, recheck-b còn 20. recheck-c 132/132, related14 1282/1282, fixed14 còn Quantizer ở 10/01/11. zone-red lỗi cú pháp -k, zone-red2 3/4 trượt. Sau sửa zone1 136/136, fixed14b 300/300 mỗi cờ hồi quy, examunit 253/253 gồm 108 ca bắt buộc, examDOM 3/3 Edge, exit 0. Đã xuất blind14/forms cho 36 cặp, 35 cặp giống nhau, cần bổ sung tình huống phân biệt. Không điền phiếu. Chưa có chuyên gia hoặc thử nghiệm học viên.

## 14.0 · kiểm gói d36d42f và thay đổi bộ đóng gói

release_windows.py --help exit 0. pack14red thiếu hàm kiểm, pack14green 25/25. kit14a gói 906 tệp, 71/72 pytest vì TASKS.md bị loại nhưng vẫn bắt buộc. boots14a lỗi 422 do script gửi cả trường chỉ đọc, boots14b qua khi chỉ gửi profile và version. Không đổi API. Đã bỏ TASKS khỏi danh mục công khai, sửa nhắc mở launcher. kit14fix 23/23.

kit14b dùng .local-grading/v10-wheels và .local-grading/v2-wheels, install.cmd --no-pause với offline.lock trên thư mục Máy thử. Cảnh báo Tcl/Tk với hai tiện ích cũ, không dùng GUI. 72/72 trong 21,99 s, exit 0. SHA-256 f4950ba009a0333c161124f44bb9c765602af92f2945141a4370bac21cb17546. 906 tệp, 350 bài, kiểm index e9ea89a8065406ee48bcc18a1f74759576ceabac842426c666a2c86618e39037, danh mục hash và các kiểu tệp nhạy cảm. boots14c tools.kit14 chạy FastAPI cổng động bốn lần qua môi trường đã cài, health, /today, lưu bài đầu, Ghost channels, backup và khôi phục riêng, quay về bản ghi ban đầu sau sửa. KB 110306d96f7ea36941930167bb8d677c0a1cfd1d4a5900283701844e91ddd10a. Không chạy Gemini.

## 14.0 · kiểm thêm tìm kiếm, sau 758e178

python14a 4870/4870, exit 0, 715,57 s, cảnh báo Altair và Starlette. Bắt đầu từ d36d42f, đã thêm kiểm đóng gói và sửa từ vựng tắt mặc định khi lượt này đang chạy nên sẽ chạy full lại. Thử ngoài checkout bằng bản sao d36d42f. vocabexp1 FTS 336 nhưng mất ba bài, không dùng. vocabexp2 đạt 342, dense 349, giảm R03.06 do hiểu giới hạn đỉnh là bộ limiter. lex-red 2 lỗi/15, sau sửa lex-green 142/142 trong 15,21 s gồm 108 bắt buộc. lex5 và dense5 coverage13 --api exit 0 và course_delta14, 350 ×4 mỗi cấu hình khớp. Bảng trong RETRIEVAL.md.

## 14.0 · a6cab37 và sửa hiển thị sau kiểm

- python14final exit 0, pytest -q --tb=short 4884/4884, 824,36 s, hai cảnh báo phụ thuộc. confirmed14 tools.eval14 exit 0, hồi quy 300/300 từng cấu hình. speed14 tools.eval13 xem EVAL.md.
- baa7fcf5-1a33-431f-9b43-c74366657ce2 tools/check14.ps1 -Suite pc. 962/962 trong 114 tệp, 611 ảnh, 6125,65 s, 0 retry/skip/flaky/mất ID. Dist e9ea89a8065406ee48bcc18a1f74759576ceabac842426c666a2c86618e39037. Trong lượt này nâng từ điển gợi ý chỉ dùng khi bật Graph, mã mặc định không thay đổi. kit14c SHA-256 43a92feeda3fddf1e49b7354b154c106590627af873ffe1afa958b26b1b0de6c, cài sạch 72/72, boots14d qua. Gói này đã cũ sau sửa bố cục.
- dom13 và dom14a node tools/dom14.cjs, mã 74cd81c git archive + build frontend cùng lockfile và mã a6cab37. 250/250 từng cấu hình thấy bước thao tác, không tràn ngang hay lỗi console. Không phải điểm dạy. 50 đo có phép kiểm riêng trong eval14. Xem ảnh câu 33 thấy FTS5 dính vào câu sau. layoutRed dùng câu cố định không phù hợp, layoutRed2 đo hình học trượt tại 1366. Tách đoạn và bỏ tiền tố tự kiểm đã hiển thị. layoutGreen lint, typecheck, build, Vitest 257/257, Edge windows14 và coach351 11/11 trong 46,1 s. Đã xem ảnh separation.png.

## 14.0 · e2d7657 và lỗi đóng máy chủ Windows

e80558c6-e591-471a-9547-2d1cd7832adc, check14.ps1 -Suite final exit 0. 4884 pytest, 257 Vitest, 962 Edge và 23/23 ×4. 614 ảnh. dom14final 250/250 mỗi cờ với hành động hiển thị và không tràn ngang. Đối chiếu 200 tình huống không trạng thái bằng nguồn và hành động khớp 100% với API, 50 hội thoại kiểm riêng. kit14d 72/72, boots14final 4 lượt và start14 --test health 200, KB đúng. final-dry14 mô phỏng H1–H6 exit 0, quyền và chi phí 0.

**Chưa chấp nhận lượt trên.** edge.err có AssertionError từ ProactorEventLoop._start_serving khi server._attach nhận kết nối sau khi bộ lắng nghe đã đóng. closeRed 2/2 lỗi trên cấu hình Uvicorn của preview và e2e. Đổi riêng loop của hai tiến trình HTTP cục bộ trên Windows sang SelectorEventLoop, không đổi hệ thống. 16 lượt đóng khi nhận mỗi launcher. closeGreen2 110/110 trong 13,74 s, closePC loop12, memory14 và windows14 8/8 trong 57 s, không còn traceback. Thêm chặn nếu Edge trả mã 0 nhưng có traceback trong stderr. Đóng lại gói vì mã máy chủ đã đổi.
