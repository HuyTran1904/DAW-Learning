# Model trên PC

Trước sửa, MixCoach gửi local, model và device tới /mix-coach. cancellable_coach chuyển vào coach rồi _coach. Chỉ yêu cầu không xác định trên vòng hiện hành qua unresolved mới chạy classify và verify. _single ưu tiên tính toán, so sánh và ví dụ có sẵn. LocalPlanner hoặc generate chỉ chạy với bài còn phù hợp. Lỗi, thiếu nguồn hay không xác minh được sẽ bỏ kết quả. Vì vậy bench65 qua toàn bộ với 0 lần suy luận.

Giao diện gửi guided=true. Server dựng đáp án có kiểm chứng trước, rồi select chọn một mã từ các câu hỏi tự kiểm bằng Ollama loopback. Chỉ thay reflection sau khi đối chiếu nguồn, model, digest và schema. Các client cũ giữ lối gọi cũ. Tắt “Dùng Ollama trên máy” để bỏ qua suy luận. Bỏ qua dữ liệu cá nhân, audio, thiếu nguồn hoặc lệnh thuần quy tắc. Dùng chung một suất, seed 5001, ngữ cảnh 3072, tối đa 48 token sinh, 4 luồng, mặc định CPU. Trạng thái đóng góp và thông tin kỹ thuật nằm trong bài.

## Hợp âm D9 gồm những nốt gì?

Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, digest 0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0. Edge cold71 1d538f và warm71 f27650. CPU 100% bộ nhớ model. Cùng input 2ecef91ef46d1369ac4181c3bb1f0bd8b2f27d910ce726d954652086787bcdbe, 364/7 token, 9813,47 và 607,61 ms gồm tải 4716,5 và 5,3 ms. Hai lần trả pick=notes, hiển thị câu hỏi đọc nốt D9 từ thấp lên cao theo Jazz Chord Basics. Tắt AI trả câu tự kiểm chung, 0 lần. fallback71 a8be04 dùng DAW_DISABLE_LOCAL_MODEL=1 trên server thử, kiểm lại câu gốc. Không suy ra hiệu quả học tập từ hai lần gọi.

## Ý định

real72 0f334e, Edge gửi “Kể mình nghe vì sao chọn vòng này” sau vòng R&B Rê thứ. CPU, 1414,88 ms, 129/9 token, pick=explain, áp dụng vào routing và hiển thị AI đọc yêu cầu. Bản gốc giữ revision, không có clip. modes72 kiểm cùng 372 lượt mỗi nhánh. Mười hai đề xuất được áp dụng, tắt AI vẫn đúng bằng nhau. Không có căn cứ bật mặc định.

## Nhận xét

live76 0a0c04, Edge bấm Tại sao và nộp bản B sau A ngoại tuyến. Xếp bè dùng b2-v2-measure và b4-v3-listen. Hi-hat dùng b4-grid-measure và b4-grid-listen. Hook dùng b4-entry-measure và b4-entry-listen. Sáu lần gọi Qwen 4B CPU từ 4619 đến 7775 ms. Kiểm lại A và B khi tắt model, kết quả số không đổi. Đây là lựa chọn từ các hướng dẫn đã giới hạn. Không đo độ hay của lời giảng bằng tỷ lệ áp dụng.

## Kiểm lại trên c845f42

live80 7be243 chạy 5 ca Edge. Tám yêu cầu suy luận 4B CPU đều nhận kết quả và dùng trên giao diện, gồm 1 giải thích ý định, 1 tự kiểm D9 và 6 nhận xét. fallback80 70d48e quay về ngoại tuyến khi tắt model ở server, 0 lần suy luận. model80 1f1adf lặp đối chứng đã khóa trên ứng viên. 0,5B dùng 44/52 và 4B dùng 50/52. Không cộng với lượt phát triển để tăng mẫu. Traces của bài công khai nằm riêng tại máy.
