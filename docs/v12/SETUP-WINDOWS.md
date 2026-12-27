# Chạy trên Windows PC

Dùng Python 3.11 x64 và Node 22 cho checkout. Tại gốc dự án đã cài phụ thuộc, chạy trong PowerShell.

```powershell
npm.cmd --prefix frontend run build
.\start-v2.cmd
```

Mở [Hôm nay](http://127.0.0.1:8765/today). Nếu cổng bận, lưu bài trước khi dừng đúng cửa sổ backend cũ. Gói preview chỉ cần giải nén vào thư mục riêng và chạy install.cmd --no-pause rồi start-v2.cmd. Không cần Gemini để học. Hướng dẫn cài mã nguồn ở [README](../../README.md).

## Thử truy xuất

Hai cờ độc lập chỉ áp dụng cho tiến trình mở từ cửa sổ hiện tại. Dùng 1 để bật, 0 để tắt. Với cả hai bằng 0, Coach quay lại bộ truy xuất mặc định. Chỉ chạy cờ thứ hai sẽ tra lại danh mục bằng ID khi thiếu nguồn.

```powershell
$env:DAW_GRAPH12="1"
$env:DAW_AGENT12="1"
.\.venv\Scripts\python.exe -m coach.graph12
.\start-v2.cmd
```

Lệnh biên dịch in hash snapshot. Vào Studio → Phân tích. Thử hỏi cách giữ hi-hat nhún khi cần nghe rõ kick lúc bass vào. Xem phần “Vì sao Coach gợi ý bước này?” khi bật agent. Chỉ mở chấm MIDI sau khi chọn mục tiêu, đủ 4 ô, 120 BPM, 4/4, đúng kênh. Có thể xóa ghi nhớ và lịch ôn riêng trong bài.

## Gemini

Chỉ dùng runner từ **checkout gốc** với phụ thuộc frontend đã cài. Gói cài thử không có bộ chạy Edge. Ba suất thử thật đã dùng hết. Kiểm lại bằng lệnh chỉ đọc trong [LIVE-GEMINI](LIVE-GEMINI.md). Không dùng cửa sổ PowerShell đang đặt DAW_LIBRARY cho test. Không dán khóa vào file cấu hình, terminal log hoặc Git.
