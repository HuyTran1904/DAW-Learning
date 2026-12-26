# DAW Learning 5.7 beta · Đánh giá nhánh PC và việc cần sửa trước khi thuê GPU

Ngày 23/12/2026 · [Commit 054f5ea](https://github.com/HuyTran1904/DAW-Learning/commit/054f5ea1f3bc8739d9f1b17f117addccf380b61f) · [Thay đổi từ 4.0](https://github.com/HuyTran1904/DAW-Learning/compare/4d92e2a...054f5ea) · 20 commit, 99 tệp thay đổi.

**Quyết định đề xuất — giữ beta, chưa thuê GPU.** Học viên có thể dùng bản này để tập theo lộ trình và so bản thu. Cần tự kiểm lại giọng, tempo và nhịp trong câu trả lời. Chưa có bộ dữ liệu đủ điều kiện để train Coach cho người dùng.

## 1. Những gì tôi kiểm tra độc lập

Trên bản sao riêng, Python 3.11.18, Node 24, Chromium 158 Linux chạy ẩn, một worker, tắt GPU. Không dùng máy Windows của chủ dự án, không mở Ollama, không train, không tải bài người dùng lên mạng và không sửa mã nguồn trên GitHub.

| Phạm vi | Kết quả |
|---|---|
| Backend | 295 ca đạt. Các tệp test Python thêm hoặc sửa từ 4.0 và 7 tệp hồi quy. Một cảnh báo Starlette. |
| Frontend | Lint, kiểm tra kiểu, build thành công. 54/54 ca unit đạt. Vite còn cảnh báo kích thước bundle. |
| PC | 14 ca đạt gồm bảo vệ ghi chú, nhớ và xóa qua hai tab, đổi thông số, vào 5 lộ trình, tiếp tục bài hôm sau, cảnh báo 8B. Thêm 1 ca điều khiển FL với cờ thử nghiệm và 1 ca kiểm trình duyệt chạy ẩn. Tổng 16 ca từ repo. |
| Giới hạn | Lần đầu kiểm headless thất bại vì Chromium thiếu cờ --enable-automation để đọc dòng lệnh qua CDP. Thêm cờ vào cấu hình kiểm thử tạm rồi chạy lại đạt. Không tính ca WAV riêng cần tệp từ FL Studio. Chưa chạy toàn bộ suite, Edge Windows hoặc model thật. |
| Kiểm tra riêng | Gọi Coach ngoại tuyến với 37 tình huống, dùng trình duyệt ghi lại thêm chuỗi 6 lượt và đọc trạng thái JSON. Đây là phép thử tìm lỗi, không dùng làm tỷ lệ đúng chung. |
| Dữ liệu | Dựng lại lô bằng tools.editor57.publish, chạy tools.train5.prepare, tools.train5.export và tools.batch57.assign. Kiểm giới hạn đầu vào bằng file tạm. |

### Những lỗi cũ đã sửa trong phạm vi đã kiểm

- Cả bốn đường rời bài qua sidebar, đo WAV, Back và Đổi bài đều hiện cảnh báo. Chọn ở lại giữ chữ. Khi phản hồi lưu bị mất, thử lại và mở đúng phiên bản đã lưu.
- Câu hỏi Dm ở 85 BPM, Fa thăng thứ, 90bpm, Đô trưởng và “Chuyển sang giọng Mi thứ giúp mình” đã chạy đúng. Mở rộng 8 ô ở 88 BPM tạo hai mẫu nghe đúng thời lượng.
- Danh mục 35 bài có 14 bài dùng 13 cặp nghe và 21 bài tự làm. Dm7/Dm9, vị trí bass, trọng âm hi-hat đã tách đúng tên và bài thu đúp chuyển sang tự thực hành. Chưa có giáo viên xác nhận 35 bài.

## 2. Lỗi còn tái hiện được

### P1 · Trả sai giọng, nhịp hoặc đích thay đổi

Mở /studio/analyze, tắt model local, chọn FL Studio. Thử hai câu đầu ở phiên mới. Với các câu đổi thông số, bắt đầu từ “Viết vòng hợp âm R&B 4 ô nhịp ở giọng Rê thứ 88 BPM”.

| Câu thử | Thực tế | Điều kiện nghiệm thu |
|---|---|---|
| Em thích R&B, cho em vòng hợp âm 8 ô ở giọng Rê thứ 80 BPM | Mi thứ, 8 ô, 80 BPM | Rê thứ. Phân biệt đại từ “Em” với tên hợp âm Em trong “giọng Em”. |
| Viết vòng hợp âm R&B 4 ô ở giọng Rê thứ nhịp 4/4 | Mở bài đếm nhịp 3/4 | Rê thứ, 4 ô, nhịp 4/4. Giữ riêng luồng hỏi cách đếm 3/4 và hỏi lại khi mẫu chưa hỗ trợ 6/8. |
| Đổi từ Rê thứ sang Mi thứ | Giữ Rê thứ | Mi thứ, giữ tempo và số ô |
| đổi từ 88 bpm sang 95 bpm | Giữ 88 BPM | 95 BPM, giữ giọng và số ô |
| từ 4 ô lên 8 ô | Giữ 4 ô | 8 ô |
| Không đổi tempo, chỉ tăng lên 8 ô | Mở hướng dẫn Tap Tempo | Giữ 88 BPM và tăng lên 8 ô |
| Giờ đổi sang Trap, giữ nguyên 4 ô 88 bpm | Vẫn là R&B | Đổi style hoặc hỏi lại nếu chưa hỗ trợ |

Trong chuỗi trình duyệt, sau hai lệnh đổi giọng và đổi tempo, “nghe thử” vẫn trả Rê thứ, 88 BPM, dài 10,909 giây. Kỳ vọng Mi thứ, 95 BPM và khoảng 10,105 giây cho 4 ô nhịp 4/4. Lỗi ảnh hưởng trực tiếp mẫu phát cho học viên.

**Điểm cần sửa** — [music_request.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/coach/music_request.py#L38-L93) lấy kết quả khớp đầu tiên cho giọng và BPM. [studio_task.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/coach/studio_task.py#L92-L99) loại cả mẫu có 4/4. [turn36.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/api/turn36.py#L57-L83) chỉ cập nhật key, mode, bars và tempo. Ưu tiên đích ngữ nghĩa, xử lý phủ định theo từng thuộc tính, xác minh thông số trước khi phát. Nếu còn mơ hồ, hỏi lại một ý và giữ trạng thái cũ.

### P1 · Model được gọi nhưng khả năng điều khiển hội thoại còn hẹp

[api/coaching.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/api/coaching.py#L184-L214) nhận một đề xuất action rồi tắt local cho lượt xử lý tiếp theo trong nhánh này. Trong continue_turn, chỉ đề xuất listen có nhánh riêng. Chưa thấy model quyết định đích giọng, tempo hoặc số ô trong các ca trên. Cần tách chỉ số “đã gọi model” và “đề xuất hợp lệ đã làm thay đổi quyết định”. So cùng câu với local tắt, bật và lỗi. Giữ công cụ nhạc lý kiểm tra đầu ra và không cho model tự tạo phép đo.

## 3. Dữ liệu thật đang ở đâu?

| Chỉ số do tôi dựng lại | Kết quả |
|---|---:|
| Dòng ban đầu và bổ sung | 510 + 80 = 590 |
| Ngoài phạm vi, cần kiểm riêng tư, thiếu nguồn gốc | 120 + 14 + 2 = 136 |
| Chờ duyệt, thiếu quyền đã xác minh | 454 |
| Phân theo tác vụ | 414 teaching, 40 review, 0 intent |
| Chưa chỉ định thể loại | 318 |
| Số giá trị tác giả | 1, toàn bộ mang tên Codex |
| Được duyệt / đủ điều kiện / đã xuất | 0 / 0 / 0 |
| Train / dev / test | 0 / 0 / 0 |

**Vì sao duyệt đủ vẫn chưa giải quyết hết?** Tôi truyền 454 ứng viên vào hàm chia nhóm để kiểm tính khả thi, không tạo quyền giả. [batch57.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/tools/batch57.py#L76-L126) nối mọi bản ghi cùng tác giả, cùng dự án, họ biến thể hoặc nguồn. Hàm cần ít nhất ba nhóm độc lập và trả về tập rỗng. Thêm 50.000 bài cùng tác giả vẫn gặp điều kiện này. Cần nhóm tác giả và nguồn gốc độc lập thực sự cho dev/test. Không đổi tên tác giả giả tạo. Kiểm thêm từng task có mẫu riêng trong train và dev trước khi cho fit. Muốn dạy model xác định ý định, cần tạo mẫu intent có đích rõ.

**Giới hạn 50.000 mẫu.** 80 bản nháp bổ sung chiếm 92.191 byte. Lặp 625 lần chỉ để thử kích thước tạo tệp tạm 57.619.375 byte, xấp xỉ 55 MiB. Hàm [local_lines](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/tools/batch57.py#L161-L167) chặn vì vượt 16 MiB với lỗi invalid sidecar trước khi kiểm trùng. Đây là kiểm tra giới hạn đọc một tệp, không phải bộ 50.000 mẫu có nội dung riêng. Nên chia tệp có manifest, đọc tuần tự và kiểm quyền, trùng, nhóm liên thông trên toàn bộ lô. Giữ giới hạn dung lượng từng phần và hỗ trợ tiếp tục sau gián đoạn.

## 4. Thuê GPU và kiểm tra model

- [Báo cáo GPU của repo](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/docs/coach-roadmap/v5/GPU-READINESS.md) ghi có 12 bước LoRA CPU và QLoRA RTX 5060, tiếp tục từ bước 6 trên Qwen2 cực nhỏ khởi tạo ngẫu nhiên. Đó là diễn tập kỹ thuật. Chưa có bằng chứng fine-tuning trên bài nhạc đủ quyền.
- [base57.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/tools/base57.py#L11-L15) đang ghim Qwen2.5-0.5B-Instruct cho trainer. [peft57.py](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/tools/peft57.py#L108-L148) giới hạn cấu hình Linux 3090 và 4090 vào dry-run. Cần xác minh checkpoint, tokenizer, template, VRAM, resume và khả năng nạp adapter đúng model đích trước khi mua giờ máy.
- [train5.readiness](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/tools/train5.py#L71-L83) đọc bằng chứng diễn tập CPU/CUDA, các lý do chặn còn lại đang cố định. Nên tính lại từ manifest, quyền, kiểm tra split và bằng chứng Linux. Tách kết luận kỹ thuật với quyền chi tiền. Giữ số tiền được phép thuê bằng 0.
- [Báo cáo model](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/docs/coach-roadmap/v5/MODELS.md) ghi 4B và FTS5 đều đạt 82/82 trên bộ mở sau sửa. 4B phân loại riêng đúng 9/17. [Kết quả truy xuất](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/docs/coach-roadmap/v5/RETRIEVAL.md) ghi MRR@5 chung 0,8911 và FL Studio 0,8811, cùng dưới 0,90. Bộ 24 câu FL từng được dùng sửa lỗi. Tôi không mở nhãn hoặc dùng bộ khóa để tối ưu.
- [Nhật ký hiển thị](https://github.com/HuyTran1904/DAW-Learning/blob/054f5ea/docs/coach-roadmap/v5/DISPLAY.md) ghi đỉnh lấy mẫu 7.630/8.151 MiB khi chạy 8B cùng Edge và test Python, kèm nhiều lần nạp model. Chưa chứng minh driver reset hoặc hỏng phần cứng. Đề xuất ưu tiên offline, 4B chạy riêng nếu ổn định, tránh lặp thử 8B đồng thời tác vụ nặng.

## 5. Đoạn giao việc tiếp cho Codex

> Làm trên nhánh kế tiếp từ 054f5ea hoặc hậu duệ có sẵn. PC, CPU và trình duyệt ẩn trước. Không chi tiền, không upload, không kích hoạt lại benchmark GPU trên máy đang chớp màn hình. Đọc AGENTS.md và docs/coach-roadmap/v5. Tạo test đỏ cho các ca ở mục 2, sửa bộ đọc tham số, luồng cập nhật trạng thái và kiểm luôn WAV. Đo đóng góp model bằng đối chứng, không chỉ ghi model_id. Tiếp theo bổ sung kiểm tra khả năng chia nhóm từng task, nguồn tác giả độc lập, công cụ nhập nhiều phần và test tải 50.000 dòng giả riêng biệt ngoài dữ liệu thật. Đừng gán quyền hay nhân bản để tăng số lượng. Chọn checkpoint đích theo kết quả kiểm thử trước khi mở rộng trainer. Thay lý do chặn cố định bằng kiểm tra bằng chứng thật, giữ rào cản chi phí riêng. Mỗi giai đoạn chạy test mục tiêu, regression, build, ứng dụng thật và PC E2E, cập nhật TASKS, trạng thái và NEXT. Báo riêng ca thất bại, thiếu dữ liệu và việc chờ thẩm định. Giữ beta cho đến khi có bằng chứng chất lượng giảng dạy và pilot thật.
