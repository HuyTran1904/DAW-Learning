# Các mốc triển khai PC

Nhánh cục bộ `feature/daw-learning-3-3-teacher-pc` bắt đầu ở `5f99858` sau khi đối chiếu nhánh gốc trên GitHub. Các bản dưới đây là mốc kiểm thử nội bộ. Chưa phát hành, chưa merge.

| Mốc | Commit | Phạm vi |
|---|---|---|
| 3.0.1 | 455f504, 8f2a8f9 | Mốc tuyệt đối, kiểm tra dữ liệu trước khi gửi, bỏ B khi đóng, ghi chú FL. Đổi tên schema để tránh đụng Question của Luyện tập. |
| 3.1 | a6a9fe1 | 51 bài nhạc lý, kiểm tra quyền, quản trị kho và nơi lưu kết quả theo lượt. |
| 3.2 | 184f612 | Hội thoại theo chủ đề và mốc, ba mức giải thích, ghi nhớ tự chọn, waveform và chuyển bản nghe. |
| 3.3 | 938eb65, 7cc0d64 | MIDI nhiều ô, tham chiếu MIDI, giọng đơn, cặp stem, verse và hook, buổi thử có bài ôn. |
| Đánh giá | 2455a5a, 3ee74dd | Bộ nội bộ, bổ sung từ điển cụm nhạc lý, lưu lần khóa đầu và tạo bộ thay thế. |

## Chạy tách biệt trên Windows

Ở root sau khi cài theo README, dùng một cửa sổ PowerShell mới. Đoạn này tạo thư viện mới. Nếu đang mở bản thử trên cổng 8766 thì dùng cổng khác còn trống.

```powershell
$qa = Join-Path $PWD (".local-grading/teacher-" + (Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory -Path $qa | Out-Null
$env:DAW_LIBRARY = Join-Path $qa "practice.sqlite3"
$env:DAW_KB = Join-Path $qa "index"
$py = ".venv/Scripts/python"
& $py -m tools.coach_kb build
if ($LASTEXITCODE) { throw "Lỗi kho" }
npm.cmd --prefix frontend run build
if ($LASTEXITCODE) { throw "Lỗi build" }
& $py -c "from api.preview import run; from pathlib import Path; import os; run(Path(os.environ['DAW_LIBRARY']),8766)"
```

Mở [Studio](http://127.0.0.1:8766/studio/analyze). Dừng trong cửa sổ vừa mở bằng Ctrl+C. Launcher cũ `start-v2.cmd` dùng cổng 8765. Nếu thư mục kho đã có index 3.0, chạy `tools.coach_kb build` trên đúng DAW_KB trước khi mở để dùng ghi chú vừa thêm.

## Hợp đồng và quay lại

- Giữ POST /api/v1/mix-coach. Các trường mới trong CoachQuestion có mặc định. POST /api/v1/coach-input phân loại trước khi đính kèm. POST /api/v1/studio-review nhận tối đa hai tệp qua body, phân ranh tại size, cấu hình ở x-review. Không nhận đường dẫn máy. Các kiểm tra Host, Origin, x-classroom và giới hạn kích thước vẫn áp dụng. Tạo lại models.ts bằng `python -m api.contracts`.
- Không migration thư viện học. Tùy chọn Coach dùng localStorage v2 đọc được v1, riêng theo hồ sơ và dự án. Bấm Quên phiên này để ngắt ngữ cảnh. Bản sao JSON có phiên bản, cho phép khôi phục thủ công. Xóa theo từng dự án. Người dùng chung trình duyệt không được cách ly bằng tài khoản.
- Ollama mặc định tắt. Bỏ dấu chọn để chỉ dùng quy tắc và FTS. Tìm vector là tùy chọn thử nghiệm với 59 bài luyện tự biên soạn có quyền riêng. Xem MODEL-BENCHMARK.md. Phần nộp bài chuyên sâu nằm sau mục mở rộng, chưa có cờ phát hành độc lập.
- Muốn quay lại phiên bản trước, giữ nguyên thư mục hiện hành. Tạo worktree mới với SHA cần thử và cấu hình DB thử riêng, chạy quy trình cài đặt, build của SHA đó. Dùng bản sao thư viện hợp lệ nếu cần. Không đưa index mới về bản cũ. Chỉ rollback index bằng công cụ quản trị trên bản sao nếu manifest hợp lệ. Kiểm lại nguồn bị thu hồi.


## Sau 2553db1

- f1c9b81 sửa 3.3.1 trên PC.
- 8f74d9a thêm bài FL Studio và bộ kiểm tra chuyên đề.
- 58409af bổ sung truy xuất thử nghiệm và lập bài qua Ollama.
- 9ccf2f3 bổ sung hội thoại, hồ sơ, lưới MIDI và bộ 300 câu.
- Trạng thái 3.4 đến 3.5 còn trong quá trình phát triển. Chưa phát hành, chưa bật dense mặc định và chưa merge main.

- 205223b bổ sung kiểm thử và phân tích MIDI.
- 1023b11 thêm 19 bài từ Ableton.
- 9ac2938 thêm từ điển, tự cập nhật chỉ mục và hủy yêu cầu Ollama.
- b1795ea nâng tổng số bài có thực hành lên 159, sửa lượt hỏi lý thuyết và hẹn ôn.

- 9a99c97 giữ đúng mục được dẫn khi nhiều bài dùng chung một tài liệu, khóa cũ mơ hồ phải hỏi lại.
- Sau 9a99c97 kiểm chứng từng mục của các trang chung, dạy 170 bài, chặn bộ hồi quy cũ báo thành công khi còn câu sai. Tình trạng phát hành vẫn bị chặn.

## Tiến độ cục bộ sau 1f9af68

- 23f953a thêm nhật ký số đo cá nhân và so sánh theo mục tiêu.
- db5413e thêm đọc nhịp, giai điệu mẫu, hợp âm và thực hành tự nghe theo thể loại.
- 84f8788 thêm đường RMS theo mốc trên WAV cục bộ.
- 22d2137 thêm năm bài có nguồn, kiểm tra phạm vi, thử lại khi ghi báo cáo gặp khóa Windows.
- Chưa đạt 3.5. Không đổi nhãn phát hành, không đẩy hoặc hợp nhất nhánh.

- 5c29a8a bổ sung kiểm toán 11 nhóm kiến thức. Giữ riêng bài kỹ thuật bổ trợ và nội dung chưa phân loại.

- ee2e6da truy hồi ký hiệu và quan hệ âm nhạc. 1df3c9e so mật độ stem, a80dc98 thêm bảy bài FL Studio, f5cd47a phân biệt dấu tiếng Việt, 47dfe65 mở rộng lập bài cục bộ và so sánh có nguồn. Các mốc này thuộc nhánh phát triển.

- 6517068 nghe thế đảo có bass riêng. 910c190 bổ sung 5 bài thiết kế âm thanh. 0b5f23d đo mức tham gia thực tế của mô hình trên 50 hội thoại. Chưa phát hành.

Sau 104284c có thêm 13 bài Piano roll, phân biệt số chỉ nhịp với vị trí thời gian, ưu tiên phân tích jazz khi cần xác minh bass và gốc. frontend/src/MixCoach.tsx dùng sourceLabel.ts để tránh lặp thành phần nhãn nguồn, không thay URL hay ID. Chưa phát hành.

3aecba7 thêm 13 bài Piano roll. 2944ebc và d39c9df xử lý âm danh và nghe từ ký hiệu. b494a3d sửa nhầm mốc thời gian, a2c7079 bổ sung 12 bài nền tảng, 719819d bổ sung 6 bài về nhập MIDI và điều khiển. f04981c sửa phân loại câu hỏi có lời dẫn. Tối ưu tra cứu tiếp theo vẫn giữ hai điều kiện chưa đạt của P3. Chưa phát hành.

823e1f7 tối ưu tra cứu. 6951b34 bổ sung 12 bài Audacity, sửa cách đọc tỷ lệ nén và cách tính số bài. Lát tiếp theo kiểm tra phần mềm khi tìm bài và hỏi tiếp. Chưa đủ điều kiện phát hành theo P2, P3 và P9.

e80130a thêm 18 bài nhịp, sáng tác và bố cục, hỗ trợ yêu cầu ví dụ dễ hiểu. Tiếp theo có sáu cặp minh họa nhịp trên PC và phân biệt câu hỏi tổng quát với yêu cầu theo thể loại. Không đổi phiên bản phát hành. Chưa đạt P2, P3, P9.

Bản PC đang phát triển · 0400362 và 1f5a8a1 bổ sung thực hành FL Studio và phân biệt nguồn ghi. 0d7ae20 thêm danh sách bài theo kỹ năng trên Studio. c3dc1dd xử lý biến thể câu, ngữ cảnh và điểm từng mục. 544532c xác minh lại bài trước khi trả lời, gắn nguồn cho giải thích và cách kiểm tra. Lần khởi động kế tiếp qua start-v2.cmd nạp lại chỉ mục đã kiểm tra, trừ khi người quản trị đang giữ bản rollback. Bản đang chạy từ trước có thể giữ chỉ mục cũ. Không thay đổi dữ liệu cá nhân. Chưa phát hành 3.5.

- 45de6b2 · 12 bài Live 12. Tổng từ c5925be thêm 37 bài, sửa luồng ghi, tìm theo nhóm và gắn bằng chứng. Còn thiếu 187 bài theo phân bổ. Xem NEXT và QA-REPORT. Chưa phát hành 3.5.

### Open Music Theory · PC · chưa phát hành

21 bài tập mới trong Studio, gồm 4 bài đối âm, so sánh nhóm nhịp 3+3+2 với liên ba đều và các bài về bố cục, sáng tác, hòa âm pop/rock. Bổ sung nhận diện tỉ lệ đối âm và các cụm từ cụ thể trong câu hỏi tiếng Việt. Chạy lại ứng dụng để chuẩn bị chỉ mục a3f6668f9fa5 nếu không ghim phiên bản cũ. Không chuyển dữ liệu người học, không thay đổi số bài được phép nhúng hoặc cấu hình mô hình mặc định.

Thay đổi tại `coach/coach_notes.json`, `references.tsv`, `study_groups.json`, `collect.py`, `intent.py`, `knowledge.py`, `music_terms.py`, `rhythm_example.py`, `tools/publishers35.json` và các kiểm thử tìm bài, nhịp, Edge tương ứng. Theo dõi các giới hạn ở STATUS và QA-REPORT.

### Nghe từng bè đối âm · PC

Có thể so A/B và nghe riêng từng bè trong 4 bài đối âm. `coach/counterpoint.py` tổng hợp trên máy. `api/counterpoint_lesson.py`, `coaching.py` và `mix_coach.py` chỉ đính kèm mẫu cho bài kiến thức tương ứng trong Studio. Kiểu `VoiceScore` bổ sung trong `frontend/src/models.ts` qua `python -m api.contracts`. `CoachPlayer.tsx`, `VoiceGuide.tsx`, `MixCoach.tsx` và `mix.css` hiển thị theo đồng hồ phát âm thanh. Bản này không thay chỉ mục và không có thay đổi SQLite. Các bài không ghi điểm thành thạo tự động.

### Bảy bài về thu giọng · PC

Thêm hướng dẫn chuẩn bị buổi thu, tìm tiếng nhạc lọt vào mic, thu chèn, đặt lời và chỉnh đường tai nghe. Hai bài về biên tập tách riêng chọn cả câu và giữ phụ âm tại điểm nối. Chưa phân tích giọng người học bằng tính năng mới. Thay đổi ở `coach/coach_notes.json`, `references.tsv`, `study_groups.json`, `collect.py`, `intent.py`, `music_terms.py`, `tools/publishers35.json` và bộ kiểm thử câu hỏi tiếng Việt. Chỉ mục a7169c6844ae không tăng quyền nhúng.

### Tra cứu trực tiếp trên PC

`GET /api/v1/study-cards` giữ nguyên sáu trường mặc định. Thêm tùy chọn `include_terms=true` để nhận danh sách thuật ngữ biên tập sau bước kiểm tra quyền và thu hồi. Đối chiếu tại `api/main.py`, `api/study_catalog.py`, `frontend/src/models.ts`, `frontend/src/StudyShelf.tsx`. Tìm trong bộ nhớ trên máy, không gửi chuỗi tìm kiếm. Các ca bảo vệ hợp đồng API, thu hồi, tìm bằng bàn phím và chỉ mục tách biệt nằm ở `tests/test_study_catalog35.py`, `frontend/e2e/study-cards35.spec.ts` và `frontend/e2e/server.ts`. Không đổi cách xếp hạng truy vấn tự do của Coach.

### Mốc PC e88f4d0 · 21/12/2026

105d9f4 cải thiện hiểu câu hỏi tiếng Việt. e6de7f4 thêm 21 bài Open Music Theory và cặp nhịp. 5bd0bf0 thêm nghe từng bè. 46228c3 thêm 7 bài Sound On Sound. e88f4d0 sửa tìm theo tên gọi và tách chỉ mục kiểm thử. Trạng thái kỹ thuật đã xác minh trên PC trong QA-REPORT, chưa phát hành. P2 còn 159 bài, P3 chưa đạt Hit@1 và MRR. P9 còn kiểm định độc lập. Tiếp tục theo NEXT.md trong docs/coach-roadmap.

### Mười bài luyện tai và thử nhận diện X · từ 57921d5

Nguồn và phân bổ ở `coach/coach_notes.json`, `references.tsv`, `study_groups.json`, `collect.py` và `tools/publishers35.json`. Tạo âm ở `coach/mix_examples.py`, chỉ cho gọi theo bài có mẫu tại `api/teaching.py`. Thêm `frontend/src/ListeningComparison.tsx`, tích hợp ở `CoachPlayer.tsx`, `MixCoach.tsx`, `mix.css`. Kiểm thử bằng `tests/test_aural_examples35.py`, `tests/test_paraphrases35.py`, `tests/teaching_aural35.tsv` và `frontend/e2e/aural35.spec.ts`. Không thay đổi SQLite và không dùng mẫu âm bên ngoài.

### Bản thử PC sau 58485e1

Hiểu 22 cách hỏi mở về luyện tai và các biến thể. Khi có hai tần số thích hợp, tính phách giao thoa trực tiếp trong coach/interference.py, dựng câu trả lời tại api/interference_lesson.py, hỗ trợ hỏi tiếp và kiểm tra thu hồi nguồn. Escape đặt lại con trỏ nghe. Tách hướng dẫn thao tác Web Audio, Audacity và từ dễ nhầm sau khi bỏ dấu. Chỉ mục mới 96455af48f40 được chuẩn bị khi khởi động, tiếp tục tôn trọng rollback đã ghim. Chưa thay phiên bản phát hành. Chưa đạt P3 và P9.

### Bản thử PC sau 2598c73

Đã thêm 12 bài và 12 cặp mẫu MIDI theo yêu cầu, nhận dạng các mô tả bằng tiếng Việt, mục tiêu đầy đủ và số chương có tên. Khi cần tên sản phẩm, cho chọn câu hỏi đã được đối chiếu thay vì tự suy ra plugin. Bài tập, cách tự kiểm tra và lỗi dễ gặp hiển thị riêng khi xác định được phần kiểm tra gốc. Lịch ôn mới có thêm tên mục và chỉ đưa phần thực hành vào lời nhắc. GET thư viện thử lại một lần nếu mất kết nối. Không đổi giao thức ghi hoặc lược đồ SQLite. Vẫn dùng bản thử cục bộ. Phần truy xuất, số lượng bài còn thiếu và thẩm định độc lập chưa cho phép phát hành.

### 2026-12-22 · Bản kiểm thử PC, chưa phát hành

- 144e986 bổ sung 30 bài từ giáo trình University of Puget Sound, các bài thực hành và tìm kiếm theo ý định.
- Thêm 28 cặp nghe hòa âm và phối bè, lưới son clave và phách lệch. Chọn ô để tua, ẩn chỉ dẫn hoặc nghe giấu đáp án. Coach giải thích nốt biến âm và nốt mở rộng cho một ký hiệu được nhận diện. Không phân tích tệp khi người học chỉ hỏi ký hiệu.
- Không cần chuyển đổi dữ liệu học. Hợp đồng API thêm trường tùy chọn cho nhãn ô. Bản thử dùng thư viện riêng. Chưa đẩy GitHub hoặc tạo bản phát hành.

### 2026-12-22 · Sau 55e3409

Chỉ mục 501a2a8e28e6 bổ sung tám bài kiểm tra bản giao trong Audacity, sửa định tuyến yêu cầu xuất tệp theo phần mềm và tách hướng dẫn khỏi xác minh. Giữ nguyên quyền dữ liệu và đáp án kiểm định. Bản thử cô lập ở cổng 8815, P3 chưa đạt, chưa phát hành.

### Mốc tiếp tục 5a4a8cd

Mã nguồn và bài học đã lưu trong 144e986, 55e3409 và 5a4a8cd. 38 bài mới, 401/500 theo mục tiêu số lượng, còn 99. Chỉ mục 501a2a8e28e6. amFull 1754 đạt với hai cảnh báo thư viện, kiểm tra riêng sau sửa câu lặp 11/11. Phiếu thẩm định đã chuẩn bị trên máy. P3 FAIL, P9 còn cần thẩm định. Xem docs/coach-roadmap/NEXT.md. Chưa phát hành.

## Checkpoint PC 9bf19f2
Đã lưu 01a2d91, 3f63c0b và 9bf19f2. Kho kiến thức 39988793cbdd đạt chỉ tiêu số lượng. Giữ nguyên thư viện người dùng, mặc định FL Studio và quyền sử dụng nguồn. Chạy bản thử riêng ở 8821. Trạng thái truy xuất và thẩm định còn mở, chưa gắn thẻ phát hành. Xem NEXT.md và QA-REPORT.md.

## Checkpoint PC · 3.5 đang phát triển
0303c9b hỗ trợ lời dẫn tiếng Việt. a01e283 cho nghe chuỗi nốt đã nhập. 6b5ab27 xử lý chuyển chủ đề khi xin ví dụ. Bản tiếp theo phân biệt cắt lát loop và lật nốt, giữ đủ chương khi bật MiniLM và kiểm tra độ bao phủ ở cấp tập. Chưa có bản phát hành. P3 chưa đạt cả ba ngưỡng, còn thiếu nghiệm thu P9.

## Checkpoint PC · 8b48d90
025a5ab thêm 10 cặp nghe FL Studio. bf5735f cho so sánh A/B từng phách và chọn DAW khi câu hỏi nêu nhiều phần mềm. 8b48d90 cho lặp riêng một phách và giữ vị trí khi thoát vòng lặp. Bản thử ở cổng 8830 dùng thư viện riêng. P3 chưa đạt, P4–P8 đang thực hiện, P9 chưa nghiệm thu, P10 chưa phát hành.

## Checkpoint PC · 85a16cb
ce794eb ưu tiên bằng chứng từ bài nộp. af508bc chọn đúng bước khi chuyển giữa FL Studio, Audacity và Ableton Live. 85a16cb đồng bộ bộ lọc vector và chẩn đoán P3. Bản thử ở 8831 dùng FTS5 mặc định, đã bật trước thay đổi đường MiniLM tùy chọn. Chưa phát hành hoặc đẩy GitHub.

## Mốc thử nghiệm PC · f21f53b
fc1721b khôi phục tìm cụm dài và từ có dấu câu. b8e5ef5 phân biệt ngữ cảnh tiếng Việt. 6bc6807 cho tự ôn trước khi xem đáp án. fa1f0eb nhận câu nhắc lại nội dung chương. f21f53b phân biệt thử MIDI Out với thu nốt. Cổng 8832 chỉ phục vụ máy cục bộ bằng thư viện riêng. Không thay cơ sở dữ liệu học, mô hình mặc định hay quyền nguồn. Tạm chặn phát hành do Hit@1, MRR và thiếu thẩm định.

## 2026-12-23 · 4cfef5c
b532c78, 32c436b, 7e6a537 và 4cfef5c sửa cách nhận dạng yêu cầu FL Studio, so sánh tự đánh giá theo ngày và minh họa cặp hợp âm theo giọng người học hỏi. Không đổi mô hình mặc định, thư viện cá nhân hoặc quyền nguồn. Cổng thử 8835 dùng dữ liệu tách biệt. Cấu hình pytest chỉ giữ thư mục tạm ca lỗi theo cơ chế của pytest. Chưa phát hành vì P3 FAIL và chưa đủ thẩm định. Xem QA-REPORT.md.

## 2026-12-23 · 6734eec và 6585bc3
f83794e, d9441c7, f96b8d6, 5d469a3 nâng độ chính xác tìm bài, phân biệt thao tác FL Studio với nhạc lý và tách câu hỏi hướng dẫn khỏi phân tích WAV. b5ce92e giữ mã ví dụ theo lần tự đánh giá. 97cba3d thêm đỉnh nội suy trong báo cáo WAV. 6734eec bổ sung thao tác xuất tệp và sửa phủ định khi phân biệt đầu tiếng với phách. 6585bc3 kiểm lại báo cáo bằng cách chạy lại trên kho sạch. Bản thử 8837 dùng thư viện cách ly. Giữ mặc định FTS5, FL Studio và Ollama tùy chọn. P3 chưa đạt MRR, P9 thiếu đánh giá thực tế, P10 chưa phát hành.

## 2026-12-23 · 4d229e9
- 35121f9 cảnh báo khi đỉnh nội suy gần đầu hoặc cuối vùng WAV. ce4acb3 và ab3a955 mở rộng nhận dạng câu hỏi nhạc lý và thực hành FL Studio bằng tiếng Việt. d16cf5f so hai phiếu chấm trên máy.
- 71f5d5d giữ đúng hợp âm chín người học nhập khi giải thích và tạo mẫu. 4d229e9 giữ ký hiệu khi mở lại hồ sơ đã lưu. Hồ sơ cũ thiếu ký hiệu vẫn mở bài chung. b486560 chỉ nạp MiniLM khi có thể xếp lại nguồn.
- Bản thử cục bộ tại 127.0.0.1:8839/studio/analyze dùng thư viện riêng. Không thay đổi cấu hình cá nhân, quyền nhúng hoặc mặc định FL Studio và FTS5. Chưa phát hành do chưa đủ MRR và thẩm định độc lập.

## 3.5.1 beta trên PC
6773304 sửa MIDI, giữ phản hồi trong tầm nhìn và cập nhật nhãn ứng dụng. 79a45a4 bổ sung hướng dẫn theo mục tiêu, tools.road40 và kiểm riêng FL Studio. Không đổi cơ sở dữ liệu. Dùng .venv/Scripts/python -m tools.road40 3.5.1 preview probe tools.preview40 sau khi build để thử riêng. Không phải bản phát hành.

## 3.6 beta · ed01cb3
Thêm Conversation vào API, trường loop tùy chọn trong hồ sơ v3, giữ tương thích hồ sơ trống. Dùng FTS5 mặc định, chưa thay model, thêm minh họa WAV cục bộ từ cùng Score xuất MIDI. Dữ liệu cũ không chứa vòng thì không hiện thao tác khôi phục.

## 3.8
Sổ ở cạnh thư viện SQLite, thêm đuôi .songs.sqlite3. Không đổi bảng cũ. Khi app tắt, sao lưu riêng cả hai file. Bản cũ bỏ qua sổ. Từng lần lưu tăng phiên bản, đối chiếu revision và operation. Chỉ mở được với cùng hai tên. Tên, ghi chú và chỉ số nằm trên máy, chưa mã hóa. Không ghi âm thanh. Kiểm toàn vẹn SQLite bằng test_song38.

## 4.0 beta · vận hành cục bộ

Giữ thư viện riêng khi thử. Sau khi dựng frontend, chạy `start-v2.cmd`. Bỏ chọn cả hai ô để trở lại tra cứu FTS5. Bật riêng Ollama cho B, thêm MiniLM cho C. Ô xếp hạng chỉ có tác dụng với nhiều kết quả và model đã cài đúng. Không cần model để học. Bản thử dùng `qwen2.5:0.5b` qua Ollama loopback. Không tải thêm. Nếu không có quyền nhúng tài liệu thì chỉ tìm theo từ. Tránh gửi tên và đường dẫn vào câu hỏi. Lời giải âm nhạc và số đo do mã tính.

Để thử C trên máy phát triển này, dùng cửa sổ PowerShell riêng ở gốc repo. Chạy module trực tiếp vì launcher xóa PYTHONPATH. Dùng thư mục chỉ chứa dependency đã kiểm tra. Nếu thư viện hoặc model chưa có thì giữ A.

```powershell
$env:DAW_MINILM=(Resolve-Path .local-grading/road35/minilm).Path
$env:PYTHONPATH=(Resolve-Path .local-grading/road35/deps).Path
.venv/Scripts/python -m tools.road40 4.0 compare catalog,providers
.venv/Scripts/python -m api.preview
```

Khi cần trở lại A, đóng cửa sổ thử rồi mở bằng launcher, bỏ chọn hai ô. Không đụng đến lịch sử SQLite. Để kiểm cài sạch bằng wheel và npm cache của máy này, dùng `.venv/Scripts/python -m tools.road40 4.0 clean probe tools.clean40`. Thử trên mã đã được Git theo dõi. Kết quả ở .local-grading/road40, không đưa vào commit.
