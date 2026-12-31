# DAW-Learning PC · Từ buổi học đầu đến bản nhạc 16 ô nhịp

Hãy trực tiếp nâng cấp DAW-Learning trong repository đang mở. Đọc toàn bộ yêu cầu, nêu kế hoạch tối đa 6 bước rồi sửa mã nguồn, nội dung, giao diện và kiểm thử. Sau mỗi chặng, chạy kiểm thử liên quan, sửa lỗi và tiếp tục. Đừng dừng ở báo cáo kiểm toán, kế hoạch hoặc giao diện mẫu.

## Đích đến

Một người chưa biết nhạc lý, chưa dùng FL Studio và chưa có đàn MIDI có thể bắt đầu bằng trình duyệt, nghe được thay đổi do mình tạo ra, lưu bài, quay lại đúng chỗ, tự tìm lỗi và từng bước làm một bản nhạc 16 ô nhịp. Người đã có kinh nghiệm có thể làm bài thử để vào đúng phần mình cần. Toàn bộ hành trình hoạt động trên PC với AI tắt và không có Internet sau khi cài đặt.

**Giới hạn của đợt này** — Giữ nguyên AI Coach hiện có. Không thay model, prompt AI, Gemini, RAG, embeddings, huấn luyện, khóa API hay luồng gửi dữ liệu. Không thêm dịch vụ đám mây. Dùng quy tắc rõ ràng, bài mẫu do người biên soạn viết, phép đo cục bộ và phản hồi theo lỗi. Không cần tài khoản mới. Giữ trải nghiệm học theo dự án của v16–v18.

## Trước khi sửa

- Repo https://github.com/HuyTran1904/DAW-Learning, nhánh tham chiếu `feature/project-learning-pc`. Mốc từng được xem là `3dfc5a5049f4aa86e4324fdbfd5a5c22b2a30882`. Kiểm tra nhánh, HEAD, trạng thái Git, AGENTS.md, README, tài liệu học tập và lệnh chạy thực tế. Làm trên bản mới phù hợp đang mở. Giữ thay đổi chưa commit. Không reset về mốc cũ, tự push, merge, tag hay phát hành. Các số phiên bản bên dưới chỉ để chia công việc.
- Lần theo dữ liệu từ `coach/selfmodules.tsv`, `coach/selfstudy.tsv`, `coach/depth91/` qua API và giao diện hiện hành. Kiểm tra các công cụ luyện nhịp, bàn phím, hòa âm, luyện tai, đường dẫn từ Hôm nay, Bốn ô nhịp, Bài hát đầu tiên và lịch ôn. Nếu tên đã đổi, tìm theo hành vi. Chỉ coi công cụ đã tích hợp khi mở được từ đúng bài và lưu được kết quả.
- Dùng hồ sơ và thư viện thử riêng. Ghi nhận kết quả kiểm thử ban đầu. Bảo toàn ID bài, liên kết cũ, nháp, lịch sử, tiến độ, dự án và khả năng sao lưu, khôi phục. Mọi thay đổi cấu trúc dữ liệu phải đọc được bản v18 và chạy chuyển đổi lặp lại an toàn.

## v18.1 · Rà giáo trình và sửa đường đi của người học

1. Tạo lệnh kiểm tra có thể chạy lại trên toàn bộ danh mục. Mốc tham khảo có 350 bài, 35 học phần, 6 cấp. Báo số thực tế. Phát hiện mã trùng, tài liệu thiếu, tham chiếu hỏng, vòng lặp điều kiện bắt buộc, bài không có lối vào, bài tập thiếu nơi ghi kết quả. Tách điều kiện bắt buộc và kiến thức nên biết.
2. Xuất `docs/audit/LESSON_AUDIT.csv` với một dòng cho mỗi bài, gồm mã, mục tiêu, điều kiện, hoạt động, cách đánh giá, bằng chứng trong repo, vấn đề, mức ưu tiên và trạng thái kiểm tra. Phân biệt kiểm tra tự động, đã đọc nội dung, đã thử giao diện và chưa kiểm chứng. Không suy ra chất lượng bài từ số trường JSON hay từ khóa.
3. Đọc sâu từng bài Z01–Z02 và F01–F05. Đối chiếu bài trước với yêu cầu của bài sau. Sửa trực tiếp các lỗ hổng cản trở người mới, ưu tiên sửa ở nguồn dữ liệu chính. Giữ các bài về sau trong phạm vi kiểm tra liên kết và hồi quy. Không viết lại hàng loạt bài nâng cao.
4. Tạo `docs/audit/FOUNDATION_MAP.md` ghi mỗi kỹ năng được giới thiệu ở đâu, luyện ở đâu, tự làm ở đâu, ôn ở đâu và dùng trong sản phẩm nào. Dùng các dòng còn thiếu để quyết định nội dung cần thêm. Nếu đã có bài phù hợp, nối vào đúng thời điểm.

## v18.2 · Buổi học đầu tiên

Từ “Hôm nay”, người mới thấy một việc chính kèm mục tiêu nghe được, thời lượng dự kiến và cách tiếp tục. Giữ lối vào thư viện. Người quay lại được ưu tiên mở nháp. Không bắt làm lại phần giới thiệu khi đã có dự án.

- **Chưa có FL Studio** — Dùng lại bài Bốn ô nhịp. Trong khoảng 10–15 phút, cho nghe vòng trống, bật tắt từng lớp, theo dõi phách đang chạy, thử thay một tiếng clap ở ô cuối, nghe A/B, chọn bản muốn giữ, lưu rồi mở lại. Giải thích “phách”, “ô nhịp”, “BPM” ngay khi cần. Cho hoàn tác và nghe chậm.
- **Đã có FL Studio** — Hướng dẫn kiểm tra âm thanh ở mức nhỏ, chọn tiếng, đặt nốt, đưa Pattern vào Playlist, lưu và mở lại. Nối từng thao tác với bài Z01/Z02 tương ứng. Khi mất tiếng, mở hướng dẫn chẩn đoán rồi quay lại đúng bước. Phần xuất WAV được thực hành sau khi đã có đoạn nhạc.
- **Đã biết một phần** — Cho thử ngắn theo kỹ năng hoặc tiếp tục dự án. Người biết DAW nhưng yếu nhạc lý và người biết nhạc nhưng mới dùng DAW cần nhận được gợi ý khác nhau. Cho đổi lộ trình mà vẫn giữ dữ liệu.

Mỗi lần chỉ giới thiệu thuật ngữ cần để làm việc trước mắt. Dùng tiếng Việt tự nhiên, kèm tên tiếng Anh đúng trên giao diện FL Studio. Trên PC, ưu tiên thao tác nghe và làm ngay trong màn hình học. Giữ phím tắt, điều hướng bàn phím, trạng thái focus, nhãn đọc được và tín hiệu ngoài màu sắc. Không tự phát âm thanh khi mở trang.

## v18.3 · Củng cố nhạc lý cho producer

Tích hợp các chủ đề sau vào thứ tự học. Viết bài bổ trợ ngắn tại chỗ khi thiếu bước trung gian. Cho người học đi từ nghe, nhìn, làm theo, tự làm đến áp dụng vào dự án. Tránh bắt đọc hết lý thuyết mới được làm nhạc.

| Chặng | Nội dung người học cần hiểu | Việc phải tự làm được |
|---|---|---|
| Z02 → F01 | Cao độ, độ lớn, trường độ, âm sắc, âm thanh và MIDI | Phân biệt thay đổi cao độ với tăng âm lượng và chỉ ra lớp vừa thay đổi |
| F01 | Phách, ô, BPM, nốt đen, móc đơn, móc kép, dấu lặng, chia phách, 4/4, 3/4 và cách nhóm 6/8 | Đặt một tiết tấu, nghe chỗ trống, tìm tiếng sớm hoặc trễ, thử ở tốc độ mới |
| F02 | Tên nốt, phím đen, thăng giáng, quãng tám, cung và bán cung, tên và tính chất quãng | Tìm cùng một quãng từ nốt gốc khác, đối chiếu bằng tai và bàn phím |
| F02 → F03 | Bậc âm, âm chủ, âm giai trưởng và thứ tự nhiên, giọng tương đối và cùng chủ âm | Dựng âm giai, tìm bậc sai, thử đổi điểm kết và mô tả cảm giác về chủ âm |
| F03 | Hợp âm ba trưởng, thứ, giảm, hợp âm theo bậc, số La Mã, thế đảo, nốt gốc và bass | Chọn hai hợp âm trong giọng, giải thích nốt chung, thử cách chuyển ít dịch chuyển hơn |
| F03 → F04 | Nốt thuộc hợp âm, nốt lướt, mô-típ, câu hỏi và trả lời, tiết tấu bass, tương phản | Tạo ý nhạc ngắn, phát triển thành 8 ô rồi 16 ô có hai phần |
| F05 → Production | Mức âm, cân bằng, so sánh cùng độ lớn, lưu phiên bản, xuất và nghe lại | Nhận ra lớp bị che, thử một sửa đổi và giải thích lựa chọn khi nghe lại |

**Bài bắt buộc giữa F03.01 và F03.03** — Dạy cách tự tìm hợp âm trong một giọng trước khi yêu cầu chọn hai hợp âm có nốt chung. Giữ nguyên ID và nội dung hữu ích của F03.02. Nếu đã có hoạt động tương đương, tái sử dụng tại điểm này.

- Bắt đầu với câu hỏi “Mình đã dựng được một hợp âm rồi, làm sao biết có thể chọn hợp âm nào tiếp theo trong giọng này?”.
- Cho học viên chọn bậc trong Đô trưởng, lấy cách một bậc hai lần, nhìn từng nốt trên bàn phím và nghe riêng rồi nghe cả hợp âm. Giải thích vì sao bậc ii cho Rê thứ. Cho đối chiếu với bậc I và vii°. Sau khi thử mới mở bảng đủ bảy bậc.
- Đưa lỗi cụ thể. Nếu đề yêu cầu bậc ii trong Đô trưởng và người học chọn Rê–Fa♯–La, chỉ ra Fa♯ cao hơn Fa một bán âm. Cho nghe hai phương án, tự sửa nốt giữa rồi giải thích khi nào có thể chủ động dùng nốt ngoài giọng.
- Tắt gợi ý. Yêu cầu tự dựng hợp âm bậc ii trong Sol trưởng. Đáp án kiểm thử là La–Đô–Mi. Sau đó tự tìm một hợp âm khác trong giọng có nốt chung và thử giữ nốt đó khi đổi hợp âm. Chấp nhận nhiều lựa chọn đúng.
- Nhắc lại sau 48 giờ bằng một giọng khác. Sau 7 ngày yêu cầu áp dụng trong bản đệm cá nhân. Không dùng lại chính đề đã giải.

## v19.0–v19.1 · Luyện tập tương tác và chấm theo lỗi

Hoàn thiện sáu dạng bài ngay trong luồng học hiện có. Mỗi dạng có mẫu hướng dẫn, lượt tự làm với dữ liệu khác, lỗi thường gặp, gợi ý tăng dần và đường quay lại dự án. Giữ đáp án ổn định khi nghe lại hoặc tải lại cùng lượt. Dùng tham số và seed tái lập được khi kiểm thử.

| Dạng bài | Cách chấm và phản hồi |
|---|---|
| Nghe thay đổi nhịp | Ẩn vị trí thay đổi. Cho nghe hai bản, yêu cầu chọn ô và phách. Chấm lựa chọn của người học theo dữ liệu gốc, không lấy nhãn do ứng dụng tự điền làm đáp án |
| Dựng tiết tấu | Chấm vị trí và trường độ trên lưới theo yêu cầu. Nếu gõ trực tiếp, xét độ trễ thiết bị và sai số công bố. Cho dùng lưới khi chưa hiệu chỉnh |
| Tìm nốt và quãng | Tách kiểm cao độ, hướng đi, số bán âm và cách viết tên quãng. MIDI đơn thuần không xác định được chính tả nốt |
| Dựng âm giai | So từng bước theo bậc. Chỉ ra bước sai đầu tiên. Một vòng tổng 12 bán âm vẫn có thể sai vị trí nửa cung |
| Dựng hợp âm và thế đảo | Kiểm tra thành phần, nốt gốc, bass và thế đảo theo đề. Khi đề chỉ hỏi thành phần, chấp nhận cách sắp xếp hợp lệ và nốt lặp ở quãng tám khác |
| Tìm lỗi, sửa rồi vận dụng | Cho đoạn có một sai lệch đã biết theo yêu cầu cụ thể. Học viên khoanh vùng, sửa, nghe A/B rồi thử trên ví dụ mới. Tách điểm kỹ thuật khỏi quyết định nghệ thuật |

Dùng ví dụ luyện tập tự soạn và âm thanh cục bộ được phép sử dụng. Khi phát âm thanh thất bại, cho thử lại, giữ nháp và đánh dấu phần nghe chưa kiểm tra. Cho phép “Mình chưa nghe ra”. Không tính lỗi thiết bị thành lỗi kiến thức. Không chấm gu thẩm mỹ, cảm xúc hoặc chất lượng bản phối chỉ bằng tên nốt, độ dài câu trả lời hoặc thao tác bấm nút.

## v19.2 · Ghi nhận năng lực và ôn đúng kỹ năng

- Tách trạng thái hoàn thành bài, làm có gợi ý, tự làm đúng, vận dụng ở đề mới và đã kiểm tra lại sau một khoảng thời gian. Giữ riêng tự nhận xét, kết quả đo, bài nộp và đánh giá của người nghe. Bài cũ thiếu dữ liệu vẫn giữ tiến độ cũ.
- Với từng lượt, lưu tối thiểu hồ sơ, kỹ năng, mã bài, phiên bản đề, tham số hoặc seed, lần thử, mức gợi ý, kết quả, lỗi và thời điểm. Chống lưu trùng khi bấm hai lần hoặc tải lại. Không ghi âm hay thu thập nội dung cá nhân ngoài nhu cầu của bài.
- Quy tắc khởi điểm có thể cấu hình. Sau hai đề khác nhau tự làm đúng không gợi ý, hẹn ôn sau 48 giờ. Nếu ôn đạt, hẹn tiếp sau 7 ngày tính từ lần ôn đạt. Nếu sai, cho bài sửa đúng nguyên nhân và một đề tương đương mới. Ghi nhận lần sửa, giữ lịch sử và không tự nâng mức chỉ vì đã xem đáp án.
- Tính lịch theo hồ sơ và kỹ năng. Giữ riêng nhắc việc dự án. Học nhịp hôm trước không được làm kỹ năng hợp âm vừa học bị quá hạn. Cho xem lý do đề xuất, hoãn ôn và tiếp tục tác phẩm. Không khóa thư viện.

## v19.3 · Bài cuối Foundation

Từ dự án trống, học viên tạo 16 ô nhịp có trống, bass, nền hòa âm, giai điệu và hai phần có điểm khác nhau. Họ chọn giọng, giải thích một chỗ chuyển hợp âm, chỉ vị trí đã sửa, nghe A/B rồi lưu, mở lại và kiểm tra bản xuất. Cho tiếp tục từ sản phẩm 4 hoặc 8 ô khi luyện tập. Ghi rõ mức hỗ trợ đã dùng khi đánh giá độc lập.

Cho người chưa có FL làm các phần có thể thực hiện trên web và lưu kết quả. Chỉ xác nhận thao tác FL khi có bằng chứng phù hợp hoặc ghi rõ là học viên tự kiểm. Không suy ra tên hợp âm, số lớp hay chất lượng nghệ thuật từ một file WAV stereo. Nếu chưa có công cụ dựng đủ 16 ô trên web, cho nộp sản phẩm từ DAW và giữ các phần chưa kiểm ở trạng thái tương ứng. Không xây thêm một DAW hoàn chỉnh.

Hiển thị kết quả từng kỹ năng, bằng chứng, phần chưa kiểm và một bài sửa ưu tiên. Cho nộp lại mà vẫn so được với phiên bản trước. Gợi ý tiếp sang demo 60–90 giây khi người học sẵn sàng.

## v19.4 · Nghiệm thu và chuẩn bị thử với người thật

Thêm kiểm thử tự động ở đúng lớp và chạy các luồng giao diện chính. Dùng đồng hồ giả cho bài ôn. Kiểm tra tối thiểu các tình huống sau.

1. Hồ sơ mới, không API key, chặn Internet bên ngoài nhưng giữ localhost. Làm bài đầu, lưu, tải lại và tiếp tục đúng vị trí. Không phát sinh yêu cầu AI trong luồng mới.
2. Hồ sơ v18 có nháp và bài đã xong. Nâng cấp, mở liên kết cũ, sao lưu và khôi phục trên dữ liệu thử. Hai hồ sơ không lẫn tiến độ.
3. Lượt nghe chọn sai phách dù metadata có đáp án đúng. Kết quả phải phản ánh lựa chọn của người học. Không nghe được hoặc chọn chưa phân biệt được không được tính đạt.
4. Âm giai đủ 12 bán âm nhưng sai thứ tự. Hợp âm đúng thành phần nhưng sai thế đảo khi đề yêu cầu thế đảo. Kiểm tra cả trường hợp thế đảo được phép.
5. Bài bậc ii có cả đáp án đúng, sai nốt giữa, sửa sau gợi ý và tự làm ở giọng khác. Gợi ý không được tính nhầm là tự làm.
6. Hai kỹ năng chung một dự án có lịch riêng. Kiểm tra trước, đúng và sau hạn 48 giờ, 7 ngày, làm sai, làm lại, tải lại và bấm nộp hai lần.
7. Bài 16 ô lưu nháp, nộp, sửa, nộp lại, xem bằng chứng và quay lại đúng bài bù. Không đánh dấu đã kiểm phần còn thiếu.
8. Kiểm tra bàn phím, focus, thông báo lỗi, dừng tiếng khi đổi trang và hồi quy các luồng demo, phối cho ca sĩ, dự án cũ.

Viết `docs/FOUNDATION-PILOT.md` cho một đợt thử với 5 người mới. Ghi thời gian đến lần tự thay đổi âm thanh đầu tiên, số lần cần trợ giúp, chỗ dừng, khả năng mở lại bài và tự làm đề mới sau 48 giờ và 7 ngày. Để trống kết quả đến khi có quan sát thật. Nếu chưa thử trên Windows, FL Studio, loa hoặc người học thật, ghi rõ phần chưa thử.

## Bàn giao

Chạy các lệnh kiểm tra dữ liệu, unit test, build, kiểm thử giao diện và hồi quy có liên quan theo công cụ của repo. Ghi lệnh và kết quả thật. Báo riêng lỗi có sẵn, lỗi mới và phần môi trường không cho kiểm tra. Đọc lại diff và loại bỏ thay đổi ngoài phạm vi do bạn tạo.

Báo cáo cuối bằng tiếng Việt gồm mã commit nền, những gì đã triển khai theo từng chặng, file chính, cách mở bài đầu và bài hợp âm, kết quả kiểm thử, cách chạy lại và giới hạn còn lại. Nếu có chặng bị chặn, hoàn tất phần độc lập còn lại và ghi chính xác bước tiếp tục. Không công bố hiệu quả đào tạo hoặc mức sẵn sàng đi làm chỉ dựa trên kiểm thử phần mềm.
