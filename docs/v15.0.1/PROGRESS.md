# Tiến độ PC 15

## 28/12/2026 · 15.0.1 · Mốc 0 trên 202f76bb

Python 3.11.9, Node 22.22, npm 10.9.4. DB, KB riêng dưới `.local-grading/v151/base`, bỏ key và cờ live. `pytest -q tests/test_review{120,130,140}.py --tb=short` 165/165 (13,56 s), `pytest -q tests/test_review150.py --tb=short` 12/38 (6,86 s), đúng 26 lỗi dự kiến. `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 windows15.spec journeys15.spec` 17/17 (60,76 s). `python -m tools.transfer151` nội bộ 6/12 (2,94 s), trượt M0–M4 và D0. SHA-256 12426828fcabdbd08e760c37df3f8e63fba427b9993380c8cd766647379f7573. Tiếp theo sửa ý định, rồi phiên, bằng chứng, bài thực hành và runner. Quyền live cũ đã đóng.


## 28/12/2026 · 15.0.1 · Mốc 1

Dùng chung mệnh đề cho chỉ dẫn và phiếu, tách hủy toàn cục, giữ một kênh và độ dài one-shot. `pytest tests/test_review150.py -k "draft or two_moves or length_not_force or ordinary_clap"` 36/36 (4,56 s). Nhóm `test_{intent15,packets15,transfer15,remedy13,intent151}` trượt 4 do giữ lưới chưa áp dụng tiếp sang độ dài. Sau sửa, 16/16 ca trực tiếp, 471/471 nhóm (28,26 s), `intent151.spec` Edge 1/1 (6,16 s), ảnh đúng hai hướng, giữ snare, chưa gửi. Nội bộ `tools.transfer151` 12/12 (2,73 s), bộ cũ 165/165 (13,09 s) trước sửa điều kiện cuối. Tiếp theo tách phiếu và phiên, còn hai lỗi WAV/MIDI cho mốc 3.
