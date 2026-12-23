# Trạng thái kho 6.9 · BLOCKED

Xem [số đo và 17 chủ đề](DATA-STATUS.json). Snapshot v4 sau nhập và khôi phục khớp 4edfd16141fdaedf8808e019d9fff75c980c36faa979de8e9cc2ec03f881cb93. Có 1.408 metadata nguồn và 636 hàng vật lý của ứng viên. Ngoài phạm vi 120, chờ riêng tư 14, thiếu nguồn 2. Còn 500 chờ. Cùng 500 thiếu quyền, xác nhận chủ sở hữu và người dạy, cùng một tác giả và nhóm. Chưa xác định thể loại 318. Không đủ cơ sở gán nhãn tệp, ngôn ngữ hay trường hợp thiếu căn cứ. Phân bố chéo task, trình độ, thể loại và xuất xứ ở coverage69/data-status.json cục bộ.

| Task | Chờ | Thiếu train | Thiếu dev | Thiếu test |
|---|---:|---:|---:|---:|
| Intent |24|10000|1250|1250|
| Teaching |424|30000|3750|3750|
| Review |52|10000|1250|1250|

Thiếu tối thiểu hai nhóm độc lập bổ sung mỗi task ngay cả khi nhóm hiện tại được duyệt. Đủ quyền và duyệt 0. Train/dev/test 0, chưa có snapshot hoặc bằng chứng token 4B. Mốc 100 đầu tiên chưa đạt. Chưa có thời gian thẩm định hay xác suất đạt thực tế để dự báo nguồn lực. Giữ riêng test, không chạy freeze, huấn luyện hoặc chuyển dữ liệu.

## Thử tải độc lập load69

| Hàng | Tổng giây | Giây nhập gồm ngắt | Hàng tiếp tục | Giây tiếp tục | RSS đỉnh byte | Đĩa byte | Thu hồi ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
|1000|0,374|0,083|0|0,018|52596736|8600377|3,334|
|10000|1,971|0,356|8000|0,265|66904064|83240859|2,864|
|50000|8,794|1,633|48000|1,540|104931328|415972243|3,604|
|62500|10,866|1,908|60500|1,814|113270784|520064505|3,124|

Tốc độ phần tiếp tục 0, 30.240, 31.170 và 33.353 hàng/giây. Lượt ngắt trước sau cùng tính đủ cả hai phần. Kiểm nhập lại hai lần ghi 0, SQLite đầy qua giới hạn trang, shard bị sửa, backup rồi restore trùng digest với lượt liền. Thử theo checkpoint phần đã commit. Đây là chi phí kho kỹ thuật, chưa đo thời gian thẩm định.
