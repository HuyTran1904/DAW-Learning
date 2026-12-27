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
