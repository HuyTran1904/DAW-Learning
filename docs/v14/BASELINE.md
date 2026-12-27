# PC · 27/12/2026

Windows, nhánh feature/daw-learning-14-ai-music-teacher-pc tạo từ 74cd81caad2bc3558b75c091cded60edca4e21d2. Python 3.11.9 .venv, node 22.22.0 npm 10.9.4, FTS, CPU một luồng, Edge headless --disable-gpu một worker. Không nạp key hay model. SQLite, KB và kết quả trong .local-grading/v14/<lượt>. Năm đề bài chưa theo dõi vẫn ở ngoài commit.

## Cùng 240 ca, seed 13001

python -m tools.eval13 MODE DIR với các MODE riêng, mỗi lượt xây KB mới. Lấy một ca đầu làm nguội sau build, p50 và p95 của 239 ca còn lại (ms), working set cuối (MiB), có cả hội thoại và đo. Xem before/score/{00,10,01,11}.json. Không dùng cột original của công cụ cũ làm đối chứng 13.

|Graph Agent|Nguội|p50|p95|MiB|Đạt|
|---|---:|---:|---:|---:|---:|
|00|431|48.44|75.77|137.7|239|
|10|328.12|47.54|82.39|179.9|239|
|01|363.71|48.89|71.10|137.7|239|
|11|324.95|46.53|80.45|178.5|239|

Ca 72 yêu cầu đường cao độ, nhãn fl-tune-vowel chỉ Formant. Theo [NewTone, Advanced Edit](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Newtone.htm), Pitch variation thay đổi độ dao động trong nốt. So nốt ngân khi chỉ thay tham số này rồi khôi phục, thử riêng Formant để so màu nguyên âm. Giữ đề, nhãn và điểm lịch sử.
