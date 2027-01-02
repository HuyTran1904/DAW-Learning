# DAW-Learning PC · Prompt triển khai v21.15–v21.19

Hãy trực tiếp nâng cấp DAW-Learning trong repository đang mở. Đọc hết prompt, kiểm tra phạm vi mã liên quan rồi triển khai lần lượt năm mốc dưới đây. Không viết báo cáo đánh giá tổng thể. Sau mỗi mốc, chạy kiểm thử, sửa lỗi phát sinh và tiếp tục. Nếu một chức năng đã có, kiểm tra hành vi, tái sử dụng và bổ sung phần thiếu. Không dừng ở đề xuất kiến trúc, tài liệu hoặc giao diện mẫu.

## Kết quả học viên cần làm được

Từ bản 16 ô của mình, học viên chọn một vấn đề cần sửa, xuất tài liệu thực hành sang FL Studio, làm việc trong DAW, nhập lại MIDI hoặc WAV và so đúng đoạn trước/sau. Học viên phải tự giải thích một quyết định, thử lại trên chất liệu khác rồi bàn giao bản đã chọn. Người chưa cài FL Studio vẫn luyện được trên web. Tiến độ cho thấy rõ phần nào đã làm trên web, phần nào có tệp trả về và phần nào do học viên tự khai.

**Tình huống xuyên suốt** — Một ca sĩ muốn điệp khúc bắt đầu rõ hơn ở ô 9 nhưng câu hát cuối ô 8 vẫn phải có khoảng thở. Học viên thử rút một nốt bass hoặc đổi điểm vào của lớp trống. Giữ A làm mốc, xuất B từ DAW, so ô 7–10 và dùng ô 3–4 làm đoạn đối chứng. Có thể chọn biến thể C hoặc quay lại A nếu thử nghiệm không hiệu quả. Với dự án có vị trí chuyển đoạn khác, để học viên chọn mốc thật.

## Ràng buộc và khởi động

- Repository https://github.com/HuyTran1904/DAW-Learning · nhánh nguồn `feature/project-learning-pc`. Người dùng đã push v21.10–v21.14. Xác định branch, HEAD và trạng thái Git thực tế. Dùng HEAD phù hợp đang mở. Không tự reset, ghi đè thay đổi chưa commit, push, merge, tag hoặc phát hành. Các số phiên bản chỉ dùng để chia việc.
- Đọc AGENTS.md áp dụng, README, TASKS và các tài liệu hiện có cho Foundation, Production và bàn giao v21. Ưu tiên `docs/LEARNING-DELIVERY-V21.md`, `docs/PRODUCTION-V21.md`, `docs/FOUNDATION-V20.md` nếu có. Nếu tên đã đổi, tìm theo luồng người dùng. Xác minh lệnh build và test từ repo.
- Lần theo luồng Hôm nay → Bản 16 ô → Sản xuất → nghe A/B → Góp ý → Bàn giao. Tìm bộ nhập và xuất MIDI, phân tích WAV, bộ phát, mô hình clip, phép đo, sổ phiên bản và sao lưu đang dùng. Giữ một nguồn dữ liệu cho thao tác phát, xuất và so sánh. Ưu tiên thư viện đã có, không tự viết lại bộ đọc MIDI nếu repo đã có giải pháp phù hợp.
- Giữ nguyên AI Coach, model, Gemini, RAG, khóa API, cơ chế đồng ý và chi phí. Các chức năng mới phải dùng được trên Windows PC sau cài đặt với AI tắt, không có khóa và không truy cập Internet bên ngoài. Không yêu cầu cài plugin thương mại. Không điều khiển FL Studio ngầm, không đọc định dạng FLP bằng phương pháp chưa được hỗ trợ. Tệp FLP nếu có chỉ là tài sản do học viên tự lưu.
- Chỉ dùng tệp người học chọn, bài tập kỹ thuật cơ bản tự soạn và âm thanh cục bộ có quyền sử dụng. Không tải nhạc thương mại, sao chép bài giảng hoặc tái tạo tác phẩm có bản quyền. Mọi tệp học tập ở máy người học. Không tự chia sẻ hay đăng portfolio.
- Tạo hồ sơ, thư viện và thư mục âm thanh thử riêng trước khi chạy. Giữ nguyên ID, URL cũ, lịch ôn, bản xuất, nhận xét và bản sao v21.14. Thử nâng cấp lặp lại trên bản sao. Không chạm vào thư viện thật.

## v21.15 · Đưa bài tập từ web sang FL Studio

Từ bản 16 ô và màn Sản xuất, thêm hành động “Thực hành trong FL Studio”. Học viên chọn bản nguồn, vùng ô, lớp cần sửa, mục tiêu và đoạn đối chứng. Mặc định dùng vị trí đang chọn. Cho nghe trước và tạo một gói thực hành cục bộ.

1. Gói gồm MIDI nhiều track khi có dữ liệu nốt, WAV tham chiếu được phép dùng, phiếu bài tập tiếng Việt và danh mục máy đọc được. Nếu chỉ có stereo, cung cấp bài nghe và sửa theo audio. Không dựng MIDI hoặc stem giả từ WAV.
2. MIDI dùng Standard MIDI File loại 1 cho xuất nhiều track. Giữ nhịp, tempo, độ phân giải thời gian, nốt, velocity, thời điểm bắt đầu và kết thúc, nốt chồng, độ lệch lưới, thế đảo và nốt ngoài giọng trong phạm vi định dạng hỗ trợ. Giữ khoảng nghỉ đầu và cuối của vùng xuất. Không nhân đôi nốt giữa clip và lưới. Có bảng gán track, kênh và tiếng trống để người học đối chiếu. Ghi rõ MIDI không mang theo âm sắc plugin và chuỗi hiệu ứng của DAW.
3. Với vùng trích giữa bài, lưu cả tọa độ trong tác phẩm và mốc cục bộ của vùng. Quy định rõ xử lý nốt đi qua ranh giới, tempo trước điểm cắt và phần đuôi. Không đổi vị trí âm nhạc trên bản nguồn. Nếu định dạng nào chưa hỗ trợ, cảnh báo trước khi xuất và giữ tệp gốc.
4. Danh mục liên kết ID hồ sơ ở dạng nội bộ khi cần, dự án, phiên bản nguồn, lần xuất, phạm vi, đơn vị thời gian, track, mã kiểm tra nội dung và thông số kỹ thuật. Dùng ID không chứa tên riêng, đường dẫn máy hoặc bí mật. Phân biệt gói luyện tập với gói gửi khách.
5. Đọc lại tệp vừa tạo bằng bộ phân tích trước khi báo xuất thành công. Thử dựng lại MIDI qua đường đọc độc lập hoặc fixture chuẩn có kết quả kỳ vọng viết tay. Giữ bản nguồn bất biến.

**Bài đầu cho người mới** — Chỉ yêu cầu xuất lớp bass của bốn ô, chọn tiếng trong DAW, tìm đúng vị trí, đổi độ dài một nốt, xuất lại và nghe. Màn hình hướng dẫn hiện một thao tác mỗi lần, có “Tôi không nghe thấy gì”, “Nốt vào sai chỗ” và “Quay lại bài”. Không bắt hoàn thành khóa MIDI trước khi dùng.

## v21.16 · Nhập lại bản sửa và thấy chính xác điều đã thay đổi

Thêm “Nhập bản đã sửa” trên đúng lần xuất. Cho chọn MIDI, WAV hoặc cả hai. Giữ tệp gốc và tạo phiên bản mới. Nhập cùng nội dung hai lần phải cảnh báo và cho mở bản đã có. Không làm mất phiên bản khác chỉ vì trùng tên file.

- Đọc MIDI loại 0 và 1 trong phạm vi thư viện hỗ trợ. Chuẩn hóa theo vị trí âm nhạc trước khi so. Không so số tick thô giữa hai tệp có PPQ khác. Xử lý đúng note-on có velocity bằng 0, nốt lặp, nhiều kênh, đổi tên hoặc đảo thứ tự track. Khi ghép track không chắc chắn, cho người học ánh xạ thủ công và nghe từng lớp.
- Hiển thị thêm nốt, xóa nốt, dịch thời điểm, đổi cao độ, thay trường độ và velocity. Ghép một-một để tránh dùng một nốt đích cho hai nốt nguồn. Phân biệt dịch cả đoạn do điểm bắt đầu với chỉnh từng nốt. Hiển thị mức dung sai, điểm chưa chắc chắn và lựa chọn xem thay đổi nhỏ. Không tự lượng tử hóa mất groove.
- Với WAV, cho nghe cùng đoạn và chỉnh điểm căn thủ công. Nêu riêng thay đổi BPM, khoảng im đầu, đuôi hiệu ứng, sample rate và số kênh. Không tự suy ra nốt MIDI, stem riêng, plugin hoặc người đã thực hiện thao tác từ một bản stereo.
- Có chế độ nghe A, B, chuyển nhanh ở cùng vị trí, lặp vùng, solo khi có lớp riêng và so mức nghe tương đương bằng công cụ đang có. Lưu riêng điều chỉnh phục vụ nghe. Không sửa mức của tệp nguồn. Báo khi không đủ điều kiện để so tin cậy.
- Mỗi nhận xét mở được đúng ô hoặc giây. Khi bản B ngắn hơn A, mốc vượt phạm vi phải chờ căn lại. Khi B đổi tempo, mốc theo ô đi theo bản đồ tempo, mốc theo giây giữ đơn vị gốc. Đổi file làm mất hiệu lực phép đo gắn file cũ, vẫn giữ lịch sử.
- Trước khi lưu, cho chọn cách hiểu “Đây là chỉnh sửa có chủ ý”, “Tôi muốn thử lại” hoặc “Chưa xác định”. Chỉ tiêu kỹ thuật đã biết đáp án mới chấm tự động. “Có tệp trả về” không đủ để kết luận đã dùng FL Studio hay tự làm độc lập.

**Ca kiểm thử bắt buộc** — A có độ phân giải 480 tick mỗi phách, B có 960. Cùng điểm vào ba phần tư phách lần lượt là 360 và 720 tick. Không được báo dịch nhịp. Khi giảm độ dài đúng một nốt bass một phần tư phách và giữ phần còn lại, chỉ báo một thay đổi trường độ. Với nhịp 4/4, tempo cố định 96 BPM, không có khoảng đếm vào, đầu ô 9 là giây 20 tính từ đầu ô 1. Khi trích ô 7–10, đầu ô 9 nằm ở giây 5 của đoạn trích.

## v21.17 · Sáu buổi thực hành trong DAW

Nối bài hiện có vào một chuỗi có thể học từng buổi hoặc liên tục. Mỗi buổi có mục tiêu nghe, dự đoán trước khi thử, ví dụ gốc, các bước làm trong FL Studio, bài tự làm trên chất liệu khác, lỗi thường gặp, gợi ý giảm dần và nút nộp đúng phiên bản. Đối chiếu hướng dẫn phụ thuộc phiên bản với tài liệu Image-Line chính thức nếu có quyền truy cập. Khi chưa kiểm chứng, tránh bịa tên menu hoặc phím tắt. Học liệu chính vẫn đọc được ngoại tuyến.

| Buổi | Hoạt động | Bằng chứng cần lưu |
|---|---|---|
| 1. Mở đúng đoạn | Chọn tempo, gán tiếng, nghe và tìm ô bắt đầu | Kiểm mốc đầu/cuối, hướng dẫn sửa khi lệch hoặc im tiếng |
| 2. Groove | Giữ nhịp chính, thay lực một cú và dời một cú khác | So đúng velocity và vị trí khi có MIDI. Nghe lại ở tempo mới |
| 3. Kick và bass | Rút đuôi bass ở cuối ô 8, giữ nguyên đoạn đối chứng | Nghe riêng và ghép, chỉ ra điều thay đổi và tác dụng phụ |
| 4. Hòa âm và câu hát | Đổi thế đảo để chừa chỗ cho câu dẫn, giữ giai điệu | Đối chiếu bass, nốt chung và thay đổi bè nếu có dữ liệu |
| 5. Bố cục và mix | Làm rõ ô 9 bằng thay đổi lớp hoặc khoảng nghỉ | Hai vùng nghe A/B, ghi lựa chọn và lý do giữ hoặc bỏ bản sửa |
| 6. Xuất và bàn giao | Xuất bản nghe và các lớp được yêu cầu, nhập lại và kiểm trên dự án sạch | Tệp, mốc, phiên bản, giới hạn và ghi chú cho người nhận |

Mỗi buổi có hai lối. “Làm trên web” dùng công cụ sẵn có và lưu nguồn web. “Làm trong DAW” cho xuất, quay lại, ghép tệp và kiểm tra. Không bắt người dùng nộp MIDI cho bài chỉ cần audio. Khi chưa có giọng thật, dùng lớp dẫn làm mốc và đánh dấu phần vocal thật chưa kiểm. Người có kinh nghiệm có thể dùng tệp của mình và bỏ qua mẫu.

Tích hợp vào Hôm nay. Buổi 10 phút chỉ tập một lỗi. Buổi 25 phút thêm so A/B. Buổi 45 phút có thể làm trọn một vòng xuất, sửa, nhập lại. Cho dừng giữa buổi và mở đúng lần xuất chưa nộp sau khi đóng trình duyệt.

## v21.18 · Thực hành mix với stem và nghe thử ẩn tên

Dùng lại phòng nghe, bộ phân tích và tính năng góp ý hiện có. Cho chọn nguồn cùng phiên bản, gán lớp, nghe riêng, ghép lại, tắt một lớp, chuyển mono khi phù hợp, lặp vùng và hoàn tác. Trước khi ghép, kiểm tra cùng gốc thời gian, độ dài, sample rate và số kênh. Khoảng nghỉ hoặc đuôi vang khác nhau là điều cần kiểm tra, không tự cắt tệp. Nếu thiếu stem, ghi rõ lớp vắng và cho tiếp tục phần còn đo được.

Tạo bốn bài có lỗi được chủ động cài trong dữ liệu luyện cục bộ và một bản đối chứng không thay đổi. Dùng âm thanh thử được phép dùng hoặc tín hiệu kỹ thuật cơ bản. Dữ liệu kiểm thử không trộn vào thư viện học viên.

1. **Cân bằng** — Đổi mức một lớp trong đoạn ngắn. Học viên chọn lớp và mốc, thử sửa bằng fader trước khi dùng hiệu ứng.
2. **Khoảng trống cho kick** — So hai đuôi bass khi giữ điểm vào. Cho nghe cùng trống. Nêu riêng chồng thời gian và nhận xét cảm âm.
3. **Độ rõ của câu dẫn** — So hai mức đuôi vang khi giữ nguồn khô. Kiểm một câu cần rõ và một câu cần rộng. Chấp nhận giữ bản cũ có lý do.
4. **Nghe mono** — Dùng cặp tín hiệu stereo thử có thành phần suy giảm khi cộng mono và một cặp đối chứng. Dạy bật tắt mono ở mức nghe phù hợp. Không kết luận mọi thay đổi khi gộp mono đều cần sửa.

Ở lượt kiểm tra, ẩn tên tệp, dạng sóng hoặc chỉ báo nào trực tiếp lộ đáp án của nhiệm vụ. Giữ nhãn A/B, điều khiển và mô tả truy cập được. Cố định thứ tự trong cùng một lượt kể cả khi tải lại. Đảo thứ tự có thể tái lập giữa các lượt. Bài kiểm mức âm không được tự cân mất chính chênh lệch dùng làm đề. Các bài khác kiểm soát chênh lệch âm lượng ngoài ý muốn khi có thể. Có lựa chọn “Không nghe thấy khác biệt” và “Thiết bị có vấn đề”. Không suy ra khả năng nghe từ sự kiện phát xong.

Sau khi trả lời, cho xem lỗi đã cài, nghe lại vùng đúng và thử trên dự án cá nhân. Tách khả năng phát hiện lỗi đã biết, tự sửa và lựa chọn nghệ thuật. Với nguồn của người dùng, không gán đáp án giả. Không sử dụng mức âm lớn hơn làm bằng chứng bản phối tốt hơn.

## v21.19 · Bài nhận việc độc lập và sổ bằng chứng kỹ năng

Kết nối ba brief thể loại, bản 15/30 giây, vòng góp ý và portfolio hiện có. Thêm một đề nhận việc mới có thay đổi giữa chừng. Người học chọn một dự án cá nhân hoặc nguồn luyện hợp lệ và tự lập kế hoạch. Không hiện từng bước mẫu ở lần thử độc lập. Khi xin giúp, chuyển đúng phần đó sang trạng thái có hỗ trợ và giữ nguyên kết quả độc lập của kỹ năng khác.

**Brief** — Khách cần một đoạn đệm dài 30 giây cho video và bản rút gọn 15 giây. Sau khi nhận bản đầu, khách dời điểm vào lời đọc sớm hơn một giây, muốn giữ nguyên điểm kết và xin thêm bản không có lớp giai điệu dẫn. Học viên phải xác định phần nào nằm trong yêu cầu ban đầu, phần nào cần xác nhận thêm, chọn bản sửa và kiểm cả hai thời lượng. Nếu chỉ có stereo và không có nguồn tách lớp, học viên phải có cách ghi “Cần xin project hoặc stem” thay vì nộp file đổi tên như đã bỏ được giai điệu.

- Cho ghi phạm vi, sản phẩm giao, hạn dự kiến, số lượt sửa, câu hỏi cần làm rõ và thời gian thực tế tự khai. Giữ riêng yêu cầu ban đầu với thay đổi sau đó. Không tự gửi thông tin ra ngoài.
- Mỗi đề có ít nhất một biến thể độc lập đổi vị trí lời đọc hoặc điều kiện bàn giao. Tạo được một lượt mới mà không xóa bản đã nộp. Cho quay lại B sau khi thử C. Bản nghe, gói giao và portfolio phải cùng trỏ vào B nếu B được chọn.
- Gói giao gồm đúng các tệp đã chọn, danh mục phiên bản và ghi chú ngắn cho người nhận. Mở thử từ thư mục sạch, kiểm thông số đọc từ tệp, khả năng phát và đúng phiên bản. Không tự đóng gói source, MIDI, stem, ghi chú riêng hoặc file tham khảo khi chưa được chọn và xác nhận phạm vi chia sẻ.
- Trong màn tiến độ hiện có, cho mở bằng chứng của từng kỹ năng từ lượt gốc, phiên bản, vùng nghe, biến đổi đo được và mức trợ giúp. Phân biệt đã xem, làm có hướng dẫn, tự làm, vận dụng trên dự án mới và ôn lại. Bằng chứng quá cũ hoặc tệp bị thay thế phải liên kết với đúng phiên bản, không biến mất.
- Buổi sau cho một nhiệm vụ ngắn ở kỹ năng còn yếu. Giữ lịch ôn 48 giờ và 7 ngày đã có. Sai khi luyện nâng cao không xóa mức cơ bản. Khi chưa có nguồn cần thiết hoặc lỗi thiết bị, giữ nháp và không trừ điểm. Không dùng số lượt bấm hoặc độ dài lời giải thích để kết luận người học sẵn sàng làm nghề.
- Cập nhật phiếu thử cho người học thật với hai nhóm, mới hoàn toàn và đã biết DAW. Ghi xem họ có tự xuất, nhập lại đúng bản, phát hiện điểm khác, tự sửa và bàn giao được hay không. Kết quả chưa quan sát để trống. Không tự tạo phản hồi người dùng.

## Nghiệm thu kỹ thuật

Thêm test ở lớp thích hợp trước hoặc cùng lúc sửa. Với giao diện, chạy đường dùng chính trên bản dựng PC và backend cục bộ thật. Dùng fixture có kết quả kỳ vọng độc lập. Không dùng cùng một hàm để vừa tạo đáp án vừa xác nhận nó đúng.

| Mã | Ca thử | Kết quả bắt buộc |
|---|---|---|
| T01 | Hồ sơ trắng, không API key, chặn mạng ngoài, không MIDI vật lý | Hoàn thành bài đầu trên web và lưu. Không phát sinh yêu cầu AI |
| T02 | Nguồn 16 ô có khoảng nghỉ, nốt lệch lưới, nốt chồng, thế đảo và clip | Xuất rồi đọc lại đúng sự kiện, không mất nốt, không ghi đè nguồn |
| T03 | Cùng vị trí ở 480 và 960 PPQ, track đổi thứ tự | Không báo lệch giả. Chỉ yêu cầu ánh xạ khi mơ hồ |
| T04 | Rút một nốt, dịch một cú, đổi velocity và xóa một nốt ở bốn ca riêng | Báo đúng loại, vị trí và số thay đổi, không đếm đôi |
| T05 | Cắt ô 7–10, có nốt bắc qua biên, tempo cố định rồi thử đổi tempo giữa bài | Mốc nguồn và mốc vùng đúng hoặc báo rõ phạm vi chưa hỗ trợ trước khi xuất |
| T06 | Tệp MIDI hỏng, định dạng chưa hỗ trợ, tệp rỗng hoặc không có nốt | Thông báo có cách khắc phục, không mất nháp hoặc tạo bằng chứng giả |
| T07 | Hai tệp cùng tên khác nội dung, nhập lại cùng tệp, hai sổ khác nhau | Đúng phiên bản, không trộn dự án hoặc nhân lượt nộp |
| T08 | Chỉ có stereo, thiếu stem, stem lệch điểm đầu | Không đưa ra kết luận về lớp không đo được. Căn thủ công và nghe lại được |
| T09 | Nghe ẩn tên, tải lại, dừng giữa chừng, thiết bị lỗi và cặp đối chứng | Không đổi đáp án giữa lượt, không lộ đáp án, không chấm lỗi thiết bị |
| T10 | Đổi BPM hoặc rút 30 xuống 15 giây, mốc cũ ở giây 22 | Giữ mốc gốc và yêu cầu căn lại. Không chuyển nhầm nhận xét |
| T11 | A → B → C → chọn B, còn yêu cầu xin thêm stem | Bản giao đúng B và yêu cầu còn mở không bị tự đánh dấu xong |
| T12 | Mở gói giao trong thư mục sạch và phục hồi sổ v21.14 hai lần | Đúng nội dung, không lộ nguồn riêng, không nhân lịch sử hoặc mất liên kết |
| T13 | Đồng hồ giả ở trước, đúng và sau 48 giờ và 7 ngày | Gợi đúng kỹ năng, bảo toàn bằng chứng, không nhân lịch khi gửi lại |
| T14 | 1280×720 và 1440×900, bàn phím, đổi trang, rời dự án khi đang phát | Không kẹt focus, dừng tiếng cũ, quay lại đúng đoạn, không phát tự động |
| T15 | Thử quy trình thật trên Windows có FL Studio khi môi trường cho phép | Ghi phiên bản DAW, tệp xuất, thao tác, kết quả. Nếu không có FL, đánh dấu chưa chạy và cung cấp phiếu kiểm thủ công |

Dùng lệnh hiện hành của repository cho kiểm kê giáo trình, pytest, lint, kiểm kiểu, Vitest, build, đồng bộ API và Playwright. Kiểm thử hồi quy Hôm nay, Nhạc lý từ đầu, Sáu chặng, 16 ô, Demo, Sản xuất, góp ý, bản giao, portfolio, sao lưu và khôi phục. Chạy lại nhóm bị ảnh hưởng sau lần sửa cuối. Không cộng trùng số ca.

## Bàn giao từng mốc

Cập nhật ngắn gọn `docs/DAW-PRACTICE-V21.md` với HEAD nền, màn hình đã nối, file chính, lệnh và kết quả kiểm thử, điều kiện thử lại và phần còn chặn. Khi tiếp tục sau phiên bị ngắt, đọc file này cùng diff thực tế và tiếp tục từ ca còn thiếu. Nếu không có FL Studio, tiếp tục hoàn thành chức năng nhập xuất, kiểm chứng bằng tệp thử độc lập và chạy toàn bộ luồng web. Không dùng kết quả đó để tuyên bố đã kiểm chứng FL Studio thật.

Khi hoàn tất, chỉ báo phần đã triển khai, đường vào để thử trong 5 phút, kết quả T01–T15 và giới hạn chưa xác minh. Tách test tự động, kiểm thủ công trong DAW và kết quả học viên thật. Không viết bài đánh giá dự án, không triển khai v22 và không nâng cấp AI.
