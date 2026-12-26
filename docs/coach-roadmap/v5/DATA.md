# Nguồn bài và cách ly 5.3

Chạy trong PowerShell ở thư mục gốc, dùng môi trường ứng dụng độc lập.

```powershell
.venv/Scripts/python -m tools.road40 5.3 intake probe tools.corpus53
.venv/Scripts/python -m tools.road40 5.3 controls probe tools.fixtures53
```

Trong thư mục kết quả của intake, review/records.json kiểm kê theo cặp ID và section, review/queue.json ghi một lý do cho mỗi hàng, manifest.json lưu checksum. Mở review/review.html ngoại tuyến. Thử nghiệm dùng chỉ mục FTS5 trong thư mục riêng có kiểm checksum, cache và rollback. Thu hồi trong bản nhập này chỉ tác động tới chỉ mục cách ly. Không ghi lên thư viện người học.

Lượt review53 có 510 chương với 509 ID, 398 URL và 508 bài tập. Đối chiếu lại ba mục trong hướng dẫn Image-Line về [mốc Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm), [tạo Automation Clip](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_automationclip.htm) và [phạm vi xuất Song](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm). 507 mục khác chưa được đối chiếu lại đợt này. Chưa xác nhận phiên bản FL cụ thể.

374 đề xuất lấy từ các bài tập do Codex soạn sẵn trong dự án, không phải 374 bài mới. 72 FL, 73 hòa âm, 167 sản xuất, 62 mix. 120 mục ngoài phạm vi, 14 cần kiểm tra riêng tư, 2 thiếu nguồn bài tự soạn. Một tác giả và một dự án liên thông nên không thể tạo ba tập độc lập. Chưa đạt phân bổ về sửa bài và hội thoại. Không có dữ liệu học viên. Chưa có quyền train hoặc chuyển đi.

Phiếu quyết định JSON có item, digest từ trang duyệt, role (teacher hoặc owner), reviewer (mã ẩn danh), verdict (accept, reject, revoke), reason, day theo ISO và version 5.3.1. Dùng `.venv/Scripts/python -m tools.corpus53 --folder <đường-dẫn-review> --decision <phiếu.json>`. Ghi nhận theo từng revision. Chấp nhận trên phiếu chưa cấp quyền pháp lý. Thu hồi chặn sử dụng lại, đánh dấu nguồn liên quan và trả về base. Không có adapter đã phát hành. Chưa xuất JSONL.

Ba cặp MIDI/WAV tổng hợp là đối chứng độc lập. Giá trị chờ là bass trễ 25 ms, lực hat chẵn từ 89 xuống 42 và nốt cao nhất từ 60 lên 64. Kiểm tra MIDI đã ghi, thời lượng, biên độ và RMS của WAV. Mỗi cặp cần nghe đảo nhãn để quyết định nghệ thuật. Không tính vào 12 bài pilot.

## Duyệt và chia tập 5.7

Từ môi trường ứng dụng, dùng `python -m tools.train5 prepare --folder <review>`. Thư mục kết quả runs5 mới có schema và decisions.json ghi từng mục, kể cả mục không đạt. Các bước prepare, audit và export đều kiểm lại phiên bản, dấu vết quyền và quyết định. Mã thoát 2 báo thiếu điều kiện, 1 báo lỗi đầu vào. Không dùng số eligible tự ghi trong manifest.

- Chỉ nhập bài soạn riêng đã được phép xử lý vào incoming.jsonl bên cạnh queue.json, mỗi dòng theo example.schema.json, lesson bắt đầu bằng local-. Không nhập tệp học viên, bộ chấm hoặc lịch sử thật. Đặt mã riêng cho tác giả, dự án, bài và nhóm biến thể. Dùng một mã cho cùng một thực thể.
- Quyền riêng từng nguồn chính và phụ nằm trong rights.jsonl theo right.schema.json. Bằng chứng lưu cục bộ dưới proofs với tên SHA-256 của nội dung, thuộc tính digest ràng buộc toàn bộ phiên bản đề xuất. Quyền hiển thị, truy xuất, chuyển và phát hành độc lập. Công cụ chỉ kiểm tra ràng buộc kỹ thuật, cần người thật xác nhận tính hợp lệ của giấy phép.
- Hai người có vai trò teacher và owner phải đánh giá riêng cùng phiên bản. Không cho phép người soạn tự duyệt. Lệnh corpus53 --decision dùng cho cả hai loại bản ghi. Rút quyền có hiệu lực trước khi xuất. Hồ sơ và quyền có thể hết hạn, phải kiểm tra lại trước mỗi lần dùng.
- Tách nhóm liên thông theo tác giả, dự án, họ bài, nguồn, câu hỏi và câu trả lời. Ngưỡng Jaccard 0,8 trên cặp từ liên tiếp hỗ trợ tìm bản gần trùng. Chưa phát hiện được mọi bản diễn đạt lại. Không đủ ba nhóm thì chặn. Tỷ lệ 80/10/10 là mục tiêu. Chỉ xuất train và dev cục bộ, tập test giữ riêng dưới dạng dấu kiểm. Không tự cấp quyền chuyển hoặc phát hành.
- Lượt prepare-x947gw87, audit-afvnaf_x và export-xi5kdb6o đọc 510 dòng. 374 thiếu cả quyền và đánh giá, 14 bị cách ly riêng tư, 120 ngoài phạm vi, 2 thiếu nguồn gốc. Không có JSONL được xuất. Chưa có kiểm thử chấp thuận trên lô thật.

## 23/12 · Lô bổ sung tự soạn trên PC

Câu hỏi và phản hồi trong editor_measure57.tsv và editor_dialogue57.tsv là bản thảo của dự án. Không dùng bản thu học viên hoặc dự án FLP của hãng. tools.editor57 biên dịch 40 nhận xét MIDI và 40 hội thoại hai lượt, cùng tác giả Codex. Các bản MIDI minh họa do ứng dụng tự soạn, xuất trong bộ nhớ, đọc lại bằng mido. Kiểm mốc note_on, note_off, tempo và lực đánh theo kênh rồi đối chiếu giá trị mong đợi ghi riêng. Thời gian tính theo mili giây, làm tròn đến 0,001 ms. Không suy ra âm sắc, clipping hay đẳng cấp người chơi từ vận tốc MIDI.

Lệnh `python -m tools.road40 5.3 original57 probe tools.editor57` tạo thư mục mới. Lượt 20261223-155020-90cf0c-original57 có review/review.html cho 374 bản gốc và review/original.html cho 80 bản mới. Hàng bổ sung nằm riêng trong incoming.jsonl. Phiếu hợp lệ cần đúng mã phiên bản và digest từng hàng, hai người duyệt khác tác giả, bằng chứng quyền còn hạn. Kiểm mã nguồn và tài liệu liên quan trước khi chấp nhận. Các mục mới chưa được con người kiểm. Hệ thống không tự ký.

Lần kiểm prepare-gxao_68k, audit-7y5_5ulw, export-qjt3hazo đều trả mã 2. Trong 590 hàng có 120 ngoài phạm vi, 14 cần kiểm riêng tư, 2 thiếu nguồn gốc. Tổng 454 đề xuất đang cách ly, 0 được duyệt, 0 đủ quyền, 0 đã xuất, 0 dùng train. Mọi hàng chung tác giả nên không thể tách nhóm độc lập. Không nhân bản hay đổi tác giả để tạo split. Các mục FL cũ là ứng viên bài giảng, chưa thể xem là 72 mẫu JSON phân loại ý định đã duyệt.
