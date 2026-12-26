# Coach trên Windows

Chạy như README với Python 3.11.9, Node 22 và httpx 0.28.1 đã khóa. Dựng bằng `npm.cmd --prefix frontend run build` rồi `.\start-v2.cmd`. Gói PC đã dựng chỉ cần install.cmd trong thư mục mới và start-v2.cmd. Không đưa khóa vào gói.

Trong Windows, mở “Edit environment variables for your account”, thêm biến người dùng GEMINI_API_KEY trên máy cá nhân. Đóng và mở lại VS Code, PowerShell và backend để nhận biến mới. Chỉ kiểm tra bằng `[bool]$env:GEMINI_API_KEY`. Không gửi khóa qua chat, Git, form hoặc ảnh chụp.

Mở Hồ sơ → Cài đặt Coach. Mặc định ngoại tuyến. Đọc dữ liệu chia sẻ và giá rồi chọn Đồng ý dùng Gemini. Kiểm tra Gemini chỉ gửi câu thử cố định khi bấm. Chọn Ngoại tuyến để tắt, hoặc Ollama để dùng model trên PC. Khi mất kết nối, giữ bài ngoại tuyến. Không gửi thông tin cá nhân trong câu hỏi hoặc mục tiêu.

[Quản lý khóa](https://ai.google.dev/gemini-api/docs/api-key) và chọn đúng dự án trong [AI Studio](https://aistudio.google.com/). Kiểm Usage và Billing trước khi gọi. Đối chiếu tài khoản Cloud Billing với [quyền lợi Developer Program](https://developers.google.com/profile/help/faq). Không coi quyền vào Studio hoặc khóa là credit. Không cần bật tự nạp. [Cơ chế thanh toán](https://ai.google.dev/gemini-api/docs/billing).

[Gemini Helium](https://ai.google.dev/gemini-api/docs/models/gemini-helium) dùng [JSON có cấu trúc](https://ai.google.dev/gemini-api/docs/structured-output), minimal thinking, không có công cụ. [Giá chuẩn](https://ai.google.dev/gemini-api/docs/pricing#gemini-helium) khi triển khai là 1,50 USD đầu vào và 7,50 USD đầu ra mỗi triệu token, tính cả suy luận. Ước tính theo giá trả phí, bỏ qua chiết khấu. Mặc định 5 USD mỗi tháng UTC cho thư viện này. Dự phòng 0,0306 USD/lượt, giữ nguyên khi thiếu usage. Sổ .coach11.sqlite3 cạnh thư viện, không nằm trong ZIP. Đổi thư viện tạo hạn mức riêng. Theo dõi tổng hóa đơn ở Google.

Trong bản mã nguồn, kiểm tra nhanh ngoại tuyến bằng `.\.venv\Scripts\python.exe -m pytest tests/test_gemini11.py tests/test_v11.py -q`. Kiểm tra thật bằng `.\.venv\Scripts\python.exe -m tools.live11` chỉ khi chủ máy đã bật riêng DAW_GEMINI_LIVE=1. Không bật trong CI. Lệnh không tự đổi lựa chọn trong ứng dụng.

Thêm `--lesson` vào lệnh kiểm tra thật để kiểm hợp đồng giảng bài với câu “EQ là gì?” thay cho phép thử kết nối. Mỗi lần chạy chỉ gửi một yêu cầu suy luận sau khi kiểm danh mục. Hai chế độ dùng chung sổ, tối đa ba lượt tự động và 0,10 USD dự toán tổng cộng. Lệnh chỉ in biên nhận, không chứng nhận độ chính xác sư phạm. Không đổi DAW_LIBRARY để chạy lại khi hết ngân sách.
