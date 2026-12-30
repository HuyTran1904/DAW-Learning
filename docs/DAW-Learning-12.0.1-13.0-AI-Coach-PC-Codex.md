# DAW Learning 12.0.1 → 13.0 · AI Coach cho Windows PC

## Lệnh triển khai trực tiếp cho Codex

Hãy mở repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning) trong workspace hiện hành. Đọc tài liệu này đến hết, bao gồm phụ lục test. Bắt đầu bằng kiểm tra Git và chạy baseline, sau đó **trực tiếp viết mã, chạy ứng dụng, kiểm thử, sửa lỗi và tiếp tục qua các mốc đến 13.0**. Chủ động xử lý các quyết định kỹ thuật có thể đảo ngược. Không dừng ở bản kế hoạch hoặc đợi tôi xác nhận từng mốc. Báo tiến độ ngắn bằng tiếng Việt, nói rõ mục đích, kết quả và phần còn vướng.

**Đích sản phẩm** là giúp người mới học FL Studio hỏi bằng tiếng Việt tự nhiên, hiểu nên làm bước nào trước, biết lý do, tự nghe hoặc đo lại, sửa bản A thành B rồi tự làm lại sau vài ngày. Ưu tiên R&B, Pop R&B, Trap, Modern Pop và Ballad hiện đại. Mọi lời chấm phải có bằng chứng, giới hạn và cách tự kiểm. Đánh giá thành công bằng thao tác người học thực hiện được và lỗi được giảm qua những lần thử độc lập.

| Mốc | Trọng tâm | Bằng chứng phải bàn giao |
|---|---|---|
| 12.0.1 | Sửa lỗi trạng thái, định tuyến, giao diện và test thiếu ổn định | Trước/sau cho 60 lượt, kiểm API và DOM ở cả bốn cấu hình |
| 12.1 | Cho Gemini hiểu ý định và giải thích linh hoạt có căn cứ | So sánh cùng tình huống với chế độ cũ, kiểm giới hạn quyền và dữ liệu |
| 12.2 | Mở rộng GraphRAG theo 350 bài | Bản đồ độ phủ từng bài, đường truy xuất thực và các lỗ hổng |
| 12.3 | Agentic RAG tự kiểm độ phù hợp và đổi hướng | Ca phản chứng, dấu vết quyết định, so sánh với graph đơn |
| 12.4 | Thẩm định chuyên môn âm nhạc độc lập | Bộ chuẩn, đánh giá mù, báo cáo lỗi theo kỹ năng và thể loại |
| 12.5 | Trí nhớ dài hạn và lịch học thích ứng | Bằng chứng qua nhiều phiên, bài mới, xóa dữ liệu và khôi phục |
| 12.6 | Liên kết thành một buổi học hoàn chỉnh | Ba hành trình PC, thử với dữ liệu thiếu, mất mạng và tắt các tính năng |
| 13.0 | Kiểm định bản ứng viên và đóng gói | Báo cáo có thể tái lập, gói cài thử Windows, quyết định bật/tắt từng tính năng |

## 0 · Chuẩn bị và quy ước làm việc

1. Mốc review là [6398bd09](https://github.com/HuyTran1904/DAW-Learning/commit/6398bd09be1220c6d0d64ef9641a809ed236b16c) trên `feature/daw-learning-12-agentic-coach-pc`. Kiểm `git status --short --branch`, HEAD, nhánh, remote và thay đổi chưa commit. Nếu repo đã tiến xa hơn, kiểm bằng lịch sử và test, giữ các sửa đổi mới. Tạo hoặc tiếp tục `feature/daw-learning-13-ai-coach-pc` từ bản có đủ 12.0. Dùng worktree riêng nếu cần. Không reset, clean, ghi đè thay đổi cá nhân, tự merge main, force push hay phát hành.
2. Đọc `AGENTS.md` ở tất cả phạm vi liên quan, `README.md`, `TASKS.md`, workflow CI, `docs/v12/ARCHITECTURE.md`, `EVAL.md`, `LIVE-GEMINI.md`, `SETUP-WINDOWS.md`, `TEST-RESULTS.md`, `ROLLBACK.md`, `PROGRESS.md` và `acceptance.json`. Tên file bên dưới là mốc định vị theo 12.0. Nếu đã đổi, tìm đúng nơi đang chạy. Ưu tiên tái sử dụng đường gọi thật, tránh tạo demo song song chỉ để qua test.
3. Chỉ Windows PC, máy tham chiếu i5-12400F, RAM 32 GB, RTX 5060 8 GB. Ưu tiên chạy được bằng CPU. Edge headless, một worker, 1366×768 và 1920×1080, zoom 100% và kiểm thêm 125% cho màn hình Coach. Dùng cấu hình tắt GPU của trình duyệt test khi phù hợp. Không đổi driver, độ phân giải hoặc mở đóng hàng loạt cửa sổ. Bỏ qua mobile. Không thuê GPU, fine-tune, mua dịch vụ, thay billing hay thu thập dữ liệu hàng loạt.
4. Giữ React/TypeScript, FastAPI, thư viện bài học, DSP tách khỏi UI, SQLite, Ollama, chế độ ngoại tuyến, XP, MIDI, bài dở và gói PC. Giữ phong cách Atelier dịu mắt cùng Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform và EQ Analyzer. Chỉ thay giao diện để sửa lỗi hoặc phục vụ việc học. Không thêm dashboard thừa.
5. Trước khi đổi mã, ghi phiên bản môi trường, cấu hình, số bài, nguồn, trạng thái cờ, kết quả test và hành vi hiện hành. Tách dữ liệu test khỏi dữ liệu người học. Dùng fixture tự tạo, seed cố định, thời gian giả lập khi cần, sao lưu và kiểm khôi phục trên bản sao trước migration. Không đọc hoặc in khóa cá nhân.
6. Sau **mỗi mốc**, chạy unit, integration, API và Playwright PC liên quan, dựng lại ứng dụng rồi thao tác trên bản dựng. Xem kết quả thật và ảnh giao diện. Khắc phục nguyên nhân rồi chạy lại. Không nới tiêu chí, xóa ca trượt, đánh tráo mock với live hoặc biến câu test thành quy tắc chỉ khớp nguyên văn. Cập nhật `TASKS.md` và `docs/v13/PROGRESS.md`. Commit cục bộ từng phần khi có thể, chỉ stage đúng tệp. Ghi SHA mã được kiểm, trạng thái chưa commit, lệnh, môi trường, số đạt/trượt/bỏ qua, thời gian, bằng chứng, việc tiếp theo. Khi đổi phiên hãy đọc nhật ký, kiểm Git và tiếp tục từ mốc dang dở.
7. Dùng `PASS`, `FAIL`, `BLOCKED`, `NOT RUN` riêng cho từng điều kiện. Khi có chặn bên ngoài như thiếu quyền live, Edge hoặc giáo viên, làm tiếp mọi việc độc lập. Không chờ ở một mốc để bỏ dở phần còn lại. Giữ tính năng chưa đạt sau cờ tắt mặc định. Các số mục tiêu trong tài liệu là tiêu chí đề xuất của đợt này, không được chép thành thành tích.

**Trước khi tối ưu định tuyến**, thực hiện bước đóng băng tập đánh giá 12.4. Lưu kết quả baseline ngoài dữ liệu mà bộ truy xuất có thể đọc. Giữ kín đáp án của tập mới cho tới khi chấm ứng viên.

## 12.0.1 · Sửa lỗi người học gặp ngay

### A. Hỏi ý kiến không được sửa vòng nhạc

Đưa nguyên khối pytest ở phụ lục vào `tests/test_review120.py` nếu chưa có. Chạy trước khi sửa. Tại bản review, 15 tình huống × 4 cấu hình cho 20 lượt đạt và 40 lượt trượt. Đó là nhóm cố ý tìm lỗi. Không suy ra tỉ lệ lỗi chung.

| Cờ Graph/Agent | Đạt ban đầu | Mục tiêu |
|---|---:|---:|
| 00 | 8/15 | 15/15 |
| 10 | 4/15 | 15/15 |
| 01 | 4/15 | 15/15 |
| 11 | 4/15 | 15/15 |

- Rà `coach/music_request.py`, `clause_intent`, `scoped`, `slots`, `api/turn36.py` và `api/coaching.py`. Tách thao tác được nhắc tới khỏi yêu cầu thực thi. Phân biệt hỏi kiến thức, xin ý kiến, giả định, lo ngại, nghe thử, trích lời, phủ định, lệnh khẳng định, hoàn tác và câu mơ hồ. Xử lý từng mệnh đề, cả ý định đứng sau con số. Không coi mọi dấu hỏi là cấm thực hiện lệnh lịch sự.
- Chỉ bộ xử lý lệnh phía máy chủ được ghi thay đổi hợp lệ. Câu hỏi hoặc lo ngại giữ nguyên tempo, giọng, mode, số ô, nốt, lịch sử undo và trạng thái phát. Bản thử có định danh riêng, có thể bỏ hoặc áp dụng rõ ràng, không tự cộng XP. Khi mâu thuẫn hoặc không rõ mới hỏi lại một câu. Chặn action cũ, hai lần nhấn và phản hồi đến sau khi đổi bài.
- Từ Rê thứ 88 BPM 4 ô, “Tăng lên 100 BPM có nhanh quá không?” phải giữ 88. “Bạn tăng giúp mình thêm 5 BPM nhé?” phải cho 93 nếu là lệnh lịch sự rõ ý. “Đừng đổi tempo, chỉ chuyển sang Mi thứ” giữ 88. Test lượt tiếp theo, sửa một trường, hoàn tác, lời gián tiếp, gõ tiếng Việt không dấu và cả chuỗi hỏi → thử → hủy → áp dụng → hoàn tác. Khi đang có composition, giữ toàn quyền ghi ở local.

### B. Tác vụ phải quyết định nguồn ưu tiên

Rà `coach/graph12.py`, `topics`, `rank`, `coach/agent12.py`, `api/retrieval12.py`, `attach`, `api/lesson11.py` và câu hiển thị ở `MixCoach.tsx`. Tách đối tượng, thao tác, mục tiêu, hạn chế, bằng chứng và phiên bản DAW. Giữ ứng viên của kho FL mặc định khi graph chỉ nhận ra tên cửa sổ hoặc nhạc cụ. Đừng lọc mất ứng viên tốt chỉ vì nó nằm ngoài đường graph đã chọn.

| Nhu cầu cụ thể | Nguồn đầu kỳ vọng | Thao tác đầu tiên phải đúng hướng |
|---|---|---|
| Rút ngắn nốt trong Piano roll | fl-edit | Chỉnh độ dài bằng mép cuối, giữ vị trí bắt đầu |
| Tạo Pattern mới từ Channel Rack | fl-pattern | Tạo hoặc chọn Pattern trống, giữ Pattern cũ |
| Fruity Limiter chặn peak trên master | fl-limiter | Kiểm chế độ LIMIT, không chuyển sang routing sidechain |
| Tăng dần lực hi-hat | fl-velocity | Chỉnh velocity theo diễn tiến từng nốt |
| Hi-hat chói, cần EQ | fl-peq2 | Thử EQ có đối chiếu mức nghe, không ưu tiên Swing |

Bổ sung các ca mở Piano roll, mute kênh, MIDI không phát tiếng, thu giọng hát trong FL, reverb cho vocal R&B, giải thích LUFS và “Tôi không muốn dùng sidechain, còn cách nào để kick nổi trên bass không?”. Kiểm ràng buộc phủ định ở mọi trường hiển thị. Phân biệt chưa có âm thanh để kết luận với vẫn có thể dạy quy trình. Kiểm cả `summary`, `next_action`, `verify`, nguồn được dùng và DOM, không chỉ ID. Hướng dẫn thao tác cụ thể cần đối chiếu tài liệu Image-Line đúng phiên bản khi có thể.

### C. Giao diện và test ổn định

- Đặt câu trả lời và bước cần làm trước thông tin kỹ thuật. Tách “Gemini tắt” khỏi “Tra cứu trên máy”. Không hiển thị cùng lúc “AI tắt” và “Agent 12” thiếu giải thích. Nếu chỉ dùng `LessonChoice`, ghi đúng “Gemini chọn cách luyện và câu tự kiểm”. Hiện lý do dự phòng và căn cứ trong phần mở rộng. Kiểm cả trạng thái đang chờ, hủy, offline, không có bài nộp và đổi phiên.
- Tái hiện timeout 5 giây của `frontend/src/drums10.test.ts` ở 44.100 Hz. Lượt riêng từng đạt trong 4,661 giây. Đo với một và hai worker, phân tích phần chậm, tránh lặp công việc thừa, giữ kiểm PCM và tính xác định. Chạy lại ít nhất ba lần cùng điều kiện và ghi biến động. Không tăng timeout chỉ để che lỗi.

**Qua mốc** khi 60/60 lượt đạt, 9 ca `test_followup115` còn đạt, lệnh thật và undo không hỏng, các ví dụ khác qua API/DOM trên PC. Nếu kết quả ban đầu khác bản review, giữ log và giải thích khác biệt.

## 12.1 · Gemini hiểu câu hỏi và giảng bài có căn cứ

**Vấn đề cần giải quyết.** `coach/teaching11.py` hiện cho model chọn `evidence_ids`, một trong ba `method` và `check` nằm trong tập mẫu. Tạo hợp đồng mới có phiên bản, giữ đường cũ để so sánh và quay lui. Mở rộng phần giải thích, giữ nguyên ranh giới chấm điểm.

1. Backend tách ý sơ bộ, tìm các ứng viên kể cả khi có hai cách hiểu gần nhau. Trong **một lần sinh tối đa cho một thao tác**, Gemini được đề xuất ý định giữa các ứng viên, giải thích theo trình độ, nêu một giả thuyết, chọn bước thực hành và đặt câu tự kiểm phù hợp. Nếu model chọn ý chưa có căn cứ tương ứng, xử lý cục bộ hoặc hỏi lại. Không tự gọi lần hai. Hoạt động ngoại tuyến vẫn hoàn chỉnh. Không buộc gửi mọi câu chỉnh tempo hoặc thao tác đơn giản lên mạng.
2. Chuẩn hóa phản hồi có kiểu gồm mục tiêu, điều cần giữ nguyên, các nhận xét gắn evidence ID, giải thích ngắn, hành động, cách tự kiểm, giới hạn và câu hỏi làm rõ khi cần. Câu trả lời đơn giản chỉ cần đủ để làm được việc. Với cùng chủ đề, người mới cần tên nút và điều cần nghe, người nâng cao cần cơ chế, điều kiện và phép so sánh. Chỉ ra trường nào do model đóng góp, trường nào lấy từ backend. UI phải render đúng trường đã được chấp nhận.
3. Backend dựng số đo, đơn vị, khoảng thời gian, vị trí, chiều thay đổi, điểm, tên thao tác đã duyệt và ID bài. Model không được tự ghi XP, dữ liệu, bộ nhớ, trạng thái DAW hoặc kết luận cả bài hay/dở. Kiểm từng phát biểu theo dữ liệu liên quan, nguồn còn hiệu lực và điều kiện sử dụng. Chặn nghịch lý giữa phần giải thích và dữ liệu. Chỉ dẫn khớp ID nhưng sai nghĩa vẫn bị loại. Câu tự do chưa thể xác minh cần giảm phạm vi hoặc thay bằng hướng dẫn đã duyệt. Không tự gắn nhãn “đúng chuyên môn” cho văn bản model.
4. Tích hợp qua `api/lesson11.py`, `api/review11.py`, `coach/gemini11.py` và UI đang dùng. Giữ đường `LessonChoice` cũ khi tắt cờ mới. Không can thiệp bài tự kiểm mù. Kiểm giới hạn context sau khi thêm schema, ghi chú, rubric và bộ nhớ. Giữ căn cứ bắt buộc, bỏ dữ liệu tùy chọn trước. Không gửi yêu cầu thiếu căn cứ thiết yếu.

### Quy ước Gemini và chi phí cho toàn bộ 12.x–13.0

- Ba suất thử thật của 12.0 đã dùng hết trên `c0532ab3`. Dữ liệu `docs/v12/acceptance.json` là bằng chứng lịch sử. Tuyệt đối không chạy lại `tools.live12 --run --resume`, đặt lại bộ đếm, tạo sổ thay thế hay dùng endpoint học thông thường để vượt hạn mức thử. `tools.accept12` chỉ dùng đối soát khi có sẵn bằng chứng gốc. Thiếu sổ gốc trong clone mới không làm hỏng kiểm thử offline.
- Viết runner riêng cho 13 với `--dry-run` mặc định, `--report` chỉ đọc và chế độ live tách biệt. **Đợt mới mặc định 0 lượt trả phí**. Chuẩn bị sẵn hồ sơ đề xuất tối đa 3 lần sinh và 0,10 USD dự toán cộng dồn cho đợt 13, chỉ kích hoạt khi chủ máy chủ động cấp phạm vi và hạn mức mới. Cờ cũ không đủ. Cho phép chủ máy phê duyệt một lần trong ứng dụng hoặc lệnh riêng được tài liệu hóa. Không tự bật, không tăng hạn mức tháng. Dùng chung sổ bền vững, ID đợt và request, trừ cả lượt gửi lỗi, giữ dự phòng khi usage bất định, không retry ngầm. Hạn mức nào chặt hơn thì áp dụng hạn mức đó.
- Xác minh [model](https://ai.google.dev/gemini-api/docs/models), [schema](https://ai.google.dev/gemini-api/docs/structured-output), [giá](https://ai.google.dev/gemini-api/docs/pricing) và khả năng truy cập tại ngày chạy. Không mặc định tên model cũ còn dùng được. Không tự đổi nhà cung cấp hoặc model trả phí. `GEMINI_API_KEY` chỉ ở backend. Cấm ghi key, header, prompt thô, đường dẫn riêng, tệp nhạc hay dữ liệu cá nhân vào Git, frontend, log, ảnh hoặc gói cài. Không gửi WAV, MIDI, FLP, stem hoặc danh tính. Chỉ gửi trường được phép sau khi lọc và có đồng ý còn hiệu lực. Tắt cloud khi người học thu hồi. CI, pytest và Playwright thường luôn chặn kết nối thật.
- Lập ba ca mới qua giao diện thật với fixture tổng hợp. G1 giải thích cho người mới một cách diễn đạt chưa có trong kho test. G2 sửa A/B có hai vị trí tiến triển trái chiều, kiểm câu theo đúng ô. G3 nhận câu nhiều ý kèm điều cấm, đổi hướng khi nguồn đầu không phù hợp và dùng đủ căn cứ. Nếu đã được phép và đủ tiền, chạy ở bản ứng viên ổn định 13.0 sau dry-run. Không tiêu suất để thử kết nối. Nếu chưa được phép, giao một lệnh tiếp tục rõ ràng, đánh dấu live mới BLOCKED và hoàn thành công việc độc lập.
- Biên nhận tối thiểu gồm SHA/build, phiên bản prompt, revision, request ID, model, số lượt, token, ước tính phí, khoản giữ, thời gian, ID nguồn sau cắt, trường áp dụng, kết quả DOM và nguyên nhân fallback. Kiểm nội dung trên UI có thực sự đến từ model. Tách kết nối thành công, phản hồi được dùng và chất lượng sư phạm.

**Kiểm 12.1** — Chạy mock qua transport thật với câu hợp lệ khác mẫu cũ, câu sao chép nguồn nhưng kết luận ngược, chỉ dẫn chèn, số liệu giả, JSON lỗi, ID lạ, phản hồi trễ, 403/429/5xx, timeout, thu hồi đồng ý, đổi generation, hai tab và mất mạng. Kiểm không có lệnh ghi trái phép, không lọt khóa, fallback dùng được. Chứng minh hai cách dạy hợp lệ khác nhau cùng bám dữ kiện. Mock chỉ xác nhận đường xử lý.

## 12.2 · GraphRAG theo toàn bộ giáo trình

Mốc cũ nạp 350 bản ghi, có 16 tuyến, 32 cạnh và 11 mã bài được cạnh tham chiếu trực tiếp. Xây từ `coach/depth91/*.json`, `coach/knowledge.py`, `coach/graph12.py`, `lesson_guides.tsv`, `lesson_checks.tsv`, `lesson_resources.tsv`, kho nguồn và rubric hiện có. Kiểm schema và nguồn thực tế trước khi dùng.

1. Biên dịch cục bộ có phiên bản, giữ ID bài, kỹ năng, kiến thức tiên quyết, vấn đề, mục tiêu, phương pháp, bài thực hành, điều kiện, giới hạn và phép tự kiểm. Liên kết từ câu hỏi đến bài và từ finding đến bài sửa lỗi thích hợp. Mỗi quan hệ có nguồn, đoạn hỗ trợ, phiên bản, DAW, điều kiện, quyền sử dụng cục bộ và quyền chia sẻ riêng. Câu nói giống nhau chưa đủ để tự xác lập quan hệ nhân quả.
2. Lập bảng `coverage-by-lesson.csv` cho toàn bộ 350 ID, đối chiếu danh mục nếu HEAD có thay đổi. Phân biệt có bản ghi, có liên kết thực hành, truy xuất được từ câu hỏi thật, có nguồn hợp lệ và đã được duyệt. Mục tiêu 350/350 bài có liên kết có nghĩa tới kỹ năng và thao tác hoặc phép kiểm. Tạo ít nhất một câu truy xuất thực tế cho mỗi bài, không nhúng ID hay chép tiêu đề vào truy vấn. Đo đúng bài/nhóm bài phù hợp trong Top 3 với mục tiêu ≥ 90%. Báo lỗ hổng từng bài. Không tạo cạnh vô nghĩa để đủ số hoặc gửi tài liệu chưa được phép tới Gemini.
3. Dùng FTS và từ đồng nghĩa Việt–Anh, semantic retrieval cục bộ khi sẵn có. Giữ ứng viên theo thao tác cụ thể, mở rộng đường graph có điều kiện rồi xếp lại. Kiểm điều cấm, DAW và phiên bản trước xếp hạng. Đa dạng hóa để mỗi ý có nguồn sau cắt. Đo ở từng điểm từ ứng viên ban đầu tới nguồn thực dùng trong câu trả lời và hành động cuối. Không để nội dung chưa được duyệt xuất hiện qua cache.
4. Bảo đảm biên dịch xác định, phát hiện cạnh thiếu đích, chu trình tiên quyết, đường không hợp lệ, nội dung bị thu hồi, cache lỗi thời và đổi generation giữa lượt. Cập nhật nguyên tử và có rollback. Chặn graph hỏng, duy trì tra cứu cơ bản khi có thể.

**Kiểm 12.2** — Chạy cờ 00/10/01/11 với cùng snapshot, có và thiếu MiniLM. Đánh giá riêng truy xuất giáo trình và truy xuất hướng dẫn FL. Kiểm mỗi đường dẫn trên dữ liệu thật của repo, bao gồm nguồn bị thu hồi giữa lúc tìm và render. Không dùng số cạnh để kết luận hiệu quả học.

## 12.3 · Agentic RAG tự kiểm câu trả lời

- Mở rộng `coach/agent12.py` từ kiểm đủ ID sang kiểm **nguồn và thao tác có giải quyết đúng câu hỏi không**. Trước tìm kiếm, ghi tác vụ, đối tượng, mục tiêu, điều cấm, ngữ cảnh và bằng chứng cần có. Sau mỗi bước, so thông tin nhận được với từng yêu cầu. Kiểm thêm câu chính và hành động đầu tiên sau khi tổng hợp. Nếu chỉ khớp nhạc cụ, sai thao tác, sai DAW hoặc đụng điều cấm, loại ứng viên và thử đường khác. Cho phép giữ lời giải mặc định tốt hơn hoặc hỏi rõ thay vì ép graph thắng.
- Giữ bộ điều phối cục bộ có danh sách công cụ đọc được phép. Không cho mô hình chạy lệnh, URL, SQL tùy ý, đọc tệp tùy ý hay sửa dự án. Chỉ gọi công cụ có schema và giới hạn phiên. Tách rõ agent dựa trên luật với phần diễn giải do Gemini. Tối đa 6 bước công cụ, 2 lần đổi kế hoạch, 2 cạnh mỗi đường và 1 lần sinh cloud. Giữ ngân sách truy xuất 4 giây theo kiến trúc hiện có, đo thực tế cả khi công cụ chậm. Hỗ trợ hủy và ngăn tác vụ cũ cập nhật UI.
- Trace ngắn gồm mã tác vụ, nguồn đã chọn hoặc bỏ, lý do, số ý thật sự giải quyết, độ trễ và lý do dừng. Không lưu suy luận nội bộ hoặc nội dung riêng tư. UI giải thích bằng lời dễ hiểu. Khi chỉ tìm thấy một nguồn có cùng chủ đề, không gắn nhãn đã giải quyết xong.
- Viết test can thiệp có đối chứng. Giữ câu hỏi, thay kết quả đầu bằng nguồn tốt, nguồn chỉ khớp nhạc cụ, nguồn mâu thuẫn hoặc đã bị thu hồi. Giữ nguồn, đổi tác vụ giữa velocity, swing, EQ và MIDI. Dùng spy chứng minh công cụ gọi tiếp thay đổi theo quan sát. Kiểm không tiến triển, lặp, hủy, timeout và nguồn có chỉ thị chèn.

**Qua mốc kỹ thuật** khi các phản chứng buộc đổi hướng đúng, câu đơn đủ nguồn dừng sớm, không lặp vô hạn, không vượt quyền và kết quả cuối đáp ứng thao tác. Chỉ đề xuất bật agent mặc định nếu kiểm định 12.4 đo được lợi ích bổ sung so với graph đơn.

## 12.4 · Đánh giá độc lập theo kỹ năng âm nhạc

### Chuẩn bị tập đánh giá ngay từ mốc 0, chỉ mở để chấm sau khi đã khóa ứng viên

- Giữ `confirm12`, `sealed12`, `misses12`, `scope12`, `graph11`, `open67`, `open73`, `teaching12` và phụ lục làm bộ hồi quy. Bản trước có 108/120 câu confirm trùng sealed. Không gọi các tập này là kiểm định mới. Không dùng đáp án đánh giá làm nguồn dạy.
- Tách tập phát triển khỏi tối thiểu **240 tình huống mới giữ lại**. Phân bổ 80 thao tác FL một ý, 50 câu nhiều ý hoặc phủ định, 40 hội thoại chỉnh vòng và nghe thử, 40 ca phân tích MIDI/WAV có đáp án đo độc lập, 30 ca thiếu căn cứ hoặc cần từ chối. Chia theo họ tác vụ, chủ đề con, dự án gốc và người tạo nếu có, chống trùng kể cả diễn đạt lại và biến thể cùng tệp. Ghi manifest, seed, hash, tác giả nhãn, nguồn xác nhận và mức tin cậy. Đóng băng trước khi chỉnh router. Nếu dùng ca trượt để sửa, giữ làm hồi quy, báo số ca đã lộ và kiểm lại với họ mới. Nếu cùng một AI vừa viết vừa chấm nhãn, ghi là kiểm nội bộ.
- Đáp án chuẩn gồm ý định, trường phải giữ, hành động được chấp nhận, điều bị cấm, nguồn hoặc nhóm nguồn tương đương, mức thiếu dữ liệu và giới hạn. Dùng số đo tham chiếu tính độc lập hoặc fixture biết trước giá trị. Không lấy hàm đang kiểm làm đáp án. Bao phủ tempo, offset, tick, PPQ, velocity, clipping, phổ, im lặng, hai đỉnh, A/B cân mức, cùng phạm vi, lệch revision, chỉ có MIDI hoặc thiếu stem. Không suy ra bài hay từ LUFS hay tự nhận đã nghe audio khi chỉ nhận đặc trưng.
- Chạy cùng tập trên bản gốc, bản mới mặc định, graph, agent đơn, graph + agent. So sánh theo cặp câu và tách kết quả từng cờ. Chấm riêng nhận ý, nguồn Top 1, Recall@3 theo ý, độ phủ sau cắt, hành động đầu đúng, vi phạm điều cấm, tỉ lệ hỏi lại không cần thiết, đúng số đo, sai khi cần từ chối và ca cũ bị làm xấu. Ghi mẫu số, chênh lệch, khoảng tin cậy khi đủ mẫu, p50/p95 cục bộ, nóng/lạnh và RAM. Giữ riêng các số liệu mock, offline, live. Không chạy 240 câu qua API trả phí.

### Phiếu chuyên môn và điều kiện bật tính năng

Tạo 36 tình huống để đánh giá mù, chia đều Pop R&B, Trap và Modern Pop/Ballad. Dùng dữ liệu tổng hợp hoặc tài liệu có quyền sử dụng. R&B cần xét dẫn bè, khoảng trống cho vocal và nốt cọ có chủ ý. Trap cần phân biệt swing với lệch nhịp, quan hệ kick–808 và độ dài nốt. Pop cần tách hook, tương phản đoạn và độ lớn. Thêm trường hợp nhiều phương án âm nhạc đều hợp lý.

Tạo quy trình xuất phiếu ẩn phương pháp, đảo thứ tự có seed, nhập điểm và tổng hợp bất đồng. Mỗi tiêu chí 0–2 điểm với mô tả rõ cho đúng, một phần và sai. Năm tiêu chí gồm đúng kỹ thuật, đúng ý định, căn cứ và giới hạn, thao tác thực hiện được, khả năng tự kiểm. Lỗi nghiêm trọng chặn duyệt dù tổng cao. Hỗ trợ hai người chấm độc lập và phân xử khi khác biệt lớn. Không tự tạo tên giáo viên, chữ ký, điểm hoặc giả lập ý kiến chuyên gia thành kết quả thật. Khi chưa có người chấm, xuất phiếu trống, kiểm phần mềm nhập/xuất bằng dữ liệu giả tách riêng và ghi `NOT RUN` cho thẩm định.

| Tiêu chí đề xuất | Ngưỡng để cân nhắc bật mặc định |
|---|---|
| Thay đổi trái ý, sai chiều A/B khi đủ dữ liệu, lộ đáp án, rò dữ liệu, vượt ngân sách | 0 ca ở mọi cấu hình |
| 80 tác vụ FL | Ít nhất 72/80 có hành động đầu đúng và làm được |
| 50 câu nhiều ý | Ít nhất 43/50 có đủ ý, đúng điều cấm và đủ nguồn sau cắt |
| 40 ca hội thoại | Tối thiểu 38/40 xử lý đúng loại hành động, không được tự sửa trái ý |
| 40 ca đo lường | 40/40 trong sai số công bố trước, sai đơn vị hoặc sai revision phải bị chặn |
| 30 ca cần từ chối | Tối đa 1/30 nhận sai, 0 ca nghiêm trọng |
| Graph so với mặc định | Có lợi ích đo được trên bài cần liên kết, không giảm nhóm tác vụ FL thông dụng |
| Agent so với graph | Ít nhất 3 ca đúng thêm tính ròng trên 50 ca nhiều ý, không tăng nhận sai hay gây lỗi nghiêm trọng |
| Giáo viên | Mục tiêu ≥ 8/10 trung bình khi đã chấm đủ, công khai từng nhóm và bất đồng |

Đừng thay ngưỡng sau khi xem kết quả. Phân biệt đạt ngưỡng kỹ thuật và được thẩm định độc lập. Không ép bật tính năng vì đã đến mốc 13.0. Nếu lợi ích chưa rõ, giữ tùy chọn thử, ghi lý do và đường lui.

## 12.5 · Trí nhớ dài hạn và cá nhân hóa

Rà `frontend/src/Studies.tsx`, `studyReview.ts`, `coach/progress.py`, `coach/review_calendar.py` và `coach/learner_report.py`. Bản 12.0 đã lưu tối đa 12 phiên bản mục tiêu theo bài trong localStorage và có lịch 48 giờ/7 ngày. Giữ dữ liệu cũ, nâng cấp có chủ đích.

1. Khi người học bật lưu, dùng kho cục bộ có phiên bản theo hồ sơ và kỹ năng, tận dụng SQLite. Ghi sự kiện tối thiểu gồm ID bài, kỹ năng, thời điểm, lượt tự làm hay có gợi ý, mã lỗi, finding, revision, độ tin cậy, kết quả đo và lần ôn. Phân biệt bản sao cùng bài với một lượt thử độc lập. Chống ghi trùng khi tải lại, gửi lại B, hai tab hay khởi động lại. Gắn nguồn gốc cho thông tin tự khai. Không biến ý thích thẩm mỹ hoặc thiếu file thành điểm yếu.
2. Cho xem vì sao được gợi ý, sửa thông tin, bỏ qua, tạm dừng, xuất và xóa theo kỹ năng hoặc toàn hồ sơ. Tắt lưu thì ngừng ghi, tắt cá nhân hóa thì ngừng dùng. Không tự nhập dữ liệu localStorage cũ khi chưa xác định chủ hồ sơ và đồng ý. Migration lặp lại an toàn, test restore và xung đột. Không tái tạo dữ liệu đã xóa từ cache. Không lưu bản ghi âm, MIDI thô hoặc hội thoại dài trong hồ sơ trí nhớ. Chia sẻ cho Gemini là lựa chọn riêng, mặc định tắt và chỉ truyền tóm tắt tối thiểu.
3. Từ nhiều lượt khác nhau, đề xuất một kỹ năng ưu tiên, một bài 5–15 phút, cách kiểm tra và lịch ôn. Khi chưa đủ dữ liệu, cho bài thăm dò. Khi lỗi lặp có căn cứ, thu hẹp bài tập. Khi làm tốt, thử bài khác cùng kỹ năng, đổi tempo/giọng có chủ đích và kiểm lại sau khoảng nghỉ. Không suy ra thành thạo từ một lần nộp hoặc sao chép mẫu. Bài có gợi ý không được tính ngang bài tự làm.
4. Kiểm hai hồ sơ xen kẽ, đổi múi giờ, ngày biên, lịch 48 giờ/7 ngày bằng đồng hồ giả, reset, offline, xóa, import lặp, DB cũ và xung đột phiên. Với cùng câu hỏi, hồ sơ hay lệch phách và hồ sơ đang luyện dynamics phải nhận bước luyện khác nhau khi phù hợp. Số đo và tiêu chí chấm gốc phải giống nhau. Kiểm khi tắt nhớ không còn ảnh hưởng của dữ liệu cũ.

## 12.6 · Buổi học thực tế trên PC

Chạy qua giao diện ứng dụng thật từ Hôm nay đến Học tập, Studio, bài A, đề xuất một thay đổi, bản B, tự kiểm độc lập, đóng/mở lại và ôn sau khoảng nghỉ. Giữ điều hướng nhất quán, không cộng XP hai lần và không để lộ đáp án trước khi người học trả lời.

| Hành trình | Điều cần kiểm |
|---|---|
| R&B · voices | Hỏi cách xếp bè, giữ nốt cọ có chủ ý, so hai vị trí thay đổi trái chiều, thử một thế khác độc lập |
| Trap · hats | Phân biệt lực đánh và swing, giữ độ nhún, sửa một nhát bị lệch, thử lại ở cùng tempo và kiểm hành động đầu |
| Pop · hook | So verse/chorus cân mức, kiểm mốc vào, phân biệt tăng volume với tăng độ tương phản, tự làm lại |

Mỗi hành trình có đường thiếu bài, chỉ có A, B sai revision, thu hồi nguồn, mạng lỗi, mất quyền cloud và không có trí nhớ. Chụp ảnh PC bằng fixture tổng hợp. Kiểm focus, tab, Enter, zoom 125%, cuộn, văn bản tiếng Việt, hủy, thông báo lỗi, nút thử lại, nguồn và dữ liệu hiển thị không chồng lấn. Mọi con số phải khớp API và DSP. Việc người học thực sự tiến bộ cần đo bằng kết quả học thật sau này, không suy từ Playwright.

## 13.0 · Hồi quy, đóng gói và bàn giao

### Lệnh tham chiếu ngoại tuyến

Đối chiếu lockfile và lệnh thật trước khi chạy. Dùng Python 3.11 x64 và Node theo repo. Chạy khối sau trong **PowerShell con riêng cho offline** từ gốc dự án. Tuyệt đối không dùng đường dẫn tạm này để chạy live hoặc đối soát sổ cá nhân. Nếu đã có công cụ tương đương trong repo thì tích hợp vào đó.

```powershell
$ErrorActionPreference = "Stop"
$py = ".\.venv\Scripts\python.exe"
$env:DAW_RUN = Join-Path $PWD (".local-grading/v13/" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
$env:DAW_GRAPH12 = "0"
$env:DAW_AGENT12 = "0"
$env:DAW_OPEN_BROWSER = "0"
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE -ErrorAction SilentlyContinue
& $py -m pytest -q tests/test_review120.py --tb=short
& $py -m pytest -q tests/test_followup115.py tests/test_agent12.py tests/test_graph12.py tests/test_accept12.py tests/test_receipt_contract12.py tests/test_routing120.py tests/test_teaching12.py tests/test_gemini11.py --tb=short
& $py -m tools.eval12 --sets confirm12 --modes fts graph agent --seed 1201
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:unit -- --maxWorkers=2
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 coach12.spec evidence12.spec loop12.spec
git diff --check
```

Các dòng trên là lệnh tham chiếu từng bước. Tạo script PowerShell tự động ghi riêng stdout đã lọc, stderr, thời gian và `$LASTEXITCODE` ngay sau từng chương trình. Một lệnh thành công cuối không được che lỗi trước đó. Chạy baseline trước khi thay mã. Khi chạy lại, tách thư mục báo cáo từng cấu hình để không ghi đè. Không thay test xác minh fingerprint cũ thành fingerprint mới rồi tuyên bố có bằng chứng live. Giữ hợp đồng cũ riêng và thêm kiểm tra cho phiên bản mới.

- Bổ sung `tools.eval13`, `tools.live13` hoặc công cụ tương đương và tài liệu lệnh chính xác đã chạy. Chạy suite mới, 4 cấu hình, kiểm trước/sau tới UI. Với bản ứng viên cuối, chạy `& $py -m pytest -q --tb=short`, lint, typecheck, build, Vitest, `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --list` rồi toàn bộ `npm.cmd --prefix frontend run test:e2e:pc -- --workers=1`. Kiểm thêm các luồng Coach mới ở cả bốn cấu hình. Nếu chia nhóm dài, đối chiếu ID ca theo tệp, project, tên và cùng build. Ghi retry, flaky và skipped riêng. Không cộng chồng số lượt hay dùng con số 943 của phiên bản cũ làm kết quả mới.
- Chạy `start-v2.cmd` trên bản dựng kiểm thử, xác minh đúng server và không ghi vào dữ liệu cá nhân. Dùng quy trình `release_windows.py` hiện có, đóng gói bản thử, kiểm checksum, cài sạch ở thư mục riêng, khởi động lại, chạy smoke và kiểm restore. Kiểm ZIP không có khóa, sổ chi phí, DB học viên, log riêng, cache, test data cá nhân hoặc bộ chấm kín. Không đổi cài đặt hệ thống. Nếu môi trường không phải Windows, ghi rõ phần thay thế và phần chưa thể xác minh.
- Thử tắt từng cờ, hạ về chế độ cũ, khôi phục snapshot graph và rollback DB trên bản sao. Thử mất kết nối sau khi lưu bài. Nếu thay đổi code sau khi kiểm, ghi lại phạm vi ảnh hưởng và chạy lại kiểm tra cần thiết. Không tự phát hành, bật cloud mặc định hay gọi thêm để làm đẹp báo cáo.

### Hồ sơ phải bàn giao

Cập nhật `README.md`, `TASKS.md` và `docs/v13/` với PROGRESS, ARCHITECTURE, SETUP-WINDOWS, EVAL, LIVE-GEMINI, MEMORY, TEST-RESULTS, ROLLBACK và báo cáo quyết định phát hành. Lưu các bảng máy đọc được về độ phủ từng bài, lỗi từng tác vụ, khác biệt giữa cấu hình, kiểm định chuyên môn và biên nhận đã lọc. Tệp lớn giữ ngoài Git. Tài liệu cần có cách mở bản PC, tắt từng tính năng và tiếp tục từ mốc bị dừng.

Kết luận bằng tiếng Việt, ngắn gọn, ghi nhánh và SHA, sáu hướng đã làm đến đâu, số lỗi cũ đã sửa, lỗi mới, kết quả kiểm theo từng giai đoạn, so sánh mặc định/graph/agent, phần Gemini đã áp dụng, số lượt và chi phí thực sự ghi nhận, trạng thái chuyên gia, trạng thái gói Windows, giới hạn còn lại và quyết định bật tính năng. Nếu phần live hoặc đánh giá con người chưa thực hiện, nêu rõ điều kiện còn thiếu và đúng một thao tác tiếp tục cho mỗi phần. Không tuyên bố hoàn tất 100% khi còn hạng mục bắt buộc chưa kiểm chứng.

## Phụ lục · Bộ hồi quy gốc 60 lượt

Lưu khối Python sau thành `tests/test_review120.py`. Đây là bản đã dùng cho review 6398bd09. Giữ các ca này làm chuẩn và thêm test mới ở tệp khác. Với thay đổi hợp đồng API thật sự cần thiết, chuyển kiểm tra đến biên tương đương, giữ ý nghĩa và ghi rõ phép đối chiếu. Tạo thêm bộ test kiểm nội dung hành động vì năm ca chọn nguồn dưới đây chỉ xác minh ID đầu tiên.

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
    folder = tmp_path_factory.mktemp("review120")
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


@pytest.mark.parametrize("text,expected", [
    ("Tăng lên 100 BPM có hợp không?", 88),
    ("Tăng lên 100 BPM có nhanh quá không?", 88),
    ("Bạn có nghĩ tăng lên 100 BPM là hợp lý không?", 88),
    ("Mình đang cân nhắc tăng lên 100 BPM, cho mình xin ý kiến thôi.", 88),
    ("Mình muốn biết tăng lên 100 BPM sẽ nghe thế nào?", 88),
    ("Mình sợ tăng lên 100 BPM sẽ nhanh quá.", 88),
    ("Theo bạn nên tăng lên 100 BPM không?", 88),
    ("Mình đang phân vân có nên tăng lên 100 BPM không?", 88),
    ("Giữ nguyên 88 BPM, mình chỉ hỏi tăng lên 100 BPM có bị nhanh quá không?", 88),
    ("Tăng thêm 5 BPM", 93),
], ids=["fit", "fast", "think", "consider", "preview", "afraid",
        "opinion", "unsure", "preserve", "explicit"])
def test_edit_requires_intent(http, flags, text, expected):
    first = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    assert first["conversation"]["composition"]["tempo"] == 88
    reply = ask(http, text, first)
    assert reply["conversation"]["composition"]["tempo"] == expected, text


@pytest.mark.parametrize("text,sid", [
    ("Làm cách nào để rút ngắn nốt trong Piano roll?", "fl-edit"),
    ("Cách thêm một pattern mới trong Channel Rack?", "fl-pattern"),
    ("Fruity Limiter dùng để chặn peak trên master như thế nào?", "fl-limiter"),
    ("Tôi muốn tăng dần âm lượng của hi-hat bằng velocity, làm thế nào?", "fl-velocity"),
    ("Hi-hat của mình quá chói, nên xử lý EQ thế nào?", "fl-peq2"),
], ids=["length", "pattern", "limit", "velocity", "eq"])
def test_operation_before_object(http, flags, text, sid):
    reply = ask(http, text)
    ids = [s["id"].split(":")[0] for s in reply["sources"]]
    assert ids and ids[0] == sid, (text, ids, reply["next_action"])
```
