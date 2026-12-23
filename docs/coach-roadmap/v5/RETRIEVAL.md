# Truy xuất · đóng băng cấu hình 5.7 trên tập mở

Chọn FTS5 ngoại tuyến, giữ bộ lọc theo DAW. Không bật MiniLM mặc định. Đo bằng tools.retrieval57, run 20261223-150842-598cfa-compare57. Mỗi ô lần lượt là số đúng đầu, số đúng trong ba vị trí đầu và MRR@5.

Tập | N | FTS5 | MiniLM | Kết hợp | Xếp lại | Có bộ lọc | p95 so sánh (s)
---|---|---|---|---|---|---|---
dev | 150 | 150 / 150 / 1.0000 | 0 / 0 / 0.0000 | 150 / 150 / 1.0000 | 24 / 24 / 0.1600 | 150 / 150 / 1.0000 | 0.0506
devFL | 150 | 149 / 149 / 0.9933 | 0 / 0 / 0.0000 | 149 / 149 / 0.9933 | 24 / 24 / 0.1600 | 149 / 149 / 0.9933 | 0.0482
panel | 24 | 21 / 21 / 0.8750 | 1 / 2 / 0.0625 | 21 / 21 / 0.8750 | 15 / 15 / 0.6250 | 21 / 21 / 0.8750 | 0.0541

Index `b6d03e050216f597e143bf2d8c40b982069fb23727911e8311e9c384825605fe`, encoder `2c4055b12046f11709e9df2c122e59ffbdc2f900`. Chỉ 59 chương được phép nhúng. Không có nguồn đích chung trên dev và devFL, chỉ 2/24 trên panel. Trong hai câu đó, FTS5 đúng đầu 2/2 và MiniLM 1/2. Thiếu độ phủ khiến không thể kết luận chất lượng tương đối của encoder. p95 tính cho phép so sánh, không phải thời gian phản hồi toàn ứng dụng.

- dev có 150 nguồn chính đúng, 0 lượt không nguồn, 0 lượt hỏi lại và 0 nhận xét ngoài dự kiến.
- devFL có 149 nguồn chính đúng, 1 lượt không nguồn, 1 lượt hỏi lại và 0 nhận xét ngoài dự kiến.
- panel có 21 nguồn chính đúng, 1 lượt không nguồn, 1 lượt hỏi lại và 0 nhận xét ngoài dự kiến.

Panel FL trong tools/open_fl57.tsv do dự án biên soạn, chưa được thẩm định độc lập. Khớp nguồn chưa chứng minh nội dung giảng đúng. Kiểm phát biểu với nguồn và người dạy chấm câu lệch ý đều NOT_RUN. Tách các kết quả này khỏi hai phép đo khóa.

## Hai phép đo sau đóng băng · 60b0340

Chỉ xem báo cáo tổng hợp của finalGeneral và finalFL. Mỗi lượt 150 câu, ngưỡng tương ứng 85%, 92%, 0,90. Mã kiểm nguồn và phát lại đạt cả hai. Không sửa nhãn hoặc tiếp tục điều chỉnh theo điểm khóa.

Cấu hình | Hit@1 | Hit@3 | MRR@5 | Nguồn chính đúng | Không nguồn | Kết quả
---|---|---|---|---|---|---
Chung | 128 | 140 | 0,8911 | 126 | 6 | FAIL MRR
FL Studio | 126 | 139 | 0,8811 | 124 | 5 | FAIL Hit@1 và MRR

Không có mã nguồn lạ hoặc lệch thứ tự, trích dẫn, câu trả lời khi phát lại. Chỉ số không đổi so với 4.0. Chưa đủ bằng chứng về giảng dạy.
