# Dùng bản thử 13 trên Windows

Bản nguồn yêu cầu Python 3.11 x64, Node 22. Cài theo [README](../../README.md). Gói thử đã có frontend và wheel cho Windows, giải nén vào thư mục riêng, chạy `install.cmd --no-pause` rồi `start-v2.cmd`. Không thay thư viện gốc để kiểm bản thử. Nếu cổng 8765 đã có máy chủ khác, lưu bài và dừng đúng cửa sổ cũ trước khi mở lại.

Trong PowerShell tại gốc, các dòng sau dùng cho phiên học ngoại tuyến. Lệnh npm chỉ dành cho bản nguồn sau khi đổi giao diện.

```powershell
npm.cmd --prefix frontend run build
$env:DAW_GRAPH12="0"
$env:DAW_AGENT12="0"
$env:DAW_LESSON13="0"
.\start-v2.cmd
```

Mở [Hôm nay](http://127.0.0.1:8765/today), chọn Hồ sơ → ngoại tuyến. Cờ Graph 1 mở liên kết bài học và tìm theo câu hỏi trong Học tập → Tự học. Cờ Agent 1 kiểm và tìm thêm nguồn tại máy. Thử từng cờ độc lập trong cửa sổ mở ứng dụng rồi khởi động lại máy chủ. Với graph mới có thể biên dịch trước bằng `.\.venv\Scripts\python.exe -m coach.graph12`. Chế độ MiniLM tùy chọn cần bộ mã hóa đã kiểm trong DAW_MINILM và DAW_RETRIEVAL=rerank. Không bắt buộc tải để dùng FTS.

DAW_LESSON13 chỉ chọn hợp đồng giải thích. Cờ này không tự cấp quyền Gemini. Runner đợt thử chỉ có ở bản nguồn, xem [hạn mức](LIVE-GEMINI.md). Để làm bài độc lập, Studio → Phân tích → hỏi cách xếp bè R&B → Thử 4 ô. Nộp MIDI A 4/4, 120 BPM, sửa một điểm rồi nộp B. Tự kiểm ở cùng ô trước khi ghi [sổ](MEMORY.md).

Nếu trình cài báo thiếu Tcl/Tk cho tiện ích cũ, dùng `restore.cmd --console` hoặc `start-exports.cmd --console`. Giao diện React trên Edge không cần Tcl/Tk.
