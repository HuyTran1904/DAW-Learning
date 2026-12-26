# Kho biên soạn PC

## Lô gốc

Lượt legacy59 trong 5.3 dựng lại kho ở 054f5ea. before59 trả 2 theo train5 vì thiếu quyền và thiếu nhóm độc lập. SHA-256 logic của 590 dòng là fc614fcb740589c74c7e60642b82621a360b7223317138dabdd8d7edf39520f5. Lô gồm 510 chương và 80 bản tự soạn. Sau kiểm, 120 ngoài phạm vi, 14 chờ kiểm riêng tư, 2 thiếu xuất xứ. Giữ 414 teaching, 40 review, 0 intent. Có 318 mục chưa chỉ định thể loại. Chỉ có tác giả Codex. Không thể chia nhóm độc lập. Không cấp quyền mặc định.

## Chạy lại trên PowerShell

```powershell
$py='.venv\Scripts\python.exe'
$old=(Get-Item .local-grading/road40/5.3/20261223-180900-7cf38d-legacy59/review).FullName
& $py -m tools.warehouse59 migrate --review $old
& $py -m tools.warehouse59 inventory
& $py -m tools.warehouse59 check
& $py -m tools.warehouse59 backup --batch before60
& $py -m tools.warehouse59 restore --db before60 --batch restored59
& $py -m tools.warehouse59 check --db restored59
```

Cơ sở dữ liệu và thư mục lô nằm trong .corpus6 được Git bỏ qua. Lệnh migrate chỉ đọc thư mục gốc 5.3 đã kiểm checksum và chỉ mục. Lô gốc giữ nguyên để quay lại bằng công cụ v5. Khi có quyền hoặc quyết định cũ, chỉ giữ bản ghi theo phiên bản. Thiếu chứng cứ tại kho mới thì chặn. Không thay chỉ mục đang chạy của người học. Phục hồi vào tên mới, kiểm dấu vết và đối chiếu với danh sách thu hồi hiện tại trước khi sử dụng. Không dùng bản sao cũ để cấp quyền.

Đầu vào mới là .corpus6/<tên>.jsonl UTF-8, một JSON mỗi dòng kết thúc bằng LF. Mỗi dòng có id, previous (null nếu mới hoặc SHA-256 bản trước) và payload. Dùng tools.warehouse59 split --batch <tên> --kind candidates để ghi thư mục mới. Dùng import thay split để nhập hoặc tiếp tục. Tương tự với rights, decisions, sources và proofs. Không ghi lên thư mục lô có sẵn. Dùng tên khác khi cập nhật. Mỗi dòng tối đa 128 KiB. Mỗi phần tối đa 2.000 dòng và 8 MiB. Manifest ghi số byte, số hàng, mã băm, loại, seed và phiên bản. Khi chưa chạy tokenizer, số token để trống.

Mỗi phần dùng giao dịch BEGIN IMMEDIATE và checkpoint trong cùng SQLite. Ghi vào thư mục pending riêng rồi đổi tên sau fsync. Sau mất điện hoặc hết đĩa, kiểm dung lượng, khôi phục từ nguồn nếu cần, chạy import với cùng manifest. Khi chưa hoàn tất, danh sách kiểm và phát hành bị chặn. Không dùng pending làm bản đã hoàn tất. Lệnh revoke --batch <id> ghi thu hồi cục bộ theo mã bản hoặc nguồn. Phải đối chiếu các bản sao và adapter liên quan trước khi dùng lại.

Kết nối nhóm trên toàn kho theo tác giả, dự án, họ, nguồn chính và phụ, tệp, câu hỏi và lời giải chuẩn hóa. Biến thể đổi giọng và tempo dùng biểu diễn riêng, giữ ký hiệu thăng giáng trong so khớp chính. Lọc tiền tố các cặp từ trước khi so Jaccard từ 0,8. Chia nhóm nguyên vẹn, giữ đủ ba tập cho mỗi task hoặc chặn. Chưa bảo đảm bắt hết bản dịch và diễn đạt tương đương. Những trường hợp này cần định danh chung và kiểm độc lập trước khi phát hành.

## Tải kỹ thuật stressFix59

Hàng | Phần | Byte đầu vào | Giây nhập và mở lại | Hàng/s | RSS MiB | Đĩa MiB | Ghi SQLite khi tiếp tục | Kiểm phiên bản ms | Giây nhóm | Nhóm lớn nhất
---|---|---|---|---|---|---|---|---|---|---
1000 | 1 | 986328 | 0.089 | 11272 | 49.3 | 5.0 | 1 | 0.107 | 0.04 | 501
10000 | 5 | 9888264 | 0.355 | 28176 | 63.8 | 49.1 | 16009 | 0.103 | 0.38 | 5001
50000 | 25 | 49555204 | 1.602 | 31217 | 99.5 | 245.6 | 96049 | 0.104 | 2.76 | 25001
62500 | 32 | 61949560 | 2.162 | 28904 | 106.8 | 307.1 | 121063 | 0.114 | 3.12 | 31251

Mỗi cỡ có lượt nhập thẳng, lượt ngắt sau phần đầu rồi tiếp tục và hai lượt lặp không phát sinh bản ghi. Dấu vết logic khớp sau thu hồi. RSS là đỉnh cả tiến trình, đĩa gồm cả bản đối chứng. Chi phí kiểm checkpoint ở đây chỉ cho kiểm trạng thái và số phiên bản, chưa gồm đối chiếu toàn bộ chứng cứ. Đo được chi phí nhập và gom nhóm trên máy, không suy ra thời gian duyệt hay tốc độ train. Bộ kỹ thuật chỉ dùng chữ đệm, định danh kiểm thử, cờ dữ liệu nhạy cảm và cờ thiếu bằng chứng. Chỉ kiểm đếm cờ, không coi đó là bằng chứng phát hiện PII bằng ngôn ngữ tự nhiên. Không đưa các hàng này vào sản phẩm. Không sử dụng chia thử của bộ kỹ thuật làm dữ liệu train.

## Lô original60

Đã kiểm 24 tình huống intent đối chiếu trạng thái do người biên soạn ghi riêng với kết quả phân tích. Có 10 bài hướng dẫn và 12 bài sửa dựa trên 8 tín hiệu float32 và 4 SMF do dự án tự tạo. Tính lại đặc trưng bằng cách đọc bytes. Không cung cấp lời giải, nhận xét hoặc số đo sau sửa làm input. Không kết luận chất lượng sư phạm từ các kiểm tra này.

Lô gốc 590 và lô bổ sung 46 thành 636 bản ghi. 136 loại hoặc cách ly riêng, 500 đang chờ, 0 được duyệt. Trong hàng chờ có 24 intent, 424 teaching, 52 review. Nguồn dùng chung và tác giả chưa tách được, mỗi task còn thiếu tối thiểu hai nhóm độc lập để thử ba tập. Giữ nguyên trạng thái tác giả. Không nhân rộng khi còn cùng một nhóm.

Mốc train theo tools/quota60.json gồm 17 chủ đề, tổng 50.000. Kho chưa có nhãn chủ đề chính đã duyệt. Mọi chủ đề còn thiếu đủ chỉ tiêu. 10.000 intent, 30.000 teaching và 10.000 review chưa có mẫu đạt. Dev và test đều 0, định hướng dành riêng 6.250 mỗi tập.

Lô nguồn register60 lưu riêng 511 dòng metadata. Giữ 501 khớp mục, 2 chưa đối chiếu được phiên bản, 3 chặn, 3 trống, 1 không thấy, 1 chỉ có metadata. Không gán quyền huấn luyện. Xem SOURCES.md.

```powershell
& $py -m tools.road40 6.0 compile60 probe tools.editor60
& $py -m tools.warehouse59 import --batch original60
& $py -m tools.warehouse59 import --batch registry60 --kind sources
& $py -m tools.warehouse59 check
& $py -m tools.warehouse59 inventory
```

Thư mục đã kiểm nằm trong .corpus6/original60 và .corpus6/registry60. Chỉ chép thư mục original được tạo trong compile60 hoặc registry của register60 sang tên lô mới khi cần thêm một phiên bản. Không ghi đè thư mục có sẵn. Lần nhập lặp không ghi thêm hàng. Kho sau hai lô ở phiên bản 3, fingerprint 6b2f8e98116c01e8f89acdb9c61125f5afc0e694a476b04f3ca8edcae52fc36a.
