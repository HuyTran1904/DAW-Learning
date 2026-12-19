Đọc toàn bộ file DAW-Learning-Accuracy-UX.md và AGENTS.md.

Bạn là Tech Lead, AI Engineer, Audio DSP Engineer,
UI/UX Designer và QA Engineer của dự án này.

Hãy chủ động triển khai toàn bộ yêu cầu trong tài liệu
theo thứ tự ưu tiên.

Không chỉ lập kế hoạch. Hãy thực sự code, chạy ứng dụng,
kiểm thử, phát hiện lỗi, sửa lỗi và kiểm tra lại.

Cập nhật TASKS.md sau mỗi giai đoạn.
Tiếp tục công việc qua nhiều phiên nếu cần.

Không báo hoàn thành khi chưa có bằng chứng kiểm thử.

# DAW-Learning · Nâng độ chính xác của gia sư và cải thiện UI/UX

**Tài liệu triển khai cho Codex trong VS Code** · 18/12/2026  
**Dự án** [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning) · **Mốc đã đánh giá** [28ae06e](https://github.com/HuyTran1904/DAW-Learning/tree/28ae06e) · Windows 1.0.0rc1

> **Lệnh bắt đầu cho Codex**  
> Đọc toàn bộ tài liệu này và `AGENTS.md` trong repo. Đối chiếu với mã hiện tại, tự triển khai từng đợt dưới đây, viết test tái hiện lỗi trước khi sửa, chạy ứng dụng và kiểm tra kết quả. Bắt đầu bằng lỗi CI và sáu câu hỏi tiếng Việt ở mục 2. Tiếp tục các phần có thể làm trong cùng phiên. Ghi bằng chứng và việc còn lại vào `TASKS.md` để phiên sau tiếp tục được. Chỉ đánh dấu hoàn tất khi có kết quả kiểm tra tương ứng.

## Đích đến

Một người mới học FL Studio trên Windows có thể hỏi bằng lời thường ngày, nhận được một thao tác đúng với vấn đề của mình, nghe ngay sự khác biệt và tự quyết định có giữ thay đổi hay không. Họ có thể bắt đầu khi chưa có WAV, chưa cài Ollama hoặc chưa biết thuật ngữ sản xuất nhạc.

**Bài kiểm tra xuyên suốt** — Huy làm một đoạn Pop R&B ở 100 BPM. Bạn ấy hỏi “Sao 808 nghe sai tông?”, tìm đúng bài, nghe ví dụ, sửa một nốt trong Piano roll, so A/B và lưu lý do. Hôm sau mở ứng dụng, Huy thấy mình đã thử gì và còn cần kiểm tra điều gì. Nếu chỉ có bản mix và thiếu nốt tham chiếu, gia sư nói rõ chưa xác định được cao độ 808.

| Thứ tự | Kết quả cần giao | Cách quyết định đạt |
|---|---|---|
| P0.1 | Quy trình kiểm tra Windows chạy được | Workflow hợp lệ, ghi rõ kết quả thực chạy và phần chờ Windows |
| P0.2 | Gia sư hiểu câu hỏi FL Studio thông dụng | Đúng cả sáu tình huống bắt buộc, có kiểm tra câu mới và câu mơ hồ |
| P0.3 | Nạp và phân tích được bài nhạc dài | Qua kiểm thử WAV 120 giây và luồng xử lý 3–5 phút |
| P1.1 | Người mới có thể học ngay | Nghe được mẫu trong tối đa hai thao tác từ màn hình đầu |
| P1.2 | Phản hồi âm nhạc có căn cứ | Đo được, nghe lại được, biết khi nào cần thêm dữ liệu |
| P2 | Xác minh với người học và producer | Báo cáo độc lập theo từng kỹ năng, ghi rõ cỡ mẫu và bất đồng |

Đây là kế hoạch và tiêu chí đề xuất. Các ô nghiệm thu cuối tài liệu đang để trống có chủ đích.

## 1. P0.1 · Giữ an toàn dữ liệu và khôi phục kiểm thử Windows

1. Đọc `docs/BIG_UPGRADE_STATUS.md`, `docs/GRADING.md`, `docs/ROADMAP.md`, `docs/FIRST_SESSION_PILOT.md` và phần mới nhất của `TASKS.md`. Ghi nhánh, commit, hệ điều hành, phiên bản Python và thay đổi chưa commit. Nếu bản hiện tại đã sửa một lỗi, xác minh bằng test rồi chuyển sang lỗi tiếp theo.
2. Dùng thư mục tạm cho SQLite, WAV, MIDI, các thao tác xoá và khôi phục. Giữ nguyên thư viện người học và thay đổi có sẵn. Không đưa audio cá nhân, đường dẫn máy, khóa API hoặc ghi chú riêng vào Git hay báo cáo công khai.
3. Khắc phục [lỗi GitHub Actions](https://github.com/HuyTran1904/DAW-Learning/actions/runs/50281434665) ở `.github/workflows/windows-tests.yml`. Tại mốc đã đánh giá, phần `--only-binary=:all:` theo sau bởi khoảng trắng làm YAML lỗi dòng 35. Giữ nguyên tham số pip và đặt lệnh trong khối nhiều dòng.

```yaml
      - name: Download locked binaries
        run: |
          .\.venv\Scripts\python.exe -m pip download --only-binary=:all: -r requirements-win311.lock -d .local-grading/rc-wheels
```

4. Kiểm tra cú pháp và cấu trúc bằng `actionlint` nếu có. Chạy các lệnh phù hợp ở mục 6. Ghi riêng trạng thái phân tích YAML, test local, GitHub Actions, cài ZIP ngoại tuyến và restore. Kiểm tra các trigger hiện có trước khi kỳ vọng workflow chạy. Chỉ báo CI xanh sau khi xem được lần chạy thành công đúng commit.

**Mốc đối chiếu từ lần đánh giá trước** — Linux chạy 740 test đạt, bỏ qua 2 test launcher Windows và có 1 cảnh báo Altair. Bộ cài nhận 65 bài, 30 mục tài liệu. Bộ chấm tạo 19 ca tổng hợp hợp lệ, xuất 0 dòng đủ điều kiện huấn luyện. Đo lại trên phiên bản đang làm, giữ nguyên cả các ca thất bại trong báo cáo.

## 2. P0.2 · Trả lời đúng việc người học đang gặp

### 2.1. Sáu tình huống phải tái hiện từ giao diện

Chạy từ **Gia sư sản xuất nhạc → Hỏi theo mục tiêu** với hồ sơ trống. Kiểm tra nội dung trả lời đầu tiên, bài được chọn, nguồn được dẫn và hành động tiếp theo. Giữ những ca đã đúng để chống lỗi tái diễn.

| Câu người học nhập | Kết quả đã thấy ở 28ae06e | Hành vi cần đạt |
|---|---|---|
| Cách thêm Pattern 2 | Chọn âm và layering | Hướng dẫn tạo pattern trống, đặt tên và đưa vào Playlist. Phân biệt tạo mới với nhân bản, giữ Pattern 1 |
| Làm sao biết 808 đúng tông | Cân bằng âm lượng | Mở `bass_808`, nghe phần ngân ổn định và so với nốt đích. Chưa đủ thông tin thì yêu cầu nốt hoặc stem |
| Chỉnh tông 808 | Chỉnh tông bass 808 theo hợp âm | Giữ đúng `bass_808` và cùng hướng dẫn như câu trên |
| Chuột thì có tiếng nhưng MIDI thì k có tiếng | Đường đi tín hiệu trong Mixer | Kiểm tra FL có nhận tín hiệu MIDI, thiết bị Input đã Enable và nhạc cụ đang chọn. Tách nhánh có và không có tín hiệu |
| Cách làm hi hat roll trap | Gain staging | Hướng dẫn chia nhỏ một đoạn hi-hat, thử nhịp đều và tự nghe lại. Đưa ví dụ MIDI hoặc mở bài groove phù hợp |
| R&B snare đánh sau phách | Groove trống và bass | Giữ đúng nhóm groove. So phiên bản đúng lưới với bản trễ có chủ ý, tránh tự động coi trễ là lỗi |

### 2.2. Cách triển khai

- Tách xử lý câu hỏi ra khỏi `coach/mentor_ui.py`. Dùng một hàm dùng chung cho giao diện và test. Trả về mục đích, câu trả lời ngắn, hướng dẫn tiếp theo, bài liên quan nếu có, nguồn và thông tin còn thiếu. Cho phép trả lời thao tác FL Studio mà không bắt người học mở một bài lý thuyết.
- Kiểm tra `coach/lesson_search.py`, `coach/lesson_terms.tsv`, `coach/mentor.py` và `coach/grading_library.py`. Xử lý tiếng Việt có dấu, không dấu, cách viết “k/ko”, “hi hat/hi-hat/hihat”, thuật ngữ Anh–Việt. Bảo toàn phủ định, số thứ tự, BPM và ký hiệu nốt như C♯, B♭. Ngăn số “2” trong “Pattern 2” tự kéo kết quả sang Parametric EQ 2.
- Tách yêu cầu thao tác, khắc phục sự cố, học kiến thức và chấm bản thu. Khi câu hỏi chỉ là “nó không có tiếng”, hỏi một câu phân nhánh ngắn. Nếu người học vừa nói chuột có tiếng, dùng dữ kiện đó trong lượt tiếp theo. Cho phép đổi chủ đề và xóa ngữ cảnh.
- Bổ sung hướng dẫn còn thiếu dựa trên mục phù hợp trong tài liệu chính thức Image-Line. Xác minh đúng phiên bản, menu và phím tắt trên Windows. Chỉ hiển thị liên kết khi đoạn nguồn thật sự hỗ trợ hướng dẫn. Giữ nút **Chưa giải quyết được** để thử bước kiểm tra tiếp theo.
- Giữ FTS5 làm mốc so sánh. Thử xếp hạng theo cụm từ, ngữ cảnh và độ khớp trước. Chỉ thêm tìm kiếm ngữ nghĩa cục bộ nếu số liệu cho thấy còn bỏ sót cách diễn đạt tương đương. So độ đúng, độ trễ, RAM và khả năng hoạt động khi mô hình bị tắt. Không yêu cầu API trả phí.
- Dùng cùng quy tắc chọn bài trong tìm kiếm và gia sư khi người học tìm bài. Giữ tìm kiếm dự án, phiên bản và lịch sử riêng. Kiểm tra cả danh sách kết quả lẫn bài thực sự mở sau khi nhấn nút.

### 2.3. Đo độ chính xác mà không học thuộc đề

Viết test hồi quy cho sáu câu trên và các cặp dễ nhầm. Ví dụ “808 quá to” khác “808 sai tông”, “thu MIDI” khác “xuất MIDI”, “Pattern 2” khác “EQ 2”. Không viết nhánh điều kiện so khớp nguyên văn sáu câu.

Giữ `tests/retrieval_queries.csv` cho phát triển. Dùng `coach/retrieval_eval.py` để đo nguồn theo cặp ID và mục tài liệu. Bổ sung phép đo chọn đúng hành động và bài học vì tìm đúng tài liệu chưa bảo đảm trả lời đúng. Tập kiểm tra độc lập đề xuất gồm 60 câu mới từ người học, chia thành 40 câu có đáp án, 10 câu thiếu dữ kiện và 10 câu ngoài phạm vi. Tách theo nhóm ý định và cách diễn đạt để tránh rò rỉ giữa các tập. Khóa nhãn trước khi chấm.

| Chỉ số | Mục tiêu thử nghiệm đề xuất |
|---|---|
| Hành động đầu tiên đúng trên 40 câu có đáp án | Ít nhất 36/40 |
| Có nguồn đúng trong ba kết quả đầu | Ít nhất 95% số câu có nguồn đã gán nhãn |
| Hỏi lại đúng khi thiếu dữ kiện | Ít nhất 9/10 |
| Từ chối suy đoán ngoài phạm vi | Ít nhất 9/10 |
| Nguồn, mốc âm thanh hoặc thao tác bị bịa | 0 trường hợp trong bộ kiểm tra |

Báo từng tử số, mẫu số và ví dụ sai. Khi chưa có dữ liệu độc lập, ghi **chưa đánh giá**. Tách kết quả tự sinh khỏi kết quả người dùng thật.

## 3. P0.3 · Xử lý bản nhạc dài đúng phạm vi

**Ca tái hiện** — WAV PCM16 stereo 44,1 kHz, 120 giây, khoảng 20,19 MiB bị từ chối. Tệp có 10.584.000 mẫu gộp hai kênh, vượt giới hạn 10 triệu trong `coach/audio.py`. Nhãn 32 MiB trên giao diện chỉ mô tả dung lượng tệp.

1. Tạo một nơi khai báo giới hạn và kiểm tra sự nhất quán giữa `.streamlit/config.toml`, `coach/audio.py`, `coach/analyzer_ui.py`, `coach/exports.py`, `coach/grading_ui.py` và luồng stem. Kiểm tra cả đường tải thủ công lẫn thư mục FL Studio. Hiển thị giới hạn và cách xử lý trước khi người học tải tệp.
2. Đọc metadata trước khi cấp phát bộ nhớ. Cho phép WAV 120 giây ở trên được phân tích đầy đủ. Với tệp dài, ưu tiên đọc theo khối cho những phép đo hỗ trợ. Giảm số điểm vẽ waveform độc lập với độ phân giải tín hiệu dùng để đo. Tránh nhân bản toàn bộ audio khi Streamlit chạy lại.
3. Mục tiêu cho bài 3–5 phút là nạp được WAV stereo 44,1/48 kHz, PCM16/24, chọn được đoạn để nghe và phân tích. Tệp 5 phút stereo 48 kHz PCM24 cần khoảng 82,4 MiB chưa tính header. Điều chỉnh giới hạn upload và bộ nhớ theo số đo, chặn sớm tệp vượt ngân sách. Giữ đường xử lý cục bộ có giới hạn cho máy ít RAM.
4. Ghi rõ **Toàn bài** hoặc **Đoạn đã chọn**, mốc trên tệp gốc, độ dài và phép đo khả dụng. Không lấy trung bình LUFS của các đoạn để đại diện toàn bài. Khi đổi đoạn hoặc tệp, bỏ kết quả cũ. Không âm thầm cắt đuôi. Giữ đồng bộ A/B, kiểm tra cả hai stem và phiên bản đã lưu.
5. Tạo WAV tạm có xung ở đầu, giữa, cuối và sát biên khối. So peak, RMS và vị trí với tín hiệu gốc. Thử thêm im lặng, đảo cực, file thiếu dữ liệu, FLAC/MP3 nhỏ nhưng giải mã dài, nhiều stem, tệp ngay dưới và trên giới hạn. Đo thời gian xử lý, RAM cao nhất và thao tác nạp lại. Ghi cấu hình máy và benchmark trước/sau.

**Nghiệm thu** — Ca 120 giây qua từ trình duyệt. Chọn được 10 giây cuối bản 5 phút và nghe đúng xung cuối. Kết quả lưu và mở lại đúng mốc gốc. Thử tệp vượt giới hạn không làm mất phiên học. Đối chiếu bộ PCM tổng hợp với FFmpeg, ghi riêng trường hợp im lặng và ước lượng đỉnh nội suy.

## 4. P1.1 · Thiết kế lại trải nghiệm học

### Một màn hình đầu, một việc chính

| Hoàn cảnh | Nội dung chính | Nút nổi bật |
|---|---|---|
| Lần đầu, chưa có nhạc | “Nghe thử hai bản trống. Bản nào làm bạn dễ gõ theo hơn?” | **Nghe thử 30 giây** |
| Đã lưu bài | Tên bài, bước đang dở, thời gian còn lại, lần thay đổi gần nhất | **Học tiếp** |
| Đã có bản xuất | Mục tiêu, tên phiên bản và đoạn cần so | **So sánh A/B** |
| Không biết sửa lỗi ở đâu | Ô hỏi tiếng Việt kèm ví dụ MIDI mất tiếng, 808 sai tông | **Tìm cách xử lý** |

Dùng mẫu có sẵn, cho phép bỏ qua khảo sát để nghe ngay. Nếu tiêu đề nêu 30 giây, bảo đảm nhiệm vụ thực tế hoàn thành được trong thời lượng đó hoặc đổi nhãn theo độ dài thật. Sau lần nghe đầu mới mời lưu mục tiêu. Khi chưa có tệp, luôn có lối vào **Dùng bản mẫu**. Giữ đường mở trực tiếp Analyzer cho người đã quen.

### Điều hướng và giao diện

- Sửa lỗi nhóm sidebar trong `coach/studio_ui.py` và `coach/assets/studio.css`. Hiện tên nhóm được chèn bằng `nth-of-type` ở vị trí 1, 4, 9, 14 trong khi danh sách Python có 19 trang. Sinh tiêu đề, biểu tượng và trang từ cùng một cấu trúc dữ liệu. Dùng tiêu đề thật để trình đọc màn hình nhận được.
- Đề xuất năm mục chính **Hôm nay**, **Học & luyện tai**, **Phân tích & chấm bài**, **Dự án**, **Cài đặt**. Đặt chức năng duyệt chuyên gia ở khu vực nâng cao. Kiểm tra đủ 19 đích cũ, không trùng, không mất truy cập từ tìm kiếm, lịch hoặc bài học. Duy trì khóa nội bộ ổn định khi đổi nhãn.
- Giữ nền tối, xanh ngọc cho hành động chính và tím cho nội dung học. Giảm chiều cao banner ở trang công cụ. Tăng độ rõ của chú thích, dùng cỡ chữ nội dung khoảng 16 px, nhịp khoảng cách 8 px. Mục tiêu tương phản chữ thường ít nhất 4,5:1. Trạng thái có cả chữ hoặc biểu tượng. Hỗ trợ giảm chuyển động và focus bàn phím.
- Cây kỹ năng mặc định hiện bài đang học, điều kiện tiên quyết và tối đa ba bước kế tiếp. Cho mở **Toàn bộ 65 bài** với danh sách tìm được bằng bàn phím. Sơ đồ đầy đủ có phóng to và cuộn riêng. Số bài lấy từ dữ liệu hiện hành.
- Trong trang chấm, đưa chọn mục tiêu, nạp A và nghe lên trước. Mở dần các tùy chọn stem, thị trường, nguồn và xuất JSONL khi cần. Tạo trạng thái trống, đang xử lý, thất bại và thử lại. Giữ mục tiêu khi phải chọn lại tệp. Giải thích thuật ngữ lần đầu, ví dụ “stem là tệp âm thanh riêng của một bè”.
- Khi rời trang có thay đổi chưa lưu, cho lưu nháp hoặc cảnh báo rõ. Giữ quyền xóa dữ liệu và khôi phục. Không tự ghi audio vào SQLite. Nếu người học cần nạp lại WAV sau khi mở app, ghi rõ điều đó trước khi đóng.

### Kiểm tra giao diện bằng trình duyệt

| Kích thước | Việc phải thử |
|---|---|
| 1440 × 900 và 1366 × 768 | Nút chính dễ thấy, tiêu đề đúng nhóm, chọn bài từ tìm kiếm, phát A/B, lưu và mở lại |
| 768 × 1024 | Chuyển sidebar, bảng và biểu đồ không che điều khiển |
| 390 × 844 | Mở menu, bắt đầu bằng mẫu, đặt mốc bằng số, phát và dừng. Không cuộn ngang cả trang |
| Zoom 200% và chỉ dùng bàn phím | Tab theo thứ tự, chọn A/B, đổi mốc, lưu, thoát hộp thoại, không mất focus |

Chụp ảnh trước/sau ở cùng kích thước và dữ liệu giả. Kiểm tra âm thanh thực sự tới đầu ra trình duyệt bằng công cụ đo sẵn có. Ảnh đẹp hoặc nút đổi màu chưa xác nhận phát đúng đoạn, đúng bản và dừng đúng lúc.

## 5. P1.2 · Chấm bài theo mục tiêu âm nhạc

Đọc `coach/grading.py`, `coach/genre_checks.py`, `coach/harmony.py`, `coach/pocket.py` và `coach/grading_reviews.py`. Hiện đổi thẻ thể loại chủ yếu thay đổi câu hỏi nghe và có thể thay nguồn. Giữ số đo vật lý nhất quán. Chỉ thay đổi diễn giải khi có thông tin về nhịp, bè, cấu trúc hoặc ý đồ âm nhạc.

### Mẫu nhận xét cần hiển thị

> **Bạn muốn giữ cảm giác hơi trễ của bè đệm.**  
> **Điều đo được** — Trong đoạn 0–1,25 giây của mẫu 120 BPM, bốn lần vào âm có độ trễ trung vị 30 ms so với phách gần nhất.  
> **Điều chưa biết** — Độ trễ có thể đến từ cách chơi hoặc phần đầu âm của nhạc cụ. Chưa đủ để kết luận lệch nhịp.  
> **Thử một thay đổi** — Giữ bản A. Trong B, dịch một nốt đệm gần phách hơn, giữ nguyên tiếng đàn và lực đánh.  
> **Nghe kiểm tra** — Lặp cùng hai ô nhịp nếu có đủ audio, so với snare ở mức nghe tương đương. Bản nào giữ được độ thả mà vẫn dễ hát theo?  
> **Quyết định** — Giữ A / Chọn B / Chưa nghe rõ. Lưu lý do và bài tập tiếp theo.

Đây là ví dụ minh họa trên mẫu tổng hợp. Mọi giá trị hiển thị phải đến từ chính tệp được nạp. Mỗi phản hồi chỉ nêu một ưu tiên chính. Phân biệt **đo trực tiếp**, **ước lượng**, **giả thuyết cần nghe** và **thiếu dữ liệu**. Cho truy ngược nguồn theo từng nhận xét. Mô hình ngôn ngữ không được tự điền số đo hoặc thay đổi mốc nghe.

| Kỹ năng | Dữ liệu và phép kiểm | Đối chứng cần có |
|---|---|---|
| Pop/V-Pop, Pop ballad | Đặt mốc verse và chorus. So mức, lớp nhạc cụ nếu có stem và độ rõ hook qua A/B | Chorus tối giản có chủ đích. Không mặc định chorus lớn hơn là hay hơn |
| R&B, Pop R&B, Neo-soul | Grid có điểm đầu đúng, bè nhịp riêng hoặc MIDI. So độ lệch có hệ thống và độ phân tán qua nhiều ô | Trễ ổn định, trễ ngẫu nhiên, swing, attack chậm và sai mốc đầu |
| Trap, melodic trap, Trap Soul | Kick và 808 xuất cùng mốc. Nghe vùng trùng dải. Khi kiểm tông cần đoạn ngân ổn định và nốt đích | Kick và bass cùng dải nhưng vẫn rõ, 808 có glide, 808 cố ý dài và trường hợp thiếu stem |
| Hòa âm R&B | Ưu tiên MIDI có nhãn, kiểm tra nốt bass và chuyển bè. Thử maj7, m7, add9, maj9, m9, sau đó mở rộng 11/13 | Hợp âm đảo, thiếu nốt gốc, pedal, nhiều cách đặt tên. Bộ dò triad hiện có phải báo ngoài phạm vi khi không chắc |
| Vocal Pop/R&B | Lead, double cùng mốc, mức tương đối được giữ. Nghe từng chữ và chỗ luyến qua A/B | Bè đôi to có chủ ý. Chỉ từ RMS chưa suy ra rõ lời hoặc hát tốt |
| Hi-hat Trap | MIDI có tempo, vị trí nốt, độ dài và velocity. Nghe lặp với kick/snare, so chia đều với roll | Triplet có chủ đích, hi-hat lệch lưới do swing, bản mix thiếu MIDI |

**Kiểm tra chống báo lỗi oan.** Dùng cùng tín hiệu với hai ý đồ đối lập, chẳng hạn “giữ độ trễ” và “bám click”. Phép đo phải giống nhau. Câu hỏi kiểm tra phải giúp so hai lựa chọn theo ý đồ. Tắt Ollama, đổi thể loại, đảo A/B, thay tệp, đổi tempo, đổi mốc và nạp stem không đồng bộ. Không tái sử dụng nhận xét cũ sau khi đầu vào thay đổi.

## 6. Chạy kiểm thử sau mỗi đợt

Dùng thư mục làm việc riêng với Python 3.11 và các phiên bản trong repo. Lệnh dưới đây dành cho PowerShell tại thư mục gốc của bản kiểm thử Windows. Kiểm tra mã thoát sau từng lệnh, sửa lỗi và chạy lại. Nếu chỉ có Linux, dùng đường dẫn Python tương ứng và ghi rõ phần Windows chưa được thử.

```powershell
git status --short --branch
git rev-parse HEAD
.\install.cmd --no-pause
$py = ".\.venv\Scripts\python.exe"
& $py -m coach.check_install
& $py -m pytest -q -rs
& $py -m tests.compare_ffmpeg
& $py tests/browser_abx.py
& $py tests/browser_abx.py --weekly
& $py tests/browser_abx.py --full
```

Đối chiếu FFmpeg khi có binary trong PATH. Các kịch bản trình duyệt cần Node.js 22 trở lên và trình duyệt phù hợp. Chỉ chạy thêm `--full --ollama` khi đã có mô hình yêu cầu. Dùng lệnh sau để mở giao diện thủ công trong bản thử tách biệt.

```powershell
& $py -m streamlit run app.py --server.address 127.0.0.1
```

Tạo bộ ca tổng hợp dưới đường dẫn mới cho từng lần chạy. Không dùng đường dẫn chứa dữ liệu học tập.

```powershell
$run = Join-Path ".local-grading" ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $run -Force | Out-Null
& $py -m coach.grading_examples "$run/evaluation.jsonl"
& $py -m coach.grade_cases validate --input "$run/evaluation.jsonl"
& $py -m coach.grade_cases coverage --input "$run/evaluation.jsonl"
& $py -m coach.grade_cases export --input "$run/evaluation.jsonl" --out "$run/training.jsonl"
```

| Đợt | Kiểm tra trọng tâm trước khi chạy toàn bộ |
|---|---|
| Gia sư | `tests/test_lesson_search.py`, `tests/test_mentor.py`, `tests/test_retrieval_eval.py` và test mới qua UI |
| Audio | `tests/test_audio.py`, `tests/test_exports.py`, `tests/test_grade_cases.py` và test biên tệp dài |
| UX | `tests/test_first_session.py`, `tests/test_studio_search.py`, `tests/browser_audio_smoke.cjs` qua launcher Python |
| Chấm và lưu | `tests/test_grade_cases.py`, `tests/test_grading_reviews.py`, `tests/test_abx_history.py`, `tests/test_restore.py` |

Nếu trang mặc định đổi, cập nhật test để kiểm tra cả trang mới và đường vào Analyzer. Giữ các kiểm tra xác nhận âm thanh thực sự phát. Chạy so sánh dữ liệu cũ sau migration và thử phục hồi bản sao trong thư mục tạm.

## 7. P2 · Xác minh với người học và producer

**Buổi học đầu tiên.** Đề xuất mời 5 người mới thử bản mẫu và 5 người tự xuất từ FL Studio. Dùng phiếu trong `docs/FIRST_SESSION_PILOT.md`. Ghi thời gian đến lần nghe đầu, số thao tác cần trợ giúp, điểm bỏ cuộc, tỷ lệ lưu được quyết định A/B và khả năng làm lại sau 48 giờ. Mục tiêu thử ban đầu là ít nhất 4/5 người ở mỗi nhóm hoàn thành vòng học không cần chỉ tay. Ghi riêng kết quả từng nhóm và người chưa quay lại.

**Chất lượng nhận xét.** Theo kế hoạch hiện có, thử trước một bài mỗi nhóm, sau đó hướng tới 12 bài gốc có quyền sử dụng, gồm Pop/V-Pop, Pop ballad, Pop R&B và melodic trap. Chọn ít nhất một bài mỗi nhóm để hai producer nghe độc lập trước khi mở gợi ý máy. Ghi cả trường hợp họ bất đồng. Không gom kết quả khác kỹ năng thành một điểm AI chung.

- Đo độ khớp mốc nghe, bằng chứng đúng, trích dẫn hỗ trợ nhận xét, thao tác thực hiện được và tỷ lệ báo lỗi oan trên những ca được xác nhận đã đạt. Báo riêng ca thiếu dữ liệu và số ca máy từ chối đúng.
- Giữ WAV, MIDI, stem, take và remix của cùng bài trong cùng tập dữ liệu. Theo dõi quyền nghe, lưu, đánh giá, huấn luyện và phân phối riêng. Tôn trọng thu hồi quyền. Dùng ca tổng hợp cho hồi quy, tách khỏi số liệu producer.
- Trước khi mở tập kiểm tra độc lập, chốt tiêu chí theo từng kỹ năng với người duyệt. Giữ nhãn **Thử nghiệm** khi chưa đủ bằng chứng. Chặn phát hành phần có lỗi bịa nguồn, bịa mốc, nhầm vai trò stem hoặc làm mất dữ liệu.
- Chỉ thử fine-tuning khi có lỗi lặp lại đã đo được, dữ liệu được phép huấn luyện, nhãn duyệt và tập so sánh độc lập với hệ thống tra cứu hiện tại. Khi chưa có nhạc thật, tiếp tục hoàn thiện công cụ duyệt, test đối chứng và báo cáo. Không giả lập người duyệt thật.

## 8. Biên bản bàn giao cho từng phiên Codex

Cuối mỗi đợt, cập nhật `TASKS.md` và tài liệu liên quan. Lưu ảnh thử, log và số đo ở thư mục bỏ qua bởi Git. Mỗi kết luận cần có cách tái hiện.

```markdown
### Ngày · Đợt · Commit
- Vấn đề người học gặp và cách tái hiện
- Hành vi trước và sau, tệp đã đổi
- Lệnh đã chạy, môi trường, số đạt / lỗi / bỏ qua và lý do
- Kết quả UI, audio, thời gian và RAM nếu có
- Bằng chứng thực tế, giới hạn, cách hoàn tác
- Việc chưa xác thực, phụ thuộc bên ngoài
- Bước triển khai tiếp theo và test cần chạy đầu tiên
```

### Danh sách nghiệm thu

- [ ] Workflow Windows hợp lệ và có kết quả chạy đúng commit.
- [ ] Sáu câu hồi quy qua giao diện đã đúng. Có báo cáo riêng cho câu độc lập.
- [ ] Nạp được WAV 120 giây và nghe đúng cuối bài 5 phút.
- [ ] Người mới nghe được mẫu trong hai thao tác. Người quay lại tiếp tục đúng bài.
- [ ] Tất cả trang cũ truy cập được. Điều hướng đúng nhóm trên desktop và màn hình hẹp.
- [ ] A/B phát đúng, lưu được lựa chọn, khôi phục đúng và không rò rỉ audio.
- [ ] Mỗi nhận xét có bằng chứng, giới hạn và thao tác nghe kiểm tra.
- [ ] Phân biệt kết quả tự động, nhận xét producer và kết quả người học sau 48 giờ.

**Quy tắc kết thúc** — Báo riêng phần đã cài đặt, phần đã kiểm thử và phần đã được người thật xác nhận. Nếu còn thiếu người tham gia, thiết bị hoặc quyền dùng nhạc, ghi cụ thể phần nào đang chờ và tiếp tục các việc kỹ thuật độc lập.
