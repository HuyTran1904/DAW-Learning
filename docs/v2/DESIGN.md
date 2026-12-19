# Phòng học 2.1

Không tìm thấy image(20261219-094759).webp trong phiên làm việc. Dùng sơ đồ sáu vùng và bảng màu trong tài liệu 2.1. Mở /practice để xem Waveform, AI Coach, EQ Analyzer, Drum Pad, Skill Mastery và Daily Quests. Desktop đặt cột hướng dẫn bên phải. Màn nhỏ đưa gợi ý lên ngay sau bài nghe. Màu trong night.css bổ sung style.css, daily.css bố trí lưới và nhóm điều khiển. Dùng Be Vietnam Pro cục bộ. Nút chính màu đào, hai sóng xanh và tím, vạch phát trung tính.

Nguồn A là dự án mở đầu bốn giây. B dùng peaking EQ trước cân RMS. Trong lượt mù chỉ hiện phổ A. X do server chọn một lần cho từng UUID. Mở lời giải sớm kết thúc dưới dạng tự học, không thêm lượt chấm. Các lượt EQ không cấp XP. AI Coach dùng hướng dẫn cục bộ. Thử với tệp riêng qua Studio. Mẫu gốc và tín hiệu dùng khi kiểm tra giữ nguyên khi chỉnh EQ sau lượt.

So sánh ảnh Edge tại .local-grading/before-practice-1366.png và after-practice-1366.png, tương tự với 390. Chưa đánh giá khả năng tập trung của người học.

# Phòng học 2.0

Dùng Be Vietnam Pro đóng gói cục bộ. Các biến CSS trong frontend/src/style.css kiểm soát khoảng cách, màu, góc, bóng và chuyển động. Nút đào dành cho hành động chính, tím cho bước hiện tại, bạc hà cho xác nhận. Trạng thái kèm chữ. Hình máy trống SVG tự vẽ. Thanh bên chuyển thành 5 mục dưới 700 px. Lưới cuộn riêng, nhãn bè cố định và tự đưa clap thứ hai vào vùng nhìn. Phím mũi tên dạng nút và 16 ô có tên truy cập.

P1 dùng Store trong bộ nhớ để kiểm tra thao tác, có nhãn và không ghi DB. P2 thay bằng HTTP và dùng lại component. Web Audio phát PCM tổng hợp cục bộ, chuyển bản theo vị trí đồng hồ, dừng lúc blur hoặc unmount. Chưa kiểm tra thiết bị MIDI.

Ảnh đối chứng trong .local-grading, chạy lại bằng browser_abx.py --capture before và npm run test:e2e trong frontend. So before-home-390.png với today-390.png, before-lesson-1366.png với clap-1366.png. Không đưa ảnh lớn vào Git.
