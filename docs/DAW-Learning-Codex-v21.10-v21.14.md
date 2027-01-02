# DAW-Learning PC · Prompt nâng cấp v21.10–v21.14

Hãy triển khai trực tiếp trong repository đang mở. Đọc hết yêu cầu rồi bắt tay vào sửa mã, nội dung học, giao diện và kiểm thử. Làm lần lượt năm mốc bên dưới, hoàn tất từng mốc rồi tự tiếp tục. Bỏ qua báo cáo đánh giá tổng thể và chấm điểm dự án. Nếu chức năng đã có, xác minh bằng test, nối vào hành trình học và chỉ bổ sung phần còn thiếu.

## Đích đến

Một học viên hoàn toàn mới biết việc cần làm ngay hôm nay, tự làm lại trên đề khác sau khi tắt hướng dẫn và biết mình cần ôn gì. Một học viên đã có bản phối làm được việc cụ thể mà khách hàng yêu cầu, chẳng hạn rút bản demo xuống 30 giây, làm thêm một bản 15 giây, nhận góp ý tại một mốc nghe, sửa đúng chỗ và giao đúng phiên bản. Chuyển sang máy khác vẫn có thể mở và nghe lại dự án nếu đã mang theo đủ tài nguyên.

**Giữ nguyên AI hiện có.** Không đổi Coach, model, RAG, prompt AI, khóa API hoặc cơ chế chia sẻ dữ liệu. Mọi luồng mới chạy ngoại tuyến sau cài đặt. Tận dụng bộ phát, công cụ dựng nhạc, thư viện bài học, lịch ôn và xuất bản giao sẵn có. Không thêm dịch vụ ngoài, đồng bộ đám mây hoặc tài khoản bắt buộc. Không đăng sản phẩm hoặc gửi tin cho bất kỳ ai. Dùng tệp học viên tự chọn và học liệu cục bộ có quyền sử dụng.

## Phạm vi và dữ liệu

- Repo https://github.com/HuyTran1904/DAW-Learning · nhánh tham chiếu `feature/project-learning-pc` · mốc nguồn `10d25f6afe1742890c4ed678a7182f4ce71ce0f9`. Làm trên HEAD phù hợp hiện tại. Các số phiên bản chỉ đặt tên chặng. Không reset về mốc tham chiếu, tự push, merge, tag hay phát hành.
- Đọc AGENTS.md có hiệu lực, README, `docs/PRODUCTION-V21.md`, `docs/FOUNDATION-V20.md`, `docs/FOUNDATION-PILOT.md` và lệnh kiểm thử thật. Xác định đúng thành phần đang phục vụ Hôm nay, Nhạc lý từ đầu, Nền tảng, Sản xuất, quản lý sổ, phân tích WAV, so A/B, bàn giao và portfolio. Nếu tên file thay đổi, tìm theo hành vi. Giữ ID bài và đường dẫn cũ.
- Dùng thư viện thử và tệp âm thanh thử riêng. Không đụng vào dữ liệu học viên thật. Giữ thay đổi chưa commit của người dùng. Hỗ trợ dữ liệu v21.9, cả bản sao chỉ có thông số và kết quả đo. Mọi nâng cấp dữ liệu phải chạy lặp lại an toàn trên bản sao. Không tự biến lượt học cũ thành chứng nhận mới.
- Viết giao diện bằng tiếng Việt. Dùng từ tiếng Anh khi cần tìm đúng lệnh trong FL Studio. Từ một hành động chính, mở thêm chi tiết khi học viên cần. Không tạo thêm một trang chủ, bộ chấm hoặc hệ thống lưu tiến độ song song.

## v21.10 · Mỗi ngày biết phải học gì và quay lại đúng chỗ

Nâng cấp Hôm nay thành nơi bắt đầu một buổi học cụ thể. Người mới có thể vào ngay bài đầu với một thao tác. Người quay lại có thể tiếp tục nháp. Không bắt người có kinh nghiệm học lại các phần đã biết.

1. Cho chọn quỹ thời gian 10, 25 hoặc 45 phút, thay đổi được trong buổi. Đây là thời lượng gợi ý, không tự đóng bài. Hiển thị một mục tiêu nghe được, việc cần làm tiếp và dự kiến sản phẩm lưu lại. Ví dụ “Trong 10 phút, nghe hai vòng trống rồi tự tìm phách có tiếng vỗ bị lệch”.
2. Tận dụng hồ sơ hiện có. Chỉ hỏi thêm dữ liệu còn thiếu. Có bốn lối vào gồm chưa biết nhạc, biết DAW nhưng yếu nhạc lý, biết nhạc nhưng mới dùng DAW và đã có bản cần hoàn thiện. Cho đi thẳng vào thư viện hoặc dự án đang làm.
3. Chọn việc theo thứ tự có thể giải thích. Tôn trọng mục tiêu người dùng vừa chọn, ưu tiên khôi phục nháp đang dở, sau đó xét bài ôn đến hạn, lỗi lặp lại có bằng chứng và kỹ năng tiếp theo của sản phẩm. Khi đang làm dự án mà có bài ôn, gợi ý ôn ngắn tại đúng đoạn liên quan. Cho hoãn hoặc đổi việc mà không mất dữ liệu.
4. Lưu hồ sơ, sổ, phiên bản, bài, bước, ô hoặc mốc nghe, phần đã nghe và mức gợi ý. Khi mở lại, trở về đúng chỗ, không tự phát âm thanh. Nếu phiên bản gốc thay đổi, thông báo và cho mở phiên đã lưu hoặc tạo bản tiếp tục. Không lặng lẽ nhảy sang sổ gần nhất.
5. Cuối buổi, tóm tắt bằng sản phẩm thật. Cho nghe trước/sau, chỉ một điểm đã tự làm được, một điểm cần ôn và nút quay lại. Nếu chưa có bằng chứng, ghi rõ phần chưa thử.

**Nghiệm thu** — Trên hồ sơ trắng, người học chọn 10 phút, tạo một thay đổi trên bốn ô, lưu, đóng rồi mở lại. Trên hồ sơ khác có hai sổ và bài ôn quá hạn, kiểm tra tiếp tục đúng sổ, đúng ô và đúng phiên bản khi quay về từ bài bổ trợ.

## v21.11 · Tự làm trên chất liệu mới và sửa đúng nguyên nhân

Nối các kỹ năng đã có thành sáu bài thử ngắn. Mỗi bài có một lượt làm theo, một lượt tự làm trên dữ liệu chưa xem và một lượt vận dụng vào dự án. Tái sử dụng cơ chế bài mới, trợ giúp, ôn 48 giờ và 7 ngày. Không buộc học viên làm đủ sáu bài trước khi được học tiếp.

| Kỹ năng | Yêu cầu độc lập | Phản hồi khi vướng |
|---|---|---|
| Nhịp | Nghe mẫu ở tempo mới, chỉ đúng chỗ nghỉ rồi dựng lại trên lưới | Phân biệt đếm sai phách, đúng đầu nốt nhưng sai độ dài và nhầm nhóm phách |
| Giọng | Từ âm chủ mới, chọn nốt trên phím rồi tìm một bậc đang lệch | Cho nghe từ bước lệch đầu tiên. Tách nhớ công thức khỏi chọn phím |
| Hòa âm | Dựng hợp âm theo bậc, chọn thế đảo và giữ nốt chung theo đề | Chỉ rõ đang sai thành phần, nốt trầm hay giữ sai quãng tám |
| Giai điệu | Tạo câu đáp, giữ một đặc điểm của mô-típ và thay một đặc điểm khác | Cho nghe chậm hai vế. Phân biệt điều đo được và ý đồ người viết |
| Bố cục | Tạo tương phản ở điểm chuyển khi giữ nguyên mức nghe | Cho so hai phía của mốc và thử thay mật độ, âm vực hoặc khoảng nghỉ |
| Mix và xuất | Tìm một lỗi đã biết trong dữ liệu thử, sửa và nạp đúng WAV mới | Phân biệt sai tệp, sai mốc, sai định dạng và lựa chọn cảm âm |

- Dùng ví dụ có lời giải rõ với bài kỹ thuật. Cho nhiều đáp án nếu cùng thỏa đề. Không chấm cảm xúc hoặc gu thẩm mỹ bằng điểm máy. Khi thiếu dữ liệu, ghi “Chưa đủ bằng chứng”.
- Mỗi lỗi có một đoạn cần nghe, một gợi ý nhỏ, một thao tác thử và một đề tương đương để xác nhận. Sau hai lần vướng cùng nguyên nhân ở hai nội dung khác nhau, gợi đúng bài ngắn và quay lại đúng đoạn. Không bắt học lại cả chương.
- Chỉ cấp bằng chứng tự làm cho đúng kỹ năng và mức hỗ trợ. Đổi seed hoặc tên giọng mà thao tác và đáp án thực chất giống nhau không được tính hai lần. Luyện khó hơn không xóa lịch đang có. Một lượt xem mẫu hoặc sửa theo lời giải không được tính là lượt độc lập.
- Nút “Vì sao mình học bài này?” mở được căn cứ thật. Ví dụ “Hai lần bạn đặt đúng phách nhưng giữ nốt dài hơn mẫu. Hôm nay chỉ luyện trường độ.” Không suy diễn khi sự kiện là lỗi thiết bị, mất mạng cục bộ hoặc chưa nghe xong.
- Nghiệm thu bằng một hồ sơ nhớ công thức nhưng chọn sai phím, một hồ sơ đúng lý thuyết nhưng chưa nghe ra, và một hồ sơ nghe tốt nhưng thiếu thao tác FL. Ba hồ sơ phải nhận bước tiếp theo phù hợp với bằng chứng của mình.

## v21.12 · Mang dự án sang máy khác và tìm lại WAV, stem

Giữ nguyên tùy chọn sao lưu sổ nhẹ. Thêm lựa chọn “Mang dự án kèm âm thanh” tại dự án đang mở. Phân biệt rõ bản sao học tập đầy đủ với gói chỉ dành cho người nhận sản phẩm.

1. Trước khi xuất, liệt kê bản nhạc, phiên bản, WAV, stem, tệp tham chiếu và đoạn A/B mà dự án cần. Hiện dung lượng, tệp đã tìm thấy, tệp thiếu và tệp bị loại. Cho chọn từng tài nguyên, tắt mặc định với nguồn chưa được phép mang theo. Không quét hoặc đóng gói cả thư mục máy.
2. Tạo danh mục có phiên bản dữ liệu, ID ổn định, đường dẫn tương đối, vai trò, phiên bản nguồn, kích thước và mã kiểm tra nội dung bằng thư viện chuẩn. Khử trùng theo nội dung. Giữ quan hệ khi một tệp dùng ở nhiều phiên bản. Hai tệp cùng tên khác nội dung phải tách biệt.
3. Với sổ cũ thiếu file, cho chọn lại file hoặc thư mục do người dùng chỉ định. Đối chiếu định danh đã có. Nếu chỉ trùng tên và thời lượng thì cho nghe thử, xác nhận thủ công, ghi nguồn mới và đo lại khi cần. Không báo khớp tuyệt đối khi thiếu căn cứ.
4. Khi nhập gói, kiểm tra cấu trúc, phiên bản, dung lượng giải nén và đường dẫn trước khi ghi. Từ chối đường dẫn thoát thư mục đích, liên kết tượng trưng và mục xung đột. Dùng vùng tạm, có thể hủy và dọn sạch khi lỗi. Không ghi đè dự án cũ. Mặc định nhập thành bản sao khi trùng ID.
5. Khi đổi một stem hoặc WAV gốc, giữ kết quả từng thuộc phiên bản cũ và đánh dấu các phép đo, so sánh, nhận xét liên quan cần xác nhận lại. Không làm mất nhận xét. Giữ được mốc theo giây và theo ô nhịp với đơn vị gốc.
6. Với tệp lớn, xử lý theo luồng khi có thể, có tiến độ và hủy. Gói xuất để giao khách chỉ gồm các mục người dùng chọn cho người nhận. Loại khóa, thư mục tuyệt đối, nhật ký cá nhân, lịch học, dự án khác và nguồn ngoài phạm vi.

**Nghiệm thu** — Xuất sổ thử có hai tệp cùng tên khác nội dung, một stem dùng chung và một nguồn thiếu. Nhập vào thư viện sạch khi thư mục nguồn không còn truy cập được. Nghe đúng A/B với tài nguyên đã mang theo, liên kết lại nguồn thiếu, mở lại sau khởi động. Thử tệp không khớp, nhập hai lần và hủy giữa chừng. Không làm hỏng dữ liệu đích. Tách kết quả thử bằng thư mục sạch và kết quả thực trên hai máy.

## v21.13 · Nhận phản hồi theo mốc nghe và sửa đúng phiên bản

Nối bộ nghe A/B, sổ dự án và luồng bàn giao. Học viên tự thực hiện được một vòng góp ý trên máy. Không cần tài khoản hoặc gửi file qua dịch vụ bên ngoài.

- Tạo “Bản nghe góp ý” từ phiên bản được chọn. Cho nghe toàn bài, đánh dấu một điểm hoặc một đoạn, ghi điều nghe thấy và mong muốn. Có tùy chọn ẩn tên A/B cho đến khi chốt nhận xét. Nêu rõ khi không thể cân mức tin cậy. Mọi điều chỉnh mức chỉ phục vụ nghe so sánh.
- Phân biệt tự nhận xét, nhận xét mô phỏng và nhận xét do người khác nhập. Cho người nghe điền tại máy hoặc xuất và nhập phiếu phản hồi cục bộ có định danh dự án, phiên bản, tệp, đơn vị thời gian và mã nhận xét. Không yêu cầu thông tin định danh cá nhân. Không tự gán “khách đã duyệt”.
- Nhấn nhận xét để phát từ trước mốc, lặp vùng và chuyển A/B đúng vị trí. Khi rút bản 30 giây xuống 15 giây, không tự áp mốc giây thứ 22 của bản dài vào bản ngắn. Giữ mốc gốc, cho chọn lại vị trí và đánh dấu chưa đối chiếu. Nếu nguồn lệch điểm bắt đầu, cho căn mốc thủ công hoặc nghe riêng.
- Học viên chọn xử lý, giữ nguyên có lý do, cần hỏi lại hoặc ngoài phạm vi. Mỗi quyết định liên kết được với bản trước, bản sau và một đoạn đối chứng. Tách “đã sửa” khỏi “đã nghe kiểm lại” và “người nghe đã xác nhận”.
- Cho nhập lại cùng phiếu mà không nhân đôi nhận xét. Khi hai người cùng sửa một ghi chú, giữ được cả hai nội dung và cho người dùng chọn. Render ghi chú dưới dạng văn bản an toàn.
- Sau khi tạo C, học viên vẫn chọn được B để giao. Bản nghe, danh mục gói, màn xác nhận và portfolio phải cùng trỏ vào đúng B. Không tự lấy phiên mới nhất làm bản giao.

**Nghiệm thu** — Trên bản A có hai yêu cầu. B xử lý yêu cầu đầu. C xử lý yêu cầu sau nhưng làm hỏng vị trí đầu. Người học chọn B, ghi yêu cầu còn mở rồi xuất gói nháp. Ứng dụng không âm thầm chuyển yêu cầu còn mở sang đã duyệt.

## v21.14 · Bài thực hành nghề nghiệp với giới hạn thời lượng thật

Tạo một bài thực hành có thể bắt đầu từ demo v21.9, từ tệp do học viên chọn hoặc từ project trống. Dùng lại Sản xuất và portfolio hiện có. Lưu riêng phiên bản đầu vào và từng bản rút gọn. Không yêu cầu có FL Studio để học phần nghe, chọn đoạn, sửa mốc và kiểm tra file.

### Brief mô phỏng

Một nhãn hàng cần hai bản nhạc nền cho video giới thiệu sản phẩm. Bản chính dài 30 giây, bản ngắn 15 giây. Phần mở cần nhận ra nhanh, đoạn giữa dành khoảng cho lời đọc, phần cuối có điểm kết chủ động. Người nghe nhận ra hai bản thuộc cùng một ý nhạc. Khách yêu cầu sửa một lần để phần giữa thoáng hơn mà điểm kết vẫn rõ.

Các điều kiện dưới đây chỉ áp dụng cho brief mẫu và có thể cấu hình. Mặc định WAV PCM, 48 kHz, 24 bit, hai kênh, sai số thời lượng tối đa 50 ms gồm cả đuôi âm. Học viên có thể xuất từ DAW rồi nạp lại. Nếu trình xuất web chỉ hỗ trợ một phần, nêu định dạng thật, cho phép giao bản nháp và giữ trạng thái cần xử lý. Không gắn nhãn đạt bằng cách đổi phần mở rộng, đổi tên tệp hoặc nhân đôi kênh mono. Không đặt yêu cầu loudness chung cho các bài khác.

### Các bước học viên thực hiện

1. Đọc yêu cầu, phân biệt phần bắt buộc, phần cần hỏi lại và nguồn được phép đưa vào gói. Chọn đoạn nhận diện, chỗ nhường lời và điểm kết trên chính bản nguồn.
2. Làm bản 30 giây. Công cụ tính thời lượng từ tempo và nhịp hoặc dữ liệu audio thực. Cho xem phần dư, đề xuất phương án cắt theo câu, làm ngắn đoạn chuyển hoặc viết lại đuôi. Không tự cắt âm thanh giữa một tiếng ngân khi chưa xem trước.
3. Từ cùng ý nhạc, làm bản 15 giây. Cho nghe hai bản liên tiếp và chỉ ra đặc điểm được giữ. Cho phép học viên dùng cách kết khác. Không tự chấm chất lượng sáng tạo từ thời lượng.
4. Xử lý một vòng góp ý ở v21.13. Nghe lại vùng lời đọc và điểm kết. Khi chưa có lời đọc thật, chỉ đánh giá phần nhường khoảng trong nhạc và ghi “Chưa kiểm với giọng thật”. Không tự ghi âm hay gọi dịch vụ tạo giọng.
5. Xuất, nạp lại và đọc thông số từ nội dung tệp. Gói gồm hai WAV đã chọn, ghi chú phiên bản và danh mục bàn giao. Danh mục phải chỉ đúng tệp dành cho 15 giây và 30 giây. Tên tệp trùng không được đổi nhầm vai trò. Xác minh nghe lại từ gói trong thư mục sạch.
6. Tạo mục portfolio riêng tư cho bài mô phỏng với vai trò, yêu cầu, hai vị trí nghe, thay đổi sau góp ý và điều chưa kiểm. Không tự công bố. Bài tiếp theo đổi thời lượng hoặc vị trí lời đọc để kiểm khả năng tự làm, không dùng lại lời giải trước.

### Ví dụ kiểm thử thời lượng

- Ở 4/4, 96 BPM, 12 ô dài 30 giây và 6 ô dài 15 giây khi không thêm khoảng đệm hoặc đuôi âm. So với thời lượng file giải mã thực tế.
- Ở 4/4, 100 BPM, 12 ô chỉ dài 28,8 giây. Cho phép hoàn thiện bằng cách điều chỉnh cấu trúc hoặc điểm kết, không tự đổi tempo hay chèn im lặng để qua bài.
- Tệp 30 giây ở 48 kHz có 1.440.000 khung mẫu mỗi kênh. Với dung sai 50 ms, kiểm tra cả biên ±2.400 khung và trường hợp lệch thêm một khung. Tính bằng khung mẫu để tránh lỗi làm tròn giao diện.

## Chạy kiểm thử và bàn giao

Dùng lệnh thực tế từ repository. Viết test cho logic chọn việc, tiến độ, xử lý tài nguyên, mốc nghe và kiểm file. Dùng thư viện thử, backend thật và trình duyệt cho các đường chính. Chạy nhóm Python liên quan, kiểm kiểu, lint, Vitest, build, Playwright, kiểm tra hợp đồng API nếu đổi, kiểm tra diff và hồi quy luồng cũ. Chạy lại phần bị ảnh hưởng sau lần sửa cuối.

| Mã | Ca nghiệm thu | Tiêu chí |
|---|---|---|
| T01 | Hồ sơ trắng, không MIDI, không AI, chặn Internet ngoài máy | Hoàn thành thay đổi đầu tiên, nghe và mở lại được |
| T02 | Hai hồ sơ, hai sổ, đang sửa dở và có lịch ôn | Quay về đúng phiên bản, ô và bước. Không lẫn dữ liệu |
| T03 | Cùng công thức, đổi giọng, xem mẫu, tự dựng trên phím | Bằng chứng đúng loại. Không tính lặp hoặc tự làm sau gợi ý |
| T04 | Hai lỗi cùng nguyên nhân, lỗi thiết bị, đồng hồ trước và sau hạn | Gợi đúng bài ngắn, không xóa lịch 48 giờ và 7 ngày |
| T05 | Chuyển bản sao sổ v21.9 thiếu WAV sang thư viện sạch | Vẫn đọc được sổ, có chỉ dẫn liên kết lại, giữ bằng chứng lịch sử |
| T06 | Hai WAV cùng tên khác dữ liệu, stem dùng chung, nháp và bản giao | Nhập đúng nguồn và đúng phiên bản khi thư mục gốc không còn |
| T07 | Gói thiếu mục, tệp hỏng, đường dẫn không hợp lệ, hết dung lượng hoặc hủy nhập | Báo lỗi cụ thể, không ghi đè hoặc để dự án nửa chừng |
| T08 | Phiếu nhận xét nhập hai lần, sai phiên bản hoặc mốc ngoài vùng | Không trùng nhận xét. Cho đối chiếu lại đúng bản |
| T09 | A → B → C rồi chọn lại B, một ý kiến chưa giải quyết | Nháp giao trỏ đúng B và giữ nguyên ý kiến còn mở |
| T10 | Bản ngắn và dài, đuôi âm vượt hạn, biên sai số một khung mẫu | Đo đúng thời lượng file, chỉ rõ tiêu chí cần sửa |
| T11 | Chọn nhầm tệp mono, sample rate hoặc bit depth không đúng, WAV cũ sau sửa | Không gắn nhãn đạt theo tên tệp. Chỉ rõ bản cần xuất lại |
| T12 | Mở gói khách trên thư mục sạch | Nghe được hai tệp đúng bản, không có lịch học, đường dẫn riêng hoặc tài nguyên ngoài phạm vi |
| T13 | PC 1280×720, 1440×900, Tab, Enter, Esc, rời trang đang nghe | Thao tác chính nhìn thấy, focus đúng, không phát tiếng cũ khi chuyển trang |
| T14 | Hồi quy Sáu chặng, 16 ô, Sản xuất, Demo, Phối cho ca sĩ và portfolio | Không hỏng đường vào, bản đã lưu hoặc thao tác hiện có |

Cập nhật tài liệu sử dụng và phiếu quan sát người mới hiện có. Cho phép ghi tại máy thời gian đến thay đổi đầu tiên, chỗ cần trợ giúp, khả năng quay lại, tự làm đề mới và mở đúng file sau khi chuyển thư mục. Mặc định không thu thập từ xa. Để trống kết quả chưa quan sát. Không tự tuyển người thử hay giả lập phản hồi người thật.

Duy trì `docs/LEARNING-DELIVERY-V21.md` ngắn gọn để tiếp tục nếu phiên bị ngắt. Ghi mốc, file đã sửa, đường vào, lệnh đã chạy và ca còn vướng. Nếu một phần phụ thuộc thiết bị hoặc FL Studio thật, hoàn thành phần chạy được độc lập và ghi rõ giới hạn.

Khi kết thúc, chỉ báo những gì đã triển khai, cách mở hai luồng chính, kết quả thực tế T01–T14 và phần chưa thử. Phân biệt test tự động, thử trên thiết bị thật và quan sát học viên. Không gửi thêm bài đánh giá tổng thể. Dừng tại v21.14, giữ nguyên AI.
