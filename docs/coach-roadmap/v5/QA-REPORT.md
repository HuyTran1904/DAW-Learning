# QA-REPORT · PC 5.x

## 5.0 · từ 4d92e2a

Windows Python 3.11.9, Node 22.22.0, npm 10.9.4. Dùng .venv/Scripts/python -m tools.road40 5.0 cùng nhãn và nhóm trong .local-grading/road40/5.0/*/steps.jsonl (lệnh, thời gian, exit), head.txt và run.json. runtime50 web,edge,diff PASS 24/24, target50 PASS 25 (CPU/Auto kiểm bằng mock, 5 ca sáng tác tách riêng). suite50 và pc50 đang chạy.

## 5.1 · từ 5c3b92b

tools.road40 5.1 bench51 catalog,probe tools.bench51 0 1 2 2m. Seed 5001. Nguồn hoặc trạng thái đúng, không bịa observations. Theo dõi thêm 3 trên bản sao frozen. Chi tiết cập nhật trong MODELS.md.

## 5.2 · từ 725a833

rerun52 python PASS, fix52 edge music52 PASS, front52 web,diff PASS. 4B 9/17, CPU 4/17 bài phân loại. Chưa kết luận về giảng dạy.

## 5.2 · sự cố hiển thị · từ aa6ed68

lightGreen python PASS 164/164. software52 edge,diff PASS 1/1. Edge 159.0.4402.78 xác nhận headless, GPU compositing disabled_software. preview52 PASS trước khi dừng.

## 5.3 · CPU · từ 6ae6a5e

review53 và controls53 exit 0. corpusFix53 python PASS 9/9. open53 catalog,dev,devFL exit 0. Nguồn đầu 150/150 và 149/150, 1 câu FL thiếu nguồn. Phát lại không lệch.

## 5.4–5.5 · chỉ CPU · từ 22d095b

readiness54 PASS 11/11. runs5/doctor-l5klyxh0, readiness-kzir7qzw exit 0. prepare-3n0d18ht, audit-hfmx0fbd, export-b8v_a6k5 exit 2 như yêu cầu. Xem GPU-READINESS.md.

## 5.6 · CPU · từ ee6d884

review56 PASS 59, type56 và lightBuild56 exit 0. first56 PASS 1 Edge headless phần mềm, một worker, ca nộp hai lần và mở lại hôm sau.

## 5.7 · PC beta · từ 5c9cd71

light57 typecheck, unit 54/54 và build PASS. tabs57 edge,diff PASS 2/2 (1 worker, headless, phần mềm). audit57 lint và typecheck PASS. Không còn tác vụ đo hoặc model lúc 14:41:04.

## 5.7 · GPU có giám sát · từ 4f8c5dd

smallGpu và guarded4 probe exit 0, guardTests PASS 10/10. 82/82 đúng nguồn hoặc trạng thái, 67/69 lượt gọi được xác minh, 2 dự phòng. Xem MODELS.md và DISPLAY.md.

## 5.5 · diễn tập sau cấp phép · từ 8ae348e

proof5 python,diff 21/21. cpu-at98lxyb và cuda-8d_gmley exit 0, chạy liên tục và dừng ở bước 6 rồi tiếp tục đến 12. readiness-ozzvtvjr exit 0. offlineAfter5 82/82. Xem GPU-READINESS.md.

## 5.7 · kiểm dữ liệu · từ 9187b2c

dataGreen57 17/17, genresGreen 5/5. Ba lượt prepare, audit, export mới nhất đều chặn đúng với exit 2, 0 đủ quyền. Xem DATA.md.

## 5.7 · giao diện và truy xuất · từ d116b50

pc57 153/153 Edge trước thay đổi, build57 lint/typecheck/54 unit/build PASS. placementGreen 5/5 Edge, diff PASS. compare57 chạy 150 + 150 + 24 câu mở.

## 5.7 · PC và huấn luyện ngoại tuyến · từ 60b0340

resumeGreen57 PASS 30, matrixGreen57 PASS 6. Xem GPU-READINESS.md. finalGeneral MRR@5 0,8911 và finalFL 0,8811, cùng FAIL. Chưa đủ điều kiện phát hành.

## 5.6–5.7 · nghe giấu nhãn · từ 0011812

listenRed57 thiếu module, listenGreen57 4/4, listenFinal57 6/6. Hai lệnh tổng hợp với lô trống cho NOT_RUN. 0/12 bài thật.

## 5.7 · cách ly model và sửa đường giảng bài · từ e364bea

definitionsRed57 4 FAIL, definitionsGreen57 41/41 sau sửa, gồm readiness, định nghĩa có dấu và không dấu. Không đo lại tập khóa.

## 5.7 · xác minh trực tiếp · từ ab37a02

Từ ab37a02, cpuFinal570, 571, 572 chạy ba nhóm CPU theo chỉ số tệp trong git ls-files chia dư 3. Lần lượt 897, 1189, 679 PASS trong 153,09, 245,09, 107,81 giây. Đã đối chiếu tên tệp từ steps.jsonl, không trùng. lessonLocal57 và liveLesson57 PASS 7/7 mỗi bên, 6 lượt dùng model. launcher57 exit 0 trong 4,86 giây. Xem MODELS.md.

## 5.7 · bàn giao Windows beta · từ 61fc074

newInstall57 113,944 giây qua trên bản sao từ git ls-files, đường dẫn có dấu cách, Python mới, pip check, npm ci offline, build, chỉ mục và 35 bài, readiness, package, preview Edge. verifyPC57 13/13 trong 44,5 giây với một worker headless, phần mềm, diff sạch. Đã xem ảnh 1366×768 của launcher57 và 1280×720 của placementGreen. Cổng 8765 trống sau khi kiểm tra. Đây là các ca chạy lại có chọn lọc sau pc57 153/153, không cộng trùng.

## Kiểm xuất WAV 23/12 bằng FL Studio 26.2.1.5875

Đã xác định đường dẫn FL64.exe trên ổ D từ đăng ký ứng dụng Windows. Lần rà thư mục chuẩn trên C chỉ nhận diện ASIO. Theo [hướng dẫn xuất tệp Image-Line](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm), dùng /Ewav /R với đường dẫn tuyệt đối tới bản sao FLP và /O tới thư mục riêng. Đã chạy ẩn, không mở bài cá nhân hoặc đặt lại cấu hình. Hai dự án kiểm thử của hãng, không dùng để huấn luyện. Phiên bản, checksum và thời gian nằm trong render.json dưới .local-grading/road40/5.7.

- 20261223-153546-flKeysPC, FL Keys, mã thoát 0 nhưng cả hai kênh đều im lặng. FAIL nếu dùng làm ví dụ có âm thanh. Chưa kết luận nguyên nhân. Coach yêu cầu kiểm tra vùng phát và đồng hồ Master, không nhận xét âm sắc.
- 20261223-153616-oscPC, 3OSC, mã thoát 0. PASS. 88.430 khung PCM16 stereo, 44.100 Hz, RMS 0,108012 FS. Đỉnh mẫu −9,04158 dBFS ở 0,251837 giây. Hai phép đọc PCM độc lập bằng Python và Node kiểm giá trị trả về. Không đo true peak hoặc khẳng định chất lượng nghệ thuật.
- Kiểm lại bằng tools.road40 5.7 <nhãn> catalog,probe tools.verify_fl57 <thư mục 3OSC> <thư mục FL Keys>. Đặt DAW_FACTORY_RENDER và DAW_FACTORY_SILENT lần lượt là đường dẫn tuyệt đối hai thư mục đó để bật export57.spec.ts. Không tải lên, không đưa WAV hay dự án hãng vào Git. Ảnh flEdge57 chỉ dùng nội bộ. Đây là kiểm xuất và nhập lại trong Coach, chưa phải bài học viên hoặc kiểm trọn phiên sáng tác trong FL Studio.

## 5.7 · xuất WAV FL Studio 2026 · từ ac24c4e

renderGreen 13/13 Python, flRead57 PASS, flEdge57 8/8 Edge headless, diff sạch. Đã xem hai ảnh.

## 5.3 · biên soạn bổ sung và đối chiếu nguồn · từ cbe4632

sourceFix 2/2, checkedSources57 501 vị trí khớp, 9 đối chiếu riêng. editorFix57 10/10. original57 tạo 80 bản nháp, ba lệnh prepare, audit, export chặn đúng như DATA.md.

## 5.7 · Giảng thao tác FL Studio và kiểm phiếu độc lập · từ 249522a

trialFL57 309/309. Sau khi sửa nội dung, controlRegression57 322/322, teacherEdge57 8/8 với một worker Edge headless. Xem ảnh của bốn câu hỏi. finalOpen57 đúng đầu 150/150 chung, 149/150 FL và 24/24 câu FL bổ sung, không phát sinh nhận xét đo âm thanh ngoài dự kiến. Không chạy lại hai phép đo khóa. currentPanel57, panelCheck57 và bookCheck57 cho kết quả NOT_RUN, 0/35 và 0/24. bookGreen57 đạt 68/68 gồm kiểm sửa HTML, phiếu mâu thuẫn và cấm tự cấp quyền. Đã xem SHEET.png và ORIGINAL.png trong bookCheck57. Hai trang có 59 và 80 mục, không tràn ngang ở 1280, 1536, 1920 px, không phát sinh yêu cầu ra ngoài. checkWeb57 lint, typecheck, unit 54/54 và build qua. builtPreview57 Edge 159 qua Hôm nay, Luyện tập và Phân tích trên thư viện tạm.

end570, end571, end572 chạy trên CPU với cờ thử nghiệm tắt. Đã so danh sách tệp trong steps.jsonl với git ls-files, đủ 195 tệp, không trùng. 1.058 + 886 + 845 = 2.789 ca qua, 0 trượt. Cảnh báo từ Altair và Starlette. Hai ca kiểm phiếu thêm sau lúc thu thập đã chạy trong bookGreen57, không cộng dồn số ca chạy lại.
