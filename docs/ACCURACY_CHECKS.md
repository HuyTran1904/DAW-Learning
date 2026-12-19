# Gia sư, nghe thử và đo âm thanh · 18/12/2026

Bản thử từ nhánh milestone/local-coach-validation sau 92b4d96a. Sao lưu SQLite trong Dữ liệu và quyền riêng tư trước khi thử. Dùng thư mục mới cho bản cài. Khi lưu tiến độ, ứng dụng thêm cột updated vào lesson_progress. Thời điểm cũ chưa biết được để trống. Khi quay lại bản cũ, dùng bản sao đã tạo trước nâng cấp.

## Thử nhanh trên máy

- Mở **Phòng học** khi chưa nạp tệp. Phát mẫu bốn giây, đổi A/B rồi dừng. Chọn mỗi đáp án một lần. Chỉ một đáp án đúng, vị trí bản giảm kick đổi theo ngày. Kiểm tra số bài đã hoàn tất không đổi. Mở **Buổi học đầu tiên** để lưu nhận xét riêng.
- Mở một bài qua **Bắt đầu học** hoặc **Học tiếp**. Đánh dấu bước đầu, lưu, về Phòng học rồi tải lại. Kiểm tra đúng tên bài, bước tiếp theo và thời gian theo UTC+7. Mở lại và đối chiếu các ô đã đánh dấu.
- Trong thư viện thử nghiệm, ghi thêm 15 phút ở **Tuần của bạn**. Kiểm tra tổng mới trong **Tổng kết tuần** và xác nhận ghi chú ngày cũ còn nguyên.
- Trong Gia sư sản xuất nhạc, thử “Sao 808 nghe sai tông?”. Mở bài hoặc chọn **Kiểm tông với stem 808**. Trên trang chấm, nạp mix A và riêng bè 808 cùng vùng Playlist, xác nhận căn chỉnh. Mở **Kiểm tông 808 · thử nghiệm**, nhập thời điểm bắt đầu nửa giây ngân đều và số nốt MIDI. Nốt 33 tương ứng 55 Hz với A4 = 440 Hz. Nghe ở mức nhỏ. Hai tín hiệu xem trước được chỉnh đỉnh riêng để so tông. Tránh so âm lượng từ cặp này.
- Bộ ước lượng dùng tự tương quan trên bốn cửa sổ, 20–160 Hz. Nếu phần ngân không ổn định, chọn vùng sau glide. Hài mạnh có thể gây nhầm quãng tám. Quay lại Piano roll, đổi một nốt, xuất B cùng vùng rồi so với A trong cả bản phối và lưu lý do. Kết quả kiểm tông thử nghiệm không tham gia chấm.
- Thử “chuột có tiếng”, tiếp theo “MIDI”. Nút **Chưa giải quyết được** đưa ra phép kiểm khác. **Xóa ngữ cảnh** xóa câu hỏi trong phiên. Câu không rõ cần mô tả thêm. Bộ từ khóa có thể hiểu sai phủ định và câu hỏi nhiều mục đích.
- Analyzer nhận tối đa 96 MiB. Bản ở trong cả hai giới hạn 32 MiB và 11,52 triệu mẫu gộp các kênh được đo trọn. Với WAV lớn hơn, tối đa 300 giây, nhập độ dài và mốc gốc hoặc bấm **Nghe đoạn cuối**. Dùng 10 giây cho tệp 5 phút để kiểm tra vùng 290–300 giây. LUFS chỉ áp dụng cho vùng đang đo. Các mốc trong đoạn tính từ 0. Lịch sử giữ mốc gốc và số đo. Muốn nghe lại cần nạp lại đúng WAV. Mỗi stem và bản chấm vẫn theo giới hạn đo trực tiếp. Xuất các bè từ cùng vùng, giữ mức tương đối.
- Khi có checklist chưa xong, màn hình đầu ưu tiên bài sửa gần nhất. Thời gian còn lại dựa trên phút đã gán trong bảy ngày. Mở lại bài để kiểm tra minh chứng và bước còn thiếu.

## Hỏi nhanh, học tiếp và kiểm tra MIDI

Từ ô hỏi dưới mẫu A/B, nhập câu rồi nhấn **Tìm cách xử lý**. Câu hỏi này không thay mục tiêu trong hồ sơ. Với bản đã chấm có lựa chọn và lý do, bấm **Xem quyết định A/B, lý do và bài luyện tiếp theo**. Lối tắt chọn lượt thêm gần nhất và bỏ qua dữ liệu tổng hợp. Muốn nghe lại phải nạp đúng tệp.

Trong **Chấm bài sản xuất**, chọn một trong hai kỹ năng sau. Cả hai nhận MIDI riêng ngay khi chưa có WAV. Tệp phải thuộc loại 0 hoặc 1, có PPQ, tối đa 512 KiB. Chọn track và kênh theo nhãn trong dự án. Kết quả nghe thử tách khỏi dữ liệu chấm WAV và chỉ có trong phiên.

- **Hòa âm mở rộng và chuyển bè** nằm trong kỹ năng voicing. Đặt hai mốc khi các nốt đang ngân. Xem số MIDI, nốt thấp nhất, nốt cao nhất và thay đổi giữa hai mốc. Các tên hợp âm dựa vào đủ thành phần của hợp âm ba, 6, 7, add9, 9, 11 hoặc 13. Ví dụ E–G–B–D có thể là Em7 hoặc G6. Khi thiếu gốc, ứng dụng không tự thêm một nốt C để suy ra Cmaj9. Nghe A đủ nốt rồi B bỏ nốt thấp nhất ở mỗi mốc. So với bè trầm thật trong dự án. CC64 được xử lý theo ngưỡng 64, chưa mô phỏng nửa pedal hay pitch bend.
- **Hi-hat và roll** nằm trong kỹ năng vị trí bè so với phách. Chọn đúng nốt hi-hat, đầu ô 4/4 và phách thử. Dùng MIDI đã xuất tempo ổn định 40–240 BPM trong ô. Đọc thời điểm, độ dài phím và velocity, nghe A giữ vị trí gốc và B thay một phách bằng bốn tiếng cách đều. Các tiếng trống nền được tổng hợp. Khoảng gõ khác lưới có thể do swing hoặc triplet. So với nhịp thật trong DAW trước khi quyết định giữ cách chia nào.

## Đo trên dữ liệu độc lập

Vào **Dữ liệu và quyền riêng tư → Đánh giá gia sư trên 60 câu độc lập** rồi bật **Mở bộ kiểm tra hành động đầu tiên**. Tải mẫu CSV và danh mục nguồn. Sau khi người duyệt khóa nhãn, nhập SHA-256 đã lưu và nạp CSV. Đối chiếu số dòng báo lỗi tại máy. JSON chỉ chứa thống kê, số dòng lỗi, trạng thái kiểm tra thủ công và mã băm. Tệp khác mã băm sẽ không hiển thị kết quả cũ. Tên nhóm family do người duyệt đặt, ứng dụng không tự phát hiện mọi cách diễn đạt tương đương.

Có thể kiểm tra nhanh tập phát triển nhỏ hơn bằng dòng lệnh dưới đây.

Chuẩn bị CSV UTF-8 riêng tư ngoài Git, tiêu đề `question,intent,lesson`. Chọn mã hành động pattern, clone, tune_808, balance, mouse, mouse_silent, midi_input, midi_record, midi_export, hat_roll, pocket, eq, grade, lesson, clarify hoặc outside. Mã bài theo coach/lesson_terms.tsv, để trống nếu không có bài. Tách nhóm ý định và cách diễn đạt khỏi bộ phát triển. Khóa tệp và lưu SHA-256 trước khi chấm. Mỗi dòng là câu hỏi mới với ngữ cảnh trống.

Để kiểm tra bộ 60 câu, dùng tiêu đề `question,intent,lesson,split,family,source_id,section`. Trong cùng tệp, ghi các câu phát triển với split `dev` và câu độc lập với `test`. Gán cùng mã family cho các cách diễn đạt tương đương của cùng ý định. Chương trình chặn trùng câu sau chuẩn hóa, trùng nhóm giữa hai tập, nhãn lạ và cơ cấu khác 40 hành động, 10 clarify, 10 outside trước khi chạy. Người duyệt cần kiểm tra việc chia nhóm và nguồn gốc dữ liệu.

Mỗi câu có thể gán một cặp nguồn. Dùng `manual,menu_patterns` cho trang Patterns hoặc ID và tên mục chính xác trong danh mục tra cứu. Để trống cả hai cột nếu chưa gán. Giữ SHA-256 từ lúc chốt nhãn. Chạy `python -m coach.goal_eval .local-grading/holdout.csv --independent --sha256 $hashDaKhoa` bằng Python của môi trường dự án. Chỉ câu test được chấm. Mỗi cặp số là số đúng và số đã thử. Mẫu số 0 nghĩa là chưa đánh giá. Đối chiếu failed_lines và source_failed_lines với CSV tại máy. source_top3 xét liên kết trong câu trả lời, manual_audit vẫn chờ người duyệt đọc nội dung, kiểm tra thao tác, nguồn và mốc âm thanh.

~~~powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m coach.goal_eval .local-grading/labels.csv --sha256 $hashDaKhoa
& $py -m pytest -q -rs
& $py -m tests.benchmark_long 120
& $py -m tests.benchmark_long 300
& $py tests/browser_abx.py --questions
& $py tests/browser_abx.py --capture after
& $py tests/browser_abx.py
& $py tests/browser_abx.py --long
& $py tests/browser_abx.py --zoom
& $py tests/browser_abx.py --weekly
& $py tests/browser_abx.py --full
~~~

Mỗi cặp số trong counts là số đúng và tổng số quan sát. So lesson với fts_first_lesson trên cùng những dòng có bài đích. Tra failed_lines trong CSV gốc. Dùng [quy trình truy xuất](GRADING.md) để đo nguồn theo ID và mục. Người duyệt phải đối chiếu thao tác, mốc và câu trích thực tế. Chưa có bộ 40 câu có đáp án, 10 câu thiếu thông tin và 10 câu ngoài phạm vi do người học cung cấp.

## Quan sát buổi đầu và duyệt độc lập

Theo [phiếu buổi đầu](FIRST_SESSION_PILOT.md), đặt giay_nghe_dau từ lúc bắt đầu đến lần nghe đầu tiên, để trống nếu chưa phát. Khi dừng, điền buoc_dung bằng bat_dau, tiep_tuc, san_pham hoặc so_sanh. Phiếu cũ vẫn dùng được. Đọc riêng từng nhánh WAV mẫu và tự xuất. Số tự hoàn thành đòi hỏi lưu quyết định và không cần trợ giúp ở cả bốn bước. Phiếu sau 48 giờ tách chưa có kết quả với không quay lại.

Trong báo cáo người duyệt, tỷ lệ từ chối đúng được tính trên phiếu nghe độc lập ghi thiếu dữ liệu đã đối chiếu. Tử số cần cả hai điều kiện, hệ thống báo chưa đủ bằng chứng và người duyệt đồng ý. Dấu gạch ngang nghĩa là chưa có mẫu số. Ghi nhận bất đồng theo từng kỹ năng. Không trộn ca tổng hợp vào số liệu thực địa.

## Giới hạn nghiệm thu

Chế độ `--full` kiểm tra mẫu ngắn ở Buổi học đầu tiên, Luyện tai và Cây kỹ năng phát được trực tiếp từ WAV nhúng. Kiểm thử báo lỗi nếu trình duyệt nhận phản hồi HTTP từ 400 trở lên cho WAV trong /media/. Chế độ `--weekly` kiểm tra báo cáo 60 câu bằng CSV tổng hợp có một nhãn nguồn cố tình sai. Không dùng kết quả này để ước lượng độ chính xác thực tế.

Chế độ `--zoom` dùng hồ sơ Edge tạm với zoom 200%, đối chiếu chiều rộng ảnh PNG với vùng CSS, kiểm tra Tab, Shift+Tab, Enter, Esc và focus sau hộp thoại, nhập mốc 290 giây, lưu và khôi phục. Nạp tệp và phát đoạn cuối dùng tự động hóa trình duyệt. Phép đo tín hiệu trong trình duyệt chưa xác nhận loa vật lý.

Chưa xác nhận GitHub Actions trên commit mới, các thao tác trên thiết bị FL Studio thật, độ chính xác trên bài được cấp quyền, kiểm tra trình đọc màn hình, hoặc hiệu quả sau 48 giờ. Kiểm tra kết quả và lỗi đã gặp tại [TASKS.md](../TASKS.md).
