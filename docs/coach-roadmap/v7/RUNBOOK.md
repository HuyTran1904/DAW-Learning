# Windows PC · hướng dẫn vận hành

Từ gốc dự án có .venv và frontend đã build, chạy `.\start-v2.cmd`. Dùng http://127.0.0.1:8765/today. Nếu cổng bận, kiểm tra phiên đã mở, không đóng tiến trình khác. Ngừng phiên của mình bằng Ctrl+C. FL Studio là lựa chọn cho bài thao tác. Các bài nghe và sổ đo hoạt động tại máy, không cần dịch vụ trả phí.

## Tái lập phần mở

Dùng PowerShell riêng tại gốc dự án. Không dùng DB người học để kiểm tra. Mỗi lần gọi tạo thư mục dưới .local-grading/road40. Dừng nhánh kiểm phụ thuộc khi có lỗi, giữ run.json, head.txt, steps.jsonl và log con. Với nhánh chỉ cập nhật tài liệu, đọc bằng chứng đúng tại commit ứng viên ghi trong SUMMARY, không lấy HEAD mới để thế chỗ.

```powershell
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PC_WORKERS = '1'
$env:PYTHONHASHSEED = '0'
$env:DAW_RETRIEVAL = 'fts'
$env:DAW_FL_CONTROLS_PREVIEW = '0'
$env:DAW_OPEN_BROWSER = '0'
$env:PYTHONUTF8 = '1'
git status -sb
git diff 611ce51..HEAD --check
& $py -m tools.warehouse59 check
& $py -m tools.warehouse59 inventory
& $py -m tools.road40 6.9 current69 catalog,probe tools.policy69
```

Cổng dữ liệu có thể trả mã con 2 khi thiếu điều kiện. Runner trả mã 1. Xem data-status.json để tách phần thiếu khỏi lỗi chương trình.

```powershell
& $py -m tools.road40 7.0 full70 catalog,python
& $py -m tools.road40 7.0 web70 web,diff
& $py -m tools.road40 7.0 pc70 edge
& $py -m tools.road40 7.0 open70 catalog,dev,devFL
& $py -m tools.road40 7.0 rank70 probe tools.open67
& $py -m tools.road40 7.0 dialog70 probe tools.bench65
& $py -m tools.road40 7.0 show70 probe tools.preview40
& $py -m tools.road40 7.0 launcher70 probe tools.launcher64
& $py -m tools.road40 7.0 clean70 probe tools.clean40
& $py -m tools.road40 7.0 scale70 probe tools.load59
& $py -m tools.road40 7.0 report70 probe tools.readiness70
```

Kiểm $LASTEXITCODE và log ngay sau từng lệnh. Cần hai WAV FL cục bộ được phép cho các ca có điều kiện. Không lưu đường dẫn riêng vào Git. clean70 cần cache wheel và npm. launcher70 dùng riêng cổng 8765 khi còn trống, thử restart và kiểm cổng bận. Bộ kín chỉ mở qua runner đối với ứng viên chưa từng đánh giá và có biên nhận khóa. Giữ nguyên tệp khóa theo digest kể cả khi trượt. Không chạy lại vì sửa tài liệu.

## Phục hồi

1. Không sửa DB đang dùng. Sau khi ngừng tiến trình ghi, dùng `python -m tools.warehouse59 backup --batch safeCopy` với tên mới rồi `python -m tools.warehouse59 restore --db safeCopy --batch safeCheck`. Đối chiếu `python -m tools.warehouse59 check --db safeCheck` và fingerprint. Hai bản đồ mốc trước và sau nhập lần lượt là before7 và after69. Không ghi đè kho thật bằng bản cũ. Phục hồi sang tên mới để đối chiếu và rà lại thu hồi.
2. Quay lui phần mềm bằng `git worktree add --detach "..\DAW-v6-local" 611ce51` ở đường dẫn chưa tồn tại. Cài theo README trong cây đó, build riêng, chạy launcher ở đó sau khi dừng phiên beta của mình. Dùng bản sao thư viện. Bảng clap_v1 trong sidecar không được V6 đọc. Không xóa dữ liệu mới hay thay đổi nhánh đang làm.
3. Biên nhận bài học, dữ liệu nguồn, phiếu và DB ở máy. Không đưa vào Git. Nếu có thay đổi quyền hay nguồn, dừng dùng snapshot, kiểm lại kho và mọi adapter phụ thuộc. Không thuê GPU, train hay chuyển dữ liệu.
