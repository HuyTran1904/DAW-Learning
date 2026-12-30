# Giao việc cho Codex | DAW Learning từ 15.0.1 đến bản thử đào tạo qua dự án

Hãy trực tiếp sửa ứng dụng trong repository, chạy kiểm thử, kiểm tra giao diện và bàn giao phần mềm chạy được. Hãy làm việc như một kỹ sư full-stack có kinh nghiệm về ứng dụng âm thanh và thiết kế bài thực hành cho người tự học. Viết giao diện và báo cáo bằng tiếng Việt tự nhiên.

## Mục tiêu sản phẩm

Giúp người chưa từng làm nhạc tạo ra đoạn nhạc đầu tiên, giúp người thường bỏ dở ở vòng lặp hoàn thành demo, và giúp người đã có sản phẩm luyện nhận một yêu cầu từ ca sĩ, báo giá, sửa theo phản hồi và bàn giao. Thước đo chính là sản phẩm học viên tự làm và khả năng lặp lại trên đề mới.

Hãy thực hiện cả bốn phần A đến D trong lần giao việc này. A và B là đợt sửa 15.1. C và D là bản thử học qua dự án cho 16.0. Các số phiên bản dùng để phân nhóm công việc, chưa yêu cầu đổi số phiên bản phát hành. Kết thúc mỗi phần bằng kiểm thử rồi tiếp tục phần kế tiếp. Chỉ coi một phần đã xong khi có thay đổi chạy được và có bằng chứng kiểm tra. Nếu cần chia phiên làm việc, ghi rõ trạng thái từng phần, lệnh đã chạy và bước tiếp theo trong TASKS.md để tiếp tục từ đúng điểm.

## 1. Bắt đầu đúng mã nguồn

- Repository https://github.com/HuyTran1904/DAW-Learning
- Nhánh gốc fix/daw-learning-15-0-1-coach-pc
- Mốc được đánh giá là 17b1c77fc4d7bc050d32aefefcca3498bc241130. Dùng HEAD mới nhất của đúng nhánh khi bắt đầu. Nếu nhánh đã tiến lên, kiểm tra lại các nhận định bên dưới. Giữ nguyên các sửa đổi mới đúng mục tiêu.
- Kiểm tra git status, nhánh, HEAD, thay đổi chưa commit và hướng dẫn AGENTS.md ở gốc cùng các thư mục liên quan. Nếu cần, tạo nhánh làm việc riêng từ đúng nhánh gốc. Khi môi trường đã cấp nhánh riêng đúng nguồn thì tiếp tục trên đó. Bảo toàn công việc sẵn có, không reset, ghi đè hoặc xóa dữ liệu người dùng. Nếu không có đúng mã nguồn, chỉ rõ phần thiếu, đừng dựng một ứng dụng thay thế.
- Đọc README.md, TASKS.md, frontend/package.json, cấu hình kiểm thử, docs/v15.0.1/REVIEW.md, docs/v15.0.1/GEMINI-LIVE-PC.md, docs/zero/9.1/STATUS.md và docs/zero/TRIAL.md. Ghi lại các lệnh kiểm thử thực tế và lỗi có sẵn trước khi sửa.
- Đọc code để xác nhận hành vi, sau đó đưa ra kế hoạch ngắn và bắt tay triển khai ngay. Tự quyết định chi tiết kỹ thuật phù hợp với kiến trúc hiện tại.

### Bản đồ mã nguồn để kiểm tra

| Phần | Tệp ưu tiên |
|---|---|
| Trang Hôm nay và Học tập | frontend/src/App.tsx, StudyHome.tsx, Journey.tsx, plan.ts, StudyCatalog.tsx |
| Bài nhạc đầu tiên và sổ tự học | frontend/src/FirstSong.tsx, songCourse.ts, SelfStudy.tsx, DeepStudy.tsx, studyMemory.ts, studyReview.ts |
| Dự án, minh chứng và giao tệp | frontend/src/Projects.tsx, StudyPortfolio.tsx, ManifestCheck.tsx, Workshop151.tsx |
| Dữ liệu và API | api/main.py, api/selfstudy.py, api/song38.py, api/depth91.py, api/projects.py, api/contracts.py |
| Giáo trình | coach/selfstudy.tsv, coach/selfmodules.tsv, coach/selflinks.tsv, coach/depth91/, coach/curriculum.py |
| Kiểm thử | frontend/src/plan.test.ts, StudyHome.test.ts, app.test.tsx, StudyPortfolio.test.ts, frontend/e2e/, tests/ |

Các tên tệp rút gọn trong cùng một hàng nằm trong thư mục nêu ở đầu hàng. Tìm đường dẫn mới nếu dự án đã đổi cấu trúc.

## 2. Ràng buộc xuyên suốt

1. Giữ React, TypeScript, FastAPI, SQLite, chế độ học ngoại tuyến, FL Studio trên Windows và ngôn ngữ thiết kế hiện có. Dùng lại thành phần, trình phát và phép đo sẵn có. Giữ DSP độc lập với giao diện. Mỗi nhận xét kỹ thuật phải có căn cứ cụ thể, giới hạn và cách nghe hoặc đo lại. Tôn trọng lựa chọn nghệ thuật của học viên.
2. Bảo toàn 350 ID bài, 35 học phần, 6 cấp, 65 kỹ năng, liên kết cũ, lịch ôn 48 giờ và 7 ngày, quy tắc xác nhận kỹ năng, bản nháp, lịch sử phiên bản và quy trình sao lưu, khôi phục. Tránh nhân bản giáo trình chỉ để tạo lộ trình.
3. Chỉ dùng thư viện kiểm thử tạm. Nếu cần mở rộng SQLite, dùng thay đổi bổ sung, có thể chạy lại an toàn, có kiểm thử đọc dữ liệu cũ và hướng dẫn khôi phục. Giữ nguyên tệp âm thanh, project FL và thư viện thật.
4. Giữ WAV, MIDI và dữ liệu riêng tư trên máy. Không tự gửi file, mở lại chiến dịch Gemini, dùng API trả phí, bật cờ thử nghiệm, thay hạn mức hoặc thêm dịch vụ theo dõi. Luồng chính phải hoạt động khi AI tắt. Dùng dữ liệu kiểm thử tự tạo có tính xác định.
5. Giữ riêng các mức đã thực hành, đã nộp, đã tự kiểm, có đánh giá từ người khác và đã được khách chấp nhận. Không tự xác nhận thành thạo từ một lần nộp, một phép đo, số phút học hoặc điểm AI. Không biến đánh giá tự khai thành xác nhận độc lập.
6. Phạm vi là bản thử chạy trên PC và dùng qua trình duyệt. Chưa triển khai SaaS, mở cổng ra Internet, thu tiền, đăng nội dung công khai, push, merge, tag hay phát hành. Không viết lại toàn bộ app hoặc thay mô hình AI.

## A. Sửa việc chọn bài và tiến độ

### A1. Một việc chính trong ngày

Kiểm tra hai luồng studyPlan và nextAction. Tại mốc đánh giá, App.tsx tính tiến độ ngày từ một lượt clap và ba lượt EQ, còn StudyHome chọn bài từ sổ tự học. Hãy tổ chức lại để Hôm nay và Học tập dùng chung quyết định cho cùng hồ sơ, dự án và thời điểm.

- Màn hình đầu có đúng một nút hành động chính. Hiện đích của buổi, sản phẩm đang làm, việc cụ thể tiếp theo, thời lượng ước tính và lý do chọn. Giữ lối mở thư viện, ôn tập, Coach và phòng luyện ở mức bổ trợ.
- Khi có dự án đã chọn và bản nháp dở, ưu tiên quay lại đúng dự án, bài và bước đó. Khi đổi mục tiêu một cách chủ động, cho người học chọn mở lộ trình mới hoặc tiếp tục bản nháp. Nếu đồng thời có bài ôn đến hạn, hiển thị nhắc ôn và nút chuyển rõ ràng. Khi không có bản nháp ưu tiên, chọn bài ôn đến hạn, sau đó đến tiêu chí còn yếu hoặc bước kế tiếp phù hợp với sản phẩm. Không làm mất lịch ôn, dữ liệu cũ hoặc thay dự án ngầm.
- Nếu người dùng chủ động chọn buổi luyện tai riêng, tôn trọng lựa chọn đó. Luôn có cách quay lại dự án.
- Tách “Khởi động tai và nhịp”, “Bài đã tự kiểm” và “Sản phẩm đang làm”. Chỉ gắn 4/4 với bài khởi động. Nếu chưa có sản phẩm thì nêu rõ cần làm gì để bắt đầu.
- Hiển thị rõ phạm vi của số đếm theo sổ, dự án hay hồ sơ. Khi đang tải hoặc đọc sổ lỗi, có trạng thái đợi, thử lại và đường lui. Không nhầm lỗi đọc với hồ sơ mới.
- Ưu tiên một hàm quyết định thuần, có kiểu dữ liệu và lý do trả về, tách khỏi React. Các trang dùng chung kết quả. Cho phép truyền thời gian vào kiểm thử.

### A2. Định tuyến bằng điều người học thực sự có

Tận dụng các câu hỏi và phần chẩn đoán hiện có. Cho phép bỏ qua và đổi lựa chọn. Không bắt học viên trả lời một bảng dài trước khi được nghe thử.

| Tình trạng | Điểm bắt đầu đề xuất |
|---|---|
| Chưa có FL Studio | Bài thử trong trình duyệt ở phần B |
| Đã có FL Studio nhưng chưa biết dùng | Z01.01 |
| Bấm phát mà không nghe tiếng | Z01.08 |
| Có vòng lặp, chưa biết phát triển | P06.01 |
| Đã có bố cục, còn dang dở | I08.01 |
| Giọng bị chìm trong bản phối | I05.07, hoặc I04.09 nếu cần phân biệt lỗi thu và lỗi phối |
| Muốn kiểm sự phối hợp kick và bass | P02.06 |
| Muốn đổi hòa âm dưới cùng một bè chính | A01.10, cho xem các bài nền liên quan |
| Đã có bản hoàn chỉnh và muốn tập nhận việc | R01.10 và dự án ở phần C |

Người chỉ chọn “Hoàn thiện demo” được hỏi thêm đang có vòng lặp, bố cục hay bản thu. Không mặc định họ cần tái hòa âm. Áp dụng nhất quán ở StudyHome, StudyCatalog và các lối vào liên quan. Nếu người học đổi mục tiêu, giữ quyền tiếp tục bản đang làm. Phân biệt gợi ý với khóa bắt buộc.

### A3. Sửa ba điểm gây hiểu nhầm

- Trong FirstSong.tsx, đối chiếu điều kiện done, bộ đếm 10 chặng, màu từng chặng và nút đi tiếp. Dùng một quy tắc dùng chung. Chín chặng đã tự kiểm và một chặng mới nộp phải hiện “9 đã tự kiểm, 1 chờ tự kiểm”. Bước đã bỏ qua có lý do được thống kê riêng. Bước cần kiểm lại không tính đã xong. Duy trì khả năng kết thúc hành trình có bước được phép bỏ qua theo quy tắc hiện có.
- Trong mục lục, khi thể loại chỉ thay lời đề của P01.01, A08.02 và A08.10, đặt tên cho đúng tính năng. Cho phép quay lại toàn bộ danh mục và tiếp tục bài cùng dự án. Giữ luồng theo phong cách của FirstSong.
- Tách thời gian đọc, tập và tự làm. Bộ lọc “Thời gian tối đa” phải cho biết tính phần nào. Với quỹ 15 phút, gợi ý một bước vừa sức, không mô tả một đồ án nhiều buổi như bài 15 phút.

## B. Tạo sản phẩm đầu và hoàn thiện demo

### B1. Người mới chưa cài FL Studio

Tạo lối “Thử làm nhạc ngay” trên giao diện đang chạy trong trình duyệt. Dùng lại trình phát và bộ tạo nhịp có sẵn nếu phù hợp. Người mới có thể nghe một đoạn bốn ô, thay đổi ít nhất một tiếng ở ô cuối, so trước và sau rồi thử làm lại khi ẩn gợi ý. Âm thanh chỉ phát sau tương tác, có nút dừng rõ, dừng khi rời màn hình và xử lý trường hợp không có đầu ra. Dùng âm thanh tổng hợp gốc hoặc tài nguyên hợp lệ có sẵn.

Cho lưu ý tưởng vào dự án cục bộ và mở lại sau tải trang. Nếu chỉ thử nhanh, chưa buộc tạo tài khoản. Sau khi thử, cho chọn bước tiếp tục trong trình duyệt hoặc cách dựng lại trong FL Studio. Học thử trong trình duyệt không tự xác nhận kỹ năng FL Studio.

### B2. Người có vòng lặp

Cho học viên tạo một dự án “Demo 60-90 giây” hoặc chọn dự án hiện có. Dùng lại các bài P06.01, P06.04, P06.08, P07.07, P07.08 để dẫn qua phát triển ý, tạo tương phản, kết bài, xin góp ý và sửa. Các bài vẫn mở được độc lập. Mỗi bước cho biết làm gì trong DAW, nghe ở đâu, cần lưu gì và làm sao tự kiểm. Chọn một vướng mắc rồi mở đúng bài, sau đó quay lại đúng dự án.

Lưu phiên bản đầu, mốc nghe, giả thuyết, một thay đổi, phản hồi và lựa chọn cuối. Cho phép giữ A nếu có lý do. Tôn trọng việc WAV phải chọn lại sau khi tải trang. Không nhận đã nghe tệp khi chỉ còn metadata. Nếu mục tiêu không yêu cầu độ dài giống nhau, đừng áp quy tắc A/B cùng vùng cho cả bài sửa cấu trúc. Giữ quy tắc cũ cho bài đo có yêu cầu cùng vùng.

## C. Một dự án mô phỏng nhận việc và bàn giao

Tạo một dự án mẫu truy cập được từ Hôm nay và Portfolio, sử dụng sổ và cơ chế lưu phiên bản hiện có. Không thêm một danh mục độc lập bị tách khỏi quá trình học.

**Đề cho học viên**

> Một ca sĩ có đoạn hát mộc muốn nghe thử bản phối Pop/R&B dài 60-90 giây. Điệp khúc cần mở hơn nhưng vẫn nghe rõ lời cuối câu. Ca sĩ cần thêm bản không giọng để tập. Hai bên dự kiến một vòng sửa.

Cho dùng giọng tự thu, nguồn hợp lệ của người học hoặc bè chính thay thế. Nếu thiếu vocal thật, ghi rõ phần chưa thể đánh giá. Không tạo khách hàng, nhận xét hay số tiền thật giả định.

### Quy trình bắt buộc trong giao diện

1. **Nhận yêu cầu.** Ghi mục đích sử dụng, câu hỏi làm rõ, nguồn tư liệu, đầu ra, thời hạn, số lần sửa và điều cần khách xác nhận. Liên kết R01.10.
2. **Đề xuất và báo giá.** Tạo phiếu gồm dịch vụ, phần đã gồm, ngoài phạm vi, số tiền và đơn vị tiền do học viên nhập, mốc duyệt, lịch giao, cách xử lý sửa thêm. Có bản xem trước để tự luyện. Không tự gửi hoặc thu tiền.
3. **Chọn hướng.** So hai phiên bản A/B ở cùng vùng hát và mức nghe tương đương khi có thể. Lưu ưu điểm, đánh đổi và mốc cụ thể. Liên kết A05.10.
4. **Nhận phản hồi.** Sau khi lưu bản đầu mới mở yêu cầu mô phỏng “Giữ tempo, làm giọng gần hơn. Nếu hạ tông thì lịch giao thay đổi thế nào?”. Học viên chọn phần có thể làm, phần phải hỏi lại, ước tính công việc phát sinh và lưu quyết định. Liên kết R03.07 và R03.10.
5. **Sửa và bàn giao.** Lưu bản C, kiểm lại mốc đã sửa và một mốc khác. Lập bảng kê bản có giọng, bản không giọng, stems nếu đã hẹn, nguồn, credit và kết quả mở thử. Thiếu mục đã hẹn thì hiện “Còn thiếu” và chỉ cách xử lý. Cho lưu nháp. Liên kết R04.10.
6. **Portfolio.** Tạo bản tóm tắt có thể xem lại và xuất cục bộ bằng định dạng sẵn có hoặc Markdown. Gồm đề bài, vai trò, hai mốc nghe, quyết định trước và sau, phản hồi, trạng thái bàn giao và phần chưa kiểm. Liên kết R05.08. Không xuất đường dẫn tuyệt đối, dữ liệu nhạy cảm hoặc âm thanh gốc mặc định.

### Bằng chứng và đánh giá

- Tách trạng thái học, bằng chứng kỹ thuật, nguồn phản hồi, quyết định nghiệm thu và tình trạng thanh toán. Dự án mô phỏng luôn có nhãn rõ và không tăng số việc trả phí.
- Gắn nhận xét với đúng dự án và phiên bản. Tạo C không chuyển lời duyệt của B sang C. Đổi tên một tệp không tạo thêm một tác phẩm. Giữ cơ chế kiểm trùng và giới hạn đo đang có.
- Cho phép xuất phiếu nghe trống để hai người đánh giá riêng. Phiếu có năm tiêu chí gồm đúng yêu cầu, bố cục, độ rõ lời, tác dụng của bản sửa và khả năng mở gói giao. Mỗi mục có 0, 1, 2 hoặc chưa đủ dữ liệu, kèm mốc và ghi chú. Có lựa chọn không phân biệt được A/B.
- Nếu ứng dụng chưa xác thực danh tính người duyệt, chỉ ghi “Phản hồi bên ngoài do học viên nhập” hoặc “Đã nhập phiếu, chưa xác minh”. Không tự cấp dấu duyệt khi nhận một tệp.
- Cho phép ghi nhận thủ công các mốc gửi đề xuất, được chấp nhận, giao bài, nhận tiền, khách quay lại. Tách mô phỏng, hợp tác miễn phí và công việc trả phí. Trình bày rõ dữ liệu tự khai, không bắt buộc lưu tên khách hoặc số tiền thực.
- Với người đã có dự án cũ, cho chọn liên kết rõ ràng trước khi gắn dữ liệu. Tránh ghép hai hồ sơ chỉ vì trùng tên dự án. Không tạo nguồn tiến độ thứ hai mâu thuẫn với sổ hiện có.

## D. Kiểm thử, thử nghiệm thực tế và bàn giao

Dùng các framework sẵn có. Khi thay đổi hành vi, viết ca tái hiện lỗi hoặc kiểm tra yêu cầu trước rồi sửa. Kiểm tra ít nhất các tình huống sau và ghi rõ ca nào được tự động hóa.

| ID | Ca cần kiểm | Kết quả mong đợi |
|---|---|---|
| T01 | Hồ sơ mới, chưa cài DAW, AI tắt | Nghe, sửa ô cuối, so A/B, lưu và mở lại đúng biến thể |
| T02 | Học viên có loop chọn hoàn thiện demo | Hôm nay và Học tập cùng chọn hướng phát triển loop, không nhảy A01.10 |
| T03 | Có nháp dở, bài ôn đến hạn và clap mới | Tiếp tục đúng bản nháp, vẫn thấy lịch ôn và khởi động |
| T04 | Hoàn thành clap và ba lượt EQ | Chỉ phần khởi động đạt 4/4, dự án chưa hoàn thành giữ nguyên |
| T05 | 9 chặng checked, 1 submitted, sau đó đổi mục tiêu | Không báo 10/10 tự kiểm, bước cũ cần xem lại được chỉ rõ |
| T06 | Bỏ qua có lý do, không có lý do và bước stale | Bộ đếm, nhãn, điều kiện đi tiếp và kiểm tra phía API nhất quán |
| T07 | Học viên chủ động chọn tái hòa âm hoặc muốn tự tìm bài | Mở được A01.10 hoặc bất kỳ bài hợp lệ nào, xem được kiến thức nền |
| T08 | Quỹ 15 phút, lọc phong cách rồi bỏ lọc | Nhãn và thời lượng đúng, trở lại danh mục đầy đủ khi xóa các bộ lọc |
| T09 | Đề chính rồi thử lại sau 48 giờ và 7 ngày | Đồng hồ giả kiểm mốc trước, đúng và sau hạn. Lưu lại ghi chú cũ không tạo lượt độc lập |
| T10 | Dự án ca sĩ từ nhận việc tới bản C, tải lại giữa các bước | Phiên bản, phản hồi, mốc nghe và trạng thái được khôi phục chính xác |
| T11 | Đổi tên một tệp, thiếu bản không giọng hoặc chưa có người nghe thật | Không đếm trùng, không xác nhận đủ gói hay có người duyệt sai thực tế |
| T12 | Hai hồ sơ trùng tên dự án, hai tab cùng lưu | Không trộn dữ liệu, phát hiện xung đột và giữ bản người học chưa lưu |
| T13 | Xuất portfolio, phiếu nghe và hoàn thành mô phỏng | Không lộ đường dẫn riêng, không tự sinh thu nhập hoặc chứng nhận |
| T14 | Đọc sổ cũ, sao lưu, khôi phục vào thư viện tạm | Giữ lịch sử, bản nháp, dữ liệu cũ, liên kết bài và hành vi chống ghi đè |
| T15 | Mất kết nối API, máy không có thiết bị nghe, điều hướng bằng bàn phím | Có hướng xử lý, không ghi thành công giả, không kẹt focus hoặc còn phát âm sau khi rời trang |

### Cách chạy

- Dùng đúng trình quản lý gói, bản Python, Node và lệnh khai báo trong repo. Dự án tham chiếu Windows, Python 3.11 và Node 22. Kiểm tra môi trường trước khi chọn lệnh. Không cập nhật hàng loạt thư viện.
- Chạy pytest cho vùng thay đổi, lint, TypeScript, Vitest, build và Playwright cho các hành trình liên quan. Chạy bộ hồi quy rộng nhất khả thi, kiểm tra đồng bộ hợp đồng API nếu có sửa schema. Không hạ tiêu chuẩn kiểm thử hoặc xóa ca cũ để đạt xanh.
- Kiểm tra giao diện trên PC ở kích thước 1366×768 và 1920×1080, kiểm tra zoom 125% nếu công cụ hỗ trợ. Xem trạng thái rỗng, lỗi, đang tải và có dữ liệu thật trong thư viện thử. Kiểm tra tiếng Việt, tab, focus, tương phản, không cắt nút hoặc che ô nhập. Dùng ảnh chụp của ứng dụng chạy thật khi có thể.
- Nếu máy thực thi không có Edge, Windows hoặc FL Studio, thực hiện các ca khả thi tại môi trường hiện có, ghi đúng trình duyệt, hệ điều hành và phạm vi. Các bước chưa chạy ghi NOT RUN kèm lý do và lệnh tái hiện. Không dùng kết quả cũ, mock hay ảnh chụp để tuyên bố học viên đã thành thạo.

### Tài liệu thử nghiệm

Tận dụng docs/zero/TRIAL.md. Viết phiếu trắng bằng tiếng Việt cho ba nhóm, mỗi nhóm năm người dự kiến. Kiểm tra đầu vào, ngay sau buổi, sau 48 giờ và sau 7 ngày bằng chất liệu mới. Ghi sản phẩm mở lại được, số lần cần trợ giúp, mốc nghe, quyết định sửa và phần chưa kiểm. Đề xuất theo dõi tự nguyện sau 30 và 90 ngày về đề xuất đã gửi, khách chấp nhận, việc trả phí và khách quay lại. Không tạo dữ liệu người học hoặc liên hệ người ngoài.

### Điều kiện kết thúc

Cập nhật TASKS.md sau từng phần theo AGENTS.md và cập nhật hướng dẫn chạy, kiểm thử, sao lưu, phục hồi. Kiểm tra git diff và loại bỏ tệp tạm do mình tạo. Chỉ đánh dấu tính năng hoàn thành khi giao diện kết nối dữ liệu thật trong thư viện thử, có trạng thái lỗi, lưu lại được và có kiểm tra phù hợp.

Báo cáo cuối bằng tiếng Việt gồm các thay đổi đã chạy được, danh sách tệp quan trọng, nhánh và commit gốc, lệnh chạy ứng dụng trên Windows, hướng dẫn thử ba hành trình từ giao diện, kết quả kiểm thử theo từng nhóm, lỗi còn lại và những việc cần người thật xác nhận. Nếu có phần bị chặn, nêu rõ phần đã hoàn thành và phần còn thiếu. Tiếp tục các việc độc lập có thể làm được trước khi bàn giao.

Bắt đầu kiểm tra repository và triển khai ngay.
