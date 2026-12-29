# DAW Learning 15.0.1 trên PC · Sửa sau lượt Gemini ngày 29/12/2026

**Nghiệm thu sau sửa** · [Kết quả Gemini thật trên PC](GEMINI-LIVE-PC.md) ghi 6/6 ca đạt tích hợp trên `db9878a`. Đã thu hồi quyền. Báo cáo có các lần trượt, chi phí gồm khoản dự phòng cũ và giới hạn diễn đạt ở G6. Các mốc dưới đây thuộc đợt trước. Xem thêm [text-4](GEMINI-TEXT-4.md), [text-5](GEMINI-TEXT-5.md) và [bản sửa WAV](WAV-AFTER-TEXT-5.md).

**Phạm vi nghiệm thu lần này là ngoại tuyến và mô phỏng.** Không gọi Gemini, không kiểm metadata qua mạng và không gửi tệp cá nhân. Không sửa quyền, ngân sách, model hoặc hợp đồng `15.0.1-text-2`. Sổ thật tiếp tục ghi G1–G5 của lượt trước, không có khoản treo. Chi phí API phát sinh trong lần sửa là 0 USD.

## Kết quả theo tình huống

| Ca | Bằng chứng trước sửa | Cách kiểm lại sau sửa |
| --- | --- | --- |
| G1 | Biên nhận thật hợp lệ nhưng lời giảng thiếu điều kiện giữ Ctrl. | Thẻ ứng dụng cung cấp thao tác đã đối chiếu. Trong Piano roll, giữ Ctrl, nhấp vùng trống trên lưới rồi thả Ctrl. Có thể dùng Ctrl+D. Thử trên bản sao, kiểm vùng chọn biến mất, số nốt, vị trí và trường độ giữ nguyên. Bộ kiểm từ chối chỉ dẫn chuột trái ngược trong lời giảng. |
| G2 | Qua kiểm tích hợp thật. | Kiểm hồi quy thay đổi lực kick và hi-hat, giữ tempo. Nếu chưa nghe khác, kiểm nhạc cụ có đáp ứng lực đánh. |
| G3 | Hướng dẫn cũ kết luận lấn âm dù chưa có bản thu. | Thẻ tách dữ kiện, giả thuyết, tự kiểm và giới hạn. Nghe riêng bass rồi cùng kick, giữ mức bass và lặp đúng ô. So ngay lúc kick vào với khoảng giữa hai cú. Chưa có căn cứ yêu cầu nén khi cả hai vẫn rõ. |
| G4 | Thẻ đo có hai hướng thay đổi nhưng lời giảng chưa giải thích rõ từng ô. | Ô 1 từ 24 xuống 8 tick, B sớm hơn A 16 tick và sát lưới hơn. Ô 2 từ 6 lên 18 tick, B muộn hơn A 12 tick và xa lưới hơn. Đó là tiến và lùi nếu mục tiêu là bám lưới. Với mục tiêu giữ độ nhún, tự gõ theo điểm nhấn khi bật rồi tắt click. MIDI chưa cho biết âm sắc hoặc chất lượng âm thanh. |
| G5 | HTTP 200, `format / scope`. Không có trường hay lời bị loại để xác định nguyên nhân cụ thể. | Với cặp WAV chỉ chênh mức, nghe cùng mốc sau cân mức rồi đảo thứ tự. Chấp nhận nghe như nhau. Tín hiệu quá nhỏ thì chưa thể kết luận. Kiểm mã chẩn đoán theo từng trường và dữ liệu bị loại không xuất hiện trong kết quả hoặc biên nhận. |
| G6 | Chưa chạy thật vì G5 chưa được áp dụng. | Cùng cặp WAV, cùng dữ kiện, cùng bản dựng. Yêu cầu giải thích dễ hơn. Đối chiếu dấu vân tay để tránh lặp lời giải thích hoặc bài thử ngay cả khi đổi hoa thường, dấu câu và mở cửa sổ mới. |

Thao tác G1 theo [Piano roll của Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm) và [Deselect trong trình đơn Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_menu.htm). Nhấp trái ở chế độ Draw có thể thêm nốt nếu không giữ Ctrl. Kiểm trên giao diện DAW Learning và đối chiếu tài liệu, chưa tự thao tác trong FL Studio.

Ở G4, hai khái niệm dễ nhầm là hướng dịch của nốt và khoảng cách tới đường lưới gần nhất. Với PPQ 480, khi A ở tick 55 và B ở 65, B muộn hơn 10 tick. Mốc gần nhất chuyển từ 0 sang 120 và khoảng cách vẫn là 55 tick. Kiểm cả hai hướng dịch và trường hợp đi qua cùng một mốc.

## Chẩn đoán G5

Trên nhóm đối chứng mô phỏng ban đầu, cả 5 câu hợp lệ đều bị chặn và 5 trong 8 câu vượt bằng chứng được cho qua. Sau sửa, 5 câu hợp lệ qua và 8 câu vượt bằng chứng bị chặn. Bộ kiểm nhận dạng cụm từ trong ngữ cảnh đo, chẳng hạn phân biệt “tập trung” với “trùng”. Các trường vẫn phải bám sát nhiệm vụ, không cho suy diễn âm sắc, thay đổi tín hiệu, hướng chênh mức hoặc khả năng nghe.

Khi loại vì phạm vi, biên nhận ghi `gate=scope`, chỉ số `field`, tên `field_name` và mã `category`. Ví dụ, `level_vocabulary` cho từ ngoài phạm vi, `level_topic` cho câu lạc đề, `level_direction` cho khẳng định hướng chênh mức, `signal_content` cho suy diễn nội dung tín hiệu, `listener_assumption` cho kết luận thay người nghe và `uncertain_match` cho khẳng định trùng khi chưa đủ dữ liệu. Không ghi câu bị loại hay từ gây lỗi. Kiểm cả sáu trường qua SQLite riêng.

Các câu trên do nhóm kiểm thử xây dựng. Không thể dùng chúng để xác định nguyên nhân của G5 thật lần trước. Danh sách từ và các quy tắc vẫn có thể nhận nhầm cách diễn đạt mới. Khi chưa xác minh được, ứng dụng giữ hướng dẫn cục bộ.

## Bằng chứng kiểm thử cục bộ

Chạy trên nhánh `fix/daw-learning-15-0-1-coach-pc` từ mốc `06dfe14` với các thay đổi trong thư mục làm việc. Dùng Edge headless với một worker, cấu hình 00. Bảng liệt kê từng lượt vì có ca chạy lặp lại sau khi sửa.

| Lượt | Kết quả | Mã thư mục thuộc `.local-grading/v151` |
| --- | --- | --- |
| G5 trước sửa, đối chứng cho phép và từ chối | Chặn nhầm 5/5, lọt 5/8 | `21c85fdf-2ef5-4b97-b503-67927674d184` |
| Hồi quy 8 tệp trình duyệt | 369/369 Python, 8/8 Vitest, lint, TypeScript, build, 43/43 Edge | `fe5f3494-d2a7-4c2d-85c0-cd340cca5f6f` |
| Hồi quy Python bổ sung | 1.160/1.160 ca điều hướng, hội thoại, nguồn, phiếu, biên nhận và trình chạy | `bbbe50e4-2844-4bfa-b7d4-b11bacfabc87` |
| Phân biệt hướng dịch với mốc trước khi sửa | 5/5 ca mới trượt | `3bccdcab-74f5-4952-b9d8-1bae7cf724ca` |
| Sau sửa mốc, nút G1 và nhãn phí mô phỏng | 374/374 Python, 8/8 Vitest, lint, TypeScript, build, 16/16 Edge | `06dbe8c6-d9cc-4e34-9507-f70a753071dc` |

Hai lượt Edge trên không có ca thiếu, bỏ qua, chạy lại hoặc không ổn định. Đã xem ảnh thẻ G1, G3, G4, G5 và G6. Có một cảnh báo Python về API `BlockingPortal` của AnyIO trong Starlette TestClient. Không chạy toàn bộ bộ kiểm thử trình duyệt.

**G1–G6 đều MOCK PASS** với `python -m tools.live15 --dry-run` trên bản dựng trước khi bổ sung đối soát biên nhận. Sáu yêu cầu riêng trong sổ mô phỏng, mỗi ca áp dụng đủ sáu trường. Mã yêu cầu, dấu vân tay nội dung trên Edge, biên nhận SQLite và bản dựng khớp nhau. G5 và G6 có cùng bằng chứng, khác lời giải thích và bài thử. Tệp thử nằm trong `.local-grading/v15/dry-1798517906126781600`. Xem `post-live-checks.json` trong thư mục kiểm sau sửa để đối chiếu các dấu vân tay cục bộ.

- SHA-256 mã chạy `f00d46a22462d6795c28cd3284a61b32f4b8cd1c4867dda518a3eb3d39f2185f`
- SHA-256 trang vào frontend `bfab92db643c9b3dd05df32c5e1889989b083b5478171dcfa9ac22dee36a11bf`

## Kiểm tiếp việc từ chối phản hồi và giảng lại

Ngày 29/12/2026, bản sửa tiếp theo vẫn thuộc 15.0.1. Không dùng quyền thật, không thay đổi hợp đồng, model, hạn mức hoặc lịch sử chi.

- Thêm 26 đối chứng cho thao tác xóa nhầm, kết luận che lấp, suy diễn từ MIDI, so mức phát và câu nói rõ giới hạn. Trước sửa có 24 ca trượt. Sau sửa 307/307 kiểm thử liên quan qua. Mã `level_mismatch` nhận diện khẳng định chênh lệch mức còn lại khi chưa có phép đo xác nhận.
- Trước sửa 18 trong 19 kiểm thử mới về số liệu và biên nhận trượt. Có trường hợp lời giảng mô phỏng vẫn hiện khi không đối soát được token. Bản sửa giữ nguyên khoản dự phòng khi chưa thể xác minh, không áp dụng lời giảng và chặn hỏi tiếp từ lượt đó. G6 kiểm lại G5 theo sổ, bản dựng, phiên cấp quyền, dữ kiện, số token, chi phí và dấu vân tay. Một mẫu phản hồi thành công cũ thiếu số liệu sử dụng đã được bổ sung số liệu thử, kèm ca riêng để kiểm việc từ chối khi thiếu số liệu. Nhóm liên quan qua 181/181.
- Qua 100/100 kiểm thử chẩn đoán, đối soát và trình chạy. Có thể chạy `.\.venv\Scripts\python.exe -m tools.live15 --diagnostics` từ thư mục dự án để xem quyết định đã ghi, không cần kết nối mạng. `recorded` chỉ có nghĩa là sổ lưu đủ tên trường đã áp dụng. Với G5 thật cũ, mã `scope` còn nguyên, trường và loại vi phạm đều `unknown`. G6 là `not_sent`. Không dùng giá trị thiếu để suy đoán nội dung.
- Ba ca Edge mới dùng WAV tổng hợp, bộ lọc thật của ứng dụng và phản hồi mô phỏng. Trước sửa 2/3 ca còn thông báo chung. Sau sửa cả ba ca đều giữ thẻ đo, không lộ lời bị loại và không gửi lại. Khi lời giảng lặp, người học vẫn xem được ví dụ đơn giản trên máy.

### Lượt kiểm cuối của phần bổ sung

Nhóm hội thoại qua 97/97 Python, 3/3 Vitest, lint, TypeScript, build và 16/16 Edge headless. Không cộng các nhóm vì có phần trùng. **G1–G6 đạt 6/6 MOCK PASS**. Cả sáu mã yêu cầu riêng đều khớp giữa sổ mô phỏng và giao diện. G6 giữ nguyên bằng chứng G5 và đổi cách giải thích cùng bài thử. Kết quả thật trên bản sửa vẫn là **NOT RUN**.

- Biên nhận và ảnh mô phỏng tại `.local-grading/v15/dry-1798518736779139900`.
- Kết quả đối chiếu tại `.local-grading/v151/79a4e088-1554-4991-87ef-8d3ea95aec76/post-live-checks.json`.
- SHA-256 mã chạy `55e61b2f7d771e36283f8f8cee5fb40f5ea39e4abb91be154c53d33bcecc26f5`.
- SHA-256 trang vào frontend `4f9810e94099e522bb729a9fc9b9d73e6ceed637f390d0fad25cc4a7c690ff7c`.

## Đợt thật ngày 29/12/2026, hợp đồng 15.0.1-text-3

**Đợt kiểm trên `e3d49ab` dừng tại G4.** Không áp dụng trạng thái của bản cũ ở trên cho đợt này. Model thực nhận `gemini-3.1-flash-lite` khớp cả bốn yêu cầu. Mỗi mã đã gửi đúng một lần. Quyền kiểm riêng kích hoạt qua Studio lúc 11:46:35 và đã xác minh thu hồi lúc 11:47:06 giờ Việt Nam. Không đổi quyền hằng ngày. Chỉ gửi phiếu thử tổng hợp.

| Ca | Tích hợp | HTTP | Token vào / ra | ms | USD ước tính | Rà hướng dẫn |
|---|---|---|---|---|---|---|
| G1 | LIVE PASS | 200 | 545 / 234 | 1.828 | 0,00048725 | Thẻ hiển thị đầy đủ giữ Ctrl, nhấp lưới trống và thả Ctrl. Lời giảng hướng dẫn quan sát vùng chọn. |
| G2 | LIVE PASS | 200 | 506 / 183 | 1.516 | 0,00040100 | Thử nghe kênh riêng, chú ý điểm nhấn. Phần giải thích còn chung chung. |
| G3 | LIVE PASS | 200 | 660 / 264 | 2.109 | 0,00056100 | Nêu giả thuyết và cách nghe bass riêng rồi cùng kick. Nên dùng từ cụ thể hơn về thời điểm kick vào. |
| G4 | FAIL | 200 | 755 / 354 | 1.937 | 0,00071975 | `scope / follow_up / midi_audio`. Không áp dụng trường nào, giữ thẻ MIDI. Không có câu bị loại để xác định từ hay ý cụ thể. |
| G5 và G6 | NOT RUN | — | — | — | 0 | Dừng sau G4. |

Theo [bảng giá Standard của Google](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite), 2.466 token vào và 1.035 token ra tương ứng khoảng 0,002169 USD. Không có trường token suy luận riêng. Tổng sổ 0,01327025 USD, không có khoản treo. Đây là chi phí ước tính theo token. Đã đọc ảnh và đối chiếu SQLite, mã bản dựng, sáu trường cùng dấu vân tay giao diện ở G1–G3. Xem `.local-grading/v151/gemini-151-t3-92159fe2-c941-49e8-884f-fd3ea7ac20c5/verification.json` và `REVIEW.md` cục bộ.

Trước khi gửi, 279 ca liên quan qua. Bản khóa qua 98 Python, 3 Vitest, lint, TypeScript, build và 16/16 Edge headless, sau đó 6/6 ca mô phỏng với `dry-1798519557495033100`. Hai phiếu 36 cặp mới ở `.local-grading/v151/d960728d-9656-450d-b96c-6f0f81ce2592/forms` chưa có điểm người chấm.

## Sửa tiếp sau khi đóng đợt text-3

Đối chứng tự tạo cho thấy có thể chặn nhầm câu hỏi xác định phách, ví dụ khi “hay” dùng để hỏi lựa chọn, đồng thời có thể bỏ lọt câu ngầm kết luận âm thanh bớt đục. Trước sửa 6/12 ca trượt, gồm 4 câu hỏi trung tính, 1 kết luận thiếu căn cứ và 1 lỗi hướng dẫn model. Không suy ra câu bị loại của G4 từ các ví dụ này.

Giới hạn ngoại lệ ở câu hỏi hoàn chỉnh về vị trí hoặc cách đếm phách. Câu ghép kèm phán xét âm sắc vẫn bị chặn. Câu hỏi tiếp theo ưu tiên chọn ô để gõ. Bổ sung hướng dẫn từ vựng theo mục cho WAV, giữ nguyên danh sách từ và để model tự viết cả sáu câu. Sau sửa, hai nhóm kiểm tra liên quan qua 335/335 và 284/284, có ca trùng giữa hai nhóm.

Trên commit `4d17006`, qua 413/413 Python, 8/8 Vitest, lint, TypeScript, build và 5/5 Edge headless liên quan. Đã xem ảnh hai ô MIDI thay đổi trái chiều và đường dự phòng khi bài giảng lặp lại. `dry-1798519877323066100` qua 6/6 MOCK PASS, gồm đối chiếu biên nhận, sáu trường hiển thị và kiểm G6 giữ nguyên bằng chứng G5. Mã chạy `4ae331089171519d1dfb164f2d4612b2e207da4a297709469f092a24a2c9c6ff`. Kết quả đối chiếu tại `.local-grading/v151/7936fffd-b5b6-4146-99a5-eea0cc8456c3/post-live-checks.json`.

## Điều kiện kiểm thật tiếp theo

**Bản sửa sau G4 chưa được nghiệm thu bằng Gemini thật.** Kết quả đợt thật trước vẫn là FAIL. Mô phỏng kiểm được đường đi của dữ liệu, bộ lọc và giao diện. Chất lượng câu thực tế của Gemini, nhất là khả năng giảng lại tự nhiên, vẫn cần đánh giá riêng.

Đợt text-3 đã đóng sau G4. Sổ còn 0 lượt được phép, tổng ước tính 0,01327025 USD và khoản treo 0 USD. Không dùng hai lượt chưa gửi để tiếp tục đợt đã thu hồi. Nghiệm thu thật trên bản sửa cần quyền riêng cho đợt mới. Chưa có điểm chấm của học viên hoặc kiểm bằng tai trên FL Studio.

### Mốc lịch sử trước khi mở text-3

Ở đợt text-2, đọc `tools.live15 --report` trước và sau mô phỏng cho cùng trạng thái. Model cấu hình `gemini-3.1-flash-lite`, quyền ma trận tắt, còn 0 lượt được phép, tổng lịch sử ước tính 0,01110125 USD, khoản treo 0 USD. Quyền hằng ngày giữ nguyên. G1–G5 đã dùng mã ca trên hợp đồng cũ. Không thể dùng `--resume` để gửi lại G5. G6 cần G5 hợp lệ trong cùng đợt trên cùng bản dựng. Cần chốt bản sửa và có phê duyệt riêng cho đợt kiểm mới, với mã hợp đồng kiểm thử được phép, trước khi gửi. Không đặt lại sổ hay ngân sách.
