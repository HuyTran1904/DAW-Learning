# Diễn tập CPU và chuẩn bị cho buổi thuê sau này

## PC trước khi quyết định

Trên Windows dùng Python 3.11 trong .ml5/venv với tệp khóa v5. Bộ cài Linux dùng Python 3.11 slim theo digest, PyTorch 2.8.0 CPU và tệp khóa riêng. Không gắn thư mục dự án vào container. Chỉ gửi hai tệp cài đặt vào Docker Engine cục bộ. Không dùng máy từ xa. Không đưa dữ liệu ra ngoài.

```powershell
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$stage = Join-Path 'runs5' ('env-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage
Copy-Item docs/coach-roadmap/v6/Dockerfile.cpu,docs/coach-roadmap/v6/requirements-linux311.txt -Destination $stage
docker build -f "$stage/Dockerfile.cpu" -t dawlocal-fixture:cpu63 $stage
& $py -m tools.road40 6.3 windows probe tools.package63 rehearse
& $py -m tools.road40 6.3 linux probe tools.package63 linux
& $py -m tools.cost63 --cap 100000 --epochs 1
```

Mỗi lệnh diễn tập dựng gói mới trong runs5/portable63-*. Kiểm riêng gói bằng `& $py -m tools.package63 verify --bundle "runs5/<mã>/fixture bundle"`. Phiên bản mã, tệp khóa, kích thước, SHA-256 và danh sách cho phép phải khớp. Mọi mục đều có transfer=false. Không chấp nhận dữ liệu, phiếu, khóa, tệp phụ, trọng số hay đề thi. Bản sao làm việc dùng đường dẫn có khoảng trắng. Linux chạy với --network=none và không có thiết bị GPU. Trên Windows dùng các biến offline và thư mục cache riêng. Chạy liên tục 12 bước rồi đối chiếu với dừng ở 6 và nạp tiếp bằng tiến trình mới. Mốc 6 mô phỏng hết giờ, không đo sự cố nhà cung cấp. Chỉ sao lại trạng thái, adapter và metadata cần cho lần nạp trên PC. Kiểm lại SHA-256 và đầu ra trước và sau rollback.

## Dự toán

Tạo bản sao prices.json trong runs5. Nhập báo giá riêng cho mỗi card, nguồn và ngày ISO, USD/giờ, tỷ giá VND/USD, dung lượng GiB và tốc độ token/giây kèm nguồn hoặc ghi rõ giả định. setup, download, evaluation, save và upload tính theo phút. storage_vnd, payment_vnd và transfer_vnd là phí tổng từng khoản. Dùng --prices với đường dẫn bản sao và --tokens là số token train thực sau lọc của một epoch. Phí ước tính bằng 1,2 lần tổng giờ nhân đơn giá quy đổi cộng các phí, dự phòng áp dụng cả phí. Xem short_vnd nếu vượt trần, pilot_tokens là sức chứa tối đa theo giả định và chi phí cố định. Không suy từ 5060 sang 3090 hoặc 4090. Giữ trống khi chưa có số liệu kiểm chứng.

## Khi nào mới tính đến phiên thuê

1. Cần ủy quyền riêng về nhà cung cấp, nơi xử lý và trần chi. Kiểm hợp đồng quyền chuyển, ngày hết hạn và danh sách thu hồi cho từng phần. Không chuyển bộ kiểm kín hoặc bài cá nhân. Gói fixture hiện tại chỉ ở PC.
2. So khớp môi trường đích và revision. Hai preset linux3090 và linux4090 chỉ lập kế hoạch 24 GB, NF4, 1.024 token, microbatch 1, tích lũy 8. Chưa có kết quả trên GPU đó. Kiểm VRAM thực trống, CUDA, phiên bản thư viện, checksum và phép nạp trước khi dùng dữ liệu được phép.
3. Nếu được phép riêng, đo thử ngắn trên cấu hình thật. Ghi token mỗi giây, peak VRAM, giây mỗi checkpoint và thời gian truyền. Tính lại ở trần đã được duyệt. Dừng ngay nếu không đủ cho lưu và tải về kèm dự phòng, gặp lỗi, mất quyền hoặc có nguy cơ quá trần. Không hứa chạy hết 50.000 trong một phiên.
4. Dừng ở checkpoint hợp lệ, kiểm checksum adapter, optimizer và manifest sau khi tải về. Nạp trên PC với đúng base, xác minh đầu ra và rollback. Giải phóng máy, kiểm đĩa, snapshot còn tính phí, hóa đơn và thu hồi khóa tạm. Chưa được thực hiện bất kỳ bước phát sinh chi phí nào trong đợt này.

## Kết quả cục bộ

Docker Desktop Linux Engine 29.2.1. Cài sạch kiểm pip check. Ảnh cục bộ dawlocal-fixture:cpu63 có digest sha256:488b1cabf9f0b9d89eec10d85735198d2d1a61bb031620981151c676c9bfaeb1. Xem runs5/installFix63.log. Container thử đã tự xóa, giữ Docker hoạt động vì còn container khác.

Đã chạy win63 và linuxFix63. Bản đầu linux63 dừng đúng khi checksum base không khớp. Bản mới tạo trọng số fixture bằng số nguyên chia 1.024 để tránh khác biệt phép sinh số chuẩn giữa hệ điều hành. Hai base cùng SHA-256 c8fbf803fccafac852ea4398c8f1ba7ee384ee9d4066cb722d12bf03f6e22391. Adapter train riêng trên từng hệ điều hành có thể khác nhau. Yêu cầu SHA-256 adapter nguyên vẹn khi sao chép, loss có dung sai tuyệt đối 0,000001 giữa hai hệ điều hành. So cùng hệ điều hành và rollback yêu cầu khớp chính xác. Gói runs5/portable63-1idyvpwp đã nạp lại ở runs5/rehearsals/return63-epukq4go. Chỉ tiny, chưa thử GPU 24 GB.
