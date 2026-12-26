# Tín hiệu, thời gian và giới hạn

Bản 9.1 yêu cầu thiết bị và bộ giải mã Daily chạy ở 22.050 Hz. 10.0 để trình duyệt chọn tốc độ thiết bị. Cặp Daily vẫn giải mã 22.050 Hz để bảo toàn phép so EQ nguồn. Thay thiết bị không phục hồi phần phổ trên 11.025 Hz. Giữ các cặp kiểm pha, mức, động học và nhịp của giáo trình cũ.

- `pcm10.ts` kiểm mẫu hữu hạn, RMS, DC, peak, mã hóa WAV PCM 24 bit một hoặc hai kênh. Giới hạn đỉnh chỉ áp dụng ở nhánh nhạc dựng. Không sửa nguồn người học dùng để đo.
- `audio.ts` trộn theo tick, giới hạn chung cho bản tổng và các bè. Bài clap tách cửa sổ 230 ms để đuôi kick không lọt vào điểm đo phách rỗng. Studio cho phép đuôi dài. Xuất 44.100 hoặc 48.000 Hz. Bản phối năm bè 48.000 Hz tính cả biên độ khi solo.
- `deck.ts` giữ lịch Web Audio. Khi người học gõ, luân phiên ba biến thể. Đường nhịp mẫu giữ kết quả lặp lại. Bộ nhớ đệm giới hạn 8 MiB mỗi cache. Ngắt Hat mở bằng dốc ngắn. Mức tệp WAV và mức thực tại tai là hai thông tin riêng.
- `SyncedPlayer.tsx` giữ hai nguồn trên cùng đồng hồ, đệm im đủ 2 giây, chuyển bằng dốc 9 ms. X không thay hình dạng sóng. Đồng hồ chạy khi không mute chỉ cho phép chọn đáp án, không chứng minh người nghe nhận biết. Cân RMS làm nhỏ bản mạnh hơn, không tương đương cân LUFS. Không bật cân cho bài cần giữ mức. Tốc độ đổi cả cao độ. Chưa có kéo giãn giữ cao độ. Cắt vòng tùy ý tại mức khác 0 vẫn có thể gây tiếng tách.
- `partsWorker.ts` dựng các bè ngoài luồng giao diện, rồi chuyển bộ đệm. MIDI type 0, 480 PPQ, nhịp 4/4. Khi đưa vào FL Studio, đặt đúng tempo, kiểm lại kênh và tự chọn nhạc cụ. MIDI chỉ chứa lệnh. Cùng WAV, nghe lần hai khi tắt từng bè và so đầu ô cuối để kiểm trôi thời gian.

Kiểm `.venv\Scripts\python.exe -m tools.listen10` cho các tín hiệu nền. Đỉnh nội suy 4× dùng resample_poly để sàng lọc, không phải chứng nhận true peak theo tiêu chuẩn phát hành. Ngưỡng gắn cờ là đỉnh mẫu hoặc đỉnh nội suy từ 1, RMS dưới 1e-6, trị tuyệt đối trung bình mỗi kênh trên 0,01. Chỉ áp dụng cho danh mục trong phép đo này. Triệt tiêu có chủ đích khi gộp mono được kiểm riêng. Không áp dụng một ngưỡng chung cho bài học clipping, nốt lặng và tệp học viên.
