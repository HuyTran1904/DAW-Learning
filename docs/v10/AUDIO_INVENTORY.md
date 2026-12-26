# Đường âm thanh trước nâng cấp

[AUDIO_PATHS.tsv](AUDIO_PATHS.tsv) ghi ứng viên theo module, hàm và dòng nguồn. Chạy python -m tools.audit10 để đối chiếu. Có cả mã đọc tệp, chuyển tiếp, thử nghiệm, nhánh Streamlit và hàm trùng từ khóa. Cột Hz chỉ là hằng số tìm thấy. Không coi là thông số đã đo hay phê duyệt từng tiếng.

| ID | Chức năng và nguồn | Nhạc cụ, phương pháp | Hz, kênh, độ dài | Mục đích và giới hạn | Xử lý |
|---|---|---|---|---|---|
| D01 | api.daily, coach.starter_project | mix tổng hợp, lọc EQ | 22050 mono 4 s mỗi bản đã đo | ABX, không có dữ liệu trên 11025 Hz | Giữ cặp 9.1 để so, tách tốc độ thiết bị |
| D02 | deck.hit | Kick, Snare, Clap, Hat kín, Hat mở, Perc, Sub, Rim, Snap, Shaker, Tom, Bell | 22050 mono 650 ms | Hat và shaker dùng cùng hiệu nhiễu, tạo lại từng nhát | Cần thay và so từng tiếng |
| S01 | audio.render, Studio, Practice | Piano, Bass, Kick, Clap, HiHat bằng hai hài hay nhiễu | thiết bị, mono, beats × 60/BPM | Theo sự kiện, piano và bass gần cùng âm sắc | Cần nâng và kiểm thời điểm |
| M01 | audio.usePlayer | click tắt dần | thiết bị, mono 30 ms | đếm phách | Giữ tín hiệu giáo dục |
| L01 | ListeningTools, Compare, Analyzer, SelfStudy, StudioReview | PCM riêng, trình phát và phép đo | theo tệp | không thay nguồn đo | Giữ bản gốc |
| T01 | ear_training, ear_mixing, interference, synth_lab | tín hiệu theo phép thử | theo đề | nghe phân biệt, có thể có triệt tiêu chủ đích | Giữ đối chứng |
| V01 | fl_vocal_listening, vocal_comp | mô phỏng hoặc nguồn học viên | theo đầu vào | chưa có giọng thu cấp phép | Chờ xác minh |
| C01 | CoachPlayer, LessonBody, mix_examples, practice_score | gói nghe cục bộ | theo tài nguyên | phục vụ kiến thức và luyện tai | Kiểm từng biến trước khi đổi |

Không có WAV, MP3, MIDI, SF2, FLAC, OGG độc lập trong danh sách Git nền. Còn phải phân loại từng đầu ra động, tín hiệu nhúng và xác nhận tai nghe.

## Quyết định 10.0

[AUDIO_ASSETS.tsv](AUDIO_ASSETS.tsv) liệt kê từng cấu hình mới. [REFERENCE_AUDIO.tsv](REFERENCE_AUDIO.tsv) đo 46 tệp tuần tự lesson_audio, 302 clip mix_examples, 234 clip ear_training ở ba độ khó với chỉ số 0 và 26 clip lab_audio. Đỉnh nội suy lớn nhất 0,964049 và RMS nhỏ nhất 0,011368. Đo lại bằng python -m tools.listen10. Không có dữ liệu cá nhân trong bảng.

D02 chuyển sang drums10. D01 giữ nguồn 22.050 Hz và tách tốc độ thiết bị. S01 chuyển sang voices10 và drums10, có đường tải từng bè và phòng phối. Giữ M01 làm mốc. Giữ L01 đọc nguyên dữ liệu, bổ sung StudyMedia và đối chiếu giọng cục bộ. T01, C01 giữ nguồn cho bài nghe có đáp án, bổ sung bài A/B/X cục bộ riêng. V01 chờ giọng thu có quyền nếu muốn phân phối, cho phép so sánh bản thu tự chọn.

AUDIO_PATHS.tsv đánh dấu cả cửa sổ đọc tệp, hàm xuất, các tiện ích kiểm thử và mã có từ khóa trùng. Những mục rà liên kết chưa có kết luận bằng tai. Quét tĩnh không liệt kê được tất cả chương trình MIDI hoặc dữ liệu tự do người học có thể tạo. Giữ các cặp có đáp án, đối chiếu thời gian và tín hiệu đo. Chưa chứng nhận mọi đường phát động đã thay âm hoặc được thẩm định.

## Sàng lọc từng tiếng

[BANK_AUDIO.tsv](BANK_AUDIO.tsv) có 14 tham chiếu 9.1 (12 pad, phím và bass) cùng 179 cấu hình 10.0 (12 × 12 pad theo bộ, 11 phím, 10 bass, 14 synth). Chạy `.venv/Scripts/python -m tools.bank10` sau khi cài frontend. Công cụ gọi hàm comparison thật qua esbuild và Node, chuyển PCM vào bộ đo Python qua pipe, không đọc hoặc lưu nhạc học viên. Phím và synth dùng MIDI 60, bass 36, velocity 100 nếu chỉnh được, hiệu ứng bổ sung tắt. Pad cũ ở lực cố định. Synth dùng mặc định từng preset. Chỉ đệm im đến 400 ms cho máy đo độ lớn nếu nguồn ngắn hơn.

Trên 179 cấu hình mới, RMS từ 0,01409 đến 0,174355, đỉnh mẫu tối đa 0,627570, đỉnh nội suy tối đa 0,657638, trị tuyệt đối DC tối đa 0,000971. LUFS-I từ −37,23 đến −15,03. Tương quan thấp nhất 0,0356, chưa thấy trường hợp RMS sau cộng mono nhỏ hơn 1/10 RMS gốc. Với nguồn mono, cột tương quan quy ước bằng 1. Nghe cùng âm lượng nhỏ, so cả khi đã cân mức. Những chênh lệch về tần số lấy mẫu, thời lượng và lực gõ có thể thay đổi cảm nhận. Đo LUFS rất ngắn không dự đoán mệt tai. Trọng tâm phổ tính từ biên độ FFT sau cửa sổ Hann, không phải cao độ.

Ví dụ lặp lại được với Kick ở bộ Pop. Độ dài từ 0,65 lên 0,84 giây, trọng tâm phổ từ 57,4 lên 110,6 Hz, mức tích hợp từ −25,37 xuống −28,87 LUFS. Khi so A/B hãy nghe đầu gõ với phần trầm kéo dài, sau đó gõ cả 12 pad để xem có nhận diện được chức năng từng tiếng không.

## Phạm vi kiểm kê mã

tools.audit10 phân loại 411 ứng viên, trong đó 224 là công cụ và kiểm thử, 108 ở lớp DSP, Streamlit hoặc tiện ích gốc, 55 phía React và 24 phía API. Không cộng số dòng ứng viên vào số tiếng. Các mục “Rà liên kết và tệp đầu vào” gồm màn hình phát lại dữ liệu cá nhân, hàm chọn mục tiêu, mã gọi API, dữ liệu văn bản nhắc tới WAV và bộ điều khiển. Quyết định mặc định với các mục đó là giữ tệp gốc, đo trên nguồn và không chèn âm minh họa vào đường đánh giá. Khi kiểm lại, truy theo cột hàm và dòng, xác định nơi thực sự tạo PCM hoặc đọc tệp rồi so với các bảng phép đo. Mã phục vụ Streamlit và ứng dụng React có thể nhắc cùng một nguồn.

## Đối chiếu trong 78 bài

Chạy `.venv/Scripts/python -m tools.contrasts10` sau khi cài frontend. Công cụ dựng A và B từ cùng hàm xuất trong trình duyệt, giải mã WAV bằng SoundFile và đọc MIDI với mido. [CONTRASTS.tsv](CONTRASTS.tsv) lưu thông số, lời nhắc và SHA-256 từng tệp. Với 156 bản, đỉnh mẫu cao nhất 0,780000, đỉnh nội suy 4× 0,780496, DC tuyệt đối tối đa 0,000493, RMS từ 0,020061 đến 0,141905. Không bản nào bị gắn cờ. Đỉnh nội suy chỉ dùng để sàng lọc. Mọi thời điểm, cao độ, vận tốc, kênh, nhịp, tempo và thời lượng MIDI khớp lịch sự kiện. Hai lần dựng tại máy có cùng SHA-256 bảng 500559ca8f4b5dd6173cdfb7d1dd2d623c2e175d205bc91bd4bc65fc71e17639.

154 nội dung tệp riêng biệt cho mỗi định dạng. F02.07 và F03.02 cùng dùng Đô trưởng ở A để nghe bậc ba hoặc thế đảo ở B. I01.01 và I01.07 dùng cùng nền A để nghe thay đổi chức năng và nốt chung. Không có cặp A/B trùng sau cân mức. Các phép đo không chứng minh người nghe phân biệt được mọi cặp.
