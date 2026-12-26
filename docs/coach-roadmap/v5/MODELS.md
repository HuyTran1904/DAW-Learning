# Đo 5.1 trước khi thay bộ hiểu câu

23/12/2026 · Windows · Ollama 0.40.25 · 82 lượt gồm 62 câu mở và 20 lượt nối. Bộ phân loại tách riêng 17 câu. Seed 5001. Các bản Ollama GGUF Q4_K_M. Xem tools/bench51.py. Mỗi số về bộ nhớ là tổng toàn máy lấy mẫu theo giây, không phải bộ nhớ riêng của tiến trình.

Cấu hình | Đúng /82 | Gọi / xác minh / dự phòng | Phân loại /17 | Đầu / p50 / p95 (s) | Tải / suy luận / truy xuất (s) | RAM trước / đỉnh (MiB) | VRAM trước / đỉnh (MiB)
---|---|---|---|---|---|---|---
FTS5 | 77 | 0/0/0 | — | 0.280 / 0.028 / 0.044 | 0.000 / 0.000 / 1.487 | 23401 / 23401 | 3289 / 3330
qwen2.5:0.5b | 77 | 61/60/1 | 4 | 3.596 / 2.114 / 2.719 | 10.237 / 122.205 / 1.788 | 23244 / 24208 | 3314 / 3590
qwen3:4b-instruct-2507-q4_K_M | 77 | 61/61/0 | 9 | 85.672 / 0.767 / 5.343 | 90.233 / 69.915 / 1.509 | 19158 / 20328 | 2928 / 6259
qwen3:4b-instruct-2507-q4_K_M + MiniLM | 77 | 61/61/0 | 9 | 7.254 / 0.772 / 5.902 | 36.817 / 45.369 / 4.795 | 19351 / 20770 | 5810 / 6429
qwen3:8b-q4_K_M | 77 | 61/55/6 | 15 | 38.416 / 0.808 / 6.500 | 42.926 / 86.243 / 1.644 | 17739 / 22574 | 5467 / 7630

Bản 0.5B chạy CPU. Hai Qwen3 được Ollama báo nạp toàn bộ lên GPU. Các lượt chạy có tải nền khác nhau. MiniLM chỉ được dùng ở 1/82 lượt. Chỉ chấm nguồn hoặc tham số đầu ra và sự vắng mặt của số đo bịa đặt. Chưa có thẩm định sư phạm. Chưa đổi model mặc định. Tạm dừng đo lại sau 5.2 theo yêu cầu về màn hình.

## Trọng số cục bộ

- qwen2.5:0.5b · a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67 · 397821319 bytes · 494.03M
- qwen3:4b-instruct-2507-q4_K_M · 0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0 · 2497293803 bytes · 4.0B
- qwen3:8b-q4_K_M · 500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41 · 5225388164 bytes · 8.2B

Đối chiếu danh mục công khai [4B](https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M) và [8B](https://ollama.com/library/qwen3:8b-q4_K_M) theo giấy phép Apache 2.0. Tệp đo ở .local-grading/road40/5.1, riêng 8B ở frozen/.local-grading/road40/5.1. Mã đo đã đổi cấu hình sau sự cố, chưa kiểm lại trên GPU.

## 5.7 · chạy lại có giám sát ngày 23/12

guarded4 sau 5.2, Qwen3 4B Q4_K_M, 3.072 token, seed 5001. Không có Edge chạy đồng thời. Đúng nguồn hoặc trạng thái 82/82, gồm cả đường ngoại tuyến. Gọi 69, xác minh 67, dự phòng 2. Phân loại riêng 9/17. p50 0,689 s, p95 0,855 s sau lượt đầu. Tổng thời gian tải do Ollama báo 9,969 s. Đỉnh VRAM toàn máy 4.993 MiB. Các thay đổi cả parser, tải nền và ngữ cảnh khiến hai lượt đo khác điều kiện. Không dùng chênh lệch này để khẳng định model dạy tốt hơn.

Sau diễn tập, offlineAfter5 FTS5 cũng đạt 82/82 trên cùng bộ mở, không có lượt gọi model. Không có căn cứ đổi mặc định từ kết quả này.

## Kiểm đường giảng bài sau ab37a02

Dùng `tools.road40 5.7 <nhãn> catalog,probe tools.lesson57` trên Windows. Chỉ đối với lượt 4B, dùng --gpu4 và cờ DAW_GPU_BENCHMARK=1 trong một tiến trình khi Ollama trống. Không chạy trình duyệt cùng phép đo. Hai câu định nghĩa hợp âm đảo theo cấp độ, tiếp đến một vòng R&B Rê thứ 4 ô ở 88 BPM, chuyển Mi thứ, mở rộng 8 ô, giảm còn 80 BPM và nghe hai bản 24 giây. Đo trạng thái vòng, chủ đề, nguồn, phản hồi có bước thực hành và không gán quan sát âm thanh khi chưa nhận tệp.

- lessonOffline57 trượt do tên mức beginner không hợp lệ trong công cụ. Đổi thành new theo schema. lessonLocal57 ngoại tuyến đạt 7/7, 0 lần gọi model.
- liveLesson57 đạt 7/7, 6 phản hồi có định danh model đã xác minh và không dùng dự phòng. Thay độ dài do parser xử lý, không gọi model, bỏ qua trường placement của kết nối dùng chung ở lượt này. Cả hai câu khái niệm dùng đường giáo án. Hai lượt đầu 3,328 và 0,732 giây. Bảy mẫu theo dõi, nhiệt độ tối đa 64 °C, VRAM còn ít nhất 2.943 MiB, không có lỗi bảo vệ. Ollama không còn nạp model sau khi kết thúc. Kết quả kiểm luồng chưa phải đánh giá của giảng viên.
