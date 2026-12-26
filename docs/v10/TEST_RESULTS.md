# Báo cáo kiểm thử 10.0 trên PC · 25/12/2026

Nhánh feature/daw-learning-10-audio-ux-overhaul, nền f6f37c68c4b2923767990149dae70a64256fd03b. Bản triển khai tại máy, chưa phát hành. Dùng SQLite tạm, Edge headless tắt GPU, truy xuất FTS, tắt mô hình cục bộ. [Biên nhận](CHECKS.json) lưu mã kiểm log và mã nguồn của từng lượt. Không đóng gói dữ liệu người học vào báo cáo.

## Kết quả

| Lượt | Kết quả thực tế | Phạm vi |
|---|---:|---|
| v10baseline | 3.632 Python, 68 Vitest | Mốc 9.1 trước khi triển khai, có lint, kiểu và build |
| rc10py | 3.641 đạt, 2 cảnh báo | Bộ Python toàn dự án. 726,28 giây trong pytest, cảnh báo AnyIO của Starlette và Altair của Streamlit |
| rc10web | 144/144 ở 26 tệp | Lint, tsc, Vite build, git diff --check đạt. Vite cảnh báo bỏ qua chỉ thị use client của React Router |
| v10depth | 696/696 | 350 mở sổ và 346 luồng nộp, 3 worker trong 29,6 phút |
| rc10pc | 225/225 | 2 worker trên gói thử, 11,3 phút, gồm bốn luồng riêng, WAV FL có tín hiệu và im. Thêm công cụ kiểm thử listening_pack ở thư mục QA riêng để tạo đầu vào cho ba ca nghe |
| rc10edge | 32/32 | Gói thử trước chỉnh nhãn Studio. Kiểm từng liên kết nghe trên 350 bài trong một ca 6,2 phút cùng các ca khác |
| rc10latest | 34/34 | Bản dựng cuối, gồm bốn luồng riêng và 8 cỡ cửa sổ cùng 4 mức zoom, chạy 2 worker |
| win10check | 12/12 | Mở bài, Studio, phòng nghe, WAV và các màn hình đã sửa từ bản cài cuối |
| rc10perf | 3/3 | Lặp đo khi đã kết thúc các nhóm khác, xem [hiệu năng](PERFORMANCE.md) |

Playwright --list với @pc, DAW_LIVE=0 và hai nguồn FL riêng liệt kê 922 ca trong 100 tệp. [Bảng đối chiếu](PC_COVERAGE.tsv) ghép theo tên tệp và tên ca, đủ 922 khóa khác nhau có ít nhất một lượt đạt. Đã kiểm SHA-256 nhật ký và kết quả từng lệnh. Đây là tổng hợp qua nhiều bản dựng trong đợt nâng cấp, các nhóm trùng nhau và chưa chạy đủ 922 ca trong cùng một lượt trên ZIP cuối. Không suy ra nghiệm thu tất cả điều kiện thực tế. Chưa kiểm dịch vụ suy luận hoặc phát hành qua GitHub Actions.

## Windows

Gói nội bộ `.local-grading/v10-win/DAW-Learning-2-preview-win64.zip` có tên cũ để tương thích trình đóng gói. 138.184.669 byte, SHA-256 `df093507f518564d4043ecf1c24a38604fbbd317292cf3430061949b29d41b70`. Đã kiểm 875 mục, 350 JSON bài, đối chiếu byte 608 tệp của API, coach và frontend/dist với mã làm việc. Không có tệp âm thanh hoặc cơ sở dữ liệu người dùng trong danh sách. Cài đặt offline.lock trong thư mục trống, 72 Python đạt và một cảnh báo. Khởi động api.preview.run trên loopback với thư viện riêng, /today khớp index.html, API trả đủ 350 mã. Máy chủ thử đã dừng. 12 ca Edge trên bản cài này ở dòng win10check.

Gói Streamlit cũ từng vướng 66 lỗi thu thập do lẫn kiểm thử của API, công cụ và dữ liệu ngoài gói. Khi khoanh vùng còn 262 lỗi, sau thêm kho tra cứu còn 218 lỗi thiếu Pydantic và 24 lỗi thiết lập thiếu conftest. Đã đóng gói theo danh sách tệp, chuyển Pydantic cùng phụ thuộc dùng chung sang khóa nền, giữ bộ kiểm nguồn đầy đủ ở job riêng. Bản thử legacy3 đạt 1.355, bỏ qua 279, một cảnh báo. Sau lượt này đã thu hẹp danh sách tài liệu đưa vào gói. Gói thử React từng thiếu fixture của test_backup10, đã tách fixture dùng chung, bổ sung test_song38 và kiểm lại. Tcl/Tk không sẵn cho tiện ích đồ họa Streamlit cũ, tùy chọn --console vẫn dùng được.

## Các lần trượt cần lưu ý

- Xem [nhật ký từng đợt](PROGRESS.md) cho các lỗi hiển thị, bước khôi phục, âm trống, định dạng WAV và phím điều hướng. Lỗi hai tab ban đầu dùng dữ liệu trùng khớp nên máy chủ xử lý như gửi lại. Khi dùng bước khác nhau, kiểm thử cũ khớp hai nhãn nên v10pcfinal đạt 219/220. Đã chọn đúng nhãn chỉ bước, yêu cầu HTTP 409 và đọc lại sổ. tab10b, rc10pc và rc10latest đều qua.
- homeWaitRed hiển thị tạm tiến độ sai. zip10UI xác nhận lỗi này đã sửa nhưng bộ chọn nút khớp cả lời hướng dẫn. Chuyển sang tìm nút theo vai trò. rc10edge và rc10latest đạt.
- Kiểm kê đã xác minh 115 cấu hình nguồn DSP. Hai lần đo 193 cấu hình đối chứng và mới, cùng 608 tín hiệu giáo trình, không gắn cờ và hai bảng lặp lại khớp từng byte. [Phạm vi và các giới hạn](AUDIO_INVENTORY.md). Không sử dụng kết quả để tự cấp chứng nhận âm sắc.

## Máy nghe trong sổ · ngày 26/12/2026

| Lượt | Kết quả | Đã kiểm |
|---|---|---|
| pcEar10 | 31/31 Edge | Mở đủ 350 mã, lưới nốt và chuyển sang WAV ở 78 mã, mục tiêu riêng cho 212 mã, dữ liệu nháp, hai thẻ, chuyển bước, phục hồi |
| pcmApi10 | 403/403 Python | Nội dung 9.1, tự học, sao lưu và bộ cài. Một cảnh báo AnyIO |
| finalEar10 | 230/230 Vitest và 14/14 Edge | Sau sửa hướng dẫn, thêm Chưa chắc và đếm lượt trong phiên. Lint, TypeScript, build, kiểm diff đạt |
| v10-listening | 72/72 Python | Cài trong thư mục mới trên máy phát triển, khởi động api.preview.run với hai SQLite tạm, kiểm bốn đường dẫn HTML và 350 mã bài. Một cảnh báo AnyIO |
| deskLong10 | 7/7 Edge | Bản cài mới, mono triệt pha, lặp tám lần đóng đầu ra, 5/8, đảo hợp âm, tải MIDI và WAV, đổi bản C và kiểm năm bè |

Tệp ZIP nội bộ `.local-grading/v10-listening/DAW-Learning-2-preview-win64.zip` dài 138.201.108 byte. SHA-256 `caa4c039ad8833cb0cff4ea63c548a491e47c4b931859d6fb494c49ecf3e0a52`. Đối chiếu 876 mục, 350 JSON bài, 609 tệp frontend/dist, coach và API khớp từng byte. Không đưa tệp học viên vào gói. Cài đặt dùng bộ wheel ngoại tuyến. Thiếu Tcl/Tk cho tiện ích Streamlit cũ. Đã dừng máy chủ thử riêng sau khi kiểm.

Đã sửa hai bộ chọn Playwright sau deskEdge10 (4/5) và rollEdge10 (20/22). Bộ chọn nay tìm đúng danh sách Đối chiếu, chỉ tính tệp đang hiển thị và tìm Bố cục theo vai trò. Đã thay phép so dấu của số 0 cuối tín hiệu A03.04 bằng kiểm trị tuyệt đối bằng 0. Khi xem ảnh đã thấy thanh lưu che lưới nốt, đổi sang đặt cuối trang ở bước Nghe thử rồi kiểm bằng CSS thực tế. Không thay ngưỡng kiểm âm. Xem [ảnh](screenshots/README.md), [đo từng bản](CONTRASTS.tsv) và [giới hạn](ACCEPTANCE.md).

### Kiểm từng máy nghe trong bản cài

winEar10 đạt 17/17 ca Edge, gồm bốn nhóm mỗi nhóm 53 bài. Bật `DAW_CHECK_LESSON_PCM=1` khi đã có hai thư mục riêng DAW_FACTORY_RENDER và DAW_FACTORY_SILENT chứa flkeys.wav tương ứng có tín hiệu và im. Chạy `npm.cmd --prefix frontend run test:e2e:pc -- pcm-lessons10`. Không thay hai tệp này bằng bản tự tạo để báo kết quả FL. Biến DAW_TEST_ROOT chỉ đến thư mục cài riêng nếu cần kiểm gói. Mỗi bài mở sổ riêng, dùng Enter trên từng nút nghe A, B, X, theo dõi hai nguồn bằng cách gọi hàm start gốc của trình duyệt. 212 cặp WAV riêng và 78 cặp ví dụ trong bài có chung giờ bắt đầu trong từng cặp. Số ví dụ theo nhóm là 21, 18, 17 và 22. Không có yêu cầu ra ngoài máy chủ kiểm thử, gửi multipart, audio hoặc thân yêu cầu trên 16 KiB trong bốn nhóm.

Đã tạo lại [bảng đối chiếu PC](PC_COVERAGE.tsv) theo 932 tên duy nhất trong 102 tệp, gồm 6 ca ear10 và 4 ca pcm-lessons10 bổ sung. Đối chiếu mỗi tên với ít nhất một nhật ký đạt có mã kiểm hợp lệ trong [biên nhận](CHECKS.json). Đây là kết quả gộp nhiều bản dựng. Chưa chạy 932 ca trong một lần trên cùng gói. Chưa xác nhận người học nghe được khác biệt hoặc đủ năng lực độc lập.
