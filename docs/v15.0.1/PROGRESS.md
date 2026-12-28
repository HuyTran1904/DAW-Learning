# Tiến độ PC 15

## 28/12/2026 · 15.0.1 · Mốc 0 trên 202f76bb

Python 3.11.9, Node 22.22, npm 10.9.4. DB, KB riêng dưới `.local-grading/v151/base`, bỏ key và cờ live. `pytest -q tests/test_review{120,130,140}.py --tb=short` 165/165 (13,56 s), `pytest -q tests/test_review150.py --tb=short` 12/38 (6,86 s), đúng 26 lỗi dự kiến. `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 windows15.spec journeys15.spec` 17/17 (60,76 s). `python -m tools.transfer151` nội bộ 6/12 (2,94 s), trượt M0–M4 và D0. SHA-256 12426828fcabdbd08e760c37df3f8e63fba427b9993380c8cd766647379f7573. Tiếp theo sửa ý định, rồi phiên, bằng chứng, bài thực hành và runner. Quyền live cũ đã đóng.
