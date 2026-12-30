# Nâng cấp DAW-Learning trên PC | v16.1 và v17

Hãy trực tiếp sửa mã nguồn, viết và chạy kiểm thử, mở ứng dụng kiểm tra các luồng chính rồi bàn giao kết quả bằng tiếng Việt. Làm việc với vai trò kỹ sư full-stack hiểu âm thanh số và cách dạy sản xuất âm nhạc. Sau khi kiểm tra repo, trình bày tối đa 6 bước rồi bắt tay triển khai cả hai chặng trong cùng nhiệm vụ. Các số phiên bản là tên chặng, chưa yêu cầu đổi phiên bản phát hành.

## Kết quả học viên cần đạt

Một người mới có thể nghe hai phương án, chỉ ra sự khác biệt tại một mốc cụ thể và thử lại khi ẩn gợi ý. Một người đã biết FL Studio có thể mang bản phối của mình vào, nhận yêu cầu sửa, nghe đối chiếu trước và sau, phát hiện tác dụng phụ và trình bày quyết định cho khách hàng. Cả hai đều có thể đóng ứng dụng, mở lại đúng dự án và biết việc tiếp theo.

**Bài nghiệm thu chính** — Ca sĩ muốn điệp khúc mở hơn nhưng vẫn nghe rõ chữ cuối câu. Học viên so A/B, chọn hướng, nhận phản hồi mô phỏng, làm bản C, so C với bản đã chọn ở hai đoạn, kiểm gói giao và xuất một trang giới thiệu dự án. Nếu đổi tệp C, ứng dụng phải nói rõ kết luận nào cần kiểm lại. Một học viên quyết định bỏ C vì mất chiều sâu vẫn có thể hoàn thành bài thực hành nếu ghi được căn cứ nghe lại. Tách việc hoàn thành bài tập khỏi trạng thái sẵn sàng bàn giao.

## 0. Kiểm tra nguồn và bảo toàn hệ thống

- Repo https://github.com/HuyTran1904/DAW-Learning, nhánh nguồn `feature/project-learning-pc`. Mốc đã review là `8b3d899d8177d6422faf0c90064feb0657d9fb7e`. Làm trên HEAD hiện có của nhánh này hoặc nhánh công việc kế thừa đúng mã. Nếu HEAD mới hơn, rà lại nhận định và giữ các phần đã sửa đúng. Không quay về commit cũ. Nếu thiếu mã nguồn phù hợp, báo chính xác phần thiếu.
- Kiểm tra git status, HEAD, hướng dẫn AGENTS.md áp dụng, README, TASKS.md, docs/PROJECT-LEARNING-PC.md, docs/PROJECT-TRIAL-PC.md, script và cấu hình test. Ghi nhận lỗi có sẵn. Bảo toàn thay đổi của người dùng. Không reset, xóa dữ liệu, push, merge, tag hay phát hành.
- Đọc luồng thực tế trong frontend/src/Project16.tsx, Brief16.tsx, WorkParts.tsx, singer16.ts, work16.ts, StudyHome.tsx, studyDecision.ts, các màn hình demo, thử nhạc và portfolio. Đối chiếu api/projects16.py, api/selfstudy.py, schema, sao lưu/khôi phục, frontend/e2e/project16.spec.ts và test liên quan. Tìm phần tương đương nếu file đã đổi tên.
- Giữ React, TypeScript, FastAPI, SQLite, Windows PC, tiếng Việt và chế độ ngoại tuyến khi AI tắt. Tái sử dụng trình phát, phép đo và thành phần sẵn có. Giữ 350 ID bài, 35 học phần, 6 cấp, 65 kỹ năng của mốc gốc cùng nội dung mới hợp lệ, liên kết cũ, lịch ôn 48 giờ và 7 ngày, lịch sử và hồ sơ riêng.
- Chỉ dùng thư viện tạm cho test. Giữ WAV, MIDI và dữ liệu cá nhân trên máy. Chỉ phân tích cục bộ bằng trình duyệt hoặc API local hiện có. Không tự gửi âm thanh, ghi vào project FL, thêm telemetry, gọi AI trả phí, triển khai SaaS hay mở trang công khai. Không tự nhận đã nghe nếu chỉ chạy test tự động.

## A. v16.1 — Giữ đúng minh chứng theo từng phiên bản

### A1. Phân biệt điều đã làm và điều đã kiểm

Kiểm tra hasTake, has_take, validate_snapshot, missingDelivery và outline. Giữ luồng ghi chép khi học viên thực hành hoàn toàn trong DAW. Cho phép lưu nháp ở mọi bước và nhận phản hồi mô phỏng theo điều kiện hiện có. Hiển thị căn cứ ngay cạnh kết quả và một hành động tiếp theo, ví dụ “Đã ghi so sánh trong DAW · Chọn WAV A và B để đối chiếu trên máy”.

Tách các trạng thái độc lập như tự khai, đã đo tệp ở phiên bản nào, có thể phát trong phiên hiện tại, đã ghi nhận xét sau khi nghe, phiếu người nghe do học viên nhập và bàn giao tự kiểm. Tính lại từ dữ liệu nguồn. Không suy ra đã nghe, đã được duyệt, đã làm chủ kỹ năng hay đã nhận tiền từ một ô chọn, một tệp hoặc một phép đo. Sau tải lại, giữ số đo và yêu cầu chọn lại tệp để phát nếu cần.

### A2. Gắn kết luận với đúng âm thanh

- Xác định từng so sánh theo sổ, phiên bản tham chiếu, vai trò A/B/C, mã nội dung từng tệp, vùng nghe và phương án được chọn. Dùng lại digest hiện có. Phân biệt lần lưu biểu mẫu với lần thay âm thanh. Ghi lại bản A/B cụ thể mà C dựa vào. Rà soát việc lấy bản đầu tiên thỏa hasTake khi có nhiều vòng sửa.
- Khi thay A/B, đánh dấu so sánh và kết luận phụ thuộc cần nghe lại. Khi thay riêng C, giữ kết quả A/B còn đúng, đánh dấu kết luận về C cùng kiểm tra giao liên quan cần xem lại. Giữ văn bản cũ để tham khảo. Nêu lý do và có nút đi thẳng tới đoạn cần kiểm. Chỉ bỏ cảnh báo sau khi người học thực hiện bước kiểm lại phù hợp. Sửa lỗi chính tả hoặc chọn lại cùng nội dung không làm mất kết quả.
- Giữ phiếu nghe cũ ở đúng revision đã nghe, kể cả khi có bản mới. Muốn đánh giá bản mới phải tạo phiếu mới. Cấm chuyển điểm cũ sang bản mới. Với dữ liệu cũ thiếu liên kết, hiển thị “Chưa xác định bản đã nghe”. Không tự ghép vào WAV mới nhất.
- Dùng quy tắc nhất quán ở giao diện, API, đọc lịch sử, xuất và khôi phục. API kiểm tra tham chiếu cùng sổ và tính hợp lệ của dữ liệu có thể kiểm tra được. Đừng coi số đo client gửi lên là chứng nhận độc lập. Nếu cần đổi schema, dùng mở rộng tương thích, có kiểm thử đọc bản cũ, chạy lại an toàn và hướng dẫn phục hồi.

### A3. Mốc thời gian và gói giao

Dùng chung bộ phân tích m:ss cho các mốc có cấu trúc. Quy về giây trước khi so sánh. Yêu cầu hai mốc khác nhau và nằm trong [0, thời lượng) của từng tệp liên quan. Khi chưa có WAV, kiểm tra giới hạn biết được từ đề bài và ghi “Chưa đối chiếu với tệp”. Với đề 60–90 giây, 9:59 luôn ngoài đề. Nếu WAV vượt thời lượng đề, nêu riêng lỗi thời lượng. Không áp giới hạn 90 giây cho mọi bài. Giữ ghi chú tự do và nháp chưa hoàn chỉnh.

Tách đủ bảng kê tự khai khỏi kiểm tra tệp có thể thực hiện. Hiển thị rõ thiếu bản có giọng, bản không giọng, stems đã hẹn, nguồn hoặc ghi công. Nếu có tệp đối chiếu thì phát hiện trùng nội dung dù đổi tên. Thiếu giọng thật thì để độ rõ lời ở mức chưa đủ dữ liệu. Không suy ra bản instrumental đã sạch giọng chỉ vì tên tệp hợp lệ.

### A4. Lưu, thử lại và chuyển bước

Tái hiện riêng trường hợp yêu cầu chưa đến server và trường hợp SQLite đã ghi nhưng phản hồi bị mất. Kiểm tra cả “Lưu phiên bản” lẫn “Lưu và sang bước sau”. Rà soát pending.current, so sánh tham chiếu object, operation, revision và thời điểm cập nhật stage. Nếu đã xử lý đúng, bổ sung test chứng minh.

Mỗi ý định lưu có một mã thao tác và payload ổn định trong lúc chờ xác nhận. Thử lại đúng thao tác phải nhận lại kết quả hợp lệ, không tạo bản trùng, nhảy hai bước hay báo thành công giả. Nếu có sửa mới, giữ riêng thay đổi và đối chiếu trạng thái máy chủ trước khi ghi tiếp. Xung đột thật giữa hai tab vẫn phải bảo vệ nháp. Không bỏ kiểm tra revision. Sau khi xong A, chạy nhóm test liên quan và sửa lỗi hồi quy trước khi tiếp tục.

## B. v17 — Phòng thực hành nghe và sửa bản phối

### B1. Dùng ngay trong dự án

Tích hợp một thành phần nghe chung vào /learn/demo và /learn/brief, truy cập được từ dự án đang làm. /learn/try tiếp tục chạy khi chưa có DAW. Giữ bố cục hiện tại, ưu tiên một nhiệm vụ chính mỗi màn hình. Hiện mục tiêu nghe, nút nghe, nơi ghi quyết định và nút tiếp tục ngay trong luồng. Đưa thông số sâu vào vùng mở rộng. Có liên kết trở lại đúng bước, đúng sổ, không tự mở dự án khác.

1. Cho chọn hai nguồn A/B hoặc bản gốc đã chọn và C. Hiện dạng sóng tính từ dữ liệu thật, con trỏ, thời lượng, vùng lặp, nút phát/dừng, tua, đổi bản, nghe mốc sửa và mốc đối chứng. Có cách nhập mốc bằng bàn phím. Khi chưa có tín hiệu thật, hiển thị trạng thái trống.
2. Khi chuyển nguồn, giữ vị trí tương ứng trong vùng nghe, tránh phát chồng và tiếng bật. Nếu bố cục thay đổi, cho đặt mốc riêng theo cùng câu nhạc. Kiểm tra giới hạn cả hai tệp. Dừng và giải phóng tài nguyên khi rời trang, đổi sổ hoặc thay tệp. Hủy kết quả đọc cũ khi người học đổi lựa chọn nhanh. Không tự phát âm thanh.
3. Có chỉnh mức nghe riêng, hoàn tác và tùy chọn cân mức thử theo RMS trên cùng vùng khi có dữ liệu phù hợp. Chỉ giảm nguồn lớn hơn, xử lý vùng im lặng hoặc quá ngắn, tránh khuếch đại bất ngờ. Nêu rõ đây là ước lượng. Giữ nguyên dữ liệu gốc. Không gọi RMS là LUFS hoặc sample peak là true peak.
4. Thêm “Nghe ẩn tên”. Ẩn tên tệp, số đo và hình ảnh tiết lộ đáp án trong lượt nghe. Giữ thứ tự ổn định cho đến khi trả lời. Cho chọn phương án 1, phương án 2 hoặc “Chưa phân biệt được”, ghi điều nghe thấy, rồi mới hiện bản tương ứng. Đánh giá khả năng mô tả, tách sở thích nghệ thuật khỏi câu hỏi có đáp án khách quan.
5. Tận dụng phép đo hiện có và bổ sung phần còn thiếu để hiển thị thời lượng, sample peak, RMS vùng chọn và tín hiệu im lặng. Nêu đơn vị, phạm vi đo và giới hạn. Mỗi cảnh báo chỉ ra điều quan sát được, cách kiểm trong FL Studio và cách nghe lại. Nếu chỉ có đỉnh cao, đề nghị kiểm tra thay vì khẳng định âm thanh đã méo. Không tự chấm độ hay, rõ lời hoặc mức sẵn sàng bán bằng số đo.
6. Khi tệp lỗi, quá lớn, không hỗ trợ, thiếu thiết bị hoặc trình duyệt chặn phát, giữ nháp và gợi ý cách xử lý. Cho phép tiếp tục ghi chép trong DAW. Tránh khóa giao diện khi giải mã tệp lớn, tái sử dụng dữ liệu đã phân tích trong phiên khi thích hợp.

### B2. Ba bài thực hành có đầu ra cụ thể

Dùng nội dung và liên kết bài hiện có. Mỗi bài có ví dụ ngắn, một biến cần thử, tiêu chí tự kiểm, cách làm lại khi gặp khó và lượt thứ hai đổi tình huống. Người mới có thể xem gợi ý từng bước. Người nâng cao có thể ẩn gợi ý ngay.

| Trình độ | Việc học viên làm | Đầu ra để xem lại |
|---|---|---|
| Chưa cài DAW | Dùng bài nhịp sẵn có, đổi một vị trí clap, nghe ẩn tên rồi tự tạo biến thể khác | Biến thể đã lưu, vị trí thay đổi và câu trả lời điều gì nghe khác |
| Có loop | Dựng demo 60–90 giây trong DAW. Thử bỏ một lớp đệm trước điệp khúc. Xuất A/B và so cùng câu ở mức nghe tương đương | Hai phương án, mốc chuyển đoạn, quyết định và tác dụng phụ. Nếu chỉ ghi sổ thì ghi đúng mức tự khai |
| Đã biết phối | Thực hiện đề ca sĩ, xác định phạm vi và một vòng sửa. Thử thay đuôi reverb hoặc khoảng trống của nhạc cụ, nghe lại chữ cuối và một câu đối chứng | Bản đối chiếu với C, kết luận giữ hoặc bỏ, gói giao tự kiểm và bản giới thiệu dự án |

Sau mỗi bài cho một hành động cụ thể theo phần còn thiếu. Ví dụ “Mở lại 0:42 và nghe xem câu sau có bị khô hơn không”. Chỉ dùng mốc thực sự tồn tại. Tích hợp đề thử lại vào lịch ôn hiện hữu khi phù hợp, không nhân đôi lượt học hoặc tự nâng kỹ năng. Không buộc học viên chọn bản mới để qua bài.

### B3. Portfolio dùng được khi giới thiệu năng lực

Giữ bản xuất Markdown an toàn hiện có. Thêm quy trình tạo một trang giới thiệu dự án cục bộ từ phiên bản đã lưu. Cho xem trước đúng nội dung xuất. Học viên tự viết riêng phần có thể chia sẻ gồm mục tiêu, vai trò, vấn đề nghe được, thay đổi, mốc đối chiếu, kết quả và điều còn hạn chế. Đưa gợi ý ngắn để người học mô tả tác dụng của bản sửa bằng lời của mình.

Mặc định xuất văn bản. Nếu người dùng chủ động chọn kèm âm thanh và xác nhận quyền chia sẻ từng tệp, cho xuất gói ZIP cục bộ chứa HTML tĩnh, trình phát trước/sau và tệp đã chọn với tên trung tính. Dùng đường dẫn tương đối, mở được sau giải nén khi mất mạng. Kiểm tra tệp gắn lại đúng bản trước khi xuất. Tránh mang theo metadata riêng trong WAV, nếu không bảo đảm thì chặn phần audio, giải thích và vẫn cho xuất văn bản. Không tự đăng hoặc gửi đi.

Chỉ xuất trường được chọn rõ ràng. Không chép tự động ghi chú riêng, phiếu nghe, giá, tên hồ sơ, đường dẫn máy, mã nội bộ hay digest. Hiển thị an toàn văn bản do người dùng nhập. Giữ nhãn “Dự án mô phỏng” với bài mẫu. Nếu nháp chưa lưu, minh chứng đã cũ hoặc thiếu quyền sử dụng, hiển thị rõ giới hạn trước khi xuất. Không tự tạo lời chứng thực, chứng chỉ, giao dịch hay thu nhập.

## C. Nghiệm thu và bàn giao

Giữ toàn bộ T01–T15 hiện có. Viết test hồi quy cho lỗi có thể tái hiện trước khi sửa. Dùng fixture tín hiệu đơn giản có thời lượng và biên độ biết trước, dữ liệu giả và thư viện tạm. Với mỗi mã bên dưới, chọn đúng lớp test, nêu tên file và bằng chứng. Các luồng liên màn hình cần E2E thực sự qua UI và API.

| Mã | Tình huống | Kết quả bắt buộc |
|---|---|---|
| U01 | Hồ sơ mới, offline, AI tắt, chưa có WAV | Làm bài đầu, lưu, tải lại, nghe ẩn tên. Tự khai không trở thành đã kiểm tệp |
| U02 | A/B đã lưu, thêm phiếu, lưu C rồi thay riêng C | A/B vẫn đúng, kết luận C cần nghe lại, phiếu cũ gắn đúng revision kể cả sau tải lại |
| U03 | Đổi tên cùng tệp, đổi hẳn B, quay về bản cũ | Không đếm trùng, phân biệt thay đổi nội dung, không tự chuyển kết luận hoặc mất lịch sử |
| U04 | WAV dài 65 giây, thử 1:04, 1:05, 9:59, 0:60 và hai mốc 0:05, 00:05 | Chỉ 1:04 trong bốn mốc đầu hợp lệ. Hai cách viết mốc cuối được coi là trùng |
| U05 | Chặn trước khi gửi, sau đó thử riêng trường hợp API đã ghi thành công nhưng phản hồi bị bỏ | Cả hai nút lưu đều thử lại được. Một thao tác chỉ thêm một revision. Bước tiếp theo đúng sau tải lại |
| U06 | Hai tab cùng lưu, sửa nháp trong khi chờ, hai hồ sơ trùng tên dự án | Tách dữ liệu, giữ nháp, xử lý conflict thật, không ghi đè im lặng |
| U07 | Mở sổ cũ, sao lưu và khôi phục vào thư viện tạm | Lịch sử cũ đọc được, liên kết mới giữ đúng, không suy đoán tệp, không phá kiểm tra archive |
| U08 | Hai tín hiệu cùng dạng, biên độ một bên gấp đôi. Thêm tệp im lặng, lỗi và quá ngắn | Chênh mức xấp xỉ 6,02 dB trước cân. Ghi dung sai kiểm thử, không sinh NaN hay tăng âm bất ngờ |
| U09 | Đổi A/B khi đang lặp, đổi nguồn nhanh, chuyển trang, quay lại | Không phát chồng, đúng vùng, không còn âm sau khi rời trang. Không nhận kết quả đo của sổ trước |
| U10 | Ẩn tên, chọn chưa phân biệt được, thử lần hai với vị trí khác | Không lộ nguồn trước trả lời, giữ đúng ánh xạ từng lượt, không tự chấm sở thích |
| U11 | Bài ca sĩ từ yêu cầu tới bản C, lựa chọn bỏ C, thiếu instrumental, thiếu giọng thật hoặc thiếu stems đã hẹn | Lưu được quyết định, hiển thị đúng phần thiếu, không tuyên bố đủ gói hoặc được khách duyệt |
| U12 | Xuất mặc định, nhập văn bản có ký tự HTML, thử kèm WAV sai bản hoặc chưa được phép rồi xuất gói hợp lệ | Mở được offline, chỉ trường cho phép, không chạy mã từ văn bản, không lộ dữ liệu riêng hoặc kèm nhầm audio |
| U13 | Chỉ dùng bàn phím, zoom 100%, 125%, 150%, 200% trên màn hình PC, giả lập lỗi phát | Thấy focus và hướng xử lý, điều khiển được không cần chuột, không mất nút lưu hoặc nội dung chính |

Với U05, bảo đảm test thứ hai thực sự chuyển yêu cầu tới API, xác nhận dữ liệu đã ghi, rồi mới mô phỏng mất phản hồi ở phía trình duyệt. Với U08–U10, tách kiểm thử số học, trạng thái trình phát và nghe bằng tai trên thiết bị thật. Không lấy test tự động thay cho kết luận nghe thực tế.

### Bàn giao trong repository

- Chạy các lệnh phù hợp đã xác định từ repo cho Python, Vitest, lint, TypeScript, build và E2E. Chạy lại nhóm hồi quy sau lần sửa cuối. Nếu thiếu môi trường Windows, Edge, FL Studio hay người nghe, chạy phần khả dụng và nêu chính xác phần chưa thử. Không cộng chồng các lượt test chạy lại.
- Cập nhật TASKS.md và viết docs/AUDIO-PRACTICE-PC.md ghi cách mở ba bài, quy tắc phiên bản, giới hạn phép đo, quyền riêng tư, cách khôi phục, bảng T01–T15 và U01–U13. Mỗi dòng ghi PASS, FAIL, BLOCKED hoặc NOT RUN, kèm bằng chứng và đánh dấu phần dùng mô phỏng. Chụp giao diện bằng dữ liệu thử nếu môi trường hỗ trợ.
- Bổ sung vào mẫu thử nghiệm hiện có kế hoạch cho 15 người, mỗi nhóm 5 người theo ba trình độ. Đo số người tự hoàn thành, thời gian tới lần nghe đầu tiên, số lần cần trợ giúp, khả năng phát hiện thay đổi, giải thích quyết định và làm lại trên đề mới. Để trống kết quả khi chưa thử thật.
- Trả lời cuối bằng tiếng Việt, gồm HEAD gốc, những thay đổi chạy được, đường dẫn mở từng luồng, lệnh và kết quả test, vấn đề còn lại, hướng dẫn tôi tự kiểm trong 10 phút. Nếu môi trường chặn một hạng mục, tiếp tục các hạng mục độc lập và ghi lại điểm tiếp tục chính xác. Không dừng ở bản kế hoạch, giao diện mẫu hoặc báo cáo không có triển khai.
