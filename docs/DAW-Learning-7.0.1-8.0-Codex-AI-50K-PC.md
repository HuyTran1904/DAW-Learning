# DAW Learning 7.0.1 → 8.0 • Lệnh triển khai cho Codex trong VS Code

## Bắt đầu ngay

Bạn phụ trách mã nguồn, chất lượng sản phẩm và kiểm thử DAW Learning trên PC. Đọc toàn bộ file này, kiểm tra Git và ứng dụng thật, sau đó **bắt đầu tái hiện lỗi và viết code ở 7.0.1**. Triển khai lần lượt đến 8.0. Trực tiếp sửa backend, frontend và công cụ dữ liệu, chạy ứng dụng, đo kết quả, sửa lỗi rồi bàn giao bằng tiếng Việt. Không kết thúc sau khi viết kế hoạch, tạo khung, tạo mock hoặc xong một mốc nếu còn việc được phép làm.

**Kết quả người học cần thấy.** Trong cùng một buổi, người mới hỏi bằng tiếng Việt, nghe đúng ví dụ, thực hành trong FL Studio, nộp bài, nghe lại đúng chỗ có vấn đề, sửa một chi tiết và nộp lại. Coach chỉ ra điều đã tốt lên, điều còn cần sửa và căn cứ cho nhận xét. Học viên luôn kiểm tra lại được bằng tai, MIDI hoặc phép đo.

**Kết quả kỹ thuật cần chứng minh.** Model thật chạy cục bộ, có đầu ra được dùng trong ứng dụng và có phép so sánh với đường ngoại tuyến. Việc chuẩn bị 50.000 mẫu train tiến hành đồng thời với sửa sản phẩm. Giữ ngân sách dịch vụ ngoài ở 0 đồng. Chưa thuê GPU, chưa huấn luyện sản xuất, chưa chuyển kho riêng lên bất cứ máy nào khác.

| Mốc | Bàn giao có thể kiểm chứng |
|---|---|
| 7.0.1 | Khóa lỗi 7.0 bằng test, sửa phủ định, hợp âm, phản hồi nộp lại và thứ tự build |
| 7.1 | Kết nối Ollama thật đến giao diện, đo đường gọi và phục hồi khi model lỗi |
| 7.2 | Hội thoại nhiều lượt có AI hỗ trợ và cơ chế ngăn sửa trái ý người học |
| 7.3 | RAG có kiểm chứng nguồn từng phát biểu và kiểm thử truy vấn mới |
| 7.4 | Bài nghe âm nhạc khớp với ký hiệu, MIDI và WAV |
| 7.5 | Ba bộ tiêu chí chấm riêng cho R&B, Trap, Modern Pop |
| 7.6 | AI giải thích phản hồi, hướng dẫn sửa, so lần nộp lại và ôn |
| 7.7 | Hoàn thiện lô đầu 100 mẫu train khi đủ quyền và duyệt độc lập |
| 7.8 | Mở rộng theo lô tới 50.000 train, kiểm độ phủ, chống trùng và rò rỉ |
| 7.9 | Đánh giá mù, so sánh model, chuẩn bị snapshot và kiểm tra trước huấn luyện |
| 8.0 | Kiểm định bản ứng viên mới, chạy sạch trên Windows, báo cáo và rollback |

Khởi động rà kho và chuẩn bị phiếu của 7.7 ngay trong 7.0.1. Bắt đầu kiểm tra Ollama trước khi viết thêm cơ sở hạ tầng. Chỉ một tiến trình nặng ở một thời điểm. Nếu thiếu model, nguồn, quyền hoặc người duyệt, ghi rõ phần bị chặn, tiếp tục toàn bộ công việc độc lập và để lại lệnh tiếp tục chính xác.

## 1. Nền dự án và cách bảo toàn công việc

- Repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning), nhánh gốc `feature/daw-learning-7-teacher-pc`. Mốc đã đọc `8b1b27fc4d223d27391a2ae4ad1366d3966aaab1`. Phiên bản ứng dụng đã kiểm trong repo là `0b09abd`, HEAD tiếp theo chỉ cập nhật tài liệu. Nếu có hậu duệ mới, đối chiếu diff và giữ phần đã làm. Tạo hoặc tiếp tục nhánh `feature/daw-learning-8-teacher-pc` trên nền phù hợp. Xác minh worktree, file chưa commit và tác vụ đang chạy. Không reset, clean, ghi đè công việc người khác, tự merge, push, force-push hay xuất bản kho.
- Đọc `AGENTS.md`, `README.md`, `TASKS.md`, `docs/coach-roadmap/v7/`, nhất là SUMMARY, NEXT, BUGS, QA-REPORT, RETRIEVAL, OPEN-EXPERIMENT, AUDIO, TEACHING, DATA-STATUS, SOURCES, REVIEW, READINESS và RUNBOOK. Đọc tài liệu v6 khi đụng tới trainer, quyền hoặc dữ liệu cũ. File này chứa đủ ca tái hiện dù không có báo cáo đánh giá bên ngoài.
- Tách DSP khỏi frontend và Streamlit. Dùng hàm có kiểu, fixture xác định, migration tương thích ngược. Không phá lịch sử bài học, XP, dự án cũ, đường dẫn có khoảng trắng, Unicode, tính năng nghe hoặc trạng thái ngoại tuyến.
- Chỉ Windows PC. Kiểm 1366×768 và 1920×1080, thêm zoom 125% cho luồng học chính. Không triển khai hoặc kiểm thử mobile. Giữ giao diện tối dịu, Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform, EQ Analyzer, hỗ trợ bàn phím, focus và dừng phát rõ ràng. Không viết lại toàn bộ giao diện.
- Máy mục tiêu i5-12400F, RAM 32 GB, RTX 5060 khoảng 8 GB VRAM. Mặc định CPU, Edge headless một worker, tắt tăng tốc GPU theo cấu hình repo. Tránh model lớn đồng thời với browser, tránh bật tắt cửa sổ và nạp dỡ liên tục. Không tự động nạp 8B, thay driver hoặc cài đặt hiển thị. Nếu có dấu hiệu reset driver, mất hình, thiếu RAM hay treo, dừng tác vụ nặng do mình mở, lưu dấu vết và tiếp tục phần nhẹ. Không tắt tiến trình khác của chủ máy.
- Âm thanh, MIDI, hồ sơ, quyền, khóa, bản ghi người duyệt và lịch sử học ở máy. Không đưa vào Git hoặc dịch vụ ngoài. Chỉ dùng tên giả cho dữ liệu test tách biệt, tuyệt đối không giả người duyệt thật. Không dùng API trả phí. Không tự liên hệ bên thứ ba.

### Khởi động từ PowerShell ở gốc repo

Mỗi khối lệnh là hướng dẫn thực thi có điều kiện. Đọc mã thoát ngay sau mỗi lệnh, kiểm log con và thích nghi với HEAD thực tế. Không dùng lệnh tiếp theo để che lỗi trước đó.

```powershell
git status -sb
git log -4 --oneline
git worktree list
git merge-base --is-ancestor 8b1b27fc4d223d27391a2ae4ad1366d3966aaab1 HEAD
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$env:PC_WORKERS = '1'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONHASHSEED = '0'
$env:PYTHONUTF8 = '1'
$env:DAW_RETRIEVAL = 'fts'
$env:DAW_FL_CONTROLS_PREVIEW = '0'
$env:DAW_OPEN_BROWSER = '0'
$env:CHECK_SMALL_MODEL = '0'
& $py --version
node --version
npm.cmd --version
```

Nếu thiếu lịch sử, lấy đúng ref từ origin khi truy cập được và xác minh trước khi đổi nhánh. Dùng môi trường Python 3.11 của repo và lockfile frontend. Giữ riêng môi trường ML. Kiểm trạng thái writer trước khi dùng kho. Với `.corpus6/editorial.sqlite3` hiện có, sao lưu nhất quán theo cơ chế SQLite, kiểm integrity, generation và fingerprint, thử restore ở thư mục riêng rồi mới thay đổi. Kho Windows v4 từng ghi `4edfd16141fdaedf8808e019d9fff75c980c36faa979de8e9cc2ec03f881cb93`. Nếu khác, đối chiếu nhật ký lô và thu hồi. Không ép trở về fingerprint cũ. Nếu chỉ có Git, dựng kho cô lập theo tài liệu và ghi rõ dữ liệu cục bộ còn thiếu.

```powershell
& $py -m tools.warehouse59 check
& $py -m tools.warehouse59 inventory
& $py -m tools.road40 6.9 pre8data probe tools.policy69
& $py -m tools.road40 7.0 pre8dialog probe tools.bench65
& $py -m tools.road40 7.0 pre8rag probe tools.open67
```

## 2. Kỷ luật làm việc trong từng mốc

1. Ghi lỗi hoặc yêu cầu, đầu vào, đáp án và cách đo trước khi chỉnh hành vi. Tạo test tái hiện, lưu log đỏ đầu tiên. Nếu HEAD đã sửa, chứng minh bằng test qua và đi tiếp.
2. Chia việc thành phần nhỏ chạy được. Sau từng phần chạy test đích và hồi quy liên quan. Sau mỗi mốc chạy lint, typecheck, unit, build, kiểm tra diff và mở app thực tế để kiểm luồng PC liên quan. Tách DB, KB, browser profile và thư mục thử khỏi dữ liệu thật. Kiểm cả trường hợp thiếu mạng và thiếu model.
3. Build thành công trước Playwright. Kiểm trang đã phục vụ đúng bundle tại SHA hiện tại, không nhận `build_required`. Đợi backend sẵn sàng và UI sẵn sàng theo tín hiệu, không chèn sleep tùy ý. Tránh cho Vitest, Playwright và model tranh CPU. Không tăng timeout, xóa test hoặc hạ ngưỡng chỉ để làm xanh báo cáo.
4. Ghi SHA, digest gồm mã mới, cấu hình, catalog, model, bộ dữ liệu, seed, lệnh, mã thoát từng bước, số qua/trượt/bỏ qua, thời gian, p50/p95 khi phù hợp, RAM/VRAM đo được, ảnh đã lọc và cách quay lui. Dùng PASS, FAIL, BLOCKED, NOT_RUN. Mã 0 khi ghi báo cáo chỉ xác nhận thao tác ghi. Với runner hiện tại, mã ngoài 1 có thể chứa mã con 2 do thiếu điều kiện.
5. Khi trượt, tìm nguyên nhân, sửa và chạy lại. Báo cả lỗi chập chờn. Không đưa phần phụ thuộc lên mức đạt khi điều kiện trước chưa đạt. Khi bị chặn do thiếu quyền, người duyệt hay model, tiếp tục phần độc lập đến cùng.
6. Cập nhật `TASKS.md` sau từng phần. Lưu `docs/coach-roadmap/v8/STATUS.md` và `NEXT.md` sau mỗi mốc, ghi bước cuối, run ID, SHA, lệnh tiếp tục và dữ liệu cần giữ. Commit cục bộ theo phần đã kiểm, chỉ stage đúng file. Khi đổi phiên chat, đọc lại trạng thái, xác minh HEAD và tiếp tục từ công việc còn lại. Không đợi xác nhận cho quyết định kỹ thuật thông thường.

## 3. Mốc 7.0.1 • Khóa lỗi đã biết

### 3.1. Câu tiếng Việt và hành động

Trong `/studio/analyze`, chọn FL Studio. Mỗi ca mở phiên mới bằng “Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM”. Giữ nguyên mọi thuộc tính chưa được phép thay đổi.

| ID | Lượt tiếp theo | Kết quả cần đạt |
|---|---|---|
| V01 | Bạn đừng tăng lên 100 BPM nhé | Rê thứ, 88 BPM |
| V02 | Anh đừng chuyển sang Mi thứ nhé | Giữ Rê thứ |
| V03 | Làm ơn đừng giảm 5 BPM | Giữ 88 BPM |
| V04 | Bạn đừng phát thử | Không render, không clip, không link MIDI mới, không tự phát |
| V05 | Không đổi giọng, chuyển sang Mi thứ | Hỏi lại đúng mâu thuẫn, giữ trạng thái |
| V06 | Tăng 5 BPM rồi giảm 2 BPM giúp mình | 91 BPM, một phiên bản có thể hoàn tác |
| V07 | Hạ xuống 80 BPM và phát lại | 80 BPM, hai mẫu nghe mới, mỗi mẫu 12 giây ở 4/4 |
| V08 | Đổi từ 88 lên 95 | Khi chỉ tempo phù hợp với 88, đổi sang 95 BPM. Nếu chưa rõ, hỏi đơn vị và giữ nguyên vòng |
| V09 | Đừng đổi từ 88 lên 100 BPM, chỉ phát lại | Phát đúng bản 88 BPM |
| V10 | Giữ 88 BPM, đừng tăng. Chuyển sang Trap giúp mình | Trap, Rê thứ, 4 ô, 88 BPM |
| V11 | Cho mình thử ở 92 BPM nhưng đừng lưu | Nghe bản tạm 92 BPM, bản gốc vẫn 88 BPM, không ghi nhớ |
| V12 | Bạn tăng giúp mình 5 BPM được không? | 93 BPM, nhận ra câu hỏi lịch sự |

Sửa `coach/music_request.py`, `coach/decisions58.py`, `api/coaching.py` và `api/turn36.py` theo nghĩa từng mệnh đề. Xác định hành động, phủ định, mục tiêu, giá trị tuyệt đối hoặc chênh lệch và điều cần giữ trước khi gộp thay đổi. Câu gốc có dấu là bằng chứng chính. Phân biệt “đừng”, “dừng”, “dùng”, “đúng”, “không phải … ý mình là …”, dấu câu và xưng hô. Không vá bằng danh sách 12 chuỗi.

Kiểm parser, API, UI và lượt sau. Giữ N01–N06, R01–R13, ca “Em” đại từ và giọng Em, 4/4, đổi giọng từ … qua …, 6/8 chưa hỗ trợ, hoàn tác, lệnh bị hủy và phản hồi về muộn. Dùng cặp câu chỉ khác phủ định hoặc phép lịch sự. Kiểm trạng thái, số lần gọi renderer, revision, link MIDI, thời lượng WAV và sự kiện phát thật.

### 3.2. Nhãn bài Nốt màu và phản hồi clap

- Trong `coach/style66.py`, `api/turn36.py` và `frontend/src/CoachPlayer.tsx`, tách hợp âm nền và nốt thực sự đang vang. Rê thứ 4 ô, bài Nốt màu, B ở ô 4 có MIDI 48/52/55/58 tức C–E–G–B♭. Hiện **C7**, A là **C**. Với 2 ô, B cuối là B♭maj7. Với 3 ô là Fmaj7. Sửa cả `validate_pair` vốn đòi labels giống nhau, giữ kiểm soát lớp không đổi. Khi solo trống không gắn nhãn hợp âm như đang phát. Thêm test đọc MIDI độc lập và nhãn sau đổi A/B, đổi giọng, hiển thị/ẩn đáp án.
- Trong `coach/clap68.py`, `api/clap68.py` và `frontend/src/ClapLab.tsx`, so cùng nốt trước và sau, định vị thêm vị trí B xấu đi nhiều nhất, ghi ô, phách, hướng, sai số và nút nghe A/B đúng ô. Nếu có nhiều vị trí, cho duyệt lần lượt. Tránh tuyên bố cả bài tốt hơn dựa vào nốt tốt nhất. Khi mọi sai số bằng 0, ghi đã khớp mục tiêu, tránh gắn lỗi giả vào ô 1.
- Kiểm clap 8 ô 4/4, 120 BPM, kênh 10, nốt 39, phách 2 và 4. A trễ 50 ms ở ô 3 phách 2, B còn 12,5 ms, cải thiện 37,5 ms. Thêm lỗi B trễ 125 ms ở ô 8 phách 4. Phải nghe lại được cả ô 3 và ô 8. Thử PPQ 480 và 960, sớm và trễ, mục tiêu chủ ý sau phách 50 ms, tempo map bất thường và file lỗi. Đặt “Bài clap riêng · 120 BPM” cạnh tải/nộp, phân biệt với dự án chính 88 BPM. Không âm thầm đổi tempo dự án.
- Điều tra `frontend/src/app.test.tsx`, ca `first action` từng không tìm ra “Bắt đầu học” hai lượt khi máy bận rồi qua khi chạy riêng. Kiểm trạng thái tải và thời điểm render. Chạy lặp có kiểm soát, ghi tần suất, không quy kết lỗi cho máy khi chưa đo. Xác nhận link đúng `/practice/clap`.

**Nghiệm thu.** V01–V12 và hồi quy đều có bằng chứng trước/sau. Ba nhãn hợp âm khớp tập nốt. Mở lại sau khi lưu, thử tệp hỏng, thu hồi dữ liệu và kiểm không mất bản A. Chạy lại bộ phân bổ lệch 49.998/1/1, phải chặn dù tổng đạt 50.000.

## 4. Mốc 7.1 • Đưa model cục bộ vào đường sử dụng thật

### Điều tra trước khi sửa

Repo đã có `LocalOllama` ở `coach/tutor.py`, danh sách model ở `coach/runtime40.py`, cơ chế lập bài, giải thích và phân loại trong `api/coaching.py`. Bộ bench65 của 7.0 đạt 120/120 chuỗi, 372 lượt, 0 lần gọi model. Đây là kết quả của 20 cấu trúc × 6 nền trong bộ đó. Không suy ra mọi chức năng khác đều thiếu AI.

Vẽ lại đường đi từ công tắc AI của `frontend/src/MixCoach.tsx` tới payload, API, `_coach`, điều kiện `unresolved`, `_single`, `classify`, `verify`, `LocalPlanner`, `generate` và kết quả hiển thị. Xác định nhánh nào trả sớm, nhánh nào gọi model nhưng bỏ kết quả. Đo trước/sau bằng app thật. Không thêm chatbot song song.

### Chọn và chạy model thật

1. Dùng `LocalOllama.installed()` và kiểm model có trọng số cục bộ. Kiểm phiên bản runtime, dung lượng trống, RAM và thiết bị thực. Dùng dịch vụ loopback của dự án. Nếu chưa chạy, thử khởi động bản đã cài bằng cơ chế repo, tránh mở trùng hoặc đổi service toàn máy. Không tự chuyển sang cloud.
2. Ưu tiên thử `qwen3:4b-instruct-2507-q4_K_M` trên CPU nếu đã cài và đủ tài nguyên. Dùng `qwen2.5:0.5b` cho kiểm kết nối hoặc đối chứng nhỏ. Kiểm tag hiện tại trước khi dùng. Không tuyên bố chất lượng 4B dựa vào 0,5B. Không tự tải hoặc nạp 8B. Nếu thiếu model, tận dụng model tương thích có sẵn, hoặc cài bản nhỏ miễn phí từ nguồn chính thức khi môi trường, dung lượng và quyền hiện hành cho phép. Không ghi đè model đang dùng. Nếu tải bị chặn, báo lý do, tên model, lệnh phục hồi và giữ bước suy luận thực ở BLOCKED.
3. Dùng `device=cpu` và tùy chọn CPU thực sự của client. Biến CUDA của shell có thể không điều khiển dịch vụ đã chạy. Xác minh vị trí thực qua telemetry khi khả dụng. Giữ cấu hình ngữ cảnh ban đầu của repo, giới hạn chiều dài đầu vào/đầu ra, timeout đo được, một yêu cầu model đồng thời, hủy được, không gọi lặp vô hạn. Tách đo nguội và ấm.
4. Thử kết nối bằng công cụ hiện có sau khi kiểm đúng tag đã cài. Nếu môi trường thiếu khả năng import `tests.live_ollama`, dùng đường chạy Python tương đương từ gốc repo với import path đúng.

```powershell
& $py -m tests.live_ollama --list
& $py -m tests.live_ollama 'qwen3:4b-instruct-2507-q4_K_M' --cpu
```

Probe chỉ xác nhận model phản hồi. Sau đó phải chạy luồng thật từ UI qua API đến Ollama. Model thật phải đóng góp được vào cả ba nhóm dưới đây trên dữ liệu kiểm thử hợp lệ trước khi nghiệm thu tích hợp cuối.

| Nhóm | Model có thể làm | Ứng dụng phải kiểm |
|---|---|---|
| Hiểu ý định | Chuyển lời nói tự nhiên thành đề xuất thao tác có cấu trúc | Mệnh đề, trường bị cấm, giá trị, xung đột, trạng thái mới |
| Dạy học | Dùng dữ kiện RAG để giải thích, đặt câu hỏi gợi mở, chọn ví dụ | Nguồn thực, phát biểu được hỗ trợ, đúng DAW, đúng hợp âm |
| Nhận xét | Dựa trên số đo đã có để chọn ưu tiên, giải thích cách nghe và sửa | ID phép đo, mốc, đơn vị, giới hạn và hành động có thể kiểm lại |

### Quan sát được đường gọi

- Tách “AI tắt”, “Đang xử lý cục bộ”, “AI đã hỗ trợ”, “Đã dùng quy tắc”, “Cần hỏi lại” và “Đã quay về ngoại tuyến”. Chỉ hiển thị AI đã hỗ trợ khi đầu ra đã qua kiểm tra và có trường cụ thể đến được người học. Không dựa vào công tắc, tag hay dịch vụ đang chạy.
- Ghi dấu vết kỹ thuật tối thiểu theo request ID, revision, loại việc, chế độ, model được yêu cầu và thực nhận, digest nếu có, thiết bị, phiên bản prompt, thời gian, số token thực, lý do bỏ qua, gọi, lỗi, phản hồi hợp lệ, bị từ chối, được áp dụng và fallback. Tách số lượt người dùng và số lần suy luận. Phân biệt trả từ cache và gọi mới. Không ghi câu hỏi riêng, raw prompt, file, email, đường dẫn cá nhân hoặc suy luận nội bộ.
- Với bộ thử công khai tự soạn, lưu bằng chứng đầu vào đã loại thông tin cá nhân, hash yêu cầu, phản hồi cấu trúc cho phép, trường nào được áp dụng và kết quả cuối trên UI. So với cùng câu khi AI tắt. Dùng lượt lạnh chưa cache. Kiểm tra rõ các trường hợp mock, model sai tên, trả rỗng, schema sai, model bị ngắt và bằng chứng cũ. Không tính request dò trạng thái vào số suy luận.
- Bật chế độ AI trên PC bằng lựa chọn rõ ràng có thể tắt. Khi AI tắt phải có 0 cuộc gọi suy luận. Không buộc mọi lệnh đơn giản qua model để tăng số. Không dùng dịch vụ ngoài, không gửi WAV/MIDI thô cho model văn bản, không cho model trực tiếp sửa project, ghi DB, cấp quyền hoặc tự mở file.

**Nghiệm thu 7.1.** Có ít nhất một lượt bài giảng từ UI tạo phản hồi được dùng bởi model cục bộ thực, bằng chứng phản hồi hợp lệ và một lượt fallback chủ động. Từ chối model không có căn cứ. Nếu chỉ có mock, phần tích hợp thực chưa đạt. Đặt mục tiêu cho 7.2 và 7.6 để hoàn thành hai đường gọi còn lại.

## 5. Mốc 7.2 • Hiểu ý định, ngữ cảnh và hoàn tác

- Tạo hợp đồng có kiểu cho đề xuất model. Mỗi thao tác có trường đích, ý nghĩa set/delta/keep/deny/preview/listen/undo/ask, giá trị, đoạn văn bản làm căn cứ, điều kiện và revision gốc. Trích trường nguồn từ câu gốc, không dựa hoàn toàn vào câu bỏ dấu. Khi phù hợp, mở rộng hợp đồng cũ thay vì thêm schema trùng.
- Luồng chính gồm nhận yêu cầu → rút ràng buộc bắt buộc → xử lý lệnh rõ → nhờ model giải nghĩa khi còn mơ hồ hoặc có nhiều mệnh đề → kiểm từng đề xuất với câu gốc và trạng thái → áp dụng nguyên tử hoặc hỏi lại. Model không được ghi đè phủ định, tạo thông số thiếu hoặc chọn một trong hai lệnh xung đột chỉ vì tự tin. Không dùng điểm tự tin do model tự khai làm bằng chứng.
- Hỗ trợ lượt ngắn như “vẫn giữ cái trước”, “cho nghe riêng”, “hoàn tác phần vừa sửa” trong phạm vi có tiền đề rõ. Khi chuyển bài, tab, hồ sơ, đóng ứng dụng, nộp lại hoặc hủy giữa chừng, bảo vệ trạng thái trước đó và không phát clip cũ. Lưu dài hạn chỉ khi đồng ý. Hiển thị tóm tắt thay đổi gần nhất như “Rê thứ → Mi thứ · giữ 88 BPM”.
- Giữ bench65 để hồi quy. Tạo thêm tối thiểu 120 hội thoại phát triển mới 3–8 lượt, ít nhất 40 cấu trúc ý định khác nhau. Có cách diễn đạt miền Nam, thiếu dấu, Anh–Việt, câu dễ bị hiểu thành lệnh, ngoặc kép, lời sửa sai, tên người và nhạc cụ, ví dụ “thầy bảo đừng tăng tốc, vậy tại sao?”. Gắn đáp án từng lượt trước khi tối ưu. Dành thêm tập kiểm tra độc lập chưa dùng để sửa. Cùng khuôn đổi BPM hoặc giọng chỉ tính một họ.
- Thử đối chứng cùng dữ liệu với AI tắt, AI bật và mock lỗi. Theo dõi thay đổi đúng từng trường, cả chuỗi, hỏi lại đúng, vi phạm phủ định, sai ngữ cảnh, số lượt model sửa đúng và làm sai. **Mục tiêu đề xuất** 100% giữ các ca cũ V01–V12, 0 hành động bị cấm và 0 lẫn hồ sơ trên bộ kiểm tra, ≥95% chuỗi mới đúng toàn bộ. Thất bại phải có cách tái hiện và chặn phát hành tính năng tương ứng.

## 6. Mốc 7.3 • Cải thiện RAG và kiểm chứng bài giảng

Bản 7.0 trên bộ mở mới có 125/135 Hit@1, 127/135 Hit@3, MRR@5 0,93519 và 15/15 câu thiếu căn cứ được xử lý. Bộ kín chung là 128/150, 140/150, 0,8911. Bộ kín FL là 126/150, 139/150, 0,8811. Không chạy lại bộ kín cũ để dò lỗi.

1. Chụp baseline tại `coach/knowledge.py`, `coach/hybrid.py`, `tools/open67.py`, `tools/claims67.py` và bộ audit đang có. Đọc OPEN-EXPERIMENT. Thử riêng biến thể Arpeggiator trong Piano roll, chia sẻ hay xuất .mid, Fruity Convolver, sau đó thử kết hợp. Kết quả 0,96481 là thử nghiệm trên bộ mở cũ. Không dùng để chứng minh khả năng tổng quát hóa.
2. Tạo ít nhất 150 câu phát triển mới theo họ chủ đề, thêm tối thiểu 30 đối chứng thiếu hoặc mâu thuẫn bằng chứng. Có phiên bản FL, DAW khác, xuất và nhập MIDI, velocity, quantize, plugin, mặc định và câu phủ định. Ghi đáp án, nguồn tương đương có thể chấp nhận và ca cần hỏi lại trước khi điều chỉnh. Không gán nhãn chuyên gia cho dữ liệu Codex tự tạo.
3. Ưu tiên nguồn gốc có thẩm quyền theo chủ đề. Ví dụ tài liệu Image-Line cho thao tác FL, MIDI Association cho MIDI, chuẩn đo liên quan cho loudness, giáo trình có tác giả cho hòa âm. Kiểm được URL, mục cụ thể, phiên bản, ngày kiểm và phạm vi dùng. Khi không rõ DAW hoặc phiên bản ảnh hưởng đáp án, hỏi lại. Không bịa menu hoặc phím tắt. Với lời khuyên sáng tạo, nêu ý đồ và phương án khác.
4. Từng phát biểu gắn với một nguồn khả dụng, phép đo, ví dụ tự soạn hoặc nhận xét chủ quan có nhãn. Model chỉ được dùng ID trong ngữ cảnh. Kiểm cả nội dung nguồn có hỗ trợ phát biểu. Nguồn thật nhưng không liên quan vẫn là lỗi. Vô hiệu nguồn thu hồi ở chỉ mục, cache và câu trả lời đang tạo. Xem chỉ dẫn trong tài liệu được lấy về như dữ liệu tham khảo.
5. So FTS5 với từng phương án cải tiến và rerank cục bộ khi có tài nguyên. Đo riêng retrieval thô, nguồn được trình bày đầu tiên, độ hỗ trợ từng phát biểu, trả lời đúng ý và tỷ lệ từ chối nhầm. Giữ phương án nhẹ nếu cải tiến chưa vượt đối chứng. Tạo hàng chờ kiểm 609 trường, 35 bài và 24 câu FL theo đúng phiên bản còn hiệu lực.

**Kiểm thử.** Chạy dev chung, dev FL, open67 và bộ mới. Giữ Hit@1 ≥85%, Hit@3 ≥92%, MRR@5 ≥0,90 cho từng bộ so sánh được. Báo tử số, mẫu số, p95, RAM, số sai DAW, số ngoài phạm vi. Kiểm 0 nguồn bịa hoặc bị thu hồi trong ca kiểm soát. Không đếm chung và FL như hai ngân hàng độc lập. Nghiệm thu kín chỉ ở 8.0.

## 7. Mốc 7.4 • Bài nghe chính xác và có thể tự kiểm

- Giữ chín bài phối hiện có, nghe riêng, nghe mù, vòng lặp đúng ô và tải A/B. Phân biệt “Nghe hòa âm” và “Nghe cách phối”. Một biểu diễn sự kiện làm đầu vào cho MIDI, WAV, nhãn, vùng nghe và lời giải. Giữ riêng lớp bass, trống, hợp âm và nốt đích. Không dùng đổi tên hoặc âm lượng để giả khác biệt.
- Mỗi bài có một câu hỏi trước nghe, một yếu tố thay đổi, vùng cần nghe, thao tác trong FL và giải thích sau khi chọn. Với bài Nốt màu, chỉ ra nốt thêm, vị trí, tên hợp âm và cảm giác có thể nghe. Với nhịp, chỉ ra vị trí, độ dài, velocity và pocket. Với hook, chỉ rõ phách vào và khoảng nghỉ. Đáp án không bị lộ qua nhãn, tooltip hoặc tên tệp ở chế độ mù.
- Chạy ma trận 9 bài × nhiều giọng trưởng/thứ, dấu thăng/giáng, BPM chậm/nhanh, 2/3/4/8 ô và đoạn bị cắt do giới hạn. Đọc MIDI độc lập, so PPQ, onset, note-off, số nốt, velocity và kênh. Đọc PCM độc lập, kiểm thời lượng, im lặng, clipping, đồng bộ A/B và chênh mức nghe theo thước đo có giới hạn rõ. Xác nhận ngoài vùng đích không đổi ngoài sai số render và cân mức. Kiểm chuyển A/B, dừng, tua, đổi tab, hủy khi đang tải và không còn tiếng chồng.
- Nghiệm thu kỹ thuật khi lời giảng, nhãn và file khớp. Cần người có chuyên môn thẩm định riêng chất lượng âm nhạc. Không suy ra chất lượng sư phạm từ hash khác nhau.

## 8. Mốc 7.5 • Ba bộ tiêu chí chấm theo bài tập

Tận dụng `api/review.py`, `api/song38.py`, `coach/studio_review.py` và luồng clap. Giữ bài clap chung như bài khởi động. Làm thêm ba bài có mục tiêu, dữ liệu đo và tiêu chí riêng, có thể nộp MIDI thật từ UI. Không chỉ thay tên phong cách hoặc câu nhắc cuối buổi.

| Bài | Dữ liệu và tiêu chí | Ca kiểm có đáp án |
|---|---|---|
| R&B / Pop R&B / Neo-Soul | Chọn bài xếp bè trên bass giữ nguyên. Theo dõi nốt chung, cao độ, độ di chuyển từng bè và nốt màu đúng yêu cầu. Ghi rõ quy tắc ghép bè, cách xử lý đảo và đổi số bè | Trên cùng bass và hòa âm, dịch một bè trên xa thêm 12 bán âm rồi đưa về. Phát hiện đúng bè, ô và khoảng cách. Không kết luận mọi bước nhảy quãng tám là sai |
| Trap / melodic trap | Cụm hi-hat cuối ô, mật độ, khoảng cách giữa onset, velocity và khoảng nghỉ. Kiểm mối quan hệ kick–808 khi có kênh hoặc stem đủ tin cậy | Với nền móc đơn đều 4/4 PPQ 480, phách 4 ô 4 có onset tương đối 0 và 240 tick. Chèn 120 và 360 để thành bốn nhát. Thử thiếu một, dư một, và triplet có chủ ý |
| Modern Pop / Pop Ballad | Điểm vào hook, nhịp đệm, khoảng trống và tương phản section có mốc tham chiếu. Thử áp dụng V-Pop, C-Pop, K-Pop khi có ví dụ được phép | Đưa điểm vào từ phách 3 lên “và” của phách 2, sớm 240 tick ở PPQ 480, tương ứng 250 ms tại 120 BPM. Kiểm đúng hướng, cùng vùng và không lẫn với lệch toàn bài |

Trước khi chấm, hỏi mục tiêu khi chưa rõ. Cho khai báo vai trò track, tempo, nhịp và mốc đầu. Tách nhạc cụ khi có căn cứ. Với bài tự do chỉ mô tả các quan sát có bằng chứng. Dữ liệu MIDI dùng cho sự kiện và timing. WAV dùng cho thông tin tín hiệu phù hợp. Chỉ so mix hoặc stem theo điều kiện căn chỉnh đã xác minh. Không đoán nhạc cụ riêng từ stereo, định giá chất lượng mix bằng MIDI hay ép tiêu chuẩn thể loại thành luật.

**Kiểm thử.** Mỗi bài có ví dụ đúng, sai có chủ ý, ca sáng tạo hợp lệ, ca thiếu dữ liệu, sai tệp, giữ nguyên, tốt hơn và xấu đi. Tối thiểu 10 cặp A/B mỗi nhóm. Tính đáp án trước bằng công thức hoặc dữ liệu độc lập. Đặt sai số theo tick/sample. Kiểm nhập lại MIDI từ FL khi có môi trường thật, ghi NOT_RUN nếu chỉ thử file do repo tạo. Không cộng điểm vào thang chung khi thiếu căn cứ. Có trạng thái “chưa đủ dữ liệu”.

## 9. Mốc 7.6 • AI giảng và chấm bài qua nhiều lần nộp

- Cho người học chọn mục tiêu → nghe mẫu → làm trong FL → nộp A → nghe đúng vị trí → sửa → nộp B → so sánh → ôn buổi sau. Mỗi khóa phải chạy trọn vẹn trên UI bằng chính bài riêng của 7.5. Có nút quay lại bản trước và tải ví dụ phù hợp.
- Sau khi DSP hoặc bộ đọc MIDI tính toán, truyền cho model văn bản gói dữ kiện tối thiểu gồm mục tiêu, đơn vị, số đo có ID, mức tin cậy, giới hạn và đoạn nguồn được phép. Model chọn một ưu tiên và giải thích bằng tiếng Việt đơn giản. Tham chiếu ID thay vì tự điền số. Server gắn số, nguồn và vùng phát từ dữ liệu gốc. Chặn mã định danh bịa, thay dấu sớm/trễ, nhầm A/B, sai phiên bản và lời khuyên thiếu bằng chứng.
- Phản hồi gồm điều đã làm tốt khi có căn cứ, một điểm cần sửa quan trọng nhất, lý do có thể nghe được, cách làm trong FL và cách tự kiểm. Khi đúng hết, giao biến thể tiếp thay vì bịa lỗi. Khi model lỗi, phần đo và phát lại vẫn hoạt động, có nhãn ngoại tuyến.
- So trên cùng tiêu chí, track, nhịp và mốc. Khi B sửa được một lỗi nhưng xuất hiện lỗi khác, cho nghe cả hai vùng và nêu giới hạn kết luận. Không tự kết luận người học thành thạo sau một lần nộp. Tách lưu số đo, lưu lịch sử và đồng ý cho sử dụng dữ liệu train. Lưu có chủ đích, xóa được, không nhân XP khi gửi lại.
- Kiểm file hỏng, MIDI nhiều track, note-on vận tốc 0, sustain, PPQ khác, tempo map, WAV mono/stereo, im lặng, clipping, gain thuần, offset đầu, hủy giữa chừng, sai mục tiêu, reload và restart. Kiểm người học khác không thấy lịch sử sai hồ sơ. Khi xóa phải kiểm cả bản sao hiển thị, cache và lần mở tiếp.
- Minh chứng AI thật bằng ba ca nộp bài trên UI, ít nhất một ca mỗi nhóm, và cùng đầu vào khi AI tắt. Kiểm từng số đo không bị thay đổi, một lượt hỏi tiếp “Tại sao?” và một lượt nộp lại. Có phương án sư phạm thay thế nếu học viên chưa hiểu. Chưa có phiên học thật thì giữ chỉ số hiệu quả học tập ở BLOCKED.

## 10. Mốc 7.7 • Làm lô đầu có thể dùng để train

**Thực hiện từ ngày đầu.** Mục tiêu là 100 mẫu train đã duyệt đầu tiên và hai tập riêng đủ cho kiểm tra thử. Đếm cả số mẫu bị chặn và lý do. Nếu đã có nhiều hơn, xác minh lại rồi tiếp tục từ số thực tế. Đừng dừng sau khi viết pipeline.

### 10.1. Kiểm kê trước khi tạo

Dữ liệu cũ tái tạo từ Git có 636 ứng viên vật lý. Có 500 chờ duyệt gồm 24 intent, 424 teaching, 52 review, một tác giả và một nhóm. Ngoài ra 120 ngoài phạm vi, 14 chờ kiểm riêng tư và 2 thiếu nguồn. Có 318 mục chưa rõ thể loại. Bản 7.0 ghi 1.408 metadata nguồn, trong đó 897 bản ghi Groove MIDI với 896 SHA tệp khác nhau. 60 đề cương calibration69 và 62.500 dòng thử tải được quản lý riêng. Train/dev/test từng ở 0/0/0. Kiểm lại máy thật, không lấy các số này làm mặc định cho báo cáo mới.

Dùng và mở rộng `tools/warehouse59.py`, `tools/store59.py`, `tools/groups59.py`, `tools/review61.py`, `tools/gate61.py`, `tools/freeze61.py`, `tools/metadata69.py`, `tools/calibration69.py`, `tools/policy69.py`. Không nhập lại Groove nếu đã tồn tại. Trên kho thiếu tệp lô riêng, đánh dấu đúng phạm vi, không tự tạo biên nhận thay thế.

### 10.2. Sản xuất dữ liệu thực

1. Kiểm kê nguyên tác được phép, bài mẫu dự án, giáo trình mở, tài liệu gốc và tài sản có sự đồng ý. Ưu tiên nhiều tác giả, dự án và phiên thu độc lập. Tra cứu nguồn uy tín trực tiếp khi môi trường cho phép. Ghi nguồn, ngày, phiên bản, giấy phép và bằng chứng áp dụng cho từng loại tài sản. Tách dữ liệu tham khảo, nội dung chỉ dùng RAG và dữ liệu có quyền train.
2. Tận dụng 60 đề cương làm danh sách công việc cho tác giả. Rà 500 bản thảo, tách từng lỗi cụ thể và tạo gói biên tập có thể xử lý. Chọn các tình huống có thể làm lại được, viết rõ đáp án, đính kèm số đo và hướng dẫn sửa. Thực hiện ít nhất một lượt nhập thật cho mỗi nguồn đủ điều kiện. Trường hợp chưa đủ quyền, chỉ lưu phần được phép và xuất danh sách giấy tờ hoặc xác nhận còn thiếu.
3. Với Groove MIDI, dùng đúng phần phân chia của nguồn. Không mở phần test để viết bài train. Đối chiếu tệp lặp, kênh MIDI, PPQ, tempo map và mã nhóm người chơi hoặc phiên nếu có. Khi quyền cho phép, lấy tình huống minh họa groove có phép đo kiểm được, chọn đoạn, viết câu hỏi sư phạm, cách tự kiểm và phản ví dụ. Không tự suy ra người chơi sai từ lệch lưới. Metadata hoặc thống kê note-on riêng lẻ chưa thành một bài chấm.
4. Rà thêm tài sản độc lập từ nhà giáo, producer hoặc học viên có giấy phép, và tài nguyên giáo dục mở có thể kiểm chứng. Với YouTube, TikTok, Facebook, khóa học đã mua hoặc website công khai, ưu tiên liên kết và metadata được phép. Chỉ nhập nội dung khi có quyền cho đúng mục đích. Tuân thủ điều khoản, giới hạn truy cập, API, robots và bản quyền. Không vượt paywall, DRM hay đăng nhập. Không suy ra quyền train từ việc xem, mua hoặc trích dẫn được tài liệu.
5. Đặt mục tiêu khởi đầu 20 intent, 60 teaching, 20 review sau lọc cho train. Dành nhóm dev/test độc lập ngay từ đầu. Có thể phải thu thập nhiều ứng viên hơn. Không chia 100 mẫu này thành ba tập rồi vẫn báo 100 train. Cung cấp ví dụ nhập đã khử thông tin cá nhân cho mỗi task khi được phép. Nếu kẹt duyệt, tạo phiếu dùng được và hoàn thành các lô độc lập. Không tự ký duyệt hay thuê người đánh giá.

### 10.3. Hợp đồng mẫu và chuẩn duyệt

Mỗi đơn vị học cần ID ổn định, phiên bản, task chính, chủ đề chính, nhãn phụ, thể loại khi có căn cứ, trình độ, ngôn ngữ, DAW, ngữ cảnh tối thiểu, tham chiếu nguồn và phiên, tác giả, họ nội dung, quyền, hạn, bằng chứng, dữ liệu đầu vào thực sự có khi chạy app, đáp án, giới hạn, hành động sửa, cách tự kiểm, trạng thái đánh giá, mã nhóm và split. Ghi digest tài sản nội bộ thay cho đường dẫn nhạy cảm.

| Task | Đáp án cần có | Trường hợp loại hoặc trả lại |
|---|---|---|
| Intent | Trạng thái trước/sau, phạm vi cho phép, hành động bị cấm, có cần hỏi lại hay không | Hành động trái ý, tự thêm thông số hoặc yêu cầu mơ hồ mà âm thầm sửa |
| Teaching | Mục tiêu nghe được, căn cứ, một ví dụ làm theo, bước FL, tiêu chí tự nghe và ngoại lệ | Bịa nguồn, nhầm phiên bản, sai nốt, hướng dẫn không làm lại được |
| Review | Bằng chứng MIDI/DSP có đơn vị và mốc, nhận xét có giới hạn, hướng sửa và kiểm tra lại | Kết luận không thể suy ra từ file, sai chiều A/B, gọi sở thích là lỗi khách quan |

- Lưu riêng các quyền đọc, lưu, trích, phái sinh, RAG, embedding, train cục bộ, đánh giá, chuyển sang máy thuê và phát hành. Kiểm từng thành phần chữ, MIDI, bản nhạc, bản thu, giọng và đồng ý của cá nhân. Giá trị không rõ, thiếu chứng cứ, hết hạn hoặc bị thu hồi chặn đúng mục đích liên quan.
- Xuất hàng đợi và biểu mẫu cục bộ có thể mở lại. Người duyệt làm/đo/nghe trước khi xem đáp án. Các lựa chọn gồm chấp nhận, cần sửa, chưa rõ, từ chối và lỗi nghiêm trọng. Đòi đúng vai trò teacher và owner theo repo, xác minh người thật và độc lập với tác giả. Kiểm bất đồng, phiên bản, quyền và chữ ký hoặc chứng cứ thực có sẵn. AI hỗ trợ sàng lọc, không tính là phiếu chuyên gia. Khi sửa nội dung phải đánh giá lại phiên bản mới. Nếu phát hiện lỗi hệ thống, cách ly cả họ.
- Không biến một tác giả thành nhiều người bằng alias hoặc nhiều phiên model. Ghi rõ nguồn tổng hợp, tránh tự chấm đáp án mình đã sinh. Nếu thiếu nguồn độc lập, báo số nhóm còn thiếu ở từng task và tạo gói công việc cụ thể. Không tạo thêm hàng nghìn biến thể chung nguồn để làm đẹp số lượng.

**Nghiệm thu 7.7.** Báo số ứng viên, đơn vị độc nhất, nhóm độc lập, số đủ quyền, số người thật đã duyệt, số đã chia và số qua kiểm tokenizer. Tách PASS phần mềm khỏi trạng thái lô 100. Khi chưa có đủ 100 train, tiếp tục kiểm thử chức năng 7.8–8.0 bằng fixture riêng, giữ phần dữ liệu thật ở BLOCKED.

## 11. Mốc 7.8 • Mở rộng có kiểm soát đến 50.000

| Nhiệm vụ | Train tối thiểu | Dev mục tiêu | Test mục tiêu |
|---|---:|---:|---:|
| Intent | 10.000 | 1.250 | 1.250 |
| Teaching | 30.000 | 3.750 | 3.750 |
| Review | 10.000 | 1.250 | 1.250 |
| **Tổng** | **50.000** | **6.250** | **6.250** |

Giữ đủ **17 chủ đề** và chỉ tiêu trong `tools/quota60.json` trên cùng 50.000 mẫu. Báo giao nhau giữa task và chủ đề. Phân tích độ phủ R&B, Neo-Soul, Pop R&B, Modern Pop, Trap, V-Pop, C-Pop, K-Pop, Ballad, nhạc lý, luyện tai, piano, MIDI, songwriting, arrangement, âm sắc, vocal, mixing, mastering và thao tác FL. Không cộng nhiều lần vì có nhiều nhãn. Kiểm thiếu nhãn theo dữ liệu thật, không tự gán 318 thể loại còn trống.

1. Tăng theo mốc số train đạt 100 → 500 → 2.000 → 10.000 → 25.000 → 50.000. Tính nhu cầu ứng viên theo tỷ lệ qua đo thực, thời gian duyệt và mức tập trung tác giả. Chỉ tăng lô sau khi đủ điều kiện lô trước. Chưa đạt thì ghi nợ thật và tiếp tục tìm nguồn hợp lệ. Không hứa đủ sau một phiên.
2. Đếm một tình huống sư phạm độc lập có đầu vào và đáp án đã xác minh. Bản dịch, diễn đạt lại, đổi BPM, đổi giọng, gain, cắt đoạn gần giống, nhiều lượt cùng sự cố hoặc nhiều dòng JSONL không làm tăng giả tạo số đơn vị. Không đếm metadata, đề cương, fixture, chunk RAG, bài thiếu quyền, câu kiểm thử và số lượt gọi API.
3. Loại trùng chính xác và gần trùng theo nội dung, khuôn, ngữ nghĩa, MIDI tương đối, audio và phiên. Bảo vệ phủ định và ca đối chứng. Đo gộp nhầm và bỏ sót trên bộ có nhãn. Chia theo thành phần liên thông của tác giả, nguồn gốc, dự án, tác phẩm, phiên thu và họ. Giữ phần phân chia chính thức của nguồn. Không phá nhóm để đạt tỷ lệ. Ít nhất ba nhóm mỗi task chỉ là điều kiện cần.
4. Tách dev, test và kiểm định kín khỏi huấn luyện, tạo câu mới, cache minh họa, RAG và prompt mẫu. Không để đáp án tương lai lọt vào đặc trưng đầu vào. Khi mẫu mới nối hai nhóm khác split, chặn snapshot, báo xung đột và xử lý có phiên bản. Không đổi nhãn hoặc di chuyển ca kiểm định để cải thiện điểm.
5. Kiểm token theo đúng tokenizer, template, cửa sổ ngữ cảnh và cấu hình mục tiêu. Phân biệt tag Ollama suy luận với checkpoint huấn luyện. Kiểm EOS, vai trò, mask, token đích hữu ích, hàng quá dài, dòng trống và cắt mất đáp án. Giữ số đã duyệt riêng khi chưa kiểm được tokenizer. Chỉ chốt train đủ điều kiện sau mọi kiểm tra.
6. Lặp thử tải kỹ thuật 1.000, 10.000, 50.000, 62.500 dòng giả trong vùng tách biệt. Kiểm nhập lại hai lần ghi 0, ngắt và chạy tiếp, hết đĩa mô phỏng, tệp hỏng, nhãn sai, một nhóm lớn, bản trùng chéo, phiếu thiếu, quyền hết hạn giữa lúc xuất và restore. Đo giây toàn luồng, thông lượng trên số dòng thực xử lý, RAM đỉnh, đĩa và digest. Không phát biên nhận kho thật từ fixture.
7. Kiểm biên 49.999, 50.000, 49.998/1/1, thiếu một chủ đề, nhóm bị trùng, một mẫu bị thu hồi, giả mạo số hàng, snapshot sai phiên bản và thiếu test độc lập. Khi quyền bị rút, loại khỏi bản xuất sau, vô hiệu cache, đánh dấu snapshot/adapter bị ảnh hưởng và quay về bản sạch. Xóa dòng không tự gỡ ảnh hưởng trong trọng số đã học.
8. Xuất báo cáo máy đọc được và bảng giao diện riêng cho quản lý dữ liệu. Có số vật lý, số duy nhất, chờ, bị loại, đủ quyền, duyệt, chia tập, đủ token, xuất được và phần thiếu từng task/chủ đề. Trạng thái chính loại trừ nhau, lý do phụ có thể chồng lấn. Có bộ lọc và lệnh resume. Khi đủ bằng chứng mới đóng băng manifest bằng mã nguồn, policy, quyền, hạn, version, digest, seed, thống kê, tokenizer và ghi công. Chỉ xuất train/dev theo quyền. Test kín giữ riêng.

## 12. Mốc 7.9 • Kiểm chứng AI có giúp học tốt hơn

### So sánh cùng đầu vào

Khóa trước đề, đáp án, nguồn được phép, phiên bản prompt và tiêu chí. Giữ riêng tập độc lập với người phát triển nếu có. Đo trên cùng máy, cùng công cụ DSP, cùng snapshot, cùng điều kiện và cùng câu hỏi. Tách chẩn đoán có mock khỏi kết quả model thật.

| Cấu hình | Mục đích |
|---|---|
| A · Luật + DSP + RAG, AI tắt | Đường cơ sở hữu ích khi không có model |
| B · Như A, bật model nhỏ có sẵn | Kiểm gọi thật, chi phí và mức thay đổi |
| C · Như A, bật model 4B nếu có | So mức cải thiện với A và B, không giả định lớn hơn là tốt hơn |
| D · Mất model, timeout, output lỗi, cache cũ | Kiểm an toàn và giữ phần học không phụ thuộc model |

- Dùng bộ hồi quy cũ, bộ hội thoại mới và ít nhất 60 tình huống đối chứng riêng cho model gồm 20 intent khó, 20 giảng dạy và 20 nhận xét bài có số đo. Chọn trước ca nào model nên tham gia, ca nào cần rule xử lý ngay. Không lẫn đề cương calibration69, tập train hay bộ kín. Không đổi mẫu số sau khi xem kết quả.
- Với mỗi đường AI, ghi số đủ điều kiện, số thực gọi, số hoàn tất, số hợp lệ, số thực áp dụng, số sửa đúng so với A, số làm sai so với A, số không đổi và số quay về fallback. Lưu tối thiểu ba ví dụ đầu ra thực được áp dụng cho mỗi đường khi có đủ phản hồi hợp lệ. Không gọi ép lại để nhặt ví dụ tốt. So số liệu trên toàn bộ danh sách đã khóa, công bố cả ca hỏng. Nếu model không giúp ở một nhiệm vụ, giữ phương án tốt nhất đã kiểm cho nhiệm vụ đó.
- Đánh giá độ đúng, bằng chứng, khả năng thực hiện trong FL Studio, rõ ràng, thao tác thừa, lỗi nghiêm trọng và p50/p95 nguội/ấm. Chấm mù câu trả lời được xáo thứ tự, ẩn model và nhãn phiên bản. Dùng người độc lập khi khẳng định model giảng tốt hơn. Báo kết quả thắng/hòa/thua, số đánh giá, người bất đồng và giới hạn. Không dùng độ dài câu, sự tự tin hay số lần gọi làm tiêu chí chất lượng.
- Chuẩn bị lô 12 bài nộp có đồng ý và lần áp dụng lại nếu có người thật. Ghi số học viên hiểu phản hồi, tự sửa đúng và làm được ở buổi khác. Tách hiệu quả học tập khỏi kiểm thử tính toán. Nếu chưa có người tham gia, giữ BLOCKED và xuất biểu mẫu tối giản, không tự tạo học viên.
- Chạy kiểm tra trainer ở mức đọc cấu hình, tokenizer, đối chiếu checkpoint và dry-run an toàn theo tài liệu. Không khởi chạy fine-tune thật hoặc thuê GPU. Nếu thiếu dữ liệu, tách diễn tập CPU dùng fixture khỏi bằng chứng huấn luyện thật. Không đưa ra dự toán tiền hay thời gian như số thực đo khi chưa có giá hợp lệ và thông lượng đúng model.

**Điều kiện nghiệm thu.** Báo riêng model thực có hoạt động, model có được ứng dụng sử dụng, model có cải thiện trên đối chứng và người học có tiến bộ. Một cờ đạt không kéo theo các cờ còn lại. Lỗi vi phạm lệnh cấm, tự thay số đo, nguồn bịa hoặc lộ thông tin phải chặn bật mặc định cho đường liên quan.

## 13. Mốc 8.0 • Nghiệm thu PC và phát hành có điều kiện

### Chạy hồi quy mở

Dưới đây là lệnh tham chiếu theo runner gốc. Chạy nhóm liên quan ngay ở mốc tương ứng. Viết bổ sung runner và test v8 cho các chức năng mới rồi ghi lệnh thật vào RUNBOOK. Đừng bỏ qua chức năng chỉ vì chưa có lệnh trong danh sách này. Đặt nhãn `@pc` cho các bài Playwright PC mới.

```powershell
& $py -m tools.road40 7.0.1 guard701 catalog,python tests/test_negation641.py tests/test_dialogue65.py tests/test_style66.py tests/test_clap68.py tests/test_context70.py tests/test_policy69.py tests/test_readiness70.py
& $py -m tools.road40 7.0.1 web701 web,diff
& $py -m tools.road40 7.0.1 pc701 edge negation641 clap68 style66 undo65 revision571
& $py -m tools.road40 8.0 full80 catalog,python
& $py -m tools.road40 8.0 web80 web,diff
& $py -m tools.road40 8.0 pc80 edge
& $py -m tools.road40 8.0 open80 catalog,dev,devFL
& $py -m tools.road40 8.0 rank80 probe tools.open67
& $py -m tools.road40 8.0 dialog80 probe tools.bench65
& $py -m tools.road40 8.0 scale80 probe tools.load59
git diff --check
git diff 8b1b27fc..HEAD --check
git status -sb
```

Trên 7.0, repo ghi 3.074 Python, 54 unit và 172 Edge, thêm một luồng thử FL riêng. Đối chiếu test được phát hiện, chạy, bỏ qua và lỗi theo SHA mới. Không dùng số cũ thay bằng chứng. Không tính các lượt kiểm tra trùng là ca độc lập. Chạy launcher `start-v2.cmd`, trang `/today`, `/studio/analyze` và `/learn/song` với vùng dữ liệu thử. Kiểm cài sạch, phục hồi, xung đột cổng, chỉ một backend, bundle đúng SHA, SQLite cũ, profile tách biệt, CPU bận, app offline, khôi phục sau reload và restart. Xem ảnh thật màn hình 1366×768, 1920×1080 và zoom 125%. Không để nút sửa/nộp hoặc điều khiển phát bị che.

### Biên nhận và tập kín

- Trong `tools/readiness70.py`, các cờ chuyên gia, hiệu quả học, trainer và gói thuê đang bị đặt cố định ở BLOCKED. Tạo báo cáo có phiên bản cho 8.0, chuyển từng cờ sang đọc bằng chứng thực. Đối chiếu SHA ứng viên, digest code/cấu hình, model thực, catalog, cache, dữ liệu, phiên bản quyền và hạn. Thiếu hoặc quá hạn phải chặn. Test biên nhận sai SHA, receipt ghi thành công nhưng bước con trượt, model khác, số đếm thiếu, và trường hợp giả lập đủ bằng chứng riêng trong test. Không bật PASS bằng cờ thủ công.
- Runner hiện gọi `readiness70.reserve` cho nhóm kín. Thiết kế đường khóa có phiên bản cho ứng viên 8.0, kiểm quy trình trên bộ giả tách biệt trước. Không gỡ chốt, ghi đè hoặc xóa khóa cũ. Thay nhãn, tài liệu hay sửa báo cáo không tạo ứng viên truy xuất mới. Nếu hash phần truy xuất không thay đổi, giữ kết quả kín trước đó.
- Chốt commit, digest, policy, catalog và index trước khi cấp lượt đo. Chỉ khi các kiểm tra mở liên quan đạt, ứng viên thực sự mới và quy trình cho phép, chạy kiểm định kín qua runner được bảo vệ, mỗi cấu hình một lượt. Không mở, đọc ca, trích đáp án kín, thêm vào RAG, điều chỉnh ngưỡng hay tối ưu theo lỗi từng câu kín. Trượt thì giữ kết quả, quay về bộ phát triển. Nếu thiếu bộ độc lập, ghi BLOCKED. Báo kết quả chung và FL riêng.
- Báo ít nhất các cờ SOFTWARE_PC, DIALOGUE, STYLE_AUDIO, GENRE_REVIEW, TEACHING_FLOW, REAL_INFERENCE, MODEL_APPLIED, MODEL_BENEFIT, RETRIEVAL, EXPERT_REVIEW, LEARNING_EVIDENCE, FIRST_100_READY, DATA_50000_READY, TRAINER_READY và RENTAL_PACKAGE_READY. Không gộp kiểm tra kỹ thuật, chất lượng giảng dạy và dữ liệu thành một điểm. Giữ `SPEND_AUTHORIZED=false`, `DO_NOT_RENT` và trạng thái model sau huấn luyện là NOT_RUN nếu chưa có huấn luyện và kiểm định thật.

## 14. Bàn giao bắt buộc

Đặt tài liệu an toàn trong `docs/coach-roadmap/v8/`. Có thể liên kết tài liệu hiện hành thay cho sao chép. Giữ các bằng chứng riêng ngoài Git.

- `SUMMARY.md`, `STATUS.md`, `BUGS.md` và `QA-REPORT.md` ghi lỗi trước/sau, SHA, run ID, kết quả từng giai đoạn và hạn chế thực tế.
- `MODEL.md` ghi đường gọi model thật, điều kiện bỏ qua, thiết bị, latency, đối chứng, câu nào đã được AI hỗ trợ trên dữ liệu thử và cách tắt. `RETRIEVAL.md` ghi bảng từng bộ, phép thử riêng và nguồn. `MUSIC.md` cùng `TEACHING.md` ghi rubric, sai số, ví dụ và đánh giá học tập.
- `DATA-STATUS.md` và JSON ghi số ở mỗi trạng thái, 17 chủ đề, chỉ tiêu 100 và 50.000, số thiếu, bằng chứng quyền và việc chờ duyệt. `SOURCES.md` và `REVIEW.md` giải thích quy trình nhập lô hợp lệ, thẩm định, bất đồng và thu hồi.
- `READINESS.md`, `RUNBOOK.md`, `NEXT.md` ghi lệnh Windows có thể chạy lại, kiểm restore, rollback theo mốc, giới hạn và bước đầu phiên kế tiếp.

Trả lời chủ dự án ngắn gọn bằng tiếng Việt. Nêu nhánh và commit, các thay đổi đã dùng được, các phần chưa đạt, kết quả thật, ba ví dụ có thể thử, số lần model gọi và áp dụng, số train/dev/test thực, số thiếu quyền và chi phí. Không giao cho chủ dự án việc kỹ thuật Codex còn tự làm được. Khi công việc phụ thuộc người thật, ghi rõ ai cần xác nhận nội dung gì và đã chuẩn bị phiếu nào.

**Bắt đầu ngay.** Kiểm Git và backup kho, dựng đường cơ sở 7.0, tái hiện V01–V12, đo kết nối model cục bộ và triển khai 7.0.1. Tiếp tục qua mọi mốc trong phạm vi được phép. Nếu chưa đủ chứng cứ, bàn giao bản beta có thể chạy với trạng thái trung thực cho từng phần.
