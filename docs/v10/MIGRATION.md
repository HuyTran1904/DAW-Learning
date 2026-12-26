# Bảo toàn dữ liệu

Không thay đổi cấu trúc sổ tại chỗ. Khôi phục cần ghi ở vị trí riêng, kiểm đọc lại cả self_v1, songs_v1, clap_v1, lịch sử lớp và số đo. Sao lưu cũ SQLite đơn không mang theo sổ. Không ghép sổ đang mở vào bản cũ.

## Gói ZIP v1

Trong Hồ sơ chọn **Tải bản sao**. Cất ở ổ riêng tư. Gói ZIP không mã hóa gồm manifest.json, library.sqlite3 và library.sqlite3.songs.sqlite3 nếu sổ đã tồn tại. Máy chủ khóa quyền ghi cả hai nguồn bằng BEGIN IMMEDIATE trong lúc chụp qua SQLite Backup API, gồm dữ liệu WAL đã commit. Khi bận hãy đợi các tab lưu xong rồi thử lại. Nếu tổng vượt 128 MiB, dừng máy chủ và sao chép thủ công cả thư mục thư viện khi mọi kết nối đã đóng.

Chọn tệp tin cậy, kiểm số phiên bản sáng tác, lượt tự học, clap, XP và lịch sử hiển thị. Gói v1 so kích thước, SHA-256 và số lượng sau kiểm SQLite. Mã kiểm không chứng thực người tạo. Bản cũ SQLite đơn sẽ cảnh báo thiếu sổ. Chỉ xác nhận khi đúng bản dự kiến. Phiên hiện tại tiếp tục dùng thư viện cũ.

Bản phục hồi được tạo cạnh thư viện với tên recovered-ID.sqlite3 và phần đuôi .songs.sqlite3 khi có. Dùng liên kết cứng trong cùng ổ, công bố sổ trước thư viện chính để trình chạy chỉ thấy cặp đã ghi xong. Cần ổ hỗ trợ liên kết cứng, ví dụ NTFS. Khi ghi lỗi không ghi đè tệp trùng tên. Dừng máy chủ rồi chạy .\start-v2.cmd --copy ID theo mã mới. Kiểm lại cùng tên hồ sơ và dự án. Dừng và mở .\start-v2.cmd không tham số để quay lại. Các tệp ngoài, ghi chú chưa lưu, dữ liệu trình duyệt và kho chỉ mục tìm kiếm tách riêng khỏi hai SQLite.
