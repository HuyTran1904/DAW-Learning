# DAW Learning 9.1 • Đào sâu 350 bài để tự học và tự sản xuất nhạc

Hãy trực tiếp nâng cấp mã nguồn, học liệu, trải nghiệm thực hành và kiểm thử của [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-8-teacher-pc). Nhánh tham chiếu là `feature/daw-learning-8-teacher-pc`. Bản đã khảo sát có commit `870bbbfffb746cfb53720c5b6396f1b2379b57d5`. Kiểm tra HEAD thật trước khi làm, giữ mọi cải tiến đến sau mốc đó. Tên đợt nâng cấp là **9.1 • Tự học chuyên sâu**.

Bạn phụ trách cả biên soạn giáo trình tiếng Việt, thiết kế bài thực hành, triển khai phần mềm và kiểm chứng kỹ thuật. Hãy đọc hết yêu cầu này, sau đó làm việc ngay trong repo. Kết quả cần chạy được trong ứng dụng. Một bản kế hoạch, một trình tạo nội dung, một bộ khung dữ liệu hoặc vài trang minh họa chỉ là bước trung gian.

## 1. Mục tiêu và cách ra quyết định

**Giữ đúng 350 bài và làm cho từng bài đáng học.** Khi tắt AI, người học vẫn phải hiểu hiện tượng, tìm đúng thao tác, dự đoán điều sẽ nghe, thực hiện trong FL Studio, phát hiện lỗi, sửa có chủ đích, tự đánh giá và vận dụng vào một dự án khác. Người chưa biết DAW cần được dẫn từ thao tác đầu tiên. Người đã biết nghề có thể mở đề, tự làm trước rồi đọc phần phân tích sâu sau khi nộp.

Dùng câu hỏi sau để quyết định một bài đã đủ sâu hay chưa.

> Nếu người học mở bài này trên một chiếc PC đã cài ứng dụng và FL Studio, ngắt mạng, không có giáo viên ngồi cạnh, họ có biết bắt đầu ở đâu, nghe gì, tại sao, khi nào nên dừng chỉnh, làm gì nếu kết quả khác dự kiến và cách thử lại trên nhạc của chính mình không?

Ưu tiên theo thứ tự sau khi có xung đột thiết kế.

1. Bảo toàn dữ liệu học viên, quyền sử dụng học liệu và khả năng chạy offline.
2. Kiến thức đúng, thao tác có thể làm lại, phản hồi trung thực về giới hạn đo.
3. Người học tự đưa ra quyết định và hoàn thành sản phẩm.
4. Độ sâu phù hợp trình độ, giao diện dễ dùng, thời lượng trung thực.
5. Số lượng nội dung, số từ, các chỉ số tiến độ.

Không mở rộng thành 500 hay 1.000 bài. Không thêm chatbot, fine-tuning, công cụ sáng tác tự động, trình tạo beat, tự mix/master hay dịch vụ trả phí. Codex được dùng để phát triển phần mềm và biên soạn tài liệu. Học viên không cần gọi AI ở bất cứ bước học nào.

## 2. Kiểm kê bản hiện tại trước khi sửa

Đọc quy ước trong AGENTS.md áp dụng cho từng thư mục, README.md, TASKS.md, docs/zero/BASE.md, GUIDE.md, STATUS.md, TRIAL.md và bản yêu cầu Zero to Pro trong docs nếu có. Kiểm tra Git, thay đổi chưa lưu, phiên bản phụ thuộc, lệnh chạy và test. Làm việc trên nhánh hiện tại thích hợp hoặc nhánh cục bộ cô lập. Không reset về commit tham chiếu, ghi đè phần đang làm, tự push, merge hoặc phát hành.

Lần theo luồng thật từ dữ liệu đến React, backend, SQLite và lịch ôn. Dùng tên thay thế tương ứng nếu repo đã đổi. Tập trung vào các vị trí sau.

| Thành phần | Cần xác minh |
|---|---|
| `coach/selfstudy.tsv`, `selfmodules.tsv`, `selflinks.tsv` | Đếm ID và học phần, kiểm tên cột, dạng bài, liên kết cũ, dữ liệu trùng hoặc rỗng. |
| `coach/curriculum.py`, `lesson_guides.tsv`, `lesson_checks.tsv`, `lesson_resources.tsv` | Tìm phần giải thích, mẫu, bài nghe, bài kiểm tra và công cụ cũ có thể tái sử dụng. Xác định cái gì thật sự mở được ở React. |
| `api/selfstudy.py`, `api/song38.py`, `api/studies75.py` | Kiểm cách nạp catalog, phiên bản bài, điều kiện nộp, lưu sổ, xác thực bằng chứng, xem lại bản cũ. |
| `frontend/src/SelfStudy.tsx`, `StudyPortfolio.tsx`, `styleBriefs.ts`, `songCourse.ts`, `FirstSong.tsx`, `Studies.tsx` | Kiểm nội dung thật khi mở bài, gợi ý, ôn nền, đề mới, chẩn đoán, audio, portfolio và xử lý xung đột. |
| `coach/onsets.py`, `rubric75.py`, `review76.py`, phần Analyzer, Compare và luyện tai | Xác định công cụ đang có, giới hạn kỹ thuật, hợp đồng dữ liệu và các lỗi đã sửa cần giữ. |
| `tests/test_self_catalog.py`, `tests/test_selfstudy.py`, `frontend/e2e` và kiểm thử liên quan | Chụp kết quả nền trước khi sửa. Phân biệt bài đã mở, bài hoàn thành được, thao tác DAW đã xác minh và hiệu quả học tập. |

Mốc đối chiếu dự kiến gồm 35 học phần, mỗi học phần 10 bài. Sáu cấp có lần lượt 20, 50, 70, 80, 80 và 50 bài. Phiên bản đã khảo sát liên kết 65 ID kỹ năng cũ tới 62 bài mới. Bảo toàn cả các trường hợp nhiều ID cũ cùng trỏ một đích. Chụp danh sách ID, ánh xạ và trạng thái cũ thành dữ liệu kiểm thử trước khi thay đổi. Nếu HEAD lệch mốc, ghi khác biệt và giữ nội dung mới của người dùng.

Tái hiện các vấn đề dưới đây trước khi sửa. Nếu một vấn đề đã được giải quyết, giữ bản tốt hơn và bổ sung kiểm thử còn thiếu.

- Mỗi hàng hiện chủ yếu gồm đề, mốc nghe, giải thích, phép kiểm, cách sửa và đề chuyển giao. Một số phần chỉ dài một câu, chưa đủ giải thích nguyên lý hoặc dạy thao tác.
- Thuộc tính `prior` từng trỏ về bài liền trước sau sắp xếp. Quan hệ “trước trong mục lục” và “kỹ năng nền cần biết” phải được tách riêng.
- Ba bài Z01.08, P02.06 và A01.10 có điều kiện WAV riêng. Nhiều bài khác dựa vào tự khai. Phân loại lại theo mục tiêu của từng bài, không ép 350 bài đều nộp WAV.
- Sáu trục tự đánh giá dùng chung chưa mô tả rõ thế nào là thành công ở từng chuyên môn. Câu hỏi gợi ý dùng chung theo học phần có thể sai ngữ cảnh.
- Từ cấp 3 trở lên, UI có thể giấu cả phần dạy cốt lõi sau gợi ý. Tách quyền đọc kiến thức khỏi việc mở cách giải cho một lượt thi.
- Mỗi học phần từng chỉ có một bài mang nhãn “Tự sáng tạo”. Tăng độ tự chủ thật, giữ lịch sử các lượt cũ.
- Phép kiểm giao diện mở đủ 350 tiêu đề chưa chứng minh nội dung đã hiển thị hết, có thể thực hành, nộp bài, sửa hoặc vận dụng.

Tạo bảng kiểm kê theo từng ID, ưu tiên mở rộng tài liệu và công cụ sẵn có. Ghi lỗ hổng cụ thể, phần tái sử dụng, mục tiêu nâng cấp và loại bằng chứng. Chuyển sang triển khai ngay sau khi có đủ thông tin cho nhóm đầu.

## 3. Một bài 9.1 phải cho phép người học làm được gì?

Thiết kế mỗi bài theo ba cách vào có thể chuyển đổi. Giữ chung ID, lịch sử và học liệu.

- **Học từ đầu.** Thấy ngay đầu ra, cách chuẩn bị và bước đầu tiên. Từng thao tác có lý do, kết quả mong đợi và cách cứu khi làm sai.
- **Thực hành có hướng dẫn.** Dự đoán, nghe hoặc quan sát, thao tác, thử một thay đổi, so trước/sau, nhận phản hồi và làm lại.
- **Tự làm từ đề.** Đọc yêu cầu, tập tin đầu vào, giới hạn, đầu ra, thời gian dự kiến và tiêu chí. Ẩn phương án giải, thiết lập gợi ý và đáp án của đúng lượt này. Cho phép mở gợi ý chủ động và ghi lại việc hỗ trợ.

Cấp cao ưu tiên mở đề, vẫn có đường đọc bài giảng đầy đủ. Kiến thức nền, chú giải, phím tắt, hướng dẫn tiếp cận và xử lý lỗi thiết bị không bị tính là xem đáp án. Nếu phần giảng tiết lộ đúng lời giải của đề, cảnh báo trước khi mở, lưu mức hỗ trợ cho lượt đó và cho thử đề tương đương khác. Không phạt người học vì đọc lý thuyết.

### 3.1. Hợp đồng nội dung cho mọi bài

Mọi bài phải thực hiện được các chức năng sư phạm dưới đây. Tổ chức thành các mục mở dần, tránh một trang dài bắt người học đọc hết trước khi chạm DAW. Phần nào không áp dụng cần có phương án phù hợp hoặc lý do rõ trong dữ liệu biên soạn.

| Phần | Nội dung cần biên soạn riêng cho từng ID |
|---|---|
| Điểm xuất phát | Học viên đang vướng điều gì trong một dự án thật? Nêu một triệu chứng mà người mới nhận ra. Nêu điều người học sẽ tự làm được sau buổi học. |
| Điều kiện | Kỹ năng nền, dụng cụ, đầu vào hợp lệ, lựa chọn khi thiếu mic, MIDI keyboard, plugin hoặc phòng thu. Nêu thời gian đọc, thực hành và làm đề độc lập riêng. |
| Kiểm tra nhanh | Một câu đoán hoặc thao tác trước bài để phát hiện hiểu sai. Với người đã biết, có đường vào đề độc lập và quay lại đúng chỗ thiếu. |
| Mô hình dễ hiểu | Giải thích thuật ngữ bằng tiếng Việt, lý do hiện tượng xảy ra, cái gì thay đổi khi điều chỉnh, cái gì giữ nguyên và một ngoại lệ. Viết cho đúng trình độ. |
| Cầu nối từ tai tới kỹ thuật | Nêu dấu hiệu nghe hoặc quan sát trước khi chỉ thông số. Chẳng hạn “đầu tiếng bị mềm đi” khác gì “cả tiếng nhỏ đi”, kiểm ra sao khi cân mức. |
| Tình huống có lời giải | Mô tả trạng thái ban đầu, giả thuyết, thao tác, dự đoán, điều nghe được, cách đối chiếu và quyết định cuối. Ghi rõ đây là ví dụ sư phạm, không dựng kết quả học viên. |
| Phản ví dụ | Đưa một tình huống mà cùng thủ thuật gây hại hoặc không cần thiết. Giải thích điều kiện làm quyết định đổi chiều. |
| Thực hành trong DAW | Chia thành từng thao tác nhìn thấy được. Mỗi thao tác chỉ rõ cửa sổ, đối tượng đang chọn, điều khiển, hành động, dấu hiệu làm đúng, cách quay lại và lỗi thường gặp. |
| Kiểm tra giữa bài | Sau cụm thao tác quan trọng, yêu cầu người học chỉ ra thay đổi. Nếu chưa thấy, cho một nhánh sửa tại chỗ trước khi tiến tiếp. |
| Đối chiếu | Dùng nghe A/B, solo và toàn mix, đo MIDI, kiểm file, xem sơ đồ hoặc so hai phương án theo loại bài. Nêu điều kiện để so công bằng và yếu tố gây nhiễu. |
| Luyện kỹ năng | Ít nhất một lần tập có điều kiện rõ, một lần thay đổi bối cảnh và một bài vận dụng mới. Mỗi lần phải thay đổi một quyết định có ý nghĩa. |
| Tự cứu khi bí | Từng lỗi có triệu chứng, nguyên nhân có thể, phép thử phân biệt, thao tác sửa, cách xác minh lại và điều cần tránh. Có nhánh “không nghe thấy khác biệt”. |
| Sản phẩm | Học viên biết cần tạo gì, ở đâu, lưu như thế nào, phần nào ứng dụng đọc được, điều gì phải tự kiểm, cách gửi lại sau khi sửa. |
| Tự đánh giá | Tiêu chí riêng cho bài, mô tả mức đạt quan sát được, dẫn chứng cần ghi, lý do chọn A, B, cả hai hoặc bỏ cả hai. |
| Chuyển giao và ôn | Có đề thay đổi chất liệu hoặc ràng buộc sau 48 giờ và đề khác sau một tuần. Gợi ý đúng bài nền nếu thất bại. Liên kết sản phẩm với bước tiếp theo trong project. |

### 3.2. Viết đủ sâu mà vẫn dễ làm theo

- Không lấy số từ làm chuẩn đạt. Với khái niệm mới, cần giải thích đủ để học viên dự đoán được điều sẽ xảy ra khi thay đổi một yếu tố và biết một trường hợp nên làm khác. Với thao tác nhỏ như Save As, ưu tiên một chuỗi thao tác ngắn có kiểm tra mở lại. Không kéo dài bằng lịch sử hoặc định nghĩa chung.
- Mỗi bài có ít nhất một ví dụ cụ thể, một ngộ nhận được sửa, hai tình huống mắc lỗi khác nhau, một câu hỏi yêu cầu lý giải và một nhiệm vụ mới không hiện cách giải. Với quy trình phức tạp, biên soạn ít nhất ba nhánh chẩn đoán thực sự khác nhau. Cho phép tái sử dụng chú giải chuẩn nhưng phần ứng dụng phải gắn với nội dung riêng.
- Câu hỏi nhận biết có đáp án giải thích vì sao các lựa chọn khác chưa phù hợp. Với bài có nhiều giải pháp, nêu các phương án hợp lệ, điều kiện để chọn và dấu hiệu cần nghe. Tránh đáp án duy nhất cho các quyết định thẩm mỹ.
- Mọi chỉ dẫn như “làm cho ấm”, “cho có groove”, “thêm chiều sâu”, “nghe chuyên nghiệp hơn” phải được chuyển thành một dự đoán, một thao tác có thể đảo ngược và cách đánh giá bằng tai. Không coi plugin, preset hoặc thông số cố định là bí quyết.
- Trước khi đưa hướng dẫn menu, kiểm đúng phiên bản FL Studio và edition khi có điều kiện. Ghi nguồn và phiên bản đối với thông tin dễ thay đổi. Nếu thiếu xác minh, dạy theo chức năng, đánh dấu chỗ cần thử và không bịa đường dẫn. Nếu hướng dẫn phím tắt, luôn có cách thao tác bằng chuột.
- Viết mỗi bài để người học có thể hoàn thành offline. Liên kết bên ngoài chỉ để tham khảo thêm. Tóm lược bằng lời riêng, ghi nguồn cần thiết, không chép nguyên giáo trình, hình ảnh phần mềm hoặc bài giảng chưa có quyền.
- Với bài quản lý, brief, credit, bàn giao, thay bài nghe không phù hợp bằng kiểm tra người nhận tìm đúng phiên bản, khôi phục đúng dự án hoặc phát hiện hồ sơ thiếu. Không đặt trường “mốc nghe” bắt buộc cho một bài chỉ cần chứng minh đã lưu đúng thư mục.

## 4. Yêu cầu chuyên môn cho đủ 35 học phần

Giữ nguyên từng ID từ .01 đến .10 của mỗi học phần. Trước khi biên soạn, ghép từng mục tiêu dưới đây vào bài phù hợp nhất trong mười bài hiện tại. Nếu một chủ đề thiếu, bổ sung vào bài có mục tiêu gần nhất và ghi rõ phần mở rộng. Không ép đổi tên hoặc tráo ý nghĩa ID cũ để khớp bảng. Những yêu cầu sau là trọng tâm biên soạn và bằng chứng vận dụng, không phải tên chương thay cho nội dung.

### Cấp 0 • 20 bài • Tự vận hành một buổi làm nhạc

| Mã | Điều phải dạy sâu | Bằng chứng học viên tự làm được |
|---|---|---|
| Z01 | Thiết bị đầu ra, mức nghe, giao diện, nguồn âm, Pattern và Song, vùng phát, đường tín hiệu, lưu phiên bản, lỗi mất tiếng. Giải thích mỗi cửa sổ giải quyết việc gì. | Tạo lại một project trong thư mục khác, tìm một điểm mất tín hiệu và nghe đúng tệp vừa xuất sau khi đóng ứng dụng. |
| Z02 | Phân biệt MIDI và audio, nốt và âm sắc, tempo và thời lượng, phách và ô, vai trò kick, snare, clap, hi-hat, bass, lead. Dạy đếm trước khi sửa lưới. | Nghe và chỉ ra vai trò từng lớp, tự xác nhận vùng xuất, xử lý một trường hợp tệp xuất khác điều nghe trong project. |

### Cấp 1 • 50 bài • Năm vòng lặp có mục đích khác nhau

| Mã | Điều phải dạy sâu | Bằng chứng học viên tự làm được |
|---|---|---|
| F01 | Giữ phách khi click tắt, trọng âm, chia đôi và chia ba, khoảng nghỉ, sớm/trễ so với trôi nhịp, độ trễ thiết bị. | Ghi một lượt, chỉ chỗ mất ổn định, thử lại và giải thích bằng chứng. |
| F02 | Cao độ tương đối, quãng tám, âm chủ, quãng, âm giai, nốt trụ và nốt lướt, cách kiểm bằng tai và bàn phím. | Tìm lại điểm tựa ở âm vực khác và giải thích khi đổi âm sắc làm nghe nhầm. |
| F03 | Hợp âm ba, vai trò từng nốt, bass, thế đảo, khoảng cách bè, nốt chung, cách hòa âm thay đổi cảm nhận về cùng câu nhạc. | So hai cách xếp do học viên tự tạo, hát hoặc chỉ đường bè trên và chọn theo ý đồ. |
| F04 | Điểm vào, độ dài, velocity, snap, quantize, chuyển động giữa các lớp, phân biệt chỉnh có chủ ý với lỗi đánh lệch. | Sửa một chỗ cứng nhưng vẫn giữ mốc nhịp, đối chiếu trong cả loop. |
| F05 | Đường tín hiệu, gain đầu vào, fader, clipping, pan, mute/solo, cân mức nghe, kiểm mono và giữ bản gốc. | Lập hồ sơ năm loop, tự cứu một bản cân sai, nêu lý do giữ hay bỏ thay đổi. |

### Cấp 2 • 70 bài • Từ loop đến năm demo

| Mã | Điều phải dạy sâu | Bằng chứng học viên tự làm được |
|---|---|---|
| P01 | Nghe nhiều lượt theo vai trò, lập bản đồ năng lượng, phân biệt cấu trúc, hòa âm, màu tiếng, không gian. Rút nguyên tắc từ tệp được phép sử dụng. | Chuyển quan sát thành brief riêng có tiêu chí nghe được và hướng phối khác chất liệu tham khảo. |
| P02 | Pocket, accent, ghost note, swing, fill, chơi trước/sau phách, phối hợp kick/bass, điểm đổi groove. | So hai phiên bản trong cả bài, xác định mốc tốt hơn và một nơi chỉnh lưới làm mất cảm giác mong muốn. |
| P03 | Pitch và đuôi bass, envelope, khoảng nghỉ, octave, sub, 808, phân vai với kick. Phân biệt xung đột nhịp, trường độ và âm sắc. | Thử hai nguyên nhân và chọn giải pháp khi bass rõ trên tai nghe nhưng yếu trên loa nhỏ. |
| P04 | Motif, lời Việt, trọng âm, âm vực, khả năng lấy hơi, đường nét, hook và câu đáp, độ nhớ sau khi tắt phần đệm. | Tự viết, thu hoặc nhập hai phương án, so độ rõ của lời, thử nhớ lại sau thời gian nghỉ. |
| P05 | Chọn tiếng theo chức năng, register, transient, ADSR, filter, texture, layer, phase, sample hợp lệ. | Thay tiếng trước khi thêm xử lý, so hai cách đạt cùng vai trò và nhận ra lớp có thể bỏ. |
| P06 | Từ loop tới cấu trúc, thay đổi mật độ, cao trào, nhịp nghỉ, nối đoạn, khoảng trống, sự khác nhau giữa verse đầu và sau. | Tạo hai đường phát triển từ cùng vật liệu, cho người nghe hoặc chính học viên xác định chuyển đoạn khi không nhìn Playlist. |
| P07 | Chốt mục tiêu, hạn chế số lớp, lead, mix nháp, thu phản hồi, chọn điểm dừng, xuất demo và lưu phiên bản. | Đưa năm demo có mở đầu, phát triển, kết thúc vào hồ sơ. Chọn một demo để làm lại với giới hạn mới. |

### Cấp 3 • 80 bài • Hoàn thành năm bài nhạc

| Mã | Điều phải dạy sâu | Bằng chứng học viên tự làm được |
|---|---|---|
| I01 | Chức năng hòa âm, màu hợp âm mở rộng, dẫn bè, thế đảo, độ căng, khoảng trống dưới lead và những bối cảnh không dùng chức năng truyền thống. | Bảo vệ lựa chọn hòa âm bằng đường đi bè và tác dụng lên câu chính. |
| I02 | Comping, phối hợp hai tay, lead sheet, pedal, độ ngân, velocity, tiết tấu đệm, chỉnh MIDI giữ biểu cảm. | So lượt tự chơi với bản biên tập, phân biệt khác biệt do sự kiện MIDI và do tiếng đàn. |
| I03 | Câu chuyện toàn bài, đối đáp, viết bè phụ, thay đổi điểm tập trung, phát triển lần lặp, chuyển đoạn và kết bài. | Tự sửa đoạn hai để tạo thay đổi có ý nghĩa khi không tăng số lượng nhạc cụ. |
| I04 | Chuẩn bị thu, khoảng cách mic, nghe phòng, nhiều take, comping, hơi thở, click tại điểm cắt, timing, pitch và giữ chất giọng. | Ghi lý do chọn take, kiểm điểm nối khi solo và trong mix. Nếu chỉ có tệp sẵn, đánh dấu chưa thực hành đặt mic. |
| I05 | Cân bằng, headroom, dải phổ, masking, EQ, lựa chọn đổi âm sắc hoặc phối khí trước khi xử lý. | Trình bày một lần EQ giúp ích và một lần quyết định sửa từ nguồn sau khi cân mức. |
| I06 | Compressor, envelope, sidechain, automation, reverb, delay, tiền cảnh/hậu cảnh, tương thích mono. | Tạo tương phản không gian nhưng lời vẫn rõ, đánh giá tác động khi đổi sang đoạn dày hơn. |
| I07 | Lập giả thuyết, so reference đúng vai trò, cân mức, ABX, kiểm sai lệch do căn mốc, phân biệt khác biệt với sở thích. | Chọn một vấn đề ưu tiên, kiểm bằng hai cách và công bố điểm còn chưa chắc. |
| I08 | Kết thúc project, quản lý take, hồi phục, kiểm đầu đuôi, định dạng, nhận phản hồi, giới hạn sửa và bàn giao. | Năm bài khác nhau, mỗi bài có hai phiên bản. Bài cuối từ project trống, tự rà lại sau khi nghỉ. |

### Cấp 4 • 80 bài • Ba sản phẩm theo brief

| Mã | Điều phải dạy sâu | Bằng chứng học viên tự làm được |
|---|---|---|
| A01 | Tái hòa âm, dominant phụ, modal interchange, tritone substitution, passing chord, altered tension, lựa chọn nốt cần giữ hoặc bỏ. Dạy nghe điểm đến và kiểm tương tác với giọng. | Hai cách đệm cho một lead tự có, giải thích chuyển động bè và lựa chọn khi một nốt màu gây tranh chấp với vocal. |
| A02 | Chuyển giọng trực tiếp, hợp âm chung, giọng xa, pedal point, harmonic rhythm, giới hạn âm vực và cách chuẩn bị cao trào. | Thử hai đường chuyển và một cách giữ nguyên giọng. Giải thích lợi ích và chi phí của mỗi hướng. |
| A03 | Microtiming, nhịp chồng, chia ba, nhịp lẻ khi phù hợp, nhịp điệu giọng hát, quan hệ giữa swing toàn cục và dịch nốt thủ công. | Tạo ba cảm giác khác nhau, xác nhận độ ổn định khi đổi tempo, tránh áp cùng một ngưỡng cho mọi bài. |
| A04 | Xây bảng màu riêng, resampling hợp lệ, bão hòa, xử lý song song, layer, tương phản, giới hạn âm sắc và tính nhận diện. | Dùng chung một ý đồ âm sắc ở hai bối cảnh khác nhau, chỉ ra lớp thừa qua thử nghiệm tắt/bật. |
| A05 | Chỉ đạo take, ngữ điệu và thanh điệu tiếng Việt, phụ âm, bè đôi, bè hòa âm, ad-lib, comping theo cảm xúc, hiệu ứng theo câu. | Đánh giá rõ lời, vai trò bè và cảm xúc trong stereo, mono và đoạn dày. |
| A06 | Drum bus, parallel compression, saturation, dynamic EQ, multiband, Mid/Side, phase, automation, đơn giản hóa chuỗi. | So giải pháp từ nguồn, thao tác tay và xử lý động. Nêu trường hợp bypass tốt hơn. |
| A07 | Pre-master, loudness, crest factor, sample peak, peak nội suy, giới hạn true peak, limiter, clipping, bản nén, loa nhỏ và tai nghe. | Chọn bản giao theo brief, giải thích rủi ro khi chỉ nhìn LUFS và nêu điều chưa thử được trên thiết bị khác. |
| A08 | So phong cách qua groove, ngôn ngữ hòa âm, chất liệu, âm sắc, cách hát và bố cục. Phép đổi phong cách phải có mục tiêu nghe. | Lưu ba brief gồm sản xuất cho lead, đổi phong cách và cứu bản phối. Trình bày ít nhất hai phương án hợp lý cho mỗi đề. |

### Cấp 5 • 50 bài • Mô phỏng quy trình nghề nghiệp và EP

| Mã | Điều phải dạy sâu | Bằng chứng học viên tự làm được |
|---|---|---|
| R01 | Đọc brief, làm rõ từ cảm tính, lịch, khán giả, ngân sách giả định, âm vực, mốc duyệt và thứ tự ưu tiên. | Chuyển một brief mâu thuẫn thành tiêu chí có thể nghe hoặc kiểm, ghi câu cần hỏi và cách cắt phạm vi. |
| R02 | Chuẩn bị buổi thu, thống nhất cách làm, hướng dẫn nghệ sĩ, quản lý take, bảo vệ cá tính, xử lý bất đồng. | Nộp kế hoạch phiên và nhật ký quyết định. Ghi rõ tình huống mô phỏng nếu chưa làm với người thật. |
| R03 | Dịch feedback thành giả thuyết, giữ phạm vi sửa, so mù, xử lý phản hồi trái nhau, quản lý phiên bản. | Phản hồi một yêu cầu mới sau bản đầu, chứng minh điều đã thay đổi và lý do từ chối một phương án. |
| R04 | Stems và bản stereo, điểm bắt đầu, đuôi, đặt tên, nguồn âm, credit, thông tin quyền, manifest, kiểm mở tại thư mục độc lập. | Phát hiện lỗi trong gói thử, sửa và xác minh lại sau khi đổi vị trí bản sao. Không tự xác nhận quyền sử dụng. |
| R05 | Chọn bài, trình tự cảm xúc, tính thống nhất, kiểm xuyên suốt, portfolio, thay đổi giữa chừng, khôi phục gói. | EP tối thiểu ba bài, nhật ký sửa, bản giao, bảng kê nguồn, bằng chứng mở lại và phần tự phê bình có lý do. |

Giữ những đề phong cách đang có. Trước khi ghi một phong cách được đào sâu, phải có cách nghe đặc trưng trong bối cảnh cụ thể, ít nhất hai lựa chọn khác nhau và một bài vận dụng. Tránh quy một vùng văn hóa thành thang âm, nhạc cụ hoặc công thức cố định. Dùng Pop R&B hiện đại, hơi retro, sáng vừa, groove Funk, nét Việt Nam hoặc Đông Á và không saxophone làm một đề xuyên suốt tùy chọn. Học viên tự tạo chất liệu, giải thích lựa chọn và thử gỡ từng yếu tố.

## 5. Sáu bài chuẩn phải triển khai xuyên suốt trước khi mở rộng

Dùng sáu ID dưới đây làm chuẩn cho sáu cấp. Đọc hàng hiện tại trước khi sửa. Các tình huống sau bổ sung chiều sâu vào mục tiêu cũ. Làm trọn từng luồng gồm nội dung, thao tác, bằng chứng, phản hồi, lưu, tải lại và đề vận dụng. Không biến sáu ví dụ thành một mẫu văn bản được thay danh từ 344 lần.

### Z01.08 • Bấm Play nhưng không nghe tiếng

- Bắt đầu với một tệp WAV ngắn được phép sử dụng. Hướng dẫn kiểm mức nhỏ, cách dừng phát và cách thử tệp ngoài project. Dùng sơ đồ “tệp → clip → kênh → Mixer → Master → thiết bị” có giải thích thuật ngữ, nêu các trường hợp định tuyến khác.
- Dạy người mới nhìn vạch chạy, vùng phát và đồng hồ mức. So một lần ở Song với một lần ở Pattern, một lần tắt kênh với một lần vạch phát nằm sau clip. Mỗi lần phục hồi trạng thái gốc.
- Tạo cây lựa chọn. Vạch không chạy thì kiểm transport và thiết bị. Vạch chạy nhưng kênh không có tín hiệu thì kiểm đúng nguồn, vùng phát, chế độ và mute. Kênh hoạt động nhưng Master im thì kiểm đường định tuyến. Master có tín hiệu nhưng im thì kiểm thiết bị đầu ra, hệ điều hành và đường nghe. Tránh bù bằng tăng âm đột ngột. Ứng dụng hỏi điều học viên quan sát được, không giả vờ đọc Mixer.
- Yêu cầu chỉ ra nơi có tín hiệu cuối cùng, phép thử và kết quả sau sửa. Giữ nộp WAV A nghe được. Phân biệt project phát được với file xuất đúng. Đề 48 giờ dùng tệp khác. Đề một tuần yêu cầu tìm lỗi bản xuất bị thiếu đầu hoặc mất một lớp.

### F04 • Chọn ID hiện hữu về velocity và độ dài nốt

- Tra đúng ID trong F04 và ghi vào bảng kiểm trước khi sửa. Nếu kỹ năng trải trên nhiều bài, chọn một bài chính và liên kết tới phần còn lại. Dạy cách nhận ra velocity, vị trí bắt đầu và độ dài là ba thuộc tính khác nhau. Một nhạc cụ có thể đổi âm sắc khi nhận velocity khác, một nhạc cụ khác có thể gần như không phản ứng.
- Cho học viên dùng chính pattern của mình. Giữ vị trí, chỉ thay velocity một sự kiện. Phục hồi, chỉ thay chiều dài. So cùng đoạn, chỉ ra thay đổi nào do âm sắc, thay đổi nào do thời gian. Nếu không nghe khác, kiểm mapping, cơ chế one-shot hoặc release.
- Chứng minh bằng MIDI nếu có hỗ trợ phù hợp, hoặc bằng ghi chú mốc và hai lần kiểm trong Piano roll. Đề sau đổi nhạc cụ và dự đoán điều có thể không còn đúng.

### P02.06 • Vì sao bass và kick chưa ăn nhau?

- Mở bằng câu hỏi nghe ở đoạn tám ô tự làm. Người học đánh dấu cú kick bị mờ trước khi đo. So kick riêng, bass riêng, cặp kick/bass và toàn bài. Dự đoán nguyên nhân trước khi nhìn lưới.
- Dạy phân biệt đầu bass trùng kick, đuôi tiếng trước che kick, vùng trầm quá dày và sai lệch do căn hai bản xuất. Mỗi nguyên nhân có phép thử riêng. Tách độ dài nốt MIDI khỏi đuôi âm thực.
- Xuất A rồi thay đúng một yếu tố. Xuất B cùng vùng, tempo và chuỗi xử lý. So cùng mốc, điều chỉnh mức nghe và thử ẩn danh. Chấp nhận A, B hoặc làm lại nếu nêu lý do. Không suy ra masking chỉ từ phổ chồng nhau.
- Giữ phép ghép onset một–một, sai lệch có dấu và trường hợp qua vạch ô. Tách thiếu/thừa khỏi lệch nhịp. Bảo toàn hồi quy 1 tick, 50 tick, PPQ khác, chia ba và xử lý sai tempo. Cho xem chi tiết một ô mà không bị nhảy về ô ưu tiên. Đề mới đổi tempo và cách nhấn, học viên phải tự chọn chi tiết cần giữ lơi.

### I08.10 • Từ project trống đến bản giao

- Học viên tự đặt brief ngắn, giới hạn thời gian và tiêu chí để quyết định dừng. Làm bản đầu từ trống. Ghi ba mốc trước khi xem phân tích, nghỉ rồi quay lại chọn một thay đổi quan trọng.
- Hướng dẫn phân biệt thay đổi do phối khí với thay đổi do độ lớn, lấy hai bản cùng vùng và giữ bản có lợi cho chủ ý. Cho phép chứng minh phương án đã thử và quay lại A.
- Hồ sơ năm bài gồm mục tiêu riêng, nguồn, phiên bản, thay đổi, quyết định cuối và cách kiểm mở lại. Không nhận năm tên file của cùng một bài như năm dự án đã xác minh. Khi chỉ có thông tin người học nhập, ghi nhãn tự khai.

### A06.05 • Cân nhắc nén đa dải

Đây là bài chuẩn về **độ sâu lý thuyết và khả năng tự quyết định**. Viết thành bài dạy thật trong ứng dụng, không chép nguyên yêu cầu kỹ thuật này làm bài học.

1. **Tình huống.** Vài nốt bass nhô lên ở điệp khúc, vocal đang ổn. Mục tiêu là giảm cảm giác trầm lấn ở các mốc đó và bảo toàn độ rõ của lời, lực kick và chuyển động tự nhiên. Giữ bản gốc. Đề nghị học viên tự lấy đoạn có cả mốc gặp vấn đề và mốc đang ổn.
2. **Giải thích từ nguyên nhân đến cách nghe.** Bộ chia dải phân tín hiệu theo tần số. Bộ nén phản ứng với mức tín hiệu của dải theo cấu hình. Giải thích crossover, vùng chồng của bộ lọc, threshold, ratio, attack, release, knee khi có, gain reduction và bù mức. Nêu đặc tính tùy thiết kế plugin. Dạy phân biệt đỉnh ngắn và độ ngân dài, nén cả bus và nén vùng trầm. Không hứa mỗi dải tách biệt tuyệt đối.
3. **Kiểm nguyên nhân.** Nếu chỉ một nốt hoặc một clip gây vấn đề, thử chỉnh tại nguồn hoặc automation. Nếu một vùng hẹp thỉnh thoảng cộng hưởng, xem xét EQ động. Nếu lệch cân bằng ổn định suốt bài, thử fader, chọn tiếng hoặc EQ tĩnh. Nếu năng lượng một dải rộng thay đổi theo đoạn và tác động toàn mix không mong muốn, mới thử multiband. Mỗi phương án có một ví dụ nghe và điều kiện bác bỏ.
4. **Thực hành FL Studio.** Dùng bản sao project. Nếu Maximus hoặc công cụ tương đương có sẵn, xác minh tên điều khiển và cách chọn dải theo phiên bản. Giải thích khi plugin dùng đường cong thay cho núm threshold/ratio, cách đọc vùng dưới hoặc trên đường truyền tuyến tính và ảnh hưởng của khâu master trong plugin. Tránh nêu núm không tồn tại. Nếu chưa có plugin, vẫn thực hành phương án automation, đánh dấu phần chưa làm được.
5. **Thí nghiệm có đối chứng.** A là bản gốc. B là phương án chỉnh tay. C là xử lý động khi có. Đầu tiên so bật/tắt với thiết lập trung tính để nhận ra thay đổi ngoài ý muốn. Chỉ thay một yếu tố mỗi lượt, khớp mức phát, kiểm trễ khi cần, nghe cả mốc lỗi và mốc vốn ổn. Nghe solo dải để tìm vùng, ra quyết định trong toàn mix.
6. **Học bằng phản ví dụ.** Trong bản sao, thử tác động mạnh vừa đủ để nhận ra đầu kick tù, mức âm nhấp nhô hoặc bass bị giữ xuống quá lâu. So attack và release khi giữ các yếu tố khác. Quay về mức hợp lý. Giải thích nhiều nguyên nhân có thể cùng gây triệu chứng. Không biến một giá trị thời gian hay tần số thành đáp án chung.
7. **Chẩn đoán.** Nếu C có vẻ hay hơn vì to hơn, cân mức rồi so lại. Nếu kick yếu, kiểm tốc độ phản ứng và mức giảm. Nếu âm lượng trồi sụt, kiểm thời gian hồi, tín hiệu kích hoạt và mức tác động. Nếu phần trầm mất tự nhiên gần điểm chia, so dải khác và phương án nguồn. Nếu không nghe lợi ích ổn định, giữ bản đơn giản hơn.
8. **Nộp và chấm.** Ghi hai mốc, phạm vi dải, lý do chọn giải pháp, thay đổi nghe được ở đoạn lỗi và tác dụng phụ ở đoạn sạch. Chọn A hoặc B có thể đạt mức cao nhất nếu lập luận tốt. Không có Maximus thì không tự xác nhận biết dùng Maximus. Phân biệt “chọn được phương pháp” với “thực hiện được kỹ thuật”.
9. **Chuyển giao.** Sau 48 giờ đổi sang nguồn có một nốt đơn lẻ bất thường. Sau một tuần thử bản mới với vấn đề quanh vùng chia. Học viên tự quyết định có cần multiband, mô tả điều gì khiến họ đổi ý.

Ví dụ một tiêu chí riêng của A06.05 là “Chọn mức can thiệp ít gây tác dụng phụ”. Mức 0 áp dụng theo tên hiệu ứng, chưa kiểm đầu ra. Mức 1 làm theo chỉ dẫn và nhận ra một thay đổi. Mức 2 tự so ít nhất hai phương án ở cùng mức, kiểm hai mốc và chọn được phương án phù hợp. Mức 3 lặp được trên bối cảnh mới, phát hiện tác dụng phụ và bảo vệ quyết định giữ, sửa hoặc bỏ. Khi thiếu dữ liệu, hiển thị trạng thái riêng.

### R05.10 • EP và portfolio

- Trước khi làm, học viên mô tả người nghe, chủ đề, ba bài tối thiểu, vai trò từng bài, màu âm chung và đặc điểm riêng. Chỉ rõ phần việc đã làm từ các học phần trước, thời gian còn lại dành cho biên tập và giao gói. Không hứa hoàn thành một EP từ đầu chỉ trong thời lượng buổi chốt.
- Nộp bản đầu, sau đó mới mở một thay đổi yêu cầu mô phỏng. Chọn hai ràng buộc có tác động thật như đổi thứ tự và thêm bản không giọng. Yêu cầu phản hồi, phân tích chi phí, lưu bản sửa và so xuyên suốt.
- Bảng kê thực hành gồm tên bản, vai trò, phiên bản, định dạng, đầu/đuôi, nguồn, tình trạng quyền, credit, vị trí tương đối và xác nhận mở lại. Không yêu cầu tải project cá nhân lên mạng. Thử trên bản sao sạch, tránh đụng thư mục nguồn. Ghi rõ phần ứng dụng đã kiểm và việc do học viên xác nhận.
- Chấm theo nhất quán, khác biệt có mục đích, khả năng truy nguyên thay đổi, tình trạng file, xử lý phản hồi và giải thích nghệ thuật. Không cấp chứng nhận nghề nghiệp tự động.

### Kiểm thử liên cấp riêng cho A01.10

Bảo toàn đề R&B có màu Việt Nam hoặc Đông Á. Hai bản đệm phải giữ cùng lead của học viên, nêu mốc xử lý nốt căng và mốc độ rõ lời. Sau khi nộp A/B mới xuất hiện phản hồi mô phỏng yêu cầu điệp khúc mở hơn, giọng vẫn gần, tempo giữ nguyên. Chọn hai giả thuyết, thử một phương án C và giải thích cái giá phải trả. Phân biệt lời giải của bài chính với đề chuyển giao. Không tự đưa ra giai điệu, vòng hòa âm hoàn chỉnh hoặc sản phẩm thay học viên.

## 6. Thực hành, bằng chứng và đánh giá từng kỹ năng

### 6.1. Phân loại bằng chứng theo bài

Mỗi bài khai báo bằng chứng tối thiểu, bằng chứng tùy chọn, phương án thay thế, điều kiện không thể kết luận và cách thử lại. Dùng quy tắc theo dữ liệu thay cho chuỗi điều kiện dựa vào ba ID. Không biến mọi bài thành cùng một biểu mẫu.

| Nhóm bài | Bằng chứng phù hợp | Không được suy ra |
|---|---|---|
| Thao tác, lưu, khôi phục | Kết quả mở lại, đường đi tín hiệu, bước tìm lỗi, đối chiếu tình huống | Ứng dụng nhìn thấy mọi thao tác FL Studio nếu không có tích hợp thực. |
| Nhận biết bằng tai | Dự đoán, lựa chọn ẩn danh, lượt thử lại, mô tả dấu hiệu và mốc | Một lượt đoán đúng là đã thành thạo. |
| MIDI và timing | Dữ liệu nốt, kênh, PPQ, tempo, độ lệch, điều kiện ghép, mốc nghe và chủ ý | Lệch lưới là sai nhạc, velocity là lực tay tuyệt đối, MIDI cho biết chất lượng âm sắc. |
| Audio, mix và mastering | Một WAV hoặc cặp A/B cùng bối cảnh khi cần, mốc nghe, kiểm điều kiện, số đo và quyết định | Một giá trị peak, LUFS hoặc correlation xác nhận bài hay. |
| Sáng tác, phối khí | Bản nháp và phương án khác, ý đồ, mốc so sánh, lựa chọn và lý do | Phương án khác ví dụ là sai. |
| Brief và nghề nghiệp | Yêu cầu, giả thuyết, giới hạn, hồ sơ nguồn, bảng kê, lần sửa và phép thử mở gói | Người thật đã duyệt hoặc quyền sử dụng đã được xác minh nếu chỉ tự khai. |

Bài yêu cầu bằng chứng khách quan phải kiểm đúng kiểu tệp, khả năng đọc, dữ liệu cần thiết, điều kiện so và trường hợp thiếu thông tin. Cho lưu nháp khi chưa đủ, hiển thị đúng lý do và cách tiếp tục. Giữ hành vi hợp lệ cho bài nghe tĩnh, khoảng lặng có chủ ý và nhiệm vụ không dùng audio. Không mặc định tệp có tín hiệu là bài làm đúng. Dấu nhận diện khác nhau không tự chứng minh tác phẩm độc lập.

### 6.2. Phản hồi không dùng AI

Viết các quy tắc gắn với bài và dữ kiện cụ thể. Phản hồi cần cho người học biết quan sát nào dẫn tới nhận xét, giới hạn, ưu tiên tiếp theo và cách nghe kiểm lại. Mỗi lần chỉ ưu tiên một vấn đề và cho phép xem phần còn lại. Khi thiếu dữ liệu, nói chính xác cần thêm gì. Khi không đủ khả năng đo, chuyển sang tự nghe có hướng dẫn. Không suy đoán đã nghe tệp khi ứng dụng chỉ có văn bản.

Ví dụ phản hồi P02.06 khi chỉ có bản tổng là “Bạn đánh dấu cú kick ở ô 6. Bản tổng chưa tách được bass. Hãy tắt riêng bass tại mốc này rồi bật lại. Nếu đầu kick vẫn mờ, kiểm âm sắc kick trước khi rút đuôi bass.” Chỉ chèn ô 6 nếu đó là mốc được cung cấp thật. Mọi số liệu, nhãn phiên bản, tên bè và mốc trong phản hồi lấy từ dữ liệu đã kiểm tra.

### 6.3. Tiêu chí riêng và sự tiến bộ

- Giữ sáu trục đánh giá cũ làm khung liên thông. Mỗi bài chọn từ hai đến năm tiêu chí có ý nghĩa riêng và viết mô tả từng mức 0–3 có thể quan sát được. Hiển thị “chưa có bằng chứng” và “không áp dụng” tách khỏi điểm 0. Không buộc chấm sáu mục vô nghĩa ở bài nhập môn.
- Tách điểm kỹ thuật, sự phù hợp với ý đồ, tự sửa, khả năng chuyển giao và nhận xét người duyệt. Không trộn mức hỗ trợ vào chất lượng nghệ thuật. Không biến đánh giá tự khai thành kiểm tự động. Không hạ điểm nếu chọn phương án đơn giản hơn có căn cứ.
- Tách “đã đọc”, “đã luyện có trợ giúp”, “đã nộp”, “đã tự kiểm”, “tự khai làm lại độc lập”, “đã thử lại sau thời gian chờ” và “được người thật xác nhận”. Hỗ trợ học tiếp khi không có người duyệt. Giữ điều kiện xác nhận cũ, các lần thực hiện riêng biệt và lý do có bằng chứng.
- Giữ ba mức gợi ý theo bài. Mức 1 là câu hỏi giúp khoanh vùng, mức 2 là phép thử phân biệt, mức 3 là thao tác cứu cụ thể. Lưu mức cao nhất theo lượt, kể cả khi đổi tab hoặc tải lại. Khi lưu gợi ý lỗi, không ghi sai thành lượt độc lập. Không để việc mở ghi chú thuật ngữ bị tính là gợi ý giải đề.
- Cho luyện đề mới ngay. Tính riêng lần kiểm giữ kỹ năng sau ít nhất 48 giờ và lần kiểm chuyển bối cảnh sau ít nhất 7 ngày từ mốc tự kiểm gốc. Chọn mốc nhất quán, lưu vào lượt và kiểm bằng đồng hồ giả lập trong test. Việc sửa ghi chú không làm lùi lịch. Nêu rõ lịch theo UTC+7. Đề tuần phải thay đổi vấn đề chuyên môn, tránh chỉ đổi tên, BPM hoặc thêm câu “hãy tự làm lại”.
- Tăng bài tự sáng tạo chính ở cấp 4 lên 24–32 trong 80 bài, cấp 5 lên 20–25 trong 50 bài. Đếm một lần theo ID. Chỉ phân loại lại sau khi đã viết đề mở, ràng buộc, ít nhất hai hướng hợp lý, tiêu chí và đầu ra. Giữ các dạng luyện còn lại trong mỗi học phần. Không hi sinh bài nền để đạt tỷ lệ. Nếu chưa đạt, báo thiếu rõ ràng.

## 7. Thiết kế đường học, UI và dữ liệu

### Quan hệ kỹ năng

Tách “Bài trước/Bài sau” khỏi “Bạn cần biết gì?”. Khai báo nhiều kỹ năng nền cùng lý do và bài ôn đúng điểm yếu. Phân biệt bắt buộc về mặt thao tác, nên biết và đọc thêm. Kiểm ID sai, chu trình tiên quyết, nút mồ côi và điểm vào từ tìm kiếm. Không khóa cứng người đã biết nghề. Cho kiểm tra nhanh hoặc bỏ qua có ghi nhận.

Ví dụ A06.05 cần kiểm hiểu phổ tần, compressor, quan hệ attack/release với đường bao, cân mức và thao tác so A/B. Tìm ID đúng trong repo. Nếu kiến thức về crossover chưa có, thêm đoạn dạy ngắn vào đúng bài hiện có. Khi người học không nghe được khác biệt sau cân mức, gợi ý bài ôn nghe và kiểm lại cùng đoạn. Không đưa về bài ngay trước chỉ vì ID đứng gần nhau.

### Giao diện học

- Hôm nay hiển thị một việc có thể làm ngay, thời gian thực tế, sản phẩm đang dở và nút quay lại đúng bước. Từ mục lục cho tìm theo vấn đề đời thường như “bass ù”, “không nghe tiếng”, “chorus không mở”, “giọng bị chìm”, có và không dấu.
- Mở bài thấy mục tiêu, đầu vào, đường vào phù hợp và một hành động chính. Có đường chuyển nhanh giữa học, nghe, thực hành, ghi bằng chứng và nộp. Giữ vị trí đọc, lựa chọn, trạng thái tệp và nội dung nháp khi hợp lý. Không tự phát âm thanh.
- A/B có trạng thái phát/dừng rõ, cùng mốc khi so được, chỉ báo sai vùng, khả năng nghe lại đoạn, nút quay về bản gốc. Khi không thể đồng bộ, giải thích vì sao. Cân mức nghe không được ghi đè hoặc làm sai số đo gốc. Khi nghe mù, tránh lộ qua nhãn, URL tải hiển thị, tiêu đề, tên file, đồ thị hoặc nội dung cho trình đọc màn hình.
- Phản hồi nằm cạnh thao tác liên quan. Khi học viên chọn một tiêu chí hoặc mốc rồi hỏi “Vì sao?”, trả về đúng mục và lượt hiện tại. Giữ bản tốt trước nếu tệp mới lỗi, hiện rõ đang xem kết quả cũ. Chặn kết quả cũ ghi đè yêu cầu mới.
- Trải nghiệm PC ở 1366×768 và 1920×1080, zoom 125% và 150%, tiếng Việt, điều khiển bàn phím, focus, trạng thái lỗi, độ tương phản, không chỉ dựa vào màu. Không biến màn hình thành 350 thẻ hoặc 15 mục bắt mở liên tiếp.
- Từ hồ sơ, chọn một sản phẩm, xem các bài cùng đóng góp vào sản phẩm đó, những quyết định đã đổi, bản nào còn thiếu, mục tiêu tiếp theo và bằng chứng nào chỉ là tự khai. Dẫn học viên quay về đúng project thay vì yêu cầu nhập lại mọi thứ.

### Kiến trúc và tương thích

- Dùng một nguồn dữ liệu chuẩn, có kiểu và kiểm tra lúc build. Có thể giữ TSV làm chỉ mục và dùng dữ liệu có cấu trúc theo từng học phần cho nội dung sâu. Tránh có hai bản lời giảng phải sửa bằng tay. Không nhồi toàn bộ học liệu vào một component, một chuỗi phân cách phức tạp hoặc hàng trăm câu điều kiện theo ID.
- Dữ liệu tối thiểu gồm ID, phiên bản, ánh xạ cũ, dạng luyện, mục tiêu, điều kiện và lựa chọn thay thế, các kỹ năng nền, từng bước dạy, minh họa, câu kiểm tra và giải thích, nhánh sửa lỗi, ba gợi ý, đề độc lập, đề 48 giờ, đề tuần, quy tắc nộp, tiêu chí, giới hạn và nguồn. Tham chiếu tài nguyên bằng ID ổn định. Nạp mục lục nhẹ trước, chi tiết theo bài. Đo kích thước và thời gian trước/sau.
- Tách mã hiển thị, đọc học liệu, xử lý âm thanh, lưu tiến độ, lịch ôn và quy tắc đánh giá. Dùng hợp đồng API và cơ chế sinh kiểu hiện có. Không đổi format cũ khi chưa có đường đọc lại và kiểm thử. Đảm bảo học liệu có trong bản cài thật, không chỉ hoạt động từ thư mục mã nguồn.
- Giữ hồ sơ, project, sổ `.songs.sqlite3`, lịch ôn trình duyệt, ID kỹ năng, dữ liệu `songs_v1`, `self_v1`, xác nhận cũ và bản ghi lịch sử hợp lệ. Gắn phiên bản đề và tiêu chí với từng lượt. Không sửa nghĩa điểm cũ hoặc biến lượt có gợi ý thành độc lập. Dùng bản sao tạm để thử migration, chạy lại lần hai, kiểm xung đột hai tab, sao lưu, khôi phục, rollback và mở lại bài dở.
- Trong đường tự học, chặn lời gọi model và kết nối ngoài ở cả frontend và backend, kể cả khi cấu hình toàn cục đã bật model cho khu vực khác. Chỉ gọi dịch vụ cục bộ cần thiết của ứng dụng. Kiểm đường dẫn trực tiếp, lịch sử trình duyệt, điều hướng từ công cụ cũ và server restart. Không xóa tính năng AI ở khu vực khác.
- Dùng học liệu sẵn có được phép tái sử dụng, ví dụ do người dùng cung cấp hợp lệ, dữ liệu sự kiện thử phi âm nhạc hoặc quy trình để người học tự tạo mẫu trong DAW. Không giao cho học viên đi tải nhạc bên ngoài để mở khóa bài. Không tự soạn, dựng sẵn nhạc, beat, giai điệu, MIDI bài nhạc hoặc đáp án sáng tác bằng code. Không ghi âm ngầm, lưu file thô ngoài thỏa thuận hay gửi dữ liệu ra ngoài. Nếu cần ví dụ chưa có quyền, ghi chính xác tài nguyên thiếu và cung cấp đường thực hành hợp lệ tương đương.

## 8. Kế hoạch triển khai có thể tiếp tục qua nhiều phiên

1. **Kiểm kê.** Chụp baseline, lập bảng theo đủ 350 ID, ghi chỗ còn thiếu, làm test tái hiện các vấn đề đang tồn tại. Giữ một bản ghi bền vững trong repo để phiên sau biết việc đã làm.
2. **Thử thiết kế trên sáu bài chuẩn.** Hoàn thành từ dữ liệu tới UI và lưu. Kiểm bài A01.10 riêng. Đọc lại dưới góc độ người mới, người biết nghề và người không có thiết bị bổ sung. Chỉnh cấu trúc chung trước khi nhân rộng.
3. **Biên soạn đủ 35 học phần.** Làm lần lượt Z01–Z02, F01–F05, P01–P07, I01–I08, A01–A08, R01–R05. Mỗi đợt một học phần mười ID, tính cả bài chuẩn có sẵn. Đọc nội dung cũ của từng bài, xác định chỗ yếu, viết, tích hợp, thử và rà lại. Nếu một chủ đề lặp từ cấp trước, chỉ ra yêu cầu mới khó hơn ở đâu.
4. **Sau mỗi đợt.** Chạy kiểm tra học liệu, test phần đổi, mở từng ID qua UI, kiểm ít nhất một luồng trọn vẹn đặc thù của học phần, rà nội dung trùng, đọc lại mười đề độc lập. Sửa thiếu sót tại nguồn rồi chạy lại. Tiếp tục học phần kế tiếp trong cùng phiên nếu còn khả năng. Không yêu cầu xác nhận sau từng nhóm.
5. **Kiểm xuyên cấp.** Từ người mới tới bản xuất đầu tiên, từ loop tới demo, từ demo tới bài hoàn chỉnh, từ yêu cầu nghệ sĩ tới bản sửa và portfolio. Kiểm đường tắt cho người có kinh nghiệm. Xác nhận lịch ôn và liên kết bằng chứng vẫn đúng khi đổi project.
6. **Kiểm toàn bộ trên trạng thái cuối.** Kiểm lại dữ liệu, backend, frontend, build, đóng gói, khôi phục, offline và E2E sau thay đổi cuối cùng. Ghi mã commit hoặc dấu nhận diện trạng thái đã kiểm. Cập nhật README, TASKS và hướng dẫn sử dụng đúng phiên bản. Không trộn số ca từ những lần chạy chồng lấn hoặc mốc code khác nhau.

Ưu tiên dùng tài liệu theo dõi sẵn có. Nếu chưa có nơi phù hợp, tạo `docs/zero/9.1/` với bảng kiểm theo ID, hướng dẫn QA, nhật ký quyết định và trạng thái tiếp tục. Bảng theo ID cần có khoảng trống ban đầu, tệp nội dung, phiên bản, trạng thái biên soạn, mở UI, kiểm luồng, xác minh DAW, người duyệt, học viên thử, lỗi và việc tiếp theo. Hạn chế báo cáo viết tay khi có thể tính trực tiếp từ dữ liệu.

Khi hết giới hạn phiên thật sự, để repo ở trạng thái chạy được, ghi rõ ID đang dở, lệnh cần chạy lại và bước tiếp theo. Khi khởi động lại, đọc trạng thái và xác minh bằng code. Không làm lại bài đã hoàn thành nếu không có lý do. Không dùng bản nháp trống, đoạn văn lặp, tên mới, số lượng trường hoặc nhãn “đã xong” để thay thế công việc biên soạn.

## 9. Kiểm thử bắt buộc và chống báo cáo sai

Dùng lệnh, môi trường và công cụ thật trong repo, xem lại hướng dẫn Windows hiện có. Chạy các bộ kiểm tra đang áp dụng, gồm pytest, đồng bộ kiểu API, lint, typecheck, unit, build, E2E Edge và kiểm thay đổi Git. Dùng cơ sở dữ liệu tạm, dữ liệu giả đánh dấu rõ và đồng hồ giả lập cho lịch. Không hạ ngưỡng, xóa kiểm thử, tăng timeout tùy tiện, sửa kết quả cũ hoặc bỏ điều kiện xác minh để đạt PASS.

| Phạm vi | Tình huống và điều kiện đạt |
|---|---|
| 350 ID | Giữ đúng danh sách ID đã chụp, đủ 35 học phần, số lượng từng cấp, không nhân đôi, không mất ánh xạ cũ, không thiếu tham chiếu, không có chu trình tiên quyết. Mục lục và trang chi tiết trỏ cùng phiên bản. |
| Độ sâu | Kiểm thiếu mục, lỗi dữ liệu, thuật ngữ không giải thích, các bước thiếu điểm kiểm tra, gợi ý tiết lộ đáp án, đề 48 giờ và đề tuần trùng nhau. So tương đồng sau khi bỏ ID, số, tên thể loại và từ dùng chung. Mọi cờ gần trùng phải được đọc và xử lý. Kiểm tra tự động không tự duyệt tính đúng về âm nhạc. |
| Nội dung riêng | Với từng ID lưu một ghi chú rà soát cụ thể về điều học viên dễ hiểu sai, cách kiểm và điều phải tự quyết. Không tạo 350 nhận xét giống nhau. Tách rõ Codex tự rà với giáo viên độc lập. |
| UI đủ 350 bài | Duyệt từng ID từ mục lục hoặc liên kết thật. Kiểm mục tiêu, nội dung sâu, thao tác, nhánh sửa lỗi, giới hạn, tiêu chí, đề tự làm, lưu nháp và mở lại đúng ID. Đối chiếu văn bản tiêu biểu với dữ liệu, không chỉ kiểm HTTP 200 hoặc tiêu đề. |
| Điều kiện nộp | Với mỗi ID kiểm backend chấp nhận bộ bằng chứng tối thiểu hợp lệ, từ chối trường bắt buộc còn thiếu và hỗ trợ lưu nháp. Thử nhánh thiếu thiết bị. Tệp im lặng, hỏng, quá giới hạn và hai bản không so được phải có phản hồi đúng ngữ cảnh. |
| Thực hành đầy đủ | Chạy trọn một bài trong từng học phần và toàn bộ sáu bài chuẩn cùng A01.10. Kiểm cả đường cần gợi ý và đường độc lập. Với các ID còn lại ghi đúng mức kiểm, không suy diễn đã làm đủ 350 bài trong DAW. |
| Điểm và lịch ôn | Kiểm ranh giới trước, đúng và sau 48 giờ, 7 ngày, qua ngày UTC+7, sửa ghi chú, nhiều lượt, đổi tên tệp, cùng nội dung và chọn sai project. Đề tiếp theo không làm mất dấu lượt đã hỗ trợ. |
| Hồi quy | Giữ WAV và WAVEX hợp lệ, biên thời lượng, sai số onset, giải thích đúng ô đã chọn, A/B/C, mất kết nối, yêu cầu trễ, gợi ý ba mức, nghe mù, xung đột hai tab và quay về lịch sử. |
| Offline | Thử chặn kết nối ra ngoài, chặn khởi tạo/gọi model kể cả localhost, không cache model hoặc dịch vụ từ trước, không tải tài nguyên ngoài. Kiểm trang chủ, mục lục, chi tiết, đo, nộp, portfolio, lịch ôn, sao lưu và khôi phục. Ghi rõ đã mô phỏng hay đã thử Windows sạch. |
| Phiên bản cũ | Mở bản sao sổ cũ, xem lại bản nộp, tiếp tục bản nháp, chạy nâng cấp hai lần, khôi phục, đối chiếu ID, số lượng, phiên bản, quyền riêng tư và phạm vi xác nhận. |
| Trải nghiệm | Kiểm bàn phím, điều khiển nghe, zoom, chuỗi tiếng Việt dài, focus khi lỗi, nút dừng, phần tử cắt, chồng, không bấm được. Ghi ảnh hoặc log thử không chứa dữ liệu thật theo quy ước repo. |
| Vận hành thực tế | Xác minh thao tác FL Studio bằng bản cài hợp lệ khi có điều kiện. Nếu chưa chạy được, cung cấp checklist thao tác, đầu vào, kết quả mong đợi, cách khôi phục và chỗ ghi bằng chứng. Không lấy Playwright làm bằng chứng người thật đã thực hành trong DAW. |

Nếu môi trường thiếu Windows, Edge, FL Studio hoặc thiết bị, vẫn làm đầy đủ phần có thể làm. Ghi đúng điều kiện đang thiếu và trạng thái chưa xác minh. Không gọi một lượt test giả lập là kiểm chứng trên máy thật.

## 10. Kiểm chứng khả năng tự học

Cập nhật phiếu thử nghiệm tự nguyện cho ba nhóm gồm người chưa dùng DAW, người viết được loop nhưng khó hoàn thành bài và người đã có sản phẩm. Chuẩn bị đề tương đương trước học, sau học, sau 48 giờ và sau một tuần. Để trống kết quả khi chưa có người tham gia. Không tự liên hệ người ngoài hoặc thu thập dữ liệu học viên.

- **Nhóm mới.** Quan sát người học có tự tìm đúng công cụ, hiểu từ ngữ, tự khôi phục khi im tiếng, nghe đúng bản vừa xuất và làm lại với một tệp khác không. Ghi bước đầu tiên cần trợ giúp.
- **Nhóm làm loop.** Kiểm khả năng chuyển loop thành bản có điểm vào, phát triển và kết thúc. Yêu cầu giải thích hai quyết định và một chỗ đã chủ động bỏ bớt lớp.
- **Nhóm có kinh nghiệm.** Cho brief có đánh đổi và thay đổi giữa chừng, kiểm lựa chọn giải pháp, tác dụng phụ, phản hồi và khả năng giao đúng phiên bản.
- Đo số người bắt đầu và hoàn thành, thời gian tự làm, gợi ý cao nhất, số lần cần can thiệp, lỗi tự phát hiện, bằng chứng sửa, khả năng vận dụng trên đề mới. Báo cỡ mẫu và trường hợp bỏ dở. Nếu có người duyệt, tách nhận xét độc lập khỏi tự đánh giá. Không lấy điểm app làm bằng chứng duy nhất.

## 11. Định nghĩa hoàn thành và báo cáo bàn giao

Một ID chỉ được tính là **đã nâng cấp nội dung 9.1** khi giữ đúng ý nghĩa cũ hoặc có ánh xạ giải thích, dạy được nguyên nhân và ngoại lệ, có thao tác/quan sát cụ thể, chẩn đoán, tiêu chí riêng, bài tự làm, bằng chứng, hai đề ôn và đã rà nội dung. Một ID chỉ được tính **đã tích hợp** khi người học mở được các phần này qua ứng dụng offline, lưu và mở lại được. Các cột kiểm luồng, thử FL Studio, giáo viên duyệt và học viên thử là bằng chứng độc lập.

Khi bàn giao, hãy báo cáo đủ sáu mục dưới đây.

1. HEAD hoặc trạng thái code đã kiểm, thay đổi chính, cách chạy và đường mở từng bài chuẩn.
2. Bảng sáu cấp với số đích, đã đào sâu, tích hợp, kiểm luồng, thử DAW, người duyệt, học viên thử và số còn thiếu. Tổng hợp theo ID, không cộng các cột với nhau.
3. Một ví dụ trước/sau cho mỗi cấp. Chỉ ra kiến thức mới, quyết định học viên phải đưa ra, sai lầm có thể tự sửa và sản phẩm kiểm tra được.
4. Phân bố năm dạng bài từ dữ liệu thật. Nêu ID nào chuyển sang tự sáng tạo và lý do thay đổi hợp lý. Nêu các bài còn phụ thuộc thiết bị hoặc học liệu chưa có.
5. Lệnh đã chạy, số ca đạt/trượt/bỏ qua, môi trường, trạng thái nguồn khi chạy, kết quả kiểm offline và phục hồi. Liệt kê phần chưa xác minh, không gộp số từ nhiều lượt trùng.
6. Nếu còn dở, ghi đường dẫn bảng tiến độ, ID tiếp theo và công việc cụ thể. Nếu đã đủ 350 bài, báo đúng tầng bằng chứng đạt được. Không tuyên bố học viên đạt trình độ chuyên nghiệp khi chưa có kết quả thật.

**Bắt đầu triển khai ngay.** Trước hết kiểm HEAD, catalog và sổ cũ, sau đó hoàn thành luồng Z01.08 để kiểm thiết kế với người mới. Tiếp tục các bài chuẩn, rồi đi hết từng học phần. Câu hỏi bắt buộc khi tự rà mỗi bài là “Sau khi đóng hướng dẫn, học viên có thể tự nghe ra vấn đề, chọn cách xử lý và thử lại trên nhạc của mình không?” Nếu chưa, sửa chính bài đó trước khi đánh dấu hoàn tất.
