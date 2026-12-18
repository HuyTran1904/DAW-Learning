# Chấm bài trên máy

## Nghe A/B theo thể loại

Chọn thẻ thể loại trước khi chấm. Khi có mốc nghe, mỗi nhóm được chọn có một câu hỏi cho kỹ năng hiện tại. V-Pop thuộc nhóm Pop. Pop ballad có cả Pop và Ballad. Trap Soul có cả Trap và R&B. Với bài pha trộn, chọn câu hỏi phù hợp với các bè thực sự có trong bài.

Ví dụ, khi nghe bè đôi, thử tắt rồi bật bè ở cùng một câu với mức phát cố định. Với Pop, ghi chữ ở hook khó nghe hơn. Với Ballad, so thời điểm ngắt âm cuối. Với R&B, nghe đường nét chỗ luyến. Với Trap, kiểm tra phụ âm ở câu rap nhanh. Ghi lại mốc nghe và lý do chọn A, B hoặc chưa nghe rõ khác biệt.

**Độ tin cậy** cho biết căn cứ của nhận xét. Số đo trực tiếp mô tả tín hiệu. Ước lượng phụ thuộc cách dò nốt, attack hoặc nội suy đỉnh. Khi thiếu dữ liệu, bổ sung đầu vào theo hướng dẫn. Nếu đã kiểm tra kick và 808 mà chưa tìm thấy đoạn trùng dải, nghe lại cùng đoạn với từng stem rồi bật cả hai để kiểm tra. Mỗi kết quả chỉ áp dụng cho lượt nộp đó.

Các câu hỏi là gợi ý thực hành do ứng dụng cung cấp. Đổi thẻ giữ nguyên phép đo và mốc nghe. Lịch sử và JSONL lưu câu hỏi cùng căn cứ của lượt chấm. Người duyệt chỉ xem phần này sau khi lưu phiếu nghe độc lập.

## Bài thực hành với stem vocal và đàn

Mỗi kỹ năng có gói WAV mẫu ở đầu trang **Chấm bài sản xuất**. Dùng A.wav làm mix, tải các stem theo hướng dẫn rồi xác nhận cùng vùng xuất. Dùng B.wav để đối chiếu. Các tệp mẫu nguyên gốc được nhận diện bằng SHA-256 và tự gắn nhãn tổng hợp. Nếu đã chỉnh sửa hoặc mã hóa lại toàn bộ tệp mẫu, chọn nguồn **Tín hiệu tổng hợp** khi lưu.

**Giọng chính và bè đôi** dùng lead.wav và double.wav với mức tương đối được giữ nguyên. Trong các cửa sổ đủ 0,5 giây, mỗi stem phải có RMS ít nhất 0,001 FS và 5% mức RMS lớn nhất của chính nó. Chọn cửa sổ có giá trị RMS nhỏ hơn giữa hai stem cao nhất. Đo 20 log10 của tỷ số RMS bè đôi trên giọng chính. Mẫu dùng hai âm sin và cho khoảng −6,02 dB từ 0,5 đến 1 giây. Hai tiếng có thể nằm ở các thời điểm khác nhau trong cửa sổ. Nghe lại trong mix, thử hạ bè đôi 2 dB rồi so cùng một chữ trên A/B. Chưa kiểm định khả năng nghe rõ lời trên giọng thật.

**Cách xếp hợp âm ba** dùng keys.wav. Đặt mốc trong phần đàn giữ đều. Bộ dò xem tối đa một giây, cần ít nhất 0,6 giây và cùng ba nốt ở hai nửa đoạn. Với mẫu ở mốc 0, kiểm tra MIDI 60, 64, 67 trên Piano roll. B nâng 64 lên 76. So nốt cao và nghe lại với bass. Họa âm, pedal và nốt lướt có thể làm sai ước lượng. Không áp dụng cho hợp âm mở rộng.

## Chọn âm và thiết kế âm thanh

Tải ZIP của từng bài. Nạp A.wav và patch.wav rồi xác nhận cùng vùng xuất. Đặt mốc ở 0 giây với mẫu hoặc ở đầu một nốt riêng khi dùng bản thu của bạn. Nạp B.wav và B-patch.wav để đo lại đúng 0,5 giây đó. Nghe riêng nhạc cụ rồi nghe cùng phần đệm ở mức âm tương đương.

**Chọn âm cho bè chính** đo tỷ lệ năng lượng từ 2 đến dưới 4 kHz trong dải từ 80 Hz đến dưới 4 kHz, cộng công suất các kênh. Với mẫu, tăng họa âm 2,4 kHz làm tỷ lệ tăng từ 20% lên 50%. Đổi preset với cùng MIDI và velocity rồi nghe xem giai điệu có rõ hơn khi bật phần đệm. Cao độ và EQ cũng ảnh hưởng đến tỷ lệ này. Xem [Fruity Parametric EQ 2](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Parametric%20EQ%202.htm) và phần Operator trong [Live Instrument Reference](https://www.ableton.com/en/manual/live-instrument-reference/).

**Thiết kế âm thanh** so RMS ở 300–500 ms với 100 ms đầu. Mẫu A cho −6,02 dB và B cho −12,04 dB. Giữ độ dài MIDI và hiệu ứng, thay Decay rồi nghe khoảng nghỉ trước nốt tiếp theo. Đuôi im lặng được ghi riêng. Reverb và nốt chồng có thể làm đổi số đo nên không thể suy ra giá trị Release. Xem [The release envelope](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/chansettings_misc.htm) và phần Simpler trong [Live Instrument Reference](https://www.ableton.com/en/manual/live-instrument-reference/).

Bộ thử hiện có 19 ca thuộc 11 bài tổng hợp, gồm mười ca đủ đầu vào, tám ca thiếu dữ liệu bổ sung và một ca kick và 808 tách thời gian. Các số liệu 7 ca bên dưới thuộc lần nghiệm thu cũ.

### Nghe độ hụt khi chuyển stereo sang mono

Tải gói ZIP rồi mở A.wav. Trong đoạn 0,5–1 giây, đổi giữa **Stereo** và **Mono**. Bè 660 Hz của A ngược cực ở hai kênh nên mất đi khi cộng mono. Bè 220 Hz vẫn còn. Nạp B.wav và xác nhận cùng mốc để nghe lại đúng đoạn đó. Bản B giữ cả hai bè khi chuyển mono. Kết quả dự kiến là −6,99 dB ở A và 0 dB ở B.

Ứng dụng lấy trung bình trái và phải theo công thức Mid trong [Fruity Stereo Shaper](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Stereo%20Shaper.htm). Mỗi lượt nghe stereo và mono của một bản dùng chung hệ số phát để giữ chênh lệch. Vòng lặp A/B giữa hai bản xuất có thể cân loudness riêng.

Máy đo so RMS mono với RMS gộp hai kênh trong từng đoạn 0,5 giây, kể cả đoạn kết thúc ở mẫu cuối. Bỏ qua đoạn dưới −60 dBFS RMS hoặc dưới 5% RMS lớn nhất trong các đoạn. Tỷ lệ thấp nhất xác định mốc nghe của A. B được đo ở đúng mốc đó khi đủ tín hiệu. Pan lệch hoặc hiệu ứng tạo chiều rộng cũng có thể làm thay đổi mức. Bypass từng hiệu ứng rồi so lại cả bản phối. Thử kiểm tra riêng phần trầm theo gợi ý về Bass Mono trong [Ableton Utility](https://www.ableton.com/en/manual/live-audio-effect-reference/#utility).

### Kiểm tra đỉnh và độ động của bản master

Chỉ cần WAV A. Mở bài mastering, tải ZIP rồi nghe A ở mức nhỏ. Ứng dụng chọn tối đa hai giây quanh đỉnh nội suy lớn nhất. Với mẫu A, đỉnh mẫu khoảng −2,03 dBFS và đỉnh nội suy khoảng +1,00 dBFS ở 1,1 giây. Nạp B và xác nhận cùng điểm đầu để so đầu âm. Bảng dùng WAV gốc, còn bộ phát A/B cân mức khi đo được loudness ở cả hai bản. Hai bản có thể đạt đỉnh ở các mốc khác nhau.

Thử thay đổi GAIN trên trang LIMIT theo [hướng dẫn Fruity Limiter](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Limiter.htm), xuất lại cùng vùng và so ở mức nghe tương đương. Crest là chênh lệch đỉnh mẫu và RMS toàn tệp. Đỉnh nội suy 4× chỉ là ước lượng. Hãy đối chiếu bằng máy đo true peak độc lập trước khi giao tệp. [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) là tài liệu tham khảo về phép đo. Các phép thử này chưa xác nhận ứng dụng đạt chuẩn hay kết luận bản xuất có méo nghe được.

### Đối chiếu giai điệu đơn âm với MIDI

Tải ZIP của bài giai điệu. Chọn A.wav, reference.mid và solo.wav. Kiểm tra bè MIDI và xác nhận các tệp cùng mốc. Trong mẫu, nốt MIDI 69 dài từ 2,25 đến 4,25 giây. Nghe luân phiên stem và nốt đích trước khi chọn B.wav và B-solo.wav để đo lại. Độ lệch dự kiến đi từ khoảng +100 cent đến gần 0 cent.

Ứng dụng chọn nốt có trị tuyệt đối của độ lệch trung vị lớn nhất. Chỉ xét nốt MIDI 36–83 nằm trọn trong stem, có ít nhất 5 khung và số khung nhận ra tương ứng tối thiểu nửa thời lượng nốt ở bước 32 ms. B được đo tại cùng nốt, cùng mốc. Mức lệch có thể do luyến, vibrato, nhận nhầm quãng tám hoặc MIDI không cùng thời gian. Kiểm tra mốc đầu và cuối trong Piano roll, nghe lại cả câu rồi ghi lý do chọn bản. Kết quả chỉ mô tả cao độ so với nốt đích.

Giữ tệp gốc để duyệt độc lập. Ứng dụng kiểm tra SHA-256 của MIDI và WAV, lưu nhãn bè đã chọn và số đo trong ca. Phần duyệt cho phép tải lại MIDI đã đối chiếu để mở trong DAW.

### Đo lại sau khi chỉnh

Khi A đã có đoạn nghe, tải B.wav và xác nhận hai bản cùng mốc bắt đầu. Chọn **Đo lại stem B tại mốc A**, nạp các tệp có tiền tố B- trong ZIP vào đúng vai trò rồi xác nhận chúng cùng vùng xuất với B. Với bản thu riêng, giữ nguyên mốc thời gian của câu nhạc. Nếu đã cắt hoặc dời câu, vị trí này có thể trỏ tới nội dung khác.

Mẫu vocal có mức tương đối đi từ −6,02 đến −7,96 dB. Mẫu đàn có nốt ngoài cùng cách nhau 7 rồi 16 bán âm. Nghe cùng một đoạn trước khi quyết định giữ bản nào. Nếu không đủ tín hiệu tại mốc A, ứng dụng sẽ báo thiếu dữ liệu. Số đo và SHA-256 của stem B nằm trong revision.stem_recheck khi lưu thành công. Mở **Lịch sử dự án** và bật **Hiện cả bài thực hành tổng hợp** để xem lại mẫu. Tệp WAV do bạn giữ riêng.

## M5 · Học tiếp qua phiên mới

Chọn **Lịch sử dự án**, chọn dự án và lượt chấm để xem mục tiêu, đề xuất, lựa chọn và phản tư. Với lựa chọn chưa nghe rõ, ứng dụng đề nghị kiểm tra lại cùng đoạn. **Nghe lại cặp WAV gốc** kiểm tra SHA-256 từng tệp trước khi mở trình phát. Chỉ những lượt đã xác nhận căn mốc mới phát đồng bộ. Tệp sao lưu SQLite bao gồm ca và lịch sử duyệt, phần WAV gốc do người học giữ riêng.

## M3 và M4 · Báo cáo và tra cứu

Mở **Duyệt nhận xét → Báo cáo pilot**. Mỗi nhóm đầu vào tính riêng bài gốc và take, một bài có thể góp mặt ở nhiều nhóm. Chỉ phiếu đã đối chiếu mới được tính vào năm tiêu chí. Các câu trả lời chưa thể kiểm tra được loại khỏi mẫu số. Báo cáo dùng đánh giá mới nhất của từng mã, giữ phiên bản cũ trong lịch sử. Bật tùy chọn ca tổng hợp để thử với dữ liệu mẫu.

### Quan sát áp dụng hướng dẫn trong FL Studio

1. Người duyệt nghe độc lập bản A và đánh dấu đoạn cần nghe trước khi đọc gợi ý. Nếu chưa xác định được đoạn, để trống cả hai mốc.
2. Sau khi lưu phiếu nghe, đánh giá tính khả thi của thao tác. Nếu chỉ đọc hướng dẫn, giữ **Chưa quan sát** và để trống ô quan sát.
3. Khi có dự án được phép sử dụng, để người học thử thao tác trên bản sao. Giữ cùng vùng xuất, nghe A/B ở mức phát tương đương và ghi bước đã làm, trợ giúp cần thiết hoặc điểm dừng. Không ghi thông tin cá nhân. Chọn **Tự làm được**, **Làm được khi có trợ giúp** hoặc **Chưa làm được** rồi lưu đối chiếu.
4. Mở **Báo cáo pilot** và đối chiếu lại số phiếu với nhật ký. Mỗi người duyệt đóng góp kết quả mới nhất cho từng ca. Nếu nhiều người cùng quan sát một buổi, số phiếu có thể lớn hơn số lượt thử độc lập. Để kiểm tra khả năng áp dụng lại, cho người học thực hiện trên một bài khác ở phiên sau.

**Tự làm / đã thử** loại các phiếu chưa quan sát, kể cả phiếu cũ. **Trung vị giao / hợp** tính trên các phiếu có cả đoạn người duyệt và đoạn ứng dụng chọn. Chẳng hạn, hai đoạn 0,5–1,5 giây và 1–2 giây trùng nhau 0,5 giây trên tổng 1,5 giây, cho tỷ lệ 0,333. Đoạn rời nhau tính 0. Thiếu một đoạn thì bỏ qua. Hai đoạn trùng nhau chưa chứng minh góp ý đúng về âm nhạc.

**Tải báo cáo tổng hợp JSON** xuất cùng cấu trúc với lệnh report bên dưới. Tệp tổng hợp không chứa mã người duyệt, tên dự án hoặc ghi chú quan sát. Gói phiếu JSONL có lịch sử đầy đủ, gồm ghi chú quan sát. Ca tổng hợp mặc định bị loại khỏi báo cáo.

Để gom nhiều phiếu vào thư viện pilot, chọn các gói JSONL trong **Duyệt nhận xét → Nhập phiếu từ máy khác**. Có thể chạy cùng quy trình bằng lệnh bên dưới. Nếu một gói lỗi hoặc mâu thuẫn với lịch sử, toàn bộ lượt nhập bị hủy. Nhập lại gói cũ giữ nguyên số phiếu. Một ca chỉ được tính là có hai phiếu khi ít nhất hai mã đã hoàn tất đối chiếu trên chính ca đó. Các take của cùng bài chỉ đếm một lần ở cột bài gốc trong từng nhóm.

```powershell
.\.venv\Scripts\python -m coach.grading_reviews --db .local-grading/pilot.sqlite3 import .local-grading/nguoi-a.jsonl .local-grading/nguoi-b.jsonl
.\.venv\Scripts\python -m coach.grading_reviews --db .local-grading/pilot.sqlite3 report --out .local-grading/pilot-report.json
```

Lệnh báo cáo đọc bản chụp SQLite, mặc định lọc ca tổng hợp và chỉ xuất số liệu theo nhóm, không kèm mã người duyệt hoặc ghi chú. Thêm `--include-synthetic` để kiểm tra bằng fixture. Giữ WAV gốc riêng trên máy theo quyền đã thỏa thuận.

Trong **Chấm bài sản xuất → Tra cứu tài liệu trên máy**, nhập từ khóa có dấu hoặc không dấu trước khi nộp WAV. Chỉ mục FTS5 v2 chuẩn hóa dấu trước khi mở rộng cụm từ, lọc bớt từ thông dụng và bỏ kết quả chỉ khớp một từ rời trong ghi chú. Xem các ID nguồn đích trong `test_vietnamese_retrieval_regressions`. Chưa có bộ câu hỏi do người học cung cấp và producer đánh giá độc lập.

## M2 · Chọn đoạn và so A/B

Đánh dấu verse và chorus bằng cách kéo trên dạng sóng rồi nhấn nút gán vùng tương ứng, hoặc nhập thời gian theo giây. Sau khi nạp B, chỉ xác nhận cùng mốc đầu nếu hai take đã căn. Vòng lặp dùng vùng có bằng chứng. Với vùng dài hơn 8 giây, kéo thanh trượt để chọn phần cần nghe. Nếu B bị cắt mất phần cuối của vùng, xuất lại cùng vùng Playlist. Lựa chọn giữ A, chọn B hoặc chưa nghe rõ khác biệt đi kèm lý do được lưu với ca và hiển thị lại trong lịch sử. Đổi file, mốc hoặc grid sẽ yêu cầu xác nhận lại cặp so sánh.

## M1 · Duyệt độc lập

Trong **Duyệt nhận xét**, chọn một trong ba ca mẫu có WAV và stem được tạo tại chỗ, hoặc chọn ca đã lưu rồi nạp đúng WAV gốc của từng bè. Ứng dụng so SHA-256 với lần chấm. Mỗi người dùng một mã riêng. Mã này giúp tách phiếu trên máy dùng chung và không xác thực danh tính. Khi cần nghe độc lập, tránh mở lịch sử gia sư trước khi ghi phiếu.

1. Nghe A theo mục tiêu, chọn nhãn và nhập đoạn nghe nếu định vị được. Ghi bằng chứng, giới hạn và cách kiểm tra trong FL Studio. Lưu phiếu để mở nhận xét máy.
2. Đọc nguồn và đối chiếu năm tiêu chí. Chọn kết luận, ghi lý do và phương án khác nếu có. Các lần sửa tạo phiên bản mới. Phiếu nghe ban đầu được giữ nguyên. Tổng hợp so nhãn và kết luận mới nhất của từng mã đã hoàn tất, hiển thị riêng phân bố từng tiêu chí.
3. Nút **Xuất ca và phiếu duyệt** tạo gói JSONL một ca nháp local, gồm lịch sử các mã, dấu vân tay tệp và quyền. Chọn **Nhập phiếu từ máy khác** để ghép các lịch sử tương thích. Nếu cùng mã có hai phiên bản mâu thuẫn, toàn bộ lần nhập bị hủy. Gói này khác JSONL dùng cho lệnh train. Người phụ trách cần duyệt nhãn cuối và đối chiếu quyền trước khi xuất dữ liệu huấn luyện. Thu hồi quyền trên máy chỉ ảnh hưởng các lần xuất tiếp theo từ thư viện đó.

Ca tổng hợp được ghi vào thư viện khi lưu phiếu đầu tiên. Khi xóa thư viện trong cài đặt, các phiếu và ca chấm được xóa cùng nhau.

## M0 · Mốc đối chiếu ngày 16/12/2026

Đã giải nén snapshot sạch từ Git `127b18a36eb5eeb53c6914e56e4fd0ad55ef84c7`, chạy 77 test và dựng lại 7 ca từ 4 bài gốc tổng hợp. Trên Windows x64, Python 3.11.9, SQLite 3.45.1 FTS5, Streamlit 1.46.1, NumPy 2.2.6, SciPy 1.15.3 và SoundFile 0.13.1, SHA-256 của JSONL trùng với bản nghiệm thu ngày 14/12. Dùng lệnh dựng fixture bên dưới và `Get-FileHash` để đối chiếu trên cùng môi trường. Khi khác hệ điều hành, đối chiếu thêm mốc nghe, số đo trong sai số của test và ID nguồn vì ký tự xuống dòng hoặc phép tính dấu phẩy động có thể khác.

| Thành phần | Mốc đối chiếu |
|---|---|
| Schema, analyzer và rubric | Schema 1, coach.audio+grading/1, arrangement, pocket, lowend tại commit trên, luật local và FTS5, không gọi model |
| grading_sources.tsv · 22 nguồn | `C1306DF7F5FB2A020B792575AB5A7147516F8AD8C7A3FF94F9ACE374ABCCC506` |
| JSONL · 7 ca test | `A8DF812C7C0AC0918FD58972540122CC4B602779C10903B2D39E0D0CDEB5D11B` |

### Ma trận thu bài pilot

Mỗi nhóm có ba vị trí dự kiến cho ba bài gốc khác nhau, gồm một bài đã ổn, một bài có vấn đề định vị được và một bài có nhiều cách xử lý hợp lý. Từ mỗi bài có thể tạo thêm ca chỉ có mix để kiểm tra từ chối. Mỗi hàng cần ít nhất một bài được hai người nghe độc lập. Chủ audio phụ trách xác nhận quyền đánh giá, người phụ trách dự án ghi ID gốc, producer duyệt nhận xét. Các vai trò này đang chờ người tham gia.

| Nhóm và kỹ năng | Đầu vào cần thu | Ca tổng hợp nháp đủ ngữ cảnh / chỉ mix | Bài thật đã duyệt / dự kiến | Quyền và người duyệt |
|---|---|---|---|---|
| Pop có vocal, ưu tiên V-Pop · arrangement | WAV, marker verse và chorus | 0 / 0 | 0 / 3 | Chờ chủ audio và producer |
| Pop ballad · arrangement | WAV, marker verse và chorus | 1 / 1 | 0 / 3 | Chờ chủ audio và producer |
| Contemporary hoặc Pop R&B · pocket | WAV, stem phách đen căn cùng mốc, BPM và gốc grid | 1 / 1 | 0 / 3 | Chờ chủ audio và producer |
| Melodic trap · lowend | WAV, kick và 808 cùng vùng xuất | 2 / 1 | 0 / 3 | Chờ chủ audio và producer |

Mở **Chấm bài sản xuất** trong thanh bên, chọn nhiều nhãn thể loại nếu cần rồi chọn một kỹ năng và mô tả mục tiêu. Tải WAV A. Đọc điểm nên giữ, nghe đoạn trích và thử đúng một thay đổi trong FL Studio. Tải WAV B, xác nhận hai take có chung mốc đầu để chuyển A/B trên cùng đồng hồ. Trình phát riêng giữ mức gốc. Vòng lặp cân loudness khi đo được LUFS cho cả hai bản. Ghi quyết định nghe rồi lưu hoặc tải JSONL. Có thể mở lại ca đã lưu qua phiên mới. Muốn phát lại ở phiên mới cần chọn lại WAV.

DSP xử lý mẫu audio trên máy. Luật kết hợp số đo, bằng chứng do người học xác nhận và ghi chú được truy hồi. Ollama là tùy chọn để chọn một lời giải thích đã có cho câu hỏi tiếp nối. Model nhận câu hỏi, mục tiêu, số đo và ghi chú khi bấm gửi. Ca chấm, kể cả phản hồi không dùng model, bắt đầu ở trạng thái nháp.

## Bộ nguồn

Danh mục `coach/grading_sources.tsv` chứa 22 URL gốc và mục đã kiểm tra, bao gồm 6 mục arrangement, 4 pocket, 7 low end, 3 vocal và 2 voicing. Các mục vocal và voicing dùng để tra cứu và chuẩn bị rubric tương lai. Ví dụ của Dixon và Reitzas có vocal Pop/R&B. Ví dụ của Palladino cho phép bàn về vị trí sau phách. Với Trap, Shimazu đối chiếu cách đi bass còn Potila bàn về cân mức. Tài liệu Image-Line cung cấp thao tác trong DAW.

Mỗi dòng là một đoạn theo chủ đề. Khi thêm đoạn trong cùng tài liệu, giữ ID và URL, thay mục, chuỗi định vị và ghi chú tự viết. Ghi chú nêu điều đáng nghe hoặc thử, cũng là lý do chọn mục đó. Git lưu lịch sử tuyển chọn. Ca đã lưu giữ snapshot trích dẫn của lần chấm. Với mục đổi tên, giữ mục lịch sử còn được ca cũ dẫn chiếu. Nguồn bên ngoài có quyền chưa xác nhận chỉ có đường dẫn, metadata và ghi chú tự viết. Các trường quyền tách việc tra cứu ghi chú khỏi quyền dùng nội dung gốc cho huấn luyện và phân phối. Bộ nhập chỉ nhận các cột đã khai báo. Không chép văn bản, transcript hoặc media vào cột ghi chú.

SQLite FTS5 giữ chỉ mục dẫn về từng đoạn. Truy vấn chuẩn hóa dấu, mở rộng một số cụm Việt–Anh, lọc kỹ năng và ưu tiên hai tác giả khi có kết quả. Ba truy vấn hồi quy là “điệp khúc”, “sau nhịp”, “đuôi bass”. Tập nhỏ này chưa đo được recall trên mọi cách diễn đạt. TikTok và Facebook chặn công cụ qua robots.txt. Các video YouTube tìm được và một số bài Sound On Sound không mở được trực tiếp trong lần kiểm tra này, nên không tính vào 22 nguồn.

## Dữ liệu và lệnh tái lập

Chạy từ gốc repo trong môi trường Python 3.11 của dự án. Thư mục `.local-grading` được Git bỏ qua. Các lệnh xuất tạo tệp mới để tránh ghi đè bản đã duyệt.

```powershell
New-Item -ItemType Directory -Force .local-grading | Out-Null
.\.venv\Scripts\python -m coach.grade_cases index
.\.venv\Scripts\python -m coach.grade_cases search --query "sau nhịp" --skill pocket
.\.venv\Scripts\python -m coach.grading_examples .local-grading/evaluation.jsonl
.\.venv\Scripts\python -m coach.grade_cases validate --input .local-grading/evaluation.jsonl
.\.venv\Scripts\python -m coach.grade_cases coverage --input .local-grading/evaluation.jsonl
.\.venv\Scripts\python -m coach.grade_cases export --input .local-grading/evaluation.jsonl --out .local-grading/training.jsonl
```

Không truyền `--input` để đọc các ca đã lưu trong SQLite. Dùng `--db` để chỉ định bản sao thư viện. Schema 1 lưu ID bài gốc, dự án, take, mục tiêu, rubric, ngữ cảnh đầu vào, dấu vân tay từng tệp, phiên bản analyzer, số đo, mốc nghe, nguồn và phản hồi. Nếu có bản B, ca lưu SHA-256, số đo, thông tin căn mốc và phản tư. Audio không được ghi vào SQLite.

Người duyệt có thể xuất JSONL từ UI, nghe audio được cấp phép, sửa nhận xét trong bản sao rồi điền `reviewers`, `review` (`approved` hoặc `disputed`) và `agreement` (điểm đồng thuận hoặc lý do hai người chọn khác nhau). Lưu lựa chọn thay thế và lý do trong `reflection`. Ghi `rights=training-authorized` cùng căn cứ ở `rights_basis` khi có quyền cho dữ liệu đó. Export huấn luyện chỉ nhận ca đã duyệt có căn cứ quyền và giữ ID, URL, mục tài liệu cho nguồn. Mặc định lệnh xuất chỉ lấy train. Dùng `--split validation` hoặc `--split test` để xuất riêng từng tập. Bộ fixture đánh giá nằm toàn bộ ở test. Với 7 ca nháp, kết quả export huấn luyện là 0 dòng.

Hash ID bài gốc quyết định train, validation hoặc test. Cùng dự án phải cùng bài gốc. Validator kiểm tra khóa dự án/take, trích dẫn, mốc nghe, split và SHA-256 trên cả A, B và stem. Remix hoặc audio được mã hóa lại cần được gán đúng ID bài gốc khi nhập. SHA-256 chỉ phát hiện bản trùng ở mức byte. Khi thêm dữ liệu, chạy validate trên **toàn bộ** ca trước khi tách tập.

## Kết quả kiểm tra ban đầu

| Ca tổng hợp | Bằng chứng và vị trí | Giới hạn và kiểm tra B |
|---|---|---|
| Pop ballad, mix stereo và hai marker | Verse 0–1 s có RMS 0,0707 FS. Chorus 1–2 s có RMS 0,1414 FS. | RMS mô tả độ lớn. Nghe chuyển tiếp sau khi giảm lớp đệm trước chorus. Xác nhận lại marker trước khi so RMS B. |
| Pop R&B, mix và bè phách đen đã căn, 120 BPM, mốc 0 s | Bốn attack ước lượng, trung vị +30 ms so với phách. | Cửa sổ dò 10 ms. Thử một vị trí gần phách hơn trong Piano roll, nghe cùng click rồi tắt click. Chơi trễ có thể hợp ý đồ. |
| Melodic trap, mix và hai stem cùng vùng xuất | Kick và 808 cùng tập trung ở 20–60 Hz từ 0,50 đến 1,00 s. | Chưa xác định được masking. Hạ riêng mức 808, nghe attack của kick trên A/B đã cân mức. |
| Ba ca chỉ có mix | Mỗi ca chỉ ra marker, grid hoặc stem còn thiếu. Cả ba không gắn mốc nghe. | Bổ sung đúng đầu vào; một WAV stereo không đủ để quy lỗi cho một bè cụ thể. |
| Trap có khoảng trống đã biết | Hai stem có năng lượng dải trầm nhưng phát lệch nhau theo thời gian. Không gắn cờ chồng dải. | Nghe phiên bản hiện tại trước khi quyết định chỉnh. |

Ba ca đủ ngữ cảnh khớp vị trí đã tạo. Cả ba ca thiếu ngữ cảnh từ chối phán đoán đúng tiêu chí. Ca âm tính không bị báo lỗi chồng dải. Kiểm thử riêng loại trường hợp hai stem chỉ trùng dải cao. Các ca kiểm tra trích dẫn có ID, URL, mục thật và thao tác trong DAW; chưa có điểm chuyên gia cho tính phù hợp hoặc mức dễ thực hiện của lời khuyên. Khi có bài thật, người duyệt ghi riêng vị trí đúng/sai, bằng chứng có hỗ trợ nhận xét, đoạn nguồn có hỗ trợ nguyên tắc, thao tác thực hiện được và có bắt lỗi vô cớ hay không. Giữ nguyên các ý kiến bất đồng khi cả hai cách xử lý đều hợp mục tiêu.

Ba luồng chính đi qua Streamlit AppTest với WAV stereo tự sinh, bản B, lưu SQLite và tạo nút xuất. Edge headless trên Windows đã tải và phát WAV thật, đo đầu ra A/B 440/880 Hz, mở trang chấm, tải hai WAV, kiểm tra chiều rộng 390 px và Tab trong trình phát. Chưa có buổi nghe trên loa/tai nghe với người học hoặc người duyệt.

## Kiểm tra truy xuất với câu hỏi độc lập

Trong **Duyệt nhận xét → Đánh giá truy xuất nguồn**, mở danh mục ID và section. Người duyệt gán mục chấp nhận cho từng câu trước khi xem kết quả. Dùng CSV UTF-8 có dòng đầu `question,source_id,section`. Có thể lặp câu với nhiều mục chấp nhận. Để trống hai cột cuối khi kho hiện tại thiếu nguồn phù hợp. Trang chấm tối đa 200 câu khác nhau, hiển thị thứ hạng theo đúng mục và đếm riêng câu ngoài phạm vi. Dùng tập dành riêng cho nghiệm thu; ghi ngày và phiên bản mã khi đối chiếu kết quả giữa các lần chạy.

### Kiểm tra tìm kiếm tiếng Việt và tiếng Anh

Tải **mẫu câu hỏi CSV** và **danh mục nguồn CSV** từ màn hình đánh giá. Giữ nguyên ID và tên mục. Một ID có thể có nhiều mục. Ví dụ, nguồn `live-instruments` có mục Operator và Simpler. Người duyệt chọn đúng mục trước khi xem kết quả. Giữ riêng một bộ câu hỏi mới để nghiệm thu sau khi điều chỉnh thuật toán.

Bộ lọc **Chỉ xem câu cần kiểm tra lại** hiện câu có nguồn đúng ở hạng hai hoặc ba, câu không tìm được nguồn đúng và câu ngoài phạm vi nhưng vẫn nhận được kết quả. Các tỷ lệ phía trên và JSON luôn tính trên toàn bộ câu hỏi khác nhau trong tệp. Trong JSON, `missed` đếm câu có nhãn nhưng không tìm được mục đúng trong ba kết quả đầu. `unexpected_results` đếm câu ngoài phạm vi vẫn trả về tài liệu. Giữ tệp CSV gốc riêng để chạy lại cùng bộ câu hỏi.

Chỉ mục FTS5 phiên bản 3 bổ sung cụm từ tương đương cho thuật ngữ sản xuất nhạc. Tra cứu tự do ưu tiên từ trùng tên, mục và chủ đề tài liệu. Việc cập nhật tự động dựng lại chỉ mục tìm kiếm khi mở kho. Những lượt chấm đã lưu vẫn giữ nguồn của lần chấm đó.
