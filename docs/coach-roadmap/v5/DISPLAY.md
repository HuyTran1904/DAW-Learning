# Điều tra màn hình chớp đen · ngày 23/12/2026, giờ máy UTC+7

Người dùng ghi nhận hết chớp sau khi dừng tác vụ. Không thử gây lại hiện tượng.

- Windows nhận RTX 5060, driver 32.0.15.9597 (NVIDIA 595.97), trạng thái OK. Hai màn hình vật lý và một màn hình ảo đang hoạt động. Không thay đổi chế độ hiển thị.
- Khoảng 14:23:51–14:26:23, lượt 8B chạy cùng Edge và kiểm thử Python. VRAM toàn máy đạt 7.630/8.151 MiB trong các mẫu đo. Xem MODELS.md. Tỉ lệ GPU trong Ollama biểu thị nơi đặt trọng số, không phải mức bận của GPU.
- Log Ollama cho thấy nạp lại 37/37 lớp, gần các mốc 14:25:54, 14:26:01 và 14:26:12, lần lượt với 2048, 3072 và 2048 token. Mốc theo dòng yêu cầu lân cận. Có 7 lần ghi nhận nạp này trong hai phút 14:25–14:26. Trước khi sửa, lesson_plan dùng 3072, coaching và phép đo riêng dùng 2048.
- 14:26:02 GPU 15%, 1.881 MiB, 57 °C. 14:26:35 còn model 8B trên GPU. Lượt đo vừa kết thúc, đã ngăn lượt sau và giải phóng model, dừng tiến trình cài PyTorch, pc52 và suite52. 14:26:37 ollama ps trống. 14:26:56 GPU 5%, 1.433 MiB, 52 °C. 14:29:59 GPU 7%, 1.454 MiB, 50 °C. Không biết nhiệt độ đỉnh lúc chớp.
- Đọc System, Application trong ba giờ gần sự cố. Không thấy Display 4101, nvlddmkm, WHEA hoặc báo cáo LiveKernelEvent liên quan. Từ 14:00 đến lúc kiểm tra, các kênh Kernel-WHEA, Kernel-PnP và UserPnp đã kiểm không ghi nhận lỗi. Edge 257 lúc 14:26:35 liên quan xác thực tiến trình lúc dừng. Chưa có bằng chứng Windows reset driver, hết bộ nhớ, lỗi màn hình vật lý hay nhiệt độ quá cao.
- Tải đồ họa đồng thời và việc nạp model lặp lại là giả thuyết có bằng chứng thời gian. Nhiều tác vụ dừng cùng lúc nên chưa tách được nguyên nhân. Không quy kết lỗi cho một thiết bị.

## Giới hạn trong lúc điều tra

Giữ model tắt. Chỉ kiểm thử nhẹ trên CPU và Playwright headless một worker với --disable-gpu. Không khởi chạy CUDA, benchmark GPU, train hoặc cửa sổ trình duyệt có giao diện. Không tự bật lại. Chưa xác minh thay đổi ngữ cảnh trên phần cứng. Môi trường .ml5 bị dừng giữa bước cài, không sử dụng. Môi trường app độc lập.

## Kiểm tra lại sau khi tạm dừng

14:41:04, driver 595.97, GPU 7%, VRAM 1.423/8.151 MiB, 55 °C. Ollama không nạp model. Không tìm thấy runner Ollama hoặc tác vụ đo và kiểm thử của đợt này trong danh sách tiến trình đã lọc. Từ 14:26:37 đến thời điểm kiểm tra, không có sự kiện hiển thị hoặc phần cứng liên quan trong System, Application, Kernel-WHEA/Errors và Kernel-PnP/Driver Watchdog. Việc hết chớp do người dùng xác nhận. Không thử tải lại để xác định nguyên nhân.

## Cập nhật sau khi chủ máy cho phép dùng lại

Hai phép thử riêng lúc 14:43–14:45 ngày 23/12, không chạy trình duyệt cùng lúc. smallGpu 0.5B đặt trên GPU, còn ít nhất 5.909 MiB, nhiệt độ tối đa 55 °C trong mẫu. guarded4 4B có 77 mẫu, còn ít nhất 2.903 MiB, tối đa 71 °C. Ollama ps trống sau mỗi lượt. Giữ bảo vệ cho benchmark bằng điều kiện opt-in theo tiến trình, từ chối nếu Ollama đã có model. Ngưỡng tự chọn để giảm tải là còn ít nhất 1.792 MiB và dưới 78 °C trong lúc đo. Mức trống trước khi bắt đầu lần lượt là 3.072, 5.120, 7.680 MiB cho ba kích cỡ. Bảo vệ chỉ áp dụng cho công cụ đo, chưa giới hạn GPU toàn máy. Không thử lại 8B. Không kết luận hết nguyên nhân chớp màn hình từ log.

## Kiểm tra cách ly pytest

Ngày 23/12 lúc 15:18:07–09, log Ollama ghi POST nội bộ tới show và chat. Ollama ps thấy Qwen 0.5B, không có 8B. Kiểm thử isolateRed57 chặn tại HTTPConnection.connect và tái hiện đường gọi từ test_d_minor_raises_only_c_and_keeps_the_same_resolution đến bộ phân loại cục bộ. Thời gian trùng nhau không xác nhận danh tính tiến trình hay nguyên nhân màn hình. CUDA_VISIBLE_DEVICES chỉ tác động tới tiến trình con, không kiểm soát dịch vụ Ollama có sẵn. Đã tách kiểm thử âm thanh khỏi model thật, giữ yêu cầu local để kiểm đường dự phòng. Pytest chặn kết nối HTTP mặc định tới Ollama nội bộ. Các lệnh đo model thật được chạy riêng bên ngoài pytest.

## Kiểm tra sau lượt 4B · 15:30:31

liveLesson57 chạy tách biệt và tự giải phóng model. Ollama ps trống, NVIDIA 595.97, VRAM dùng 1.867 MiB, 50 °C, tải GPU 7%. Từ 14:41:04 tới 15:30:31, truy vấn System và Application không thấy Display, nvlddmkm, WHEA-Logger hay LiveKernelEvent liên quan. Đây là quan sát nhật ký, không đủ để loại trừ lỗi hiển thị. Không nạp lại 8B, không thay thiết lập máy.
