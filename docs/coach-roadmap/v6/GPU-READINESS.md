# Trạng thái chuẩn bị trước khi thuê

Chi phí thật 0 đồng. SPEND_AUTHORIZED luôn false. Lệnh dưới đây tạo thư mục riêng trong .local-grading/road40/6.4. Đọc readiness.json và readiness.md. Mã 0 khi tạo báo cáo chỉ xác nhận đã ghi được tệp. Khi thêm --check, mã con 2 trong steps.jsonl là còn điều kiện chưa đạt. Runner báo lỗi nhóm cho bất kỳ mã con khác 0 nào.

```powershell
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$env:PC_WORKERS = '1'
$env:PYTHONHASHSEED = '0'
$env:DAW_RETRIEVAL = 'fts'
& $py -m tools.road40 6.4 state probe tools.readiness64 --base 4b --card 4090
& $py -m tools.road40 6.4 gate probe tools.readiness64 --base 8b --card 3090 --check
```

Các số trong báo cáo tổng hợp từ kho SQLite chỉ đọc, tệp quyền, trạng thái thu hồi, lần kiểm mã, catalog và các biên nhận kiểm thử. Dùng lần mới nhất theo đúng nhãn, cùng digest mã và cấu hình, trong 30 ngày. Thời hạn báo giá 7 ngày là giới hạn nội bộ thận trọng, cần đối chiếu giá thực tại đầu phiên. Biên nhận cục bộ giúp phát hiện sai phiên bản hoặc tệp thay đổi, không thay chữ ký người thẩm định. Cờ ban đầu luôn đóng nếu thiếu bằng chứng.

| Điều kiện còn thiếu | Việc tiếp tục tại máy |
|---|---|
| pc_regression, recovery | Xem steps.jsonl của full64, web64, show64, clean64, launcher64 và pc64. Kiểm full suite một worker và lệnh khởi động. |
| retrieval_thresholds | Dùng dev và devFL cùng panel FL mở để phát triển. Không chỉnh theo đề khóa. Chỉ đo kín trên ứng viên mới sau khi khóa. |
| scale | Kiểm scale64 với 1.000, 10.000, 50.000, 62.500 dòng kỹ thuật. Không cộng các dòng này vào train. |
| permissions, independent_groups | Xác thực quyền và hai vai trò trên đúng digest. Mỗi task cần thêm ít nhất hai nhóm độc lập ngoài nhóm hiện tại. Kiểm lại trường hợp trùng ý, dịch, giọng, tempo và phương tiện chung. |
| tokenizer, train_50000 | Chỉ chạy dry-run với snapshot đã qua freeze. Sửa bài quá dài, duyệt lại và đếm lại. Không dùng bản thảo để ước lượng dữ liệu đã duyệt. |
| tiny_cpu, target_forward, target_adapter_roundtrip | Xem TRAINER.md. Chỉ dùng adapter đúng checkpoint, task, phiên bản trainer và quyền còn hiệu lực. Cần diễn tập với dữ liệu đủ quyền trước khi xác nhận đường adapter đích. |
| transfer_rights, clean_manifest, linux_restore, budget | Xem RUNBOOK.md. Mọi gói hiện tại chỉ ở máy. Chưa có quyền chuyển hoặc tốc độ trên 24 GB. Cần báo giá có ngày, nguồn và trần trước bất kỳ quyết định nào. |

MODEL_ACCEPTED chỉ xét sau khi có model sản phẩm, so cùng RAG và kiểm người thật. Chưa có quy trình tự duyệt qua CLI. Không để nhánh kiểm thử cấp quyền thuê.

## Vận hành và quay về bản ổn định

Chạy `.\start-v2.cmd` từ thư mục gốc sau khi đã cài theo README và build frontend. Mở http://127.0.0.1:8765/today. Không mở hai phiên chung cổng. Nếu cần quay về bản cũ, dừng đúng tiến trình của mình và giữ nguyên dữ liệu cục bộ. Dùng thư mục riêng, cài lại phụ thuộc tại đó, giữ thư viện riêng cho đến khi kiểm xong.

```powershell
git worktree add --detach '..\DAW PC stable' 054f5ea1f3bc8739d9f1b17f117addccf380b61f
```

Không reset hoặc ghi đè SQLite học viên. Lô gốc 5.3 được giữ nguyên. Hướng dẫn kiểm dữ liệu, phục hồi và duyệt trong DATA.md và REVIEW.md. Thu hồi quyền làm mất hiệu lực các lần dùng snapshot tiếp theo. Chặn adapter liên quan, trở về base sạch. Cần đánh giá riêng nếu từng đưa dữ liệu vào trọng số.
