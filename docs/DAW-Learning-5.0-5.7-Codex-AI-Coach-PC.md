# DAW Learning 5.0–5.7 · Lệnh triển khai cho Codex trong VS Code

## Nhiệm vụ

Bạn phụ trách trực tiếp code, dữ liệu, kiểm thử, chạy ứng dụng và bàn giao DAW Learning trên PC. Bắt đầu bằng kiểm tra repo và tái hiện lỗi, sau đó sửa ngay. Làm liên tục qua tám mốc trong phạm vi được phép. Đừng kết thúc sau bản kế hoạch, khung thư mục hoặc mock. Chủ động xử lý lỗi kỹ thuật, lưu tiến độ để phiên sau tiếp tục đúng việc. Trả lời và viết hướng dẫn cho học viên bằng tiếng Việt.

**Kết quả cần đạt khi kết thúc đợt này** là một Coach có thể dạy người mới làm nhạc trong FL Studio, một bộ dữ liệu có truy xuất nguồn gốc và một quy trình fine-tuning đã được diễn tập tại máy. Dùng điều kiện nghiệm thu bên dưới để kết luận riêng về từng phần. Giữ beta nếu thiếu bằng chứng. Đợt này có ngân sách dịch vụ bên ngoài bằng **0 đồng**.

| Mốc | Kết quả người dùng phải thấy |
|---|---|
| 5.0 | Bảo vệ bài đang làm, sửa mẫu nghe lệch mục tiêu, có lựa chọn CPU/GPU |
| 5.1 | Biết model nào chạy được trên máy và trả lời tốt hơn qua số đo |
| 5.2 | Hiểu tiếng Việt tự nhiên, chỉnh đúng giọng, tempo và độ dài qua nhiều lượt |
| 5.3 | Có nguồn kiểm chứng cho bài giảng, bộ câu hỏi đánh giá và dữ liệu ứng viên |
| 5.4 | Có chương trình chuẩn bị dữ liệu và huấn luyện QLoRA tái lập được |
| 5.5 | Có bằng chứng train thử, dừng, chạy tiếp, nạp lại và so với model gốc |
| 5.6 | Học viên biết đoạn nào cần nghe, sửa gì và cách kiểm tra sau khi sửa |
| 5.7 | Coach nhớ có chọn lọc, giao bài phù hợp, có báo cáo sẵn sàng trước thuê GPU |

## Phạm vi và cách bắt đầu

- Repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning), nhánh nguồn `feature/daw-learning-4-coach-pc`, mốc đã review `4d92e2a5ac75463d1502604d962cb99f04fdf054`. Nhánh làm việc đề xuất `feature/daw-learning-5-teacher-pc`. Kiểm tra remote, HEAD và quan hệ tổ tiên. Nếu đã có code mới hơn, bảo toàn và đánh giá thay đổi. Tiếp tục nhánh 5 đang làm nếu có. Tránh reset, clean, force-push, ghi đè thay đổi của người dùng hoặc trộn nhánh không liên quan. Dùng worktree riêng khi cần. Commit cục bộ theo từng thay đổi đã kiểm tra, không tự push, merge hoặc phát hành.
- Đọc `AGENTS.md`, `README.md`, `TASKS.md`, các tệp STATUS, NEXT, BUGS, QA-REPORT, EVALUATION, KNOWLEDGE, TEACHER, RELEASES trong `docs/coach-roadmap/`. Phân loại lỗi còn mở, đã sửa, chưa tái hiện và mục chờ người thật. Kiểm tra lại cả các mục cũ có trạng thái mâu thuẫn. Prompt này đã chứa tình huống chính, không cần chờ file review ngoài repo.
- Windows PC, PowerShell trong VS Code, đường dẫn có thể chứa khoảng trắng. Máy đích i5-12400F, RAM 32 GB, RTX 5060 8 GB, driver quan sát 595.97. Một lần đo còn 5.042 MiB VRAM trống. Đo lại ngay trước mỗi lần chạy. Dòng CUDA trong nvidia-smi chưa xác nhận môi trường PyTorch. Không đóng ứng dụng của người dùng, đổi driver, cài lại hệ điều hành, vô hiệu hóa bảo vệ hoặc chỉnh thiết lập hệ thống toàn cục.
- Chỉ desktop. Bỏ mobile và compact. Duy trì giao diện dịu màu, một hành động học chính rõ ràng, thao tác bàn phím, điều khiển nhạc, Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform và EQ Analyzer. Ưu tiên sửa luồng học và chất lượng hướng dẫn. Không thay toàn bộ frontend hay framework.
- Không thuê GPU, đăng ký dịch vụ, nạp tiền, gọi API trả phí, tạo instance, upload dataset/model hay gửi bài của học viên ra ngoài. Chỉ dùng tài liệu công khai được phép và tải các phụ thuộc, trọng số công khai cần thiết phù hợp dung lượng máy, kiểm tra nguồn và giấy phép. Không tự đồng ý điều khoản cần tài khoản. Chạy suy luận qua loopback hoặc nội bộ tiến trình. Không dùng model cloud dưới tên local.
- Dữ liệu học viên, thư viện SQLite, notebook, bản ghi, MIDI/WAV/FLP và bộ nhớ Coach phải tách khỏi dữ liệu train. Không đưa vào Git, log, ảnh minh chứng hay công cụ ngoài máy. Bổ sung ignore trước khi sinh tệp. Chạy trên thư viện tạm và hồ sơ giả. Kiểm thử nâng cấp, sao lưu và khôi phục trên bản sao.

## Quy tắc triển khai từng mốc

1. Ghi trạng thái ban đầu, khóa các ca kiểm thử trước khi sửa. Với lỗi cụ thể, tạo test tái hiện thất bại, ghi nguyên nhân, sửa tận gốc và giữ test hồi quy. Nếu HEAD đã sửa, chứng minh bằng test. Không thêm ngoại lệ chỉ để khớp câu mẫu.
2. Thực hiện một luồng sử dụng hoàn chỉnh từ giao diện hoặc CLI tới kết quả có thể kiểm tra. Chạy test mục tiêu, test tích hợp, build và khởi động bản vừa xây. Mở trên trình duyệt PC, thực hiện thao tác thật bằng Playwright hoặc công cụ tương đương. Với mốc chỉ liên quan ML, chạy CLI thật và kiểm tra app vẫn khởi động khi thiếu toàn bộ phụ thuộc train.
3. Dùng PASS, FAIL, BLOCKED, NOT_RUN cho từng phép kiểm. Ghi riêng kiểm giả lập và chạy thật. Không tăng timeout, bỏ test, nới ngưỡng, sửa đáp án khóa, bịa đánh giá hoặc tính phản hồi dự phòng là model chạy thành công. Điều tra ca chập chờn, giữ cả kết quả lỗi và chạy lại.
4. Lỗi do thay đổi mới phải được sửa trước khi bật mặc định. Nếu vướng phần cứng, quyền dữ liệu hoặc người duyệt, cô lập bằng cờ tính năng, ghi rõ điều kiện mở lại và tiếp tục các phần độc lập. Không để thiếu GPU thuê chặn 5.6–5.7.
5. Sau mỗi mốc cập nhật `TASKS.md` và `docs/coach-roadmap/v5/` gồm STATUS, BUGS, QA-REPORT, NEXT. Lưu lệnh, mã thoát, commit, phiên bản môi trường, seed, số ca, thời gian, bằng chứng đã lọc và hạn chế. Artifact thô ở thư mục bị Git bỏ qua. Nếu hết phiên, NEXT phải có lệnh chạy lại và ca tiếp theo. Khi tiếp tục, kiểm tra HEAD và trạng thái thật trước khi làm.

## 5.0 · Sửa lỗi 4.0 và cho phép dùng GPU

### Bảo vệ bài đang làm

Trong `frontend/src/FirstSong.tsx`, `frontend/src/App.tsx`, `frontend/src/main.tsx` và `api/song38.py`, kiểm tra vòng đời route, bản nháp và revision. Tái hiện tại `/learn/song`, đến chặng 9, nhập “bản 1”, Lưu dở, sửa thành “bản 2 cần giữ”. Thử Hôm nay ở sidebar, liên kết Mở đo WAV, đổi bài, Back/Forward, refresh và đóng tab. Trước đây hai đường đầu làm mất thay đổi khi mở lại bài.

- Với điều hướng nội bộ, cho chọn Lưu rồi đi, Ở lại hoặc Bỏ thay đổi. Lưu thành công mới đi. Nếu lỗi mạng, mất phản hồi, nhấp đôi hoặc xung đột hai tab, giữ nội dung và tránh tạo revision trùng. Dùng cơ chế tương thích router đã cài. Dùng cảnh báo gốc trình duyệt khi rời tài liệu. Tôn trọng lựa chọn lưu của học viên.
- Kiểm tra bài mới, cũ, khôi phục phiên bản, lưu chậm, 409, mở lại hôm sau và rời khi không có thay đổi. Giữ dữ liệu tách theo hồ sơ, dự án và phiên.

### Bài nghe phải minh họa đúng kỹ năng

Rà từng hàng trong `coach/labs37.tsv`, `coach/lab_audio.py`, `api/labs37.py`, `frontend/src/Workshops.tsx`, `frontend/src/songCourse.ts`. Mốc cũ có 35 bài, 10 cặp A/B. Lập bảng đủ từng bài, mục tiêu, yếu tố thay đổi, yếu tố giữ cố định, cách kiểm MIDI/WAV và tình trạng duyệt. Rà cả liên kết từ 10 chặng làm bài. Chỉ dùng lại mẫu khi mục tiêu nghe phù hợp.

| Lỗi | Điều kiện sửa |
|---|---|
| rnb-nine và rnb-double phát cùng mẫu hỏi đáp | Dm7 D–F–A–C so với Dm9 thêm E phía trên. Bài vocal dùng hai lượt hát độc lập có quyền hoặc bài tự thu A/B có hướng dẫn. Không giả giọng thu đúp bằng sao chép file. |
| rnb-groove và rnb-pocket phát cùng mẫu bass | Bài hat chỉ thay velocity nốt chẵn, giữ onset và bass. Bài bass dịch 25 ms, giữ kick và hat. |
| Mẫu khác chỉ liên quan gián tiếp | Thay bằng mẫu đúng, hoặc ghi rõ bài tự làm và ẩn nút minh họa dễ gây hiểu sai. Không tính bài chưa có minh họa là đã duyệt. |

Đối chiếu MIDI xuất lại, tốc độ, trường độ, âm thanh phát được, tránh clipping, cân mức phù hợp kỹ năng và thử nghe giấu nhãn. Kiểm tra thu hồi nguồn, tải lỗi và đổi bài khi đang phát. Mở test lỗi hội thoại ở 5.2 từ mốc này và hoàn tất chúng tại 5.2.

### Cấu hình suy luận dùng chung

Kiểm tra `api/main.py`, `api/coaching.py`, `coach/tutor.py`, `api/lesson_plan.py`, `coach/runtime40.py` và công cụ benchmark. Mốc cũ cố định qwen2.5:0.5b và có hai chỗ tạo LocalOllama(cpu_only=True), dẫn tới num_gpu bằng 0.

- Tách chế độ ngoại tuyến FTS5, bật model local, lựa chọn model và thiết bị. Khi bật local cho phép Auto mặc định hoặc CPU theo lựa chọn. Auto để runtime quyết định, không ép num_gpu bằng 0. Một nơi quản lý cấu hình cho UI, API, CLI và benchmark. Tôn trọng lựa chọn offline và phiên bản cũ.
- Hiện model yêu cầu, model thực chạy, phân bổ CPU/GPU nếu xác minh được, lý do fallback và cách khôi phục. Ghi “chưa đo” khi thiếu tín hiệu. Không tự kéo model trên mỗi request. Giữ cơ chế hủy theo request, giới hạn đồng thời và loại phản hồi cũ.
- Test Ollama vắng, model thiếu, GPU thiếu bộ nhớ, CPU cưỡng bức, tự động, hai tab, hủy ASGI thật, yêu cầu kế tiếp, mất mạng và khởi động lại. Phân biệt đóng socket với giải phóng GPU. Giữ UI dùng được khi chỉ có FTS5.

## 5.1 · Đo model trên máy đích trước khi chọn

Mở rộng `tools/provider40.py` hoặc tạo bộ chạy tương thích. So cùng câu hỏi, dữ liệu, prompt, giới hạn ngữ cảnh, đầu ra và seed khi hỗ trợ. Giữ cấu hình mặc định cũ làm đối chứng. Xác minh tag thực có và ghi digest, giấy phép, dung lượng, tham số, phiên bản runtime. Nếu không đủ bộ nhớ thì báo rõ và chạy cấu hình nhỏ hơn.

| Thử nghiệm | Mục đích |
|---|---|
| FTS5 thuần, Qwen2.5 0.5B CPU | Đo mốc 4.0 và chi phí khi bật model |
| Qwen3 4B Instruct 2507 Q4_K_M, ưu tiên tag `qwen3:4b-instruct-2507-q4_K_M` nếu có | Ứng viên mặc định gọn nhẹ |
| Qwen3 8B Q4, kiểm tra chính xác lượng tử hóa trước khi so | Đo lợi ích so với 4B khi chạy cùng ứng dụng PC |
| Cùng model thắng, lần lượt tắt/bật MiniLM | Tách đóng góp truy xuất khỏi model sinh câu trả lời |

- Dùng `ollama list`, `ollama ps`, `nvidia-smi` khi có. Quan sát lúc đang xử lý. Báo lượt đầu, p50/p95 sau làm nóng, RAM/VRAM nền và đỉnh, tỷ lệ chia tải, số gọi thật, lỗi, hủy và fallback. Tách thời lượng tải, suy luận, truy xuất. Chỉ so hiệu năng trên cùng điều kiện. Không yêu cầu 100% GPU.
- Tạo bộ mở tối thiểu 60 yêu cầu tiếng Việt và 20 hội thoại nhiều lượt có tiêu chí chấm cố định. Bao phủ FL Studio, kiến thức nhạc, giới hạn dữ liệu đo, 5 dòng nhạc, truy vấn mơ hồ và điều chỉnh thông số. Cho model xử lý cùng tác vụ có cấu trúc trong một phép đo riêng, vì nhiều luồng 4.0 bỏ qua LLM. Chạy lại so sánh đầu cuối sau 5.2 và 5.5.
- Chỉ đề xuất đổi mặc định khi kiểm thử nội dung tốt hơn đối chứng và thời gian đáp ứng phù hợp trên máy thật. Ưu tiên bản nhỏ nếu tương đương. Không chọn theo số tham số. Có nút trở lại cấu hình trước, không tải nhiều model đồng thời trên RTX 5060.

## 5.2 · Hiểu yêu cầu trước khi soạn câu trả lời

Rà `coach/studio_task.py`, `api/studio_task.py`, `api/turn36.py`, `api/coaching.py`, `frontend/src/MixCoach.tsx`. Chuyển từ luật khớp nguyên câu sang nhận diện có cấu trúc. Khi người học bật AI, cho model tham gia hiểu câu tự nhiên trước khi chọn bài hoặc chốt câu trả lời. Dùng parser nhạc lý kiểm tra kết quả và làm dự phòng offline. Đừng chỉ dùng LLM để viết lại lời giải đã chọn sai.

1. Định nghĩa schema có phiên bản cho intent, DAW, thể loại, giọng và mode, số ô, nhịp, BPM, kỹ năng, đối tượng MIDI/audio, thao tác, thông tin còn thiếu, phần cần giữ hoặc thay đổi. Tách giá trị rõ ràng, suy đoán và chưa biết. Bảo toàn dấu âm nhạc, hỗ trợ tiếng Việt thiếu dấu, viết tắt và cách nói xen tiếng Anh.
2. Model chỉ được đề xuất thao tác trong danh sách cho phép. Xác thực schema, kiểm tra miền giá trị, chống chỉ thị chèn trong tài liệu, giới hạn thời gian và số lần gọi. Không thực thi chuỗi lệnh từ model. Công cụ nhạc lý tính nốt, hợp âm, cao độ, thời gian và MIDI. DSP tính số đo. Hướng dẫn dựa vào dữ liệu đã kiểm tra. Khi thiếu căn cứ, hỏi đúng một câu làm rõ.
3. Chỉ thay thuộc tính vừa được yêu cầu. Hủy, sửa lời, chuyển chủ đề, quay lại, xóa phiên, đổi dự án và đổi tệp phải hoạt động. Lượt mơ hồ không xóa vòng đang làm. Tách mục tiêu sáng tác khỏi câu hỏi kiến thức hoặc hướng dẫn thao tác.
4. UI hiển thị giọng, tempo, số ô và lựa chọn nghe thử ngắn gọn. Luôn nhất quán giữa văn bản, trạng thái, nốt, nhãn và thời lượng. Ở tempo cố định 4/4, số giây lý thuyết bằng số ô × 240 / BPM. Nếu vượt giới hạn phát, nói rõ phần trích và giữ nguyên yêu cầu gốc. Hỗ trợ đường vào cả 5 lộ trình, truyền lựa chọn sang dự án mới khi người dùng xác nhận.

**Ca bắt buộc ở API và trình duyệt**. Các câu nối bắt đầu độc lập từ R&B 4 ô, Rê thứ, 88 BPM, sau đó kiểm thêm chuỗi liên tiếp.

| Câu người học | Kỳ vọng có thể kiểm tra |
|---|---|
| Viết vòng hợp âm R&B 4 ô nhịp giọng Dm ở 85 BPM | D minor, 85, 4. Không tự đổi sang Am. |
| Viết vòng hợp âm Neo Soul ở giọng Dm 8 bars | D minor và 8 ô bất kể vị trí Dm |
| Viết vòng hợp âm R&B 4 ô nhịp ở giọng Fa thăng thứ | F♯ minor, hoặc hỏi xác nhận nếu thiếu khả năng. Không dạy nhịp 3/4. |
| Gợi ý vòng hợp âm R&B 4 ô nhịp giọng Rê thứ, 90bpm | Văn bản, trạng thái và mẫu đều 90 BPM |
| Viết vòng hợp âm Pop 8 ô ở Đô trưởng | Đúng mode trưởng, 8 ô. Hướng dẫn thực hành theo từng ô. |
| Chuyển sang giọng Mi thứ giúp mình | E minor, giữ 4 ô và 88 BPM |
| Cho mình tăng lên 8 ô nhé → Cho em nghe thử với | Giữ Rê thứ và 88 BPM, phát hai mẫu 8 ô |
| đổi tempo xuống 80 BPM | Đổi vòng thành 80 BPM. Phân biệt với “Cách dùng Tap Tempo trong FL?” |
| Vì sao lại chọn những hợp âm này? | Giải thích các hợp âm vừa đưa và chỉ ra điều nên nghe |
| Em muốn làm bài Trap từ đầu đến cuối | Mở đúng hành trình Trap. Thử riêng Pop Ballad, Modern Pop, Neo-Soul và Pop R&B. |

Thêm ca phủ định, giọng giáng, hợp âm Dm7 khác giọng Dm, 3/4 và 6/8 thực sự, yêu cầu sửa nhiều tham số, 0/129 ô, tập tin thiếu, Trap nửa tốc độ, đổi qua trống rồi quay lại. Giữ 12 ca gốc trong `tests/requests351.json`, 48 ca gồm cả biến thể và hội thoại 3.6. Chấm đúng trạng thái và kết quả, không chỉ dò từ khóa. Dùng mock để kiểm soát lỗi và tách lần chạy model thật. Ca bắt buộc phải đạt trước khi quảng bá đã sửa.

## 5.3 · Kho kiến thức và bộ dữ liệu trước khi train

### Hai luồng độc lập

**Kho bài giảng RAG.** Kiểm kê 510 bản ghi mốc cũ, phân biệt bản ghi, URL, mục, bài tập và mẫu nghe. Tận dụng `coach/knowledge.py`, `coach/hybrid.py` và `tools/coach_kb.py`. Đối chiếu tài liệu gốc theo thao tác, phiên bản và DAW. Ưu tiên Image-Line cho FL Studio, tài liệu kỹ thuật của nhà sản xuất, giáo trình công khai có tác giả, nghiên cứu gốc và ví dụ âm nhạc do dự án tự soạn. Tách thông số kiểm chứng được với kinh nghiệm phối khí. Kiểm nguồn và quyền cho từng mục, không tự gán quyền vì trang xem được miễn phí.

- Triển khai thu thập có giới hạn, chạy một đợt nhập thật các mục được phép, có cache, resume, chống trùng, log lỗi và rollback chỉ mục. Nếu bị giới hạn mạng, dùng dữ liệu hiện có, ví dụ tự soạn và ghi chính xác số mục chưa xác minh. Không vượt đăng nhập, trả phí hoặc hạn chế của nguồn. Video, mạng xã hội, khóa học mua và bài nhạc thương mại chỉ lưu liên kết cùng metadata được phép nếu thiếu quyền sử dụng nội dung.
- Mỗi mục có ID, section, URL hoặc nguồn gốc nội bộ, tác giả, ngày kiểm tra, phiên bản, ngôn ngữ, mục tiêu, phạm vi, bằng chứng, giới hạn, quyền hiển thị, truy xuất, huấn luyện và trạng thái thu hồi. Nguồn phải hỗ trợ đúng phát biểu. Kiểm lại nguồn khi đọc và phát lại, chống lỗi trùng ID khác section.
- So FTS5, đa ngôn ngữ, kết hợp và xếp lại trên tập phát triển. Đo nguồn chính, top 3, MRR@5, nguồn đúng nhưng trả lời lệch, không nguồn, mức phù hợp của phát biểu, câu cần hỏi lại và độ trễ. Câu không có tài liệu phù hợp phải được nhận diện. Không đo chất lượng dạy bằng số bản ghi.

**Kho train.** Mở rộng có tương thích `tools/prepare40.py`, giữ cấu trúc Candidate và Permission hoặc cung cấp migration có test. Thiết lập pipeline thô → cách ly → làm sạch → kiểm quyền → chống trùng → chia tập → duyệt → đóng băng → xuất. Mỗi đầu vào đều phải có kết quả, kể cả hàng bị loại. Xử lý quyền của mọi nguồn phụ và kiểm lại lúc xuất, lúc train và khi sử dụng model.

- Thực sự tạo đợt đầu **300–500 ứng viên** tự soạn hoặc có quyền, với mục tiêu 300 mẫu đa dạng trước khi mở rộng. Đề xuất phân bổ 60 hiểu yêu cầu FL Studio, 60 nhạc lý và hòa âm, 60 sản xuất theo 5 dòng nhạc, 40 mix/master, 40 sửa bài có bằng chứng, 40 hội thoại nhiều lượt và nhận biết giới hạn. Mở rộng R&B hiện đại, Alternative R&B, Neo-Soul, Pop R&B, Trap, V-Pop, C-Pop, Ballad và Pop hiện đại theo nhu cầu học. Không nhân bản bằng đổi giọng, đổi tên hay thay vài từ để đủ số. Nếu thiếu mẫu đạt chất lượng, báo số thật và khoảng trống.
- Tạo ít nhất một lô MIDI và tín hiệu kiểm thử tự tổng hợp có thông số biết trước, bản A, bản sửa B, lý do, phép đo đối chứng, trường hợp sáng tạo hợp lệ. Chỉ đưa đặc trưng đã xác minh vào dữ liệu text cho bài nhận xét. Mẫu hội thoại có mục tiêu, trình độ, ngữ cảnh, câu hỏi, câu trả lời, thao tác FL, cách tự nghe, giới hạn và đánh giá. Dữ liệu do AI sinh phải ghi rõ xuất xứ và chờ duyệt. Không tự ký thay giáo viên.
- Tách quyền xem, RAG, train, chuyển dữ liệu ra máy khác và phát hành. Dùng mã ẩn danh, kiểm PII và quyền rút lại. Tách train/dev/test theo nhóm liên thông tác giả, tác phẩm, dự án, bài, nguồn, biến thể, nội dung gần trùng. Mục tiêu 80/10/10 khi đủ nhóm. Nếu thiếu nhóm, báo thiếu. Không bịa nhiều tác giả hay nới điều kiện. Cấm dùng câu khóa, nhãn khóa, đoạn chat riêng hoặc dữ liệu học viên mặc định làm train. Cấm dùng test để chọn model.
- Tạo công cụ duyệt trên PC hoặc báo cáo HTML cục bộ kèm CLI nhập quyết định, lý do, vai trò, ngày, phiên bản và dấu vết thay đổi. Phân biệt kiểm tự động, duyệt chuyên môn và đồng ý của chủ dữ liệu. Thiếu bằng chứng thì cách ly. Khi rút quyền, loại khỏi chỉ mục, chặn xuất lại, đánh dấu dataset, adapter và bản triển khai bị ảnh hưởng, quay về bản sạch.
- Xuất manifest có phiên bản, checksum, báo cáo phân bố, lỗi và nguồn. Xuất JSONL huấn luyện chỉ từ dữ liệu được phép và duyệt đủ. Không để trường đáp án, nhận xét sau chấm hoặc dữ liệu tương lai lọt vào đầu vào. Nếu không có mẫu hợp lệ, báo `eligible=0`, chặn export chính thức và vẫn hoàn thiện diễn tập 5.4–5.5.

### Đánh giá truy xuất có đối chứng

Ở 4.0, hai lượt trên cùng 150 câu khóa có Hit@1, Hit@3, MRR@5 và số nguồn chính đúng lần lượt là 128/150, 140/150, 0,8911, 126/150 cho cấu hình chung và 126/150, 139/150, 0,8811, 124/150 khi chỉ định FL Studio. Hai lượt đều FAIL. Giữ ngưỡng Hit@1 ≥85%, Hit@3 ≥92%, MRR@5 ≥0,90, mã nguồn hợp lệ và phát lại không sai lệch. Chạy riêng hai lượt. Giữ nguyên nhãn, checksum và mã chấm khóa. Chỉ xem tổng hợp, không mở câu hoặc đáp án khóa để tối ưu. Chốt cấu hình trên dev trước khi đo. Không lặp tối ưu theo điểm khóa. Tạo thêm bộ FL độc lập chờ người thật kiểm, ghi rõ chưa có đánh giá độc lập cho tới khi có bằng chứng.

## 5.4 · Hoàn thiện hệ thống train tại máy

Triển khai trong môi trường ML riêng. Ưu tiên Python phù hợp, PyTorch, Transformers, PEFT, TRL và backend lượng tử hóa tương thích. Cân nhắc Unsloth nếu hỗ trợ cấu hình thực tế. Kiểm tra tài liệu chính thức và khóa phiên bản đã thử cùng nhau, nhất là RTX 50, CUDA, Windows, Linux và WSL2 nếu có. Không bắt ứng dụng học cài thư viện train. Không tự sửa WSL, Docker hay driver.

**Giao diện vận hành đề xuất.** Tạo CLI `python -m tools.train5` hoặc hợp nhất với công cụ hiện có và lưu bảng lệnh tương đương. Các lệnh dưới đây là hợp đồng cần triển khai, chưa phải tính năng sẵn có. Có `--help`, cấu hình mẫu, mã thoát và báo cáo JSON. Mọi lần chạy tạo thư mục mới, không ghi đè dữ liệu gốc.

| Lệnh con | Bắt buộc thực hiện |
|---|---|
| doctor | Kiểm phiên bản, dung lượng đĩa, RAM, VRAM trống, CUDA, phép toán GPU nhỏ, quyền ghi, tính tương thích và model khả dụng |
| prepare, audit, export | Kiểm schema, quyền, trùng, rò rỉ và split. Chặn bằng mã thoát khác 0 khi thiếu điều kiện. Không dựa riêng vào mã thoát của prepare40 cũ. |
| dry-run | Nạp tokenizer và chat template, kiểm token, mask, chiều dài, số bước, batch, bộ nhớ dự kiến và mẫu bị cắt |
| smoke, fit, resume | Phân biệt diễn tập fixture với train dữ liệu đã duyệt. Có seed, checkpoint, giới hạn bước, khôi phục và dừng sạch. |
| evaluate, compare | Cùng tập dev và thiết lập cho bản gốc với adapter. Báo theo tác vụ và theo thể loại. |
| package, verify, rollback | Đóng gói cục bộ, kiểm đúng model gốc, nạp lại, thử suy luận, khôi phục bản trước |
| readiness | Xuất tình trạng sẵn sàng, trở ngại, dự toán và việc tiếp theo. Tuyệt đối không kết nối nhà cung cấp GPU. |

- Tạo profile CPU tiny, RTX 5060 8 GB và máy Linux giả định RTX 3090/4090 24 GB cho bước sau. Profile máy thuê chỉ là cấu hình. Với local thử micro-batch 1, sequence ngắn, gradient accumulation, gradient checkpointing, QLoRA 4-bit khi backend hỗ trợ. Theo dõi nhiệt độ, VRAM đỉnh, OOM và lỗi số học. Hạ cấu hình có ghi nhận hoặc dừng sạch, không thử vô hạn.
- Chọn checkpoint nền train được, đúng kiến trúc, revision, tokenizer, template và quyền. Phân biệt checkpoint train với model Ollama đã lượng tử hóa. Không ghép adapter lên model khác dù cùng số tham số. Không mặc định bản Instruct 4B và bản 8B có chung template.
- Tách tác vụ hiểu yêu cầu dạng JSON khỏi trả lời sư phạm. Chỉ tính loss phần trợ lý mong muốn, kiểm token đặc biệt, padding, nhãn rỗng, cắt mất đáp án và rò rỉ qua đóng gói. Dữ liệu nhận xét chỉ gồm số đo và thông tin thực có lúc dự đoán. Log tổng hợp, không log lời riêng tư.
- Ghi base ID/revision, adapter config, seed, checksum dataset, lockfile, phiên bản trainer, bước tối ưu, lượng token, loss, bộ nhớ, thời gian và trạng thái kết thúc. Checkpoint có optimizer, scheduler, RNG và vị trí dữ liệu cần thiết để tiếp tục. Test dừng đột ngột, lỗi ghi, checksum sai, hết dung lượng mô phỏng, trùng ID, đổi model, thiếu split, thu hồi quyền và lệnh dùng nhầm tập khóa.
- Hỗ trợ lưu adapter độc lập. Nếu đích là Ollama, xác minh hỗ trợ đúng kiến trúc trước khi chuyển đổi. So bản trước và sau merge/lượng tử hóa trên dev. Có đường chạy PEFT local riêng nếu chưa hỗ trợ. Giữ model gốc nguyên vẹn. Chỉ nạp artifact đã kiểm tra nguồn và checksum, không chạy mã tùy ý từ checkpoint.

## 5.5 · Diễn tập thật trước khi thuê GPU

**Bắt buộc chạy tối thiểu một vòng học thật trên dữ liệu thử nghiệm tự tạo, tách biệt hoàn toàn với dữ liệu sản phẩm.** Khi thiếu model lớn, dùng mô hình causal LM rất nhỏ khởi tạo tại máy và LoRA CPU để kiểm đường đi. Không gọi đó là QLoRA GPU hay bằng chứng Coach giỏi hơn. Thiếu thư viện thì thử môi trường riêng phù hợp, báo đúng chỗ bị chặn nếu vẫn không chạy được.

1. Sinh fixture nhân tạo riêng chỉ cho test, không ghi giả grant hoặc chữ ký duyệt. Namespace, thư mục, model ID và manifest tách khỏi sản phẩm. Kiểm thử rằng fixture bị chặn khi xuất bản hoặc làm model mặc định.
2. Chạy baseline, học ít nhất 10 bước tối ưu, đo loss hữu hạn và xác nhận trọng số adapter đổi còn base đóng băng. Dừng ở giữa, lưu checkpoint, khởi động tiến trình mới, tiếp tục tới bước đích. So với chạy liền mạch bằng seed cố định và dung sai có lý do. Kiểm nạp lại cùng đầu vào, rollback và sai revision bị từ chối.
3. Thử QLoRA ngắn trên RTX 5060 với checkpoint phù hợp khi phần cứng, dung lượng và quyền cho phép. Đo bằng PyTorch, không suy ra khả năng train từ Ollama. Tránh chạy đồng thời model nặng với ứng dụng âm nhạc. Nếu thiếu GPU phù hợp, vẫn chạy CPU, ghi rõ phần CUDA chưa kiểm.
4. Nếu có lô thật đủ duyệt, thực hiện pilot cục bộ giới hạn trên train/dev, so bản chưa tinh chỉnh, RAG đơn thuần, model gốc + RAG, adapter + cùng RAG. Chấm nhận diện đúng, giải thích có căn cứ, hành động FL Studio, biết hỏi lại, không bịa số đo, chất lượng tiếng Việt và chi phí tài nguyên. Giữ riêng test cuối. Không tự thay mặc định khi chỉ thấy loss giảm.
5. Chạy thử gói trong thư mục sạch hoặc Linux/WSL2 sẵn có. Kiểm chuẩn bị môi trường, nạp dữ liệu, resume, lưu, tải lại và chạy không mạng sau khi chuẩn bị phụ thuộc. Nếu chưa chạy Linux thì ghi NOT_RUN. Tạo bộ cấu hình tái lập cho máy thuê tương lai, manifest tối thiểu, lockfile, hướng dẫn nhập và thu hồi artifact. Dùng danh sách tệp được phép, loại secrets, dữ liệu riêng, file raw, dev/test khóa, adapter chưa duyệt và mã nguồn không cần thiết. Không chuyển ra ngoài.

### Báo cáo trước thuê

Tạo `docs/coach-roadmap/v5/GPU-READINESS.md` và báo cáo máy đọc được. Phân biệt từng kết luận sau, kèm bằng chứng, điều còn thiếu và chi phí thực tế đã dùng.

| Trạng thái | Điều kiện |
|---|---|
| PIPELINE_VERIFIED | Vòng train, checkpoint, resume, reload và rollback có số đo thật |
| LOCAL_QLORA_VERIFIED | Đã chạy QLoRA thật bằng CUDA và kiểm tra adapter |
| DATA_READY | Lô đủ quyền, đã duyệt, chia tập hợp lệ, không rò rỉ và có manifest |
| RENTAL_PACKAGE_READY | Có DATA_READY, quyền chuyển tới môi trường dự kiến, kiểm gói sạch, cấu hình đích, kế hoạch resume, giới hạn chi phí và kết quả diễn tập Linux tương thích |
| MODEL_ACCEPTED | Có cải thiện trên đánh giá tách biệt, không hồi quy lỗi nghiêm trọng, đã kiểm bản triển khai và người duyệt thật xác nhận |

Từng dòng có thể FAIL, BLOCKED hoặc NOT_RUN. Nêu rõ điều chưa kiểm được trên GPU đích. Sẵn sàng kỹ thuật không cấp quyền thuê. Không xuất gói dữ liệu thật nếu thiếu quyền, chỉ tạo mẫu rỗng và hướng dẫn.

- Tách ngân sách hiện tại 0 đồng khỏi kịch bản tham khảo tương lai 100.000 đồng. Lập bảng đầu vào chỉnh được cho 3090 và 4090 24 GB, giá USD/giờ, tỷ giá, phí lưu trữ, truyền dữ liệu, thanh toán, thời gian khởi tạo, tải, train, đánh giá, lưu và dự phòng 20%. Để trống giá chưa xác minh, ghi ngày và nguồn khi có giá. Tính chi phí toàn phiên và số giờ tối đa trong ngân sách. Không biến giá ví dụ thành báo giá.
- Ước lượng số bước từ token thực sau xử lý và cấu hình. Chỉ tính thời gian theo throughput đo cùng loại máy hoặc kịch bản giả định ghi rõ. Không suy tốc độ 4090 từ 5060 như số đo thật. Có hướng dẫn tương lai về hạn mức cứng, dừng khi hết thời gian, xác minh checkpoint trước khi hủy máy và kiểm tra lưu trữ còn tính tiền. Không thực thi bất kỳ thao tác thuê nào.

## 5.6 · Chấm MIDI, WAV và stems có bằng chứng

Mở rộng `api/review.py`, `coach/studio_review.py`, `frontend/src/StudioReview.tsx`, `frontend/src/submissionMetrics.ts`, `tests/test_review39.py` và `tools/pilot39.py`. Giữ DSP độc lập với UI và LLM. LLM chỉ diễn giải kết quả công cụ và gợi ý thử nghiệm nghe. Không kết luận đã nghe tệp nếu chỉ có văn bản hoặc MIDI.

| Nhóm | Kiểm chứng |
|---|---|
| Groove và so hai MIDI | Vị trí nốt, lệch ms, swing, lane, tempo map, pickup, pedal, nốt thiếu hoặc thừa. Không áp số chỉ nhịp xuất hiện muộn cho toàn bài. |
| Hòa âm, voicing, melody | Nốt thực vang, khoảng bè, nốt chung, cents khi có cao độ đơn đáng tin. Cho phép đảo, mượn hợp âm, luyến và chủ ý ngoài giọng. |
| Kick–808, vocal–backing | Stem cùng mốc, kênh, sample rate, độ dài, đoạn chồng phổ. Phân biệt trùng phổ với che tiếng nghe được. Thiếu stem thì nêu giới hạn. |
| Bố cục, mix, bản xuất | Chọn đúng verse/hook, so cùng mức, đỉnh, mono, khoảng lặng và đuôi. Ghi rõ phương pháp đo, không gọi RMS là LUFS, không lấy âm lượng làm thước đo độ hay. |

- Mỗi phản hồi có một ưu tiên sửa, mốc thời gian hoặc ô/phách, bằng chứng kèm đơn vị, giới hạn, thao tác trong FL Studio, cách nghe lại A/B và thử nộp lần hai. Cho phát đúng vùng, chọn Giữ A, Giữ B hoặc Chưa rõ. Không dùng điểm tổng tùy tiện. Chỉ so khi cùng mục tiêu, phiên bản thuật toán và thiết lập.
- Giữ 42 ca phân tích gốc, thêm bài đúng, lỗi có kiểm soát, sáng tạo hợp lệ, im lặng, clipping, sai phase, lệch mốc, đổi nhịp tại tick 1920, số chỉ nhịp mâu thuẫn và tệp hỏng. Dùng giá trị kỳ vọng tính độc lập với hàm sản phẩm. Đảm bảo từ chối bài không đủ điều kiện trước khi lưu điểm.
- Chuẩn bị quy trình pilot cho 12 bài thật có đồng ý, bộ nghe mù, phiếu giáo viên và học viên, so sánh trước/sau. Chỉ chạy với dữ liệu và người duyệt thực có. Nếu chưa có, ghi 0/12 và giữ beta. Không đổi số ca tổng hợp thành số bài thật.

## 5.7 · Giáo viên cá nhân và nghiệm thu PC

- Khi học viên đồng ý, ghi tại máy mục tiêu, trình độ, thể loại, nhược điểm có bằng chứng, điều đã thử, tiến bộ và ngày ôn. Cho xem, sửa, xóa, tắt nhớ và tách hồ sơ. Không tự lưu nguyên hội thoại hoặc tệp. Kiểm cả khi đổi tab, mở lại hôm sau, xóa và quay lại bài cũ. Không tự chuyển lịch sử thành dữ liệu train.
- Điều chỉnh bài tiếp theo theo nhiều lần luyện và giải thích vì sao. Ví dụ học viên đã sửa lệch kick thì kiểm lại bằng vòng mới trước khi tăng độ khó. Một lần đúng, bấm đã đọc, bỏ qua hoặc nhận XP không đủ chứng minh thành thạo. Cho chọn bài dễ hơn, nghe lại, học sâu, ôn ngày mai hoặc sửa mục tiêu.
- Tích hợp đủ 10 chặng từ ý tưởng, hợp âm, groove, bass, hook, bố cục, vocal/lead, mix, xuất file tới tổng kết. Chạy cả có lời và instrumental, từ dự án trống, loop, MIDI hoặc vocal. Gợi ý FL Studio phù hợp phiên bản khi biết. Luôn nói rõ sổ học không lưu được FLP. Phân biệt bản học mô phỏng với xuất WAV từ FL Studio thật.
- Thử hành trình người mới từ “em chưa biết gì” đến chọn thể loại, nghe bài, hỏi tiếp, tải MIDI, nộp bài, sửa lần hai, lưu, mở lại hôm sau và nhận bài ôn. Thử tiếp một phiên mất Ollama và một phiên chưa cấu hình MiniLM. Kiểm giao diện sau khi xóa hồ sơ, khởi động lại và rollback. Giữ bản dùng được ngoại tuyến cho người không cài ML.

## Quy trình kiểm thử PC và lệnh tham khảo

App ở mốc 4.0 dùng Python 3.11. Kiểm tra lockfile và hướng dẫn cài trong repo, giữ môi trường app tách khỏi ML. Chạy tại thư mục gốc bằng PowerShell. Dùng đường dẫn thực khi cấu trúc thay đổi. Các lệnh sau dùng công cụ đã có ở 4.0, thay nhãn theo mốc. Đọc mã thoát ngay sau từng lệnh và ghi riêng, vì runner dừng ở lỗi đầu trong mỗi nhóm. Nếu tạo runner 5.x, duy trì tương thích và kiểm lại mọi đường dẫn, biến môi trường, import MODEL và điều kiện cô lập preview.

```powershell
git status -sb
git log -3 --oneline
git branch --show-current
$py = Join-Path (Get-Location) '.venv\Scripts\python.exe'
& $py --version
node --version
npm --version
& $py -m tools.road40 5.0 regression python tests/test_requests351.py tests/test_dialogue36.py tests/test_meter351.py tests/test_song38.py tests/test_labs37.py tests/test_review39.py tests/test_prepare40.py tests/test_runtime40.py
& $py -m tools.road40 5.0 frontend web,diff
& $py -m tools.road40 5.0 desktop edge coach351.spec.ts conversation36.spec.ts song38.spec.ts workshops37.spec.ts novice40.spec.ts recovery.spec.ts
& $py -m tools.road40 5.0 smoke probe tools.preview40
```

- **Mỗi mốc** chạy test mới của mốc và test cũ bị ảnh hưởng, lint, typecheck, unit, build, kiểm tra diff, preview, E2E PC tương ứng và xem ảnh các trạng thái lỗi. Dùng Edge làm đích trên Windows. Nếu chỉ có Chromium, báo môi trường và phần Windows còn thiếu. Không đánh dấu kiểm phần cứng bằng mock. Kiểm UI ở 1280×720, 1366×768, 1440×900, 1536×864 và 1920×1080, zoom 100% và 125% khi có thể. Xác nhận focus, tương phản, không cuộn ngang, nội dung không bị che, phản hồi đầu tiên nhìn thấy và phát/dừng không chồng âm.
- **5.0, 5.2, 5.5 và 5.7** chạy toàn bộ backend và E2E PC, kiểm đồng thời hai tab, restart, hủy, tắt model, mở lại hồ sơ, lưu và rollback. Dùng ca development cho vòng lặp thường xuyên. Khi đã khóa ứng viên cuối, chạy riêng từng phép đánh giá held và heldFL, không mở dữ liệu khóa để dò lỗi.
- **5.3–5.5** chạy kiểm schema, quyền, tách tập, thu hồi, tính tái lập và bộ kiểm ML riêng. Đặt biến môi trường trước khi import module có đường dẫn mặc định. Kiểm các lệnh không đụng thư viện người học. Thử cài mới từ checkout sạch có đường dẫn chứa khoảng trắng, không phụ thuộc file untracked.

```powershell
& $py -m tools.road40 5.7 backend catalog,python
& $py -m tools.road40 5.7 ui web,diff
& $py -m tools.road40 5.7 pc edge
& $py -m tools.road40 5.7 preview probe tools.preview40
& $py -m tools.road40 5.7 dev-general dev
& $py -m tools.road40 5.7 dev-fl devFL
# Chỉ chạy sau khi đã khóa cấu hình cuối
& $py -m tools.road40 5.7 final-general held
& $py -m tools.road40 5.7 final-fl heldFL
git diff --check
git status -sb
```

## Bàn giao và quyết định cuối

- Bàn giao code đang chạy, test hồi quy, tài liệu kiến trúc, lệnh khởi động PC đã kiểm chứng, cấu hình ví dụ an toàn, hướng dẫn chọn model và phục hồi bản cũ. Xác minh `start-v2.cmd` trên Windows hoặc ghi rõ giới hạn. Dừng đúng tiến trình kiểm thử tự tạo. Không tắt ứng dụng đã chạy từ trước.
- Cung cấp báo cáo chất lượng theo 5.0–5.7, bảng từng lỗi có bằng chứng trước và sau, 35 bài nghe, bảng so model, báo cáo truy xuất, thống kê ứng viên → bị loại → chờ duyệt → được phép → thực sự dùng, tập train/dev/test, hướng dẫn duyệt và báo cáo sẵn sàng GPU. Lệnh nào mô tả đã chạy phải có log tương ứng. Bằng chứng chỉ chứa dữ liệu kiểm thử được phép.
- Ghi rõ tình trạng riêng của phần mềm, mô hình và thẩm định giảng dạy. Thiếu xác nhận người thật cho 35 bài, pilot 12 bài, xuất FL Studio thực hoặc ngưỡng truy xuất thì giữ beta. Không tuyên bố thay thế giảng viên, sẵn sàng sản xuất hay đủ điều kiện thuê khi thiếu bằng chứng.
- Báo cáo cuối cho chủ dự án bằng tiếng Việt ngắn gọn, nêu SHA, cách mở app, tiến độ từng mốc, số ca đạt/trượt/chưa chạy, lỗi còn lại, kết quả trên RTX 5060, có train thật hay chỉ diễn tập, tổng chi phí ngoài máy và quyết định **chưa thuê** hoặc **đã đủ điều kiện kỹ thuật để cân nhắc thuê**. Kèm đường dẫn tới NEXT để phiên Codex sau có thể tiếp tục. Không đề nghị người dùng tự làm các việc kỹ thuật còn có thể hoàn thành trong môi trường hiện tại.

**Bắt đầu ngay bằng kiểm tra nhánh, bảo toàn công việc hiện tại và viết test tái hiện mất ghi chú ở 5.0. Tiếp tục cho tới khi đã xử lý hết mọi phần có thể thực hiện của 5.7.**
