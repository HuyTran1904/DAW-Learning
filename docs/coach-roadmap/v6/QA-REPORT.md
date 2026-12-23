# QA-REPORT · DAW Learning 6 PC

## 5.7.1 · từ 054f5ea

Dưới .local-grading/road40/5.7.1, nhãn cuối thư mục là tên lượt. Python 3.11.9, Node 22.22.0, npm.cmd 10.9.4, CPU, seed hash 0, Edge headless một worker tắt GPU. baseline6 170/170, red571 2/14, edgeRed571 0/4, green571 203/206, variants571 219/219. web571 lint, typecheck, 54/54 và build PASS. edge571 10/10. Ảnh beforeListen.png, Em ở 95 BPM, 10,11 s. Đã kiểm thời gian, onset, phổ, MIDI và hủy lượt cũ. preview571 PASS. Cảnh báo dung lượng bundle. Các lượt trước variants571 chưa có mã băm cây nguồn bổ sung, xem head.txt và steps.jsonl.

## 5.7.1 · hồi quy toàn bộ · từ 9b91423

full571 2791 qua, 27 trượt sau 456,01 giây. Giữ log. Không có bằng chứng chất lượng sư phạm từ kiểm thử tự động.

## 5.7.1 · sửa R13 · từ 9b91423

pc571 156/159 trong 12,1 phút. Trượt aural35, lesson-requests35 và recording35. Một lần WinError 10054 khi ngắt socket, ca today-pc vẫn qua. guard571 397/397 gồm cả 27 ca Python trượt. guardEdge571 15 passed (1.0m) gồm cả ba ca trình duyệt trượt. Không cộng lại như bộ độc lập.

## 5.8 · từ f63b964

check58 121/121. compareFix58 136/136 mỗi chế độ sau sửa, không quy cho AI. web58 unit 54/54, lint, typecheck, build và show58 PASS. flows58 16/16 bật cờ điều khiển, một worker. Bộ đầy đủ trước đó để cờ tắt. Đã dỡ model CPU thử trước khi mở Edge.

## 5.9 · từ c65afb4

legacy59 590 dòng. before59 mã con 2 do thiếu quyền. fix59 42/42. migration59 590, retry59 ghi thêm 0. legacyInv59 454 cùng một tác giả. backup59, restore59, integrity59 cùng fingerprint. stressFix59 đủ 4 cỡ qua. web59 unit 54, build và show59 PASS.

## 6.0 · từ 4a3a771

fix60 55/55. register60, registryIn60, compile60, import60, repeat60, check60, count60 PASS. 46 mục ghi đúng một lần. web60 unit 54/54, lint, typecheck, build, show60 PASS.

## 6.1 · từ f145e27

units61 26/26. reviewEdge61 và listen61 kiểm lọc, trang 1280–1920, 8 WAV phát tắt tiếng. Xem ảnh draft.png của listen61. web61, 54 unit và show61 qua. audit61 và freeze61 mã con 2 đúng dự kiến. Không xuất tập huấn luyện.

## 6.1 · hồi quy PC · từ f145e27

full61 2.837 qua, 1 trượt. pc61 159/159. Sau sửa R14, fallback61 37/37, webFix61 54/54, lint, build, typecheck, showFix61 và cadence61 5/5 qua.

## 6.2 · kiểm đầu vào · từ b7b1353

test62 14/14. guard62 28/28. pairsFix62 22/22. auditFix62 46/46. liveAudit62 mã 2 đúng dự kiến. dry05, dry4, dry8 và doc62 qua. 126 bài có đích hợp lệ ở giới hạn 1.024, 0 mẫu train.

## 6.2 · kiểm checkpoint thật · từ b7b1353

doc4, doc8, baseline05, baseline4, baseline8 và smoke62 qua. cpu-sr0tgygt khớp SHA-256 adapter ở bước 12 sau dừng tại 6. noML62 62/62. web62 và show62 qua khi môi trường ứng dụng thiếu torch, peft và transformers.

## 6.3 · PC và Linux · từ b5f960a

testFix63 38/38. tiny63, win63, linuxFix63, manifest63, cost63, web63, show63 PASS. Ảnh Linux được build lại từ môi trường sạch. Quay về base đúng sau chuyển về PC. GPU NOT_RUN.

## 6.4 · ứng viên PC · từ bd2236b

units64 54/54 và unitsFinal64 6/6. checkBefore64 mã 2. scale64 thành công 62.500 dòng kỹ thuật. generalDev64 Hit@1 và Hit@3 150/150, MRR 1. flDev64 149/150 cả hai, MRR 0,9933. Replay khớp. web64 54/54, show64, launcher64 PASS. currentPanel64 0/35 và 0/24. pilot64 và tally64 0/12.

## 6.4 · kiểm định kín ở a2089c7 · từ a2089c7

full64 2.860/2.860, hai cảnh báo Starlette và Altair. pc64 Edge 159/159. clean64 126,64 giây. finalGeneral64 Hit@1 128/150, Hit@3 140/150, MRR@5 0,8911. finalFl64 126/150, 139/150, 0,8811. Không lệch replay. Cả hai trượt MRR, FL còn trượt Hit@1. fixReport64 12/12.

## 6.4 · bàn giao beta PC ngày 23-12-2026 · từ b226611

b226611 full64 2.861/2.861, web64 54/54 và lint, typecheck, build PASS. pc64 Edge 159/159, controls64 riêng 1/1. clean64, launcher64, show64, scale64, generalDev64 và flDev64 PASS. Kiểm kín chỉ một lần mỗi bộ ở a2089c7. reportFix64 4B ghi báo cáo thành công. blocked64 8B mã con 2 vì chưa đủ điều kiện. Đã kiểm đúng tên model, kiểm tra trọng số và bằng chứng Linux trên cả hai.
