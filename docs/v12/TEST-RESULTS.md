# Ứng viên PC 12.0

Bản kiểm tra kỹ thuật nội bộ, chưa phát hành. Gemini thật BLOCKED L1, L2, L3. Thẩm định giáo viên NOT RUN. Xem [bảng truy xuất](EVAL.md), [lịch sử](PROGRESS.md) và [hợp đồng live](LIVE-GEMINI.md).

- PASS 11.5.1 sau khi tái hiện 2 đạt, 7 trượt ở phụ lục. Kiểm sai chiều A/B, giải thích EQ sai dù trích dẫn hợp lệ, phủ định và bảo toàn trạng thái.
- PASS 11.8 py8 181 ca, pc8b 8 ca sau khi sửa nội dung trùng.
- PASS 11.9 py9 89 ca, pc9b 5 ca. PC 1366×768 và 1920×1080, một worker. Bộ tình huống 24/24 kiểm tra tự động trên đường đã nâng cấp, phiếu chấm chưa thẩm định.
- PASS lint, typecheck, unit 233/233 và build. PASS Edge 943/943 ca trong 106 tệp, 943 ID riêng, 0 trượt, 0 bỏ qua, 0 retry. Thời gian khoảng 1,6 giờ. Đối chiếu candidate/list.log với candidate/test.log theo tệp, vị trí và tiêu đề. Một project Edge. Lưu candidate/coverage.json và 589 ảnh PNG trong candidate/results.

Những lượt chạy con không cộng dồn vào tổng. Thư mục bằng chứng riêng .local-grading/v12.

## Bản thử 20c3d47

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

[Biên bản máy đọc được](acceptance.json) tách mô phỏng và live. Quyết định giữ bản thử nội bộ. Chưa nghiệm thu Gemini thật, thẩm định sư phạm hoặc phát hành.
