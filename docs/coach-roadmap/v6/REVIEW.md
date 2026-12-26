# Duyệt cục bộ trên PC

Bản đọc hiện tại ở .local-grading/road40/6.1/20261223-181648-f9f305-pageFix61/review.html. Tạo bản mới sau khi thay đổi lô hoặc thu hồi. Không đưa tài liệu cá nhân vào Git.

```powershell
$py='.venv\Scripts\python.exe'
& $py -m tools.road40 6.1 review catalog,probe tools.gate61 page
& $py -m tools.road40 6.1 inspect catalog,probe tools.gate61 audit
& $py -m tools.road40 6.1 snapshot catalog,probe tools.gate61 freeze
```

Lọc theo task, thể loại, nguồn, ngôn ngữ hoặc rủi ro. Đọc câu trước khi mở đáp án. Với intent, ghi lại giọng, số ô, thể loại, nhịp độ trước và sau hoặc trường cần hỏi lại. Với bài hướng dẫn, thử trên một bản sao trong FL Studio. Với review, kiểm mốc, đơn vị và đối chiếu MIDI, tín hiệu nếu có. Không xem sở thích là lỗi khách quan. Tám WAV là tín hiệu thử của dự án. Trang này không truy cập lịch sử học.

Mỗi người dùng một mã riêng và đúng một vai trò. Không dùng tên hay email cá nhân trong phiếu. Chọn chấp nhận, cần sửa, chưa rõ hoặc từ chối và ghi lý do cụ thể. Đánh dấu lỗi nghiêm trọng nếu lời khuyên có thể làm hỏng bài hoặc dạy sai. Chưa thử đủ thì để chưa rõ. Xuất tệp trước khi đóng. Chép tệp đã kiểm vào .corpus6 với tên lô mới, ví dụ ballots01.jsonl. Lệnh nhập là `& $py -m tools.road40 6.1 receive catalog,probe tools.gate61 import --batch ballots01`. Không đưa vào repo. Không tự tạo phiếu chỉ để thử lệnh trên kho thật.

Mỗi phiên bản cần chuyên môn và xác nhận quyền độc lập với tác giả, kèm chứng cứ quyền của từng nguồn có mã SHA-256 lưu ở .corpus6/proofs. Có bất đồng hoặc thiếu quyền thì chặn. Phiếu cũ giữ để đối chiếu. Khi phát hiện lặp lỗi nghiêm trọng, cách ly cả họ. Hạn chế hiện tại gồm chưa có xác minh con người phía sau bí danh, không tự kiểm được nội dung pháp lý và mọi kết luận thẩm mỹ. Cần đối chiếu bên ngoài trước khi chấp thuận. Bộ kiểm không có chức năng ký thay.

Tổ hợp lệnh road40 trả 1 khi bước con không qua. Đọc steps.jsonl để biết mã của gate61, 0 là lệnh thành công, 1 là lỗi, 2 là chưa đủ điều kiện. Khi được phép, freeze chỉ xuất train và dev trong thư mục local, giữ digest cho phân nhóm. Phải rà lại khi thay phiên bản, quyền hoặc người duyệt. Thu hồi làm thay đổi generation, không tự xóa ảnh hưởng trong trọng số. Ngừng dùng adapter bị ảnh hưởng, quay về base sạch và thực hiện thẩm định lại trước khi chạy tiếp.
