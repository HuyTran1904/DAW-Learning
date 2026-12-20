# QA PC · 3.3.1 – 3.5

Trạng thái chưa đủ điều kiện phát hành. Mã ứng dụng 205223b và đợt bổ sung Ableton. Windows, Python 3.11.9, Node 22.22, Edge 159.0.4402.72. Các thư mục dưới đây nằm tại .local-grading/road35 và tách khỏi thư viện thật.

| Phần kiểm tra | Kết quả | Bằng chứng |
| --- | --- | --- |
| Baseline 2553db1 | 974 Python, 13 frontend, 64 PC | baseline, basepc |
| Sửa lỗi 3.3.1 | 31 lỗi Python, 5 lỗi Edge trước sửa. Sau sửa 1039 Python, 69 Edge | red, units, pc331 |
| Phân tích nhiều lỗi | 30 lỗi thiếu phản hồi velocity trước sửa. Qua cả 60 ca tổng hợp sau sửa | compositeRed, verified |
| Bộ mới sau bổ sung Ableton | 1141 Python qua, 2 cảnh báo thư viện | last35/python.log |
| Giao diện | TypeScript, build, lint và 13 Vitest qua | finalui |
| Edge PC | 70/70 trong 9,9 phút, một worker. Dữ liệu Ableton được thêm trong lúc chạy | clean35/edge.log |
| Kiểm tra trình duyệt | Ô hỏi nhận nhấp ở 1366, 1440, 1536, 1920 và hai khung PC thu nhỏ. Không báo lỗi console hoặc request ngoài máy trong lượt thử | finalPreview/live.log |
| 300 câu mới | FAIL, 106/150 Hit@1, 118/150 Hit@3, MRR .7444 trên held. Có 105 phản hồi dẫn đúng nguồn đầu, 34 nguồn khác, 11 không dẫn. Không có mã lạ trong 139 trích dẫn | complete35/audit.json |
| 50 hội thoại hai lượt | 50/50 theo kiểm tra nguồn và từ chối. Không chấm hiệu quả dạy học | complete35/dialogue.json |
| Hồi quy | 240/240 câu cũ, 60/60 ca phạm vi, fresh 58/60 nguồn đầu | complete35 |

## Các lần chạy lỗi

- pc35 có hai ca gián đoạn do sửa backend trong lúc khởi động và một ECONNRESET khi thử lịch ôn. retry35 11/11. Đã giới hạn thử lại một lần cho GET mô phỏng lịch, đợi gỡ route. Không nới timeout.
- stable35 69/70 vì kiểm thử lịch tự đánh giá mới chạy với giao diện cũ. finalui 10/11 do tải lại trang Hôm nay vượt 30 giây khi nhiều bộ thử chạy đồng thời. clean35 sau đó qua trọn bộ.
- API contracts được tái sinh và không có diff kiểu dữ liệu. Tránh dùng output đã tồn tại. regress35 từ chối ghi đè báo cáo, các lượt sau dùng --output riêng.
- Không phát hành dựa trên các con số này. Còn thiếu nguồn, kiểm tra ý nghĩa lời dẫn, đánh giá của người mới và xác nhận giáo viên. Không chạy mobile.
