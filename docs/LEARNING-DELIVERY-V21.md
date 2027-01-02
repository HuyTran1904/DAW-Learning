# Windows · v21.10–21.14

Nền 10d25f6afe1742890c4ed678a7182f4ce71ce0f9, feature/project-learning-pc. Thư viện thử riêng trong .local-grading/delivery21, Edge headless qua api.e2e. Không đổi AI, tài khoản hay dữ liệu thật.

## v21.10

Hôm nay → chọn quỹ thời gian, lối vào và Bắt đầu buổi học. Sổ Nền tảng và Sản xuất dùng SessionFocus, lưu vị trí theo hồ sơ và tác phẩm trên trình duyệt. Lịch ôn đọc từ foundation/reviews. Không tự phát lại, thời gian không khóa bài. Dữ liệu vị trí không thay cho Lưu nháp hoặc Lưu phiên bản. 17 pytest nền và 3 ca Edge đầu qua. Ảnh phát hiện hai ô chọn bị kéo hết hàng và thời lượng trình nghe chưa đồng bộ, đã chỉnh. Đã kiểm hai sổ, thay đổi ở tab khác, lịch quá hạn, hoãn một ngày và trở lại ô 4.

## v21.11 · Sáu bài thử

Nền tảng → Tự luyện → Sáu bài thử ngắn. SkillTrials mở đề theo chế độ, foundation_journal xét nguyên nhân lặp theo nội dung và mức trợ giúp. pytest nhóm lịch và bài thử 19 qua. Edge kiểm hai sổ, cảnh báo đổi bản, quay lại ô 4, sáu đường vào và phát câu chậm. Đã sửa bộ chọn kiểm tiêu đề kèm tên đề, kiểm lại qua trên cùng build. Ảnh trial3 1280×720. Chưa có quan sát học viên.

## v21.12 · Mang dự án kèm âm thanh

Sản xuất → Mang dự án kèm âm thanh → Kiểm kê → chọn WAV được phép → Xuất gói học. ProjectPack và studyPack dùng .dawlearn không nén, tối đa 512 MiB, 128 bản gồm nháp. Mỗi tệp tối đa 96 MiB. SHA-256, không giải nén ra đĩa. Nhập vào hồ sơ đang dùng, tên mới, phiên bản SQLite trong một giao dịch. WAV lưu riêng trong bộ nhớ đệm IndexedDB theo nội dung. Máy chủ xác thực trước khi ghi. Nếu máy chủ trả lỗi, ứng dụng dọn WAV vừa thêm. Nếu tiến trình bị tắt đột ngột giữa hai kho, có thể còn WAV chưa liên kết. Giữ bản sao nhẹ như cũ.

Edge 2/2 trên hai thư viện sạch với cùng tên khác nội dung, stem chung, WAV tham khảo bị loại, liên kết lại, đổi tên, hủy trước ghi, nhập hai lần, hỏng dữ liệu, đường dẫn lạ, khởi động lại. pytest test_learning_delivery, test_production_learning và test_backup10 qua 19/19, gồm giao dịch lỗi ở dòng thứ hai. Bản sao 10d25f6 thiếu WAV khôi phục và chạy migrate hai lần qua hai chu kỳ, còn một bản, một lượt công thức, không phát sinh lượt độc lập. Chưa thử trên hai PC vật lý.

## v21.13 · Góp ý tại máy

Sản xuất → Tình huống sau khi lưu bản đầu → Bản nghe góp ý. ProductionFeedback và productionReview lưu mốc gốc, quyết định riêng từng bản sau, đối chứng và xác nhận tự khai. Mốc −1 chưa căn. Chọn bản giao ở Tốt nghiệp. Edge T08–09 đã thử phiếu trùng, xung đột, sai bản, ngoài thời lượng, vòng A/B/C, lặp và quay lại B. ZIP nháp chứa WAV B, một ý kiến mở, không chứa nội dung góp ý riêng. Kiểm lại luồng stem qua. Bài thử dùng tín hiệu kiểm tra mức, không đánh giá cảm thụ.

## v21.14 · Video trong Sản xuất → Yêu cầu

VideoBrief, videoDelivery và productionDelivery dùng cùng bộ phát, ghi phiên bản và bộ đo WAV. Đã chạy 163 pytest, 294 Vitest, build, Edge cục bộ. Lần đầu ZIP chặn ghi chú .txt nên dùng ghi-chu.json. Khi chuyển trang, Edge có thể đóng AudioContext trước sự kiện ended. Đã kiểm riêng cả stop và context đóng. Bộ thử 30/15 qua sau sửa, giải nén thư mục sạch ra WAV đúng từng byte lần lượt 1.440.000 và 720.000 khung. Lưu phiên bản đầu vào ở Yêu cầu. Chọn thời điểm nhận diện, vị trí lời, thay đổi mức nền trong ba giây và độ dài vuốt đuôi. Nghe điểm kết, cắt và lưu. Dùng Xuất WAV rồi Nạp lại WAV video. Tại Tình huống chọn bản gốc và bản sau, lặp vùng sửa và nghe đoạn đối chứng. Trở lại Yêu cầu để tạo bản ngắn. Chọn phiên bản cho từng vai trò, điền ghi chú công khai, nghe liền hai bản trước khi xuất ZIP. Mục Hồ sơ riêng lưu theo sổ khi bấm Lưu phiên bản. Đổi đề sau khi lưu. Các nhận xét đang mở đi cùng số lượng, không đi kèm lời riêng.

## Nghiệm thu Windows

Trong PowerShell, từ thư mục gốc đã cài đặt, chạy `.\start-v2.cmd`. Dùng Edge với thư viện riêng khi thử nhập. Không dùng thư viện cá nhân cho kiểm thử tự động. Bài thử âm thanh dùng tín hiệu PCM do bộ kiểm thử dựng trên máy.

| Ca | Kết quả tự động | Bằng chứng |
|---|---|---|
| T01 | PASS | Hồ sơ trống, chặn mạng ngoài máy, thay kick ở ô 4, nghe và mở lại. |
| T02 | PASS | Mai A, Mai B và Nam A, lịch quá hạn, hoãn và quay về Viết câu đúng bản dù có bản mới. |
| T03 | PASS | Tách công thức, phím, gợi ý và nội dung đã xem. |
| T04 | PASS | Phân biệt lỗi độ dài và lỗi thiết bị, kiểm đồng hồ trước và sau hạn. Lịch tự ghi trong sổ sản xuất dùng chung chính sách 48 giờ và 7 ngày. |
| T05 | PASS | Khởi tạo bằng Python của 10d25f6, hai lần khôi phục, kiểm số lượt và giao diện nối WAV trên trình duyệt trống. |
| T06 | PASS | Nguồn trùng tên, stem chung, phiên bản đã chọn và nháp. Nhập hai lần sang máy chủ thử khác trên cùng PC. |
| T07 | PASS | Thiếu byte, sai checksum, đường dẫn lạ, hủy trong khi kiểm WAV và trước khi ghi. Dùng lỗi giao dịch SQLite ở bản thứ hai để kiểm rollback, chưa làm đầy ổ thật. |
| T08 | PASS | Nhập trùng, sai bản, ngoài vùng, xung đột và văn bản chứa dấu HTML. Mốc 22 giây cần căn thủ công ở bản 15 giây. |
| T09 | PASS | A có hai nhận xét, chọn B sau C, danh mục giữ một ý kiến mở và âm thanh trùng B. |
| T10 | PASS | 96 và 100 BPM, kiểm 15 và 30 giây, biên 2.400 khung và lệch thêm một khung. |
| T11 | PASS | Sai kênh, tần số, độ sâu bit, hai kênh giống nhau và tệp đã cũ. |
| T12 | PASS | So byte WAV, kiểm danh sách ZIP, giải nén sạch và nạp phát cả hai WAV trong phiên Edge khác. |
| T13 | PASS | Edge headless 1280×720 và 1440×900, Tab, Enter, Esc, dừng nguồn và đóng ngữ cảnh âm thanh khi rời trang. |
| T14 | PASS | Sáu chặng, 16 ô, Sản xuất, Demo, ca sĩ, portfolio và mục lục 350 bài. |

### Tái kiểm

- Python trong .venv, `python -m pytest -q tests/test_learning_delivery.py tests/test_production_learning.py tests/test_backup10.py tests/test_foundation_journal.py`. So `api.contracts.models()` với `frontend/src/models.ts`.
- Trong frontend, `npm.cmd run lint`, `npm.cmd run test:unit -- --maxWorkers=3` và `npm.cmd run build`.
- Sau build, `node .\node_modules\@playwright\test\cli.js test learning-delivery.spec production.spec home10.spec home-resume10.spec --workers=2`. Mỗi ca dùng api.e2e, thư mục thử tạm. Nếu cần đối chiếu đúng mã cũ, trích thư mục api từ `git archive 10d25f6 api` sang nơi riêng rồi trỏ DAW_LEGACY_SOURCE tới thư mục cha của api đó. Không trỏ đến thư mục tải từ nguồn lạ.
- Ảnh và log cục bộ trong .local-grading/delivery21. Không cộng dồn các nhóm chạy lại. Không gọi Gemini thật. Một ca hồi quy project17 dùng giáo viên mô phỏng. Không có đo thính giác người thật, ghi âm giọng, MIDI vật lý, vận hành FL Studio hay thử trên hai PC. Dùng [phiếu quan sát](FOUNDATION-PILOT.md) khi có người học đồng ý.

## Chốt kiểm thử v21.14 · feature/project-learning-pc

- PASS tự động T01–T14 trong phạm vi PC cục bộ. Python 164/164 (protocol.log), hợp đồng OpenAPI khớp, Vitest 294/294 trên 38 tệp, lint, tsc, Vite build. Edge 80/80 hồi quy (allRounds.log), 16/16 kiểm lại Sản xuất và bàn giao (closed.log), 4/4 Hôm nay sau chỉnh nút chính và kiểm sáu lựa chọn hồ sơ riêng với hai lựa chọn buổi học (homeDone.log). Các tập có giao nhau.
- Đã xem ảnh trang Hôm nay, bài thử, kiểm kê WAV, nhận xét và phân vai video. ZIP sạch phát lại qua ứng dụng, đúng khung và dữ liệu. Chỉ tín hiệu thử. Một ca project17 dùng giáo viên mô phỏng. Không bật AI hay thay quyền chi phí. Chưa thử người học, FL Studio, MIDI vật lý, ổ đĩa đầy thật hoặc hai PC riêng.
- Ghi chú kỹ thuật tại docs/LEARNING-DELIVERY-V21.md. Giữ thay đổi Calendar, Roll, StudioShell có sẵn trong workspace. Đã giữ biến ngày ổn định trong Calendar để kiểm kiểu. Không push hoặc merge.
