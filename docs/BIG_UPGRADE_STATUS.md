# BIG UPGRADE · Windows 1.0.0rc1 · 18/12/2026

Bản ứng viên cho Windows x64 với Python 3.11. Đã có luồng thực hành từ dự án mẫu đến nhận xét, sửa bài và ôn lại. Chưa có đủ bằng chứng để công bố bản ổn định hoặc xác nhận hiệu quả học tập. Xem [yêu cầu gốc](BIG_UPGRADE.md), [nhật ký kiểm thử](../TASKS.md) và [hướng dẫn sử dụng](../README.md).

## Bắt đầu và cập nhật

1. Nếu đã dùng bản trước, tải bản sao SQLite trong **Dữ liệu và quyền riêng tư** ra ngoài thư mục ứng dụng. Giữ riêng WAV, MIDI và dự án FL Studio. Dừng máy chủ bằng Ctrl+C.
2. Đặt ZIP và tệp .zip.sha256 cạnh nhau. Trong PowerShell, chạy `Get-FileHash .\DAW-Learning-1.0.0rc1-win64.zip`. Đối chiếu với chuỗi đầu tệp .sha256 trước khi giải nén. Dừng nếu khác nhau. Mã băm giúp phát hiện lỗi sao chép, chưa xác thực danh tính nhà phát hành.
3. Giải nén vào thư mục mới có quyền ghi. Cần Python 3.11 x64 kèm pip và venv. Chạy **install.cmd**. Gói có 48 wheel, cài với --no-index và kiểm tra SHA-256. Khi có lỗi băm, giải nén lại từ bản đã kiểm tra. Tránh trộn môi trường .venv cũ. Trình cài không kèm Python, FL Studio, Ollama hay trọng số mô hình.
4. Để chuyển dữ liệu sang thư mục mới, chạy **restore.cmd** trước khi mở ứng dụng. Khi thiếu Tcl/Tk, dùng `.\restore.cmd --console`, kiểm tra số bản ghi rồi nhập RESTORE. Để quay lại, dừng ứng dụng và mở thư mục cũ hoặc phục hồi bản before-restore-*.sqlite3.
5. Chạy **start.cmd**, mở http://127.0.0.1:8501 và vào **Buổi học đầu tiên**. Tải WAV A và B hoặc ZIP dự án mẫu. Nghe cùng đoạn ở mức tương đương, ghi bản đã chọn và lý do. Mở lại để kiểm tra ghi chú. Dùng **start-exports.cmd** hoặc `.\start-exports.cmd --console` để chọn thư mục xuất riêng khi làm việc với DAW.

## Audit và thay đổi theo phase

Mốc 16/12 trong TASKS có 84 kiểm thử, 26 kỹ năng và 22 mục nguồn. Con số kiểm thử đo phạm vi hồi quy của dự án, không đo khả năng làm nhạc. Các mô-đun chính dưới đây nằm trong coach trừ khi ghi đường dẫn khác.

| Phase | Triển khai và cách kiểm tra | Phạm vi cần xác nhận thêm |
| --- | --- | --- |
| 0 · Kiến trúc | app.py điều hướng Streamlit. audio.py, musical_analysis.py và các bộ lập lịch chạy độc lập với UI. Đối chiếu [kiến trúc](ARCHITECTURE.md) và chạy pytest. | Nhiều mô-đun tự tạo bảng khi cần. Phải kiểm tra phục hồi mỗi khi thay đổi schema. |
| 1 · Khởi đầu | first_session.py, first_session_ui.py, starter_project.py. Hồ sơ, gợi ý có thể từ chối, 10 bước, WAV/MIDI, lưu và tiếp tục. Nhập “học hợp âm ba” rồi kiểm tra bài tiên quyết về phách. | Từ khóa có thể hiểu sai ý. ZIP gồm tài nguyên dựng dự án, không có FLP tạo sẵn. Cần quan sát người mới dùng FL Studio. |
| 2 · Học viện | curriculum.py, lesson_audio.py, lesson_checks.py, lesson_resources.py và các bảng TSV. 65 bài thuộc 8 lĩnh vực, 1.615 phút dự kiến, 46 mẫu minh họa riêng biệt. Kiểm tra mục tiêu, bài thực hành, nguồn và câu hỏi qua coach.check_install và pytest. | Thời lượng dự kiến và mức dễ hiểu cần đo với người học. |
| 3 · Luyện tai | ear_training.py, ear_mixing.py, imitation.py, abx_history.py. 39 chủ đề trắc nghiệm và hai dạng bắt chước. Phát A/B, trả lời, nghe lại rồi thử trên âm sắc khác. | Âm tổng hợp có thể dễ phân biệt hơn bản phối. |
| 4 · Thích ứng | learning_path.py, daily_practice.py, weekly_goals.py, review_calendar.py, reassessment.py. Chọn đích, ghi phút, đối chiếu phần còn thiếu và ngày ôn. | Checklist, thời gian hay một bài đúng chưa chứng minh thành thạo. Cần theo dõi trên nhiều dự án. |
| 5 · Gia sư | tutor.py, mentor.py, grading_library.py, retrieval_eval.py. Tra 30 mục tài liệu cục bộ, có phương án dùng luật khi thiếu mô hình. Kiểm tra nguồn và câu hỏi ngoài phạm vi. | Cần câu hỏi có nhãn độc lập. Qwen nhỏ vẫn trả lời sai nếu dùng trực tiếp. |
| 6 · Phân tích | audio.py, musical_analysis.py, stems.py, grading.py, grading_reviews.py, genre_checks.py. Kiểm tra thời điểm, cao độ, hòa âm, mức, stereo, reference và stem. Mười rubric gồm giai điệu, bè, nhịp và groove, cấu trúc, low-end, chọn âm, thiết kế âm, vocal, mix và master. | Stem do người dùng cung cấp. Tín hiệu chồng lấn có thể làm sai ước lượng. Nghe lại đúng mốc, đổi một biến và so A/B. Cần producer duyệt từng thể loại. |
| 7 · Studio | studio_ui.py, studio_search.py, ab_player.py, exports.py, midi_reference.py, portfolio.py. Kiểm tra tìm kiếm, vòng lặp, MIDI, xuất mới, ghi chú và báo cáo trên Edge. Bỏ tải phông Google, dùng phông sẵn có. | Đã thử bàn phím và khung 390 px ở các luồng chọn lọc. Chưa kiểm toàn bộ bằng trình đọc màn hình hoặc thiết bị MIDI thật. |
| 8 · Vận hành | check_install.py, restore.py, restore_library.py, launch_exports.py, release_windows.py, install.cmd, tests/browser_abx.py và quy trình Windows CI. Cài ZIP sạch, thử phục hồi và so số bản ghi. | Kiểm tra tại máy Windows hiện có. Chưa có kết quả CI từ xa hay máy thứ hai. |

## Lưu trữ và quyền riêng tư

SQLite practice.sqlite3 lưu chỉ số phiên bản, ghi chú, nhận xét A/B, hồ sơ buổi đầu, tiến độ, quiz, lượt luyện tai, ABX, mục tiêu tuần, phút học, ca chấm và phiếu duyệt. Những phần mở rộng này được tạo khi sử dụng tính năng. Bản RC dùng lại trường target trong first_session. Trình cài không mở thư viện người học. Phục hồi kiểm tra tính toàn vẹn, bảng phiên bản, liên kết và các bản ghi được hỗ trợ trước khi thay dữ liệu. Chỉ dùng bản sao tin cậy.

Máy chủ mặc định chỉ nghe loopback, tắt thống kê Streamlit. Giữ audio trên máy. Tệp xuất, bản sao, tên dự án và ghi chú có thể chứa thông tin riêng. Bộ đóng gói lấy mã, tài nguyên, tài liệu và fixture từ các đường dẫn trong release_windows.py. Kiểm tra các tệp nguồn trước khi chia sẻ. Không kèm thư viện thực hành, bản xuất cá nhân hay thư mục .local-grading. Liên kết tham khảo bên ngoài chỉ cần mạng khi người dùng mở.

## Kết quả đo trên Windows

- 742 kiểm thử mã nguồn đạt trong 65,14 giây, một cảnh báo Altair từ Streamlit. Bản thử trong đường dẫn chứa khoảng trắng đạt 740 kiểm thử trong 69,37 giây trước khi thêm hai ca kiểm tra mã thoát của lệnh Windows. Đã sửa mã thoát để phân biệt đường dẫn sai và thao tác hủy. Python trong sandbox báo thiếu Tcl/Tk, kiểm tra ngoài sandbox nhận được Tcl/Tk.
- Edge chạy Studio với thư viện tạm, WAV/MIDI tổng hợp, thư mục xuất tạm, Ollama và khôi phục. Các kịch bản riêng kiểm tra ABX và chỉ tiêu tuần. Xem [cách chạy lại](TESTING.md).
- Tra cứu đạt top 1 ở 24/24 câu có nguồn và trả rỗng 4/4 câu ngoài phạm vi trong bộ tự soạn. Qwen2.5:0.5b trên CPU đạt 3/7 khi dùng trực tiếp, 7/7 sau bước kiểm tra bằng chứng trên bộ câu hỏi thử. Không ngoại suy sang câu hỏi mới.
- So với FFmpeg 7.1 trên PCM tổng hợp, peak −6,02060 so với −6,020335 dBFS, loudness mono −9,0656 so với −9,0 LUFS. Peak nội suy 4× trên hai mẫu master đạt +0,9994 và −1,9230 so với +1,0 và −1,9 dBFS. Chưa đủ để chứng nhận đồng hồ đo.
- Trung vị 5 lần với audio 120 giây cho phân tích, cao độ và tìm onset lần lượt là 381,97 / 578,14 / 36,25 ms. Ba truy vấn trên 11.000 dòng mất 26,47–36,36 ms. Với bản 90 giây, lưu chỉ số, so sánh và ước lượng độ trễ lần lượt mất 1.003,65 / 405,50 / 52,95 ms. Kết quả phụ thuộc máy và chưa bao gồm thời gian thao tác trình duyệt.

## Tái lập cho lập trình viên

Từ mã nguồn đã chạy install.cmd, dùng PowerShell. Lệnh tải wheel cần mạng. Các lệnh đo không cần audio cá nhân. Chỉ chạy live_questions khi đã có Ollama và mô hình.

~~~powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pytest -q
& $py -m coach.check_install
& $py -m tests.benchmark_audio
& $py -m tests.benchmark_search
& $py -m tests.benchmark_versions
& $py -m tests.live_questions
& $py tests/browser_abx.py
& $py tests/browser_abx.py --weekly
& $py tests/browser_abx.py --full --ollama
& $py -m pip download --only-binary=:all: -r requirements-win311.lock -d .local-grading/rc-wheels
& $py release_windows.py
~~~

Chạy `python -m tests.compare_ffmpeg` kèm đường dẫn FFmpeg để đối chiếu đồng hồ. CI dự kiến chạy ba kịch bản Edge không phụ thuộc Ollama, dựng ZIP, so SHA-256 và cài vào thư mục mới.

## Việc còn lại trước bản ổn định

1. Chạy [pilot buổi đầu](FIRST_SESSION_PILOT.md) với người mới. Đo thời gian, hoàn thành, thao tác cần giúp và khả năng tự làm sau 48 giờ. Kiểm tra đường âm thanh, MIDI và export trong FL Studio trên máy thật.
2. Thu các phiên bản A/B được phép dùng. Theo [quy trình duyệt](GRADING.md), đối chiếu mốc nghe và tính hữu ích của hướng dẫn với các producer độc lập. Đo lại trên dự án khác và theo thể loại.
3. Thu câu hỏi độc lập kèm nhãn nguồn, kiểm tra truy vấn ngoài phạm vi và đối chiếu lỗi trước khi mở rộng mô hình. Thử cài trên máy Windows khác và chạy lại hồi quy sau khi sửa các lỗi thực địa.

Lúc kiểm tra, thư viện cục bộ có 0 phiên bản, 0 ca chấm và 0 phiếu duyệt. Chưa có căn cứ tính tỷ lệ thành công ngoài thực tế. Các phiếu tổng hợp chỉ dùng để kiểm tra công cụ.
