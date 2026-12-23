# NEXT · DAW Learning 6 PC

## 5.7.1 · từ 054f5ea

Chạy toàn bộ bằng tools.road40 5.7.1 full571 catalog,python và pc571 edge. Tiếp tục 5.8. Dữ liệu cuối vẫn là lô gốc 454 ứng viên, 0 duyệt. Không chạy GPU.

## 5.7.1 · hồi quy toàn bộ · từ 9b91423

Hoàn tất pc571, sửa R13, chạy lại nhóm lỗi và dựng lại lô gốc trong vùng 5.3 sau khi xong 5.8.

## 5.7.1 · sửa R13 · từ 9b91423

Tiếp tục 5.8 với bộ phát triển mới. Giữ model tắt khi đang chạy Edge.

## 5.8 · từ f63b964

Dựng lại lô gốc bằng tools.road40 5.3 legacy59 probe tools.editor57. Kiểm kê bằng tools.train5 audit. Không đưa các hội thoại phát triển vào huấn luyện.

## 5.9 · từ c65afb4

Kho .corpus6/editorial.sqlite3 version 1, bản sao before60. Tiếp tục 6.0, không gán thể loại cho 318 mục cũ và không đổi tác giả để ép chia tập.

## 6.0 · từ 4a3a771

Kho .corpus6/editorial.sqlite3 version 3 đã kiểm. Không nhập lại lô. Tiếp tục 6.1, xuất phiếu tại máy. Không cấp quyền hoặc tự ký.

## 6.1 · từ f145e27

Đợi full61 và pc61. Phiếu nằm ở .local-grading/road40/6.1/20261223-181648-f9f305-pageFix61/review.html. Xem REVIEW.md. Tiếp theo kiểm tokenizer, forward CPU có điều kiện và rehearsal 6.2. Không chạy model cùng Edge.

## 6.1 · hồi quy PC · từ f145e27

Tiếp 6.2 trên CPU. Kho ở generation 3, 500 bản thảo, 0 quyền. Không đưa dữ liệu vào train.

## 6.2 · kiểm đầu vào · từ b7b1353

Đang lấy safetensors từ Hugging Face. Kiểm .ml6/checkpoints và phiên đang chạy trước khi tiếp tục. Chưa chạy baseline mới, tiny, web62, 6.3, 6.4.

## 6.2 · kiểm checkpoint thật · từ b7b1353

Tiếp 6.3. Docker Desktop đang dừng, WSL chỉ có docker-desktop. Kiểm đóng gói và diễn tập máy riêng trước.

## 6.3 · PC và Linux · từ b5f960a

Tiếp 6.4. Chốt source, chạy dev, khóa ứng viên trước held. Bằng chứng portable63-1idyvpwp, chưa có quyền chuyển hoặc ngân sách.

## 6.4 · ứng viên PC · từ bd2236b

Bộ mới trong .local-grading/road40/5.7/20261223-193955-37d92d-currentPanel64. Tiếp clean64, full64, pc64, sau đó finalGeneral64 và finalFl64 mỗi bộ một lần. Đọc báo cáo tổng hợp.

## 6.4 · kiểm định kín ở a2089c7 · từ a2089c7

Không chạy lại held. Kiểm lại các biên nhận mở, app, readiness sau sửa báo cáo. Nguồn nghiệp vụ giữ nguyên a2089c7.

## 6.4 · bàn giao beta PC ngày 23-12-2026 · từ b226611

Không chạy lại hai tập kín cho ứng viên này. Không nhân bản dữ liệu cùng tác giả. Lô gốc 500 bản thảo ở .corpus6/editorial.sqlite3 generation 3. Lần sau kiểm active writer, git status -sb và chạy lệnh kiểm ở cuối tệp trước khi nhập mới. Chỉ thêm lô có nguồn độc lập và đủ chứng cứ. Cần đánh giá mới trên tập mở trước khi chốt bất kỳ ứng viên tiếp theo.

## Lệnh tiếp tục an toàn

```powershell
git status -sb
git log -3 --oneline
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$env:PC_WORKERS = '1'
$env:PYTHONHASHSEED = '0'
& $py -m tools.warehouse59 check
& $py -m tools.road40 6.1 recheck catalog,probe tools.gate61 audit
& $py -m tools.road40 6.4 status probe tools.readiness64 --base 4b --card 4090
```

Kiểm generation 3 và fingerprint 6b2f8e98116c01e8f89acdb9c61125f5afc0e694a476b04f3ca8edcae52fc36a trước khi nhập mới. Nếu thay đổi thì đối chiếu nhật ký quyền và thu hồi. Chưa có tác vụ train hay máy thuê. Giữ riêng runs5 và .ml6. Chưa nhập phiếu thay người đánh giá. 24 câu mới trong tools/panel58.tsv cần thẩm định riêng với nguồn được phép. Chuẩn bị thêm tác giả, dự án và nguồn độc lập. Chỉ so thay đổi truy xuất trên dev và ca mở trước khi có ứng viên mới.
