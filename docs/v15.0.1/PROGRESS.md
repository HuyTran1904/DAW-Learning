# Tiến độ PC 15

## 28/12/2026 · 15.0.1 · Mốc 0 trên 202f76bb

Python 3.11.9, Node 22.22, npm 10.9.4. DB, KB riêng dưới `.local-grading/v151/base`, bỏ key và cờ live. `pytest -q tests/test_review{120,130,140}.py --tb=short` 165/165 (13,56 s), `pytest -q tests/test_review150.py --tb=short` 12/38 (6,86 s), đúng 26 lỗi dự kiến. `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 windows15.spec journeys15.spec` 17/17 (60,76 s). `python -m tools.transfer151` nội bộ 6/12 (2,94 s), trượt M0–M4 và D0. SHA-256 12426828fcabdbd08e760c37df3f8e63fba427b9993380c8cd766647379f7573. Tiếp theo sửa ý định, rồi phiên, bằng chứng, bài thực hành và runner. Quyền live cũ đã đóng.


## 28/12/2026 · 15.0.1 · Mốc 1

Dùng chung mệnh đề cho chỉ dẫn và phiếu, tách hủy toàn cục, giữ một kênh và độ dài one-shot. `pytest tests/test_review150.py -k "draft or two_moves or length_not_force or ordinary_clap"` 36/36 (4,56 s). Nhóm `test_{intent15,packets15,transfer15,remedy13,intent151}` trượt 4 do giữ lưới chưa áp dụng tiếp sang độ dài. Sau sửa, 16/16 ca trực tiếp, 471/471 nhóm (28,26 s), `intent151.spec` Edge 1/1 (6,16 s), ảnh đúng hai hướng, giữ snare, chưa gửi. Nội bộ `tools.transfer151` 12/12 (2,73 s), bộ cũ 165/165 (13,09 s) trước sửa điều kiện cuối. Tiếp theo tách phiếu và phiên, còn hai lỗi WAV/MIDI cho mốc 3.


## 28/12/2026 · 15.0.1 · Mốc 2

Hợp đồng 15.0.1-text-1, phiên RAM 64 × 600 s, hai lượt hỏi tiếp, tách tab và tệp, so JSON đã gửi với preview. `python -m api.contracts`, `npm.cmd --prefix frontend run build` 10,56 s. `pytest tests/test_{teacher15,packets15,receipts15}.py` 56/56 (8,73 s), `pytest tests/test_dialogue151.py` 2/2 (3,68 s). `test:unit` 258/258 (10,01 s). Edge `dialogue151 intent151 journeys15` 19/19 (75,69 s) ở ba kích thước 100/125%, có 3 lượt cùng A/B. Xem ảnh nút xác nhận còn rõ khi phóng. Mô phỏng trong app thử cách ly. LIVE BLOCKED. Tiếp theo kiểm căn cứ WAV/MIDI và nguồn Quantizer.


## 28/12/2026 · 15.0.1 · Mốc 3

`pytest tests/test_review150.py -k "wav_gain_only or midi_focus"` lần đầu 1/2 do lẫn hãy/hay, sau sửa 2/2 (3,35 s), toàn phụ lục 38/38 (4,47 s). `pytest tests/test_{gain15,focus15,teacher15,evidence151}` 160/160 (6,71 s). Build 10,62 s, Edge `inspect14 dialogue151` 9/9 (40,96 s), `evidence151` 1/1 (6,17 s) và ảnh ô 3 khớp mốc A, chưa nghe bằng tai. `python -m tools.eval15` 35,37 s phát hiện 10 có ưu tiên nhầm Start time. Sửa graph, 42/42 kiểm bằng chứng, chạy lại 34,09 s, từng ID khớp lịch sử 239/240 cả bốn mode. Chấm riêng `source151` 240/240 cả bốn, giữ đề cũ. [Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm) phân biệt Sensitivity và Start time. Tiếp theo ba vòng tự luyện và phiếu mù.


## 28/12/2026 · 15.0.1 · Mốc 4

Studio có ba lộ trình A/B/C, chế độ thao tác tay, sổ tự khai tách khỏi thành thạo, lịch 48 giờ/7 ngày bằng đồng hồ giả. `pytest tests/test_{memory13,memory14,panel13,panel14,teaching151}` 25/25 (5,65 s), build 11,01 s, lint 3,49 s, Vitest 258/258 (10,89 s), Edge `teaching151 inspect14 memory14` 10/10 (37,36 s). Xem ảnh, bỏ chỉ dẫn dời nốt ngược mục tiêu Trap, gọn số đo và giữ ghi chú. Chạy lại build 10,64 s, 258/258 (10,18 s), 25/25 (5,81 s), Edge `teaching151 inspect14` 7/7 (28,76 s). `tools.panel15 collect` trên lưu trữ Git 202f76bb và bản sửa, `tools.panel151 export` 36 cặp, 2 × 72 dòng trống, tách đáp án. Chấm người và thực hành FL Studio thật NOT RUN. Tiếp theo tối ưu công cụ, kiểm bản khóa và kit.


## 28/12/2026 · 15.0.1 · Mốc 5 trước kiểm toàn bộ

Bộ chạy `check15.ps1 -Suite focus -Slice teaching -Cases teaching151.spec` 42,69 s, 25/25 Python, 13/13 Vitest, 4/4 Edge. Sửa Vitest quét nhầm bản lưu và đối chiếu danh sách số ít. `python -m tools.resume151` 44,51 s, kiểm cache đúng và từ chối thay cờ, tệp, log, marker dở, lọc 0 ca. Tách chỉ mục từng ứng dụng. Cùng 17 ID Edge qua hết, 60,76 → 63,76 s lúc trùng đo phụ thuộc → 55,56 s khi đo riêng, cộng 0,54 s dựng KB. Đã bỏ lượt typecheck riêng 7,74 s vì build kiểm lại. Khi gõ tiếp đã solo, giữ đúng kênh, kiểm thêm thu hồi nguồn và trả lời muộn. `pytest tests/test_{intent151,dialogue151,review150}.py` 61/61 (9,72 s), chuyển tình huống 12/12 (2,88 s), `test_release_windows` 7/7 (0,67 s). Tiếp theo khóa và chạy `-Suite final`, dry-run, kit và đối chiếu ID. LIVE BLOCKED.


## 28/12/2026 · 15.0.1 · Sửa hồi quy trước khi khóa lại

`check15.ps1 -Suite final` trên 4df1694 trượt 2/5586 Python (626,22 s), 258/258 Vitest, build qua. Dừng đúng tiến trình test sau 11 Edge, không tính kết quả dở. Ca giữ vòng bị bắt nhầm bởi ‘cái trước’, chữ ‘hát’ của câu compressor bị hiểu thành hi-hat. Tách theo ngữ cảnh và giữ dấu trước khi chuẩn hóa. `pytest tests/test_intent72.py::test_keep_loop tests/test_receipt_contract12.py::test_full_route` 8/8 (15,27 s), nhóm trực tiếp cùng phụ lục 76/76 (19,19 s), `intent151.spec` 1/1 (6,85 s). `tools.eval15` 35,78 s bốn mode giữ 239/240 lịch sử, thêm tiêu chí nguồn đạt 240/240. Tiếp theo chạy lại toàn bộ từ đầu trên SHA mới.


## 28/12/2026 · 15.0.1 · Bổ sung sau rà soát

`check15.ps1 -Suite final` trên 749a1c1 qua 5590/5590 Python, 258/258 Vitest, Edge 991/991 và 208/208 ma trận trong 9440,78 s. `tools.live15 --dry-run` 6/6 mô phỏng. Kit 1699/1699 (299,29 s), 4 lần mở, sao lưu và phục hồi. Khi đọc phiếu cũ thấy 36 cặp giống nhau, bổ sung tập đối chiếu có 18 câu đích, 18 đối chứng. `pytest tests/test_intent151.py -k vocal_context` trượt 4/4 rồi đạt 4/4 sau khi phân biệt lúc giọng vào với chuyển giọng, giới hạn nhận xét về bè trên bản tổng. Nhóm intent151, panel13, panel14, teaching151, review150 đạt 79/79 (8,99 s), Edge intent151 1/1 (6,38 s), `tools.eval15` 35,21 s giữ 239/240 và 240/240 theo nguồn cả bốn mode. 14 cặp khác, 22 cặp giống. Chưa có người chấm. Tiếp theo khóa lại, kiểm toàn bộ, kit mới và nâng cấp. LIVE BLOCKED.


## 28/12/2026 · 15.0.1 · Bàn giao trước khi push, 23:55 giờ Việt Nam

Nhánh `fix/daw-learning-15-0-1-coach-pc`, mã ứng dụng `b1b1b62`. Đã triển khai ý định tiếng Việt theo kênh, hai lượt hỏi tiếp, giới hạn nhận xét WAV/MIDI, nguồn Quantizer, ba bài tự luyện FL Studio và bốn nhóm kiểm nhanh. Xem `docs/v15.0.1/REVIEW.md` để lấy lệnh, mã kiểm và thứ tự tiếp tục. Đợt này chỉ ghi tài liệu, chưa đẩy hoặc phát hành.

- `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\check15.ps1 -Suite final` đang chạy tại `.local-grading/v151/4f3f2427-2cfb-4a61-832b-02bc77ae8158`. Python 5594/5594 (640,33 s) gồm 165 cũ và 38 phụ lục, lint qua, Vitest 258/258 (30,31 s), build qua (10,40 s). Khi ghi sổ, Edge qua 434/991, chưa có ca trượt. Còn 4 × 52 lượt cấu hình sau nhóm chính. Chưa cấp PASS toàn bộ.
- `python -m tools.eval15` (38,61 s) giữ nguyên từng ID 239/240 ở cả bốn cấu hình, 240/240 khi chấm bổ sung nguồn. Bộ nội bộ chuyển tình huống 6/12 → 12/12. Cùng 17 ID Edge tiết kiệm 4,65 s sau tính chi phí dựng chỉ mục.
- Kiểm tiếp tiến trình 50470 và 37183 hoặc log tương ứng trước khi chạy mới. Kit mới ở `.local-grading/v151/kit3`, đã cài, đang kiểm. Còn đối chiếu ID, ảnh, lỗi, tiến trình, kiểm G1–G6 bằng `tools.live15 --dry-run` đúng build, xác minh kit, sao lưu và nâng cấp sổ tạm. Chỉ ghi kết quả cho SHA thực chạy. Không dùng lại GUID sau khi đổi HEAD.
- LIVE BLOCKED, chưa có quyền mới và không phát sinh chi phí. Đánh giá người học NOT RUN. Hai phiếu mù cho 36 cặp đã sẵn sàng tại `.local-grading/v151/blind3/forms`. Không đưa phiếu, log, thư viện hay khóa lên GitHub.
