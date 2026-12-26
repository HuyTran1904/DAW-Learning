# Kiểm DAW Learning 8.0 beta trên Windows

Từ gốc dự án với môi trường đã cài, mở ứng dụng bằng `.\start-v2.cmd`. Dùng một backend, không ghi đè thư viện thật khi kiểm. Lượt tự động dưới đây có thư viện, chỉ mục và thư mục tạm riêng. Giữ cổng 8765 cho kiểm launcher. Nếu có phiên cá nhân, để nguyên và ghi BLOCKED.

```powershell
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES='-1'
$env:PC_WORKERS='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:PYTHONHASHSEED='0'
$env:PYTHONUTF8='1'
$env:DAW_RETRIEVAL='fts'
$env:DAW_OPEN_BROWSER='0'
$env:DAW_FL_CONTROLS_PREVIEW='0'
$env:CHECK_SMALL_MODEL='0'
& $py -m tools.road40 8.0 full80 catalog,python
& $py -m tools.road40 8.0 web80 web,diff
& $py -m tools.road40 8.0 show80 probe tools.preview40
& $py -m tools.road40 8.0 pc80 edge
& $py -m tools.road40 8.0 open80 catalog,dev,devFL
& $py -m tools.road40 8.0 rank80 probe tools.open67
& $py -m tools.road40 8.0 more80 probe tools.open73
& $py -m tools.road40 8.0 dialog80 probe tools.bench65
& $py -m tools.road40 8.0 chains80 probe tools.bench72
& $py -m tools.road40 8.0 scale80 probe tools.load59
& $py -m tools.road40 8.0 launcher80 probe tools.launcher64
& $py -m tools.road40 8.0 clean80 probe tools.clean40
& $py -m tools.road40 8.0 model80 probe tools.contrast79
& $py -m tools.road40 8.0 report80 probe tools.readiness80
```

Chạy từng lệnh và đọc mã trả về trước bước phụ thuộc. Đặt DAW_FACTORY_RENDER và DAW_FACTORY_SILENT vào hai thư mục riêng của v5.7 chứa hai tệp flkeys.wav đã xác nhận để kiểm thêm export57. Nếu không có tệp, ghi NOT_RUN. Chỉ bật DAW_LIVE=1 cho lượt riêng Edge gồm live71, intent72, studies75. Tắt lại trước pc80. Không chạy model, Vitest và Edge đồng thời. Dùng model sẵn trong Ollama trên CPU. Không tải 8B. Kiểm mất model trên tiến trình thử bằng DAW_DISABLE_LOCAL_MODEL=1. Dừng việc nặng nếu có chớp màn hình.

Xem bằng chứng tại .local-grading/road40 theo phiên bản và nhãn. run.json, head.txt, steps.jsonl, log con và ảnh chỉ giữ tại máy. Mã 2 của báo cáo có thể làm runner trả 1 khi còn thiếu điều kiện. Không suy đoán PASS từ thao tác ghi tệp.

## Kho và phục hồi

```powershell
& $py -m tools.road40 7.7 desk77b probe tools.desk77
& $py -m tools.road40 7.7 research77 probe tools.research77
& $py -m tools.road40 7.7 audit77 probe tools.policy69
& $py -m tools.road40 6.2 project78 probe tools.projection62
& $py -m tools.road40 6.4 dry78 probe tools.readiness64 --check
```

Chỉ dùng projection của lượt vừa tạo trong `.ml5/venv/Scripts/python -m tools.tokens62 --source <projections.jsonl> --limit 1024`. Kho trước sửa là before8, đã phục hồi kiểm tra tại restored8. Muốn đối chiếu lại, dùng tools.warehouse59 restore --db before8 --batch với tên mới chưa tồn tại rồi check --db tên mới. Đối chiếu fingerprint và danh sách thu hồi hiện hành. Không ghi đè kho. Khi cần quay lui phần mềm, dùng bản checkout riêng tại commit đã xác nhận cùng thư viện thử. Không xóa dữ liệu hoặc khóa. Snapshot cũ thiếu schema 7.8 cần kiểm quyền lại trước khi xuất mới.

## Kiểm định

Chỉ chốt sau khi các kiểm tra mở yêu cầu trong tools.readiness80.seal đạt trên cùng ứng viên sạch. Lệnh chốt dùng Python gọi hàm seal một lần. Hai nhãn finalGeneral80 và finalFl80 phải khớp đúng nhóm held và heldFL. Mỗi cấu hình chỉ có một khóa theo mã truy xuất và catalog. Không mở tệp ca kín để phân tích. Giữ khóa kể cả khi kết quả trượt. Bản sửa tài liệu không phải ứng viên mới.
