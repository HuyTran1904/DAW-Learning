# Nhật ký 12 · feature/daw-learning-12-agentic-coach-pc

## 11.5.1 · từ 96f7352

PASS hồi quy từ HEAD 96f73524, origin/feature/daw-learning-11-gemini-coach-pc cùng SHA. Chạy nguyên phụ lục tests/test_followup115.py 2 đạt 7 trượt trước sửa (before/result.log). EQ sai với nguồn đúng lọt qua MockTransport. Sửa biên xuất thành LessonChoice, quy tắc khoảng, đích, chiều và chỉ mô tả, xử lý câu tư vấn, hàng chờ chủ đề và sổ đối soát. Cập nhật test hợp đồng theo schema mới. pytest nhóm followup115, gemini11, v11, graph11, negation641, context70, policy69, clap68, rubric75, review76 đạt 159/159 gồm phụ lục 9/9 và phục hồi sổ trên bản sao. Build và Edge --workers=1 coach12 coach11 cloud11 studies75 negation641 22/22, 0 bỏ qua. Log và ảnh .local-grading/v12/a4 và pc115. Live BLOCKED vì chủ máy chưa bật cờ. Tiếp theo runner riêng và sổ dùng chung. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 11.6 · từ 9fecc60

BLOCKED live 0/2, thiếu cờ và sổ đồng ý, chưa truy vấn tài khoản. Không có lệnh gọi Google. PASS python -m tools.live12 --dry-run --case L1 và L2 qua Edge và FastAPI, số liệu mô phỏng tách trong .local-grading/v12/receipts. L2 đọc JSON lớn ban đầu FAIL do Edge bỏ body, đã chuyển đối chiếu finding ở server và mã câu tự kiểm trong DOM. Từng có 1/161 lỗi do thêm số đo của ô khác khi câu hỏi về vị trí không đổi. Chỉ thêm khi có hai chiều trái nhau, pytest nhóm cũ và runner đạt 161/161 tại b2. Tiếp theo đóng băng holdout, đánh giá graph và giữ tắt mặc định. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 11.7 freeze · từ a271777

PASS tools.graph11, open67, open73 (exit 0, .local-grading/v12/old). FTS Top 1 lần lượt 1/12, 129/135, 149/153. Graph cũ 3/12, Top 3 12/12, sai 0/3. PASS kiểm SHA-256 chuẩn LF và số ca 60/30/30, dev 6/2/2 riêng. Nhãn tạm của Codex, NOT RUN thẩm định chuyên gia. Tiếp theo biên dịch và thử trên dev. Live BLOCKED. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 11.7 · từ c66019c

PASS pytest py7 170/170, npm build, Edge pc7 5/5 với DAW_GRAPH12=1. tools.eval12 --sets graph11 hold12 (MiniLM CPU, seed 1201) tại .local-grading/v12/hold7. Top 1 cũ 12/12, mới 50/60, Recall@3 113/124, đủ sau cắt 28/30. FAIL nhận sai 2/30 (n20, n25), giữ cờ tắt. Chuyển hai ca thành hồi quy và khóa sealed12 trước khi sửa, 118 ca giữ nguyên, chỉ 2 ca thay mới. Nhãn tạm, live BLOCKED. Tiếp theo sửa phạm vi rồi thử agent. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 11.7 scope · từ 94ade89

FAIL red7 tái hiện lấy nguồn vocal cho câu chấm MIDI. PASS green7 pytest tests/test_graph12.py 10/10, green7pc Edge coach12.spec với graph 2/2. Đã chặn cả API khi thiếu âm thanh hoặc phiên bản FL chưa có căn cứ. Tiếp theo so sánh bốn chế độ trên sealed12, agent tắt mặc định. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 11.8 · từ d1dc982

PASS py8 181/181, py8b 20/20, build8, L3 --dry-run mô phỏng. FAIL pc8 3 ca trùng lời khuyên và agent 11/12 vì chặn cả ứng viên ngoài phạm vi. Sửa và chạy lại PASS pc8b 8/8, final8 tools.eval12 --sets graph11 sealed12 --modes fts hybrid graph agent với rerank CPU, cũ 12/12, mới 50/60, 113/124, 28/30, sai 0/30. Xem docs/v12/results.json và errors.json. Hai cờ vẫn tắt, agent chưa tăng độ phủ. L1–3 thật BLOCKED. Tiếp theo bài tự làm và phiếu sư phạm. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 11.9 · từ ecb5795

PASS py9 89/89. tools.teaching12 24/24 kiểm tra xác định (mỗi nhóm 8), .local-grading/v12/cards9/blind.csv chưa thẩm định. Edge pc9 7/7, xem ảnh 1366 và 1920 thấy còn gợi ý đích, sửa và thêm assertion. PASS pc9b 5/5 qua Hôm nay, tự kiểm, A/B, ẩn mẫu, thử lại tắt AI, lưu hai lần và restart. Ảnh trong pc9b/results. Tiếp theo toàn bộ hồi quy và cài sạch. Live BLOCKED. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 12.0 candidate · từ 50d7395

PASS lint, typecheck, test:unit 233/233, build SHA-256 index 94021ba94c6a856894ea0e89723f03edc5d6c563bb6c285dd2eb49adc3f6e22d. PASS pkgchecks 45/45. PASS Ollama local qwen2.5:0.5b CPU 100% via review76.guide, một lượt thật (cpu12/ollama.json). IN_PROGRESS pytest đầy đủ all12/pytest.log và Edge candidate/test.log, 943 ca liệt kê, một worker. NOT RUN cài sạch. Live BLOCKED. Tiếp theo kiểm gói và đối chiếu tổng theo ID. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 12.0 offline · từ 20c3d47

PASS all12 3748 ca Python, 2 cảnh báo. PASS matrix12 24 ca rerank. PASS cài sạch kit12, 72 ca, start-v2.cmd --test và HTTP tại boot12b. Xem TEST-RESULTS. Edge IN_PROGRESS 83/943 ID đã khớp, log .local-grading/v12/candidate/test.log, không khởi động lại suite nếu còn chạy. Tiếp theo đối chiếu đủ ID, chạy gói qua Edge và dry-run L1–L3. Live BLOCKED. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 12.0 handoff · từ df24afa

PASS Edge nguồn 943/943 ID duy nhất (106 tệp, 0 bỏ qua, 0 trượt), kitpc12 11/11, L1–3 mô phỏng df24afa đúng build. Xem docs/v12/acceptance.json và TEST-RESULTS.md. Luồng đối chứng cũ đạt 17/24, graph 24/24 theo tiêu chí máy. NOT RUN thẩm định người dạy. BLOCKED Gemini thật 0/3 do thiếu cờ và đồng ý, chưa gửi, không giữ tiền. Không phát hành. Phiên sau kiểm git status và tools.live12 --report trước, chỉ chạy --run --resume khi chủ máy đã cấp quyền, không cấp lại suất. Giữ mặc định ngoại tuyến. Cây làm việc giữ riêng ba prompt không theo dõi, không stage dữ liệu cá nhân.

## 27/12/2026 · Đối soát Gemini thật tại c0532ab

PASS L1, L2, L3 trên Edge với gemini-helium, 3/3 đã gửi, 0 lượt còn lại, 0,0053865 USD theo usage, giữ 0 USD. Không gọi lại. tools.accept12 đọc sổ ở mode=ro, kiểm ngữ cảnh và DOM cùng biên nhận. 35/35 pytest accept12 và followup115. 12 câu sai trong sealed12 chuyển sang misses12, khóa confirm12 gồm 108 câu cũ và 12 câu thay thế trước khi sửa. Tiếp theo sửa luồng mặc định 17/24 và phân biệt ngữ cảnh nhiều ý. Chưa có thẩm định người dạy. Ba prompt chưa theo dõi giữ riêng.

## 27/12/2026 · Sửa định tuyến từ 7f97f61

Tái hiện 20 trượt/25, sửa nhầm quantize và quan sát, sao chép bố cục và nhân đôi nốt, kích nén và nén thường, phân vai lời hát và đệm. PASS green27b 46/46. cards27 24/24 cho cả hai cách, bench27 confirm12 60/60 Top 1 đơn, 124/124 ý, 30/30 nhiều ý, sai 0/30 ở tầng graph và agent. FAIL kiểm thêm toàn luồng guided tại product27, 17/30 ca từ chối vẫn còn nguồn cũ. Khóa 30 ca scope12 bổ sung rồi sửa. Không gọi Gemini.

## 27/12/2026 · Chặn nguồn cũ và kiểm ngữ cảnh từ 96b5f3a

PASS 150/150 qua TestClient (confirm12 và scope12), gồm ca nhiều ý và từ chối khi không đủ căn cứ. PASS Edge edge27a 7/7 bật cả hai cờ. Xem ảnh phát hiện ví dụ ghi hi-hat dù câu hỏi về shaker, đã sửa cách gọi và thêm kiểm thử. PASS contract27b 96/96 gồm so dấu vân tay ba gói trước sinh với biên nhận gốc. Không gọi lại provider. IN_PROGRESS full27 và edge27b. Tiếp theo xác minh gói mới, cập nhật hồ sơ nghiệm thu.

## 27/12/2026 · Nghiệm thu tích hợp từ 49729c1

PASS đối soát L1–L3 thật tại c0532ab, so khớp Context sau sửa. PASS confirm27 đủ 124/124 ý, 0/30 nhận sai. PASS finalcards27 cả hai luồng 24/24, lint và typecheck, Vitest 233/233, pkgtests27 22/22. Không gửi lại. Giữ riêng kết quả 943 ca ở bản trước. Đang kiểm thử hồi quy bản sửa và chuẩn bị gói mới.

## 27/12/2026 · Chốt kiểm tra kỹ thuật tại 2b4ccbc

PASS full27 3785/3785 và 5 ca mới riêng, Edge 166/166 ca ảnh hưởng ở 65 tệp, Vitest 233/233. PASS kit27 cài sạch 72/72 và kitpc27 Edge 7/7, kiểm ảnh có đúng shaker, start-v2.cmd --test, checksum và 350 bài. Xem TEST-RESULTS.md và acceptance.json. Gemini thật đã đạt trên c0532ab, không gọi lại, đã dùng hết 3 lượt. Không phát hành hoặc bật cờ mặc định. NOT RUN thẩm định sư phạm độc lập. Ba tài liệu đầu vào chưa theo dõi giữ nguyên.
