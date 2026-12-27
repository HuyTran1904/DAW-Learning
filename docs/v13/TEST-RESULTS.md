# Kết quả ứng viên PC 13 · 89114fb

Thư mục kiểm độc lập nằm dưới .local-grading/v13. Đọc [tiến độ](PROGRESS.md) để biết các lượt trượt trước khi sửa. Không cộng dồn lượt kiểm lại vào số ca.

| Phần | Bằng chứng | Nhận định |
|---|---|---|
| 12.0.1 | 20/60 thành 60/60 và 9 followup, 8 Edge ở 4 cấu hình | PASS hồi quy, chưa tái hiện timeout gốc trong môi trường này |
| 12.1 | 3 tình huống dry-run qua Edge và fingerprint 12 giữ nguyên | PASS transport mô phỏng, BLOCKED Gemini mới |
| 12.2 | 350 liên kết, Top 3 FTS 289/350 và MiniLM 295/350 | FAIL ngưỡng 315 bài |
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

**Gói dùng kiểm cuối** nằm trong .local-grading/v13/kit13b. SHA-256 55cd7aee44317eb7855d3eccb690a69cbfc1a30c09bf04877126bc0845822e5e. PASS cài mới, 72/72 trong 20,98 giây, kiểm SHA, 922 mục gồm 350 bài, hai lượt khởi động riêng bootLast1 và bootLast2 với DB thử. Cả hai lượt đều xác nhận hash tài nguyên, HTTP 200, hai chương cho câu nhiều ý và Alt+V thuộc fl-ghost. File trợ giúp trong ZIP được chụp lúc đóng gói trước khi có kết quả cuối. Dùng báo cáo checkout khi quyết định phát hành.
