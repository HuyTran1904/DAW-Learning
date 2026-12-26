# Kiểm thử PC và cách đọc kết quả

Dùng Python 3.11 x64 và Node 22 đã cài theo [README](../../README.md). Edge chạy headless, tắt GPU, mỗi ca được cấp thư viện tạm. Cần chạy lệnh ở gốc và dựng giao diện trước khi chạy trình duyệt. Không dựng lại cùng thư mục giữa lượt Playwright.

```powershell
$env:DAW_DISABLE_LOCAL_MODEL='1'
$env:DAW_RETRIEVAL='fts'
$env:PC_WORKERS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
.\.venv\Scripts\python.exe -m tools.road40 zero localBuild web,diff,python
.\.venv\Scripts\python.exe -m tools.audit10
.\.venv\Scripts\python.exe -m tools.assets10
.\.venv\Scripts\python.exe -m tools.listen10
.\.venv\Scripts\python.exe -m tools.bank10
.\.venv\Scripts\python.exe -m tools.road40 zero localPC edge --grep-invert 'Depth |Solo [ZFPIAR]0[1-8]\.'
$env:PC_WORKERS='3'
.\.venv\Scripts\python.exe -m tools.road40 zero localDepth edge depth91 --fully-parallel
```

Đặt nhãn riêng mỗi lần. Các nhãn, môi trường, mã kiểm nhật ký và thời lượng nằm ở `.local-grading/road40/zero/*-NHAN`. Không đưa thư mục này lên Git. Chỉ chạy ba worker nếu máy đủ tài nguyên. Các ca PC riêng dùng WAV từ FL chỉ có khi cấu hình cả DAW_FACTORY_RENDER và DAW_FACTORY_SILENT trỏ đến thư mục nguồn được phép. Không tải các tệp đó lên CI. Kiểm Ollama thật là công việc riêng.

## Kiểm độc lập trên máy không có mạng

1. Xác minh SHA-256 do bộ đóng gói sinh ra. Giải nén ở thư mục trống, kiểm danh sách tệp trước khi mở. Chạy install.cmd --no-pause, kiểm offline.lock, python -m pip check và kết quả coach.check_install.
2. Dùng `DAW_TEST_ROOT` trỏ đến thư mục gói đã cài, từ kho nguồn chạy tools.road40 với nhóm edge. Các ca `auditions10`, `demo10`, `home-resume10`, `home10`, `v10.spec`, `stages10` và `selfstudy.spec` kiểm đường học. Kiểm các phòng thực hành với `arrange10 fl10 sound10 studio.spec kits10 notebook10`. Ảnh có trong results và thư mục DAW_CAPTURE được chọn. Giữ hai tệp cơ sở dữ liệu thật ngoài các phép thử.
3. Dùng hai tab chỉnh hai bước khác nhau, chờ phản hồi 409 và kiểm lại dữ liệu ở tab đầu. Lặp với cùng nội dung, máy chủ phải xử lý như gửi lại. Ngắt yêu cầu đọc sổ rồi thử lại. Không được hiện lịch trống hoặc hướng sang Z01.01 trong lúc chờ. Kiểm lần nữa khi quay lại từ trang khác.
4. Thử với thiết bị thật ở mức nhỏ. Kiểm loa, tai nghe, chạy và dừng, ngắt rồi chọn lại đầu ra. Kiểm click khi đổi đoạn, loop, độ trễ và mức tương đối. Phiếu đánh giá có trong phòng nghe. Mẫu tự động không xác nhận trải nghiệm này.

## Quy trình GitHub Actions

Push nhánh 10, PR và workflow_dispatch chạy kiểm React trên Windows gồm build có tsc, Vitest, Playwright và ba lớp kiểm dữ liệu. PR, nhánh kiểm cũ, nhánh release/10 và lệnh comprehensive chạy thêm các job nguồn, trình duyệt Streamlit và cài ngoại tuyến. Bộ pytest toàn mã nguồn chạy với FastAPI. Kiểm gói Streamlit chỉ chạy thư viện và ca phù hợp có sẵn trong ZIP. Các ca yêu cầu FastAPI đánh dấu bỏ qua ở môi trường đó. Kiểm gói React có riêng các hợp đồng API và sao lưu. Không có bước tự phát hành hoặc ký số.
