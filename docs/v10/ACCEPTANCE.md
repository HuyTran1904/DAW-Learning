# Nghiệm thu DAW Learning 10.0 trên Windows

**Bản kiểm thử nội bộ. Chưa đủ điều kiện phát hành.** Học và dựng âm trên PC ngoại tuyến. Không bật suy luận, không yêu cầu tài khoản hoặc GPU. Bản cài mang tên tương thích DAW-Learning-2-preview-win64. Chạy install.cmd rồi start-v2.cmd. Đọc [hướng dẫn dữ liệu](MIGRATION.md) trước khi chuyển thư viện.

Đã kiểm hai SQLite, lịch sử học, 350 ID, quy trình mở sổ, thao tác bằng phím, khôi phục khi lỗi và đo tín hiệu. Cần phân biệt tự kiểm tại nhà, chấm tự động và xác nhận của người dạy. Các tệp âm thanh của học viên nằm ngoài bản sao.

## Còn cần xác minh

- Người nghe so cùng mức nhỏ, cùng thiết bị ở **Studio → Phòng nghe nhạc cụ**. Kiểm từng pad và hơi ngân ở cả tai nghe lẫn loa. Tải phiếu theo [quy trình nghe](SOUND_LIBRARY.md). Không dùng điểm máy đo để kết luận tiếng mới tự nhiên hơn.
- Dùng giọng thu đã được cho phép, hai lượt độc lập nếu bài yêu cầu. Chưa kèm thư viện giọng người. Kiểm cách xử lý âm đầu và đuôi, đối chiếu bản gốc. Chưa có phiếu giọng thật.
- Thử từng sơ đồ trong bản FL Studio mục tiêu. Đặt các bè từ cùng đầu ô, nghe khi đổi A/B, so mono và nạp MIDI. Hai WAV xuất từ FL được dùng riêng cho hồi quy, không chứng minh mọi thao tác thực tế.
- Người dạy và học viên mới thử đường từ dự án trống đến tệp bàn giao, ghi các bước cần trợ giúp và kiểm lại sau 48 giờ, 7 ngày. Không xác nhận toàn bộ 350 bài chỉ từ kiểm giao diện.
- Thử cài mới trên máy Windows sạch, thiết bị âm thanh thực, mất kết nối thiết bị và đổi thiết bị, tải kéo dài. Cần chạy CI từ commit được duyệt trước khi công bố. Chưa ký hoặc phát hành.

Báo cáo kỹ thuật và ảnh trong docs/v10 của kho nguồn. Gói cài chỉ kèm các hướng dẫn cần thiết.

## Kết quả đã thu trên bản thử

- Đã kiểm bằng hai lượt đo lặp lại 193 cấu hình và 608 tín hiệu giáo trình. Bảng kết quả khớp từng byte trên máy thử. Đỉnh nội suy chỉ dùng sàng lọc, chưa có xác nhận true peak chuẩn phát hành.
- Gói thử cài mới trong thư mục riêng trên máy phát triển, đạt 72 kiểm thử Python cho lớp học, lịch sử, backup, bộ cài và truy vấn. Cảnh báo AnyIO của Starlette. Windows tại đây thiếu Tcl/Tk, dùng tiện ích dòng lệnh khi cần khôi phục Streamlit cũ.
- Edge trên chính gói thử xác nhận 350 ID ở 960×1080, trong đó 68 đường dẫn trực tiếp đến công cụ, 212 bài đối chiếu tệp riêng cùng lối vào phòng nghe, 70 bài không hiện bước nghe. Không chuyển trạng thái trên thành xác nhận về chất lượng bài học.
- Báo cáo cuối và nhật ký kiểm tra từng lượt nằm trong kho nguồn. Tệp cài có thể chứa bản hướng dẫn được chụp trước khi chạy kiểm cuối.

## Mốc kiểm trước khi bổ sung máy nghe theo đoạn · 25/12/2026

Đã chạy các nhóm phần mềm được mô tả trong [báo cáo](TEST_RESULTS.md), đối chiếu 922 tên ca PC qua các lượt đạt và ghi phạm vi từng lượt. Bản dựng cuối đạt 144 Vitest, lint, kiểu và build. Bản cài cuối đạt 72 Python và 12 Edge có trọng tâm. Bộ Python toàn mã nguồn đạt 3.641. Xem [ảnh](screenshots/README.md), [giáo trình](CURRICULUM_AUDIT.md), [hiệu năng](PERFORMANCE.md) và [mã kiểm](CHECKS.json). Chưa ký duyệt để phát hành. Ngoài các việc cần người kiểm ở trên, ở mốc này 212 bài nghe dùng cách đối chiếu chung, chưa kiểm mọi tổ hợp phát động hoặc chất lượng từng bản phối. Đổi tốc độ phát còn đổi cao độ. Phòng nghe sử dụng nhạc cụ mô phỏng. Chưa có xác nhận mọi âm thanh cũ đều đã được nghe và đánh giá riêng.

## Bổ sung ngày 26/12/2026

Đã kiểm 350 mã bằng Edge trong lượt pcEar10. 78 bài có ví dụ A/B/X cùng lưới nốt, 134 bài so bản của người học theo mốc, 68 bài mở công cụ chuyên biệt và 70 bài ẩn bước nghe. Xem [hướng dẫn nghe](SOUND_LIBRARY.md). Đã đọc độc lập 156 WAV và 156 MIDI do trình xuất tạo. Chưa có biên bản nghe trực tiếp, thẩm định sư phạm hay kiểm toàn bộ bản xuất trong FL Studio. Bản này vẫn là bản thử nội bộ.

Trong kho nguồn, xem [báo cáo lượt cài lại](TEST_RESULTS.md). Gói v10-listening đạt 72 ca Python, winEar10 đạt 17 ca Edge gồm 212 bài phát bằng WAV riêng và 78 cặp ví dụ. deskLong10 đạt bảy ca, trong đó có kiểm triệt pha và ngắt phát liên tục. Kết quả chỉ bao gồm các điều kiện đã nêu.
