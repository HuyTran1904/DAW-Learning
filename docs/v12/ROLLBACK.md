# Trở về chế độ ổn định

1. Lưu bài, trong Hồ sơ chọn ngoại tuyến và tắt chia sẻ. Dừng đúng backend vừa mở bằng Ctrl+C. Không đóng ứng dụng cá nhân.
2. Trong cửa sổ khởi chạy, gỡ hai cờ và khởi động lại. Không cần thay DB để tắt graph hoặc agent.

```powershell
Remove-Item Env:DAW_GRAPH12,Env:DAW_AGENT12 -ErrorAction SilentlyContinue
.\start-v2.cmd
```

3. Khi KB thay đổi, chạy lại `.\.venv\Scripts\python.exe -m coach.graph12`. Để chọn snapshot cũ cùng schema và KB, truyền hash đã lưu qua `--activate HASH`. Snapshot có checksum sai hoặc KB khác bị từ chối. Nếu KB thay đổi, ưu tiên biên dịch từ KB hiện hành. Không hoàn tác việc thu hồi nguồn.
4. Muốn so với 11.5, dựng checkout 96f7352 riêng, chạy ngoại tuyến trên bản sao thư viện. Không mở đồng thời hai phiên ghi cùng DB. Dùng bản sao lưu lớp học và quy trình [khôi phục Windows](../v10/MIGRATION.md) để phục hồi sang bản sao trước khi kiểm tiến độ.
5. Sổ chi phí nằm cạnh DB với hậu tố .coach11.sqlite3. Khi thêm bảng cho 12, Budget sao lưu sổ cũ bằng SQLite sang .coach11.pre12.sqlite3. Giữ nguyên sổ mới để giữ lịch sử lượt gửi. Chỉ thử mở bản cũ ở thư mục riêng, không dùng bản sao cũ để chạy live. Mất sổ hoặc có khoản chưa rõ thì giữ offline và đối soát trước. Không tự xóa khoản giữ hoặc đặt lại hạn mức.
