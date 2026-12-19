# Phòng học 2.1

Đã đối chiếu ảnh gốc 1344 × 756 gửi trong hội thoại. Giữ khung studio, thanh chương, thanh trái, thứ tự nghe và trả lời, hai bảng dưới, robot và cột tiến độ. Dùng màu dịu theo tài liệu 2.1. Vị trí bảng xếp hạng hiển thị thời gian học cá nhân trong tuần. Mở /practice để xem Waveform, AI Coach, EQ Analyzer, Drum Pad, Skill Mastery và Daily Quests. Desktop đặt cột hướng dẫn bên phải. Màn nhỏ đưa gợi ý lên ngay sau bài nghe. Màu trong night.css bổ sung style.css, daily.css bố trí lưới và nhóm điều khiển. console.css căn bố cục theo ảnh. Các tốc độ 0,75×, 1× và 1,25× dùng chung cho A/B/X, thay đổi cao độ theo tốc độ phát của Web Audio. Dùng Be Vietnam Pro cục bộ. Nút chính màu đào, hai sóng xanh và tím, vạch phát trung tính.

Nguồn A là dự án mở đầu bốn giây. B dùng peaking EQ trước cân RMS. Trong lượt mù chỉ hiện phổ A. X do server chọn một lần cho từng UUID. Mở lời giải sớm kết thúc dưới dạng tự học, không thêm lượt chấm. Các lượt EQ không cấp XP. AI Coach dùng hướng dẫn cục bộ. Thử với tệp riêng qua Studio. Mẫu gốc và tín hiệu dùng khi kiểm tra giữ nguyên khi chỉnh EQ sau lượt.

So sánh ảnh Edge tại .local-grading/before-practice-1366.png và daily-1366.png, tương tự với 390. Chưa đánh giá khả năng tập trung của người học.

# Phòng học 2.0

Dùng Be Vietnam Pro đóng gói cục bộ. Các biến CSS trong frontend/src/style.css kiểm soát khoảng cách, màu, góc, bóng và chuyển động. Nút đào dành cho hành động chính, tím cho bước hiện tại, bạc hà cho xác nhận. Trạng thái kèm chữ. Hình máy trống SVG tự vẽ. Thanh bên chuyển thành 5 mục dưới 700 px. Lưới cuộn riêng, nhãn bè cố định và tự đưa clap thứ hai vào vùng nhìn. Phím mũi tên dạng nút và 16 ô có tên truy cập.

P1 dùng Store trong bộ nhớ để kiểm tra thao tác, có nhãn và không ghi DB. P2 thay bằng HTTP và dùng lại component. Web Audio phát PCM tổng hợp cục bộ, chuyển bản theo vị trí đồng hồ, dừng lúc blur hoặc unmount. Chưa kiểm tra thiết bị MIDI.

Ảnh đối chứng trong .local-grading, chạy lại bằng browser_abx.py --capture before và npm run test:e2e trong frontend. So before-home-390.png với today-390.png, before-lesson-1366.png với clap-1366.png. Không đưa ảnh lớn vào Git.

## Ánh sáng và độ sâu trên năm tab · 19/12/2026

Khung studio từ 1280 px dùng chung cho mọi trang có thanh điều hướng. Trên màn nhỏ vẫn ưu tiên nội dung, thu gọn nhãn ở thanh trên và đưa hình đàn xuống dưới thao tác nghe. Nền xanh đêm, viền mảnh và màu chữ dùng biến trong glow.css. Tập trung ánh sáng ở logo, tab đang chọn, hình đàn, tiêu đề, pad và vị trí phát. Không tự chạy hoạt ảnh khi đang nghỉ. Tôn trọng reduced motion và dùng thanh tua gốc khi trình duyệt ép màu.

Cover và StudioRibbon là SVG trang trí nội bộ, ẩn khỏi trình đọc màn hình. Dạng sóng A/B và phổ ở Luyện tập vẫn lấy từ tín hiệu. Vị trí sáng trên thanh tua tính theo thời gian của bài ABX 4 giây. Phần trăm bài đủ bước tách biệt với minh chứng kỹ năng. Chỉ tô nút nguồn đang phát theo aria-pressed.

Kiểm tra độ tương phản bằng độ chói tương đối sRGB trên các cặp màu đặc. Chữ #f3f6ff trên #202d40 đạt 12,87:1, chữ nút #1b1422 trên #ffac82 đạt 9,81:1 và chữ gợi ý tìm kiếm #a8b6cd trên #242f40 đạt 6,58:1. Các phép tính này chưa kiểm tra mọi điểm trên nền chuyển sắc.
