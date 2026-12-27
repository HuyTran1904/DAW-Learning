# Mở bản thử trên Windows

Dùng Python 3.11 x64. Đối với gói offline, giải nén vào thư mục mới và mở PowerShell tại nơi có install.cmd. Gói vẫn giữ tên DAW-Learning-2-preview-win64 theo bộ cài hiện có. Xem pc14.json để xác nhận bản dựng 14 và mã băm của từng tệp.

```powershell
.\install.cmd --no-pause
.\start-v2.cmd
```

Bản nguồn đã cài phụ thuộc cần Node 22 và lệnh `npm.cmd --prefix frontend run build` khi đổi UI. Mở [Hôm nay](http://127.0.0.1:8765/today). Nếu cổng bận, kiểm tra phiên đang chạy, lưu bài và dừng đúng cửa sổ của bản cũ trước khi chạy lại. Giữ nguyên đường dẫn thư viện thường dùng. Máy dùng chung nên có hồ sơ Windows riêng.

## Một lượt học không cần mạng

1. Từ Hôm nay chọn Học tập, xác định điều muốn nghe. Vào Studio → AI Coach. Hỏi cách thực hiện trong FL Studio hoặc mở **Đo trên máy**.
2. Đặt dự đoán trước khi nghe. Xuất WAV mono/stereo 0,5–30 giây tối đa 32 MiB. Đo A, nghe đỉnh và xem hai nửa. Trên bản sao đổi một yếu tố, xuất B trùng đoạn, mốc, số kênh và tần số. Chọn xác nhận rồi so. Cân RMS khi nghe, đổi thứ tự A và B. Nêu điểm nghe được và điều kiện quay lại. Dùng đoạn khác cho C.
3. Với MIDI, dùng bản 0/1 theo PPQ, tối đa 512 KiB và 4.096 nốt. Có thể nhập kênh kick, số nốt và kênh bass riêng, hoặc ô hook. Kiểm độ nhún cùng click trước khi sửa lưới.
4. Vào Làm bài nhạc đầu tiên để luyện bốn ô. Nếu trùng tên, tạo mã riêng, lưu tên kèm mã cho lần sau. Chỉ chọn ghi số đo khi muốn ôn. Dùng cùng tên kèm mã để xem lại đề xuất trong Coach. Tắt gợi ý để học trung tính.
