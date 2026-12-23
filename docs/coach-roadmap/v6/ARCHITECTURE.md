# Phạm vi PC và khôi phục

## Đường đi của một vòng nhạc

Trong /studio/analyze, yêu cầu và trạng thái vòng trước được gửi riêng. Mỗi lần sửa văn bản hủy request trước và dừng phát. Kết quả cũ không được ghi vào phiên đã hủy. Chỉ số trên giao diện lấy từ Composition. Mỗi bản thử nghe dùng một Score cho cả SMF 480 tick mỗi nốt đen và WAV mono 16 kHz. Cả hai có thời gian dựa trên microsecond mỗi nốt đen làm tròn theo chuẩn tệp MIDI, không nối đuôi sau ô cuối. Mỗi hợp âm bắt đầu đúng đầu ô. B chỉ rút ngắn từng nốt, cùng RMS với A. Mẫu tối đa 16 ô và 32 giây. Đối chiếu bằng tests/test_revision571.py. Tín hiệu tổng hợp chưa thể hiện chất giọng hay cách chơi của học viên.

Nhịp vòng là 4/4. Giá trị ngoài 40–220 BPM và 1–128 ô cần hỏi lại. Thay đổi có nguồn không khớp với bản hiện có cần làm rõ. Tên giọng, độ dài, nhịp độ và thể loại được đối chiếu theo trường. Tắt model vẫn dùng được bộ đọc tiếng Việt. Quyền dùng nguồn được kiểm sau khi tạo ví dụ.

## Kiểm thử và khôi phục

Mở PowerShell ở gốc dự án. Dùng npm.cmd trên máy không cho chạy npm.ps1. Để chạy ứng dụng dùng .\start-v2.cmd và mở http://127.0.0.1:8765/studio/analyze. Bản 5.7.1 không đổi cấu trúc SQLite của học viên. Muốn thử bản cũ ở thư mục tách biệt, dùng git worktree add --detach "..\DAW rollback 054f5ea" 054f5ea rồi chạy install.cmd và start-v2.cmd trong bản đó với DAW_LIBRARY trỏ tới bản sao thư viện riêng, khi không dùng cùng cổng. Không chép đè cơ sở dữ liệu học viên. Chỉ dừng tiến trình thử của mình.

```powershell
$env:CUDA_VISIBLE_DEVICES='-1'
$env:PC_WORKERS='1'
$env:PYTHONHASHSEED='0'
$env:DAW_RETRIEVAL='fts'
$py='.venv\Scripts\python.exe'
& $py -m tools.road40 5.7.1 verify catalog,python tests/test_revision571.py tests/test_dialogue36.py
& $py -m tools.road40 5.7.1 build web,diff
& $py -m tools.road40 5.7.1 loop edge revision571 music52
& $py -m tools.road40 5.7.1 preview probe tools.preview40
```

Mỗi lệnh tạo vùng riêng trong .local-grading/road40. Kiểm mã thoát từng lệnh. Trong mỗi thư mục, head.txt ghi SHA và trạng thái, run.json ghi môi trường, steps.jsonl ghi lệnh và thời lượng. Không đưa các tệp ở đây vào Git. Các nguồn đầu vào công khai được kiểm theo catalog. Mã băm bổ sung cho tệp mã và TSV chỉ hỗ trợ truy vết. Không gộp số ca chạy lại với lần đầu.

## Kho và kiểm chứng

Thư viện học viên thuộc ứng dụng, không nối vào kho biên soạn. tools.warehouse59 nhận các phần đã ký hiệu phiên bản, lưu lịch sử SQLite và lập nhóm toàn cục. tools.gate61 đọc quyền, chứng cứ và phiếu, khóa phiên bản bằng digest. Chỉ train và dev có đường xuất local. tools.approved57 so lại bản xuất với nguồn đang hoạt động và kiểm quyền ở biên checkpoint. Khi quyền bị rút, generation đổi, không sử dụng lại adapter. Không có cơ chế xóa ảnh hưởng khỏi trọng số cũ.

tools.train5 vận hành từ môi trường ứng dụng và gọi tiến trình riêng của .ml5. CPU mặc định. 4B và 8B ghim trong tools/qwen62.json. tools.package63 dựng gói từ danh sách tệp cố định. Linux không gắn thư mục học hay kho huấn luyện. tools.readiness64 đọc bằng chứng trên máy và không nhận bộ facts từ CLI. Nhánh kiểm thử tổng hợp chỉ gọi hàm thuần. Khi mã báo cáo đổi, kết quả kín cũ chỉ có thể tiếp tục chặn, không làm ứng viên mới đạt.
