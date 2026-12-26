# NEXT · PC 5.x

Xem [trạng thái hiện tại](STATUS.md) và mục cuối trang trước. Các mục cũ ghi lại công việc theo thời gian.

## 5.0 · từ 4d92e2a

Đo thiết bị bằng CLI trên bộ mở. Kiểm tra lại suite50, pc50 và preview50.

## 5.1 · từ 5c3b92b

So lại trên cùng bộ mở sau 5.2 và 5.5. red52 FAIL 13/18.

## 5.2 · từ 725a833

Chạy catalog,python và web,diff,edge toàn bộ qua suite52 và pc52. Xây kho cách ly riêng, không nhập lịch sử người học.

## 5.2 · sự cố hiển thị · từ aa6ed68

Chỉ làm việc nhẹ trên CPU. Chạy .venv/Scripts/python -m tools.road40 5.2 cpu python tests/test_five.py. Không tiếp tục GPU hoặc train khi chưa có chỉ dẫn mới.

## 5.3 · CPU · từ 6ae6a5e

Bảo toàn batch gốc và đối chiếu từng mục trước khi cấp quyền. Bổ sung nhóm tác giả độc lập, phiếu duyệt và đánh giá nguồn. Không dùng tập khóa để sửa.

## 5.4–5.5 · chỉ CPU · từ 22d095b

Giữ dừng. Chưa khóa bộ phụ thuộc, chưa diễn tập fit/resume, chưa có gói thuê. Chỉ kiểm DSP nhỏ và giao diện headless bằng phần mềm.

## 5.6 · CPU · từ ee6d884

Giữ beta. Cần xác nhận FL và người duyệt khi có bài hợp lệ. Giữ dừng GPU.

## 5.7 · PC beta · từ 5c9cd71

Ưu tiên an toàn hiển thị theo DISPLAY.md. Giữ dừng GPU, CUDA, fine-tuning và trình duyệt có giao diện. Kiểm tra nhẹ bằng .venv/Scripts/python -m tools.road40 5.7 verify edge memory57 headless52 với PC_WORKERS=1. Các phần còn thiếu gồm kiểm kho và quyền, hoàn thiện trainer, kiểm duyệt và pilot, toàn bộ regression và tập khóa sau đóng băng. Không tự thuê hoặc phát hành.

## 5.7 · GPU có giám sát · từ 4f8c5dd

Chỉ chạy tuần tự. Edge headless một worker tắt GPU. Phép đo 4B đã hoàn thành, không cần chạy lại. Không bật cờ GPU toàn hệ thống.

## 5.5 · diễn tập sau cấp phép · từ 8ae348e

Đã cho phép dùng lại GPU cục bộ. Không thay thiết lập hệ thống. Giữ Edge headless tắt GPU một worker, chạy riêng biệt. Còn thiếu phê duyệt dữ liệu, huấn luyện sản phẩm, quy trình Linux, nghiệm thu PC toàn bộ, người thật và đánh giá khóa. Không phát hành hoặc thuê GPU.

## 5.7 · kiểm dữ liệu · từ 9187b2c

Đo các chế độ truy xuất trên tập mở. Giữ kết quả tách biệt với tập khóa. Không huấn luyện trên kho cách ly.

## 5.7 · giao diện và truy xuất · từ d116b50

Cấu hình đã đóng băng. Chạy riêng held và heldFL một lần, chỉ xem tổng hợp. Giữ beta.

## 5.7 · PC và huấn luyện ngoại tuyến · từ 60b0340

Giữ nguyên đánh giá khóa. Hoàn tất hồi quy và cài sạch. Chưa được dùng đề xuất để train hoặc chuyển dữ liệu.

## 5.6–5.7 · nghe giấu nhãn · từ 0011812

Chờ dữ liệu thật và người duyệt độc lập. Giữ riêng kết quả nghe và bài đã sửa. Không đưa kết quả vào train.

## 5.7 · cách ly model và sửa đường giảng bài · từ e364bea

Kiểm tra lại toàn bộ backend CPU với chặn Ollama. Kiểm chạy từ checkout sạch và start-v2.cmd.

## 5.7 · xác minh trực tiếp · từ ab37a02

Cài mới ngoại tuyến từ tệp Git và kiểm tra cửa sổ PC headless. Giữ beta.

## 5.7 · bàn giao Windows beta · từ 61fc074

Bắt đầu bằng git status -sb và git log -3 --oneline. Đọc phần kết luận ở đầu STATUS.md. Kiểm chứng lại bằng .venv/Scripts/python -m tools.road40 5.7 practiceCheck catalog,probe tools.lesson57. Không đo tiếp tập khóa để dò thứ hạng. Tiếp theo cần dữ liệu mở có chuyên gia kiểm nguồn, phê duyệt độc lập và quyền hợp lệ. Đối chiếu 507 mục chưa kiểm theo DATA.md. Xem PILOT.md để tiếp nhận 12 bài có đồng ý. Chưa thay model mặc định hoặc thuê. Giữ Playwright headless, không dùng GPU đồng thời. Không đưa tệp người học vào Git.

## 5.7 · xuất WAV FL Studio 2026 · từ ac24c4e

Không xem bản xuất của hãng là minh chứng 12 bài pilot. Tiếp tục đối chiếu nguồn và bổ sung bài tập tự soạn.

## 5.3 · biên soạn bổ sung và đối chiếu nguồn · từ cbe4632

Giữ beta. Nguồn đã tìm thấy chưa xác nhận toàn bộ phát biểu. Giữ tách biệt dữ liệu đánh giá và huấn luyện.

## 5.7 · Giảng thao tác FL Studio và kiểm phiếu độc lập · từ 249522a

Mở [RETRIEVAL](RETRIEVAL.md) để kiểm lại phiên bản phiếu trước khi nhận duyệt. Bộ 24 câu từng dùng để sửa lỗi, cần kiểm riêng bằng câu chưa dùng để phát triển. Không dùng lại hai tập khóa để tối ưu. Chờ người thẩm định và bằng chứng quyền theo [DATA](DATA.md), cùng 12 bài tự nguyện theo [PILOT](PILOT.md). Không gửi bài ra ngoài, không xuất train, không thuê GPU.
