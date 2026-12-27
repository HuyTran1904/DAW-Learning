# Kết quả ứng viên PC 13 · b95049f

Thư mục kiểm độc lập nằm dưới .local-grading/v13. Đọc [tiến độ](PROGRESS.md) để biết các lượt trượt trước khi sửa. Không cộng dồn lượt kiểm lại vào số ca.

| Phần | Bằng chứng | Nhận định |
|---|---|---|
| 12.0.1 | 20/60 thành 60/60 và 9 followup, 8 Edge ở 4 cấu hình | PASS hồi quy, chưa tái hiện timeout gốc trong môi trường này |
| 12.1 | 3 tình huống dry-run qua Edge và fingerprint 12 giữ nguyên | PASS transport mô phỏng, BLOCKED Gemini mới |
| 12.2 | 350 liên kết, Top 3 FTS 296/350 và MiniLM 315/350 | FAIL từ khóa, PASS ngưỡng nội bộ với MiniLM |
| 12.3 | kiểm can thiệp đổi chương, từ chối, giới hạn thời gian và hủy | PASS kỹ thuật, còn thiếu bằng chứng lợi ích ngoài bộ đã mở |
| 12.4 | lần đầu 1e80470 FAIL, xem EVAL, kiểm bổ sung có 16 họ | NOT RUN giáo viên |
| 12.5 | 5 kiểm thử sổ và phiên Edge đóng mở lại | PASS nội bộ |
| 12.6 | 3 hành trình mỗi cấu hình, 3 kiểm API mất quyền và thu hồi | PASS nội bộ, chưa đo người học sau 48h thật |
| 13.0 | Lint, tsc, build và Vitest 257/257 trong 29 tệp | PASS giao diện cấp đơn vị |

## Lệnh và phạm vi

Từ PowerShell dùng `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/check13.ps1 -Suite final -Flags 00`. Lệnh áp dụng cho tiến trình kiểm, không đổi chính sách hệ thống. Python 3.11.9, Node 22.22, không gọi AI, FTS, tắt GPU Edge, 1 worker. Kiểm tra status.jsonl thay vì chỉ đọc mã cuối. Lần đầu ddb7c28b có 3944 qua, 6 trượt do Mute trong Channel Rack lấn velocity. Đã sửa ở 89114fb. Tiến trình đầu đã nạp mã trước khi sửa. Tách lần chạy Python sau ở full13b, cùng các biến ngoại tuyến. Playwright bắt đầu sau sửa với bản dựng mới. Đã liệt kê 952 ca trong 111 tệp. Đây là số ca dự kiến.

Dùng `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 actions13.spec course13.spec memory13.spec journey13.spec` cho từng cặp DAW_GRAPH12 và DAW_AGENT12, mỗi lần chọn --output khác. Dùng `python -m tools.live13 --dry-run` riêng. Kết quả dry không chứng minh model đã dùng dữ kiện. Thử zoom Coach bằng CSS trên trang, không thay đổi thiết lập Windows.

## Đánh giá

[Phương pháp và hạn chế](EVAL.md). confirm12 là hồi quy có trùng lặp, MRR@5 FTS 0,4566, graph 0,8575, agent 0,8575. Đây là phép kiểm truy xuất của tools.eval12. Không thay thế đánh giá đầy đủ qua API. Cờ vẫn tắt.

## Gói thử tại máy

Đóng gói bằng `python release_windows.py --wheels .local-grading/v10-wheels --preview-wheels .local-grading/v2-wheels --output .local-grading/v13/kit13a`. Tên gói DAW-Learning-2-preview-win64.zip giữ tương thích launcher. SHA-256 1f90c1acf1c8532ef184f1b2487ebe55dd2c8339bcc63d72a47031ffaa99a3ea. 922 mục, đủ 350 JSON bài. So khớp toàn bộ api, coach và frontend/dist. Kiểm mẫu tên tệp cấm và mẫu khóa đã biết, tách bộ chấm, sổ, log, thẻ mù và runner thử thật. Không giải nén wheel để rà bí mật. Tài liệu trong gói chụp trước kết quả cuối. Xem báo cáo cập nhật tại checkout.

PASS cài sạch ở kit13a/trial bằng install.cmd --no-pause ngoại tuyến. Thiếu Tcl/Tk cho tiện ích cũ, có thể dùng restore.cmd --console và start-exports.cmd --console. 72 pytest trong gói qua 19.59s gồm classroom, v2_baseline, classroom_rewards, classroom_starter, classroom_daily, install, backup10, release_windows, question_routing35. Hai lượt start-v2.cmd --test cổng 4173 riêng, HTTP 200 /today và /api/v1/health, offline, trả fl-swing-mix và trap-potila với trace chapter/graph/verify. Lần thứ hai kiểm thêm index-CbuvNHBH.js. Không thay đổi phiên cá nhân. Chưa phát hành.

Lần chạy lại full13b trên mã ứng dụng 89114fb đạt 3.956/3.956 trong 607,48 giây, hai cảnh báo phụ thuộc. Edge có lỗi 783 về Ghost channels khi câu nhắc đồng thời việc hiện nốt kênh khác và cửa sổ Piano roll. Kiểm hồi quy mới trượt 4/4 cấu hình trước sửa, sau sửa ghostGreen 145/145 ca Python đạt 23,65 giây. Gói kit13a được xây trước thay đổi này, không chọn làm bản cuối.

## Mã ứng dụng sau kiểm Ghost channels

7ad3be1 tách tín hiệu kích và nốt trống nhẹ khỏi lệnh hiện nốt mờ. Giữ nguyên frontend. tools.eval13 ev13last cho kết quả phân loại giống ev13locked trên toàn bộ 240 dòng ở từng cờ, thời gian và bộ nhớ cập nhật trong regression.json. Dùng gói kit13b khi kiểm lại. Hạn chế của kiểm thử và quyết định chưa phát hành vẫn giữ nguyên.

**Gói trước sửa DAW** nằm trong .local-grading/v13/kit13b. SHA-256 55cd7aee44317eb7855d3eccb690a69cbfc1a30c09bf04877126bc0845822e5e. PASS cài mới, 72/72 trong 20,98 giây, kiểm SHA, 922 mục gồm 350 bài, hai lượt khởi động riêng bootLast1 và bootLast2 với DB thử. Cả hai lượt đều xác nhận hash tài nguyên, HTTP 200, hai chương cho câu nhiều ý và Alt+V thuộc fl-ghost. File trợ giúp trong ZIP được chụp lúc đóng gói trước khi có kết quả cuối. Dùng báo cáo checkout khi quyết định phát hành.

## Ứng viên b95049f

Lượt Edge ban đầu ddb7c28b mất 5.774,59 giây, 951/952 qua, 1 lỗi Ghost channels, 0 bỏ qua, 0 retry, 0 flaky. Công cụ verify_pc13 đối chiếu 952 ID duy nhất, 111 tệp, 600 ảnh. Sau sửa, edgeAfterGhost trên 7ad3be1 qua 27/27 có ca 783. Python full13d 3.963 qua 622,08 giây. Mở thêm kiểm fl-main35 với cờ 10 trượt hai ca, 01 trượt một ca do từ chối chương thuộc DAW được chỉ định rõ và nhận nhầm lực hi-hat. Đã sửa, giới hạn theo nhạc cụ để giữ đúng Quantizer, 307/307 kiểm Python liên quan qua. Các gói kit13a và kit13b trước sửa chỉ dùng đối chiếu lịch sử.

Chạy lại tools.eval13 ev13seal cùng 4 cờ giữ nguyên phân loại và lớp đo, kiểm 16 tác vụ bổ sung với tools.transfer13 đạt 16/16 mỗi cấu hình trên tập đã mở. Xuất phiếu mới cho b95049f vào .local-grading/v13/panel-b95049f. Trạng thái thẩm định NOT RUN.

PASS full13e, 3.966 ca Python trong 693,97 giây, 0 trượt, hai cảnh báo thư viện. matched13 có ba cấu hình 13/13, cấu hình 11 có 11/13. Một lần chuyển trang còn ở /learn, một lần mở thư viện bị lỗi chưa rõ nguyên nhân. Thêm kiểm focus và aria-current cho từng trang trước khi nhấn phím tiếp, giữ timeout. Thêm ca cố ý mất kết nối rồi mở lại. Chạy Edge riêng confirmed13 đạt 14/14 mỗi cấu hình 00, 10, 01, 11 với fl-main35, actions13, course13, journey13, memory13, coach12 và evidence12. Không cộng với lượt đầy đủ. G1–G3 qua dry-run, xem dry-run.json, không có lượt thật cho 13.

Gói sau sửa DAW nằm trong .local-grading/v13/kit13c, cùng hash index và mã ứng dụng b95049f. SHA-256 079c329de84624da54011adcc0644eb3b7c24224a61065cc9045c8e7130fb4be. PASS kiểm 922 mục, 350 bài, cài độc lập, 72/72 trong 24,71 giây và khởi động hai lần smoke13c1, smoke13c2. Tcl/Tk vẫn thiếu cho trình phụ cũ. Xem windows.json. Không gửi bản này ra ngoài.
