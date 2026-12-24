# Tự làm nhạc trên Windows

## Bắt đầu

Sau khi cài các phụ thuộc V2, chạy trong PowerShell từ thư mục dự án. Dừng phiên bản máy chủ cũ sau khi lưu nội dung đang làm nếu nó đang chiếm cổng.

```powershell
npm.cmd --prefix frontend run build
$env:DAW_DISABLE_LOCAL_MODEL="1"
$env:DAW_RETRIEVAL="fts"
.\start-v2.cmd
```

Vào [Hôm nay](http://127.0.0.1:8765/today) → **Tự làm nhạc** hoặc [mở mục lục](http://127.0.0.1:8765/learn/self). Chỉ dùng địa chỉ loopback. Không cần cài Ollama, tải mô hình hay tạo kho vector. Có thể tắt mạng ngoài sau khi cài và build. Để thử riêng, dùng `.\start-v2.cmd --test` và mở http://127.0.0.1:4173/learn/self. Thư viện này biến mất khi máy chủ dừng. Nếu muốn thử khởi động lại, đặt `$env:DAW_LIBRARY` trỏ tới đường dẫn SQLite mới trong thư mục thử riêng trước khi chạy bản thường.

### Ba lối vào để thực hành

- [A · Z01.08](http://127.0.0.1:8765/learn/self/Z01.08). Chuẩn bị WAV có quyền sử dụng. Hạ mức, phát trong Song và chọn điều quan sát được. Ghi mốc, đường tín hiệu và cách tìm lỗi. Nộp WAV sau khi đã tự đóng mở. Nếu chưa biết dùng phần mềm, có thể bắt đầu tại [Z01.01](http://127.0.0.1:8765/learn/self/Z01.01).
- [B · P02.06](http://127.0.0.1:8765/learn/self/P02.06). Chuẩn bị loop tám ô do mình viết. Ghi nơi nghe trước khi chọn WAV. Giữ tempo và vùng xuất, chỉ thay vị trí hoặc đuôi một nốt bass. Nghe riêng, nghe ghép rồi nghe toàn bài, cân mức bằng tai. Có thể chọn MIDI hai bản ở mục so đầu nốt. Giữ A, B hoặc phương án khác và giải thích.
- [C · A01.10](http://127.0.0.1:8765/learn/self/A01.10). Giữ một đoạn lead có quyền dùng. Nộp hai bản đệm và ghi hai mốc. Sau lượt đầu nhận phản hồi mô phỏng rồi thử C. Thử mono, bỏ lớp, ghi cách xử lý điểm căng và mức rõ của giọng. Ghi cả cái giá của phương án chọn.

Nhập tên hồ sơ và dự án rồi chọn **Mở sổ trên máy**. Có thể dùng cùng tên với Làm bài nhạc đầu tiên. Từ mục lục có thể làm chẩn đoán, chọn thẳng kỹ năng hoặc lọc theo mục tiêu, phong cách, thiết bị và thời gian. Khi lọc một phong cách, ba bài P01.01, A08.02 và A08.10 cho ba đề nghe, đổi cách phối và tự sản xuất. Có thể giữ hướng tự chọn. Không biến thể loại thành một khuôn cho mọi bài.

### Tự kiểm

1. Chọn một mục tiêu và lưu bản riêng trong FL Studio. Ghi điều dự đoán, mốc nghe và điều muốn bác bỏ trước khi đo. Nếu đang tìm lỗi phức tạp, ghi hai khả năng và cách tách chúng.
2. Lưu điểm đọc hoặc **Lưu nháp** trước khi rời. Lần mở gợi ý ghi ngay mức hỗ trợ cao nhất vào sổ, phần ghi chú đang sửa vẫn phải lưu riêng. Chọn **Hủy sửa** để về bản đã lưu. Xung đột hai tab giữ bản đã ghi và cho phép chép lại phần chưa lưu.
3. Chọn WAV để đo trên máy nếu bài yêu cầu. Không có tự ghi âm hay tự phát. **So cùng mốc** đổi bản tại thời gian đang phát. Điều chỉnh mức nghe trước khi so. Khi nghe mù, dùng [So sánh ABX](http://127.0.0.1:8765/studio/compare) và chốt đủ tám lượt trước khi mở đối chiếu và phát lại.
4. Nộp bản, ghi lựa chọn, điều nghe được, thử sửa, mức chắc chắn và tự đối chiếu sáu tiêu chí. Nếu thiếu dữ liệu, lưu nháp rồi làm tiếp. Lượt có gợi ý vẫn tự kiểm được. Không cộng điểm thành thạo.
5. Chọn **Làm đề mới**. Thay vật liệu, bối cảnh hoặc điều kiện theo đề, dùng bản lưu mới. Sổ tách mức hỗ trợ theo lượt và đối chiếu dấu nhận diện mẫu âm. Đổi tên một tệp không tạo lần độc lập. Đổi dấu nhận diện không tự chứng minh học viên tự làm. [Lịch học](http://127.0.0.1:8765/progress/calendar) dùng sổ gần nhất và lịch UTC+7. Sau 48 giờ làm lại độc lập, sau một tuần thử trong bối cảnh khác. Có thể luyện ngay.
6. Tại Z02.10, F05.10, P07.10, I08.10, A08.10 và R05.10 lập hồ sơ sản phẩm theo cấp. Ở R05.10 nộp bản đầu để nhận thay đổi yêu cầu, sửa và lập bảng kê giao lại. Phiên bản, nguồn, credit và việc phục hồi là thông tin người học ghi. Không tự xác nhận tệp bên ngoài hay tự giao cho bên thứ ba.

## Dữ liệu và phục hồi

- Thư viện mặc định là `.local-grading/v2/preview.sqlite3` hoặc đường dẫn `DAW_LIBRARY`. Tiến độ kỹ năng cũ cùng xác nhận của người thật vẫn ở thư viện đó. Xác nhận cũ chỉ hiện trên kỹ năng tương ứng. Không trao thêm khi mở bài, bỏ qua hoặc tự chấm.
- Sổ nằm cạnh thư viện, thêm đuôi `.songs.sqlite3`. Bảng `songs_v1` giữ lịch sử bài nhạc cũ. Bảng `self_v1` thêm các bản lưu theo hồ sơ, tên dự án và ID bài. Thời gian ghi theo UTC. Sổ lưu thông tin đã nhập, dấu nhận diện và kết quả đo, không giữ byte WAV hay MIDI. Khi mở lại chọn đúng tệp riêng nếu muốn nghe. Kết quả cũ được ghi nhãn. Thư mục project, plugin và nguồn ngoài phải tự nằm trong gói lưu do bạn quản lý.
- Trình duyệt giữ tên sổ gần nhất, bài tiếp tục và lịch ôn MIDI bốn ô. Trong bài bốn ô chọn **Ôn lại số đo đã lưu → Sao lưu lịch ôn** để tải JSON. Dùng **Phục hồi lịch ôn của bài này** với cùng hồ sơ, dự án và phong cách để gộp. Tệp khác sổ hoặc vượt 12 dòng sau gộp sẽ bị từ chối. Lịch 48 giờ được tính lại từ sổ tự học, không mất khi xóa điểm tiếp tục.
- Bản sao SQLite qua giao diện thư viện chỉ chứa cơ sở chính. Muốn chuyển cả sổ, lưu nháp, dừng máy chủ, sao chép cả hai tệp SQLite từ một trạng thái đã đóng và sao lưu JSON như trên. Nếu còn tệp WAL, dùng SQLite backup cho từng cơ sở khi ứng dụng đã ngừng ghi. Phục hồi vào thư mục riêng, giữ hậu tố sổ tương ứng với tên cơ sở chính mới. Trỏ `DAW_LIBRARY` tới bản sao, mở đúng cặp tên, kiểm tiến độ cũ, bản đầu, bản cuối và lịch trước khi dùng. Không chép đè dữ liệu gốc.

## Phạm vi đo

Ở bài hi-hat bốn ô 4/4, 120 BPM, PPQ chuẩn hóa 480, chỉ ghép nốt 42 kênh 10. Ghép một–một xuyên vạch, tối đa số cặp rồi tối thiểu tổng lệch tuyệt đối. Nếu hòa ưu tiên ghép ở đầu, sau đó thiếu rồi thừa. Cửa sổ ±60 tick, dung sai đúng lưới 0. Tính theo ô đích, nhát thêm theo ô thực. Dòng lưới cũ vẫn là số vị trí khác nhau cùng nhát trùng. Đổi một tick nay là một nhát. Độ lệch dương là trễ, âm là sớm. Làm tròn khi chuẩn hóa có thể tới nửa tick.

Bài B dùng cặp MIDI 0 hoặc 1, 4/4 từ mốc 0, tối đa tám ô, 64 track, 256 nốt, 512 KiB mỗi bản. Chỉ giữ kick 36 kênh 10 và bass kênh 2. Giữ vị trí và độ dài kick làm mốc, đo B trừ A theo từng nốt bass cùng cao độ trên PPQ chung. Cửa sổ ±1/8 phách, báo mọi thay đổi, không coi sát lưới là tốt hơn. Công thức ms bằng số tick lệch nhân 60000 chia BPM và PPQ. File phải có tempo cố định, không suy tempo từ WAV. Nốt ngoài cửa sổ có thể thành một thiếu và một thừa. Độ dài lệnh chưa nói được độ ngân âm thực. Sổ nhận WAV và WAVEX dài tối đa 5 phút. Phép đo WAV kiểm đỉnh mẫu, thời lượng và tần số lấy mẫu, không chấm thẩm mỹ hoặc xác minh trạng thái DAW.

Xem [kiểm kê và ánh xạ](BASE.md), [trạng thái từng học phần](STATUS.md) và [phiếu thao tác cùng thử nghiệm tự nguyện](TRIAL.md).
