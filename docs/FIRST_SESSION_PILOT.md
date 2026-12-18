# Nghiệm thu buổi học đầu tiên

Trạng thái chờ người tham gia. Mỗi lượt dùng một thư mục ứng dụng riêng trên máy người học. Ghi mã phiên, kinh nghiệm DAW tự khai, thiết bị và lựa chọn dùng WAV mẫu hay tự xuất. Chỉ dùng bản nhạc mà người tham gia được phép dùng. Người quan sát ghi mốc thời gian và số lần trợ giúp.

| Mốc | Thao tác quan sát | Ghi nhận |
|---|---|---|
| Bắt đầu | Từ trang mặc định tìm buổi học, nhập mục tiêu và lưu | Phút bắt đầu, bước đầu tiên cần gợi ý |
| Tiếp tục | Đánh dấu bước đã thử, lưu, đóng và mở lại | Bước và ghi chú thực tế sau khi mở |
| Sản phẩm | Tự tạo pattern, xuất A/B hoặc dùng cặp mẫu | Phân biệt tự xuất và dùng mẫu, phút đến lúc nghe được |
| So sánh | Chọn cùng đoạn, cân mức, mô tả thay đổi rồi lưu nhận xét | Mốc nghe, thay đổi được mô tả, trợ giúp cần dùng |
| Sau 48 giờ | Trên dự án khác, tự tìm Mixer, đổi mức một track và xuất lại | Số bước làm độc lập, lỗi, thời gian, ngày đánh giá |

Tổng hợp riêng theo hai nhánh thực hành. Với mỗi nhánh ghi số người bắt đầu, số người hoàn thành so sánh và lưu nhận xét, trung vị thời gian hoàn thành, số lần mắc ở từng bước và số người quay lại sau 48 giờ. Ghi lý do dừng và giữ lượt dừng trong mẫu số. Checklist tự khai và lần thử trên WAV mẫu chỉ thể hiện hoạt động đã quan sát.

Để nghiệm thu nhận xét của gia sư, dùng quy trình **Duyệt nhận xét** trong [hướng dẫn chấm bài](GRADING.md). Người duyệt nghe trước khi mở gợi ý. Ghi mốc thời gian nghe được, căn cứ, giới hạn và kết quả khi lặp lại thao tác FL Studio trên phiên bản B. Báo riêng ca thật có quyền và ca tổng hợp.

## Tổng hợp trong ứng dụng

Mở **Dữ liệu và quyền riêng tư → Nghiệm thu buổi đầu dành cho người quan sát**. Tải hai mẫu, ghi CSV UTF-8 phân cách bằng dấu phẩy, tối đa 1 MiB mỗi tệp. Mỗi mã phiên xuất hiện một lần trong từng tệp. Giữ dữ liệu gốc tại máy. Ứng dụng chỉ tổng hợp trong phiên.

| Cột | Cách ghi |
|---|---|
| ma | Mã phiên ẩn danh duy nhất |
| nhanh | mau cho WAV có sẵn hoặc tu_xuat cho người tự xuất |
| hoan_thanh | 1 khi hoàn thành so sánh và lưu nhận xét, 0 khi dừng |
| phut | Số phút dương kể từ bắt đầu, kể cả lượt dừng, dùng dấu chấm thập phân |
| bat_dau, tiep_tuc, san_pham, so_sanh | Số lần cần trợ giúp tại bốn mốc, điền 0 khi không phát sinh |
| sau_48h | Trống khi chưa có kết quả, 0 khi không quay lại, 1 khi quay lại |
| tu_lam | Chỉ điền khi quay lại. Đếm từ 0 đến 3 thao tác độc lập gồm tìm Mixer, đổi mức, xuất lại |
| ly_do_dung | Bắt buộc với lượt dừng. Tránh ghi thông tin định danh |

## Theo dõi sau 48 giờ

Cập nhật hai cột sau_48h và tu_lam trong phiếu gốc nếu chỉ có tổng số bước. Để biết người học tự làm được thao tác nào, tải **Phiếu theo dõi 48 giờ** và ghi từng thao tác trên dự án khác.

| Tình huống | ma | sau_48h | tim_mixer | doi_muc | xuat_lai |
|---|---|---|---|---|---|
| Cần giúp tìm Mixer, tự đổi mức và xuất lại | S01 | 1 | 0 | 1 | 1 |
| Đã liên hệ, không quay lại | S02 | 0 | | | |

Nếu chưa có kết quả, bỏ qua mã đó trong tệp thứ hai. Giữ mã trùng với phiếu gốc, không dùng tên hoặc địa chỉ liên hệ. Mã được so sau khi bỏ khoảng trắng hai đầu và bỏ phân biệt chữ hoa, chữ thường. Khi cả hai tệp đã có kết quả, trạng thái quay lại và tổng số bước phải khớp. Nếu thấy lỗi, đối chiếu dòng được báo với phiếu gốc, sửa tệp rồi tải lại. Khi thay phiếu gốc, chọn lại phiếu 48 giờ tương ứng.

## Đọc báo cáo

- Tỷ lệ hoàn thành tính trên mọi phiên đã bắt đầu, kể cả phiên dừng. Trung vị thời gian chỉ dùng phiên hoàn thành.
- Đối chiếu số phiên cần giúp với tổng lượt giúp. Một người có thể cần giúp nhiều lần. Số 0 ở bước cuối có thể do người học đã dừng trước đó.
- Tỷ lệ quay lại tính trên các phiên đã có kết quả liên hệ. Mỗi thao tác chỉ tính người quay lại có đủ phiếu chi tiết. Ô trống biểu thị thiếu dữ liệu.
- **Tải báo cáo buổi đầu JSON** xuất ba bảng tổng hợp theo nhánh. Mã phiên và lý do dừng không có trong tệp. Kiểm tra quy mô từng nhóm trước khi chia sẻ vì nhóm rất nhỏ vẫn có thể giúp nhận ra người tham gia.

Kiểm tra lại một phiên theo phiếu gốc và quan sát lại trên dự án khác. Sự khác biệt giữa hai nhánh có thể do thiết bị, kinh nghiệm hoặc mức hỗ trợ. Các số liệu này chưa xác nhận thành thạo hay tác động của phương pháp học.
