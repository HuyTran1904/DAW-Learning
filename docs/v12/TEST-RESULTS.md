# Ứng viên PC 12.0

Bản kiểm tra kỹ thuật nội bộ, chưa phát hành. Gemini thật PASS 3/3 trên c0532ab. Xem [biên nhận và giới hạn](LIVE-GEMINI.md). Thẩm định giáo viên NOT RUN. Xem [bảng truy xuất](EVAL.md), [lịch sử](PROGRESS.md) và [hợp đồng live](LIVE-GEMINI.md).

- PASS 11.5.1 sau khi tái hiện 2 đạt, 7 trượt ở phụ lục. Kiểm sai chiều A/B, giải thích EQ sai dù trích dẫn hợp lệ, phủ định và bảo toàn trạng thái.
- PASS 11.8 py8 181 ca, pc8b 8 ca sau khi sửa nội dung trùng.
- PASS 11.9 py9 89 ca, pc9b 5 ca. PC 1366×768 và 1920×1080, một worker. Bộ tình huống 24/24 kiểm tra tự động trên đường đã nâng cấp, phiếu chấm chưa thẩm định.
- PASS lint, typecheck, unit 233/233 và build. PASS Edge 943/943 ca trong 106 tệp, 943 ID riêng, 0 trượt, 0 bỏ qua, 0 retry. Thời gian khoảng 1,6 giờ. Đối chiếu candidate/list.log với candidate/test.log theo tệp, vị trí và tiêu đề. Một project Edge. Lưu candidate/coverage.json và 589 ảnh PNG trong candidate/results.

Những lượt chạy con không cộng dồn vào tổng. Thư mục bằng chứng riêng .local-grading/v12.

## Nghiệm thu bổ sung 27/12/2026

**PASS tích hợp Gemini thật.** Cả ba biên nhận ở c0532ab khớp với sổ chi phí, bản dựng Edge và digest preflight. L3 dùng cả GraphRAG và quyết định đổi hướng của agent. Không gửi thêm bất kỳ yêu cầu Gemini nào. Sau sửa, ba Context vẫn khớp digest gốc trong kiểm tra ngoại tuyến tại tests/test_receipt_contract12.py. Không coi đó là lần live trên backend mới.

- 49729c1 sửa định tuyến theo mục đích, chặn lấy nguồn khi thiếu dữ liệu, tách hướng dẫn theo nhạc cụ trong câu hỏi với ví dụ ở tài liệu. Luồng mặc định và graph đều qua 24/24 tiêu chí xác định ở finalcards27. Chưa có người dạy chấm phiếu.
- Graph và agent từng đạt 60/60 Top 1 đơn, 124/124 Recall@3 theo ý, 30/30 đủ nguồn nhiều ý và 0/30 nhận sai. Xem [điều kiện và hạn chế của tập kiểm](EVAL.md).
- Kiểm API trên 120 câu chính và 30 câu bổ sung đều qua. Bộ contract27b đạt 96/96, pkgtests27 đạt 22/22, lint và typecheck thành công, Vitest 233/233. Giữ nguyên build frontend của lần live. Thư mục log ở .local-grading/v12.
- Lệnh kiểm biên nhận chỉ đọc là `python -m tools.accept12` từ môi trường đã cài của checkout gốc. Không sử dụng lại runner live.

### Kiểm lại trên Windows

| Phạm vi | Đạt | Trượt | Bỏ qua | Bằng chứng |
|---|---:|---:|---:|---|
| pytest toàn bộ tại thời điểm bắt đầu | 3785 | 0 | 0 | full27/pytest.log, 553,54 s, hai cảnh báo phụ thuộc |
| Kiểm bổ sung sau khi bắt đầu pytest | 5 | 0 | 0 | test_receipt_contract12.py trong contract27b, đã liệt kê 3790 ca ở collect27 |
| Vitest | 233 | 0 | 0 | front27/test-unit.log |
| Edge liên quan đến thay đổi | 166 | 0 | 0 | edge27b/coverage.json khớp 166 ID trong 65 tệp |
| pytest cài sạch | 72 | 0 | 0 | kit27/trial.log |
| Edge từ gói cài sạch, bật cả hai cờ | 7 | 0 | 0 | kitpc27/test.log, evidence12, loop12 và studies75, 1366×768 và 1920×1080 |

Gói thử nội bộ ở 2b4ccbc, đường dẫn .local-grading/v12/kit27/DAW-Learning-2-preview-win64.zip. SHA-256 `ea80de93f1e4531b11b7e4c3ff536dc73ceecc57efb20165b97b93d28f319bf8`. Có đủ 350 bài, 906 tệp, đối chiếu các tệp api, coach và frontend/dist với checkout. Kiểm tên tệp và mẫu khóa đã biết trong mã không phát hiện DB cá nhân, khóa hoặc log. Không quét nội dung bên trong wheel. Lệnh start-v2.cmd --test đã chạy từ thư mục mới, health và today trả 200, dùng ngoại tuyến, tra chương → graph → kiểm nguồn. Đã dừng phiên thử. Xem kit27/audit.json và boot27/boot.json. Chưa phát hành. Hồ sơ kiểm thử sau khi đóng gói nằm ở checkout.

Không cộng các bộ chạy con hoặc mượn 943 kết quả của 26/12 cho bản sửa. Bộ Edge mới tập trung ở Coach và luồng học liên quan. Không chạy lại toàn bộ giáo trình trên backend sửa ngày 27/12.

## Bản thử 20c3d47 · kết quả ngày 26/12 trước khi sửa định tuyến

- PASS lệnh `& $py -m pytest -q --tb=short` tại all12, 3748/3748 trong 532,23 giây. Hai cảnh báo phụ thuộc, không có ca bỏ qua. PASS matrix12 với rerank 24/24. PASS qwen2.5:0.5b, một lượt review76.guide thật bằng CPU, ưu tiên b4-grid, 7146 ms gồm tải 4310 ms.
- PASS gói .local-grading/v12/kit12/DAW-Learning-2-preview-win64.zip. SHA-256 `c984940ea18507721e09bf18ce24bf8f9e060ec4e372a6a8aab71d6a7af498e5`. 905 tệp, 350 bài, index đúng SHA. Kiểm tên tệp và mẫu khóa đã biết trong mã, không thấy khóa, sổ thật, DB, log hay phiên cá nhân. Không quét bên trong wheel. Gói dùng hai thư mục wheel v10-wheels và v2-wheels, không phát hành.
- PASS cài sạch install.cmd --no-pause tại kit12/trial, 72/72 kiểm thử cài đặt và nghiệp vụ. Lần gọi sớm khi pip chưa xong thiếu FastAPI. Sau khi cài xong start-v2.cmd --test chạy đúng trên 4173. GET health 200, trang today trùng bản dựng, 2 mẫu hats, 3 truy vấn ngoại tuyến đều đủ fl-swing-mix và trap-potila, 309 / 63 / 55 ms. Đã dừng backend thử và xác nhận cổng trống. Xem kit12/audit.json và boot12b/boot.json.

- PASS Edge trên gói cài sạch tại kitpc12, 11/11 với DAW_TEST_ROOT trỏ bản cài và cả hai cờ bật. Gồm blind11, coach12, home-resume10, loop12, studies75 và welch11. Nhật ký mới sau khi đóng gói được lưu trong repo. Không đóng gói lại sau khi kiểm checksum.
- PASS mô phỏng có Edge ở df24afa, cùng index với bản dựng đầu. L1 dùng trap-potila và fl-mixer. L2 xác nhận b2-grid cùng số đo trái chiều. L3 bước chapter thiếu căn cứ, chuyển graph lấy fl-swing-mix và trap-potila rồi verify. Trạng thái simulated, mỗi ca đúng một request tới MockTransport. Mỗi usage và chi phí trong các biên nhận này đều là fixture.
- FAIL tiêu chí tự động của luồng tham chiếu cũ ở 7/24 tình huống (ID 2, 3, 9, 10, 11, 18, 19). Phần lớn kiểm mục nguồn và nhận diện thiếu dữ liệu. Luồng dùng graph 24/24. Hai cờ vẫn mặc định tắt. Bài đo MIDI dùng cùng rubric ở cả hai cách trình bày. Không quy kết chênh lệch cho Gemini.

## Lệnh đã dùng

Trong PowerShell riêng với thư viện và KB thử như [EVAL](EVAL.md), xóa key khỏi môi trường con, dùng FTS và tắt suy luận cục bộ cho hồi quy.

~~~powershell
& $py -m pytest -q --tb=short
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit -- --maxWorkers=2
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --list
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --output=../.local-grading/v12/candidate/results
& $py release_windows.py --wheels .local-grading/v10-wheels --preview-wheels .local-grading/v2-wheels --output .local-grading/v12/kit12
& $py -m tools.live12 --dry-run
git diff --check
~~~

[Biên bản máy đọc được](acceptance.json) tách mô phỏng và live. Quyết định giữ bản thử nội bộ. Kết quả live được cập nhật riêng ngày 27/12. Chưa có thẩm định sư phạm hoặc phát hành.
