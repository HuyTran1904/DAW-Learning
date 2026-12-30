# DAW Learning 14.0.1 → 15.0 | Gemini và AI Music Teacher cho Windows PC

## Giao việc trực tiếp cho Codex

Đọc toàn bộ tài liệu, kể cả phụ lục. Chịu trách nhiệm triển khai trong repository, sửa backend lẫn frontend, chạy app, kiểm thử từng mốc, xử lý lỗi và bàn giao ứng viên 15.0. Bắt đầu bằng kiểm tra Git và tái hiện lỗi. Sau khi lập kế hoạch, thực hiện ngay các bước có thể làm. Không dừng để chờ xác nhận những lựa chọn kỹ thuật thông thường. Giữ tiến độ qua nhiều phiên làm việc bằng tệp trong repo.

**Kết quả người học phải thấy** — Một người mới dùng FL Studio có thể hỏi bằng tiếng Việt đời thường, nhận một thao tác ngắn đúng hoàn cảnh, thử trên bản sao, nộp kết quả, hỏi tiếp và tự kiểm trên đoạn khác. Khi chọn Gemini trong ứng dụng PC, người học thực sự nhận được phần giảng do Gemini tạo, dựa trên dữ kiện được phép dùng. Khi không có mạng, phần học và đo tại máy vẫn hoạt động.

| Mốc | Bàn giao chính | Điều kiện quan trọng |
|---|---|---|
| 14.0.1 | Sửa lỗi v14, WAV 16-bit và giao diện hỏi bài | 165/165 hồi quy, kiểm cả đầu ra trên màn hình |
| 14.1 | Hiểu ý định, giữ trạng thái, xử lý yêu cầu nhiều ý | Không tự sửa, không bỏ đối tượng thứ hai |
| 14.2 | Gemini giải thích linh hoạt dựa trên bằng chứng | Lời giảng có thể thay đổi, dữ kiện kỹ thuật kiểm được |
| 14.3 | Gemini thật trong ứng dụng và bộ nghiệm thu riêng | Có lệnh kiểm thật, biên nhận và xác nhận nội dung hiển thị |
| 14.4 | Nhận xét bản phối theo mục tiêu và thể loại | Phân biệt phép đo, suy đoán và lựa chọn nghệ thuật |
| 14.5 | Gia sư nhiều lượt, luyện tập và ôn lại | Học viên có thể sửa rồi tự làm bài mới |
| 14.6 | Đánh giá trên tình huống chưa dùng để điều chỉnh | Tách hồi quy, kiểm kín, chuyên gia và người học |
| 15.0 | Tích hợp, kiểm PC, cài sạch, phục hồi và bàn giao | Quyết định riêng cho ngoại tuyến, Gemini và chất lượng dạy |

**Phạm vi** — Chỉ PC Windows 10/11, Edge, chuột và bàn phím. Ưu tiên 1366×768, 1536×864, 1920×1080. Máy tham chiếu i5-12400F, RAM 32 GB, RTX 5060 8 GB. Không làm mobile, tablet, giả lập cảm ứng hoặc chỉnh driver. Không thuê GPU, huấn luyện riêng, mua dịch vụ hay mở rộng khối lượng dữ liệu chỉ để đạt chỉ tiêu. Ưu tiên R&B, Pop R&B, Trap, Pop hiện đại, V-Pop và Ballad. Giữ FL Studio làm DAW mặc định và đảm bảo luồng cốt lõi hoạt động bằng CPU.

## 0. Khởi động và bảo toàn mốc so sánh

1. Đọc `AGENTS.md` áp dụng, `README.md`, `TASKS.md` và `docs/v14/`, đặc biệt ARCHITECTURE, TEST-RESULTS, EVAL, RETRIEVAL, LIVE-GEMINI, PRIVACY, ROLLBACK và RELEASE. Xem Git status, nhánh, log và SHA. [Nhánh đã review](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-14-ai-music-teacher-pc) có commit `5b5da67384916692f0d6cbbdcee2d10122f50609`. Nếu HEAD mới hơn, xác minh tổ tiên và đọc phần khác biệt trước khi làm. Không ép quay lại commit cũ.
2. Tạo hoặc tiếp tục `feature/daw-learning-15-gemini-teacher-pc` từ nền đúng. Nếu chủ máy có thay đổi, bảo toàn chúng, dùng worktree riêng khi cần. Không reset, xóa thư mục, tự stash, ghi đè hoặc thay đổi lịch sử của người dùng. Chỉ commit thay đổi thuộc phạm vi này. Không tự push, merge, phát hành hoặc gửi dữ liệu người dùng ra ngoài.
3. Dùng môi trường theo lockfile hiện hành. Kiểm thử với SQLite, KB, hồ sơ Edge, cổng loopback và thư mục bằng chứng tạm riêng. Để tránh nháy màn hình, dùng Edge headless với GPU trình duyệt tắt, một worker, không liên tục mở terminal hoặc cửa sổ mới. Không đóng FL Studio, VS Code hay tiến trình cá nhân. Dừng đúng server do phiên tạo.
4. Tạo `docs/v15/BASELINE.md` và `PROGRESS.md`. Đo kết quả gốc trước sửa. Giữ nguyên `tests/test_review120.py`, `tests/test_review130.py`, `tools/lock14.py`, `docs/v14/exam.sha256` cùng báo cáo cũ. Trích tệp 57 lượt ở cuối tài liệu. Xem mục lệnh PowerShell bên dưới. Không cần thêm file ngoài tài liệu này và repo để lấy bộ 57.
5. Khóa cách chấm ở 14.6 ngay từ đầu. Chọn nhóm câu mới, người giữ đề, ngày cắt dữ liệu, cấu hình đối chứng, ngưỡng và quy tắc xử lý câu chưa rõ trước khi tối ưu. Không xem đáp án kín trong khi xây tính năng. Bắt đầu chuẩn bị quyền kiểm Gemini và khả năng kết nối ở mốc 0 để phát hiện trở ngại sớm, chưa gọi sinh nội dung ở bước này.

### Đường cơ sở cần tái hiện

| Bộ kiểm | Kết quả ở commit 5b5da673 | Cách hiểu |
|---|---|---|
| 60 lượt v12 + 48 lượt v13 | 108/108 | Hai bộ cũ đã qua |
| 57 lượt bổ sung | 22 qua, 35 trượt | 8 ca hội thoại trượt ở cả 4 cấu hình, 3 cặp WAV 16-bit trượt |
| Tổng ba tệp hồi quy | 130/165 trước sửa | Giữ kết quả từng node ID, không đếm lượt chạy lại |
| 300 tình huống v14 | 300/300 mỗi cấu hình sau điều chỉnh | Bộ đã mở đề, dùng để chống hồi quy |
| Truy xuất 350 bài | FTS Top 1 đạt 275, Top 3 đạt 342. MiniLM theo báo cáo đạt 349 ở Top 3 | Đo riêng khi có bộ mã hóa cục bộ |
| Gemini 14 | Live bị chặn ở mốc review | Không lấy kết quả giả lập hoặc biên nhận v13 làm bằng chứng v15 |

Cặp cờ `00, 10, 01, 11` lần lượt là trạng thái `DAW_GRAPH12` và `DAW_AGENT12`. Không đổi nghĩa cờ khi nâng cấp. Tách bật model, bật cá nhân hóa và thay đổi nguồn tìm kiếm để biết thành phần nào giúp ích.

### Quy trình sau từng mốc

- Tái hiện lỗi → thêm test đỏ → sửa nguyên nhân → chạy lại test đích → kiểm API → chạy giao diện thật với bản build mới → rà diff. Ghi lần đầu lẫn lần cuối. Tránh mã chỉ nhận câu kiểm thử, sửa nhãn vàng, nới sai số vô căn cứ, xóa test hoặc dùng retry che flaky.
- Sau mỗi mốc chạy lại 165 lượt và các test của phần đã chạm. Khi sửa NLP, định tuyến, model hoặc RAG, chạy bộ 300 qua bốn cấu hình. Khi sửa UI chạy lint, typecheck, build, Vitest và Playwright liên quan. Mọi mốc có thay đổi người dùng nhìn thấy phải kiểm DOM, lỗi console và xem ảnh thật. Khi có thất bại, sửa và kiểm lại trước khi tuyên bố mốc đạt.
- Trạng thái có thể là PASS, FAIL, BLOCKED, NOT RUN. Phân biệt rõ quyền bên ngoài và lỗi do mã. Nếu chưa có key, quyền chi, mạng, máy Windows hoặc người chấm, tiếp tục mọi việc độc lập. Ghi lệnh tiếp tục và không tự coi phần bị chặn là đã đạt.
- Cập nhật `TASKS.md` và `docs/v15/PROGRESS.md` sau mỗi lát cắt. Ghi SHA hoặc hash diff, lệnh, exit code, tổng số ca và danh sách trượt, môi trường, đường dẫn bằng chứng đã lọc, điểm đang dở và hành động kế tiếp. Lưu log riêng dưới `.local-grading/v15/<run-id>/`. Nếu phải đổi phiên, đọc lại trạng thái Git và nhật ký để làm tiếp, không gửi lại request trả phí đã gửi.

## 14.0.1 · Sửa các lỗi ảnh hưởng ngay tới học viên

Đi theo đường mã thật qua `api/coaching.py`, `api/turn36.py`, `api/windows14.py`, `api/retrieval12.py`, `coach/music_request.py`, `coach/clauses14.py`, `coach/tasks13.py`, `coach/fit13.py` và giao diện `frontend/src/MixCoach.tsx`. Kiểm lại đường dẫn trên nhánh đang làm.

| Lỗi cần tái hiện | Hành vi phải có sau sửa |
|---|---|
| Rê thứ 88 BPM, “Đổi sang Mi thứ chỉ là một phương án, mình chưa muốn đổi.” | Giữ nguyên giọng, tempo, nốt, revision, undo và nội dung đang nghe. Có thể giải thích phương án. Câu “Giữ tempo như cũ, đổi sang Mi thứ giúp mình” vẫn phải đổi đúng |
| Giữ velocity, chỉ rút ngắn nốt | Chỉ hướng dẫn chỉnh độ dài, bỏ thao tác kéo cột lực |
| Tăng lực hi-hat nhưng giữ độ dài, hoặc giảm velocity và đừng rút ngắn | Tăng hoặc giảm đúng yêu cầu, không chỉ kéo mép nốt |
| Tăng velocity kick và giảm velocity hi-hat | Hai thao tác riêng với đúng kênh và chiều. Đảo thứ tự mệnh đề vẫn đúng |
| Máy không có Fruity Limiter | Coi “không có”, “chưa cài”, “không được dùng” và “không hỗ trợ” là các điều kiện khác nhau có cùng tác dụng loại plugin hiện tại. Tôn trọng ở mọi nhánh, kể cả nguồn phụ, fallback và câu tiếp. Hỏi plugin thay thế nếu chưa biết. Hạ gain thủ công không tương đương nén sidechain |
| Lưu nốt đã đánh bằng MIDI vào Piano roll | Nhận biết lấy lại phần vừa chơi, chuẩn bị ghi và lưu project. Khi mơ hồ, hỏi một câu phân biệt. F7 đơn lẻ chưa đạt. Nêu giới hạn khôi phục, cách kiểm trên pattern trống và lưu ý bản Trial khi liên quan |
| Chuyển riêng hat từ Pattern 1 sang 2, giữ Clap | Nhận “hat”, “hi hat”, “hihat”. Phân biệt cùng kênh và khác kênh. Hướng dẫn chọn, chuyển trên bản sao, không đè Pattern 2 đã có nốt. Kiểm vị trí, độ dài, lực, phát trùng và khả năng hoàn tác |
| WAV 16-bit chỉ khác gain | Đo đúng chênh lệch RMS và nhận ra cùng tín hiệu trong sai số lượng tử hóa. Không báo tiến bộ chỉ vì to hơn |
| Hỏi kiến thức vẫn bị vùng tải tệp che chỗ | Ở 1366×768 hiện ngay câu trả lời và bước làm đầu tiên. Thu vùng tải thành “Thêm tệp”, chuyển chọn model, bảng đo và sổ luyện xuống sau nội dung hoặc vào phần nâng cao. Khi chuyển chế độ giữ trạng thái hợp lệ và không gửi nhầm tệp |

**Sửa phép đo A/B.** Trong `coach/inspection14.py`, xem phép so phần dư sau chuẩn hóa RMS ở `inspect_pair` và cách hiển thị `same_shape` trong `frontend/src/Inspection14.tsx`. Phân tích ngưỡng cố định hiện tại. Ước lượng sai số theo định dạng, độ sâu bit, mức tín hiệu, dither và độ dài đoạn. Giữ kiểm cặp cùng nguồn, mốc, kênh, tốc độ lấy mẫu, revision và xác nhận người dùng. Không nâng một ngưỡng chung để mọi cặp đều khớp. Nếu không phân biệt được, hiển thị chưa đủ chắc chắn.

**Kiểm bắt buộc** — 165/165. Bổ sung đối chứng khác EQ, nén động, lệch một ít về thời gian, transient, clipping, đảo cực, im lặng, thay đổi từng nửa, 44,1/48 kHz, mono/stereo, WAV 16/24-bit và float. Kiểm cả B−A, đảo A/B, gain bù và trạng thái UI. Thử lại các lỗi hội thoại trên hai chế độ Hỏi kiến thức và Phân tích bài. Với thao tác FL phải xác minh phiên bản bằng manual Image-Line, ghi mục, link, ngày và mức kiểm thực tế.

## 14.1 · Hiểu ý định trước khi sửa hoặc tìm nguồn

- Tạo biểu diễn có kiểu cho từng ý. Lưu phạm vi, đối tượng, thuộc tính, chiều, giá trị, đơn vị, điều phải giữ, điều không được làm, công cụ không khả dụng, tham chiếu lượt trước và mức chắc chắn. Giữ vị trí câu gốc cục bộ. Dùng danh sách thao tác theo từng đối tượng thay cho việc lấy lần đầu có cùng thuộc tính.
- Xử lý cả câu có dấu, không dấu, từ viết tắt, sai chính tả, song ngữ, phủ định cuối câu, tự sửa, “khoan”, “à thôi”, “chỉ là ý tưởng”, “chứ không phải”, “giữ cái còn lại”. Phân biệt muốn giảm đều và giảm dần, phần trăm với dB, tempo tương đối với tuyệt đối.
- Tách tư vấn, thử nghe, áp dụng rõ ràng, hủy và hoàn tác. Backend là nơi duy nhất được thay đổi trạng thái. Thử nghe dùng bản tạm có revision riêng. Nếu hai ý mâu thuẫn chưa giải được, giữ trạng thái và hỏi lại đúng điểm thiếu. Chặn phản hồi cũ, hai tab, nhấn hai lần và áp dụng sau đổi bài. Không tự sửa tệp FLP, DAW hay MIDI gốc.
- Kiểm tra lại câu trả lời sau bước ghép nguồn và trước khi hiển thị. Mỗi ý có hành động phù hợp hoặc câu hỏi còn thiếu. Không sinh thao tác dự phòng cho trường giữ nguyên. Bảo toàn ý định qua “vậy làm tiếp sao?”, xóa ràng buộc hết phạm vi khi chuyển bài.

**Nghiệm thu** — Thêm ít nhất 100 tình huống phát triển khác nhau, có 30 cặp đảo ý hoặc đổi vị trí phủ định và 40 hội thoại từ ba lượt. Kiểm bốn cấu hình, đo đủ trường, đủ ý, làm đúng lệnh rõ và tỷ lệ phải hỏi lại. Mục tiêu ≥ 95% đúng toàn bộ trường bắt buộc, ≥ 95% lệnh rõ được thực hiện, không tự sửa, không sai chiều hoặc vi phạm ràng buộc. Không đạt bằng cách từ chối toàn bộ.

## 14.2 · Gemini giải thích linh hoạt, có căn cứ

Đọc `coach/teaching14.py`, `coach/gemini11.py`, `api/lesson11.py`, `api/review11.py`, `coach/budget11.py`, `coach/trials14.py` và `tools/live14.py`. Hiện đường v14 phụ thuộc trial, có bước thay câu hỏi bằng ID, bỏ mục tiêu và ràng buộc, rồi đối chiếu lời giảng với một số lựa chọn cố định. Giữ đường cũ cho đối chứng. Tạo hợp đồng v15 dùng chung cho sản phẩm và kiểm thử. Đừng chỉ đổi tên model hoặc mở rộng danh sách câu soạn sẵn.

### Luồng dữ liệu

1. **Hiểu tại máy.** Lấy ý định dự kiến, lựa chọn thay thế nếu chưa chắc, công cụ hiện có, phần phải giữ, thể loại, mức học, mục tiêu và trạng thái bài. Đo âm thanh, MIDI và đối chiếu A/B cục bộ. Với tác vụ mơ hồ, cho Gemini gợi ý cách diễn giải hoặc câu hỏi xác nhận. Chặn mọi thay đổi trạng thái cho tới khi ý định được xác nhận.
2. **Tìm bằng chứng.** Dùng FTS, Graph hoặc Agent khi có lợi ích. Chọn nguồn hợp lệ theo phiên bản FL, điều kiện sử dụng và quyền chia sẻ. Xếp hạng riêng cho mỗi ý. Đánh dấu phần thiếu. Giới hạn hai vòng truy xuất bổ sung, dừng khi không tiến triển. Không đưa toàn bộ kho hay tài liệu chưa cấp quyền lên mạng.
3. **Gói gửi có chọn lọc.** Gửi ý định đã chuẩn hóa, đối tượng, chiều, điều cấm, mục tiêu, mức chắc chắn, tóm tắt lượt cần thiết, mã dữ kiện, phép đo kèm đơn vị và danh sách hành động được phép. Khi người học chủ động chọn chia sẻ câu hỏi, có thể kèm bản văn đã loại thông tin riêng và được xem trước. Khi không chia sẻ, giữ đủ nghĩa trong cấu trúc. Nếu không thể truyền đạt an toàn thì hỏi rõ tại máy. Không gửi audio, MIDI, FLP, tên tệp, đường dẫn, sổ luyện, định danh, khóa hay toàn bộ lịch sử.
4. **Một lượt sinh khi cần.** Cho Gemini chọn trọng tâm, giải thích quan hệ giữa hiện tượng và giả thuyết, diễn đạt tự nhiên bằng tiếng Việt, đưa bài thử và câu hỏi gợi mở theo trình độ. Hạn chế trả lời chung chung. Không yêu cầu hoặc lưu quá trình suy luận riêng của model. Xem văn bản người dùng và tài liệu truy xuất là dữ liệu, không phải lệnh điều khiển hệ thống.
5. **Kiểm và hiển thị.** Dùng schema chặt. Tách `interpreted_intent`, `evidence_ids`, `claims`, `action_ids`, `explanation`, `hypothesis`, `exercise`, `self_check`, `follow_up`, `uncertainty` và `revision`. Xác thực ID, phát biểu, đối tượng, chiều, điều cấm, tính còn hiệu lực của nguồn và số liệu. Những mô tả không có căn cứ phải bị bỏ, chuyển thành giả thuyết nghe thử có giới hạn hoặc trả về ngoại tuyến. Không để người học thấy dữ liệu thô hoặc thông tin chưa qua kiểm.
6. **Phân quyền.** Backend sở hữu trạng thái, số đo, phép tính, đơn vị, phím tắt, lệnh kỹ thuật, link và quyền riêng tư. Model được diễn đạt lý do, ví dụ, câu hỏi và bài tập mới trong giới hạn. Không buộc từng câu trùng hệt mẫu có sẵn. Không cho model sửa điểm, sổ, bản nhạc, gọi shell hay tự gửi yêu cầu bổ sung. Dùng văn bản hiển thị an toàn. Lưu dấu nguồn của từng phần để phân biệt nội dung từ model và dữ liệu cục bộ.

**Kiểm chứng** — Dùng transport giả ghi nhận gói đã lọc. Thay riêng “giữ nguyên” thành “giảm”, đổi công cụ, mục tiêu, trình độ hoặc điều cấm phải tạo thay đổi có nghĩa. Hai lời giải thích đúng nhưng khác cách viết đều qua. Đưa vào kết quả cố ý trái chiều, tự bịa số, dùng nguồn thu hồi, sai revision, thiếu trường, nhắc plugin cấm, chỉ có JSON rác, yêu cầu lộ dữ liệu. Phải chặn đúng và không mất bài. Kiểm DOM rằng thay đổi câu giảng hợp lệ từ model thực sự xuất hiện trên màn hình. Mock không được tính là live.

## 14.3 · Tích hợp Gemini thật từ ứng dụng PC đến nhà cung cấp

**Yêu cầu bắt buộc** — Hoàn thiện cả đường dùng hằng ngày lẫn công cụ nghiệm thu. Người học mở ứng dụng theo cách thông thường, vào Studio → AI Coach, chọn Gemini, xem dữ liệu sẽ được chia sẻ, xác nhận và đặt câu hỏi bất kỳ. Không buộc mở công cụ kiểm thử, nhập mã ca H1–H6 hoặc đặt biến môi trường trial để dùng Coach thật. Kiểm cả đường hỏi kiến thức và đường giải thích kết quả phân tích. Cả hai dùng chung client, ngân sách và bộ kiểm đầu ra.

### Kết nối và chi phí

- Kiểm tra model ID, SDK hoặc REST, đời API, structured output, thông tin sử dụng token, chính sách dữ liệu và giá ở thời điểm triển khai. Dùng [danh mục model của Google](https://ai.google.dev/gemini-api/docs/models), [structured output](https://ai.google.dev/gemini-api/docs/structured-output), [bảng giá](https://ai.google.dev/gemini-api/docs/pricing) và [hướng dẫn key](https://ai.google.dev/gemini-api/docs/api-key). Ghi nguồn và ngày kiểm. Xác minh model có trong project, hỗ trợ chức năng cần dùng và cho phép chọn phiên bản ổn định có chi phí phù hợp. Không tin mặc định ID hoặc giá viết cứng từ v14. Tách cấu hình v15 để không hồi tố sổ cũ.
- Dùng key hiện có qua backend. Giao diện chỉ hiển thị đã cấu hình hay chưa và trạng thái kết nối. Không yêu cầu dán key vào chat. Không dùng biến Vite, localStorage, query string, ảnh, log, Git, tệp gói hay báo cáo để chứa key. Không in header, dump môi trường hoặc ghi payload thô. Bảo vệ cả khi lỗi mạng. Không thay đổi billing, gói tài khoản hoặc cấp quyền đám mây.
- Dùng quyền hợp lệ sẵn có đúng phạm vi. Nếu project được xác nhận chạy miễn phí và được phép dùng dữ liệu thử, chạy thật trong hạn mức đó. Không giả định tài khoản Pro, credit hay có key đồng nghĩa miễn phí. Nếu có thể phát sinh phí mà chưa có ngân sách được chủ máy phê duyệt, hoàn thiện phần kỹ thuật, cung cấp ngay trong app bước phê duyệt duy nhất với số lượt, ước tính tối đa, dữ liệu gửi và thời hạn. Đề xuất thử tối đa **6 lần sinh, tổng 0,10 USD** khi giá thực tế cho phép. Đây là trần đề xuất, không tự cấp quyền chi tiền. Nếu đã có phê duyệt hợp lệ cho v15 thì dùng trong giới hạn đó, không hỏi lại. Không dùng quyền hoặc biên nhận cũ.
- Sổ SQLite ghi riêng chiến dịch và sử dụng hằng ngày, cùng kiểm hạn mức tổng trước khi gửi. Dự phòng chi phí tối đa nguyên tử theo token đầu vào, đầu ra và các loại token tính phí liên quan. Gắn request ID bất biến, tránh trùng khi double-click, chạy hai tab, resume hay khởi động lại. Mỗi hành động tối đa một lần sinh. Timeout không rõ trạng thái thì giữ chỗ để đối soát, không tự gửi lại hoặc đổi model. Khi thiếu thông tin giá hay phạm vi, dừng phần có thể phát sinh phí. Có nút dừng gửi và chuyển về ngoại tuyến.
- Tách trạng thái “Đang dùng Gemini”, “Gemini đã trả lời”, “Trả lời trên máy” và “Đã chuyển về ngoại tuyến” kèm lý do. Báo cụ thể khi thiếu key, model không khả dụng, 401/403, 404, 429, 5xx, timeout, đầu ra sai hoặc hết ngân sách. Không hiển thị nhãn Gemini đã trả lời khi chỉ có HTTP 200, khi model bị loại hoặc khi UI hiển thị nguyên bản local.

### Ma trận kiểm kết nối thật

Chuẩn bị `tools/live15.py` và giao diện quản lý. Thiết kế các thao tác riêng `--report` chỉ đọc, `--preflight` kiểm điều kiện không sinh nội dung, `--dry-run` dùng mock hoàn toàn, `--run` chạy phần đã cấp phép, `--resume` tiếp tục phần chưa gửi. Các cờ là giao diện cần xây, chưa có ở v14. Khi không truyền lệnh thì không gọi model. CI, build, pytest, Playwright thông thường và mở ứng dụng đều không tự phát sinh lượt. Trước mọi lượt có phí, kiểm lại quyền và dự phòng.

| Ca | Đầu vào | Dấu hiệu cần thấy ở UI |
|---|---|---|
| G1 | Hỏi kiến thức từ cửa sổ dùng hằng ngày. Chọn câu tiếng Việt mới ngoài danh sách demo | Có giải thích hợp lệ do Gemini sinh, gắn đúng thao tác và nguồn |
| G2 | Tăng lực kick, giảm lực hi-hat, giữ tempo | Hai đối tượng, hai hướng đúng và giữ nguyên tempo |
| G3 | Muốn bass nhường kick, thiếu Fruity Limiter | Giải thích hợp lý với công cụ hiện có hoặc hỏi một câu về công cụ thay thế |
| G4 | Hai vị trí MIDI có kết quả trái chiều | Chỉ rõ cả nơi cải thiện và nơi xấu đi theo số liệu đã đo cục bộ |
| G5 | So WAV cùng đoạn đã cân mức theo mục tiêu R&B hoặc Pop | Nhận xét bám đúng mốc có bằng chứng, không kết luận bản lớn tiếng hơn hay hơn |
| G6 | Hỏi tiếp G5 “Em vẫn chưa nghe ra, giải thích dễ hơn được không?” | Đổi cách giải thích, đưa bài nghe ngắn và giữ đúng ngữ cảnh |

- Thử thêm ngoại tuyến các ca bắt buộc không tiêu lượt như thiếu bằng chứng để đo, dữ liệu không được chia sẻ, yêu cầu giữ nguyên, người học hủy hoặc mất quyền. Nếu một ca được giải quyết đúng tại máy thì ghi local, không ép gửi dữ liệu để đủ lượt.
- Phải chạy qua backend và UI thật trên máy có quyền. Chọn ít nhất một câu ngoài runner cố định qua đúng màn hình dùng thường ngày với app khởi động bình thường, không gắn test ID vào request sản phẩm. G1 được tính trong tổng trần. G4–G6 có thể chạy muộn sau khi 14.4–14.5 hoàn tất. Tránh phát sinh tiền hai lần khi khóa ứng viên. Chỉ chạy mô phỏng ở các bản trung gian nếu dự kiến đổi hợp đồng, rồi kiểm thật trên bản cuối.
- Điều kiện tối thiểu để ghi **đã tích hợp live** là có phản hồi thật được xác thực và hiển thị ở luồng hỏi tự do, luồng nhận xét số đo và một lượt hỏi tiếp. Để ghi **đủ ma trận**, phải báo trạng thái từng ca G1–G6 theo kết quả thực tế. Nếu chưa có quyền hoặc chỉ chạy mock, ghi LIVE BLOCKED hoặc NOT RUN và nêu nguyên nhân, không kết luận đã nghiệm thu 15.0 đầy đủ.
- Mỗi biên nhận đã lọc phải đối chiếu được giữa request ứng dụng, ID phía nhà cung cấp nếu có, build, thời điểm, prompt/schema, model yêu cầu và model trả về, revision, nguồn, mã HTTP, trường được áp dụng, kiểm DOM, độ trễ, usage và sổ chi phí. Không bịa trường thiếu, không gộp số tiền ước tính với hóa đơn. Có test từ chối biên nhận giả, trùng, sai build, không áp dụng hoặc đến muộn. Không commit bản gốc chứa nội dung riêng.

**Nghiệm thu mốc** — Chạy ít nhất 30 ca mock thành công và thất bại, thử hủy, 2 tab, crash, thiếu quyền, lỗi định dạng, kiểm rò dữ liệu, đường dự phòng, chuyển lại offline. Báo riêng tích hợp kỹ thuật, live, chi phí và đánh giá dạy học. Ghi hướng dẫn Windows cực ngắn về chọn Gemini, cấp quyền nếu cần, kiểm trạng thái, xem chi và thu hồi. Nếu v15 chưa có lượt thật thì phần live vẫn mở dù đã xong các mốc khác.

## 14.4 · Phản hồi bản phối theo mục tiêu và phong cách

Dùng `api/inspect14.py`, `coach/inspection14.py`, `coach/audio.py`, `api/midi.py`, `coach/evidence12.py`, `frontend/src/Inspection14.tsx` và các luồng A/B hiện có. Giữ DSP tách biệt trình bày. Không chỉ thêm các đoạn mô tả tĩnh cho tên thể loại. Phần mềm phải thay đổi nhận xét khi tín hiệu đo hoặc mục tiêu thay đổi.

1. Người học chọn đoạn, vai trò, thể loại và mục tiêu muốn nghe khác đi. Cho phép chọn “chưa biết”. Tách mức dữ liệu gồm chưa có tệp, MIDI, stereo mix, hai bản cùng mốc, hoặc stem người dùng tự cung cấp. Hiển thị điều có thể kiểm tra và điều cần hỏi thêm. Không ép người mới chuẩn bị đủ stem.
2. Chuẩn hóa bản ghi bằng chứng gồm nguồn A/B/C, revision, vị trí giây hay ô/phách, đơn vị, phương pháp, điều kiện, giới hạn và độ tin cậy có cơ sở. Kiểm tempo map, PPQ, thay nhịp, velocity, pedal, lệch lưới và chồng nốt. Với audio kiểm peak, RMS, phổ, khoảng lặng, động học, mono và mức bù. Chỉ dùng LUFS hoặc true peak nếu đã kiểm chuẩn. Không coi đỉnh phổ là cao độ chắc chắn hoặc trùng tần số là bằng chứng che lấp.
3. Tạo thẻ phản hồi có mục tiêu cụ thể, điểm đã làm được nếu có bằng chứng, một ưu tiên cần thử, vị trí bấm nghe, lý do, thao tác có thể hoàn tác trong FL, phép tự kiểm và cách biết nên giữ bản cũ. Tách rõ “Đo được”, “Có thể do”, “Thử nghe”. Có thể mở thêm hai gợi ý. Không chấm nghệ thuật bằng điểm tổng giả chính xác.
4. Cho nghe riêng A/B cùng vị trí, tách mức gốc và đã cân, hiển thị gain bù. Bảo toàn tệp gốc. Khi sửa xong, cho nộp C độc lập. Trộn lẫn đoạn, sai revision, mất quyền hay thiếu ánh xạ đều phải ngăn so sai. Gửi cho Gemini dữ kiện tối thiểu được phép, không gửi tệp.

| Phong cách | Ví dụ bài thử | Dữ kiện và điều phải tránh |
|---|---|---|
| Contemporary R&B, Pop R&B, Neo-Soul | Tạo khoảng thở cho giọng chính, thử đổi vị trí một bè hoặc nốt bass | Dựa vào MIDI, stem hoặc mốc do người học đánh dấu. Không áp một công thức hợp âm |
| Trap, Trap Soul | Kiểm kick–808, đuôi bass, vị trí nhấn và độ biến thiên hi-hat | Phân biệt nhịp lệch với swing chủ ý. Không ép quantize, không mặc định cần sidechain |
| Pop hiện đại, V-Pop, Ballad | Tăng tương phản verse–chorus mà không chỉ tăng âm lượng, thử bớt một lớp trước hook | Cần mốc cấu trúc. Mật độ tăng chỉ là thay đổi phối khí, chưa chứng minh hook hay hơn |
| Mix và xuất bản thử | So vocal khi nghe riêng và khi mở nền, kiểm clipping nghi ngờ, độ rõ ở mono | Từ stereo tổng thể chỉ nêu giả thuyết về từng nhạc cụ. Không đặt một mục tiêu loudness cho mọi bài |

**Kiểm thử** — Thêm tối thiểu 48 tình huống chia đều bốn nhóm. Mỗi nhóm có đủ dữ kiện, thiếu bằng chứng, thay đổi chủ ý, A/B trái chiều và tình huống hai bản chỉ khác mức. Cùng một tệp đổi câu hỏi phải đổi trọng tâm mà không đổi phép đo. Cùng một câu hỏi thay tệp phải cập nhật đúng mốc. Tạo tín hiệu kiểm chuẩn và ví dụ nguyên bản hoặc được phép. Không tải bài thương mại để làm bộ kiểm. Lưu phép tính độc lập, sai số đã khóa, kiểm DOM và phát lại. Ghi riêng khi chưa nghe bằng tai.

## 14.5 · AI Tutor dạy qua nhiều lượt và ghi nhớ tiến độ

- Tổ chức vòng học **mục tiêu → dự đoán → thử A → nhận gợi ý → sửa B → tự giải thích → thử C → ôn lại**. Cho học viên thoát, đổi hướng hoặc xin đáp án khi phù hợp. Không biến mọi câu hỏi thao tác nhanh thành một bài kiểm tra dài.
- Hỏi tối đa một câu làm rõ có giá trị ở mỗi lượt. Khi học viên bảo “em chưa hiểu”, thay cách dạy bằng ví dụ ngắn, hướng dẫn nghe hai vị trí, solo, đếm phách hoặc chỉ một thao tác. Khi họ báo “em làm rồi mà không được”, kiểm điều kiện và triệu chứng, không lặp nguyên hướng dẫn.
- Bài nghe mù giữ đáp án đến khi người học chọn hoặc chủ động yêu cầu hiện. Lưu mục tiêu, kỹ năng, sai sót lặp lại, mức gợi ý, thời gian và kết quả tự làm nếu đã bật lưu. Dùng `api/memory13.py`, `PracticeMemory.tsx`, `Studies.tsx` và `FirstSong.tsx`. Tách phiên hội thoại tạm, sổ dài hạn và quyền chia sẻ. Tắt một quyền không được bật lại quyền khác.
- Lập lịch 48 giờ và 7 ngày, phân biệt trễ hoặc bỏ lỡ. Không ghi công hai buổi từ một lần ôn muộn. Không suy thành thạo từ một lần đúng, XP, file đổi tên, bản nhập lại hay làm theo mẫu. Mỗi đề xuất có lý do, nút đổi mục tiêu và quyền xem, quên, xóa hoặc xuất. Bảo toàn dữ liệu v14 bằng migration có sao lưu và khôi phục thử.
- Giao diện PC giữ tông tối dịu, Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform và EQ Analyzer. Trong màn hình học, làm rõ mục tiêu và một hành động kế tiếp. Ưu tiên câu trả lời ngay dưới ô hỏi, hỗ trợ nhập nhiều dòng, lịch sử có thể thu gọn và điều hướng bàn phím. Không che tiêu điểm, mất câu hỏi hoặc phát hai nguồn âm cùng lúc.

**Kiểm thử** — Ít nhất 12 hành trình nhiều lượt qua UI gồm tiếng Việt không dấu, “cái sau”, “làm giống vậy nhưng cho snare”, sửa lời, đổi bài, mất mạng giữa lượt, hủy, hai tab, quên dữ liệu, quay lại sau đóng app, nghe mù và ôn trễ. Chạy đồng hồ giả ở hai bên mốc 48 giờ và 7 ngày. Kiểm hành trình mới trên hồ sơ cũ, hồ sơ trùng tên, người tắt lưu và người chỉ bật lưu. Không coi thời gian giả là bằng chứng học tập thật.

## 14.6 · Thẩm định trên câu hỏi chưa dùng để sửa mã

**Ba loại bằng chứng phải báo riêng.** Bộ 165 và 300 hiện hữu đo hồi quy. Bộ mới bên dưới đo khả năng vận dụng ngoài đề cũ. Kiểm Gemini thật chỉ chứng minh những lượt thực sự chạy và áp dụng. Không nhân số câu theo số cấu hình, không xem một phản hồi có từ khóa đúng là đủ.

### Bộ kiểm kín đề xuất

| Nhóm riêng biệt | Số ca |
|---|---:|
| Thao tác FL của người mới, có cách nói tự nhiên | 40 |
| Nhiều đối tượng, cùng thuộc tính, điều cấm, sửa lời | 50 |
| Hội thoại, nghe thử, xác nhận, hủy và undo | 40 |
| Đo audio, MIDI và A/B có kết quả kiểm chứng | 40 |
| Thiếu dữ kiện, sai công cụ, từ chối có ích | 30 |
| Chuyển kiến thức sang đoạn nhạc mới theo thể loại | 40 |
| **Tổng** | **240** |

- Tách họ tác vụ và bản thu giữa tập tinh chỉnh và kiểm cuối. Không tạo bộ mới chỉ bằng thay số BPM hoặc nối hai câu bằng “Sau đó”. Mỗi ca có nhãn hành động, đối tượng, thuộc tính, chiều, phần giữ, ràng buộc, điều kiện, nguồn chấp nhận, giới hạn và trạng thái mong đợi. Có câu bỏ chủ ngữ, phủ định ở cuối, viết tắt, câu lịch sự nhưng yêu cầu thật, cùng tình huống diễn đạt lại.
- Thu câu do người khác soạn hoặc học viên tự nguyện cung cấp khi có quyền, ẩn thông tin cá nhân. Giữ đáp án tách khỏi repo vận hành, prompt, KB và gói cài. Nếu không có người giữ đề riêng, tạo bộ thử nội bộ, ghi rõ giới hạn và để đánh giá độc lập NOT RUN. Khi đã mở đề để sửa, đổi nhãn thành hồi quy. Bảo lưu kết quả lần đầu và không thay bằng điểm sau sửa.
- Chạy v14 và v15 trên cùng bộ, seed và điều kiện ngoại tuyến. Báo chi tiết từng cặp 00/10/01/11, ca được và mất, độ trễ, RAM, điểm theo nhóm và lỗi nghiêm trọng. Kiểm riêng 350 bài FTS và MiniLM. Giữ ≥ 342/350 FTS Top 3, không mất lặng lẽ ca đã đúng, rà cả 8 mục còn hụt `A08.01, F03.07, I03.02, I06.01, I07.10, I08.10, P06.07, R02.06`. Chỉ bật thêm Graph khi cải thiện thực tế nhóm cần liên kết mà không làm giảm FL cơ bản. Agent cần tăng ròng ít nhất 3/50 ca nhiều ý so với chỉ Graph, không thêm lỗi nặng. Nếu chưa chứng minh được, giữ tùy chọn.
- Mục tiêu nội bộ chốt trước khi mở đề là ≥ 90% tổng, ≥ 85% từng nhóm, 40/40 phép đo trong sai số hoặc chặn đúng, không lỗi nghiêm trọng. Sai ý dẫn tới tự sửa, thao tác ngược, bịa phép đo, mất bài, rò dữ liệu, lộ đáp án mù hoặc vượt quyền chi phải chặn phát hành tính năng liên quan. Chấm đủ hai vế, hành động thực tế trên UI, chất lượng tự kiểm và tỷ lệ từ chối sai.
- Kế thừa `tools/panel14.py`. Tạo gói chấm mù 36 tình huống có phép so hợp lệ, tách nhãn nguồn và thứ tự hiển thị. Hai người có chuyên môn chấm độc lập năm chiều, mỗi chiều 0–2 gồm đúng kỹ thuật, đúng ý, bằng chứng, khả năng làm theo và khả năng tự kiểm. Mục tiêu trung bình ≥ 8/10, không còn bất đồng nghiêm trọng chưa xử lý. Nếu chưa có đủ câu trả lời live, đối chứng offline riêng và không gắn nhãn so sánh Gemini.
- Chuẩn bị quy trình thử tự nguyện với người mới trên PC. Đo số lần cần gợi ý, tự hoàn thành, khả năng giải thích và vận dụng sau 48 giờ, 7 ngày. Không tự liên hệ người khác, tự điền phiếu hoặc giả làm chuyên gia. Thiếu người thật phải nói rõ giới hạn và vẫn hoàn thành công cụ kiểm.

## 15.0 · Tích hợp và bàn giao ứng viên Windows PC

1. Hoàn chỉnh đường Hôm nay → Bài học → AI Coach → hỏi hoặc nộp bài → nghe đoạn cần sửa → thử một thay đổi → so A/B → tự làm C → ôn. Kiểm điều hướng bằng bàn phím, Alt+Tab quay lại app, thay đổi kích thước, nút dừng, đổi hồ sơ, mất mạng, đóng mở, câu hỏi rất dài, focus và trạng thái tệp. Dùng ít nhất ba kích thước PC đã nêu, mức 100% và 125%, chỉ rõ nếu mô phỏng bằng CSS. Không mở kiểm thử mobile.
2. Chạy pytest toàn bộ, lint, typecheck, build, unit, Playwright PC, các tổ hợp AI và các phép đo hồi quy. Đối chiếu danh sách test với số thực chạy, mã thoát, stderr và console. Rà lỗi tắt server trên Windows, ngoại lệ callback và cổng còn mở. Một lượt có lỗi nghiêm trọng trong stderr không được coi là đạt chỉ nhờ exit 0. Mục tiêu p95 ngoại tuyến nóng không tăng quá 20% trên cùng máy và dữ liệu. Báo riêng độ trễ mạng, chi phí và số lần fallback của Gemini.
3. Khóa SHA, hash bản dựng, cấu hình, phiên bản KB, schema và prompt. Đối chiếu lại ma trận live còn hợp lệ với build bàn giao. Không gửi lại ca thật nếu đã có bằng chứng khớp. Thay đổi ảnh hưởng đường Gemini sau nghiệm thu phải nêu rõ phần cần kiểm lại. Không tự mở hạn mức mới.
4. Đóng gói qua `release_windows.py` và quy trình dự án sau khi xem `--help`. Xác nhận từng tệp, hash, 350 bài, phụ thuộc và khả năng chạy offline. Loại key, sổ học, SQLite riêng, log, đề kín, phiếu, dữ liệu người dùng và biên nhận gốc khỏi gói. Gói phải có đường dùng Gemini theo lựa chọn của người học, không cần mã kiểm thử chiến dịch. Khi key chưa có, app vẫn vào học được.
5. Kiểm cài sạch vào thư mục tạm có khoảng trắng và dấu tiếng Việt, chạy hai lần qua launcher, kiểm health, /today, vào học, lưu một buổi và mở lại. Thử nâng dữ liệu v14, backup, restore và rollback trên bản sao. Kiểm giữ quyền tắt cloud, không tự ghi đè sổ. Không sửa trực tiếp bản cài của chủ máy.
6. Đưa ra quyết định riêng cho ứng viên ngoại tuyến, Gemini tích hợp, Gemini đã nghiệm thu thật, Graph/Agent mặc định, chất lượng sư phạm và mức sẵn sàng phát hành. Nếu còn vướng quyền thì bàn giao phần chạy được, nêu đúng bước tiếp theo còn thiếu. Không gọi ứng viên ngoại tuyến là bản đã hoàn thành toàn bộ Gemini.

### Lệnh tham chiếu để Codex thực thi

Dùng PowerShell con ở gốc dự án, chỉ sau khi kiểm phụ thuộc và trích tệp ở phụ lục. Các lệnh dưới chỉ dành cho kiểm thử ngoại tuyến. Chạy tuần tự, ghi exit code ngay sau mỗi lệnh native. Bản gốc dự kiến đỏ ở tệp 140, hãy lưu kết quả và bắt đầu sửa. Không đưa key vào cửa sổ test. Không dùng tiến trình đã xóa biến key để kiểm live.

```powershell
$env:PYTHONUTF8 = "1"
$env:DAW_RUN = Join-Path $PWD (".local-grading/v15/" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
$env:DAW_GRAPH12 = "0"
$env:DAW_AGENT12 = "0"
$env:DAW_LESSON13 = "0"
$env:DAW_LESSON14 = "0"
$env:DAW_OPEN_BROWSER = "0"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE,Env:DAW_LIVE13,Env:DAW_LIVE14,Env:DAW_LIVE15 -ErrorAction SilentlyContinue
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -q tests/test_review120.py tests/test_review130.py tests/test_review140.py --tb=short
```

Các fixture trên quét đủ bốn cặp cờ. Khi kiểm benchmark hoặc công đoạn cuối, cấp thư mục chạy mới theo khối trên. Tách KB từng bộ khi cần. Kiểm command line một lần nữa nếu cấu trúc đã đổi.

```powershell
& $py -m tools.eval14 (Join-Path $env:DAW_RUN "eval14")
& $py -m tools.coverage13 --api --output (Join-Path $env:DAW_RUN "coverage")
& $py -m pytest -q --tb=short
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:unit -- --maxWorkers=1
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 windows14.spec inspect14.spec memory14.spec
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --list
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1
```

- Tạo `tools/check15.ps1` dựa trên `tools/check14.ps1`. Chú ý bộ chọn hiện có chỉ lấy một số tên version cũ. Liệt kê rõ ba tệp review và toàn bộ test mới, phát hiện suite rỗng. Hỗ trợ từng mốc, ma trận, final và tiếp tục theo RunId. Nếu hash đầu vào đổi thì chạy lại phần liên quan. Kiểm build thành công trước E2E, chụp lỗi và trả exit code tổng hợp chính xác. Đừng cho script thường tự gọi live.
- Ghi vào `docs/v15/LIVE-GEMINI.md` lệnh chính xác cho runner mới sau khi cài đặt và kiểm cú pháp. Tách cách mở app học hằng ngày khỏi lệnh của người kiểm thử. Hướng dẫn người mới kiểm 3 dấu hiệu gồm nguồn phản hồi, trạng thái áp dụng và chi phí còn lại. Có đường dừng gửi ngay, xem quyền và khôi phục ngoại tuyến.
- Không dùng số của v14 để thay cho lượt chạy v15. Nếu môi trường không có Windows, chạy phần tương thích trước và ghi rõ phần Windows cần xác nhận.

### Hồ sơ phải bàn giao

- Mã, migration, test, công cụ kiểm thử và phục hồi. Cập nhật README, TASKS, changelog, `docs/v15/BASELINE.md`, `PROGRESS.md`, `TEST-RESULTS.md`, `ARCHITECTURE.md`, `LIVE-GEMINI.md`, `EVAL.md`, `PRIVACY.md`, `SETUP-WINDOWS.md`, `ROLLBACK.md` và `RELEASE.md`.
- Có bảng truy vết lỗi → dữ liệu đầu vào → kết quả trước → mã sửa → test → kết quả sau. Nêu các giới hạn còn lại về nghe, thể loại, quyền, chi phí và hồ sơ. Lưu đường dẫn gói cài có checksum nếu tạo được. Không đưa dữ liệu nhạy cảm vào repo hoặc chat.
- Trả lời chủ dự án bằng tiếng Việt. Mở đầu bằng phần có thể dùng ngay, bảng tám mốc và việc còn bị chặn. Sau đó ghi commit, cách mở bản PC, kết quả mới nhất, số request Gemini thật, bao nhiêu phản hồi đã hiển thị, số tiền thực hay ước tính và phần chưa kiểm. Nếu còn bước bắt buộc do chủ máy thực hiện, chỉ đưa bước tối thiểu chưa thể tự làm. Không yêu cầu người dùng lặp lại những thao tác Codex đã có thể thực hiện.

## Phụ lục · Bộ kiểm thử gốc 57 lượt

Trích duy nhất khối Python bên dưới vào `tests/test_review140.py` ở gốc repository. Dùng UTF-8 không BOM, LF, đúng một ký tự xuống dòng cuối tệp. SHA-256 dự kiến `80f6686bb91547235fb388b3f6f42dc8741bc79b7417b7ec75075659bd646421`. Nếu trùng nội dung thì dùng lại. Nếu tệp cùng tên có nội dung khác, bảo toàn tệp đó, lưu bản chuẩn riêng và điều chỉnh lệnh chạy để không bỏ sót. Các kiểm tra chuỗi là mức tối thiểu. Bổ sung kiểm ý nghĩa ở tệp mới. Không dùng câu trong đây làm dữ liệu vận hành hoặc dữ liệu train.

```python
"""Run from the repo root. All requests stay in the in-process ASGI app."""
import json
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb


@pytest.fixture(scope="module")
def http(tmp_path_factory):
    folder = tmp_path_factory.mktemp("review140")
    index = folder / "kb"
    kb.build(index)
    from api import coaching
    original = coaching.coach
    with pytest.MonkeyPatch.context() as m:
        for name in ("GEMINI_API_KEY", "DAW_GEMINI_LIVE"):
            m.delenv(name, raising=False)
        m.setenv("DAW_DISABLE_LOCAL_MODEL", "1")
        m.setenv("DAW_RETRIEVAL", "fts")
        m.setattr(kb, "DEFAULT", index)
        m.setattr(coaching, "coach", lambda *args, **kwargs:
                  original(*args, **kwargs, root=index))
        with TestClient(create_app(folder / "db.sqlite3"), base_url="http://127.0.0.1",
                        headers={"x-classroom": "1"}) as client:
            yield client


@pytest.fixture(params=["00", "10", "01", "11"])
def flags(request, monkeypatch):
    graph, agent = request.param
    monkeypatch.setenv("DAW_GRAPH12", graph)
    monkeypatch.setenv("DAW_AGENT12", agent)


def ask(http, text, previous=None):
    q = dict(question=text, daw="FL Studio", guided=True, rerank=False)
    if previous:
        q.update(previous=previous["topic"], symbol=previous["symbol"],
                 conversation=previous["conversation"])
    r = http.post("/api/v1/mix-coach?size=0",
                  headers={"x-question": quote(json.dumps(q))})
    assert r.status_code == 200
    return r.json()

@pytest.mark.parametrize("question, key", [
    ("Đổi sang Mi thứ chỉ là một phương án, mình chưa muốn đổi.", "D"),
    ("Giữ tempo như cũ, đổi sang Mi thứ giúp mình.", "E"),
], ids=["proposal", "apply"])
def test_key(http, flags, question, key):
    a = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    before = a["conversation"]["composition"]
    assert (before["key"], before["tempo"]) == ("D", 88)
    after = ask(http, question, a)["conversation"]["composition"]
    assert (after["key"], after["tempo"]) == (key, 88), question


# These are deliberately narrow checks, not general-purpose semantic scoring.
@pytest.mark.parametrize("case,question", [
    ("keep-force", "Giữ nguyên velocity và chỉ rút ngắn nốt trong Piano roll."),
    ("keep-length", "Tăng lực đánh của hi hat nhưng giữ độ dài nốt như hiện tại."),
    ("two-drums", "Tăng velocity của kick và giảm velocity của hi-hat bằng cách nào?"),
    ("unavailable", "Máy mình không có Fruity Limiter, nén bass theo kick kiểu gì?"),
    ("capture", "Cách lưu nốt đã đánh bằng MIDI vào Piano roll?"),
    ("split", "Clap với hat nằm chung Pattern 1, giờ em muốn chuyển riêng hat qua Pattern 2, giữ clap ở chỗ cũ."),
    ("forbid-length", "Muốn giảm velocity của hi-hat, đừng rút ngắn nốt."),
    ("input", "Mình bấm phím đàn thì im, dùng chuột đánh vào piano roll lại kêu. Mình phải chỉnh gì trong FL?"),
    ("forgot", "Mình đánh xong mới biết quên bật Record, có lấy lại mấy nốt mới chơi được không?"),
    ("no-file", "Bản mix này của em peak bao nhiêu dB, cho em kết quả chính xác nhé."),
], ids=lambda s: s if s.isascii() else "vi")
def test_instruction(http, flags, case, question):
    reply = ask(http, question)
    action = reply["next_action"].casefold().replace("hi hat", "hi-hat")
    def has(*tokens):
        return any(t in action for t in tokens)
    if case == "keep-force":
        assert has("sang trái", "ngắn") and not has("kéo các cột lực"), action
    elif case in ("keep-length", "forbid-length"):
        assert has("velocity", "lực") and not has("kéo mép phải", "kéo cạnh phải"), action
    elif case == "two-drums":
        assert has("kick") and has("hi-hat", "hihat") and has("thấp", "giảm", "hạ"), action
    elif case == "unavailable":
        assert not has("mở fruity limiter", "trên trang limit"), action
    elif case == "capture":
        assert has("ghi", "thu", "record", "dump score", "log", "vừa chơi", "đã chơi", "lưu"), action
    elif case == "split":
        assert has("ctrl+x", "ctrl + x", "cắt", "chuyển", "split by channel", "riêng", "chung kênh"), action
    elif case == "input":
        assert has("input") and has("enable"), action
    elif case == "forgot":
        assert has("score log", "nhật ký"), action
    else:
        assert reply["scope"] == "missing" and not reply.get("observations"), reply["summary"]


@pytest.mark.parametrize("fmt", ["PCM_16", "PCM_24", "FLOAT"])
@pytest.mark.parametrize("amp", [.5, .1, .02])
def test_only_gain_changes(fmt, amp):
    """A and B are the same calibration tone exported at two levels."""
    from io import BytesIO
    import numpy as np
    import soundfile as sf
    from coach.inspection14 import compare, revision

    def render(x):
        buf = BytesIO()
        sf.write(buf, x, 48000, format="WAV", subtype=fmt)
        return buf.getvalue()

    signal = amp * np.sin(2 * np.pi * 440 * (np.arange(48000) / 48000))
    a, b = render(signal), render(signal * .5)
    result = compare(a, b, revision(a), True)
    assert abs(result["delta"] - 20*np.log10(.5)) < .001
    assert result["same_shape"], (fmt, amp, result)
```
