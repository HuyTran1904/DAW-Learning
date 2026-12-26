# Đánh giá truy xuất và hướng dẫn PC

Nhãn tạm do Codex soạn, chưa thẩm định chuyên môn. Chỉ dùng câu hỏi đánh giá và ghi chú biên tập. Không dùng câu hỏi của học viên. Cố định seed 1201, index b6d03e05, cùng máy, MiniLM cục bộ khi có đủ ứng viên. Không có lượt Gemini thật trong benchmark. Giả lập dùng schema, bộ lọc thông tin và hàm compose của ứng dụng, chọn tất cả ID còn sau cắt để đo khả năng giữ nguồn. Đây là mức bao phủ của tầng truy xuất trong điều kiện model tuân thủ, chưa đo chất lượng giảng bài thực tế.

## Kết quả

| Phương pháp | Đầu tiên đúng /60 | Recall@3 theo ý /124 | MRR@5 theo ý | Đủ nhiều ý trước → sau cắt /30 | Nhận sai /30 | p50 / p95 ms | Context tối đa, byte |
|---|---:|---:|---:|---:|---:|---:|---:|
| FTS |25|61|0,4337|3 → 2|15|25,61 / 30,11|1003|
| Hybrid |24|61|0,4297|3 → 2|15|26,29 / 56,88|1003|
| Hybrid + graph |50|113|0,7675|28 → 28|0|25,15 / 56,32|596|
| Graph + agent |50|113|0,7675|28 → 28|0|27,20 / 55,70|596|

Recall toàn bộ là 91,13%. Riêng câu đơn 51/60, nhiều ý 62/64. Không dùng tổng để che nhóm đơn còn yếu. Mỗi ý có thể nhận nhiều ID thay thế. MRR tính trung bình nghịch đảo hạng nguồn đầu tiên khớp từng ý trong 5, ngoài 5 tính 0. Câu nhiều ý phải giữ đủ tất cả các ý. Tỷ lệ nhận sai tính khi có nguồn trong payload. RAM đỉnh tiến trình 614,9 MiB. Lượt đầu hybrid trên tập cũ khoảng 1432 ms, có chi phí tải model. Trường cold_ms ghi lượt đầu mỗi nhóm trong cùng tiến trình. Không suy p95 dịch vụ từ phép đo cục bộ.

Tập graph11 cũ có 12 câu và 3 ca cần từ chối. Chạy lại FTS 1/12, 5/12, sai 2/3. Graph 11 đạt 3/12, 12/12, sai 0/3. Graph 12 và agent đều 12/12 ở Top 1 và Top 3, sai 0/3. Tập FL tách riêng open67 có 129/135 và open73 có 149/153 ở Top 1 FTS.

**Tính độc lập**. Đóng băng dev12 và hold12 ở c66019c. [Lượt đầu](first.json) trượt 2 ca từ chối. Chuyển n20 và n25 sang hồi quy. Khóa sealed12 ở 94ade89, giữ nguyên 118/120 câu, thay hai ca thuộc họ khác. Lượt thứ hai không phải 120 câu hoàn toàn mới. [Kết quả](results.json) và [các lỗi còn lại](errors.json) giữ ID, hạng và nguồn sau cắt. Chi tiết từng bước trong .local-grading/v12/final8. Hai cờ tắt mặc định vì còn lỗi câu đơn và chưa thẩm định. Agent chọn bước khác theo nguồn nhưng không tăng độ phủ trên tập này.

## Tái lập từ checkout trong PowerShell riêng

```powershell
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE -ErrorAction SilentlyContinue
$env:DAW_RUN=Join-Path $PWD (".local-grading/v12/"+[guid]::NewGuid())
New-Item -ItemType Directory $env:DAW_RUN | Out-Null
$env:DAW_KB=Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY=Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL="1"
$env:DAW_RETRIEVAL="fts"
$py=".\.venv\Scripts\python.exe"
& $py -m tools.graph11
& $py -m tools.open67
& $py -m tools.open73
& $py -m tools.teaching12
$env:PYTHONPATH="$pwd\.local-grading\road35\deps"
$env:DAW_MINILM="$pwd\.local-grading\road35\minilm"
$env:DAW_RETRIEVAL="rerank"
& $py -m tools.eval12 --sets graph11 sealed12 --modes fts hybrid graph agent --seed 1201
```

Nếu không có MiniLM trong thư mục trên, giữ fts và ghi nhận đường lui. Không tải model tự động. Phiếu blind.csv trộn thứ tự hai cách trình bày, để trống năm tiêu chí cho người chấm. Với MIDI, so hướng dẫn luyện nghe với hướng dẫn đo. Với câu hỏi, so luồng cũ và graph. Đối chiếu số đo, dấu, phạm vi, thao tác và nguồn là kiểm tra tự động một phần. Không coi chúng là ý kiến giáo viên.
