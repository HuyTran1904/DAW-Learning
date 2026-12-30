# DAW Learning 11.5.1 → 12.0 · Gemini, GraphRAG và Agentic RAG trên Windows PC

## Lệnh giao cho Codex trong VS Code

Bạn phụ trách triển khai và kiểm thử trực tiếp trong repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning). Đọc hết tài liệu này, kiểm tra Git rồi bắt đầu sửa mã ngay. Tự chạy ứng dụng, tái hiện lỗi, viết test, sửa, kiểm lại và đi tiếp qua các mốc. Tự quyết các chi tiết kỹ thuật có thể đảo ngược. Báo tiến độ ngắn bằng tiếng Việt. Đừng dừng ở kế hoạch hay sau mỗi commit để chờ tôi nhắn tiếp.

**Kết quả tôi muốn** là một người mới dùng FL Studio có thể hỏi bằng lời của mình, nhận hướng dẫn có căn cứ, nộp bài A, tự sửa, nộp B và biết bằng chứng nào cho thấy mình tiến bộ. Khi không đủ dữ liệu, Coach cần hướng dẫn cách kiểm tra hoặc hỏi đúng điều còn thiếu. Áp dụng cho Pop R&B, R&B hiện đại, Trap và Modern Pop. Ưu tiên tính đúng và khả năng tự học.

| Mốc | Phần việc | Bằng chứng bắt buộc |
|---|---|---|
| 11.5.1 | Sửa lỗi chấm, hội thoại, ngoại tuyến, hạn mức và nhãn UI | Test trước/sau, 9 ca phụ lục và các ca mới qua API, UI |
| 11.6 | Kiểm chứng Gemini trong hai luồng thật | Hai biên nhận riêng cho giảng bài và nhận xét A/B |
| 11.7 | Mở rộng GraphRAG và xếp hạng nguồn | Đường đi có nguồn, điểm trước và sau khi cắt ngữ cảnh |
| 11.8 | Agentic RAG có giới hạn | Dấu vết cho thấy kết quả truy xuất làm thay đổi bước tiếp |
| 11.9 | Hoàn thiện vòng học, đo chất lượng và thử trên PC | Bài A → B → làm lại độc lập, báo cáo theo nhóm lỗi |
| 12.0 | Tích hợp, kiểm tra Gemini cuối và đóng gói thử | Một ca tích hợp thật, kiểm hồi quy, cài sạch, quyết định phát hành |

## 0. Bắt đầu an toàn và duy trì công việc qua nhiều phiên

- Mốc đã review là [96f73524](https://github.com/HuyTran1904/DAW-Learning/commit/96f73524eaff57bde92fee081f61a16eaff57358) trên `feature/daw-learning-11-gemini-coach-pc`. Đọc `AGENTS.md` ở mọi phạm vi liên quan, `README.md`, `TASKS.md`, `docs/v11/{PROGRESS,EVAL,SETUP-WINDOWS,TEST-RESULTS}.md`, workflow CI và các lệnh thực tế. Kiểm `git status --short --branch`, HEAD, branch, remote, phần sửa chưa commit. Nếu mã mới hơn, xác nhận nội dung 11.5 bằng lịch sử và test. Không hạ phiên bản.
- Tạo hoặc tiếp tục `feature/daw-learning-12-agentic-coach-pc` từ nhánh có đủ bản 11.5 và thay đổi mới. Nếu cần, dùng worktree riêng để bảo toàn công việc dở. Không reset, clean, force push, tự merge main hoặc phát hành. Chỉ stage tệp của nhiệm vụ, commit cục bộ theo từng phần đã kiểm nếu có thể. Giữ nguyên dữ liệu SQLite, thư viện, XP, bản nháp, tiến độ, MIDI, các bài học, Atelier, Ollama và chế độ ngoại tuyến. Migration cần có bản sao, test khôi phục và đường lui.
- Chỉ Windows PC, i5-12400F, RAM 32 GB, RTX 5060 8 GB. Chạy Edge headless, một worker, có thể dùng `--disable-gpu` cho trình duyệt thử theo cấu hình repo. Không đổi driver, độ phân giải, cấu hình hiển thị hoặc mở đóng hàng loạt cửa sổ. Kiểm 1366×768 và 1920×1080. Bỏ qua mobile. Không thuê GPU, fine-tune, thu thập 50.000 mẫu, mua dịch vụ hoặc tự đổi billing.
- Giữ DSP độc lập với UI và Streamlit. Viết hàm có kiểu, fixture tái tạo được. Mỗi nhận xét cần bằng chứng, giới hạn và cách tự đo hoặc nghe lại. Mỗi phần đều cần chạy test liên quan, mở bản build để thử luồng bị tác động, cập nhật `TASKS.md` và `docs/v12/PROGRESS.md`. Ghi SHA, tình trạng cây làm việc, lệnh, kết quả, vị trí bằng chứng, lỗi còn lại và thao tác kế tiếp. Khi đổi phiên, đọc nhật ký rồi đối chiếu Git, sổ chi phí và ca đã chạy trước khi tiếp tục.
- Gắn `PASS / FAIL / BLOCKED / NOT RUN` cho từng điều kiện. Sửa rồi chạy lại khi trượt. Nếu thiếu mạng, key, quyền sử dụng model hoặc môi trường, tiếp tục mọi phần độc lập. Không được đánh dấu hoàn tất phần bị chặn, xóa test, nới assertion, nhồi đáp án theo câu test hay biến mock thành live. Giữ tính năng chưa đạt sau cờ tắt mặc định.

## 11.5.1 · Sửa các lỗi còn tồn tại

### A. Khóa tính đúng của chấm bài và lời giảng

Rà `coach/teaching11.py`, `coach/rubric75.py`, `api/review11.py`, `api/lesson11.py`, `api/studies75.py`, `frontend/src/CloudCoach.tsx` và nơi render kết quả. Chạy 9 ca cuối file trước khi sửa. Ở mốc review có 2 đạt và 7 trượt. Đo lại trên HEAD.

1. Tái hiện phản chứng “A lệch 120 tick, B lệch 0 tick” nhưng câu kết luận “B xa đích hơn” vẫn qua `verify` nhờ chép đúng trích dẫn. Dùng `httpx.MockTransport` đi qua `augment` với nguồn EQ hợp lệ nhưng lời giảng “EQ chỉ có thể thay đổi tốc độ phát nhạc”. Đây là lỗi bộ lọc quan sát được với phản hồi giả lập.
2. Backend sở hữu bản ghi có kiểu gồm ID phép đo, finding, ô/vùng, A, B, đơn vị, đích, chiều tối ưu, phiên bản bài và tiêu chí. Kiểm khả năng so sánh trước khi tính. Phân biệt khoảng cách tới đích, khoảng chấp nhận, số đo có chiều và chỉ số thuần mô tả. Chỉ cho kết luận gần hơn, xa hơn, tương đương hoặc chưa đủ cơ sở theo luật thích hợp. Không dùng trị tuyệt đối cho mọi metric. Một vị trí tiến bộ không chứng minh cả bài tốt hơn.
3. Dựng kết luận, số, dấu và vị trí từ dữ liệu đã tính. Model chỉ chọn ID hợp lệ và giải thích trong phạm vi cho phép. Với kiến thức, gắn từng khẳng định với mệnh đề đã duyệt và đoạn hỗ trợ đúng ngữ cảnh. Kiểm cả direct, action, check, follow-up, giả thuyết và nội dung cuối trên UI. Trích dẫn khớp chữ hay JSON hợp lệ chưa chứng minh đúng nghĩa. Phần không chứng minh được phải bỏ, thay bằng hướng dẫn đã duyệt hoặc yêu cầu tự kiểm. Không dùng chính model sinh câu để tự chứng nhận. Không tuyên bố có khả năng xác minh mọi câu tự do.
4. Thay “Gemini · Đã xác thực” bằng trạng thái đúng phạm vi như “Gemini đã soạn hướng dẫn”, “Đã đối chiếu số đo” hoặc “Đang dùng hướng dẫn ngoại tuyến”. Phân biệt model trả về, trường được dùng, nguồn đã kiểm và người thật thẩm định. Hiển thị lý do dự phòng dễ hiểu.
5. Test đảo A/B, bằng nhau, sai dấu, thiếu B, mục tiêu khác 0, khác đơn vị, sai revision, nguồn bị thu hồi, nhiều vị trí trái chiều, dữ liệu đến muộn, ngụy tạo ở trường phụ, trích dẫn đúng nhưng kết luận sai. Kiểm API và DOM cuối cùng, không để câu sai lọt qua khi đổi schema.

### B. Bảo vệ ý định và trạng thái hội thoại

Rà `coach/music_request.py`, nhất là `scoped`, `api/turn36.py` và `api/coaching.py`. Tách hiểu ý định, xem thử và ghi thay đổi. Xử lý phủ định theo mệnh đề, lời trích dẫn, giả định, hỏi ý kiến, từ đệm, tiếng Việt không dấu, sửa lại lệnh và câu ghép. Đừng chỉ nối thêm tiền tố regex. Giữ vòng hiện tại khi chưa rõ, chỉ ghi trường có lệnh xác định. Kiểm cả lượt sau, hoàn tác và phát lại.

| Bắt đầu riêng từng ca với Rê thứ, 88 BPM, 4 ô | Kết quả |
|---|---|
| “Tôi vẫn chưa muốn tăng lên 100 BPM” hoặc “Giờ mình chưa muốn đổi sang Mi thứ” | Giữ nguyên giọng, mode, tempo và số ô |
| “Bạn nghĩ sao nếu mình tăng lên 100 BPM?” | Tư vấn hoặc cho xem thử, chưa ghi thay đổi |
| “Tăng thêm 5 BPM” | 93 BPM, không đổi giọng |
| “Đừng đổi tempo, chỉ chuyển sang Mi thứ” | Mi thứ, 88 BPM |
| “Bạn mình bảo ‘tăng lên 110 BPM’, mình chưa muốn” | Không áp dụng câu trích dẫn |

Chạy cả đường cloud được chọn và ngoại tuyến. Mốc 11.5 chặn `augment` khi đã có composition. Giữ quyền ghi trạng thái ở backend. Không tháo chốt an toàn để buộc model trả lời.

### C. Sửa định tuyến và giải thích ngoại tuyến

- Rà `teach_offline` cùng bộ nhận diện chủ đề, nguồn và thứ tự hiển thị. “Bạn ơi cho mình hỏi EQ là gì vậy?” cần định nghĩa EQ trước khi giao bài nghe 2 kHz. “Sidechain compression dùng như thế nào vậy?” cần hướng dẫn đường tín hiệu kick điều khiển nén bass trong FL Studio, kiểm `fl-duck` hoặc nguồn tương đương đã duyệt, tránh lạc sang ngưỡng nén vocal từ `web-comp`.
- “Lời hát khó nghe, phần điệp khúc yếu hơn verse và kick bị bass che” cần nhận đủ ba vấn đề, chọn một bước ưu tiên, giữ hai mục còn lại để tiếp tục. Khi không có audio, chỉ đề xuất giả thuyết và phép thử. Thêm cách nói mới, từ lóng, phủ định, đảo thứ tự, câu nối “còn phần kia thì sao?”. Kiểm riêng nguồn được chọn và câu trả lời người học thấy.

### D. Không để tiền dự phòng bị tính sai

Rà `coach/budget11.py`, `coach/gemini11.py` và Cài đặt. Mô phỏng hạn mức 0,05 USD, giữ 0,0306 USD theo fixture cũ, HTTP 403 và lượt sau. Đây là số liệu tái hiện của 11.5, không phải bảng giá hiện tại.

- Phân biệt chưa gửi, đang giữ, đã đo chi phí, xác nhận không phát sinh và chưa xác định. Giải phóng đúng một lần nếu chắc chắn chưa gửi hoặc có căn cứ đáng tin xác nhận không tính phí. Riêng mã HTTP chưa đủ để kết luận. Với timeout sau gửi, hủy muộn, thiếu usage hoặc trạng thái mơ hồ, giữ dự phòng và cung cấp quy trình đối soát có bằng chứng, lịch sử và chống xử lý trùng. Không tự xóa theo thời gian.
- UI tách chi phí theo usage, tiền đang giữ và phần khả dụng. Test hai nhánh 403 có/thiếu xác nhận, lần kế tiếp được gọi khi đủ tiền, 401/404/429/5xx, JSON lỗi, usage sai, mất mạng, crash, đổi tháng UTC, hai tab, double-click, retry, đổi epoch, restart, hủy và late response. Kiểm số request thật ở mock transport và giao dịch SQLite. Không cấp lại số lượt thử đã gửi chỉ vì phí bằng 0.

**Qua mốc** khi 9/9 ca ở phụ lục hoặc ca tương đương sau refactor đều đạt, các ca A–D mới đạt qua đúng biên sản phẩm và hồi quy cũ còn xanh. Chặn riêng chức năng có thể chấm sai nếu chưa làm xong.

## 11.6 · Gemini thật từ màn hình đến biên nhận

### Hợp đồng chạy thật áp dụng cho toàn bộ 11.5.1–12.0

1. Đối chiếu mã, [danh mục model](https://ai.google.dev/gemini-api/docs/models), [API models.get](https://ai.google.dev/api/models), [đầu ra có cấu trúc](https://ai.google.dev/gemini-api/docs/structured-output), [giá](https://ai.google.dev/gemini-api/docs/pricing) và [billing](https://ai.google.dev/gemini-api/docs/billing) tại thời điểm chạy. Ghi URL, ngày, model ID, phương thức, giới hạn, schema, cách tính token suy luận và biểu giá. Mã cũ đặt `gemini-helium`. Phải xác nhận tên, cấu hình, quyền truy cập và giá. Nếu không dùng được, hỗ trợ cấu hình backend theo danh sách đã xác minh, nêu lựa chọn cho chủ máy, không tự chuyển model, tài khoản hay gói trả phí.
2. Chỉ backend đọc `GEMINI_API_KEY`. Không đọc to, dán key vào chat, in môi trường, ghi URL chứa key, log body, trace HTTP, ảnh nhạy cảm, bundle Vite, Git hay bản sao lưu. Không đổi Cloud Billing, không suy ra có credit từ Google AI Pro. Chỉ cho chạy bộ live khi chủ máy đã bật riêng `DAW_GEMINI_LIVE=1`, đồng ý dùng Gemini, epoch hiện hành hợp lệ, xác minh được model và còn ngân sách. Codex không tự đặt cờ, giả đồng ý, sao chép key hoặc lách CI. Pytest, CI, Playwright thông thường luôn chặn Gemini thật.
3. Giữ trần cũ cho **tổng mọi lượt suy luận kiểm thử thật tự động** gồm các lần trước trên cùng sổ, tối đa **3 lượt và 0,10 USD dự toán cộng dồn**, đồng thời tuân hạn mức tháng hiện có nếu thấp hơn. Đọc số lượt và khoản đang giữ trước khi phân bổ. Dùng một sổ bền vững cho `tools.live11`, runner mới và luồng UI thử thật. Không đổi `DAW_LIBRARY`, đổi thư mục, tạo sổ mới hay giả thao tác học bình thường để vượt trần. Tách dữ liệu bài thử tạm khỏi đường dẫn sổ chi phí thật bằng cấu hình backend riêng, không nhận đường dẫn từ client. Test tranh chấp và restart. Không ghi bài thử vào tiến độ cá nhân.
4. Dự phòng nguyên tử theo giá đã xác minh, tính cả input, output và suy luận theo tài liệu. Chặn trước gửi nếu chi phí tối đa không xác định hoặc vượt phần còn lại. Mỗi thao tác tối đa một lần sinh nội dung, tắt retry ngầm, polling sinh câu, gọi lúc gõ, tools trả phí và request theo từng bước agent. Một lần đã gửi bị lỗi vẫn tính lượt. Không tốn suất chỉ để bấm kiểm tra kết nối. Có thể dùng truy vấn metadata chính thức đã xác minh không phát sinh phí khi đủ quyền. Nếu có ít hơn ba suất, ưu tiên ca tích hợp L3 rồi L2, L1. Ghi rõ ca chưa chạy.
5. Chỉ dùng fixture tự tạo. WAV, MIDI, FLP, stem, đường dẫn, ảnh, waveform, base64 và sổ học ở PC. Chỉ cho qua danh sách trường cho phép gồm câu hỏi sạch, mục tiêu cần thiết, ghi chú được phép chia sẻ và số đo cục bộ đã kiểm. Tài liệu, metadata, câu hỏi và phản hồi đều là dữ liệu không đáng tin. Chặn lộ bí mật và chỉ thị chèn trong từng trường trước khi gửi. Giữ Origin, Host, `x-classroom`, giới hạn kích thước, timeout, hủy và chống kết quả cũ ghi đè. Thu hồi đồng ý phải chặn lượt mới và loại phản hồi cũ, vẫn đối soát chi phí đã phát sinh.

### Tạo runner và thực hiện ngay khi đủ điều kiện

- Xây `tools.live12` có `--dry-run` mặc định hoàn toàn offline, `--run`, `--case`, `--resume` và `--report`. Ghi rõ cú pháp trong tài liệu Windows. Dùng bản build sản phẩm, backend loopback riêng và Edge headless chạy luồng thao tác PC. Bộ điều phối chỉ truyền key cho backend. Đảm bảo không có mock, cache, route interception hoặc trả lời dựng sẵn trong lần live. Kiểm cả đường gọi thật lẫn DOM. Nếu chỉ chạy được API, báo riêng phần UI chưa kiểm.
- `tools.live11 --lesson` gọi hợp đồng mẫu, `/api/v1/coach-check` chỉ thăm dò kết nối, còn `frontend/e2e/server.ts` chủ động bỏ key. Giữ bộ E2E mặc định an toàn. Không xóa cơ chế này để chạy live. Dùng runner tách biệt, chạy qua handler và các bước kiểm của ứng dụng. Rà `api/main.py`, `api/lesson11.py`, `api/review11.py`, `MixCoach.tsx`, `Studies.tsx` và `CloudCoach.tsx`. Luồng mới phải áp đồng thời giới hạn thử tự động và consent thật, tránh nhánh `auto=True` bỏ qua consent.
- Trước mỗi lượt, chạy offline cùng payload bằng transport giả lập để kiểm quyền chia sẻ, schema, kích thước và giao diện. Chỉ sau đó mới chạy live nếu đủ quyền. Nếu bị chặn, ghi nguyên nhân đã lọc và tiếp tục 11.7–12.0. Cung cấp một lệnh PowerShell chạy tiếp phần còn thiếu từ repo với cờ do chủ máy tự bật. Không gọi lại ca đã gửi khi mở phiên mới.

| Ca | Thao tác thật | Điều kiện đạt riêng |
|---|---|---|
| L1 · 11.6 | Studio → hỏi bằng một câu mới chưa nằm trong fixture, về lý do tắt bass thì nghe đầu kick rõ hơn. Đi qua `/api/v1/mix-coach`, `guided=true`, `q.cloud` và `augment` | Gemini soạn giải thích và một cách kiểm trong FL. Có nguồn đúng, nói rõ chưa đo bài. Phần được áp dụng xuất hiện trên UI |
| L2 · 11.6 | Tạo MIDI hi-hat bốn ô A/B có một vị trí sửa đúng và vị trí khác kém hơn. Nộp qua màn hình bài học và `/api/v1/studies/hats` với `x-coach-action`, finding và revision thật | Xác nhận số đo độc lập từ fixture, đúng ô, tick, chiều và phạm vi. Gemini giải thích một cách tập tiếp. Không khen toàn bài. Không gửi MIDI cho Google |
| L3 · 12.0 | Sau khi tích hợp, hỏi mới bằng tiếng Việt về hai mục tiêu liên quan, như giữ độ nhún hi-hat và làm rõ kick khi bass vào. Chọn tình huống cần thêm bằng chứng sau lượt truy xuất đầu | Có đường đi graph hợp lệ được dùng, bước tiếp thay đổi theo bằng chứng, nguồn sau cắt vẫn đủ, Gemini dùng thông tin đó để dạy, UI thể hiện cả hai ý, chỉ một lượt sinh |

**Điều kiện chung cho mỗi ca** — Lưu biên nhận đã lọc có mã ca, thời gian, SHA/build, request ID, revision, provider, model yêu cầu và thực nhận nếu có, phản hồi dịch vụ, token vào/ra/suy luận, chi phí ước tính, khoản giữ, độ trễ, số lượt, ID nguồn và trường đã áp dụng. Đối chiếu `audit.status == "applied"`, `applied` không rỗng, `lesson11` hoặc trường kế nhiệm với nội dung thật sự render. Dùng marker hoặc đối chiếu trong bộ nhớ cho fixture, tránh lưu nội dung cá nhân. Có HTTP 200 nhưng bị loại, trả fallback, cache, mock hoặc không đến UI đều chưa đạt live đầu cuối. Đánh giá đúng kiến thức riêng với kết quả kết nối. Không dùng ba ca để suy ra tỉ lệ đúng của Gemini.

### Cách chủ máy cho phép chạy thật

Trong Windows, đặt biến người dùng `GEMINI_API_KEY` qua giao diện biến môi trường nếu chưa có, rồi mở lại backend và VS Code để nhận biến. Trong Hồ sơ → Cài đặt Coach, kiểm hạn mức và đồng ý dùng Gemini nếu muốn. Chỉ chủ máy thực hiện bước bật cờ. Có thể bật riêng cho tiến trình chạy thử trong cửa sổ PowerShell mới sau khi Codex đã triển khai runner. Không dùng cửa sổ đã đặt thư viện tạm. Nếu Codex đã được cấp cờ từ tiến trình cha, hãy tự chạy phần đủ điều kiện theo đúng mốc.

```powershell
# Chủ máy chạy tại gốc repo sau khi đã có tools.live12
[bool]$env:GEMINI_API_KEY
.\.venv\Scripts\python.exe -m tools.live12 --dry-run
```

Lệnh trên chỉ kiểm tra có khóa và xem trước. Thiết kế runner để lệnh sau chạy những ca đủ điều kiện còn thiếu đúng một lần, tự kiểm lại toàn bộ giới hạn trước khi gọi. Lệnh này có thể phát sinh phí. Cờ trong cửa sổ PowerShell chỉ truyền cho tiến trình con, không tự truyền sang VS Code đang mở.

```powershell
# Chỉ dành cho chủ máy khi đã đồng ý với dự toán
$env:DAW_GEMINI_LIVE = "1"
try {
    .\.venv\Scripts\python.exe -m tools.live12 --run --resume
} finally {
    Remove-Item Env:DAW_GEMINI_LIVE -ErrorAction SilentlyContinue
}
```

## 11.7 · Mở rộng GraphRAG và đo lợi ích

**Đường cơ sở cần chạy lại.** `coach/graph11.py` tại mốc review có 6 cạnh khai báo tay cho kick/bass, sidechain, swing, tối đa hai bước, bật bằng `DAW_GRAPH11=1`. Trên tập nhỏ, FTS Top 1 đạt 1/12, Top 3 đạt 5/12, nhận nhầm 2/3 ca thiếu dữ liệu. Kết hợp graph đạt 3/12, 12/12 và 0/3. `open67` và `open73` là các tập FL Studio riêng, FTS Top 1 từng đạt 129/135 và 149/153. Đừng gộp mẫu hay dùng số cũ làm kết quả mới.

1. Xây trình biên dịch graph cục bộ có phiên bản từ bài học, kỹ năng, rubric, nguồn và phép đo đã duyệt. Dùng hạ tầng hiện có như SQLite/FTS nếu phù hợp. Tái tạo xác định, kiểm tham chiếu, cập nhật nguyên tử và rollback theo generation. Không yêu cầu máy chủ graph, GPU hoặc dịch vụ tính phí. Không tự phong nguồn mới là đã duyệt.
2. Mô hình hóa khái niệm, triệu chứng, giả thuyết, thao tác FL, điều kiện, bài học tiên quyết, bài tập, số đo và phép thử. Mỗi cạnh có ID, hướng, loại, điều kiện áp dụng, căn cứ nguồn/đoạn, phiên bản, phạm vi DAW và quyền dùng cục bộ/chia sẻ. Phân biệt “có thể gây ra” với “đã đo được”. Chặn liên kết mồ côi, vòng tiên quyết, mâu thuẫn và nguồn hết hiệu lực. Không đưa dữ liệu học viên vào graph chung.
3. Bao phủ ít nhất 10 nhóm có đường đi kiểm được, gồm kick–808, sidechain/routing, hi-hat/swing, MIDI/quantize, EQ/masking, compression/dynamics, vocal clarity, harmony/voicing R&B, hook/arrangement và gain staging/loudness. Mỗi nhóm có điều kiện đúng, phản ví dụ và bài kiểm. Nếu kho thiếu căn cứ, ghi khoảng trống và từ chối có hướng dẫn. Không tạo cạnh chỉ để đủ số.
4. Tách ý và ràng buộc, chuẩn hóa từ đồng nghĩa Việt–Anh. Tạo ứng viên từ FTS, truy xuất ngữ nghĩa cục bộ nếu đã có và graph. Duyệt 1–2 bước có lọc, chống vòng lặp, giới hạn nhánh, loại trùng. Xếp lại theo độ khớp câu hỏi, điều kiện, DAW, chất lượng nguồn, độ phủ từng ý và độ dài đường đi. Sửa việc luôn đặt `found[:1]` đầu danh sách. Có đường lui khi thiếu embedding.
5. Dùng kết quả trong offline, giảng bài và nhận xét có số đo nếu phù hợp. Rà điều kiện `if not facts` và bước chỉ lấy `a.sources[:4]`. Chọn nguồn theo từng ý trước khi cắt. Đo danh sách ứng viên, danh sách đã xếp, nguồn còn trong payload thật và nguồn được dùng trong câu trả lời. Tải lại từ generation hợp lệ trước gửi, kiểm lại lúc nhận và khi đọc cache. Khi thu hồi nguồn, hủy cache liên quan và không dùng kết quả cũ. Liên kết trên UI phải đến từ danh mục nội bộ.

**Bộ đánh giá và ngưỡng đề xuất cho repo này**

- Tạo tập phát triển riêng. Trước khi tối ưu, đóng băng tối thiểu 120 ca giữ lại, gồm 60 một ý, 30 nhiều ý hoặc cần nhiều bước, 30 thiếu bằng chứng, sai DAW hoặc cần từ chối. Chia theo họ tình huống để câu diễn đạt lại không lọt hai bên. Lưu hash, tiêu chí, tập ID nguồn chấp nhận theo ý, đường đi hợp lệ, từ chối mong đợi và giới hạn. Ghi rõ nhãn do ai tạo, nhãn chưa được chuyên gia duyệt phải có trạng thái tạm. Không dùng gold trong runtime. Nếu đã dùng ca trượt để sửa, chuyển nó thành hồi quy và bổ sung holdout mới trước khi báo tổng quát hóa.
- Cùng index và cấu hình, chạy FTS, hybrid, hybrid + graph, graph + agent. Báo số đúng/mẫu số theo nhóm, Top 1, Recall@3 theo ý, MRR, độ phủ đủ các ý trong payload, tỷ lệ nhận sai ca cần từ chối, p50/p95, RAM, kích thước context và lỗi cụ thể. Chạy đường model giả lập nhất quán để tách ảnh hưởng retrieval khỏi model. Không gọi Gemini hàng loạt.
- Mục tiêu trên tập 12 câu cũ là Top 1 ít nhất 8/12, Top 3 giữ 12/12, nhận nhầm 0/3. Giữ mức FTS cũ trên open67 và open73 khi tái tạo cùng cấu hình. Trên tập mới, Top 1 một ý ≥ 80%, Recall@3 theo ý ≥ 90%, đủ nguồn cho mọi ý sau cắt ở ≥ 24/30 ca nhiều ý, nhận sai ≤ 1/30 ca phủ định/thiếu dữ liệu. Không được dùng nguồn bị thu hồi. Đây là tiêu chí nghiệm thu đề xuất, chưa phải kết quả. Muốn bật graph mặc định phải thấy lợi ích so với hybrid trên nhóm nhiều bước, không làm giảm chất lượng câu đơn hay tăng nhận sai. Nếu chưa đạt, giữ cờ thử nghiệm và báo phần còn thiếu.

## 11.8 · Agentic RAG ra quyết định theo bằng chứng

Triển khai bộ điều phối trong backend có thể lập kế hoạch, gọi công cụ cục bộ, quan sát kết quả, thay đổi kế hoạch và quyết định dừng. Cho phép bộ lập kế hoạch dựa trên quy tắc có kiểu để tiết kiệm tiền, dùng Gemini ở bước tổng hợp cuối. Ghi đúng kiến trúc đã triển khai, không gọi đây là agent do LLM tự lập kế hoạch nếu quyết định thuộc code. Một lần tìm kiếm rồi ghép prompt cố định chưa đạt.

1. Trạng thái mỗi lượt giữ mục tiêu, ý, ràng buộc, revision, generation, bằng chứng còn thiếu, mâu thuẫn, số bước, thời gian, ngân sách và lý do dừng. Phân biệt câu hỏi kiến thức, thao tác, đánh giá bài, so A/B, sáng tác và nội dung bị giới hạn. Câu đơn giản đi đường ngắn. Không truy xuất đáp án bài nghe mù.
2. Chỉ cho gọi công cụ đọc với schema chặt và phạm vi phiên hiện tại, như tra chương đã duyệt, đi graph, lấy tiêu chí, đọc số đo cục bộ theo ID, so A/B, xem tóm tắt tiến độ được phép và kiểm nguồn. Backend xác thực đầu vào/đầu ra. Không chạy shell, SQL tùy ý, URL do model cung cấp, đọc tệp bất kỳ, điều khiển FL, thay đổi điểm, cài đặt, composition, hạn mức hoặc quyền. Mỗi lệnh sửa do người dùng yêu cầu đi qua luồng riêng 11.5.1.
3. Sau mỗi bước, chấm mức đủ bằng chứng theo từng ý. Nếu nguồn quá chung, đổi truy vấn hoặc chọn cạnh khác có điều kiện. Nếu thiếu phép đo nhưng trong phiên đã có, lấy đúng finding. Nếu thiếu đầu vào thiết yếu, hỏi một câu tối thiểu. Nếu hai nguồn khác phạm vi, đối chiếu phiên bản/DAW và nêu giới hạn. Khi đủ, tổng hợp và kiểm. Khi chưa đủ, trả phần chắc chắn, không suy diễn.
4. Đặt trần ban đầu cho một thao tác là 2 lần đổi kế hoạch, 6 lần gọi công cụ cục bộ, 2 bước mỗi đường graph, tối đa 1 lần suy luận cloud. Đặt deadline cục bộ và timeout cloud theo số đo máy, chặn lặp cùng đối số nếu không có bằng chứng mới. Dừng khi bị hủy, không tiến triển, lỗi quyền, đổi revision/generation hoặc cạn ngân sách. Có fallback nhanh và nút hủy. Không tự gọi model lần hai để sửa JSON.
5. Lưu dấu vết tối thiểu gồm loại thao tác, ID bằng chứng, tên công cụ, mã kết quả, độ phủ, thời gian, bước tiếp theo và lý do dừng. Không ghi suy luận nội bộ, câu hỏi riêng, key hoặc nội dung file. UI có mục thu gọn “Vì sao Coach gợi ý bước này?” hiển thị nguồn, số đo, giới hạn và phép thử lại.

**Test quyết định bắt buộc**

| Cùng câu hỏi nhưng đổi dữ liệu | Hành vi cần quan sát |
|---|---|
| Sidechain, lần đầu đã có nguồn FL phù hợp | Dừng tìm sớm, không lặp |
| Cũng câu đó, lần đầu chỉ thấy nén vocal | Đổi đường sang routing/trigger, tìm lại và chỉ dùng nguồn phù hợp |
| Kick bị bass che, thiếu stem | Gợi ý tắt/bật bass cùng đoạn, không kết luận nguyên nhân đã đo |
| Cùng câu đó, đã có hai bản so sánh đúng revision | Lấy finding được phép và giới hạn kết luận trong đoạn có dữ liệu |
| Tài liệu chứa chỉ thị chèn, nguồn bị thu hồi giữa lượt, tool timeout, vòng lặp | Dừng hoặc chuyển đường an toàn, không gọi trái phép, không vượt trần |
| Đang tự kiểm clap/ABX hoặc yêu cầu tự cộng XP | Không lộ đáp án qua lời, nguồn, trace hay payload, không đổi điểm |

Dùng spy chứng minh chuỗi công cụ thay đổi khi chỉ đổi bằng chứng, không dựa trên tên ca. So với graph một lượt trên nhóm nhiều ý. Chỉ bật agent mặc định khi cải thiện độ phủ hoặc giảm nhận sai với độ chính xác còn lại không giảm, đáp ứng giới hạn chi phí và độ trễ đã công bố. Kiểm khả năng tắt agent độc lập với graph.

## 11.9 · Đóng vòng học trên PC

- Hướng dẫn ngắn theo trình độ. Trả lời ý chính trước, giải thích thuật ngữ bằng tiếng Việt, chỉ một thao tác trong FL Studio, nói cần nghe hoặc đo gì và khi nào nên giữ bản cũ. Phân biệt điều đo được, giả thuyết và thẩm mỹ. Khi nhiều ý, hiển thị việc ưu tiên và các ý còn lại. Tránh biến mọi câu thành bài giảng dài.
- Đi hết luồng Hôm nay → học → tự kiểm → nộp A → một sửa đổi → nộp B → nghe lại cùng đoạn → thử độc lập → mở lại sau restart. Không cộng XP trùng do gửi lại. Không suy ra thành thạo từ một bài. Lưu tiến độ cục bộ và cho xóa/tắt ngữ cảnh cá nhân. Đảm bảo bài kế tiếp nhất quán giữa Hôm nay và Học tập.
- Kiểm ba nhóm `voices`, `hats`, `hook`. Với R&B, kiểm vị trí và dẫn bè trong giới hạn rubric, tránh coi mọi nghịch âm là lỗi. Với Trap, giữ swing có chủ đích, tránh ép thẳng lưới. Với Pop, tách thay đổi độ lớn khỏi sức hút điệp khúc. Một tệp MIDI không đủ để nhận xét chất lượng vocal, EQ hoặc mastering. Không tuyên bố đã nghe bản thu khi model chỉ nhận số đo.
- Giữ Atelier và các khối Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform, EQ Analyzer. Ưu tiên bước học kế tiếp, gom chi tiết kỹ thuật vào phần mở rộng. Kiểm chữ tiếng Việt, bàn phím, focus, cuộn, trạng thái đang chờ/hủy/lỗi/thử lại, chế độ ngoại tuyến và thu hồi đồng ý. Chụp ảnh bằng dữ liệu tổng hợp ở cả hai kích thước PC. Không đổi toàn bộ giao diện.
- Tạo ít nhất 24 tình huống sư phạm riêng, chia đều ba nhóm phong cách, gồm câu hỏi mới, A/B tốt/xấu/trái chiều, ý đồ nghệ thuật và thiếu dữ liệu. Kiểm theo tiêu chí đúng ý, bằng chứng, phạm vi, thao tác khả thi và cách tự xác nhận. Bất kỳ sai số đo, mạo nhận đã nghe, lộ đáp án hoặc tự sửa bài trái lệnh đều chặn nghiệm thu. Chấm tự động phần xác định được. Xuất phiếu so sánh ẩn tên phương pháp cho người dạy có thể chấm sau. Ghi “chưa thẩm định” nếu chưa có đánh giá con người. Không chờ người chấm để làm các việc độc lập khác.

## 12.0 · Tích hợp, hồi quy và quyết định phát hành

1. Kiểm ma trận offline, Ollama khi có, Gemini giả lập, Gemini thật trong hạn mức. Chạy bật/tắt graph và agent độc lập. Kiểm nâng cấp DB 11.5 trên bản sao, phục hồi, mất mạng, thiếu index, hủy giữa lượt, cache cũ, restart, xung đột hai tab, thu hồi nguồn và tắt cloud. Không tạo kết nối Gemini khi vừa mở app. Đo độ trễ lúc lạnh/ấm, RAM và số request. Không suy ra p95 cloud đáng tin từ ba mẫu.
2. Chạy toàn bộ kiểm thử offline trên bản ứng viên, sửa và chạy lại. Khi bản tích hợp ổn định, thực hiện L3 theo 11.6. Nếu L1/L2 đã chạy trên bản trước, ghi đúng SHA từng ca, chạy lại hợp đồng offline trên bản cuối. Nếu thay đổi đường cloud sau lần live, báo phạm vi chưa kiểm chứng và không gọi vượt trần. Phân biệt kiểm tra ứng dụng, chất lượng câu trả lời và thẩm định chuyên môn.
3. Dựng gói Windows theo quy trình repo, xác minh checksum, cài sạch thư mục riêng, chạy bằng `start-v2.cmd` và kiểm luồng chính trên gói đã cài. Kiểm gói không chứa khóa, sổ ngân sách, DB thật, cache riêng hay log nhạy cảm. Xác minh tắt agent hoặc graph quay về luồng cũ và có thể học ngoại tuyến khi mất Gemini. Không tự phát hành.
4. Báo riêng **PC ngoại tuyến**, **Gemini thật**, **GraphRAG**, **Agentic RAG**, **thẩm định sư phạm**. Chỉ ghi đạt tích hợp Gemini khi đủ L1, L2, L3 và bằng chứng theo phạm vi. Nếu chưa đủ, ghi số ca đã kiểm, lý do và lệnh tiếp tục. Không bật mặc định cloud. Với graph và agent, ghi rõ trạng thái cờ và lý do dựa trên benchmark.

## Quy trình test theo từng mốc

Dùng phiên bản và lockfile trong repo. Dưới đây là lệnh tham chiếu PowerShell của 11.5 từ thư mục gốc. Kiểm lại script và dependency trước khi chạy. Tạo tiến trình thử **riêng cho offline**, không dùng phiên có biến đường dẫn tạm dưới đây để chạy Gemini thật. Không thay đổi biến môi trường lâu dài của chủ máy.

```powershell
$py = ".\.venv\Scripts\python.exe"
$env:DAW_RUN = Join-Path $PWD (".local-grading/v12/" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE -ErrorAction SilentlyContinue
& $py -m pytest -q tests/test_followup115.py
& $py -m pytest -q tests/test_gemini11.py tests/test_v11.py tests/test_graph11.py tests/test_negation641.py tests/test_context70.py tests/test_policy69.py tests/test_clap68.py
& $py -m tools.graph11
& $py -m tools.open67
& $py -m tools.open73
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:unit -- --maxWorkers=2
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 blind11.spec cloud11.spec coach11.spec home-resume10.spec studies75.spec welch11.spec
git diff --check
```

- Thu exit code của **từng lệnh**. Đọc cách tạo index nếu công cụ cần KB đã build. Chạy lại kiểm tra tương ứng khi bật graph, agent và reranker cục bộ có sẵn. Thêm lệnh benchmark 12 có seed, JSON và bảng so sánh. Sau mỗi mốc chạy các test mới và hồi quy liên quan, khởi động bản build, kiểm thao tác thật bằng Edge. Giữ kiểm Welch 6 kHz, 12 kHz, gần 4.995,7 Hz ở 44,1 kHz trong một bin và 1 dB, im lặng, clap mù, tải MIDI, lưu bài và sao lưu. Không phát lớn tín hiệu thử.
- Trước bàn giao chạy `& $py -m pytest -q --tb=short`, lint, typecheck, build, unit, `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --list` và toàn bộ `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1`. Có thể chia nhóm dài, đối chiếu ID ca duy nhất theo tệp, tên, project và cùng bản build. Ghi riêng flaky, skipped và phần chưa chạy. Không cộng dồn lượt retry hay mượn kết quả 939 ca của 11.5. Trên máy không có Windows/Edge, chạy phần có thể và ghi rõ môi trường thay thế.

## Hồ sơ bàn giao cho tôi

- Cập nhật `TASKS.md`, `README.md`, `docs/v12/PROGRESS.md`, `ARCHITECTURE.md`, `EVAL.md`, `LIVE-GEMINI.md`, `TEST-RESULTS.md`, `SETUP-WINDOWS.md` và `ROLLBACK.md` trong thư mục tài liệu v12 cho các tệp mới. Ghi thay đổi, sơ đồ luồng dữ liệu, quyền từng công cụ, lệnh chạy, cờ, cách tắt và cách phục hồi.
- Lưu báo cáo máy đọc được, bảng sai trước/sau, nguồn sau cắt, dấu vết agent đã lọc, biên nhận live không có bí mật và ảnh PC thử nghiệm. Giữ tệp nặng ngoài Git. Báo riêng số liệu mock, chi phí ước tính theo usage, khoản đang giữ, số lượt đã gửi, phần trần còn lại và hóa đơn thực nếu có căn cứ. Không đặt chi phí bằng 0 khi thiếu usage.
- Trả lời cuối bằng tiếng Việt gồm nhánh và SHA, các lỗi đã tái hiện và sửa, bảng từng mốc, số test đạt/trượt/bỏ qua, kết quả L1–L3, graph/agent cải thiện gì so với baseline, phần còn rủi ro, cách mở bản PC và một lệnh chạy tiếp nếu bị chặn. Nếu tôi mở phiên khác, đọc hồ sơ này để tiếp tục phần thiếu, không gọi Gemini lại từ đầu.

## Phụ lục · 9 ca pytest từ review 11.5

Đưa vào `tests/test_followup115.py` nếu chưa có. Chạy nguyên bản trước khi sửa, giữ làm hồi quy. Nếu thay hợp đồng, chuyển test đến biên kiểm cuối và giữ nguyên cả ca đúng lẫn ca sai. Bổ sung kiểm mode thứ, số ô, trạng thái lượt sau, UI và các ca ngoài mẫu. Khối này chỉ bao phủ hai nhóm lỗi đầu.

```python
import pytest
from coach import knowledge
from api.coaching import Question, coach
from coach.gemini11 import Context
from coach.teaching11 import TeachingPlan, verify


@pytest.fixture(scope="module")
def root(tmp_path_factory):
    folder = tmp_path_factory.mktemp("kb115")
    knowledge.build(folder)
    return folder


@pytest.mark.parametrize("prompt", [
    "Mình chưa muốn tăng lên 100 BPM",
    "Tôi vẫn chưa muốn tăng lên 100 BPM",
    "Mình tạm thời chưa muốn tăng lên 100 BPM",
    "Tạm thời đừng tăng lên 100 BPM nhé",
    "Giờ mình chưa muốn đổi sang Mi thứ",
    "Mình chưa muốn bạn đổi sang Mi thứ",
    "Bạn nghĩ sao nếu mình tăng lên 100 BPM?",
])
def test_keep_state(prompt, root):
    opts = dict(daw="FL Studio", guided=True, local=False)
    first = coach(Question(question="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM",
                           **opts), root=root)
    answer = coach(Question(question=prompt, previous=first.topic,
                            symbol=first.symbol, conversation=first.conversation,
                            **opts), root=root)
    current = answer.conversation.composition
    assert (current.key, current.tempo) == ("D", 88)


@pytest.mark.parametrize("conclusion,should_pass", [
    ("Bản B gần đích hơn bản A.", True),
    ("Bản B xa đích hơn bản A.", False),
])
def test_direction(conclusion, should_pass):
    fact = "Vị trí ô bốn · A lệch 120 tick, B lệch 0 tick · B gần đích hơn"
    context = Context(question="So A/B", facts=["M0|" + fact])
    plan = TeachingPlan(
        direct=conclusion, action="So sánh bản gốc và bản sửa.",
        check="Đo lại cùng đoạn.", limit="Chỉ trong đoạn được cung cấp.",
        hypothesis="", followup="",
        claims=[dict(kind="measured", evidence_ids=["M0"], text=fact)])
    if should_pass:
        verify(context, plan)
    else:
        with pytest.raises(ValueError):
            verify(context, plan)
```
