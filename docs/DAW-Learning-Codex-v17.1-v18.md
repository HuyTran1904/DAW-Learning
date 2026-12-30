# DAW-Learning PC · v17.1 và v18 · Coach hướng dẫn học viên tự sửa bản phối

Bạn đang làm việc trực tiếp trong repo DAW-Learning. Hãy triển khai phần mềm chạy được, viết test hồi quy, chạy ứng dụng và kiểm tra các luồng chính. Viết giao diện, tài liệu và báo cáo bằng tiếng Việt tự nhiên. Hãy đọc hết yêu cầu, đưa kế hoạch ngắn rồi tự thực hiện lần lượt A, B và C. Sau mỗi chặng, chạy test liên quan, sửa lỗi và tiếp tục. Các số v17.1 và v18 chỉ dùng để phân nhóm công việc.

## Đích đến

Học viên mở một dự án đang làm, biết cần nghe chỗ nào, tự đề xuất nguyên nhân, thử một thay đổi có thể hoàn tác trong FL Studio và so sánh kết quả ở cùng mức nghe. Họ có thể giải thích cho khách vì sao giữ bản cũ, giữ bản mới hoặc cần hỏi thêm. Sau đó họ thử kỹ năng ấy trên chất liệu khác với ít gợi ý hơn.

**Bài nghiệm thu xuyên suốt** — Ca sĩ muốn lời cuối câu rõ hơn nhưng vẫn giữ cảm giác rộng ở điệp khúc. Học viên chọn B, thử rút ngắn đuôi vang ở C, nghe thấy lời rõ hơn tại 0:25 nhưng câu ở 0:42 mất chiều sâu. Học viên có thể bỏ C, chốt B làm bản giao, tự kiểm gói B và viết lời giải thích cho khách. Coach phải chỉ ra yêu cầu nào còn chưa giải quyết và gợi ý cách thử tiếp. Hai mốc trên chỉ dùng cho dữ liệu thử đủ dài. Với nhạc thật, lấy mốc của học viên.

## Khởi đầu đúng mã nguồn

- Repo https://github.com/HuyTran1904/DAW-Learning, nhánh nguồn `feature/project-learning-pc`. Mốc đã review là `4d429c98271e676567241c97d29d22057d1b6306`. Kiểm tra git status, nhánh, HEAD và AGENTS.md có hiệu lực. Làm trên mã mới nhất có sẵn của nhánh này hoặc nhánh kế thừa đúng nguồn. Nếu mã đã thay đổi, kiểm chứng lại từng nhận định. Giữ phần đã làm đúng, bảo toàn thay đổi chưa commit. Không reset, push, merge, tag hay phát hành.
- Đọc README, TASKS.md, docs/AUDIO-PRACTICE-PC.md, docs/PROJECT-TRIAL-PC.md, tài liệu Coach/Gemini, cấu hình kiểm thử và scripts thực có. Ghi lại baseline và lỗi có sẵn. Nếu thiếu nguồn cần thiết, báo rõ đường dẫn và phần bị chặn.
- Tìm theo hành vi nếu tên file đã đổi. Theo dõi luồng từ frontend/src/Project16.tsx, Brief16.tsx, EvidencePanel.tsx, evidence17.ts, AudioSession.tsx, ListeningRoom.tsx, BlindRound.tsx, Trial16.tsx, practice17.ts, singer16.ts, Showcase17.tsx, share17.ts, StudyHome.tsx và CalendarStudy.tsx sang api/projects16.py, api/selfstudy.py, schema, kiểm tra archive và khôi phục.
- Trước khi làm v18, lần theo giao diện Coach/MixCoach hiện có tới api/teacher15.py, coach/teacher15.py, các module phân tích âm thanh, luyện tai, hòa âm, tìm bài và tích hợp mô hình đang dùng. Ghi rõ năng lực nào đã có, dữ liệu vào, đầu ra và giới hạn. Tái sử dụng nguồn dữ liệu, phép đo, renderer và dịch vụ hiện có. Chỉ mở rộng phần thiếu.

## A. v17.1 — Sửa ba điểm còn vướng trong quy trình thực hành

### A1. Kết quả đo muộn phải ở đúng sổ

Tạo E2E trì hoãn phản hồi khi chọn tệp có giọng hoặc không giọng trong DeliveryFiles, đổi sang dự án khác rồi trả phản hồi cũ. Thử cả hai dự án trùng tên nhưng khác hồ sơ. Kiểm tra cả trường hợp đổi dự án rồi quay lại sổ ban đầu. Test U09 trước đây cho WAV phòng nghe chưa bao phủ hết luồng giao tệp.

Khi bắt đầu đo, xác định đúng hồ sơ, sổ, loại bài, phiên mở, vai trò tệp và lượt yêu cầu. Hủy hoặc bỏ qua phản hồi cũ khi thay tệp, đổi bản giao, đổi sổ, rời bước hoặc unmount. Kết quả cũ kể cả catch/finally không được sửa nháp, thông báo, trạng thái bận hay nút lưu của lượt mới. Kiểm tra ngay trước khi áp dụng kết quả. Tận dụng cơ chế trong AudioSession nếu phù hợp. Nếu không tái hiện được lỗi, giữ test bảo vệ và giải thích cơ chế đã ngăn lỗi.

### A2. Chốt được bản giao sau khi bỏ C

Tách ba quyết định sau trong dữ liệu và giao diện.

1. Bản A hoặc B nào là nền cho lần sửa.
2. Học viên giữ, bỏ hay chưa quyết định về C sau hai lượt đối chiếu.
3. Phiên bản âm thanh nào được chọn làm bản giao cuối.

Cho chọn bản giao A, B hoặc C đã có trong đúng sổ. Ghi vai trò, revision và digest nếu có. Với bài chỉ ghi sổ, cho chốt dưới nhãn tự khai. Khi quyết định và bản giao khác nhau, nêu rõ và yêu cầu ghi lý do trước khi tự kiểm. Không tự chọn C. Nếu chưa chốt, cho lưu nháp và nêu hành động còn thiếu. Cho tạo vòng sửa tiếp từ bản đã chọn bằng lịch sử hiện có, tránh ghi đè lần so sánh cũ.

Thay logic phụ thuộc duy nhất vào “Giữ bản C” trong missingDelivery, nút tự kiểm, refPack và validate_snapshot. Tự kiểm phải khớp bản giao đã chốt và nội dung gói tương ứng. Đổi bản giao, đổi âm thanh liên quan, thay tệp giao, đổi stems đã hẹn hoặc thay điều kiện kiểm thì yêu cầu kiểm lại đúng phần bị ảnh hưởng. Hai lần lưu có cùng âm thanh và chỉ sửa chính tả không làm mất kết quả. Giữ phiếu nghe cũ ở đúng phiên bản.

Đồng bộ UI, API, lịch sử, Markdown, HTML và ZIP. Phân biệt rõ “Bản thử sau sửa” và “Bản giao đã chọn” khi giới thiệu kết quả. Cho phép trình bày B/C khi quyết định giữ B. Không tự kèm thêm audio. Từng tệp xuất phải đúng minh chứng và có quyền chia sẻ. Gói thiếu instrumental hoặc stems đã hẹn vẫn báo thiếu. Hoàn thành bài thực hành, tự kiểm gói và khách duyệt là ba trạng thái riêng.

### A3. Lượt nghe ẩn tên có tín hiệu

Kiểm tra cả bài clap và phòng WAV. Với WAV, tái hiện việc kéo mức một nguồn về 0 rồi bấm nghe cả hai. Đừng đánh dấu đã phát chỉ từ việc gọi play() thành công. Dùng tiến độ phát thực, mức phát khác 0, trạng thái mute và tín hiệu của đoạn vừa phát nếu đo được. Trừ thời gian đang tải, tua, tạm dừng, tài liệu bị ẩn hoặc nguồn đã bị thay. Ngưỡng phải phù hợp với đoạn ngắn và được test ở biên. Không cộng tiến độ cũ khi đổi cặp, vùng hoặc lượt ẩn tên.

Khi vùng im lặng hoặc không thể phát, chỉ dẫn cách khắc phục mà không lộ nguồn. Vẫn cho chọn “Chưa phân biệt được” sau lượt hợp lệ. Không tuyên bố xác minh được tai người nghe hay âm lượng phần cứng. Giữ xáo trộn ổn định trong một lượt, ẩn tên và số đo, không tự tăng mức nghe. Kiểm tra thao tác bàn phím, dừng, chuyển nguồn nhanh và đóng hộp thoại.

## B. v18 — Coach hướng dẫn theo sản phẩm và lịch sử học

### B1. Một vòng học hoàn chỉnh trong giao diện hiện có

Từ Hôm nay, dự án demo hoặc đề ca sĩ, học viên mở được Coach tại đúng sổ, bước, cặp âm thanh và mốc đang làm. Tích hợp vào luồng hiện có. Ưu tiên một việc chính trên màn hình. Khi học viên đang có nháp, giữ đường trở về đúng nháp.

- **Nghe trước.** Hỏi ngắn “Bạn muốn thay đổi điều gì?” và “Ở đoạn nào?”. Nếu đã có mục tiêu và mốc hợp lệ thì đi thẳng tới nút phát. Cho người mới xem giải thích thuật ngữ. Người nâng cao có thể ẩn gợi ý và tự nêu giả thuyết trước.
- **Khoanh vùng.** Tóm tắt riêng điều học viên mô tả, điều máy đo được và điều còn chưa biết. Đưa tối đa hai giả thuyết có thể kiểm. Nếu thiếu dữ liệu, đề nghị một thao tác để thu thêm căn cứ.
- **Thử một thay đổi.** Nêu cách giữ bản gốc, thao tác trong FL Studio, điều dự kiến nghe được, tác dụng phụ và cách hoàn tác. Hướng dẫn theo chức năng nếu chưa xác minh tên menu hoặc phiên bản. Chỉ dẫn tới một bài hiện có bằng ID hợp lệ khi hữu ích.
- **Nghe lại.** Dùng phòng nghe v17 để so trước/sau tại vùng chính và vùng đối chứng, cân mức nếu phù hợp. Cho người dùng tự mô tả trước khi xem gợi ý. Nhận cả bốn kết quả “Tốt hơn”, “Kém hơn”, “Có đánh đổi”, “Chưa phân biệt được”. Cho giữ, bỏ hoặc thử tiếp. Nếu đổi tệp/mốc, giữ văn bản cũ trong lịch sử và chỉ rõ điều cần kiểm lại.
- **Giải thích cho khách.** Cho học viên tự viết 2–3 câu về yêu cầu, điều đã thử, kết quả và điều còn cần xác nhận. Xem trước dưới dạng nháp riêng tư. Chỉ đưa sang trường chia sẻ khi người học chủ động chọn. Không gửi đi.
- **Làm lại.** Đề xuất đúng một bài tiếp theo dựa trên khó khăn vừa gặp. Cho học viên xem lý do, đổi gợi ý hoặc tiếp tục dự án. Dùng lịch 48 giờ và 7 ngày hiện có để thử cùng kỹ năng trên đề khác, giảm gợi ý dần.

### B2. Sáu tình huống khởi đầu chạy được khi tắt AI

Mỗi hàng cần logic chọn theo ngữ cảnh, hướng dẫn thao tác cụ thể, tình huống thiếu dữ liệu, câu hỏi nghe lại, nhánh khi thử không hiệu quả và một đề chuyển giao khác. Dùng lại giáo trình, tránh tạo sáu màn hình riêng.

| Học viên gặp khó | Thử một biến | Điều cần nghe lại |
|---|---|---|
| Mới học nhịp, chưa cài DAW | Đổi một tiếng vỗ trong lưới có sẵn rồi nghe ẩn tên | Chỉ đúng vị trí đã đổi hay chỉ cảm thấy khác? Thử lại ở phách khác |
| Loop chưa thành bài | Bỏ một lớp đệm ngay trước điệp khúc | Điệp khúc có nổi hơn mà câu dẫn vẫn liền mạch? |
| Lời cuối câu bị chìm | Thử giảm lượng tín hiệu gửi vào reverb ở câu đó khi có project phù hợp | Chữ cuối rõ hơn hay giọng bị khô? Nghe thêm một câu không sửa |
| Kick và bass khó tách | Giữ kick, thay độ dài một nốt bass tại chỗ nghi chồng | Nhịp rõ hơn hay phần trầm mất đà? Kiểm thêm một ô khác |
| Giai điệu và hợp âm nghe căng | Dựa trên nốt hoặc MIDI người học cung cấp, thử đổi một nốt bè đệm | Cảm giác căng có chủ đích còn giữ được không? Nếu chỉ có stereo, yêu cầu người học xác định nốt trước |
| Bản mới có vẻ hay hơn vì lớn hơn | Cân mức nghe rồi so ẩn tên, giữ nguyên tệp | Sau khi cân mức còn phân biệt được gì? Nếu chưa rõ, đổi đoạn và thử lại |

Với mỗi tình huống, cho người học chọn mức hỗ trợ. Người mới nhận từng bước và một ví dụ. Người đã có demo nhận bài thử với ít gợi ý. Người nâng cao tự chọn phương án, giải thích đánh đổi và xử lý một yêu cầu sửa phát sinh. Không khóa học viên theo số phút, số bài đã mở hay tự đánh giá đầu vào.

### B3. Nguồn căn cứ, Coach cục bộ và AI tùy chọn

- Thiết kế một kết quả có cấu trúc dùng chung cho giao diện, kiểm thử và mẫu hướng dẫn. Tận dụng hợp đồng hiện có. Mỗi nhận định có loại nguồn, tham chiếu bản/mốc nếu có và giới hạn. Phân biệt số đo, lời học viên, nhận xét người nghe do học viên nhập, giả thuyết và việc cần thử.
- Phần cục bộ chọn bài, kiểm tra tính hợp lệ của tệp và mốc, tính số đo, quản lý lịch sử và xác định hành động được phép. Khi có model đang được cấu hình và người dùng bật tính năng phù hợp, tích hợp Coach hiện có để đặt câu hỏi tiếp nối, điều chỉnh mức giải thích và phản hồi theo câu trả lời. Phải có đường gọi thực trong ứng dụng. Dùng mô phỏng tại ranh giới dịch vụ trong test. Khi AI tắt, mất mạng, hết hạn, trả sai cấu trúc hoặc thiếu căn cứ, giữ dữ liệu và dùng hướng dẫn cục bộ, ghi rõ nguồn.
- Kiểm tra đầu ra mô hình trước khi hiển thị. Từ chối số đo, mốc, tên bài, ID bài hoặc kết luận về tệp mà ngữ cảnh không hỗ trợ. Nếu người học đổi dự án hoặc thay WAV khi đang chờ, bỏ kết quả đã cũ. Không cho mô hình tự ghi điểm, chốt giao hay sửa dữ liệu học viên. Giữ chính sách quyền riêng tư và giới hạn đang có. Không gửi WAV, MIDI, project, đường dẫn, giá, danh tính hoặc ghi chú riêng ra ngoài. Không tự bật Gemini, dùng khóa thật hoặc phát sinh phí trong lần triển khai.
- RMS và sample peak không chứng minh giọng bị che, EQ sai, nhạc cụ lệch nhịp hoặc bản phối đạt chuẩn thương mại. Không suy diễn từ một bản stereo sang từng stem. Không đề xuất một mức LUFS, tần số EQ hay thông số nén cố định cho mọi sản phẩm. Khi chưa đủ căn cứ, đưa phép thử phân biệt hai nguyên nhân.

**Ví dụ kiểm tra chất lượng lời hướng dẫn** — Học viên viết “0:25 em nghe không rõ chữ cuối” và chỉ có stereo. Coach có thể nói “Bạn nghe chữ cuối bị chìm ở 0:25. Với bản stereo này mình chưa tách được ảnh hưởng của bè đệm và đuôi vang. Nếu còn project, giữ bản B, thử giảm riêng lượng giọng gửi vào reverb ở câu đó rồi xuất C. Nghe B/C cùng mức ở 0:25. Ở câu đối chứng, giọng có mất chiều sâu không?”. Nếu chưa có mốc đối chứng, cho người học chọn. Nếu không có project, đề nghị nghe lại và ghi điều chưa kiểm được. Không tự điền kết luận.

### B4. Hồ sơ kỹ năng và trí nhớ của Coach

Lưu cục bộ từng lượt theo hồ sơ, sổ, phiên bản, kỹ năng hiện có, tình huống, căn cứ, thay đổi đã thử, kết quả học viên tự báo, mức gợi ý và bước tiếp theo. Dùng khóa ổn định để thử lại thao tác lưu mà không nhân đôi lượt. Phân biệt nháp, hoàn thành có hỗ trợ, tự làm trên đề khác, cần kiểm lại và chưa đủ dữ liệu. Không đổi quy tắc công nhận kỹ năng hiện hành.

Trên Hôm nay chỉ hiện một việc chính, ưu tiên nháp đang dở và tôn trọng hướng học được chọn rõ ràng. Hiện lịch ôn ở vị trí phụ khi cần. Nếu một khó khăn lặp lại trên hai lượt độc lập, cho xem “Vì sao có gợi ý này?” kèm hai căn cứ. Hai lần lưu cùng một bài, thử lại sau lỗi mạng hoặc đổi tên WAV không thành hai lượt. Nếu chưa có đủ lịch sử, cho làm phép thử ngắn thay vì gán nhãn yếu. Cho bỏ qua hoặc ẩn gợi ý cá nhân hóa mà vẫn giữ sổ học. Không đưa ghi nhớ riêng sang portfolio hay sang hồ sơ khác.

### B5. Giữ tương thích

Giữ React, TypeScript, FastAPI, SQLite, chế độ PC Windows và học ngoại tuyến. Giữ nội dung giáo trình, 350 ID bài ở mốc gốc, 35 học phần, 6 cấp, 65 kỹ năng và các mở rộng hợp lệ mới hơn. Dùng schema bổ sung có thể áp dụng lại an toàn nếu cần. Kiểm tra đọc sổ cũ, sao lưu, khôi phục sang thư viện tạm, ghi tiếp, xử lý xung đột hai tab và giới hạn kích thước trường hiện có. Không sửa lịch sử đã lưu. Bản v17 có refPack gắn C phải đọc đúng nghĩa cũ. Dữ liệu thiếu tham chiếu giữ trạng thái tự khai hoặc chưa xác định. Không ghi vào thư viện thật.

Ngoài phạm vi lần này gồm đổi framework, tự điều khiển FL Studio, thêm dịch vụ đám mây, marketplace, thanh toán, đăng portfolio công khai và cấp chứng chỉ. Không phát sinh bài hát, lời hoặc âm thanh thương mại làm fixture. Dùng tín hiệu kiểm thử đơn giản, dữ liệu tự tạo và tài liệu người dùng có quyền sử dụng.

## C. Nghiệm thu và bàn giao

Giữ T01–T15 và U01–U13. Không hạ yêu cầu test cũ để lấy kết quả xanh. Nếu thay đổi chủ đích làm kỳ vọng cũ không còn đúng, giải thích và thay bằng kiểm tra mới giữ các bảo đảm trước đây. Bổ sung các ca sau. Chọn unit cho quy tắc, integration cho API/SQLite và E2E cho hành vi người học. Mỗi luồng chính phải có ít nhất một test đi từ UI tới dữ liệu lưu thật trong thư viện tạm.

| Mã | Tình huống | Kết quả cần quan sát |
|---|---|---|
| V01 | Đo tệp giao ở sổ A, đổi sang B, trả kết quả A sau cùng. Lặp với A → B → A và lỗi mạng | Không lẫn dữ liệu hoặc trạng thái, không kẹt nút lưu |
| V02 | B làm nền, thử C, bỏ C, chốt B, lưu và tải lại | Đúng bản B, giữ lịch sử thử C và gói B tự kiểm được. Thử thêm nhánh chốt A và C |
| V03 | Đổi bản giao, thay WAV, đổi yêu cầu stems, chỉ sửa chính tả | Chỉ kiểm lại phần phụ thuộc, API và giao diện thống nhất, không chuyển phiếu cũ |
| V04 | Một nguồn âm lượng 0, mute, WAV có vùng im lặng, tua nhanh hoặc trình duyệt chặn phát | Không tính đủ hai nguồn. Khôi phục mức nghe và phát hợp lệ thì trả lời được |
| V05 | Người mới, không có DAW, AI tắt | Đổi clap, nghe ẩn tên, ghi nhận xét, lưu, mở lại, làm được lượt thứ hai |
| V06 | Thử sáu tình huống ở B2 với dữ liệu đủ và thiếu | Đúng gợi ý theo tình huống, nêu giới hạn, có phép thử tiếp theo và liên kết bài hợp lệ |
| V07 | Chỉ có stereo, học viên nghi vocal bị che. Thử thêm trường hợp thiếu mốc hoặc mốc ngoài tệp | Không bịa số đo hay nguyên nhân. Hỏi đúng thông tin còn thiếu hoặc mở đúng vùng nghe |
| V08 | Làm trọn đề ca sĩ khi AI tắt, có WAV, hai vùng nghe, giữ B vì C có đánh đổi | Có so sánh, lý do, điểm chưa đạt, nháp trả lời khách, bản giao B và lịch ôn đúng sau tải lại |
| V09 | Lưu nháp nhiều lần, mất phản hồi sau khi SQLite ghi, hai tab xung đột | Không nhân đôi lượt, giữ nháp, không tự nâng kỹ năng hay tự lùi lịch ôn |
| V10 | Gặp khó hai lần độc lập, sau đó tự làm trên đề mới, đổi hồ sơ | Giải thích được lý do chọn bài, điều chỉnh gợi ý theo lượt mới, không trộn hồ sơ |
| V11 | Model hợp lệ, timeout, sai định dạng, bịa mốc, trả lời sau khi đổi WAV | Dùng được kết quả hợp lệ, chặn phần sai, bỏ phản hồi cũ, có hướng dẫn cục bộ |
| V12 | AI tắt và bật với nhà cung cấp giả lập, xuất portfolio có và không có audio | Tắt thì không gọi dịch vụ ngoài. Bật chỉ dùng ngữ cảnh được phép. Gói xuất ghi đúng vai trò B/C, không lộ dữ liệu riêng |
| V13 | Khôi phục ZIP v17 có refPack C rồi lưu tiếp, sao lưu và phục hồi v18 | Đọc đúng nghĩa cũ, giữ lịch sử, ghi nhớ, kế hoạch ôn và liên kết mới, không ghi đè thư viện thật |
| V14 | Chỉ bàn phím, zoom 100%, 125%, 150%, 200%, điều hướng khi đang nghe | Focus rõ, đóng hộp thoại được, không phát chồng, còn đường lưu nháp và trở về đúng bước |

### Trình tự kiểm tra

1. Chạy nhóm v17.1 trước. Trong v18, hoàn thành một luồng dọc B → C → B từ giao diện đến SQLite và khôi phục khi AI tắt trước, sau đó mở rộng các tình huống, cá nhân hóa và tích hợp model tùy chọn.
2. Dựa vào scripts thực tế và docs/AUDIO-PRACTICE-PC.md, chạy Python liên quan, kiểm hợp đồng API, TypeScript, lint, Vitest, build và E2E PC. Chạy lại hồi quy sau lần sửa cuối. Nếu thiếu Edge hoặc Windows, chạy phần khả dụng và ghi rõ trình duyệt thay thế. Dùng trường hợp audio có tín hiệu và khoảng im lặng biết trước. Tách kết quả số học, trạng thái phát và đánh giá nghe bằng tai.
3. Mở bản dựng, xem giao diện trên PC và lưu ảnh bằng dữ liệu thử cho bài đầu, Coach có gợi ý, trạng thái thiếu dữ liệu, kết quả B/C và bản giao B. Nếu môi trường không hỗ trợ, ghi rõ phần chưa xác minh và tiếp tục các phần độc lập.
4. Cập nhật TASKS.md, tài liệu sử dụng, docs/COACH-PRACTICE-PC.md và mẫu thử nghiệm hiện có. Ghi bảng T01–T15, U01–U13 và V01–V14 với PASS, FAIL, BLOCKED hoặc NOT RUN, tên test, bằng chứng, phần dùng mô phỏng và lỗi có sẵn. Phân biệt kết quả lần chạy hiện tại với số liệu cũ. Không tự điền PASS cho việc chưa chạy.

### Thử với người thật và báo cáo cuối

Chuẩn bị phiếu trống cho 15 người, chia đều ba trình độ. Lượt đầu có hướng dẫn, lượt tiếp theo dùng đề khác sau 48 giờ và kiểm lại sau 7 ngày. Ghi thời gian đến lần nghe đầu, số lần cần trợ giúp, tỉ lệ hoàn thành không gợi ý, khả năng chỉ ra mốc, lý do giữ/bỏ bản sửa, tác dụng phụ và độ đầy đủ của gói giao. Cho người nghe độc lập ghi nhận xét trước khi xem quyết định của học viên. Thiếu dữ liệu thì để trống. Không suy ra khả năng kiếm tiền từ bài mô phỏng.

Báo cáo cuối bằng tiếng Việt gồm HEAD gốc, thay đổi chính, cách mở từng luồng, lệnh và kết quả test thực chạy, giới hạn còn lại và kịch bản tự kiểm 10 phút. Nêu rõ phần nào chỉ mới kiểm bằng mô phỏng, phần nào cần tai người, FL Studio hoặc dịch vụ AI thật. Khi bị chặn, ghi bước đã thử và điểm tiếp tục cụ thể. Không dừng ở kế hoạch hay màn hình minh họa.
