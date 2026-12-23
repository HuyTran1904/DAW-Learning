
# Nghe trước và sau khi sửa · 0/12 bài

Mở PowerShell tại thư mục gốc. Đã tạo bộ phiếu trống trong `runs5/PC pilot 20261223-151859`. Thư mục này nằm ngoài Git. Tạo lô khác với đường dẫn mới nếu cần. Để bảo vệ thông tin học viên, chỉ người điều phối giữ thư mục phiếu.

```powershell
$folder = "runs5/PC pilot 20261223-151859"
.venv/Scripts/python -m tools.pilot39 $folder
.venv/Scripts/python -m tools.pilot39 $folder --tally
```

1. Tạo lô bằng `--prepare`. Chỉ điền rights.csv khi có đủ nguồn, đồng ý cho nghe và quyền sử dụng còn hiệu lực. Thu hồi bằng active=no. Giữ mã ẩn danh, ghi phiên bản, mục tiêu và trình độ. Không cho phép huấn luyện qua phiếu này.
2. Đặt WAV gốc trong file_a, WAV sửa trong file_b. Cùng điểm xuất, thời lượng, số kênh và tần số lấy mẫu. Dùng hai WAV khác nhau, tối đa 64 MiB mỗi bản. MIDI chỉ hỗ trợ đối chiếu nốt và thời gian. Phát từ FL Studio rồi xuất WAV cho phần nghe. Chọn mốc có thay đổi, cùng vùng 1–8 giây trong hai bản. Kiểm tra căn mốc bằng transient trước khi nghe.
3. Trước khi mở phiếu, người điều phối chỉ cho biết mục tiêu, đặt âm lượng nghe thấp. Ví dụ sau chỉ áp dụng sau khi có dữ liệu thật và quyền. Chạy riêng cho teacher, producer và learner, cùng mốc và độ dài, ở từng buổi riêng.

```powershell
.venv/Scripts/python -m tools.pilot39 $folder --blind PC-01 --role teacher --start 8 --seconds 4
```

4. Nghe cả 1 và 2 theo thứ tự giấu nhãn. Nhấn x nếu chọn 1, y nếu chọn 2, ? nếu chưa rõ, q để bỏ qua. Chỉ giảm mức, cân RMS cùng đoạn. RMS không bảo đảm bằng cảm nhận và không dùng cho nhiệm vụ so độ lớn. Công cụ kiểm quyền lại trước từng lần phát và ghi lựa chọn. Các đoạn xử lý nằm trong bộ nhớ. Thứ tự được đảo ngẫu nhiên cho từng người. Cần người điều phối bảo đảm độc lập, công cụ không xác minh danh tính.
5. Mỗi vai trò điền riêng phiếu CSV. Giáo viên và producer kiểm mốc, bằng chứng, tính khả thi, lỗi nghiêm trọng. Học viên ghi ba buổi, gồm kiểm tra chuyển kỹ năng sang bài khác sau một ngày. So kết quả bằng lệnh tổng hợp và --tally. Chỉ tổng hợp đủ ba lựa chọn cùng phiên bản. Sửa tệp hoặc quyền làm phiếu cũ không còn khớp. Ngừng duyệt khi thu hồi và xử lý bản sao theo thỏa thuận.
6. Không xác nhận tiến bộ qua một lựa chọn. Khi ý kiến trái nhau, lưu nhận xét, kiểm mốc và nghe lại độc lập ở vòng sau. Nếu có lỗi nghiêm trọng, dừng xét phát hành và so lại số đo với bản gốc. Chưa chạy nghe người thật hoặc loa Windows trong đợt kiểm thử tự động.
