# QA-REPORT · PC 5.x

## 5.0 · từ 4d92e2a

Windows Python 3.11.9, Node 22.22.0, npm 10.9.4. Dùng .venv/Scripts/python -m tools.road40 5.0 cùng nhãn và nhóm trong .local-grading/road40/5.0/*/steps.jsonl (lệnh, thời gian, exit), head.txt và run.json. runtime50 web,edge,diff PASS 24/24, target50 PASS 25 (CPU/Auto kiểm bằng mock, 5 ca sáng tác tách riêng). suite50 và pc50 đang chạy.

## 5.1 · từ 5c3b92b

tools.road40 5.1 bench51 catalog,probe tools.bench51 0 1 2 2m. Seed 5001. Nguồn hoặc trạng thái đúng, không bịa observations. Theo dõi thêm 3 trên bản sao frozen. Chi tiết cập nhật trong MODELS.md.

## 5.2 · từ 725a833

rerun52 python PASS, fix52 edge music52 PASS, front52 web,diff PASS. 4B 9/17, CPU 4/17 bài phân loại. Chưa kết luận về giảng dạy.
