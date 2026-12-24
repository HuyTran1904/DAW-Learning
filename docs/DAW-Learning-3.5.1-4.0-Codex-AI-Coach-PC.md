# DAW Learning · Prompt triển khai 3.5.1 → 4.0 trên PC

**Dành cho Codex trong VS Code · 23/12/2026 · Windows 11/10, máy tính bàn và laptop · FL Studio · tiếng Việt**

> Hãy đọc hết tài liệu này rồi trực tiếp làm việc trong repo. Bạn phụ trách phân tích, viết mã, chạy ứng dụng, kiểm thử, sửa sau kiểm thử, đánh giá chất lượng và bàn giao. Bắt đầu bằng việc xác nhận HEAD và tái hiện các ca lỗi 3.5.1. Tiếp tục qua các phiên bản theo thứ tự đến khi hoàn thành phần có thể thực hiện. Một bản kế hoạch, ảnh mockup, câu trả lời mẫu cố định hay danh sách TODO đều chưa hoàn thành nhiệm vụ.

## 1. Mục tiêu và các quyết định đã chốt

Người học là người mới, dùng MIDI và FL Studio, chưa thể tự phân biệt lỗi kỹ thuật với lựa chọn nghệ thuật. Sau một buổi học họ phải biết đang làm gì, nghe gì, chỉnh gì và cách kiểm tra xem thay đổi có ích hay không. Đích cuối là tự làm được một bản Pop R&B hoàn chỉnh, có thể giải thích các lựa chọn và áp dụng kỹ năng vào bài thứ hai.

| Bản | Kết quả người học phải dùng được |
|---|---|
| 3.5.1 | Nhận đúng hướng dẫn cho lỗi đang gặp, thấy câu trả lời ngay và tránh bị chấm sai mốc MIDI. |
| 3.6 | Hỏi bằng tiếng Việt tự nhiên qua nhiều lượt, đổi chủ đề và quay lại bài cũ đúng ngữ cảnh. |
| 3.7 | Học R&B, Neo-Soul, Pop hiện đại, Trap và Ballad bằng bài tập có âm thanh, nhạc lý và tiêu chí nghe. |
| 3.8 | Làm một bài từ dự án trống đến bản xuất, lưu dở và nhận hướng dẫn sát bước đang làm. |
| 3.9 | Nộp MIDI, mix hoặc stem, nghe lại bằng chứng, sửa một vấn đề rồi so bản A/B có kiểm soát. |
| 4.0 | Chọn cấu hình Coach bằng kết quả kiểm chứng, chạy được ngoại tuyến và có thể quay về cấu hình cũ. |

**Phạm vi PC duy nhất.** Không triển khai giao diện mobile, không thêm hoặc chạy kiểm thử điện thoại, không xóa test mobile cũ để lấy kết quả xanh. Giữ React/TypeScript, FastAPI, Python DSP, SQLite và các luồng V1 đang dùng. Không thay toàn bộ giao diện, bỏ tính năng hiện có hoặc đổi DAW mặc định. Giữ Waveform, EQ Analyzer, Drum Pad, Daily Quests, AI Coach và Skill Mastery. Dùng phong cách tối dịu, ưu tiên khả năng đọc và thao tác chuột, phím, MIDI.

**Chi phí và riêng tư.** Ưu tiên CPU và phần mềm sẵn có. Không yêu cầu mua FL Studio, plugin, khóa học hoặc GPU. Không gọi API trả phí, tạo tài khoản, tải model lớn hoặc gửi bài của người học lên mạng khi chưa được cho phép riêng. Giữ audio, MIDI, stems, bản ghi và hồ sơ trên máy. Bản mặc định phải hoạt động khi tắt mạng và không có Ollama. Các mục tiêu số mới trong tài liệu này là tiêu chí kỹ thuật đề xuất cho đợt triển khai, không phải bằng chứng sản phẩm đã đạt.

## 2. Nhận bàn giao đúng phiên bản

- Repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning), nhánh gốc `feature/daw-learning-3-3-teacher-pc`. Mốc đã kiểm tra [dbfc5af](https://github.com/HuyTran1904/DAW-Learning/commit/dbfc5af42a77509752a9f1da499f37b2027ffa61).
- Đọc `AGENTS.md` ở gốc và các thư mục sắp sửa, `README.md`, cuối `TASKS.md`, đầu `docs/coach-roadmap/STATUS.md` và `NEXT.md`. Đọc phần liên quan trong `BUGS.md`, `EVALUATION.md`, `QA-REPORT.md`, `TEACHER.md`, `KNOWLEDGE.md`, `MODEL-BENCHMARK.md` và `RELEASES.md`. Ưu tiên hành vi thực tế tại HEAD. Prompt này đủ ca tái hiện nếu không có tệp review cũ.
- Chạy `git status --short --branch`, `git remote -v`, `git log -5 --oneline`, `git rev-parse HEAD`. Nếu có mạng, fetch nhánh gốc, kiểm tra quan hệ tổ tiên và thay đổi mới. Khi HEAD đã tiến xa hơn, giữ tiến độ, chỉ làm phần còn thiếu. Không reset về dbfc5af. Giữ file đang sửa, prompt chưa theo dõi, thư viện, secrets và log cũ. Dùng nhánh làm việc riêng `feature/daw-learning-4-coach-pc` hoặc tiếp tục nhánh triển khai đã tồn tại nếu đúng lịch sử. Không merge, push, tag phát hành hoặc triển khai ra ngoài trong nhiệm vụ này.
- Theo dõi bản thực tế, phiên bản schema và phiên bản nội dung riêng. Tạo thư mục chạy mới ở `.local-grading/road40/<version>/<run-id>/`. Không chỉnh trên DB cá nhân. Mỗi nhóm test có DAW_LIBRARY, DAW_KB, TMP, TEMP và PC_STAGE riêng. Không lưu tệp thô, đường dẫn cá nhân, câu hỏi thật hoặc ảnh riêng tư vào Git.
- Định vị mã theo trách nhiệm. Sau refactor, tìm hàm tương đương nếu đường dẫn đã thay đổi.

| Trách nhiệm | Điểm bắt đầu |
|---|---|
| Nhận diện mục đích, phân tích câu | `coach/intent.py`, `coach/task_concepts.py`, `coach/music_terms.py`, `coach/chord_search.py` |
| Kho nguồn, xếp hạng, thu hồi | `coach/knowledge.py`, `coach/hybrid.py`, `coach/review.py`, `coach/study_groups.py` |
| Chọn bài, hội thoại, lập bài tập | `api/coaching.py`, `api/teaching.py`, `api/lesson_plan.py`, `api/mix_lesson.py` |
| Nộp bài, đo nhạc, tiêu chí nghe | `api/review.py`, `coach/studio_review.py`, `coach/midi_reference.py`, `coach/music_readings.py`, `coach/genre_checks.py` |
| Trải nghiệm và lưu tiến độ | `frontend/src/MixCoach.tsx`, `CoachPlayer.tsx`, `CoachMemory.tsx`, `StudioReview.tsx`, `reviewExample.ts`, `reviewSchedule.ts`, `submissionMetrics.ts`, `mix.css` |
| Kiểm thử và chạy máy chủ | `api/e2e.py`, `api/preview.py`, `frontend/e2e/server.ts`, `tools/`, `tests/` |

### Số đo đối chiếu trước khi sửa

Tại dbfc5af, 510 bản ghi, 508 bài có bài tập trên 396 URL, 500 mục thuộc 11 nhóm và 8 bổ sung. 151 cặp A/B theo danh mục, trong đó 94 cho FL Studio. Kiểm kê lại bằng mã. Không trình bày số nguồn như số bài đã được producer duyệt.

| Bộ 150 câu khóa | Hit@1 | Hit@3 | MRR@5 | Nguồn chính khớp | Khác nguồn đích | Thiếu nguồn |
|---|---:|---:|---:|---:|---:|---:|
| Cấu hình công cụ mặc định | 128 | 140 | 0,8911 | 127 | 18 | 5 |
| Truyền FL Studio vào tìm kiếm và Coach | 126 | 139 | 0,8811 | 125 | 20 | 5 |

Lượt kiểm tra độc lập trên Linux đã qua 2.521 pytest, bỏ qua 2 launcher Windows, qua 53 frontend unit, lint và build. Trong 121 ca PC, 116 qua ngay, 2 ca phiên học qua khi chạy lại tuần tự, 2 ca zoom đòi Edge thật và 1 ca lỗi bind khi restart trên Linux. Đó là số lịch sử. Chạy lại tại phiên bản đang làm, báo số thực. Chưa có xác nhận độc lập về độ chính xác chuyên môn.

## 3. Cách làm việc cho mọi phiên bản

1. Lập bảng ngắn các hạng mục đã có, còn thiếu, lỗi tái hiện, tiêu chí hoàn thành. Bắt tay làm ngay. Tận dụng module và hợp đồng sẵn có. Tách logic nhạc lý, DSP và truy xuất khỏi React, Streamlit, LLM.
2. Với mỗi lỗi, viết ca hồi quy trước. Ghi đầu vào, kết quả sai tại HEAD, điều mong đợi và vì sao. Nếu lỗi đã được sửa, thêm hoặc xác nhận ca canh giữ. Không tái tạo lỗi giả để có log đỏ.
3. Sửa theo từng cụm nhỏ, chạy test liên quan, kiểm tra lại tình huống ngược và dữ liệu cũ. Với thay đổi API, tái sinh `frontend/src/models.ts` bằng `python -m api.contracts`, kiểm tra diff, sinh lần hai phải ổn định. Không sửa tay tệp sinh.
4. Cuối mỗi phiên bản chạy bộ kiểm tra chung ở mục 10 và các ca riêng của phiên bản, build mới, mở ứng dụng thật, kiểm tra ít nhất một hành trình trọn vẹn qua giao diện. Ghi log, mã thoát, đường dẫn ảnh và các giới hạn. Chụp ảnh từ dữ liệu thử. Test giao diện đơn thuần không đủ cho một tính năng cần kiểm tra âm thanh.
5. Khi có lỗi, sửa nguyên nhân và chạy lại. Giữ cả kết quả lần đầu và lần chạy lại. Không xóa assertion, giảm ngưỡng, tăng timeout hàng loạt, thay kết quả đo bằng fixture hay đánh dấu bỏ qua để qua test. Không biến kiểm tra hardware, Edge, model thật hoặc con người thành PASS nhờ mock.
6. Cập nhật `TASKS.md` sau từng phần, `STATUS.md`, `NEXT.md`, `BUGS.md`, `QA-REPORT.md` và tài liệu tương ứng sau mỗi bản. Commit cục bộ theo cụm đã kiểm, chỉ stage tệp do mình sửa. Giữ nguyên các thay đổi ngoài phạm vi. Ghi rõ SHA đã test và SHA chỉ thay tài liệu nếu có.
7. Trạng thái hợp lệ gồm PASS, FAIL, BLOCKED, NOT_RUN, PARTIAL. Lỗi gây mất dữ liệu, lộ dữ liệu hoặc chấm sai đã biết phải chặn việc bật tính năng liên quan. Khi thiếu thiết bị, người duyệt, model hay quyền nguồn, ghi rõ phần bị chặn và làm tiếp các việc độc lập, dùng cờ tắt mặc định nếu cần. Không đợi người dùng xác nhận sau từng bản. Không tuyên bố phát hành khi còn điều kiện bắt buộc chưa đạt.

## 4. Bản 3.5.1 · Sửa lỗi đã tái hiện

### 4.1. Định tuyến câu hỏi và tiêu đề câu trả lời

Mở `/studio/analyze`, FL Studio, Mới học, Ollama tắt, không gắn tệp. Thử riêng từng câu bằng API và trình duyệt. Sau đó thử trong hội thoại có chủ đề cũ, có tệp đang chọn và có trường thể loại. Tách mục tiêu chính, đối tượng, giọng, số ô, số chỉ nhịp, thể loại và tình huống cần xử lý sự cố.

| ID | Câu người học | Lỗi từng thấy | Tiêu chí sửa |
|---|---|---|---|
| R01 | Tôi muốn viết vòng hợp âm R&B hiện đại 4 ô nhịp ở giọng Rê thứ, nên bắt đầu thế nào? | Dạy đếm 3/4 | Giữ Rê thứ, mục tiêu hòa âm, R&B, độ dài 4 ô. Dẫn vào bài phù hợp, cho ví dụ sáng tạo có thể thử hoặc hỏi thiếu dữ kiện cụ thể. |
| R02 | Vòng hợp âm neo soul 8 ô nhịp | Dạy đếm 3/4 | Hiểu độ dài 8 ô. Hỏi giọng nếu cần, có thể đề nghị một giọng mặc định và nêu rõ lựa chọn. |
| R03 | Gợi ý hợp âm cho một bài R&B ở giọng C thứ | Chuyển sang bài mượn hợp âm trong giọng trưởng | Giữ C thứ. Nêu chức năng và cách thử ít nhất một vòng khả thi, phân biệt hợp âm ngoài giọng có chủ ý. |
| R04 | export không được trial không export được | Chỉ Split mixer tracks | Hỏi định dạng, bước bị kẹt và thông báo lỗi. Phân biệt xuất bản nghe, stem, MIDI và mở lại dự án. Xác minh giới hạn đúng phiên bản bằng tài liệu Image-Line trước khi khẳng định. |
| R05 | Tôi bấm export WAV mà FL Studio không ra file | Chỉ đưa các bước xuất thông thường | Hướng dẫn chẩn đoán theo triệu chứng, thư mục đích, vùng render và thông báo, có bước xác nhận. |
| R06 | Tôi đã lỡ ctrl a làm sao để tắt | Trống | Nếu thiếu ngữ cảnh, hỏi Piano Roll hay Playlist. Nếu biết editor, hướng dẫn bỏ chọn và bước kiểm nhìn thấy. |
| R07 | Cách bỏ chọn sau khi nhấn Ctrl A trong Piano roll FL Studio? | Hiểu deselect nhưng tiêu đề dạy rút nốt | Tiêu đề và hành động đầu tiên cùng nói về bỏ chọn. Nêu thao tác đã xác thực. |
| R08 | Cách để tô đen 1 vùng trong piano roll | Tiêu đề rút ngắn nốt | Phân biệt chọn nốt và chọn khoảng thời gian để phát lặp, hướng dẫn theo đúng mục tiêu. |
| R09 | Tôi thu nó bị dài hơn rồi bây giờ cắt ngắn lại phần thừa như nào | Trống | Dùng ngữ cảnh hợp lệ hoặc hỏi nốt MIDI, clip Playlist hay file âm thanh. Nêu cách thử có thể hoàn tác. |
| R10 | Làm sao để kick và 808 không đè lên nhau trong Trap? | Chỉ nói bass đi cùng kick | Tách trùng thời điểm, đuôi nốt và che phổ. Hướng dẫn solo, nghe ghép và thử một thay đổi. Không khẳng định đã đo khi thiếu stem. |
| R11 | Mình muốn làm một bài Pop R&B từ đầu đến cuối thì làm những gì? | Trống | Đề xuất lộ trình ngắn, hỏi tiến độ và cho bắt đầu bước cụ thể. Kết nối dự án hướng dẫn ở 3.8. |
| R12 | Cách làm cho vocal R&B dày hơn? | Điền thể loại làm câu trả lời nhảy sang reverb | Giữ mục tiêu làm dày vocal. Nêu cách thử thu đúp hoặc bè, so mức nghe, nhận diện khi hiệu ứng làm mờ lời. |

- Tái hiện riêng `Hướng dẫn viết vòng hợp âm R&B 4 ô nhịp`. Tại mốc cũ, `mt-timesignature` được 13,193 điểm còn `mt-bestsellerprogression` được 9,075. Đổi thành “4 bars” cho kết quả khác. Sửa cách nhận diện và tính điểm ở mức khái niệm. Không khóa vào số điểm, chuỗi nguyên văn hay duy nhất một ID nguồn.
- Tách “4 ô nhịp”, “ô nhịp thứ 4”, “4/4”, “ở giây thứ 4”, “4 hợp âm”. Giữ đúng câu đối chứng “Đếm 3/4 như nào?”, “Đặt số chỉ nhịp 6/8 trong FL”, “Xuất WAV riêng từng Insert”. Đổi thể loại không được xóa mục tiêu. Đổi từ “không đè” sang “đánh chung nhịp” phải thay hướng dẫn.
- Kiểm tra `api/coaching.py` tại chỗ cắt `candidates[:1]` và lấy `exercise.question` làm tiêu đề. Tách tìm ứng viên, xác nhận phù hợp với thao tác, chọn nguồn và trình bày. Khi cần hỏi lại, đưa tối đa ba lựa chọn hữu ích. Chỉ trích dẫn nguồn thực sự hỗ trợ nội dung. Không cho model suy diễn tài liệu đã bị thu hồi.
- **Kiểm thử** mỗi R01–R12 có câu gốc, ít nhất hai cách diễn đạt khác và một ca gần nghĩa nhưng cần đáp án khác. Tối thiểu 48 ca API có assertion về ý định, ràng buộc, nội dung cần/không được xuất hiện và hành động tiếp. R01, R04, R07, R09, R10, R11 phải có luồng giao diện. Giữ ca MIDI im khi chuột vẫn kêu, thu nốt, Pattern 2, FPC, D9, E♭maj9, F♯m9 và Dmaj9 qua ôn lại và nghe mù.

### 4.2. Chấm đúng ô, phách MIDI

`coach/studio_review.py::grid` từng gom mọi sự kiện time_signature vào một tập hợp, làm mất tick bắt đầu. Tạo fixture MIDI type 0, 480 PPQ, 120 BPM, lane 36, division 1, swing 0, delay 0, origin 0. Nốt bắt đầu ở tick 0, 480, 960, 1440, 1920, 2400, 2880, 3360, velocity 100, độ dài 48 tick. Chèn time_signature 3/4 tại tick 1920 trước note_on cùng tick, ban đầu không khai báo số chỉ nhịp.

- Hiện trạng sai là tại 1,5 giây, nốt tick 1440 bị gán ô 2 phách 1. Với phần đầu 4/4, đó là ô 1 phách 4. So sánh file khai báo 4/4 ở tick 0 với file ngầm định. Hai cách phải nhất quán.
- Lưu bản đồ sự kiện theo thời gian. Bản vá tối thiểu từ chối vùng thực sự đổi nhịp với hướng dẫn chia đoạn như cơ chế hiện có, trước khi tính hoặc lưu điểm. Nếu hỗ trợ nhiều vùng, phải xác minh mốc bắt đầu và chuyển tiếp chính xác. Giữ tệp 3/4 từ tick 0, sự kiện lặp cùng nhịp, không khai báo nhịp và đổi tempo hợp lệ.
- Thêm ca 6/8 xuất hiện muộn, nhiều track, thông báo mâu thuẫn tại cùng tick, nốt quanh biên, pedal, swing, tempo change, origin khác 0 và âm lấy đà. Test cả `grid`, `api/review.py`, giao diện nộp và lịch sử. Không âm thầm áp nhịp cuối cho cả tệp, không đếm lần bị từ chối vào tiến độ.

### 4.3. PC, phiên bản và độ ổn định

- Ở `/studio/analyze`, nhập “Hợp âm D9 gồm những nốt gì?”, nhấn Hỏi Coach rồi thử lại bằng Enter. Trước sửa, đầu article ở y=903 px và scrollY=0 tại 1366×768, 1440×900, 1920×1080. Đưa tóm tắt và hành động đầu tiên vào tầm nhìn khi có câu trả lời. Có thông báo trạng thái dễ tiếp cận. Giữ focus nếu người dùng đang nhập câu khác, tôn trọng giảm chuyển động. Bảo vệ trả lời đến trễ, bấm hai lần và đổi tệp khi đang xử lý.
- Playwright phải kiểm vị trí thực khi câu trả lời vừa xuất hiện, trước các lệnh có thể tự cuộn. Dùng bounding box hoặc IntersectionObserver, kiểm che lấp bởi header, thêm ảnh khi lỗi. Thử cả trả lời ngắn, dài, lỗi và câu hỏi làm rõ.
- Khắc phục nhãn `frontend/src/version.ts` còn 3.3.1 beta. Dùng một nguồn phiên bản cho từng thành phần và phân biệt phiên bản ứng dụng, Coach, dữ liệu nếu khác nhau. Chỉ hiển thị phiên bản đã thực sự triển khai.
- Tái hiện `recovery.spec.ts` trên Linux. Chẩn đoán cũ là Errno 98 khi bind lại cổng. Kiểm quá trình đóng, chờ exit và tái sử dụng địa chỉ phù hợp hệ điều hành trong máy chủ test. Bản thử SO_REUSEADDR trên Linux đã qua một lần. Không bật bừa trên Windows, không làm hai tiến trình ghi chung DB, không đổi cổng khiến test mất ý nghĩa. Chạy restart liên tiếp ít nhất 5 lần, xác nhận không nhân đôi kết quả.
- Tái kiểm `session-pc.spec.ts` ở 1366 và 1920 với một worker rồi cấu hình song song. Truy nguyên chờ audio, khởi động máy chủ, tài nguyên dùng chung và trạng thái sẵn sàng. Giữ log các lượt quá 30 giây. Không dùng sleep cố định để che tranh chấp. Chạy zoom thật bằng Edge trên Windows. Phân biệt kết quả mô phỏng DPR và zoom gốc.
- Rà cảnh báo Starlette/AnyIO, Altair và Vite. Sửa trong mã dự án nếu phù hợp, tài liệu hóa phần thuộc phụ thuộc chưa thể nâng an toàn. Tránh nâng cả hệ phụ thuộc chỉ để tắt cảnh báo.

**Qua 3.5.1 khi** các ca hồi quy chức năng trên đạt, không có lỗi chấm nhịp âm thầm, phản hồi hiển thị đúng và không làm hỏng lưu/khôi phục. Nếu thiếu Edge hoặc một hệ điều hành, ghi rõ phần chưa xác minh. Ghi riêng điểm truy xuất và tiếp tục 3.6 nếu chưa đạt.

## 5. Bản 3.6 · Hiểu câu hỏi và dạy qua nhiều lượt

### Luồng xử lý

1. Giữ câu gốc song song với bản chuẩn hóa. Hỗ trợ tiếng Việt có dấu, không dấu, viết tắt và thuật ngữ Anh–Việt. Không làm mất khác biệt giữa D9/Dmaj9/Dm9, C♯/C♭, 3/4 và 00:34, R&B/RnB, “thử” và “thứ”. Nhận diện phủ định, yêu cầu giải thích, sáng tác, xử lý sự cố, đo file, so phiên bản và ôn bài.
2. Tạo trạng thái hội thoại có kiểu dữ liệu rõ ràng. Chỉ mang theo những trường còn hợp lệ như DAW, editor, tác vụ, giọng, số ô, tempo, thể loại, phần bài, nguồn còn hiệu lực và ví dụ nhạc. Thứ tự ưu tiên là lời nói rõ ở lượt hiện tại, câu hỏi đang chờ làm rõ, ngữ cảnh liên quan gần nhất, sở thích hồ sơ. Nếu có xung đột chưa phân giải được, hỏi một câu.
3. Tách trạng thái phiên khỏi ghi nhớ dài hạn. Mặc định không lưu hội thoại hay tệp thô. Cho phép lưu, xem, xóa, chuyển hồ sơ, dự án và khôi phục dữ liệu đúng phạm vi. Đổi thể loại giữ tệp khi tương thích, không tái sử dụng điểm diễn giải cũ. Đổi hồ sơ, dự án hoặc thu hồi nguồn phải loại dữ liệu không còn hợp lệ. Hủy yêu cầu và bỏ phản hồi cũ nếu cần.
4. Dùng FTS5 làm mốc. Kiểm tra từ đồng nghĩa, xếp hạng theo nhiệm vụ, phân biệt không tìm thấy ứng viên, tìm thấy nhưng loại nhầm, xếp hạng sai và chọn sai nguồn khi tạo đáp án. Chỉ dùng hybrid khi có model tại chỗ, quyền hợp lệ và bằng chứng tốt hơn. Không bật lại phần tử bị thu hồi qua cache, ôn bài hoặc plugin.
5. Câu trả lời đầu tiên nên ngắn, trực tiếp, đưa thao tác có thể thử ngay. Có thể mở rộng “Vì sao”, “Nghe A/B”, “Cách tự kiểm tra”, “Nguồn và giới hạn”. Phân biệt điều đo được, giả thuyết và gợi ý sáng tạo. Không liệt kê điều khiển không tồn tại hoặc tự nhận đã nghe khi không có dữ liệu.
6. Với dữ kiện về FL Studio, xác minh theo tài liệu hãng và phiên bản. Với sáng tạo, ghi rõ ví dụ tự biên soạn. Với thiếu bằng chứng, đề nghị đúng tệp hoặc một câu làm rõ. Không tự động gửi WAV khi chỉ hỏi lý thuyết.

### Kiểm thử và nghiệm thu

- Tối thiểu 30 hội thoại phát triển mới, 4–8 lượt mỗi hội thoại, gồm đổi chủ đề, sửa ý, quay lại, phủ định, viết không dấu, mở ứng dụng lại, thiếu dữ liệu, tệp đổi giữa chừng và nguồn bị thu hồi. Bảo toàn bộ 50 hội thoại cũ. Tách kiểm hợp đồng và đánh giá nội dung.
- Luồng mẫu A “Làm R&B 4 ô Rê thứ” → “cho dễ đánh hơn” → “đổi sang 8 ô” → “thử nghe” → “giờ làm trống” → “quay lại hợp âm”. Không đổi giọng vô cớ hoặc phát mẫu không trùng nốt hiển thị.
- Luồng mẫu B “Em lỡ quên thu” → “em dùng phím MIDI” → “còn nếu là micro?” → “vậy xuất riêng từng kênh” → “không, chỉ xuất một bản nghe”. Phải thay đúng tác vụ.
- Luồng mẫu C nộp WAV → hỏi đo một khoảng → hỏi về Pattern 2 → chọn file khác → hỏi lại mốc cũ. Không đưa số đo file A thành nhận xét file B. Thử hai tab, hủy và retry.
- Báo Hit@1, Hit@3, MRR@5, nguồn chính thực dùng, không nguồn, hỏi lại phù hợp, câu lạc đề và phát biểu thiếu bằng chứng. Giữ ngưỡng chuẩn ≥85%, ≥92%, ≥0,90. Chạy thêm cấu hình FL Studio và đặt mục tiêu tương đương. Đóng băng tập dành riêng cho FL khi có người xác nhận câu và nguồn. Không tự thay nguồn đích của tập chung.
- Nếu điểm chưa đạt, ghi FAIL, điều tra bằng tập mở. Không đọc câu, nhãn, phản hồi chi tiết hoặc tạo luật riêng từ tập held. Chỉ chạy cổng khóa sau khi hoàn thành thay đổi đã định trước. Không dùng kết quả aggregate để dò từng câu. Ngừng tối ưu khi thiếu dữ liệu độc lập, giữ thử nghiệm sau cờ và hoàn thành phần độc lập tiếp theo.

## 6. Bản 3.7 · Giáo trình chuyên sâu theo dòng nhạc

Kiểm kê bài hiện có theo kỹ năng, thể loại, cấp độ, điều kiện vào học, nội dung thực hành, đầu ra và nguồn. Tìm khoảng trống cụ thể trước khi thu thập thêm. Tích hợp giáo trình vào Tìm bài học, Lộ trình, Coach và Lịch ôn. Tận dụng bài hiện có nếu đáp ứng đủ yêu cầu.

| Lộ trình | Bài thực hành trọng tâm | Đầu ra có thể kiểm |
|---|---|---|
| Contemporary / Alternative R&B, Pop R&B | Pocket, khoảng nghỉ, hợp âm 7/9, bass và vocal đối đáp | 8 ô có hai biến thể groove, MIDI hợp âm, nghe trước/sau |
| Neo-Soul | Voice leading, nốt chung, đảo hợp âm, nhấn lệch phách, dynamics | Hai cách xếp cùng vòng, so chuyển động bè và cảm giác |
| Modern Pop, Synth Pop, V-Pop | Hook, motif, tương phản verse/chorus, lớp âm thanh, vocal | Verse và chorus, so khả năng nhận ra hook sau thay đổi |
| Trap, Melodic Trap và Hip-hop | Tuning 808, độ dài bass, kick, half-time, hi-hat roll | Pattern trống và bass, stem đồng bộ, hai cách xử lý low end |
| Pop Ballad hiện đại | Piano, bass, khoảng thở, phát triển động lực, khoảng trống cho giọng hát | Hai đoạn có đường nét khác nhau và bản phối rút gọn |

- Mỗi lộ trình có tối thiểu 6 bài thực hành hữu dụng và 1 bài tổng hợp. Bao phủ nhịp, hòa âm, melody/hook, bass, sound selection, bố cục, vocal, mix và kiểm tra master ở cấp toàn giáo trình. Mỗi bài có mục tiêu, điều kiện học, ví dụ FL Studio bằng công cụ sẵn có, bài nghe, bài làm, lỗi thường gặp, cách tự kiểm, ngoại lệ, gợi ý khi mắc, tài liệu và bài kế tiếp. Không dùng chung một bài chỉ đổi tên thể loại.
- Bài nghe cần ít nhất hai cặp A/B đặc thù cho mỗi lộ trình. Có thể dùng audio tự tổng hợp hoặc nội dung được cấp phép. Với ví dụ có MIDI, đối chiếu nốt, thời điểm, nhịp, tempo, chiều dài, preview và tệp xuất. So A/B cân mức khi phù hợp, báo rõ khi độ lớn chính là yếu tố điều khiển. Ẩn mọi gợi ý lộ đáp án trong chế độ mù, kể cả nhãn hỗ trợ đọc màn hình.
- Phân biệt bắt buộc của **bài tập** với lựa chọn âm nhạc. Không chấm sai vì không dùng hợp âm 9, không đúng một BPM, cố ý đánh sau phách hay khác gu người soạn. Bổ sung ví dụ khi sự phá cách là có chủ ý.
- Ưu tiên nguồn gốc rõ ràng như tài liệu Image-Line, giáo trình nhạc lý có giấy phép phù hợp, nghiên cứu/tiêu chuẩn đo và bài giảng của producer có tên. Lưu tác giả, tiêu đề, URL, mục hoặc mốc, ngày truy cập, phiên bản, nội dung tự biên soạn, phạm vi hỗ trợ, trạng thái duyệt, quyền lưu/trích dẫn/nhúng/huấn luyện/phân phối riêng biệt. Kiểm tra thực sự nguồn có hỗ trợ phát biểu. Không suy quyền train từ quyền đọc, mua hoặc nhúng. Không vượt đăng nhập, paywall, DRM hay hạn chế truy cập. Nếu thiếu quyền, dùng liên kết và bài tự viết phù hợp hoặc đánh dấu chờ.
- **Nghiệm thu** kiểm tự động đủ trường, không vòng lặp điều kiện tiên quyết, ID ổn định, phát hiện trùng, liên kết mở đúng mục, bài bị gỡ biến mất cả trong ôn tập. Mở một hành trình từ đầu đến bài tổng hợp cho mỗi thể loại qua PC. Chạy `tools.coverage35` và `tools.study_navigation35`. Xác minh riêng từng mẫu nghe mới, ghi rõ bài nào chưa có người chuyên môn duyệt.

## 7. Bản 3.8 · Dẫn người mới làm xong một bài nhạc

Xây tính năng **Làm bài nhạc đầu tiên** ngay trong luồng học hiện có. Trước tiên hoàn thiện Pop R&B, sau đó tái sử dụng luồng cho các thể loại 3.7 với hướng dẫn đúng phong cách. Người học có thể khởi đầu bằng loop, MIDI, vocal hoặc dự án trống, chọn bài có lời hoặc instrumental. Không bắt buộc tai nghe chuyên dụng, phần cứng MIDI hay plugin trả phí.

| Chặng | Việc học viên làm | Coach kiểm thế nào |
|---|---|---|
| 1. Ý tưởng | Chọn cảm xúc, phong cách, giọng và tốc độ thử | Ghi mục tiêu, gợi ý hai điểm khởi đầu và cách chọn |
| 2. Vòng hợp âm | Chơi hoặc vẽ 4–8 ô trong Piano Roll | Đọc MIDI nếu có, nêu nốt chung và hai cách xếp bè |
| 3. Groove | Dựng kick, clap/snare, hat | So lưới, swing và mốc đầu. Cho thử bản thẳng và bản có nhấn nhá |
| 4. Bass | Làm bassline và kiểm âm vực | So cùng kick, thử thay độ dài, đánh giá theo ý đồ |
| 5. Hook | Tạo motif, lặp và biến đổi | Bài thử hát lại hoặc nghe giấu tên, kiểm khoảng nghỉ |
| 6. Bố cục | Phát triển loop thành các phần hoàn chỉnh | Dùng marker xác nhận đoạn, nghe chuyển tiếp cả trước và sau |
| 7. Lead/vocal | Thu giọng hoặc phối nhạc cụ dẫn | So lead riêng và với đệm, phân biệt tín hiệu thiếu và lỗi đã đo |
| 8. Mix | Balance, EQ, dynamics, stereo, không gian | So A/B cùng mốc, ưu tiên một thay đổi dễ nghe |
| 9. Bản xuất | Kiểm đỉnh, mức nghe, mono, phần đầu/đuôi và file nghe lại | Kiểm bản xuất nếu được cung cấp. Không mặc định một mức LUFS là tiêu chuẩn hay |
| 10. Tổng kết | So bản đầu với bản cuối, ghi quyết định và bài tiếp theo | Nêu cải thiện có bằng chứng, điều chưa biết và một bài vận dụng khác |

- Mỗi màn hình ưu tiên một hành động chính. Có nghe thử, hướng dẫn FL Studio từng bước, lý do, cách kiểm, trợ giúp khi bí, lưu dở, quay lại, bỏ qua có lý do và luyện lại. Tách đã đọc, đã thử, đã nộp, đã tự kiểm và đã được duyệt. Không gán thành thạo từ một lần nộp, XP hay tự đánh giá.
- Lưu trạng thái tối thiểu theo hồ sơ/dự án và phiên bản cấu trúc. Nếu thay đổi giọng, tempo hoặc đoạn, đánh dấu bài phụ thuộc cần kiểm tra lại và giữ bản cũ. Phiên sau cho biết cần chọn lại tệp nào nếu chỉ lưu chỉ số. Mọi migration cần backup, rollback, kiểm toàn vẹn và chống ghi đè giữa tab. Không tuyên bố có thể khôi phục FLP nếu chỉ có MIDI hoặc WAV.
- **Nghiệm thu** tạo dự án Pop R&B mới, đi đủ 10 chặng với dữ liệu mẫu tự tạo; đóng và mở lại tại các chặng 2, 6, 9; sửa một đoạn; đổi dự án rồi quay về; hoàn thành và bắt đầu bài thứ hai. Lặp hành trình instrumental không vocal. Kiểm mất mạng, hủy upload, file sai, thiếu stem, mất phản hồi sau lưu, hai tab, khôi phục bản cũ, không nhân XP. Một lượt chạy với fixture phải ghi rõ là mô phỏng. Ghi riêng biên bản kiểm thử xuất WAV/MIDI trong FL Studio thật nếu có.

## 8. Bản 3.9 · Chấm bài có thể kiểm chứng

### 8.1. Dữ liệu và kết luận được phép

| Đầu vào | Có thể báo khi đủ điều kiện | Điều phải thận trọng |
|---|---|---|
| Một MIDI | Nốt, velocity, độ dài, vị trí theo tempo và lưới đã chọn | Không biết sample, mix, ý đồ swing hay nốt thiếu nếu không có đích |
| MIDI bài và mẫu | Ghép một-một, nốt thiếu/thừa, mức lệch của cặp ghép | Đồng bộ thời gian, pedal, note-on lặp, đổi tempo, hợp âm dày |
| Giọng đơn khô + MIDI | Sai lệch cent và vùng đo được | Im lặng, vibrato, luyến, nhầm octave, nhạc đệm, độ tin cậy thấp |
| Hai stem cùng mốc | Đo vùng chồng dải, chỉ đoạn để nghe solo/ghép | Trùng phổ không tự chứng minh che lấp hoặc mất rõ lời |
| Stereo mix | Loudness, độ động, mono, peaks, cân bằng phổ, biến đổi theo đoạn | Không suy chính xác plugin, nốt từng bè, lỗi hòa âm hoặc nguyên nhân khi thiếu dữ liệu |
| Marker người dùng | Đối chiếu verse, hook, chuyển đoạn và tương phản đo được | Không xác nhận cấu trúc chỉ từ RMS, không khẳng định bài hay từ chỉ số |

- Mỗi nhận xét có mã tiêu chí, dữ liệu đầu vào, đoạn giây hoặc ô/phách, số đo và đơn vị nếu có, cách đo, giới hạn, cách nghe lại, một thao tác FL Studio và cách hoàn tác/kiểm lại. Ghi rõ “đo được”, “cần nghe kiểm chứng”, “gợi ý sáng tạo” hoặc “thiếu dữ liệu”. Không phát sinh điểm tự tin từ cảm giác của LLM. Không dùng điểm tổng 100 nếu chưa hiệu chuẩn.
- Giữ nguyên bảy loại kiểm tra hiện tại. Đánh giá riêng groove, voicing, hook, bass/drums, arrangement, âm sắc, vocal, mix và master theo mục tiêu bài. Đánh dấu không áp dụng cho phần thiếu. Với một bản stereo có thể đề nghị nghe một chỗ đáng chú ý, kèm căn cứ và phương án thử, không tự nhận đã tách được từng nhạc cụ.
- Giao diện đưa một điểm đang làm tốt khi có căn cứ, tối đa ba việc cần ưu tiên và một việc làm ngay. Nút phát đi đến đúng vùng trên Waveform. A/B giữ mốc và trạng thái lặp. Có nghe từng stem, nghe ghép và cân mức khi phù hợp. Kiểm riêng so bản khác tốc độ, khác điểm xuất, thời lượng, sample rate, số kênh, khoảng lặng đầu và đuôi clipping. Khi không so được phải giải thích lý do.
- Tách peak mẫu và đỉnh nội suy, nêu sai số biên, ghi chính xác cách đo. Kiểm chéo bằng công cụ độc lập khi có. Không gọi một phép nội suy bất kỳ là true peak đạt chuẩn. Xác minh phép đo bằng tín hiệu gốc và dung sai định trước.
- Lưu lịch sử theo dự án, mục tiêu, tham số đo, phiên bản thuật toán và ngày. Chỉ kết luận tiến bộ khi so được cùng điều kiện. Cho học viên nghe và quyết định giữ A hoặc B. Không tự coi B tốt hơn vì nộp sau. Tránh kết luận người học yếu một kỹ năng từ nhiều lượt cùng ngày.

### 8.2. Bộ kiểm thử và thẩm định

1. Tạo tối thiểu 42 ca kỹ thuật xác định được đáp án, trải đều 7 loại nộp bài, mỗi loại gồm đúng, lỗi có kiểm soát, sát ngưỡng, thiếu đầu vào, trường hợp nghệ thuật dễ chấm oan và bản đã chỉnh. Với ca sáng tạo chỉ kiểm hệ thống có tránh khẳng định quá mức và có đưa thử nghiệm hợp lý. Tạo dữ liệu bằng mã có seed, lưu công thức tạo, đáp án độc lập, đơn vị, dung sai và lý do. Không dùng chính hàm đang kiểm làm lời giải.
2. Kiểm time shift, thay gain, khoảng lặng, A=B, đảo A/B, tệp lệch mốc, clipping, ngược cực tính, MIDI note-off và pedal. Các phép đo phải bất biến hoặc thay đổi đúng dự đoán. So chỉ số bị ảnh hưởng và chỉ số cần giữ nguyên. Lỗi dữ liệu phải giải thích được bằng tiếng Việt, không tạo báo cáo giả.
3. Tạo gói duyệt cục bộ cho bài của người thật có quyền sử dụng. Mục tiêu pilot tối thiểu 12 đoạn thuộc nhiều phong cách và trình độ, kèm A/B khi có. Ghi riêng nguồn, quyền, mục tiêu nghệ thuật, lịch sử sửa và tình trạng đồng ý. Không đưa bài thật lên Git. Không thay bài thật bằng nhạc tổng hợp rồi ghi đạt.
4. Dùng lại `tools.teacher_dialogues35`, `tools.review_dialogues35` và giao diện duyệt sẵn có khi phù hợp. Tách vai trò giáo viên/producer đánh giá đúng sai với người mới đánh giá dễ hiểu và làm theo được. Đánh giá 50 hội thoại hiện có và các ca âm thanh bằng phiếu phù hợp từng loại. Mỗi phiếu độc lập, ẩn cấu hình model, không điền sẵn. Người duyệt ghi đúng trọng tâm, căn cứ, lỗi quan trọng, thao tác có làm được, mức hữu ích và ghi chú. Không tính bỏ trống hoặc “không chắc” thành đồng thuận. Tách bất đồng, thiếu phiếu và lỗi có thể gây hiểu sai.
5. Tạo biên bản thử nhiều buổi cho người mới trên PC. Kiểm khả năng hoàn thành nhiệm vụ, tự giải thích thay đổi, nhận biết khác biệt và áp dụng sang ví dụ mới sau một khoảng nghỉ. Nếu chưa có người tham gia, hoàn tất công cụ, ca mô phỏng và hướng dẫn, ghi NOT_RUN cho thẩm định thật.

**Qua kỹ thuật 3.9 khi** 42 ca có đáp án cùng các ca hồi quy liên quan đều qua, các trường hợp thiếu dữ liệu không phát sinh kết luận vô căn cứ, UI trỏ đúng mốc và so sánh đúng dự án. **Qua thẩm định chuyên môn** cần phiếu thật, không còn nhận xét sai nghiêm trọng chưa xử lý và có người phụ trách xác nhận. Giữ nhãn thử nghiệm đến khi đủ bằng chứng. Báo kết quả theo từng loại bài, cỡ mẫu và giới hạn, không đưa ra phần trăm chính xác chung cho toàn bộ âm nhạc.

## 9. Bản 4.0 · Nâng cấp AI Coach bằng thực nghiệm

Đọc đường đi thực tế từ form đến phản hồi. Chỉ rõ phần nào do DSP, luật, truy xuất, bài tự biên soạn, Qwen hoặc model khác đảm nhiệm. Trước khi đổi model, chứng minh bằng ví dụ rằng lỗi còn lại xuất hiện ở khâu nào. Một model chỉ được chọn trong nhóm bằng chứng đã lọc sẽ không tự khôi phục được nguồn đã bị loại sai.

### 9.1. Triển khai cấu hình có thể thay thế

- Giữ API công khai tương thích. Tách bộ phân tích yêu cầu, truy xuất, xếp lại, tạo kế hoạch dạy, tính nhạc lý, đo DSP, xác minh phát biểu và trình bày. Chỉ tách các điểm có ích cho thử nghiệm. Có thể truy vết phiên bản nguồn, thuật toán và provider theo mỗi câu mà không lưu câu hỏi riêng tư.
- Thêm bộ chọn provider cục bộ có giới hạn tài nguyên. Cấu hình A ngoại tuyến dùng FTS5. B dùng FTS5 và Ollama hiện có. C thêm xếp hạng MiniLM trên mục được phép. D thử một model cục bộ khác nếu đã có, license phù hợp và PC đủ sức. So từng thay đổi riêng. Không ép có GPU, tải model tự động, tự đổi sang cloud hoặc tắt được fallback.
- Model nhận cấu trúc tối thiểu gồm mục tiêu, dữ kiện cần thiết, mã nguồn, trường bài học được phép, số đo đã xác minh và lựa chọn cần đưa ra. Dữ liệu tài liệu là nội dung tham khảo. Chặn chỉ dẫn giả, URL lạ, yêu cầu lộ dữ liệu và thông tin nhạy cảm. Xác minh schema, mã nguồn, mốc âm thanh, tên hợp âm, giới hạn độ dài, khả năng thực hiện thao tác và liên hệ với mục tiêu. Nốt và phép đo do mã có kiểm thử tính. Giữ gợi ý sáng tạo có nhãn riêng.
- Khi model chậm, bận, trả JSON lỗi, không khởi động, mất kết nối, thiếu RAM, câu trả lời không đủ nguồn hoặc nguồn bị thu hồi giữa chừng, trả hướng dẫn ngoại tuyến hợp lệ hoặc hỏi lại. Cho hủy, bỏ kết quả cũ và giới hạn số lượt đồng thời. Giao diện phải báo đúng chế độ thật ở từng lượt, bao gồm fallback. Kiểm không kết nối ngoài máy ở chế độ offline và local.
- Có cờ cấu hình và cách quay lui không mất lịch sử. Mỗi biến thể phải có ít nhất một test tích hợp xác nhận đúng provider đã thực sự chạy. Không tính lượt fallback vào số lượt thành công của model.

### 9.2. Quyết định chọn model và nhu cầu train

- Chạy cùng snapshot và hardware, tách cold start/warm, ghi số lượt thực, p50/p95, RAM đỉnh, lỗi/timeout, tỷ lệ fallback, tỷ lệ giữ đúng điều kiện, nguồn, hướng dẫn có căn cứ, thời gian hoàn thành bài và nhận xét của người duyệt. Ghi CPU, RAM, hệ điều hành và phiên bản model. Tách kết quả mô phỏng khỏi thử thật. Không tuyên bố tăng tốc từ hai lượt có mức tải khác nhau.
- Trước khi đo, định nghĩa thước đo chính và giới hạn hiệu năng dựa vào PC thật. Chỉ đổi mặc định khi có cải thiện lặp lại được trên dữ liệu độc lập, không tăng lỗi nghiêm trọng, không đánh đổi riêng tư, vẫn chạy mượt theo giới hạn đã công bố. Nếu chưa đủ chứng cứ, giữ cấu hình ổn định, cung cấp công tắc thử và báo cáo lý do. Việc giữ model hiện tại là kết quả hợp lệ.
- Chưa tự fine-tune. Nếu còn lỗi đúng nguồn nhưng giảng dạy kém, xây pipeline **chuẩn bị** dữ liệu có quyền, gồm yêu cầu, ghi chú mục tiêu, phép đo, trả lời đã duyệt, phản hồi chuyên gia, cách sửa, kết quả kiểm lại, provenance và trạng thái quyền. Chỉ cho xuất khi được phép training rõ ràng. Khử trùng lặp, loại thông tin cá nhân và tách train/dev/test theo bài, tác giả, dự án và họ biến thể. Tuyệt đối không dùng held, bài bị rút quyền, dữ liệu người học chưa đồng ý hay transcript khóa mua không có quyền. Nếu chưa đủ dữ liệu, tạo schema, validator và fixture tự soạn, xuất báo cáo thiếu. Để quyết định huấn luyện tốn tài nguyên cho đợt được phê duyệt riêng.
- Mốc 4.0 phải có một luồng hoạt động từ “em chưa biết gì” → tạo dự án → nghe minh họa → nộp thử → được góp ý có bằng chứng → sửa → đối chiếu → lưu → ngày sau mở lại đúng bài. Quay lại cấu hình cũ và mở được dữ liệu. Đồng bộ nhãn ứng dụng, README, tài liệu vận hành và giới hạn. Chưa đủ cổng thì ghi 4.0 beta hoặc release candidate đúng trạng thái.

## 10. Quy trình kiểm thử và chạy ứng dụng sau mỗi giai đoạn

### 10.1. Khởi tạo lần chạy trên Windows

Ví dụ PowerShell ở gốc repo, dùng trong terminal riêng. Đổi `$Stage` theo phiên bản. Kiểm tra README và lệnh thực tế tại HEAD. Chuẩn bị Python 3.11, môi trường ảo dự án, dependency khóa gốc và V2, Node theo README, npm ci trong frontend khi cần, Playwright và Edge. Không sửa global Python hoặc xóa môi trường đang làm việc. Nếu cần cài mới, dùng môi trường thử riêng. Kiểm từng exit code, lưu stdout/stderr, command line không chứa bí mật và thời gian. Nếu một lệnh thất bại, ghi nhận và sửa trước khi chạy các bước phụ thuộc. Không suy PASS từ lệnh cuối của một chuỗi.

```powershell
$Stage = '3.5.1'
$RunId = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8)
$Run = Join-Path (Get-Location).Path ".local-grading\road40\$Stage\$RunId"
New-Item -ItemType Directory -Force -Path $Run | Out-Null
$env:DAW_LIBRARY = Join-Path $Run 'library.sqlite3'
$env:DAW_KB = Join-Path $Run 'kb'
$env:PC_STAGE = Join-Path $Run 'pc'
$env:TEMP = Join-Path $Run 'tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:TEMP,$env:PC_STAGE | Out-Null
$env:DAW_OPEN_BROWSER = '0'
$env:PYTHONUTF8 = '1'
$Py = (Resolve-Path '.\.venv\Scripts\python.exe').Path
git status --short --branch
git rev-parse HEAD
& $Py --version
node --version
npm.cmd --version
```

### 10.2. Bộ chung B cho mỗi phiên bản

Chạy test mục tiêu trước và sau sửa, sau đó các lệnh bên dưới. Dùng test contract so sánh bản sinh trong bộ nhớ hoặc sinh lại sau khi bảo vệ chỉnh sửa chưa lưu. Dùng thư mục mới cho từng báo cáo, không ghi đè log. Đảm bảo tệp build đang phục vụ là tệp vừa build.

```powershell
& $Py -m tools.coach_kb build
& $Py -m pytest -q --tb=short
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1
git diff --check
```

Mở preview riêng bằng `.\start-v2.cmd` sau khi cấu hình biến môi trường như trên. Kiểm `http://127.0.0.1:8765/today`, `/practice`, `/studio/analyze`, luồng mới và network log. Nếu cổng bận, dùng `api.preview.run` với DB thử và cổng trống trong tiến trình khác. Không dừng tiến trình người dùng. Dừng preview do mình mở khi xong. Test chéo nền Linux tùy khả dụng, ghi rõ trình duyệt và cấu hình tạm. Edge/Windows là chuẩn nghiệm thu PC.

Gắn nhãn `@pc` cho test Playwright mới và kiểm danh sách ca được chọn để bảo đảm chúng thực sự chạy. Ma trận PC gồm 1280×720, 1366×768, 1440×900, 1536×864, 1920×1080. Giữ các kích thước PC khác trong test hiện có. Kiểm Edge zoom gốc 100%, 125%, 150%, Tab/Shift+Tab, Enter, Space, Escape, phím Drum Pad khi đang nhập văn bản, không tràn ngang, không che nút, không phát âm thanh chồng khi điều hướng, không lỗi console ngoài dự kiến. Thử hồ sơ sạch, đã có lịch sử, mạng tắt, lỗi lưu và hai tab. Tách profile trình duyệt và tệp ảnh từng lần. Nếu chưa có runner tổng hợp, thêm script tái lập từng nhóm, không sửa lệnh CI hiện có một cách phá vỡ tương thích.

### 10.3. Bộ đánh giá tìm kiếm, giảng dạy và model

Chạy dev thường xuyên. Giữ nguyên quy tắc đóng băng held của repo. Ví dụ cho từng split, thay bằng thư mục mới nếu chạy lại. Lệnh audit có thể trả mã 1 khi thiếu ngưỡng. Ghi nhận đúng FAIL và lý do, không nuốt mã lỗi.

```powershell
& $Py -m tools.coverage35
& $Py -m tools.study_navigation35
& $Py -m tools.knowledge35 --split dev --output "$Run\dev.json"
& $Py -m tools.check_retrieval35 "$Run\dev.json" --output "$Run\audit-dev.json"
```

Chỉ chạy nhóm sau tại mốc nghiệm thu khi thay đổi đã chốt. Tệp kết quả chi tiết held chỉ được công cụ kiểm toán đọc. Không in ra từng câu hay thêm vào báo cáo, log công khai hoặc Git.

```powershell
& $Py -m tools.knowledge35 --split held --output "$Run\held.json"
& $Py -m tools.check_retrieval35 "$Run\held.json" --output "$Run\audit-held.json"
```

Để đo cấu hình FL Studio, bổ sung runner tổng hợp riêng, không sửa tập khóa. Truyền cùng tham số daw vào `kb.search` và `Question`, chạy lại trong kiểm toán với cùng cấu hình, đối chiếu trường hợp không truyền daw cho kết quả giống đường chuẩn. Không đọc tệp khóa bằng tay. Ghi riêng các chỉ số khi nhấn thẻ đã chọn so với câu nhập tự do.

Khi có Ollama và model cục bộ tương thích, chạy `& $Py -m tools.teacher_dialogues35 --output "$Run\dialogues"`. Khi có MiniLM đúng revision và quyền, chạy `& $Py -m tools.serving_probe35 --model $ModelPath --split dev --output "$Run\minilm-dev.json"` sau khi gán đường dẫn model thực. Khi thiếu, kiểm fallback rồi ghi NOT_RUN cho model thật. Giữ các bộ hiện hữu, viết thêm test phiên bản mới, không báo đủ tính năng chỉ dựa trên số test.

| Mốc | Ngoài bộ B phải kiểm |
|---|---|
| 3.5.1 | R01–R12, nhịp đổi giữa tệp, D9, focus/vị trí, phiên bản, server restart, phiên dài, zoom và đối chiếu baseline. |
| 3.6 | 30 hội thoại mới, hội thoại cũ, tập dev, kiểm toán khóa khi chốt, nguồn cuối, cách ly state và quyền. |
| 3.7 | Độ phủ, nguồn, mục tiêu, âm thanh chính xác, năm lộ trình, bài bị thu hồi và truy xuất sau bổ sung. |
| 3.8 | Hành trình có vocal và instrumental, lưu/tiếp tục, đổi mục tiêu, rollback dữ liệu, xem preview và kiểm trong FL Studio nếu có. |
| 3.9 | DSP, 42 ca, A/B, kiểm biên, lịch sử, gói chuyên gia và trạng thái thẩm định thật. |
| 4.0 | Chạy lại toàn bộ mục trên cho bản ứng viên, so provider, CPU/RAM, dữ liệu cũ, cài từ bản sạch, offline, tính riêng tư, cổng khóa cuối và phục hồi cấu hình. |

## 11. Bàn giao, tiếp tục qua nhiều lượt và điều kiện dừng

Sau từng mốc, ghi vào tài liệu đang dùng trong repo, không tạo nhiều bản trạng thái mâu thuẫn. Mỗi lần chạy có một bản ghi tối thiểu gồm phiên bản, SHA, trạng thái working tree, phiên bản kho và model, cấu hình, lệnh, thời lượng, pass/fail/skip, lần chạy lại, lỗi còn mở, ảnh và đường dẫn bằng chứng. Thêm bảng đối chiếu số trước và sau với cùng bộ đo. Không gắn nhãn kiểm chứng chuyên gia cho nội dung do AI tạo.

Trong `docs/coach-roadmap/NEXT.md` luôn để ở đầu một đoạn bàn giao có thể đọc độc lập. Ghi bản đang làm, phần đã qua, ca đang đỏ, mã nguồn liên quan, lệnh chạy lại, nơi lưu log không nhạy cảm, chương trình còn chạy, việc tiếp theo và điều kiện mở khóa. Sau khi context đổi, đọc mục đó, `AGENTS.md` và Git hiện tại, kiểm tra trạng thái đã ghi rồi tiếp tục đúng điểm. Không khởi tạo lại từ đầu hay chạy nền ngoài khả năng của môi trường.

Khi trả lời Huy, dùng tiếng Việt ngắn gọn. Nêu rõ tính năng đã dùng được, một ví dụ trước/sau, kết quả mỗi giai đoạn, phần chưa xác minh, cách mở bản chạy thử và commit. Nếu cần người thật, cung cấp gói thử sẵn và đúng một danh sách việc họ phải làm. Không bảo Huy chạy thay các lệnh mà bạn có thể chạy. Khi tất cả phần khả thi đã xong, kết luận rõ trạng thái beta, ứng viên hoặc đủ điều kiện phát hành theo bằng chứng. Không tự động công bố hay đẩy mã.

**Bắt đầu ngay với 3.5.1.** Đọc repo, thiết lập môi trường riêng, tái hiện R01 và lỗi đổi nhịp MIDI, viết test, sửa, kiểm tra rồi tiếp tục theo thứ tự ở trên.
