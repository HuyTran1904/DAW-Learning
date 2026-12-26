# Trainer cục bộ 6.2

Tách .venv cho ứng dụng và .ml5/venv cho PyTorch. Dùng Python 3.11 với docs/coach-roadmap/v5/requirements-win311.txt. Windows chạy các lệnh sau từ thư mục dự án. Chỉ lệnh fetch cần mạng. Không dùng tệp GGUF từ Ollama. Không tự chạy CUDA, không bật model 8B trên GPU PC này.

Đối chiếu [Qwen2.5 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775), [Qwen3 4B Instruct](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/tree/cdbee75f17c01a7cc42f958dc650907174af0554) và [Qwen3 8B](https://huggingface.co/Qwen/Qwen3-8B/tree/b968826d9c46dd6066d109eabc6255188de91218). Kiểm mã Git blob hoặc SHA-256 theo tools/base57.py và tools/qwen62.json, cả LICENSE và tokenizer_config chứa template. Chỉ nạp safetensors. Tắt thinking khi dựng hội thoại. LoRA r=8, alpha=16, q_proj và v_proj. Không gộp chuỗi. Chỉ học đáp án cuối và EOS, bỏ dòng quá dài trước bước tối ưu.

```powershell
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
& $py -m tools.base62 4b --fetch
& $py -m tools.base62 8b --fetch
& $py -m tools.train5 doctor --profile cpu
& $py -m tools.train5 dry-run --base 4b --profile linux4090
& $py -m tools.train5 dry-run --base 8b --profile linux3090
& $py -m tools.train5 baseline --profile cpu --base 0.5b
& $py -m tools.train5 smoke --profile cpu
```

Thêm --weights khi fetch nếu cần kiểm forward. Baseline có hai đối chứng và đo loss, không phải đánh giá dạy học. Dry-run dựng kiến trúc trên thiết bị meta. Chưa cấp phát trọng số. Máy 24 GB chỉ được lập kế hoạch.

## Lệnh có điều kiện

Chỉ áp dụng khi freeze đã xuất thành công thư mục local. Thư mục nguồn và từng phần phải còn nguyên. Nếu thiếu quyền, sẽ dừng trước khi fit. Các ví dụ bên dưới là cách vận hành sau này. Không có pilot sản phẩm đã được duyệt.

```powershell
$local = (Get-ChildItem .local-grading/road40/6.1/*/local -Directory | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
& $py -m tools.train5 dry-run --base 4b --profile linux4090 --folder $local
& $py -m tools.train5 fit --profile cpu --base 0.5b --folder $local --task intent --limit 12 --interval 6 --minutes 10
# Lấy checkpoint hoàn chỉnh của lần fit vừa kiểm tra
$cp = (Get-ChildItem runs5/fit-*/step-*/checkpoint -Directory | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
& $py -m tools.train5 resume --base 0.5b --profile cpu --folder $local --source $cp --task intent --limit 6
foreach ($op in 'evaluate','compare','verify','rollback') {
    & $py -m tools.train5 $op --base 0.5b --profile cpu --folder $local --source $cp --task intent
}
```

Để dừng, tạo tệp rỗng STOP trong thư mục chạy in ra đầu lệnh. Mỗi pilot cho phép tối đa 1.000 bước bổ sung, 60 phút, lưu cách 1 đến 100 bước và lúc kết thúc. Ngân sách kiểm tại biên bước, không bảo đảm ngắt giữa một forward. Ghi adapter và optimizer sang thư mục tạm rồi đổi tên. Checkpoint giữ con trỏ, RNG, checksum, bản có loss dev thấp nhất và thông tin mô hình. Nếu hết bộ nhớ hoặc đĩa, kiểm lại checkpoint trước bằng verify. Thiếu quyền hoặc sai phiên bản thì ngừng dùng cả adapter cũ. Quay về FTS ngoại tuyến bằng cách tắt Ollama trong Coach. Không nạp adapter huấn luyện vào ứng dụng.

Số bước của từng task là làm tròn lên số dòng train hợp lệ chia cho tích lũy. Ở tích lũy 8, nếu sau lọc vẫn đạt đúng phân bổ 10.000 / 30.000 / 10.000 thì 1.250 / 3.750 / 1.250 bước mỗi epoch. Đây là dự toán có điều kiện. Không nội suy token, dung lượng checkpoint hoặc thời gian trên GPU từ tiny.

## Đo trên PC

projection62 chỉ có văn bản được chọn từ 126 bài nguyên tác. Không dùng 374 bản thảo khác để tính phân bố. Có 24 intent, 50 teaching và 52 review. Tất cả chưa duyệt. Xem các tệp *b-*.json trong thư mục projection62.

| Base | p50 | p95 | p99 | Max | Token | Quá 256 | Quá 384 | Quá 1024 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5B |202|254|293|317|25.817|4|0|0|
| 4B |202|254|293|317|25.817|4|0|0|
| 8B |206|258|297|321|26.321|7|0|0|

Cả ba có 8.725 token đích ở giới hạn 1.024, gồm EOS. Đích rỗng hoặc biến dạng 0. Dùng repair_digests để chọn bài cần sửa cho ngưỡng 256. Khi sửa phải duyệt lại. Chưa có mẫu đủ điều kiện để đo token train.

capacity62 đo ghi tuần tự 32 MiB và fsync trong 0,0214 giây. Có thể chịu ảnh hưởng của cache, chưa đo tốc độ lưu checkpoint thật. Ước lượng 540.672 / 2.949.120 / 3.833.856 tham số LoRA lần lượt trên 0.5B, 4B, 8B. Nhân 12 byte cho trọng số FP32 và hai moment của AdamW, chưa gồm RNG, metadata, bước và bản tạm.

```powershell
& $py -m tools.road40 6.2 inspect62 probe tools.projection62
$src = (Get-ChildItem .local-grading/road40/6.2/*-inspect62/projections.jsonl | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
foreach ($limit in 256,384,1024) { & .ml5/venv/Scripts/python.exe -m tools.tokens62 --source $src --limit $limit }
& $py -m tools.road40 6.2 measure62 probe tools.capacity62
```

## Forward thật và kiểm khôi phục

doctor CPU đạt cho cả ba base. Hai bài đối chứng cố định mỗi base, một intent và một teaching. Đo thời gian trong worker, gồm khởi tạo và kiểm checksum. Không suy diễn xếp hạng giảng dạy.

| Run | Thiết bị | Giây | Loss intent | Loss teaching |
|---|---|---:|---:|---:|
| baseline05 | CPU | 3,84 | 3,5191 | 4,4320 |
| baseline4 | CPU BF16 | 81,46 | 7,9486 | 5,6191 |
| baseline8 | CPU BF16 và đĩa | 206,95 | 7,5053 | 4,9234 |

Trong runs5/rehearsals/cpu-sr0tgygt, kiểm đủ 12 bước LoRA tiny, ngắt sau bước 6, nạp optimizer, scheduler, RNG, thứ tự cố định theo con trỏ. Đối chiếu mảng loss và SHA-256 của adapter với đường liên tục. Nạp riêng adapter rồi quay về base cho kết quả khớp. Đây là fixture, không dùng để dạy. Train thật và đối chiếu adapter cùng RAG đều BLOCKED do kho chưa cấp quyền. Chưa kiểm CUDA trong đợt này. Không tự động mở profile máy thuê.
