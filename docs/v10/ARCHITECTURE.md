# Ranh giới hệ thống

start-v2.cmd → api.preview → api.main phục vụ frontend/dist và /api/v1 trên loopback. React Router quản lý đường dẫn. SQLite chính chứa phiên, số đo, lớp học, lịch, XP và Studio. api.song38, api.selfstudy và api.clap68 dùng chung tệp ghép thêm .songs.sqlite3. Lịch Studies, tùy chọn trình duyệt và tệp âm thanh do người dùng quản lý riêng.

Lớp học đọc coach/depth91 theo mã bài. Logic đo tách khỏi giao diện. Phân biệt các clip được tổng hợp, PCM người dùng gửi để đo, tín hiệu kiểm thử và trình phát. Ollama là phần tùy chọn, không khởi chạy khi tự học. Giữ đường Streamlit gốc và tương thích dữ liệu cũ.

Điểm vào React tách StudyHome, CalendarStudy và tải trễ SelfStudy, SoundLab, GuideLab, Arranger theo đường dẫn. StudyCatalog đọc chỉ mục, StudyMedia giữ tệp và URL tạm, UnsavedChangesDialog giữ focus khi chặn chuyển trang. StudyLog vẫn là hợp đồng 9.1 cho lượt học mới. Tùy chọn trình duyệt và sổ gần nhất được đọc có kiểm tra.

Giữ nguyên runtime đo Python, tín hiệu chuẩn cũ và siêu dữ liệu cục bộ. Trình phát cùng thẻ phát sự kiện daw-play để dừng nguồn khác. Web Worker bản phối chuyển các mảng PCM sang luồng giao diện rồi kết thúc. Các công cụ mới không dùng Streamlit, Ollama hay tài nguyên mạng. Đường phục hồi ZIP v1 đã thay đổi đáp ứng API của profile. Frontend và backend cần cập nhật cùng lúc.
