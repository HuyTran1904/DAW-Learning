# Chấm bài trên máy

## M5 · Học tiếp qua phiên mới

Chọn **Lịch sử dự án**, chọn dự án và lượt chấm để xem mục tiêu, đề xuất, lựa chọn và phản tư. Với lựa chọn chưa nghe rõ, ứng dụng đề nghị kiểm tra lại cùng đoạn. **Nghe lại cặp WAV gốc** kiểm tra SHA-256 từng tệp trước khi mở trình phát. Chỉ những lượt đã xác nhận căn mốc mới phát đồng bộ. Tệp sao lưu SQLite bao gồm ca và lịch sử duyệt, phần WAV gốc do người học giữ riêng.

## M3 và M4 · Báo cáo và tra cứu

Mở **Duyệt nhận xét → Báo cáo pilot**. Mỗi nhóm đầu vào tính riêng bài gốc và take, một bài có thể góp mặt ở nhiều nhóm. Chỉ phiếu đã đối chiếu mới được tính vào năm tiêu chí. Các câu trả lời chưa thể kiểm tra được loại khỏi mẫu số. Báo cáo dùng đánh giá mới nhất của từng mã, giữ phiên bản cũ trong lịch sử. Bật tùy chọn ca tổng hợp để thử với dữ liệu mẫu.

Để gom nhiều phiếu vào thư viện pilot, chọn các gói JSONL trong **Duyệt nhận xét → Nhập phiếu từ máy khác**. Có thể chạy cùng quy trình bằng lệnh bên dưới. Nếu một gói lỗi hoặc mâu thuẫn với lịch sử, toàn bộ lượt nhập bị hủy. Nhập lại gói cũ giữ nguyên số phiếu. Một ca chỉ được tính là có hai phiếu khi ít nhất hai mã đã hoàn tất đối chiếu trên chính ca đó. Các take của cùng bài chỉ đếm một lần ở cột bài gốc trong từng nhóm.

```powershell
.\.venv\Scripts\python -m coach.grading_reviews --db .local-grading/pilot.sqlite3 import .local-grading/nguoi-a.jsonl .local-grading/nguoi-b.jsonl
.\.venv\Scripts\python -m coach.grading_reviews --db .local-grading/pilot.sqlite3 report --out .local-grading/pilot-report.json
```

Lệnh báo cáo đọc bản chụp SQLite, mặc định lọc ca tổng hợp và chỉ xuất số liệu theo nhóm, không kèm mã người duyệt hoặc ghi chú. Thêm `--include-synthetic` để kiểm tra bằng fixture. Giữ WAV gốc riêng trên máy theo quyền đã thỏa thuận.

Trong **Chấm bài sản xuất → Tra cứu tài liệu trên máy**, nhập từ khóa có dấu hoặc không dấu trước khi nộp WAV. Chỉ mục FTS5 v2 chuẩn hóa dấu trước khi mở rộng cụm từ, lọc bớt từ thông dụng và bỏ kết quả chỉ khớp một từ rời trong ghi chú. Xem các ID nguồn đích trong `test_vietnamese_retrieval_regressions`. Chưa có bộ câu hỏi do người học cung cấp và producer đánh giá độc lập.

## M2 · Chọn đoạn và so A/B

Đánh dấu verse và chorus bằng cách kéo trên dạng sóng rồi nhấn nút gán vùng tương ứng, hoặc nhập thời gian theo giây. Sau khi nạp B, chỉ xác nhận cùng mốc đầu nếu hai take đã căn. Vòng lặp dùng vùng có bằng chứng. Với vùng dài hơn 8 giây, kéo thanh trượt để chọn phần cần nghe. Nếu B bị cắt mất phần cuối của vùng, xuất lại cùng vùng Playlist. Lựa chọn giữ A, chọn B hoặc chưa nghe rõ khác biệt đi kèm lý do được lưu với ca và hiển thị lại trong lịch sử. Đổi file, mốc hoặc grid sẽ yêu cầu xác nhận lại cặp so sánh.

## M1 · Duyệt độc lập

Trong **Duyệt nhận xét**, chọn một trong ba ca mẫu có WAV và stem được tạo tại chỗ, hoặc chọn ca đã lưu rồi nạp đúng WAV gốc của từng bè. Ứng dụng so SHA-256 với lần chấm. Mỗi người dùng một mã riêng. Mã này giúp tách phiếu trên máy dùng chung và không xác thực danh tính. Khi cần nghe độc lập, tránh mở lịch sử gia sư trước khi ghi phiếu.

1. Nghe A theo mục tiêu, chọn nhãn và nhập đoạn nghe nếu định vị được. Ghi bằng chứng, giới hạn và cách kiểm tra trong FL Studio. Lưu phiếu để mở nhận xét máy.
2. Đọc nguồn và đối chiếu năm tiêu chí. Chọn kết luận, ghi lý do và phương án khác nếu có. Các lần sửa tạo phiên bản mới. Phiếu nghe ban đầu được giữ nguyên. Tổng hợp so nhãn và kết luận mới nhất của từng mã đã hoàn tất, hiển thị riêng phân bố từng tiêu chí.
3. Nút **Xuất ca và phiếu duyệt** tạo gói JSONL một ca nháp local, gồm lịch sử các mã, dấu vân tay tệp và quyền. Chọn **Nhập phiếu từ máy khác** để ghép các lịch sử tương thích. Nếu cùng mã có hai phiên bản mâu thuẫn, toàn bộ lần nhập bị hủy. Gói này khác JSONL dùng cho lệnh train. Người phụ trách cần duyệt nhãn cuối và đối chiếu quyền trước khi xuất dữ liệu huấn luyện. Thu hồi quyền trên máy chỉ ảnh hưởng các lần xuất tiếp theo từ thư viện đó.

Ca tổng hợp được ghi vào thư viện khi lưu phiếu đầu tiên. Khi xóa thư viện trong cài đặt, các phiếu và ca chấm được xóa cùng nhau.

## M0 · Mốc đối chiếu ngày 16/12/2026

Đã giải nén snapshot sạch từ Git `127b18a36eb5eeb53c6914e56e4fd0ad55ef84c7`, chạy 77 test và dựng lại 7 ca từ 4 bài gốc tổng hợp. Trên Windows x64, Python 3.11.9, SQLite 3.45.1 FTS5, Streamlit 1.46.1, NumPy 2.2.6, SciPy 1.15.3 và SoundFile 0.13.1, SHA-256 của JSONL trùng với bản nghiệm thu ngày 14/12. Dùng lệnh dựng fixture bên dưới và `Get-FileHash` để đối chiếu trên cùng môi trường. Khi khác hệ điều hành, đối chiếu thêm mốc nghe, số đo trong sai số của test và ID nguồn vì ký tự xuống dòng hoặc phép tính dấu phẩy động có thể khác.

| Thành phần | Mốc đối chiếu |
|---|---|
| Schema, analyzer và rubric | Schema 1, coach.audio+grading/1, arrangement, pocket, lowend tại commit trên, luật local và FTS5, không gọi model |
| grading_sources.tsv · 22 nguồn | `C1306DF7F5FB2A020B792575AB5A7147516F8AD8C7A3FF94F9ACE374ABCCC506` |
| JSONL · 7 ca test | `A8DF812C7C0AC0918FD58972540122CC4B602779C10903B2D39E0D0CDEB5D11B` |

### Ma trận thu bài pilot

Mỗi nhóm có ba vị trí dự kiến cho ba bài gốc khác nhau, gồm một bài đã ổn, một bài có vấn đề định vị được và một bài có nhiều cách xử lý hợp lý. Từ mỗi bài có thể tạo thêm ca chỉ có mix để kiểm tra từ chối. Mỗi hàng cần ít nhất một bài được hai người nghe độc lập. Chủ audio phụ trách xác nhận quyền đánh giá, người phụ trách dự án ghi ID gốc, producer duyệt nhận xét. Các vai trò này đang chờ người tham gia.

| Nhóm và kỹ năng | Đầu vào cần thu | Ca tổng hợp nháp đủ ngữ cảnh / chỉ mix | Bài thật đã duyệt / dự kiến | Quyền và người duyệt |
|---|---|---|---|---|
| Pop có vocal, ưu tiên V-Pop · arrangement | WAV, marker verse và chorus | 0 / 0 | 0 / 3 | Chờ chủ audio và producer |
| Pop ballad · arrangement | WAV, marker verse và chorus | 1 / 1 | 0 / 3 | Chờ chủ audio và producer |
| Contemporary hoặc Pop R&B · pocket | WAV, stem phách đen căn cùng mốc, BPM và gốc grid | 1 / 1 | 0 / 3 | Chờ chủ audio và producer |
| Melodic trap · lowend | WAV, kick và 808 cùng vùng xuất | 2 / 1 | 0 / 3 | Chờ chủ audio và producer |

Mở **Chấm bài sản xuất** trong thanh bên, chọn nhiều nhãn thể loại nếu cần rồi chọn một kỹ năng và mô tả mục tiêu. Tải WAV A. Đọc điểm nên giữ, nghe đoạn trích và thử đúng một thay đổi trong FL Studio. Tải WAV B, xác nhận hai take có chung mốc đầu để chuyển A/B trên cùng đồng hồ. Trình phát riêng giữ mức gốc. Vòng lặp cân loudness khi đo được LUFS cho cả hai bản. Ghi quyết định nghe rồi lưu hoặc tải JSONL. Có thể mở lại ca đã lưu qua phiên mới. Muốn phát lại ở phiên mới cần chọn lại WAV.

DSP xử lý mẫu audio trên máy. Luật kết hợp số đo, bằng chứng do người học xác nhận và ghi chú được truy hồi. Ollama là tùy chọn để chọn một lời giải thích đã có cho câu hỏi tiếp nối. Model nhận câu hỏi, mục tiêu, số đo và ghi chú khi bấm gửi. Ca chấm, kể cả phản hồi không dùng model, bắt đầu ở trạng thái nháp.

## Bộ nguồn

Danh mục `coach/grading_sources.tsv` chứa 22 URL gốc và mục đã kiểm tra, bao gồm 6 mục arrangement, 4 pocket, 7 low end, 3 vocal và 2 voicing. Các mục vocal và voicing dùng để tra cứu và chuẩn bị rubric tương lai. Ví dụ của Dixon và Reitzas có vocal Pop/R&B. Ví dụ của Palladino cho phép bàn về vị trí sau phách. Với Trap, Shimazu đối chiếu cách đi bass còn Potila bàn về cân mức. Tài liệu Image-Line cung cấp thao tác trong DAW.

Mỗi dòng là một đoạn theo chủ đề. Khi thêm đoạn trong cùng tài liệu, giữ ID và URL, thay mục, chuỗi định vị và ghi chú tự viết. Ghi chú nêu điều đáng nghe hoặc thử, cũng là lý do chọn mục đó. Git lưu lịch sử tuyển chọn. Ca đã lưu giữ snapshot trích dẫn của lần chấm. Với mục đổi tên, giữ mục lịch sử còn được ca cũ dẫn chiếu. Nguồn bên ngoài có quyền chưa xác nhận chỉ có đường dẫn, metadata và ghi chú tự viết. Các trường quyền tách việc tra cứu ghi chú khỏi quyền dùng nội dung gốc cho huấn luyện và phân phối. Bộ nhập chỉ nhận các cột đã khai báo. Không chép văn bản, transcript hoặc media vào cột ghi chú.

SQLite FTS5 giữ chỉ mục dẫn về từng đoạn. Truy vấn chuẩn hóa dấu, mở rộng một số cụm Việt–Anh, lọc kỹ năng và ưu tiên hai tác giả khi có kết quả. Ba truy vấn hồi quy là “điệp khúc”, “sau nhịp”, “đuôi bass”. Tập nhỏ này chưa đo được recall trên mọi cách diễn đạt. TikTok và Facebook chặn công cụ qua robots.txt. Các video YouTube tìm được và một số bài Sound On Sound không mở được trực tiếp trong lần kiểm tra này, nên không tính vào 22 nguồn.

## Dữ liệu và lệnh tái lập

Chạy từ gốc repo trong môi trường Python 3.11 của dự án. Thư mục `.local-grading` được Git bỏ qua. Các lệnh xuất tạo tệp mới để tránh ghi đè bản đã duyệt.

```powershell
New-Item -ItemType Directory -Force .local-grading | Out-Null
.\.venv\Scripts\python -m coach.grade_cases index
.\.venv\Scripts\python -m coach.grade_cases search --query "sau nhịp" --skill pocket
.\.venv\Scripts\python -m coach.grading_examples .local-grading/evaluation.jsonl
.\.venv\Scripts\python -m coach.grade_cases validate --input .local-grading/evaluation.jsonl
.\.venv\Scripts\python -m coach.grade_cases coverage --input .local-grading/evaluation.jsonl
.\.venv\Scripts\python -m coach.grade_cases export --input .local-grading/evaluation.jsonl --out .local-grading/training.jsonl
```

Không truyền `--input` để đọc các ca đã lưu trong SQLite. Dùng `--db` để chỉ định bản sao thư viện. Schema 1 lưu ID bài gốc, dự án, take, mục tiêu, rubric, ngữ cảnh đầu vào, dấu vân tay từng tệp, phiên bản analyzer, số đo, mốc nghe, nguồn và phản hồi. Nếu có bản B, ca lưu SHA-256, số đo, thông tin căn mốc và phản tư. Audio không được ghi vào SQLite.

Người duyệt có thể xuất JSONL từ UI, nghe audio được cấp phép, sửa nhận xét trong bản sao rồi điền `reviewers`, `review` (`approved` hoặc `disputed`) và `agreement` (điểm đồng thuận hoặc lý do hai người chọn khác nhau). Lưu lựa chọn thay thế và lý do trong `reflection`. Ghi `rights=training-authorized` cùng căn cứ ở `rights_basis` khi có quyền cho dữ liệu đó. Export huấn luyện chỉ nhận ca đã duyệt có căn cứ quyền và giữ ID, URL, mục tài liệu cho nguồn. Mặc định lệnh xuất chỉ lấy train. Dùng `--split validation` hoặc `--split test` để xuất riêng từng tập. Bộ fixture đánh giá nằm toàn bộ ở test. Với 7 ca nháp, kết quả export huấn luyện là 0 dòng.

Hash ID bài gốc quyết định train, validation hoặc test. Cùng dự án phải cùng bài gốc. Validator kiểm tra khóa dự án/take, trích dẫn, mốc nghe, split và SHA-256 trên cả A, B và stem. Remix hoặc audio được mã hóa lại cần được gán đúng ID bài gốc khi nhập. SHA-256 chỉ phát hiện bản trùng ở mức byte. Khi thêm dữ liệu, chạy validate trên **toàn bộ** ca trước khi tách tập.

## Kết quả kiểm tra ban đầu

| Ca tổng hợp | Bằng chứng và vị trí | Giới hạn và kiểm tra B |
|---|---|---|
| Pop ballad, mix stereo và hai marker | Verse 0–1 s có RMS 0,0707 FS. Chorus 1–2 s có RMS 0,1414 FS. | RMS mô tả độ lớn. Nghe chuyển tiếp sau khi giảm lớp đệm trước chorus. Xác nhận lại marker trước khi so RMS B. |
| Pop R&B, mix và bè phách đen đã căn, 120 BPM, mốc 0 s | Bốn attack ước lượng, trung vị +30 ms so với phách. | Cửa sổ dò 10 ms. Thử một vị trí gần phách hơn trong Piano roll, nghe cùng click rồi tắt click. Chơi trễ có thể hợp ý đồ. |
| Melodic trap, mix và hai stem cùng vùng xuất | Kick và 808 cùng tập trung ở 20–60 Hz từ 0,50 đến 1,00 s. | Chưa xác định được masking. Hạ riêng mức 808, nghe attack của kick trên A/B đã cân mức. |
| Ba ca chỉ có mix | Mỗi ca chỉ ra marker, grid hoặc stem còn thiếu. Cả ba không gắn mốc nghe. | Bổ sung đúng đầu vào; một WAV stereo không đủ để quy lỗi cho một bè cụ thể. |
| Trap có khoảng trống đã biết | Hai stem có năng lượng dải trầm nhưng phát lệch nhau theo thời gian. Không gắn cờ chồng dải. | Nghe phiên bản hiện tại trước khi quyết định chỉnh. |

Ba ca đủ ngữ cảnh khớp vị trí đã tạo. Cả ba ca thiếu ngữ cảnh từ chối phán đoán đúng tiêu chí. Ca âm tính không bị báo lỗi chồng dải. Kiểm thử riêng loại trường hợp hai stem chỉ trùng dải cao. Các ca kiểm tra trích dẫn có ID, URL, mục thật và thao tác trong DAW; chưa có điểm chuyên gia cho tính phù hợp hoặc mức dễ thực hiện của lời khuyên. Khi có bài thật, người duyệt ghi riêng vị trí đúng/sai, bằng chứng có hỗ trợ nhận xét, đoạn nguồn có hỗ trợ nguyên tắc, thao tác thực hiện được và có bắt lỗi vô cớ hay không. Giữ nguyên các ý kiến bất đồng khi cả hai cách xử lý đều hợp mục tiêu.

Ba luồng chính đi qua Streamlit AppTest với WAV stereo tự sinh, bản B, lưu SQLite và tạo nút xuất. Edge headless trên Windows đã tải và phát WAV thật, đo đầu ra A/B 440/880 Hz, mở trang chấm, tải hai WAV, kiểm tra chiều rộng 390 px và Tab trong trình phát. Chưa có buổi nghe trên loa/tai nghe với người học hoặc người duyệt.
