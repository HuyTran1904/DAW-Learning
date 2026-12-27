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
