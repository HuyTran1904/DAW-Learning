# Gemini · ứng viên PC 13

Đợt 12 đã dùng hết ba suất. Giữ nguyên lịch sử. Đợt 13 mặc định 0 lượt. `python -m tools.live13 --report` đọc riêng sổ bền vững ở chế độ chỉ đọc. `python -m tools.live13 --dry-run` chạy Edge với transport mô phỏng, ngân sách giả lập riêng và chỉ số giả lập tách khỏi đối soát. Không đưa log, sổ, dữ liệu học hoặc key vào gói. Không công nhận dry-run là kết quả model thật.

Đã đối chiếu [model](https://ai.google.dev/gemini-api/docs/models), [structured output](https://ai.google.dev/gemini-api/docs/structured-output) và [bảng giá chuẩn](https://ai.google.dev/gemini-api/docs/pricing#gemini-helium) ngày 27/12/2026. Giữ gemini-helium ở 1,50 USD cho một triệu token vào và 7,50 USD cho một triệu token ra gồm suy luận. Dự phòng 14.000 vào và 1.280 ra cho mỗi lần sinh, 0,0306 USD/lượt. Kiểm lại giá trước khi cấp. Chỉ kiểm khả năng truy cập model bằng metadata trong lượt được cấp, không sinh thử để dò.

Khi bản ứng viên đã khóa, nguồn và giá vẫn phù hợp, chủ máy đã chọn Gemini và đồng ý trong Hồ sơ, có key backend và đủ ngân sách tháng, **chỉ chủ máy** chạy một lần ở PowerShell thường trong thư mục gốc nếu muốn duyệt cả đợt.

```powershell
.\.venv\Scripts\python.exe -m tools.live13 --approve-and-run PC13-G1-G3-3calls-USD0.10
```

Hạn mức nhỏ hơn luôn thắng. Không đổi trần tháng. Quyền gắn với epoch của đồng ý, phạm vi, model, phiên bản và sổ gốc. Thu hồi bằng đổi nhà cung cấp về ngoại tuyến. Đổi thiết lập làm vô hiệu quyền cũ. Khi đã cấp mà bị ngắt, `--run` chỉ chọn ca còn lại. Các lỗi sau giữ chỗ vẫn tiêu thụ suất. Không giải phóng tiền nếu chưa có bằng chứng. Runner chạy tuần tự dry rồi live và dừng ở lỗi đầu. Biên nhận nằm ở .local-grading/v13/receipts theo lượt. Không lưu prompt người học.

Đặt DAW_LESSON13=1 để thử hợp đồng pc-13.1, mặc định tắt để giữ LessonChoice. G1 thử kiến thức Piano roll, G2 so hai ô khác chiều, G3 giữ nhịp và đổi đường truy xuất khi nhầm FPC. Model chọn trọng tâm, thứ tự dẫn chứng, giả thuyết, cách luyện và tự kiểm trong các phương án ràng buộc. Backend dựng trường có số, giới hạn và tên thao tác. Câu tự do chưa kiểm chứng không được hiện. Dự phòng về bài tại máy khi thiếu dữ liệu hoặc sai hợp đồng. Chưa có thẩm định sư phạm độc lập.

Bản b95049f kiểm mô phỏng tại .local-grading/v13/receipts/1798360628620142300. Biên nhận đã lọc trong dry-run.json chỉ xác nhận đường xử lý và DOM. Mọi lượt, token và số tiền nằm trong tệp đó đều là dữ liệu kiểm thử mô phỏng. Đối soát thật qua --report ở sổ gốc trả về 0 được cấp, 0 yêu cầu, 0 USD giữ và 0 USD ghi nhận. BLOCKED G1–G3. Không có bằng chứng live cho phiên bản này.
