# Bằng chứng PC15

Gốc riêng .local-grading/v15. Xem BASELINE, PROGRESS và LIVE-GEMINI cho lệnh, exit và giới hạn quyền. Cờ 00,10,01,11 theo thứ tự Graph và Agent. Không cộng dồn những lượt cùng ID.

|Đầu vào|Trước|Mã và phép thử|Sau|
|---|---|---|---|
|Đề xuất giọng, chưa chốt|Đổi ngoài ý|clauses14, review140 proposal|Giữ giọng cả bốn cấu hình|
|Giữ lực hoặc độ dài, đổi vế khác|Thêm thao tác thừa|tasks13, review140|Chỉ thao tác phần cần đổi|
|Kick và hat ngược chiều|Mất đích sau|drums15, test_intent15|Tách hướng từng kênh|
|Thiếu Limiter, lưu nốt MIDI, tách hat|Nhầm thao tác|windows14, windows15.spec|Hỏi công cụ, truy nhật ký, giữ Pattern có sẵn|
|Gain PCM16|Ba mức âm trượt|inspection14, gain15|Qua đối chiếu hai chiều, mức thấp báo chưa đủ chắc chắn|
|Ô sau MIDI lùi xa lưới|Chưa có so cặp|focus15, test_focus15|Ghi cả hai dấu|
|Ghi sổ và quyền Gemini|Chưa có quyền riêng PC15|teacher15, journeys15.spec|Lưu riêng, không tự cấp chia sẻ|

Ngày 28/12/2026 đối chiếu manual Windows trực tuyến [Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm), [Edit và Paste](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_menu.htm), [Split by channel](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_patterns.htm), [Score Logger](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/recording_scores.htm), [Fruity Limiter COMP](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Limiter.htm). Kiểm trên bản sao bằng so đầu nốt, độ dài, cột velocity và mute từng kênh. Bản FL đang cài và nghe thật chưa xác minh.

## Lượt kiểm trước sửa hộp thoại

Mã chạy 8f7163e. Hợp đồng 15.0-text-2, FTS, Graph và Agent mặc định tắt. Kiểm Python bằng venv Windows, một luồng BLAS. Trình duyệt Edge headless, --disable-gpu, một worker. Lỗi ban đầu và kết quả sửa phải được đọc cùng nhau.

- Lượt 160e2c29-e847-4fab-83f3-bd7623d92093 chạy tools/check15.ps1 -Suite final. Python cũ trượt 6/5468. Ba lỗi ở test_course13 và test_fit13 do câu trả lời lực trống đi tắt qua kiểm nguồn. Ba cấu hình ở test_remedy13 hiểu giữ lưới là giữ lực. python15b chạy trước khi sửa lưới trượt 3/5470, không dùng làm kết quả chốt.
- Lượt python15c sau khi sửa, python -m pytest -v --tb=short ở 8f7163e, 5470/5470, 903,10 giây, exit 0, stderr rỗng. Hai cảnh báo phụ thuộc Altair và Starlette. remedy15 gồm 647 ca đích, 165 ca hồi quy nằm trong đó. Hai bộ tools.eval14 và tools.eval15 lần cuối giữ nguyên 300/300 và 239/240 mỗi cờ. Giữ nguyên nhãn lệch ID số 3. Xem EVAL.md.
- Lint, typecheck, 257 Vitest và build của runner lần lượt 5,59 / 10,57 / 56,53 / 22,50 giây, exit 0. Frontend không đổi ở lượt sửa lưới. lock2 có 23 ca Edge (gồm inspect14, memory14, journeys15, windows15) và 6 lượt mô phỏng. Đã xem ảnh 1366×768 ở 125% trong lock2/results. Test chuyển focus qua tab headless và đổi kích thước cùng CSS zoom, không thay đổi thiết lập Windows. Alt+Tab vật lý và nghe bằng tai chưa kiểm.
- Lệnh đóng gói release_windows.py --wheels .local-grading/v10-wheels --preview-wheels .local-grading/v2-wheels --output .local-grading/v15/kit15f. Xác nhận 912 mục trong ZIP, 850 tệp trong manifest so với disk, 60 wheel khớp hash offline.lock, đủ 350 bài. Không lấy ZIP cũ kit15, b, c, d, e. Gói b và c trượt test_contract_types, sửa bằng khai báo EvidencePreview15 và TeacherTicket15, sinh lại models.ts. D và e qua nhưng khác bản chốt.
- Gói kiểm trước sửa giao diện .local-grading/v15/kit15f/DAW-Learning-2-preview-win64.zip. SHA-256 b73f675ec8fb7c7ebc014417ce61db96e327cdbeedd5f12ab2f323afd7a5d2c7. Cài mới tại Máy thử/DAW-Learning-2-preview-win64 với install.cmd --no-pause. pip check thành công. 1699/1699 kiểm thử gói, 447,46 giây, exit 0. Cảnh báo thiếu Tcl/Tk của tiện ích cũ, có thể dùng restore.cmd --console hoặc start-exports.cmd --console.
- tools.kit14 chạy bốn lượt HTTP ở kit15f thành công, đọc tài liệu Ghost channels, ghi và mở lại, sao lưu, phục hồi sang thư viện mới rồi kiểm bản gốc. tools.upgrade15 ở boot15f dùng git archive 5b5da67 và Python vừa cài, giữ nguyên sổ thử schema 2 khi nâng rồi đọc ngược trên bản sao, mở start-v2.cmd hai lần ở 8765, health, /today, dữ liệu sau khởi động và trạng thái ngoại tuyến đạt. Không dùng sổ thật của người học hoặc thay đổi thư viện gốc.


- Lượt Edge đầu 974/979, runner exit 1. workshops37 ở cả năm phong cách trượt do nhiều dialog cùng tồn tại. Sửa key giữa các thành phần ngang cấp, thêm kiểm số hộp thoại lúc chấm và khi đóng, không nới timeout. 5/5 qua tại workshop15. Từng ma trận 00, 10, 01, 11 đều 40/40. Cảnh báo màu Node không liên quan đến nội dung bài. Không tính lượt sửa riêng là lần chạy toàn bộ sạch.

## Ứng viên 4aed897

Mã ứng dụng, mã frontend và KB ở build.json. Biên nhận đợt cuối và giới hạn ở LIVE-GEMINI.md. Bộ 221 kiểm thử bắt buộc và liên quan ở meaninglock qua, không dùng key. Gói hiện hành .local-grading/v15/kit15g/DAW-Learning-2-preview-win64.zip, SHA-256 409c34031c0a2397b1f8840271291f2ce9434c459700d04a769feba7f88766af. 912 mục, đối chiếu 850 hash nguồn trên đĩa, 60 wheel và 350 bài. Đã kiểm hai lần start-v2.cmd, khôi phục sổ 14 và trạng thái tắt cloud ở boot15g.

### Lượt cuối trên PC

RunId 8a56e9b4-d7f2-47e7-9f41-a7b55a062695, powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\check15.ps1 -Suite final. Exit tổng 0. Đối chiếu hash và mã thoát từng bước trong validation.json. Source 4aed897 giữ nguyên đến cuối, chỉ cập nhật báo cáo. Hash runtime và index.html sau dựng lại vẫn khớp biên nhận thật.

|Bước|Kết quả|
|---|---|
|pytest|5481/5481, 630,27 giây trong pytest, stderr rỗng, 2 cảnh báo phụ thuộc|
|Lint, TypeScript, build|Exit 0 từng lệnh|
|Vitest|257/257 ở 29 tệp|
|Edge Windows|979/979, 116 tệp, 623 ảnh, 6334,99 giây|
|Đối chiếu ID|979 ID riêng, 0 lần retry, 0 bỏ qua, 0 flaky, 0 thiếu hoặc thừa|
|Graph/Agent 00, 10, 01, 11|40/40 ở từng cấu hình, kiểm riêng|
|Bộ cài kit15g|1699/1699, 296,69 giây, 4 lần mở HTTP, sao lưu và phục hồi sang thư viện riêng|

Có cảnh báo cờ màu của Node, chỉ thị use client của React Router khi đóng gói, cảnh báo thư viện Python và thiếu Tcl/Tk cho tiện ích cũ. Không phát hiện traceback hay lỗi callback trong stderr. Cổng 4173 và 8765 từ chối kết nối sau kiểm. Windows từng báo 1909 khi tạo shell kiểm thử cách ly. Các lệnh cần thiết đã thực hiện được trong tiến trình được phép. Không sửa tài khoản, Registry hoặc driver.

### Quyết định

- Ngoại tuyến và cài sạch trên máy thử đạt kiểm kỹ thuật. Giữ FL Studio, FTS và 00 mặc định. Graph và Agent chưa chứng minh đủ lợi ích để đổi mặc định.
- Tích hợp Gemini và ma trận kỹ thuật G1–G6 đạt trên cùng bản dựng. Xem LIVE-GEMINI.md và receipts.json. Chỉ sử dụng quyền riêng cho bộ thử. Người dùng tự quyết định về quyền dùng hằng ngày tại Studio. Đã đóng chiến dịch. Không gọi thêm khi tiếp tục công việc.
- Không kết luận đã đạt toàn bộ tiêu chí giảng dạy. Bộ nội bộ mở đề có 239/240 sau sửa. Câu G6 về phối khí chỉ là giả thuyết, không suy ra đã thay đổi phối khí từ hai WAV chỉ khác mức. G5 có nhận xét quá tuyệt đối về khả năng nghe. Hai phiếu chấm độc lập và kiểm học viên sau 48 giờ, 7 ngày chưa có người tham gia. Chưa kiểm bằng tai người, Alt+Tab vật lý và FL Studio thật. Vì vậy giữ nhãn ứng viên Windows PC, chưa phát hành.
