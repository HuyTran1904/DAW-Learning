# Gemini · ứng viên PC 13

Đợt 12 đã dùng hết ba suất. Giữ nguyên lịch sử. Đợt 13 mặc định 0 lượt. `python -m tools.live13 --report` đọc riêng sổ bền vững ở chế độ chỉ đọc. `python -m tools.live13 --dry-run` chạy Edge với transport mô phỏng, ngân sách giả lập riêng và chỉ số giả lập tách khỏi đối soát. Không đưa log, sổ, dữ liệu học hoặc key vào gói. Không công nhận dry-run là kết quả model thật.

Đã đối chiếu [model](https://ai.google.dev/gemini-api/docs/models), [structured output](https://ai.google.dev/gemini-api/docs/structured-output) và [bảng giá chuẩn](https://ai.google.dev/gemini-api/docs/pricing#gemini-helium) ngày 27/12/2026. Giữ gemini-helium ở 1,50 USD cho một triệu token vào và 7,50 USD cho một triệu token ra gồm suy luận. Dự phòng 14.000 vào và 1.280 ra cho mỗi lần sinh, 0,0306 USD/lượt. Kiểm lại giá trước khi cấp. Chỉ kiểm khả năng truy cập model bằng metadata trong lượt được cấp, không sinh thử để dò.

## Đối soát đợt đã chạy

Chủ máy đã cấp và sử dụng đủ 3/3 lượt vào ngày 27/12/2026. Không chạy lại lệnh cấp quyền hoặc lệnh sinh. Hai lệnh sau chỉ đọc dữ liệu trên máy gốc.

```powershell
.\.venv\Scripts\python.exe -m tools.live13 --report
.\.venv\Scripts\python.exe -m tools.accept13
```

Lệnh đầu cho biết trạng thái ngân sách. Lệnh sau đối chiếu từng biên nhận với sổ gốc mở chỉ đọc, tệp index.html của bản dựng, lượt mô phỏng đi trước và các nguồn thực dùng. Thiếu sổ hoặc biên nhận thì báo BLOCKED. Không cần tạo sổ thay thế. Xem [kết quả đã lọc](live-results.json). Không lưu ảnh, văn bản câu hỏi, khóa hay sổ vào Git.

| Ca | Nguồn hoặc số đo đã dùng | Token vào / ra | Thời gian gọi | USD ước tính |
|---|---|---:|---:|---:|
| G1 | fl-edit, rút mép phải nốt và giữ đầu nốt | 828 / 81 | 2.266 ms | 0,0018495 |
| G2 | M0 và M1, kiểm ô 2 trước vì B lệch thêm một nhát dù ô 1 tốt lên | 929 / 78 | 3.297 ms | 0,0019785 |
| G3 | Agent bỏ FPC, Graph lấy fl-velocity và fl-peq2, Gemini dùng S0 và S1 | 868 / 79 | 3.422 ms | 0,0018945 |

Cả ba ca trên 7cf44c3 cùng mã ứng dụng be80fc8 và cùng bản dựng. Mỗi ca trả HTTP 200 một lần, trạng thái applied, đã kiểm DOM và xem ảnh Edge. Tổng 2.625 token vào, 238 token ra, 0 token suy luận được ghi nhận. Ước tính 0,0057225 USD theo sổ tại máy, chưa có hóa đơn để đối chiếu. Còn 0 lượt và 0 USD tạm giữ. Không thay trần tháng hoặc bật cờ mặc định. Bằng chứng gốc nằm ở .local-grading/v13/receipts/1798370253641906100 trên máy kiểm.

Đặt DAW_LESSON13=1 để thử hợp đồng pc-13.1, mặc định tắt để giữ LessonChoice. G1 thử kiến thức Piano roll, G2 so hai ô khác chiều, G3 giữ nhịp và đổi đường truy xuất khi nhầm FPC. Model chọn trọng tâm, thứ tự dẫn chứng, giả thuyết, cách luyện và tự kiểm trong các phương án ràng buộc. Backend dựng trường có số, giới hạn và tên thao tác. Câu tự do chưa kiểm chứng không được hiện. Dự phòng về bài tại máy khi thiếu dữ liệu hoặc sai hợp đồng. Chưa có thẩm định sư phạm độc lập.

Bản be80fc8 kiểm mô phỏng tại .local-grading/v13/receipts/1798367803559445600. Biên nhận đã lọc trong dry-run.json chỉ xác nhận đường xử lý và DOM. Mọi lượt, token và số tiền nằm trong tệp đó đều là dữ liệu kiểm thử mô phỏng.
