# Bàn giao DAW Learning 2.0

Nhánh feature/daw-learning-2-frontend. Mốc 44c8279 sau P5. Kiểm tra git status -sb và git log -5 trước khi tiếp tục. Tệp kế hoạch docs/DAW-Learning-2.0-Codex.md của chủ dự án chưa được stage. Không merge, push hoặc chạm DB cá nhân. Không bổ sung AI.

Đã có 31146a2 P0, f5a7293 P1, 9a6ff92 P2, 73591f3 P3, 93eaa9e P4, 16114cc và 44c8279 P5. Đọc TASKS.md, ACCEPTANCE.md và PARITY.md để phân biệt phần đã thử với các điều kiện còn mở. P1–P3 và P5 còn thiếu một số ca, P7–8 chưa đạt. V1 start.cmd vẫn mặc định.

Bản thử dùng start-v2.cmd, http://127.0.0.1:8765/today và .local-grading/v2/preview.sqlite3. E2E tự cấp DB tạm trong api/e2e.py. Dùng Set-Location frontend rồi npm.cmd run build, npm.cmd run test:e2e. Chạy .venv/Scripts/python -m api.contracts sau khi sửa model. Bộ Python gần nhất 811 đạt trên bản sao sạch, 2 bỏ qua vì thiếu .venv trong bản sao. Lỗi layout checkbox sau khi trả lời đã sửa, chạy lại đạt 4/4. Thử nghiệm dùng Edge thật với viewport mô phỏng. Chưa thử người học và phần cứng.

Tiếp theo mở rộng Score cho piano_triads và bass_808, MIDI round trip và 5 nhiệm vụ trong phòng DAW. Giữ logic nhận thưởng trong cùng transaction, không cho client tự gửi điểm. Sau mỗi phần cập nhật bảng kiểm tra và chạy lại desktop, mobile.
