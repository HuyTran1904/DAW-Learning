# DAW Learning 15.0.1 · Nghiệm thu Gemini thật trên PC · text-4

**Chưa đạt trọn bộ G1–G6.** G1–G4 qua kiểm tích hợp thật, gồm G4 từng bị chặn ở text-3. G5 nhận HTTP 200 nhưng bộ lọc loại câu trả lời. Đã dừng ngay và không tự gửi lại. G6 chưa chạy vì cần G5 được áp dụng trên cùng bản dựng và cùng đợt.

## Điều kiện đã kiểm

- Nhánh `fix/daw-learning-15-0-1-coach-pc`, commit `58c908e1802ea0f66c9942a4b4a677c38e99effc`. Bản sửa G4 tại `4d17006`. Thay đổi mã chạy ngay trước thử nghiệm chỉ là định danh hợp đồng `15.0.1-text-4`.
- Kiểm riêng qua giao diện Studio, Windows PC, Edge headless. Kích hoạt ngày 29/12/2026 lúc 14:51:34, xác minh thu hồi lúc 14:52:23 giờ Việt Nam. Quyền dùng hằng ngày không đổi. Sổ sau thử nghiệm ghi `active=False`, `remaining=0`, `held=0`.
- Trước kích hoạt, 293/293 Python liên quan qua. Trên commit đã khóa, 102/102 Python, 3/3 Vitest, lint, TypeScript, build và 16/16 Edge đều qua. Các nhóm có ca trùng. Không chạy lại toàn bộ Edge. Có cảnh báo API AnyIO cũ của Starlette TestClient.
- Sáu ca mô phỏng qua trên cùng bản dựng. G5 và G6 mô phỏng giữ cùng dữ kiện, khác lời giải thích và bài thử. Không tính các ca đó vào kết quả thật.
- Dùng đúng model `gemini-3.1-flash-lite` ở cả năm biên nhận thật. Chỉ gửi phiếu văn bản tạo từ tình huống thử. WAV và MIDI tổng hợp được xử lý cục bộ, khớp từng byte với bộ mô phỏng. Không gửi câu hỏi, tệp hoặc sổ học cá nhân.

## Đối chiếu năm lần gửi

Mỗi ca đã gửi có một mã yêu cầu riêng và một lần gọi. Đối chiếu mã bản dựng, model, token và chi phí với sổ SQLite. Với G1–G4, cả sáu trường lời giảng đều được áp dụng và khớp nội dung trên Edge. G5 áp dụng 0 trường và giao diện giữ hướng dẫn cục bộ.

| Ca | Kết quả | Giờ gửi | HTTP | Token vào / ra | Thời gian xử lý | Ước tính USD |
| --- | --- | --- | --- | --- | --- | --- |
| G1 · Bỏ chọn | LIVE PASS | 14:51:42 | 200 | 547 / 219 | 2.500 ms | 0,00046525 |
| G2 · Lực trống | LIVE PASS | 14:51:50 | 200 | 537 / 249 | 2.438 ms | 0,00050775 |
| G3 · Kick và bass | LIVE PASS | 14:51:59 | 200 | 690 / 265 | 2.750 ms | 0,00057000 |
| G4 · Vị trí MIDI | LIVE PASS | 14:52:08 | 200 | 755 / 366 | 3.953 ms | 0,00073775 |
| G5 · WAV A/B | FAIL | 14:52:18 | 200 | 953 / 269 | 1.578 ms | 0,00064175 |
| G6 · Giảng lại | NOT RUN | — | — | — | — | 0 |

Tổng 3.482 token vào, 1.368 token ra. Google không tách số token suy luận trong năm biên nhận. Tổng token khớp từng lượt. Theo [giá Standard của Google](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite), 0,25 USD mỗi triệu token văn bản vào và 1,50 USD mỗi triệu token ra gồm suy luận. Chi phí ước tính lần này **0,00292250 USD**, gồm cả lần G5 bị loại. Cộng lịch sử 0,01327025 USD thành **0,01619275 USD**, dưới trần 0,10 USD. Số liệu dựa trên token, chưa phải hóa đơn.

## Rà soát lời giảng từ ảnh Edge

| Ca | Điểm quan sát và giới hạn | Cách tự kiểm |
| --- | --- | --- |
| G1 | Thẻ hiện đủ giữ Ctrl, nhấp vùng lưới trống rồi thả Ctrl và phương án Ctrl+D. Lời giảng chú ý nhiều đến màu nốt, vốn thay đổi theo giao diện. | Trên bản sao, kiểm mất vùng chọn nhưng vẫn đủ nốt và không đổi vị trí hoặc trường độ. |
| G2 | Có nghe kênh riêng và lưu ý nhạc cụ có thể không đáp ứng velocity. Cách gọi kick và hi-hat bằng tiếng Việt còn gượng. Câu tự kiểm chuyển sang độ dày của tiếng, chưa sát mục tiêu lực đánh. | Giữ tempo và vị trí, đổi riêng velocity rồi nghe kênh riêng và nghe chung để so điểm nhấn. |
| G3 | Thẻ xác nhận chưa có bản thu. Phản hồi nêu che lấp dưới dạng giả thuyết và đề nghị nghe cùng mức. Chưa thể quy cho dải tần cụ thể. | Lặp cùng một ô, nghe bass riêng rồi thêm kick. So khi kick vào và giữa hai cú. |
| G4 | Đã hỏi chọn ô để đếm phách. Cụm “lệch pha” không chính xác cho thay đổi thời điểm bắt đầu nốt MIDI. Lời giảng chưa nêu rõ hai hướng dịch như thẻ đo. | Mỗi bản có một đầu nốt ở mỗi ô, PPQ 480. Ô 1 từ 24 xuống 8 tick, B sớm hơn A 16 tick. Ô 2 từ 6 lên 18 tick, B muộn hơn A 12 tick. Thử gõ với click và nghe lại khi tắt click. Các số này chưa cho biết âm sắc hoặc chất lượng bản phối. |
| G5 | Lỗi `format / scope / explanation / level_vocabulary`. Không có lời giảng hợp lệ để chấm. | WAV 48 kHz, hai giây. Đo B trừ A bằng −6,020612 dB RMS. Sai khác cực đại giữa A và 2B là một bước PCM 16 bit. Nghe cùng mốc sau cân mức rồi đảo thứ tự. |
| G6 | Chưa có lượt thật. | Cần G5 hợp lệ trong cùng phiên cấp quyền. So dấu vân tay dữ kiện và kiểm lời giải thích, bài tập mới. |

**Giới hạn chẩn đoán G5.** Sau chuẩn hóa, có từ ngoài danh sách cho phép ở phần giải thích. Không lưu câu bị loại hay từ cụ thể. Hai câu đối chứng tự tạo dưới đây cùng trả về `level_vocabulary`. Đây là ví dụ ngoại tuyến, không phải lời Gemini.

- “Cân mức giúp bạn so sánh hai bản công bằng hơn.” là cách diễn đạt phù hợp với bài nhưng bị chặn.
- “Bản sau có thêm tiếng đàn mới ở cùng mốc.” suy diễn nhạc cụ khi chỉ có bằng chứng chênh mức.

Mã lỗi xác định bước từ chối nhưng chưa phân biệt được hai khả năng đó ở lượt thật. Việc chấm ở đây dựa trên giao diện và số đo. Chưa đo kết quả học, chưa thực hành trực tiếp trên FL Studio.

## Bằng chứng riêng trên máy

- Bản chạy `b30da6d48b8f77fadeffd00d1d42ad5c73f927c3d495d545c51140afddccd1cd`.
- Trang vào frontend `4f9810e94099e522bb729a9fc9b9d73e6ceed637f390d0fad25cc4a7c690ff7c`.
- Nhóm Python trước chốt `2798f9cf-fa1d-4f2d-8035-ec25de36361c`, nhóm Edge và build `7d6b5f3b-5989-406b-b153-72811e93d0ae`, mô phỏng `dry-1798530655050272400`.
- Biên nhận đã lọc, mã yêu cầu đã băm, dấu vân tay ảnh và trạng thái đóng tại `.local-grading/v151/gemini-151-t4-52f245ba-0194-4971-b79e-44d26fb47619/verification.json`.
- Đọc lại bằng `python -m tools.live15 --report` và `python -m tools.live15 --diagnostics` trên đúng hợp đồng. Không tiếp tục đợt đã thu hồi.
