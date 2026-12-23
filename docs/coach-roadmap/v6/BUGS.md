# BUGS · DAW Learning 6 PC

## 5.7.1 · từ 054f5ea

P0 R01–03 nhầm Em, 4/4 và chữ thường. R04–08 lấy giá trị đầu hoặc bỏ qua thể loại. R09 bỏ chênh lệch, R10 bỏ phủ định. R11–12 đã đúng từ đầu. tests/test_revision571.py, frontend/e2e/revision571.spec.ts. 12/14 API và 4/4 nhóm trình duyệt trượt trước sửa. green571 còn ba lỗi P0 với câu mở đầu muốn làm R&B. Đã sửa và thêm 13 ca biên. Xem SHA tiếp theo.

## 5.7.1 · hồi quy toàn bộ · từ 9b91423

P1 R13. Hỏi cách đổi số chỉ nhịp dự án, độ dốc EQ 2, chuyển vocal thành MIDI, ghi âm và giải thích hợp âm có thể bị yêu cầu nêu vòng trước. Một số từ khi bỏ dấu trông giống đơn vị hoặc ký hiệu. Thử qua test_minor_dominant35, test_daw_preference35, test_paraphrases35, test_recording_dialogue35 cùng các tệp trong full571/pytest.log.

## 5.7.1 · sửa R13 · từ 9b91423

P1 R13 đã sửa sau 9b91423. Mẫu câu lý thuyết có hai hợp âm không còn bị hỏi đích đổi giọng. Tên công cụ có số theo sau là từ ở không phải độ dài vòng. Phân biệt Âm thanh với Am.

## 5.8 · từ f63b964

R14 P1. Phân loại cũ thiếu bằng chứng và số liệu sử dụng. red58 1 trượt, 8 qua. first58 120/120. R15 P1. comparison58 còn 4 yêu cầu phát lại và hỏi lý do. Đã sửa dựa vào động từ và ngữ cảnh. Giữ nguyên bộ câu và điểm chấm.

## 5.9 · từ c65afb4

D01 P1 bộ đọc cũ từ chối tệp 61.949.560 byte, bộ mới chia 32 phần. red59 thiếu module, units59 14 qua 1 trượt, stress59 lỗi unpack khi có nhiều nhóm. Đã sửa vòng lặp Counter. D02 chưa có nhóm độc lập với kho thật, chặn chia.

## 6.0 · từ 4a3a771

D03 bộ lọc nhầm dấu thoát JSON của intent với đường dẫn. red60 thiếu module. draft60 trượt 1/20. Đã giải mã trước khi quét riêng tư. Không nới điều kiện dữ liệu cá nhân.

## 6.1 · từ f145e27

D04 red61 thiếu module. Thử nghiệm thấy bộ lọc che bài, nội dung lặp và thời gian chưa hiện. pageFix61 đã sửa. Chưa nhận phiếu hay bằng chứng quyền thật.

## 6.1 · hồi quy PC · từ f145e27

R14 full61 trượt test_minor_dominant35 vì bỏ qua model theo thiết kế nhưng thiếu giải thích. Đã hiển thị lý do và tránh gợi ý sửa Ollama cho minh họa. Chưa kết luận toàn bộ trước full64.

## 6.2 · kiểm đầu vào · từ b7b1353

D05 guardRed62 thiếu kiểm tra nhanh. pairsRed62 trượt 5/12. Bổ sung đối chiếu generation, thu hồi, người xác nhận quyền, nhóm tương đương Anh–Việt và phân biệt phủ định. Quy tắc chỉ bao phủ các cụm đã biết, cần người duyệt.

## 6.2 · kiểm checkpoint thật · từ b7b1353

Thiếu mẫu được cấp quyền nên chưa fit, resume hay so adapter sản phẩm. Chưa đo chất lượng dạy của base lớn hoặc CUDA. Không bật train quy mô lớn.

## 6.3 · PC và Linux · từ b5f960a

P01 rehearse63 và rehearseFix63 trượt do PyTorch tìm danh tính OS, đã cấp tên tiến trình kỹ thuật. install63 thiếu hf-xet, đã ghim và pip check qua. P02 linux63 tự chặn base khác nhau giữa OS. Đã thay khởi tạo fixture và giữ kiểm checksum.

## 6.4 · ứng viên PC · từ bd2236b

G01 lỗi xuống dòng road40 trước khi chạy, đã sửa. panel64 thiếu catalog, panelFix64 báo phiếu cũ đổi nội dung. Tạo currentPanel64 riêng. launcher64 lần đầu qua giao diện nhưng bị chặn khi dừng, đã dọn đúng PID và kiểm lại thành công.

## 6.4 · kiểm định kín ở a2089c7 · từ a2089c7

G02 state64 và gate64 đầu ghi nhầm mã cổng vào tên model khi có kiểm định trượt. redReport64 1/3 trượt tái hiện. Sửa tách biến, giữ FAIL của lần kín gần nhất khi digest báo cáo thay đổi. Không nhận PASS của phiên bản khác.

## 6.4 · bàn giao beta PC ngày 23-12-2026 · từ b226611

G02 đã sửa trong b226611 và kiểm trên hai model. F01 vẫn trượt truy xuất kín, mức P1. Không điều chỉnh theo câu khóa. Tồn tại hạn chế nhận diện trùng ý đa ngôn ngữ, chứng minh quyền, kiểm toán pháp lý và thẩm định sư phạm độc lập. Không có mẫu đủ phép để kiểm adapter đích. Cảnh báo thư viện Starlette TestClient và Altair trong Streamlit chưa xử lý.
