# DAW-Learning PC · Master Prompt v19.5–v20.5

Hãy làm việc trực tiếp trong repository DAW-Learning đang mở. Triển khai từ mã nguồn, dữ liệu bài học và giao diện đến kiểm thử. Đọc hết prompt, nêu kế hoạch tối đa 7 bước rồi bắt đầu sửa. Sau mỗi chặng, chạy kiểm thử liên quan, sửa lỗi do thay đổi gây ra và tiếp tục. Chỉ dừng khi có trở ngại thực sự. Một bản kế hoạch, bộ khung giao diện hoặc danh mục bài học chưa đủ để bàn giao.

## Đích đến cho người học

Một học viên chưa biết nhạc và chưa cài FL Studio mở “Hôm nay”, nghe một ô trống, tự đặt lại tiết tấu, tìm phách bị lệch, rồi dùng chính đoạn vừa làm để phát triển phần trống. Học viên lần lượt thêm bass, hợp âm, giai điệu, phát triển thành hai phần trong 16 ô và nghe lại bản xuất. Sau một tuần, họ có thể tự làm một đề khác và giải thích ít nhất một lựa chọn âm nhạc.

Mỗi kỹ năng phải trả lời được ba câu hỏi. Người học làm được việc gì? Bằng chứng nào cho biết họ đã tự làm? Nếu chưa làm được thì bước nhỏ tiếp theo là gì?

**Giữ nguyên AI.** Không nâng cấp Coach, model, prompt hệ thống, Gemini, RAG, embeddings, huấn luyện, tài khoản hay dịch vụ từ xa. Không thêm yêu cầu khóa API. Mọi luồng mới chạy trên máy khi tắt AI và chặn Internet bên ngoài sau khi cài đặt. Dùng quy tắc nhạc lý, bộ phát âm thanh cục bộ, bài tập cơ bản tự biên soạn và phản hồi theo loại lỗi. Không sao chép khóa học, bản nhạc thương mại hoặc giao diện độc quyền.

## Điểm xuất phát và cách bàn giao

- Repo https://github.com/HuyTran1904/DAW-Learning · nhánh tham chiếu `feature/project-learning-pc` · mốc review `d8b917e5f3f332af48eedae75322478d4009b8d3`. Kiểm tra AGENTS.md có hiệu lực, trạng thái Git, HEAD, nhánh, README, TASKS, cấu hình build và kiểm thử. Dùng phiên bản kế thừa phù hợp đang mở. Kiểm chứng lại từng nhận định nếu mã đã đổi. Các mốc dưới đây dùng để chia việc, không tự đổi phiên bản phát hành, reset, push, merge, tag hoặc ghi đè phần người dùng đang sửa.
- Đọc `docs/FOUNDATION-PC.md`, `docs/FOUNDATION-PILOT.md`, `docs/audit/FOUNDATION_MAP.md`, `docs/audit/LESSON_AUDIT.csv` và các bài liên quan trong `coach/depth91/`. Lần từ giao diện đến API, thuật toán chấm, kho lưu, xuất bản sao và khôi phục. Tìm theo hành vi nếu đường dẫn thay đổi.
- Kiểm tra trước các file `api/foundation.py`, `api/foundation_drills.py`, `api/foundation_journal.py`, `api/foundation_piece.py`, `api/backups.py`, `frontend/src/Foundation*.tsx`, `frontend/src/foundationScore.ts`, màn Hôm nay, các công cụ luyện tai, bàn phím và hòa âm có sẵn. Tận dụng logic hiện có. Giữ một nguồn quy tắc chấm thống nhất. Không xây thêm LMS, trình phát hay DAW thứ hai.
- Dùng hồ sơ và thư viện thử riêng. Ghi kết quả ban đầu. Bảo toàn mã bài, URL, hồ sơ, sổ, nháp, lịch sử, lịch ôn, bản nộp, WAV, sao lưu và dữ liệu cũ. Kiểm tra đọc dữ liệu v19.4, nâng cấp lặp lại và khôi phục trên bản sao. Không sửa thư viện học tập thật.
- Viết giao diện và tài liệu bằng tiếng Việt dễ hiểu. Gặp thuật ngữ mới thì cho nghe hoặc nhìn thấy trước, giải nghĩa ngắn và kèm tên tiếng Anh khi cần thao tác trong DAW. Người biết DAW có thể vào thẳng bài nhạc lý. Người đã biết nhạc có thể bỏ qua phần nhập môn. Không khóa thư viện.
- Duy trì một bảng tiến độ trong `docs/FOUNDATION-V20.md` với từng mốc, file đã sửa, đường vào, kiểm thử, kết quả và việc còn lại. Nếu phiên làm việc bị ngắt, đọc lại bảng, diff và kết quả thực tế, tiếp tục từ tiêu chí còn thiếu.

## v19.5 · Sửa những trường hợp đánh giá sai trước khi mở rộng

### A. Bài tiết tấu để lộ đáp án

Tại mốc review, nhánh `grid` trong `api/foundation_drills.py` nối `hints[1]` vào `goal`. `FoundationPractice.tsx` in `t.task` cả ở chế độ tự làm. Viết kiểm thử tái hiện trước khi sửa. Xác minh lỗi tương tự ở cả sáu dạng hiện có.

- Tách “Làm theo mẫu”, “Tự luyện” và “Kiểm tra”. Mẫu được phép chỉ chính xác vị trí và trường độ. Tự luyện cho nghe, thử và xin gợi ý. Kiểm tra ẩn lời giải tới khi nộp. Nếu xin trợ giúp, chuyển lượt đó sang luyện có hỗ trợ và giải thích ngay cho người học.
- Với đề tự làm, chỉ cho biết kích thước lưới, thao tác, mục tiêu và âm thanh cần nghe. Không để lộ đáp án trong mô tả, chú thích, nhãn hỗ trợ đọc màn hình, trạng thái điền sẵn hoặc tên nút. Giữ nhãn vị trí và giá trị do chính học viên nhập. Dữ liệu nốt cần để phát âm thanh vẫn được dùng nội bộ.
- Ví dụ kiểm thử cho thuật toán v19.4, `grid(seed=1)` đặt nốt ở bước 1, 5, 12 với độ dài 2, 1, 2. Đề độc lập không được in chỉ dẫn này. Khi sửa đề mới, giữ bộ kiểm thử tương thích cho đề cũ. Kiểm cả nội dung hiển thị và chuỗi sự kiện ghi vào nhật ký.
- Lượt đã xem lời giải, được gợi ý, đã nộp sai hoặc đã sửa theo phản hồi chỉ là bằng chứng có hỗ trợ trên chính đề đó. Chuyển trang, tải lại hoặc thay seed cho cùng nội dung không xóa trạng thái này. Hai lần chấm một lần bấm không sinh hai sự kiện.
- Giữ lịch sử v19.4. Với lượt lưới cũ có khả năng đã hiện lời giải, ghi chú “Cần xác nhận lại bằng đề mới” khi dùng làm bằng chứng độc lập. Không âm thầm xóa kết quả, hủy lịch ôn hay đánh tụt toàn bộ kỹ năng.

### B. Hết đề khiến học viên không thể chứng minh tiến bộ

Kiểm tra `PERIOD`, `identity()`, `plan()`, `seen`, `assisted` và cách nút “Đề mới” chọn đề. Tách rõ loại kỹ năng, nội dung thực sự được kiểm tra và mã lần làm. Dùng một quy tắc chọn đề cho nút đề mới, lịch ôn và màn Hôm nay.

- Hai seed tạo cùng câu hỏi phải được nhận diện trùng. Đổi tên, âm sắc hoặc âm lượng không tự biến một câu hỏi về cấu tạo hợp âm thành đề mới. Với nhịp, thay đổi mẫu tiết tấu thực sự. Với hòa âm, thay bậc, giọng, yêu cầu bass hoặc nhiệm vụ chuyển bè có ý nghĩa.
- Khi gần cạn đề, dùng biến thể tương đương đã được kiểm tra về độ khó. Dành đề chưa thấy cho lượt ôn đến hạn để luyện sớm không tiêu hết đề. Khi thực sự cạn, vẫn cho luyện, nói rõ giới hạn và mở một nhiệm vụ vận dụng khác kiểm được cùng kỹ năng. Không quay vòng vô hạn, không tự cấp thành thạo, không bắt xóa hồ sơ.
- Tái hiện bằng hồ sơ đã xin gợi ý cả 15 biến thể nghe ngoài mẫu của v19.4. Học viên phải có đường làm độc lập trên chất liệu mới. Thử thêm trường hợp làm nhiều đề trước hạn rồi quay lại đúng 48 giờ. Giữ quy tắc hai đề khác nhau tự làm đúng, ôn sau 48 giờ rồi 7 ngày tính từ lần ôn đạt. Hoãn ôn, lỗi thiết bị và mở bài chỉ để nghe không được tính là trả lời sai.
- Phân biệt tiến độ lâu dài với hành động gần nhất. Một lượt mở gợi ý không được xóa bằng chứng ôn đã đạt trước đó. Lịch dùng thời gian máy chủ và tách theo hồ sơ, kỹ năng. Chuyển sổ không được trộn nháp sản phẩm.

### C. Bằng chứng của bài 16 ô còn mỏng

Viết ca thử có đủ bốn lớp nhưng chỉ ô 1 và ô 9 phát tiếng, hai ô khác nhau. Kiểm tra `assess()` và nhánh `firstGap` trên giao diện. Việc có dữ liệu ở cả hai nửa chưa đủ để kết luận người học biết phát triển một ý nhạc.

- Hiển thị riêng điều máy quan sát được, điều học viên tự giải thích và điều cần người nghe đánh giá. Nêu các ô có sự kiện, đoạn nghỉ dài, phần được lặp nguyên, điểm đổi theo từng lớp. Nhấn vào nhận xét để nghe đúng khu vực.
- Với bài rất thưa, yêu cầu nghe lại và chỉ ra ý đồ khoảng nghỉ hoặc phát triển thêm. Tôn trọng cách viết tối giản. Không dùng ngưỡng mật độ nốt làm thước đo hay/dở. Không tự coi phần giải thích đã đúng chỉ vì trường văn bản có chữ.
- Vẫn cho lưu, nộp, sửa và mở demo. Nếu bằng chứng yếu, đưa ra một bài bù cụ thể và giữ trạng thái cần kiểm chứng. Không hiển thị hoàn tất độc lập chỉ vì đủ trường dữ liệu.

**Mốc nghiệm thu v19.5** — Có test hồi quy cho cả ba tình huống. Chạy lại nhóm Foundation, sao lưu và luồng ngoại tuyến trước khi xây tính năng tiếp theo.

## v20.0 · Giáo trình nhạc lý ứng dụng

Đối chiếu với 350 bài hiện hành trước khi viết. Tạo đường học mặc định trong Hôm nay và Nền tảng. Mỗi kỹ năng có bài giới thiệu, ví dụ nghe và nhìn, hành động trên bàn phím hoặc lưới, một lỗi thường gặp, phản hồi sau thao tác, đề tự làm mới, bước dùng trong dự án và lịch ôn. Nội dung nâng cao mở theo nhu cầu, có đường quay lại bài đang làm.

| Chặng | Phần học chính | Bằng chứng đầu ra |
|---|---|---|
| Nhịp | Phách, ô nhịp, BPM, trường độ, dấu lặng, 4/4, 3/4, cách nhóm 6/8, chia đôi và chia ba, đảo phách, swing | Dựng lại một mẫu nghe được, chỉ ra phách và chủ động đổi một điểm nhấn |
| Cao độ | Tên nốt, dấu hóa, quãng tám, cung, bán cung, số và tính chất quãng, nốt đồng âm khác tên | Tìm quãng lên hoặc xuống từ gốc mới, chỉ đúng phím và giải thích đúng tên |
| Giọng | Âm giai trưởng, thứ tự nhiên, âm chủ, bậc âm, giọng tương đối và cùng chủ âm, hóa biểu | Tự dựng ở giọng mới, tìm bước sai và thử hai cách kết |
| Hợp âm | Ba trưởng, thứ, giảm, tăng, sus2, sus4, nốt gốc, nốt bass, thế đảo | Dựng, đổi một nốt, nhận biết phần thay đổi và giữ đúng yêu cầu về bass |
| Hòa âm | Hợp âm theo bậc, số La Mã, chức năng trong ngữ cảnh điệu tính, kết câu, nốt chung, dẫn bè | Lựa chọn hai cách đệm cho cùng một ý, chỉ ra bè giữ và bè chuyển |
| Sáng tác | Mô-típ, nhịp điệu, hướng giai điệu, hỏi đáp, nốt thuộc và ngoài hợp âm, tương tác bass với kick | Viết hai vế, giữ một đặc điểm nhận diện và chủ động thay một đặc điểm khác |

Mở rộng sau phần cốt lõi bằng thứ hòa âm, thứ giai điệu có ghi rõ quy ước, ngũ cung, vòng quãng năm, hợp âm bảy trưởng, bảy thứ, bảy át và bài thực hành chồng nhịp 3 trên 2. Mỗi phần mở rộng có hoạt động nghe hoặc thao tác thật, bài tự kiểm và đường quay lại sản phẩm. Giữ cách giải thích phù hợp người làm nhạc bằng Piano Roll. Không gán cứng trưởng là vui, thứ là buồn hay mọi nốt ngoài giọng đều sai.

**Bài mẫu bắt buộc** — Từ F03.02, học viên dựng bậc ii trong Đô trưởng. Khi chọn Rê–Fa♯–La, chỉ ra khác biệt ở nốt ba, cho so tiếng rồi tự sửa. Ở lượt mới, chuyển sang Sol trưởng, yêu cầu dựng bậc ii và nối sang một hợp âm khác có nốt chung. La–Đô–Mi là đáp án kỹ thuật của khối đầu. Nếu đề yêu cầu giữ cùng phím, kiểm tra cao độ thực. Nếu chỉ hỏi chung tên nốt, cho phép khác quãng tám. Đưa kết quả vào bản đệm và cho nghe đường bass riêng. Mở rộng bài tự luyện qua các bậc còn lại.

## v20.1 · Bàn phím và phòng thực hành nhạc lý

Mở công cụ ngay từ bài học liên quan. Dùng chung dữ liệu cho phím đàn, sơ đồ Piano Roll, âm thanh và đáp án. Khi trở về, giữ sổ, bài, bước đang làm và nháp.

- Cho chọn âm chủ, loại âm giai, bậc, hợp âm và thế đảo. Hiển thị tên Việt và ký hiệu chữ cái khi cần. Phân biệt nốt gốc, nốt bass, nốt chung bằng nhãn và hình dạng ngoài màu sắc. Hỗ trợ bấm chuột và bàn phím máy tính, không yêu cầu MIDI.
- Cho nghe từng nốt, cả khối, riêng bass và A/B ở cùng mức nghe. Thử đổi đúng một tham số, hoàn tác, làm lại và chuyển ý vừa tạo vào ô được chọn trong dự án. Xem trước phạm vi thay đổi trước khi ghi đè ô đã có dữ liệu.
- Khi kiểm tra, ẩn nốt đích, lớp tô màu gợi lời giải và phản hồi tự động tới khi nộp. Vẫn mô tả phím có thể chọn bằng nhãn truy cập được. Không phát tiếng khi vừa mở trang. Esc dừng, chuyển trang hoặc đổi hồ sơ phải ngắt tiếng cũ.
- Ở 1280×720 và 1440×900, kiểm tra vùng thao tác, độ tương phản, focus, trạng thái nút và cuộn. Không để phần mô tả che bàn phím. Khi thiếu thiết bị, cho giữ nháp và đánh dấu phần nghe chưa kiểm.

## v20.2 · Sinh đề theo năng lực

Mở rộng sáu dạng bài hiện tại. Mỗi dạng có mức nhận biết, tự dựng hoặc tự sửa, và áp dụng vào ngữ cảnh mới. Mỗi đề phải có phiên bản quy tắc, seed tái lập được, mục tiêu kỹ năng, tham số, giới hạn, cách chấp nhận nhiều đáp án, gợi ý theo lỗi và lời giải sau khi nộp. Không cho kết quả chấm từ client quyết định tiến độ.

- **Nhịp** — Đa dạng vị trí, trường độ, khoảng lặng và cách chia. Tránh nốt chồng ngoài chủ đích, điểm phát âm hoặc vượt độ dài ô. Phân biệt sai vị trí, sai độ dài và sai nhóm phách. Giữ nguyên nhịp khi chỉ kiểm một thay đổi cao độ.
- **Quãng** — Mở rộng từ quãng một đến quãng tám, cả hai hướng khi có nghĩa. Đánh giá cao độ và chính tả riêng. Ví dụ từ Đô đi lên quãng bốn tăng và quãng năm giảm đều cách sáu bán âm nhưng tên đích là Fa♯ và Sol♭. Khi nhập chỉ bằng MIDI, ghi rõ phần chưa xác định. Chỉ sinh tên đích có thể nhập được.
- **Âm giai** — Ngoài điền công thức, yêu cầu tự chọn nốt trên phím, tìm bậc sai, đổi giọng, so cùng chủ âm và đổi điểm kết. Hai đề chỉ đổi tên giọng nhưng vẫn nhập cùng chuỗi bước không được coi là bằng chứng độc lập về khả năng chọn nốt ở giọng mới.
- **Hợp âm** — Sinh theo các bậc I, ii, iii, IV, V, vi, vii° ở giọng trưởng và các hợp âm tương ứng của thứ tự nhiên. Phân biệt bậc V trưởng khi nâng bậc 7 trong thứ hòa âm. Tách đòi hỏi thành phần khỏi thế đảo, cách xếp và chuyển bè. Chấp nhận nốt lặp nếu đề cho phép. Không gợi người mới phải nối về một hợp âm duy nhất.
- **Tìm và sửa** — Tạo đề có lỗi kiểm được theo ràng buộc tường minh. Kiểm tra nghe A trước, B sau khi sửa. Sửa tiếp thì phải nghe lại B mới. Nhận mọi cách sửa thỏa đề. Nếu chính đề mơ hồ, loại đề ấy khỏi bộ chấm.

Thêm kiểm thử sinh dữ liệu qua tất cả tổ hợp hữu hạn nhỏ và lấy mẫu cố định có thể tái lập cho phần lớn. Kiểm tra đáp án tham chiếu độc lập với hàm sinh, trường hợp gần đúng bị từ chối đúng lý do, đáp án tương đương được nhận, âm vực nằm trên bàn phím, bài giải được và không lặp vô nghĩa. Báo số nội dung phân biệt thực tế theo kỹ năng và mức khó, kèm cách xác định trùng. Không đếm seed như số câu hỏi.

## v20.3 · Luyện tai gắn với lỗi thật

Tạo buổi luyện ngắn ngay từ Hôm nay và bài đang vướng. Cho nghe lại, nghe chậm nếu thích hợp, trả lời “Chưa phân biệt được”, xem giải thích sau khi đoán và làm một câu mới. Bắt đầu bằng hai lựa chọn rõ ràng và tăng độ khó bằng cách thay từng yếu tố.

1. Nghe cao hơn, thấp hơn, đi cùng hướng hay đổi hướng. Cho so cặp quãng gần nhau bằng nốt gốc mới.
2. Phân biệt trưởng và thứ cùng gốc, sau đó thử thế đảo. Cho nghe lại phần khác biệt ở nốt ba.
3. Nhận vị trí tiếng vào sớm hoặc trễ, khoảng lặng và nhóm phách. Tách câu hỏi “ở đâu” khỏi “sớm hay trễ”.
4. Nghe đường bass khi đổi hợp âm. Tách lớp rồi ghép lại để kiểm tra.
5. Nghe hai phiên bản câu nhạc. Chọn điều đã thay đổi trước khi hỏi thích bản nào. Chỉ chấm phần có đáp án xác định.

Cân âm lượng, kiểm soát độ dài, thứ tự A/B, âm sắc và khoảng trống để tránh vô tình cho đáp án. Kiểm tra việc phát xong, dừng giữa chừng, nhấn liên tiếp và lỗi thiết bị. Chỉ công nhận phần nghe khi lượt nghe cần thiết đã hoàn tất. Không suy ra người học đã nghe rõ chỉ từ việc trình duyệt phát thành công. Không chấm độ trễ gõ tay khi thiết bị chưa hiệu chỉnh.

## v20.4 · Hòa âm, bass và sáng tác

Dùng lại công cụ 16 ô, thêm hoạt động giúp học viên chuyển từ bài rời sang sản phẩm của mình. Tập trung vào bốn thao tác.

1. **Viết nền đệm** — Cho học viên tự chọn hợp âm theo bậc. Đổi thế đảo và nghe đường bass. Đề bài kỹ thuật có thể yêu cầu giữ một nốt hoặc giới hạn bước nhảy.
2. **Viết bass** — Thử bám gốc rồi thay vài điểm nối. Cho solo kick và bass, đánh dấu nơi chúng cùng vào. Trùng thời điểm chỉ là quan sát, không tự kết luận có lỗi.
3. **Viết giai điệu** — Tạo mô-típ hai ô, nhắc lại có thay đổi, làm câu đáp và thử kết mở hoặc kết kín. Cho so một nốt lướt với một nốt thuộc hợp âm tại cùng vị trí. Hỏi người học muốn giữ bản nào và vì sao.
4. **Phát triển bố cục** — Mở rộng 4 → 8 → 16 ô, chọn một điểm chuyển phần. Lưu A, thay một yếu tố ở B, nghe từ trước điểm chuyển rồi so cả hai bản. Ghi lại quyết định và cho hoàn tác.

Nếu lưới hiện tại không biểu diễn được tiết tấu chia nhỏ, thế đảo hoặc nốt vừa học, mở rộng mô hình dữ liệu có phiên bản hoặc giữ nguyên clip thực hành kèm trình phát tương thích. Không âm thầm lượng tử hóa, đổi quãng tám, chuyển thế đảo về dạng gốc hoặc làm mất nốt ngoài giọng. Kiểm tra nghe, lưu, mở lại và xuất WAV sử dụng cùng dữ liệu. Nếu một dạng bài chưa thể chuyển, nói rõ giới hạn và giữ nguyên nháp nguồn.

## v20.5 · Dự án nhỏ và đánh giá năng lực

Cho học viên tích lũy các phần trong cùng một sổ. Mỗi mốc có yêu cầu ngắn, bản nháp, lượt tự làm, tiêu chí kiểm được, phần tự nghe, bài bù khi cần và nút dùng kết quả ở bước tiếp theo.

| Sau phần | Sản phẩm | Điều cần chứng minh |
|---|---|---|
| F01 | Vòng trống 8 ô | Giữ phách, dùng khoảng nghỉ, tự đổi một điểm nhấn |
| F02 | Câu nhạc 2–4 ô | Chọn nốt theo giọng, đổi điểm kết và chỉ được chỗ đã đổi |
| F03 | Nền đệm 4 ô | Tự dựng hợp âm, chọn bass, giữ hoặc thay nốt chung có lý do |
| F04 | Đoạn 8 ô có trống, bass, hợp âm, giai điệu | Chọn hai lớp cần nghe riêng và sửa một điểm cụ thể |
| F05 | Bản 16 ô có hai phần | Nghe A/B, giải thích phần phát triển, xuất, mở lại và đối chiếu |
| Sau Foundation | Thử chất liệu mới | Tự thực hiện một yêu cầu khác ở giọng hoặc tốc độ mới, chuyển tiếp sang demo 60–90 giây |

Ở mỗi kỹ năng, hiển thị riêng đã xem, làm có trợ giúp, tự làm đúng, áp dụng vào dự án, ôn lại sau khoảng thời gian và phần chưa kiểm. Phân biệt rõ tự khai, bằng chứng từ lưới, đo tín hiệu và nhận xét của người nghe. WAV do DAW ngoài xuất có thể khác byte. Cho giữ sản phẩm và ghi phạm vi kiểm chứng. Không suy ra số lớp, tên hợp âm hay đánh giá nghệ thuật từ file stereo.

Nếu học viên bí, đưa một nhận xét cụ thể, đúng vị trí và một thao tác để thử. Ví dụ “Ở ô 9, phần trống đang giống ô 1. Hãy nghe riêng hai ô rồi thử thay một điểm nhấn. Nếu muốn giữ nguyên nhịp, chọn lớp khác để tạo tương phản.” Sau bài bù, quay lại đúng ô và đúng phiên bản. Không dùng số lượt bấm, số chữ hay thời gian ở trên trang làm điểm năng lực.

## Kiểm thử tích hợp và điều kiện bàn giao

Dùng công cụ kiểm thử sẵn có. Đọc các lệnh trong tài liệu và xác minh lại trước khi chạy. Bao gồm kiểm kê giáo trình, pytest cho Foundation và sao lưu, lint, Vitest, kiểm kiểu, build, đồng bộ mô hình API, Playwright trên bản dựng PC và kiểm tra diff. Chạy lại nhóm liên quan sau lần sửa cuối. Không cộng trùng số ca.

Mỗi dòng sau phải có bằng chứng kiểm thử hoặc giới hạn được ghi cụ thể.

| Mã | Kịch bản | Kết quả cần đạt |
|---|---|---|
| T01 | Hồ sơ mới, không API key, chặn mạng ngoài, cho phép localhost | Học, nghe, lưu, mở lại, xuất WAV được. Không gọi dịch vụ AI |
| T02 | Mẫu → tự làm → xin gợi ý → tải lại → sửa đúng | Không lộ đáp án sớm, trạng thái hỗ trợ còn nguyên |
| T03 | Đổi seed cho cùng nội dung, bấm nộp hai lần, mở hai tab | Không nhân bằng chứng hoặc ghi đè nháp âm thầm |
| T04 | Dùng hết bộ đề v19.4 và luyện nhiều trước hạn | Có nhiệm vụ mới hợp lệ, đề cũ không tự cấp thành thạo |
| T05 | Hai kỹ năng, hai hồ sơ, hai sổ, đồng hồ giả trước và đúng hạn | Lịch 48 giờ và 7 ngày đúng, hoãn và làm sai có lịch sử, hồ sơ tách biệt |
| T06 | Quãng đồng âm khác tên, âm giai đủ 12 bán âm mà sai thứ tự, hợp âm đúng nốt sai bass | Nêu đúng nguyên nhân theo yêu cầu từng đề |
| T07 | Sửa đáp án B sau khi nghe, lỗi phát hoặc dừng giữa chừng | Yêu cầu nghe lại đúng bản, lỗi thiết bị không làm giảm năng lực |
| T08 | Tạo đoạn ngắn có nốt chia nhỏ, chuyển sang 16 ô, lưu và mở lại | Không mất dữ liệu, không ghi đè phần đã có, hoàn tác được |
| T09 | Bản chỉ có ô 1 và 9, bản tối giản có chủ ý, bản lặp, bản hai phần | Phản hồi phân biệt được bằng chứng và giới hạn, không phán xét gu nhạc |
| T10 | Sửa A/B, xuất WAV, sửa thêm, chọn lại WAV cũ, xuất bản mới | Không dùng kết quả đo cũ cho bản mới. Đối chiếu đúng phiên bản |
| T11 | Khôi phục dữ liệu v19.4 và bản sao mới trên thư viện thử | Giữ ID, lịch sử, tiến độ, sổ và bản nộp. Không nâng mức oan |
| T12 | Bàn phím, độ phân giải PC, quay lại bài bù, Bốn ô, demo, phối cho ca sĩ | Lối vào cũ còn dùng được, quay về đúng vị trí, không còn âm thanh phát ngoài ý muốn |

Cập nhật `docs/FOUNDATION-PILOT.md` cho đợt thử với 5 người mới. Chuẩn bị nhiệm vụ mở đầu không có người chỉ từng nút, phiếu quan sát, thời điểm cần trợ giúp, bài thử giọng mới, ôn 48 giờ và 7 ngày. Để trống kết quả thật. Tách kiểm thử bằng đồng hồ giả, trình duyệt tự động, thiết bị âm thanh vật lý, FL Studio và người thật. Ghi rõ nếu chưa chạy được trên Windows.

Cuối cùng, báo bằng tiếng Việt những phần đã triển khai ở từng mốc, cách mở từng tính năng, file chính, lệnh và kết quả thật, lỗi còn lại và cách tái hiện. Nêu rõ phần nào mới có dữ liệu, phần nào đã dùng được trên giao diện, phần nào phải chờ kiểm chứng với người học. Không gắn nhãn đã đạt chỉ vì có file hoặc bài kiểm thử mô phỏng. Không triển khai v21 hay nâng cấp AI trong đợt này.
