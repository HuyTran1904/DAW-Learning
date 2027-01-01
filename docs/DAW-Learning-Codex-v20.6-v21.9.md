# DAW-Learning PC · Prompt triển khai v20.6–v21.9

Hãy trực tiếp nâng cấp repository DAW-Learning đang mở. Đọc hết tài liệu này, đối chiếu với mã thực tế, nêu kế hoạch ngắn rồi triển khai ngay. Hoàn thành theo thứ tự A → B → C → D. Mỗi đợt phải có chức năng người học sử dụng được, nội dung tiếng Việt, kiểm thử và bằng chứng. Sau mỗi đợt, tự tiếp tục đợt kế tiếp nếu không có trở ngại thực sự. Không dừng ở phân tích, tài liệu hay giao diện mẫu.

Nếu người dùng chỉ định một đợt, hãy chạy riêng đợt đó và kiểm tra các điều kiện cần từ đợt trước. Các số phiên bản là mốc công việc. Không tự phát hành, gắn tag, push hoặc merge.

## Kết quả cuối cùng

Người mới có thể tự dựng âm giai ở giọng chưa gặp, chuyển hợp âm từ Phòng phím vào bản 16 ô và được ghi nhận đúng phần đã làm. Từ bản đó, họ làm demo 60–90 giây, phát triển thành bài hoàn chỉnh theo yêu cầu, tiếp nhận một lượt sửa, xuất bản giao và tạo hồ sơ sản phẩm riêng tư. Người đã có tác phẩm được bắt đầu từ bản của mình. Tất cả luồng mới hoạt động khi AI tắt và Internet ngoài máy bị chặn sau cài đặt.

**Giữ nguyên hệ thống AI hiện có.** Không thay model, Coach, prompt AI, RAG, Gemini, cơ chế đồng ý gửi dữ liệu hay chi phí. Không thêm khóa API, dịch vụ đám mây hoặc tài khoản. Không tự tải nhạc thương mại, sao chép khóa học hoặc mô phỏng một bài hát cụ thể. Dùng bài luyện cơ bản tự soạn, nguồn âm cục bộ được phép dùng và tệp học viên chủ động chọn. Mọi thao tác nghe, phân tích, chấm và lưu mới đều diễn ra tại máy.

## Trước khi sửa

- Repo https://github.com/HuyTran1904/DAW-Learning · nhánh tham chiếu `feature/project-learning-pc` · mốc đã xem `9fc14d705e948d811fe3d95b3a375435295676d8`. Kiểm tra nhánh, HEAD, trạng thái Git, AGENTS.md có hiệu lực, README, TASKS và công cụ kiểm thử thật. Nếu mã đã tiến lên, kiểm tra lại từng giả định. Giữ thay đổi của người dùng, không reset về commit tham chiếu.
- Đọc `docs/FOUNDATION-V20.md`, `docs/FOUNDATION-PILOT.md`, bản đồ và kiểm kê trong `docs/audit/`. Lần theo `api/foundation_drills.py`, `api/foundation_journal.py`, `api/foundation_piece.py`, `api/foundation.py`, `api/backups.py`, `frontend/src/FoundationPractice.tsx`, `FoundationPiece.tsx`, `FoundationPath.tsx`, `ProjectSteps.tsx`, `PhraseTools.tsx` và `foundationScore.ts`. Tìm theo hành vi nếu tệp đã đổi tên.
- Mở luồng Hôm nay, Sáu chặng, Phòng phím, 16 ô, Demo, Phối cho ca sĩ, nghe A/B, xuất và khôi phục. Kiểm tra các học phần P01–P07, I01–I08, A01–A08, R01–R05 liên quan trước khi thêm bài. Tái sử dụng mã bài, bộ phát, trình xuất, bộ phân tích và sổ dự án. Mở rộng các luồng hiện có. Tránh tạo hai nơi chấm cùng một kỹ năng hoặc hai bản dữ liệu có thể lệch nhau.
- Tạo thư viện SQLite và hồ sơ thử riêng, đặt biến môi trường trước khi khởi động backend. Ghi nhận lỗi có sẵn. Không sửa thư viện thật. Giữ URL cũ, ID, lịch sử, nháp, bản nộp, liên kết, xuất và khôi phục. Thử chuyển đổi dữ liệu cũ hai lần trên bản sao.
- Duy trì `docs/PRODUCTION-V21.md` theo từng mốc với đường vào giao diện, tình trạng, file chính, lệnh kiểm thử, kết quả và bước tiếp tục. Sau khi ngắt phiên, đọc tài liệu, diff và chạy lại ca liên quan trước khi tiếp tục. Tên chức năng dưới đây có thể điều chỉnh để khớp giao diện.

# Đợt A · Sửa độ tin cậy của kết quả học

## v20.6 · Ba lỗi cần tái hiện trước khi sửa

Viết test cho từng tình huống. Nếu lỗi đã được sửa ở HEAD hiện tại, giữ kiểm thử chứng minh điều đó và bỏ qua thay đổi thừa.

### A1. Tách nhớ công thức khỏi khả năng dựng âm giai

Ở bản tham chiếu, bài công thức chấm bảy bước. Bài vận dụng chấm tám phím. Hai bài công thức cùng loại âm giai có thể được coi là hai nội dung khác nhau chỉ vì đổi giọng.

- Tách tối thiểu bốn loại bằng chứng cho âm giai gồm nhớ công thức, dựng bằng phím, nhận biết bằng tai và dùng trong câu nhạc. Giữ màn hình tổng quan dễ đọc. Mở chi tiết để xem căn cứ, trợ giúp và bài cần ôn.
- Định danh bài theo thao tác và nội dung thực sự phải trả lời. Hai bài chỉ yêu cầu cùng một công thức trưởng được tính là cùng nội dung dù tên giọng khác. Đối với bài dựng phím, giọng mới có thể là nhiệm vụ độc lập. Đổi seed, nhãn hoặc âm sắc không tự tạo bằng chứng mới.
- Kiểm thử với hai đề trưởng cơ bản, chẳng hạn seed 2 và 4 ở v20.5. Nhập đúng cùng chuỗi bước cả hai lần. Kết quả phải thể hiện đã nhớ công thức, chưa chứng minh dựng đúng phím. Sau đó dựng đúng tám phím ở hai giọng mới, có giọng cần phím đen, không gợi ý. Chỉ kỹ năng tương ứng mới được hẹn ôn.
- Dữ liệu cũ có thể không đủ để suy ra kỹ năng con. Giữ nguyên lượt gốc, mức đã xác nhận và lịch cũ. Ghi rõ phần cần kiểm lại. Không biến lượt công thức cũ thành bằng chứng chơi phím.

### A2. Công nhận đúng nội dung nhập từ Phòng phím

Ở bản tham chiếu, `layer_value()` có xét clip nhưng `progression`, `melodic` và `chords` trong phần đánh giá mốc còn đọc trực tiếp dữ liệu lưới. Theo dõi cả luồng nghe, xuất WAV, nộp, sửa và xem bằng chứng.

- Thống nhất cách đọc các sự kiện thực sự được phát trong từng ô cho cả lưới và clip. Giữ thời điểm, trường độ, cao độ, lớp, thế đảo và nguồn dữ liệu. Không nhân đôi nốt khi cùng một thao tác có nhiều cách biểu diễn. Tôn trọng các lớp cố ý chồng lên nhau.
- Phân biệt “có âm thanh”, “xác định được hợp âm hoặc bậc theo yêu cầu” và “cần người học xác nhận”. Với clip có hợp âm rõ, xác định thành phần, nốt trầm, nốt chung theo ngữ cảnh. Nếu nhãn nguồn mâu thuẫn với nốt sau khi đổi giọng, giữ nguyên cao độ và giải thích. Với clip mơ hồ, cho chọn cách phân tích rồi ghi tự khai. Không tự gán bậc chỉ vì clip thuộc lớp hòa âm.
- Test hai bản đệm cùng nội dung trong Đô trưởng, mỗi bản bốn ô, hai hợp âm ba rõ ràng có chung nốt và bass đủ bốn ô. Một bản dùng lưới, một bản chỉ dùng clip voicing cho hòa âm. Cả hai phải ghi nhận lớp hòa âm, chỗ chuyển và mốc Đệm bốn ô tương đương. Test thêm clip line cho câu hai ô, thay nốt cuối và kiểm tra đúng vị trí sau khi tải lại.
- Kiểm tra riêng clip rhythm có khoảng nghỉ và điểm nhấn, dữ liệu lưới cộng clip, clip ngoài giọng, nốt ở thế đảo, hoàn tác, WAV cũ sau sửa và khôi phục bản sao. Nếu chưa đủ dữ liệu để suy ra một tiêu chí, chỉ rõ còn thiếu gì và cho thử lại tại đúng ô.

### A3. Bảo vệ lịch ôn khi thử sức

Tách loại phiên, mức khó và kỹ năng đang đo. Lưu từng sự kiện và tính lại lịch nhất quán. Đặt quy tắc tại một nơi dùng chung, tránh để frontend tự cấp mức.

| Hành động | Tác động mong muốn |
|---|---|
| Xem mẫu, xin gợi ý, luyện tự do sai hoặc thử mức khó hơn | Ghi nhận lỗi và đề xuất bài bù. Giữ hạn ôn và mức đã xác nhận của kỹ năng cũ |
| Tự làm đúng hai nội dung thực sự khác nhau, đủ điều kiện | Hẹn ôn kỹ năng tương ứng sau 48 giờ |
| Ôn đạt đúng hạn hoặc muộn | Hẹn tiếp 7 ngày từ lúc ôn đạt, giữ mốc xác nhận sau khi hoàn tất |
| Ôn chính thức sai | Ghi “Cần củng cố”, cho bài sửa và hẹn lại sớm theo cấu hình. Giữ bằng chứng lịch sử |
| Hoãn ôn, mất âm thanh, dừng phát giữa chừng | Không chấm sai. Phân biệt hoãn chủ động với lỗi thiết bị |

Dùng đồng hồ giả để kiểm tra trước hạn, đúng hạn, sau hạn và tải lại. Tạo hai sổ cùng hồ sơ và một hồ sơ khác. Kiểm tra mở hai tab, gửi trùng, mất phản hồi rồi gửi lại. Không để luyện sớm tiêu hết đề đã dành cho lịch ôn. Một lượt chỉ có thể thay đổi lịch một lần.

**Nghiệm thu A** — Tái hiện cả ba tình huống bằng test, chạy lại test sau sửa, kiểm tra trực tiếp trên giao diện và thử khôi phục kho v20.5. Ghi rõ bất kỳ phần nào chỉ mới xác minh ở backend.

# Đợt B · Từ hiểu nhạc lý đến tự đưa ra quyết định

## v20.7 · Đào sâu Sáu chặng

Giữ phần giới thiệu ngắn cho người mới. Từ từng chủ đề, mở đường “Học sâu hơn” và “Dùng trong bài của tôi”. Đối chiếu với bài hiện có trước khi viết thêm. Mỗi chủ đề phải có tình huống thực tế, ví dụ đối chiếu, thao tác trên công cụ, một lỗi thường gặp, đề độc lập khác dữ liệu mẫu và nhiệm vụ ứng dụng trên dự án.

| Chủ đề | Việc người học phải làm | Cách kiểm tra |
|---|---|---|
| Nhịp | So 3/4 và 6/8, chia đôi, chia ba, đảo phách và swing | Gõ hoặc đặt nhóm trọng âm, nghe lại và tìm chỗ thay đổi trên ví dụ mới |
| Cao độ và quãng | Tách khoảng cách nghe được, cách viết tên nốt và vai trò trong giọng | Cùng một phím có thể mang tên khác theo ngữ cảnh. Tách điểm cao độ và chính tả |
| Giọng và vòng quãng năm | Tìm dấu hóa, giọng tương đối, cùng chủ âm, giọng gần và điểm về | Dựng ở giọng mới trên phím, sau đó thử hai cách kết và giải thích |
| Hợp âm | So hợp âm ba, sus, giảm, tăng, maj7, 7 và m7. Phân biệt gốc, nốt ba, nốt bảy và bass | Tìm đúng nốt phải đổi khi giữ các nốt còn lại, tự làm trên một gốc mới |
| Hòa âm và dẫn bè | Lựa chọn hợp âm theo bậc, thử chức năng trong ngữ cảnh, so thế đảo, giữ nốt chung | Viết hai cách đệm cho cùng câu nhạc và chỉ đường đi của một bè |
| Giai điệu | Phát triển mô-típ, khoảng thở, nốt lướt, nốt nhấn, điểm kết và đối đáp | Tạo hai câu có chung đặc điểm, thay một yếu tố có chủ ý rồi so A/B |

**Bài mẫu hoàn chỉnh cho vòng quãng năm** — Cho nghe điểm về, tự đi từ Đô sang Sol rồi Rê, đối chiếu dấu hóa, thử đi về phía giáng, tìm giọng thứ tương đối rồi phân biệt với thứ cùng chủ. Chọn hai giọng gần, tìm một hợp âm chung, so một kết vẫn gợi giọng cũ với một kết gợi giọng mới. Giải thích tại sao một hợp âm chung chưa xác định đã chuyển giọng. Tắt màu chỉ dẫn, đổi điểm đầu và cho tự làm. Đưa hai cách kết vào hai bản nháp của cùng đoạn.

Với mỗi đường học, cho người mới làm phần ngắn trước khi thấy phần mở rộng. Giữ tiến độ nếu rời bài. Khi học viên sai, chỉ ra vị trí nghe lại, gợi một thao tác và cho làm đề mới. Phản hồi về sáng tạo phải chấp nhận nhiều lời giải có lý do.

**Nghiệm thu B** — Từ Hôm nay đi tới được cả sáu chủ đề. Mỗi chủ đề có hoạt động chạy được và bằng chứng sau khi mở lại. Chạy trọn bài vòng quãng năm bằng bàn phím máy tính, tắt gợi ý rồi tự làm ở giọng khác. Không cấp điểm nghe từ câu tự khai.

# Đợt C · Học sản xuất trên cùng một dự án

## Quy ước chung v21

Mỗi chặng có đường vào từ Hôm nay và từ sổ dự án. Học viên luôn thấy mục tiêu nghe, sản phẩm đang sửa, hành động tiếp theo và cách quay lại. Dùng cùng một dự án có phiên bản xuyên suốt từ 16 ô đến bàn giao. Các bài có thể luyện riêng trên bản sao. Thay đổi ở bài luyện không tự ghi đè tác phẩm.

Mỗi chặng phải có một thử nghiệm A/B thực hiện được trong ứng dụng, một hướng dẫn áp dụng trong FL Studio bằng công cụ sẵn có, một bài tự làm không hiện lời giải, phản hồi khi mắc lỗi và bằng chứng có thể mở lại. Với thao tác chỉ thực hiện được trong DAW, cho nhập bản xuất hoặc lưu tự kiểm, nói rõ phần chưa xác minh. Không giả lập việc đã mở FLP, đã nghe loa thật hay đã được khách duyệt. Không xây dựng thêm một DAW đầy đủ.

**Yêu cầu xuyên suốt để nghiệm thu** — Một ca sĩ giả lập cần bản đệm pop cho giọng hát. Đoạn đầu cần thoáng, điệp khúc cần rõ điểm vào và giàu năng lượng hơn. Học viên chọn tempo và giọng phù hợp, bắt đầu bằng ý 16 ô của mình, làm demo 60–90 giây rồi hoàn thành bản có mở, phát triển và kết. Ở lượt sửa, ca sĩ muốn câu cuối đoạn đầu rõ hơn nhưng vẫn giữ cảm giác rộng khi vào điệp khúc. Học viên đánh dấu hai vị trí thật trong bản, thử một thay đổi, so cả hai chỗ và chọn phương án. Nếu chưa có giọng hát, dùng đường giai điệu dẫn làm mốc và ghi rõ phần tương tác với vocal thật chưa kiểm.

## v21.0 · Nhận yêu cầu và lập kế hoạch sản xuất

- Mở từ bản Foundation đã lưu, project trống hoặc bản nhạc có sẵn. Giữ bản gốc bất biến, liên kết bản làm việc với phiên bản nguồn. Khi mang 16 ô sang dự án dài, giữ chính xác BPM, giọng, điểm vào, độ dài, clip và thế đảo. Nếu chỉ chuyển được audio, giữ cả nguồn chỉnh sửa và mô tả giới hạn.
- Dùng lại P01, P06, P07 và R01. Cho ghi mục tiêu người nghe, vai trò từng lớp, giới hạn thời lượng, định dạng giao, số vòng sửa và điều cần hỏi lại. Phân tích bài tham khảo do người dùng cung cấp ở mức cấu trúc, năng lượng và chất âm. Không yêu cầu chép giai điệu của tác phẩm tham khảo.
- Đầu ra là một yêu cầu sản xuất có thể chỉnh, bản đồ đoạn nhạc và tiêu chí nghe được cho hai vị trí. Khi đổi BPM hoặc độ dài, cập nhật mốc theo đơn vị gốc và cảnh báo liên kết ngoài phạm vi.

## v21.1 · Drum Programming và Groove

- Dùng cùng một bộ tiếng để so nhịp thẳng, swing, đảo phách, khoảng nghỉ, lực đánh và microtiming. Tách vị trí phát khỏi velocity. Cho solo kick, clap, hi-hat và nghe cùng toàn bộ phần đệm.
- Học viên tạo vòng 8 ô, thay một điểm nhấn và một chi tiết báo chuyển. Cho thử lỗi tiếng bị đúp ở mép vòng hoặc mất phách sau khoảng nghỉ. Chỉ vị trí theo ô, phách và bước. Không mặc định mọi cú lệch lưới là sai.
- Lưu hai phiên bản có thể chuyển qua lại. Thử ở BPM khác, xác nhận nhóm phách và điểm lặp không trôi. Hướng dẫn dựng lại trong Channel Rack hoặc Piano Roll.

## v21.2 · Bass và vùng trầm

- Cho nghe kick, bass riêng rồi ghép. Thử bass theo gốc, thế đảo, khoảng nghỉ, độ dài và thay đổi âm vực. Giữ nguyên nốt khi chỉ kiểm tương tác về thời gian.
- Đánh dấu chỗ chồng thời gian theo sự kiện khi có dữ liệu. Có thể đề xuất rút nốt, đổi nhịp hoặc thử ducking nếu phù hợp. Không kết luận có che lấp chỉ vì hai lớp cùng phát. Khi chỉ có stereo, giới hạn nhận xét ở điều đo hoặc nghe được.
- Đầu ra là hai phương án bass cho cùng 8 ô. Học viên chọn một, đánh dấu chỗ kick rõ hơn hoặc groove bị ảnh hưởng và tự áp dụng sang một đoạn khác.

## v21.3 · Melody, Harmony và Songwriting

- Nối Phòng phím, bài bậc, Viết câu và sổ sản phẩm. Chọn một mô-típ do học viên tạo. Thử lặp có biến đổi, câu hỏi–đáp, thay nhịp nhưng giữ hướng, rồi đổi cách đệm mà giữ giai điệu.
- Chỉ rõ nốt thuộc hợp âm, nốt ngoài hợp âm và vị trí chuyển bè khi dữ liệu cho phép. Cho giữ nốt tạo căng có chủ đích. Khi giả định giọng hoặc hợp âm chưa rõ, yêu cầu người học chọn ngữ cảnh trước khi phân tích.
- Đầu ra là hai phiên bản ý nhạc 16 ô. Khi so, cho nghe cả riêng giai điệu và toàn bộ phần đệm. Học viên ghi đặc điểm muốn giữ, khoảng dành cho giọng hát và lý do chọn bản.

## v21.4 · Chọn tiếng và thiết kế âm thanh

- Bổ sung bài thử cục bộ với cùng nốt và mức nghe tương đương. Thay từng yếu tố gồm dạng sóng, attack, decay, sustain, release, cutoff và cộng hưởng. Có nút giữ A, nghe B, đặt lại và dừng tiếng. Giới hạn mức phát, tránh thay âm lượng đột ngột.
- Dạy chọn âm theo vai trò bass, lớp nền, tiếng gảy hoặc âm dẫn. Cho thử trường hợp đuôi tiếng lấn nốt kế và attack khiến tiếng vào nghe chậm. Giải thích thao tác tương ứng trên nhạc cụ có sẵn trong FL Studio.
- Đầu ra là hai thiết lập do học viên lưu, kèm ví dụ nghe trong cùng đoạn và ghi chú về vai trò. Kiểm tra mở lại không đổi thông số. Phân biệt thiết lập trong web và preset của plugin FL.

## v21.5 · Từ loop đến bài hoàn chỉnh

- Kết nối bản 16 ô với Demo 60–90 giây và I08. Cho dựng bản đồ theo ô hoặc theo thời gian, chọn đoạn lặp, đoạn đối lập, điểm chuyển, khoảng nghỉ và điểm kết. Tên đoạn và độ dài linh hoạt theo yêu cầu.
- Cho so hai lần chuyển đoạn với cùng mức nghe. Một cách tăng năng lượng bằng thêm lớp, một cách tạo tương phản bằng bớt lớp ở đoạn trước. Học viên chủ động chọn. Đánh dấu nơi đang lặp nguyên để nghe lại, tránh phán xét phong cách tối giản.
- Đầu ra gồm demo phát được và phiên bản đầy đủ có mở, phát triển, kết. Đối chiếu thời lượng từ dữ liệu thật. Nếu dùng FL Studio cho phần dài, giữ liên kết giữa sơ đồ đoạn, bản xuất và nháp nguồn. Tải lại dự án phải nghe đúng đoạn đã đánh dấu.

## v21.6 · Mixing căn bản và ứng dụng

- Dùng lại các bài cân bằng, EQ, dynamics, không gian, mono và nghe phản biện. Trình tự mặc định là cân bằng bằng fader, kiểm tra pan và mono, tìm vấn đề nghe được rồi mới thử xử lý. Cho bỏ qua bước không cần thiết.
- Dạy ba ca thực hành bằng tín hiệu hoặc stem hợp lệ. Ca một có một lớp quá lớn. Ca hai có bass kéo dài che nhịp kick. Ca ba có đuôi vang làm mờ câu cuối. Học viên nghe A, dự đoán, thay một yếu tố và kiểm cả đoạn cần sửa lẫn đoạn đối chứng ở mức nghe tương đương. Nếu chỉ có WAV stereo, cho thử trên bài mẫu tách lớp rồi áp dụng trong DAW.
- Lưu bản mix A/B, mốc thay đổi, điều được cải thiện và tác dụng phụ. Nếu đo được peak, RMS, LUFS hoặc true peak, ghi đúng phương pháp và đơn vị. Không dùng peak mẫu để ghi nhãn true peak. Không áp một mức loudness hay preset cho mọi thể loại.

**Nghiệm thu C** — Từ cùng một sổ, hoàn thành yêu cầu ca sĩ đến bản mix A/B. Mở lại phiên đang làm, nghe lại đúng vị trí, quay về bản 16 ô gốc không bị ghi đè. Phần có thể đo được và phần do người học tự khai hiển thị riêng.

# Đợt D · Bàn giao và năng lực làm việc

## v21.7 · Mastering và kiểm tra bản giao

- Dạy phân biệt xử lý bản mix với chuẩn bị bản phát hành. So bản trước và sau xử lý ở mức nghe tương đương. Cho phép giữ bản cũ nếu bản mới chỉ lớn hơn hoặc gây tác dụng phụ.
- Yêu cầu định dạng lấy từ brief. Đọc lại tệp xuất để xác nhận thời lượng, số kênh, sample rate, bit depth khi định dạng hỗ trợ, đỉnh tín hiệu và khoảng im bất thường. Đoạn im có thể có chủ ý. Báo đúng trường không đo được.
- Hỗ trợ bản xuất web và bản từ DAW. Đổi nhãn mono thành stereo hoặc sao chép kênh không chứng minh có phối âm stereo. Nếu khách yêu cầu stereo hay stems mà công cụ web chưa hỗ trợ, hướng dẫn xuất trong FL, cho nhập lại và kiểm định dạng. Với stems, kiểm điểm bắt đầu, độ dài theo yêu cầu và tên file. Không giả định tổng stems luôn trùng bản master.
- Khi sửa tác phẩm sau khi đo, giữ kết quả cũ gắn đúng phiên bản và yêu cầu kiểm lại bản mới. Không tự ghi đè bản đã chọn giao.

## v21.8 · Ba tình huống theo thể loại

Triển khai ba bài thực hành có ràng buộc, hoạt động nghe và sản phẩm khác nhau. Dùng chung công cụ đã có, để từng bài yêu cầu một quyết định sản xuất mới. Các đặc điểm thể loại là gợi ý, không dùng làm luật chấm gu.

| Tình huống | Bài tập chính | Phản hồi khách hàng giả lập |
|---|---|---|
| Pop hoặc Ballad cho ca sĩ | Viết đệm, giữ khoảng cho giọng và tạo tương phản giữa hai phần | Làm rõ câu cuối đoạn đầu, giữ độ rộng ở điệp khúc |
| Hip-hop hoặc Trap cho rapper | Quan hệ kick–bass, khoảng nghỉ và nhịp của lớp hi-hat | Giảm mật độ ở một đoạn để lời dễ vào, giữ chuyển động |
| House hoặc EDM | Groove lặp, biến đổi năng lượng và đường bass | Làm rõ điểm trở lại sau khoảng nghỉ mà không chỉ tăng âm lượng |

Mỗi bài có bản giao riêng, mốc nghe trước và sau sửa, hai phương án, một lý do chọn và một bài áp dụng sang chất liệu mới. Cho người mới chọn một bài trước. Không yêu cầu hoàn thành cả ba mới được mở dự án tốt nghiệp.

## v21.9 · Dự án tốt nghiệp và portfolio

- Cho nhận một brief mới, xác định thông tin thiếu, ghi phạm vi, tạo bản đầu, nhận phản hồi giả lập, sửa, chốt và kiểm bản bàn giao. Bảo toàn các phiên bản A, B, C. Học viên có thể từ chối một sửa đổi nếu giải thích được ảnh hưởng đến mục tiêu.
- Rubric gồm đáp ứng brief, cấu trúc, ý nhạc, tương tác giữa các lớp, khả năng tự sửa, chất lượng kỹ thuật của tệp và cách giải thích cho khách. Mỗi mục có bằng chứng mở lại được cùng trạng thái phù hợp như chưa kiểm, cần sửa, có bằng chứng kỹ thuật, tự đánh giá hoặc người nghe đã nhận xét. Không suy diễn học viên đủ năng lực làm nghề chỉ từ test phần mềm.
- Xuất gói cục bộ theo yêu cầu gồm bản nghe, các file thực sự có, ghi chú bàn giao, danh mục phiên bản, nguồn tài nguyên và phạm vi được phép chia sẻ do học viên xác nhận. Cho xem trước danh sách file và kiểm tra mở lại trong thư mục sạch. Không gói khóa API, đường dẫn máy cá nhân, sổ riêng, file ngoài phạm vi hoặc tài nguyên chưa rõ quyền chia sẻ.
- Tạo trang portfolio riêng tư với sản phẩm người học chọn, vai trò, yêu cầu, hai mốc nghe, thay đổi sau phản hồi và bài học rút ra. Cho xem trước và xuất tại máy. Không tự đăng công khai, gửi file, liên hệ khách hay tạo nhận xét giả dưới danh nghĩa người thật.

# Nghiệm thu toàn bộ

Dùng các test hiện có làm mốc, thêm test tái hiện hành vi mới ở lớp thích hợp. Với luồng chính, dùng ứng dụng thật với máy chủ cục bộ và dữ liệu thử. Ghi rõ khi dùng đồng hồ giả, lỗi thiết bị giả lập hoặc thay thế kết nối. Không lấy kết quả ở commit trước làm kết quả của lần chạy này.

| Mã | Tình huống | Điều kiện cần quan sát |
|---|---|---|
| T01 | Làm hai đề chỉ đổi tên giọng, cùng công thức | Không ghi nhận đã dựng âm giai trên phím |
| T02 | Dựng bằng phím ở giọng mới, trong đó có phím đen | Có bằng chứng độc lập đúng loại, xin gợi ý không tính tự làm |
| T03 | So hai bản đệm bốn ô cùng nốt, một bản chỉ nhập clip cho hòa âm | Nhận diện chuyển hợp âm và bass nhất quán, không đòi nhập lại |
| T04 | Chuyển clip line, rhythm, thế đảo, nốt ngoài giọng, lưu, tải lại và hoàn tác | Giữ đúng nốt, thời điểm, trường độ và nguồn. Không nhân đôi lớp |
| T05 | Hai lượt đúng, thử sức sai, rồi đến hạn | Hạn ôn cũ được giữ. Một lượt ôn chính thức sai có bài bù và lịch mới |
| T06 | Hoãn, nghe lỗi, mở hai tab, gửi trùng và chuyển hồ sơ | Không trừ điểm sai, không trộn dữ liệu, không cộng chứng cứ hai lần |
| T07 | Tắt AI, chặn Internet bên ngoài, dùng bàn phím và không có MIDI | Vào học, luyện, lưu, mở lại, xuất và đọc lại WAV được. Không gọi dịch vụ AI |
| T08 | Thuộc lời giải mẫu rồi gặp giọng khác trong bài vòng quãng năm | Không hiện nốt đích trước khi thử, cho tự giải thích và so hai cách kết |
| T09 | Chuyển bản Foundation sang demo dài rồi sửa | Bản gốc còn nguyên. Mốc nghe đúng sau đổi BPM hoặc có cảnh báo cần đặt lại |
| T10 | Đổi swing, độ dài bass, âm sắc và thử hai cách chuyển đoạn | Mỗi lượt so khớp đoạn, đúng tham số, có thể hoàn tác và dừng tiếng |
| T11 | Cùng một đoạn có stems và chỉ có stereo | Chỉ cho thao tác và nhận xét phù hợp với dữ liệu thật |
| T12 | Đổi mix sau đo, nhập WAV cũ hoặc sai định dạng | Phát hiện sai phiên bản hoặc thiếu tiêu chí, giữ bản cũ và cho kiểm lại |
| T13 | Chọn từng brief thể loại, lưu rồi chuyển dự án | Giữ đúng yêu cầu, bản nộp, ghi chú và mốc phản hồi của từng dự án |
| T14 | Hoàn thành một vòng sửa cho ca sĩ, chọn lại B sau khi thử C | Gói xuất, portfolio và bản nghe đều trỏ về B. Không xóa C |
| T15 | Mở gói trong thư mục sạch và khôi phục bản sao v20.5 hai lần | File mở được, không phụ thuộc đường dẫn cũ, không lộ dữ liệu riêng, không nhân lượt học |
| T16 | PC 1280×720 và 1440×900, điều hướng bàn phím, quay lại bài bù | Thấy thao tác chính, focus đúng, dừng âm thanh cũ, trở lại đúng ô và phiên bản |

Chạy kiểm kê giáo trình, pytest liên quan, lint, kiểm kiểu, Vitest, build, đối chiếu API với kiểu dữ liệu frontend, Playwright và kiểm tra diff theo lệnh thật của repo. Chạy lại các nhóm bị ảnh hưởng sau lần sửa cuối. Kiểm tra hồi quy Bốn ô nhịp, Sáu chặng, Bản 16 ô, Demo, Phối cho ca sĩ, lịch ôn và sao lưu. Đếm các ca phân biệt, không cộng trùng các lần chạy lại. Ghi trạng thái từng ca là đạt, lỗi, kiểm một phần hoặc chưa chạy, cùng bằng chứng và giới hạn.

## Kiểm chứng với người học

Cập nhật phiếu thử hiện có cho 5 người mới. Tách quan sát lần đầu, lần ôn 48 giờ và lần ôn 7 ngày. Ghi thời gian tới thay đổi đầu tiên nghe được, số lần cần người chỉ, nơi bị kẹt, khả năng dựng ở giọng mới, tìm lại clip, lý do chọn A/B và mở lại bản giao. Có phiếu riêng cho người nghe nhận xét hai mốc trong sản phẩm. Để trống kết quả chưa quan sát. Không tự liên hệ người tham gia. Không khẳng định đã kiểm FL Studio, thiết bị vật lý, hiệu quả học dài hạn hay thu nhập khi chưa có bằng chứng.

## Báo cáo cuối

Báo bằng tiếng Việt. Nêu HEAD nền, thay đổi theo mốc, đường vào để tự thử, kết quả trước và sau của ba lỗi ban đầu, kết quả T01–T16, phần chạy trên dữ liệu giả lập và những gì còn phải xác minh. Nếu gặp trở ngại, hoàn thành các phần độc lập còn lại và ghi rõ ca tái hiện, nguyên nhân, việc tiếp tục đầu tiên. Không coi một mốc là hoàn thành chỉ vì đã thêm tệp, menu hoặc mẫu dữ liệu. Kết thúc tại v21.9, giữ nguyên AI.
