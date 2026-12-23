# Sổ lỗi PC

| Phạm vi | Tình trạng | Cách kiểm tra lại và giới hạn |
| --- | --- | --- |
| Hồ sơ, dự án, tệp, yêu cầu cũ | Đã sửa | isolation-pc và coach-storage-pc. Kiểm tra cả hai tab. Không suy rộng sang đồng bộ thiết bị. |
| Mất MIDI khi đổi genre | Đã sửa | Thay R&B bằng Trap sau khi nộp. Giữ số đo, thay gợi ý. |
| Nhảy sai đoạn | Đã sửa các mẫu đã biết | test_scope35 so mốc nghe, WAV và quan sát. Hai mốc rời cần hỏi lại. Ô nhịp văn bản chỉ dùng tempo cố định. |
| Event cùng tick | Đã sửa | test_music35 đảo thứ tự và kiểm tra pedal. Tên hợp âm chỉ là khả năng theo các nốt đang vang. |
| Tên thể loại và mục tiêu | Đã sửa các mẫu đã biết | test_scope35, test_music35, test_grade_cases. Không thay tham số vật lý theo tên quốc gia. |
| Nhãn bị cắt, khung lịch sử đè lên nội dung | Đã sửa | workspace35 kiểm tra elementFromPoint. Mở ảnh preview/live1366.png. |
| Nhầm chuẩn BS.1770 với thời gian | Đã sửa | Hai lỗi test và holdout trước sửa. Xem probe35 và test_scope35. |
| Nhiều sai khác trong cùng một bản MIDI | Đã thêm so velocity | compositeRed 30 lỗi trước sửa. Lực nhấn không quyết định chắc chắn âm lượng. |
| Truy xuất tiếng Việt tự nhiên | FAIL | complete35/held.json. Cần thêm đánh giá độc lập sau các lần thay đổi. |
| Hủy lượt suy luận | IN_PROGRESS | Đã chặn giao diện nhận phản hồi muộn. Chưa có tín hiệu hủy tới tiến trình Ollama. |
| Nhận xét học thuật | BLOCKED | Chưa có thẩm định bởi giáo viên hoặc người mới học thực tế. |


- Kiểm tra hủy sau đợt sửa kết nối · tools.live_cancel35 quan sát socket của đúng worker đóng sau 656 ms, lượt tiếp trả Qwen và hai nguồn. Không có tín hiệu xác nhận thời điểm mô hình giải phóng CPU.
- Khởi động bản cũ · prepare kiểm tra tính toàn vẹn, cập nhật khi đổi từ vựng và tôn trọng rollback được ghim từ bản này.

## P5 · Trùng mã tài liệu

Hỏi về Ableton Simpler rồi hỏi vì sao đã trả lời từ Operator. Cả hai có cùng ID live-instruments. Phân giải mục theo cặp ID và section trong coach/knowledge.py. Nếu khóa cũ không duy nhất thì yêu cầu hỏi lại, áp dụng thu hồi như cũ. sectionRed 4 ca lỗi gồm hai lỗi truy xuất Web Audio, sectionGreen 39/39. sectionPreview/live.log xác nhận Simpler ở cả hai lượt qua Edge.

## P2 · Một URL, nhiều mục

Collector trước đây lưu một cờ locator cho cả trang. Với resume, Simpler có thể bị bỏ qua khi Operator đã có kết quả. Ca collectRed ban đầu thiếu id ở fixture, sửa fixture rồi collectRed2 tái hiện thiếu bản đồ locators. collectGreen 13 ca qua, lastSource xác nhận hai mục trên cùng phản hồi. Không thay đổi quy tắc chặn chuyển hướng, robots, kích thước và kiểu nội dung.

## P3/P9 · Sai nguồn do thể loại và mã thoát bỏ sót lỗi

sectionEval và suppEval có **239/240**, ca 19 validation yêu cầu voicing piano. Từ điển mới coi tên thể loại riêng lẻ là chỉ dấu của bài nhịp. Xóa ưu tiên này, chỉ dùng tổ hợp nêu rõ kỹ năng. tools.coach_eval nay trả mã 1 khi không có câu trả lời hoặc có ca sai. Lệnh cũ luôn trả mã 0 dù JSON ghi nhận ca sai. Không sửa nhãn. suppPy thất bại ở một ca do lời giải thích nâng cao chưa nêu tên Simpler. Đã bổ sung tên nhạc cụ vào lời giảng. fixRegression 17/17.

## P3 · Tên plugin và ngữ cảnh

termsRed có 8 lỗi trong 10 ca từ viết gọn, termsGreen còn 1 do Peak Controller bị coi là thiết bị MIDI nếu trong câu có kick. Giữ thao tác MIDI khi người dùng nói rõ bàn phím hoặc MIDI, tách tên hiệu ứng khỏi controller độc lập. termsFixed 38/38. productPy qua 1199 ca trên bộ đã có lúc bắt đầu. Trong khi xem lại các truy vấn độc lập, workflowRed tái hiện 3 lỗi chuyển từ Web Audio hoặc Ableton Live sang FL Studio. Không dùng nhãn held để chỉnh từ điển.

workflowGreen qua 29/29 ca sau khi dùng ngữ cảnh phần mềm ở cả hai bước chọn nguồn trực tiếp và tìm chỉ mục. Kiểm tra Web Audio chọn BiquadFilterNode, Peak Controller dùng đúng plugin, MIDI vẫn ra FPC. Một câu nêu Ableton mà không có tài liệu phù hợp sẽ không tự dùng thao tác FL Studio. Phạm vi lọc hiện có các tên DAW và công cụ đã hỗ trợ, chưa đủ cho tất cả phần mềm.

## P4–P5 sau f5cd47a

teacherRed tái hiện 9 ca gồm mất nguồn thứ hai, chỉ sinh câu hỏi cuối trên bài lý thuyết, nhầm hai tên với yêu cầu so sánh và lọt tên tệp hoặc URL trong mục tiêu sang mô hình trên máy. teacherGreen 25/25. lessonLabels 23/23 gồm kiểm tra hợp đồng, thu hồi nguồn và giới hạn từng bài. Các hướng dẫn đưa ra từ bài tập có sẵn, chưa xác minh khả năng phản biện của mô hình qua thẩm định độc lập.

### Mục tiêu xuất tệp

Câu “Xuất WAV trong FL Studio” trước đây dẫn tới Export MIDI file. Thêm bài về vùng chọn, Mode và Total Time. guidedRed có 7 lỗi trước thay đổi cả xuất tệp và lập bài. guidedGreen 50/50. guidedPy có 1313 qua và 2 lỗi ở teaching_goals35.tsv và teaching_studio35.tsv do khớp WAV trước mục đích tách kênh. Sửa coach/intent.py để xét các từ chỉ sự phân tách và đối tượng Mixer trước. guidedFix 39 qua, gồm các bộ phát triển, không sửa nhãn. Hướng dẫn tệp MIDI vẫn tách riêng.

Đã tách Mid trong stereo khỏi xuất MIDI, xuất hiện khỏi xuất tệp và trọng âm khỏi cụm trong âm giai. Bổ sung ứng viên theo khái niệm khi BM25 xếp bài ngoài 20 vị trí đầu. Vẫn kiểm tra quyền khi tìm và khi trả về.

Snap incoming MIDI bị chuyển tới thu âm chung và Randomizer bị chuyển tới tạo Pattern. Sửa ở coach/intent.py để truy xuất theo công cụ cụ thể. Xem tests/test_instrument_sources35.py. Ảnh prPreview/Snap.png cho thấy nhãn nguồn lặp tên tài liệu khi section đã bao gồm tiêu đề.

prFull · 1 lỗi trong 1342 kiểm thử. BM25 trên kho lớn hơn đặt cách đọc ký hiệu trước phân tích bass khác gốc, chênh 0,012. Ưu tiên phân tích khi có ngữ cảnh jazz và quan hệ bass với gốc. prMeterRed tái hiện lỗi bỏ sót chỉ nhịp trong câu hỏi nghe bằng tai. Đã giới hạn việc hiểu từ tại là vị trí khi đứng trước số. Giữ nguyên các kiểm tra mốc thời gian mơ hồ.

Sau d39c9df · Tách yêu cầu lưu .mid, nhập .mid và nghe thành phần Mid. Xử lý yêu cầu tách WAV theo Mixer, nhận nhịp snare 2 và 4 và giữ nguyên bước hỏi rõ nếu có mốc giây. Bổ sung các quan hệ nhạc lý trong coach/task_concepts.py. Kiểm tra coach/intent.py và coach/knowledge.py bằng tests/test_paraphrases35.py và tests/teaching_contrast35.tsv.

Sửa trường hợp chữ cùng được xem là đơn vị cung trong câu hỏi đồng âm khác tên. Tách B4 sang C5 khỏi ký hiệu hợp âm và xử lý tên bậc, hóa biểu, chữ số La Mã. Xem coach/chord_search.py, coach/music_terms.py, coach/task_concepts.py, tests/teaching_basics35.tsv và tests/test_paraphrases35.py. Kho tại coach/coach_notes.json và coach/references.tsv, phân bổ tools/coverage35.json.

Sau a2c7079 · Câu hỏi nhập nốt từng bị hiểu thành thu, trình duyệt mẫu trong FL bị giới hạn vào Web Audio, Event Editor bị chuyển sang hướng dẫn Automation Clip chung. Sửa ở coach/intent.py và coach/knowledge.py. Các bài mới ở coach/coach_notes.json, coach/references.tsv và tools/coverage35.json. Kiểm tra qua tests/teaching_import35.tsv, tests/test_paraphrases35.py.

Sửa nhầm sản xuất, đề xuất với xuất tệp, Em đầu câu với Mi thứ, giải thích với giải nghịch âm và trong âm giai với trọng âm. Giữ lại trường hợp để xuất WAV. Tách backing khỏi lead sheet và cách gộp một kênh khỏi routing.

Sau 823e1f7 · coach/intent.py tách tỷ lệ nén 4:1 khỏi vị trí 4:01 khi có ngữ cảnh nén. coach/knowledge.py chặn hướng dẫn Audacity khi hỏi rõ về FL, Live hoặc Web Audio. audFull phát hiện bài thiếu trường evidence dù tools/coverage35.py vẫn tính. Dùng chung teaching_fields_present trong coach/review.py và báo thiếu dữ liệu phân loại thay vì KeyError. Kiểm thử ở tests/test_coverage35.py và tests/test_paraphrases35.py.

Sau 6951b34 · hostRed tái hiện 12 lỗi trong 13 ca, gồm lấy hướng dẫn của phần mềm khác, lọt ứng viên vector và nhầm tiếng nền đều với tiếng click. switchRed phát hiện gọi lại bài trước khi đổi sang Cubase. sameRed phát hiện cách chặn ban đầu làm mất bài khi vẫn ở FL Studio hoặc Audacity. Tách việc kiểm tra nền tảng của câu gốc ra khỏi việc nhớ chủ đề. Thử lại bằng tests/test_platform35.py và frontend/e2e/workspace35.spec.ts.

Sau 23df0fc · Một câu hỏi có chủ đề cụ thể và yêu cầu ví dụ dễ hiểu có thể bị xử lý như hỏi lại bài trước. requestRed2 ghi nhận 289 ca lệch nguồn với câu phát triển. Sau khi tách yêu cầu ví dụ còn một lỗi hiểu chấm hết thành chấm điểm. Sửa api/teaching.py, api/coaching.py. Thêm kiểm tra khi yêu cầu ví dụ nằm ở đầu, cuối và khi người học thực sự muốn nghe lại bài cũ.

Sau e80130a · pulseFull phát hiện phát mẫu dù người học chỉ hỏi chọn giữa hai số chỉ nhịp. Bổ sung điều kiện so sánh, nghe hoặc ôn tập. pulseIsolation 15 qua. pulseEval ghi nhận 39/40 đúng nguồn đầu ở holdout cũ. Kiểm tra câu phát triển về verse, hook, bass, chuyển đoạn cho thấy một số cụm chung ưu tiên nhầm bài thể loại. Bổ sung tests/teaching_genre35.tsv, điều chỉnh coach/task_concepts.py, coach/coach_notes.json và coach/music_terms.py để giữ rõ ngữ cảnh. genreFull phát hiện bảy mục thiếu trong từ điển song ngữ. Đã bổ sung thuật ngữ và chạy lại. Không mở câu hoặc nhãn nghiệm thu để sửa.

fabRed thiếu 32 bài, fabHostRed 13 ca sai phạm vi hoặc nhận nhầm plugin, fabOptionalRed thiếu hướng dẫn dùng công cụ sẵn có. Giới hạn theo sản phẩm và phiên bản trước khi chọn 20 kết quả, giữ câu hỏi về thiết bị và đo âm riêng. fabFull 1450 qua, một câu dài đổi tần số lấy mẫu bị hiểu thành giai điệu. fabRateInitial tái hiện với Hz. Sau bổ sung nhận diện đổi đơn vị và loại trừ EQ, fabRateGreen 25/25, fabFixed qua toàn bộ. fabPC kiểm tra thiếu phần #:~:text=Dynamic%20Range của URL, đã sửa kiểm thử và xác nhận trong fabPcFix.

heardRed · 8/40 câu phát triển trả sai hoặc không có nguồn. Bổ sung quan hệ về độ trễ, độ lệch lưới, lọc, đường gửi, lời, quạt đàn, cửa sổ phổ và dấu nối. hearNeg phát hiện nhầm khi đánh lại hợp âm. hearPython 1461 qua và 1 lỗi hiểu “loi hat R&B” thành hi-hat. Phân biệt cụm từ chỉ giọng với hi-hat đứng riêng trong cùng câu. hearVerified 58 qua.

mixAudioRed · thiếu API và có sai khác 1,13 × 10⁻¹⁷ trước khi đáp ứng xung bắt đầu. Đặt đoạn trước xung bằng 0 để giữ phần khô, kiểm thử lại với so sánh từng mẫu. Ảnh mixOllama cho thấy lời nhắc đếm từ đặt cạnh âm mẫu không có lời. Chuyển kiểm tra trên giọng thật vào Bài tập và lịch ôn. mixSorted 10/10, mixFinalEdge 6/6 sau sửa.

micRed · thiếu ba nguồn micro và chưa tách nhóm xuất bản theo mục tiêu. micGreen 2/2 qua. ebuCheck · sáu URL trả 403, không nhập dữ liệu. micDeniedRed tái hiện collector tiếp tục gửi yêu cầu đến cùng máy chủ trong lượt bị từ chối. Bổ sung tạm dừng host trả 401 hoặc 403, vẫn thu thập ở host khác. micDeniedGreen 26/26 qua. Không thay quyền hoặc dùng cách khác để lấy trang bị từ chối.

sessionProbe · 5/50 câu dẫn sai bài do nhầm Score Logger, Pattern, ghi automation, khởi tạo và đếm trước. sessionIntentRed 7 lỗi, sessionLostRed 6 lỗi. Nhận diện loại ghi trước khi chọn thao tác chung, ngăn gợi ý phục hồi âm thanh bằng lịch sử MIDI. sessionFull phát hiện câu có cả nốt và thao tác núm, cần phân biệt người dùng muốn ghi phần nào. sessionReg 79 qua.

Mục lục PC · Một số câu mẫu không tự tìm lại được bài theo từ khóa. Chọn bài từ mục lục dùng khóa từng mục, xác minh quyền lần nữa. Bộ thử riêng theo dõi cả hai đường. Trong lần kiểm tra đầu, Esc khi có nội dung tìm kiếm chỉ xóa chữ, còn CSS của khối Coach đẩy tiêu đề bài xuống sâu. Đã xử lý Esc tại hộp thoại, thu hẹp quy tắc khoảng cách và kiểm tra lại tiêu điểm, ảnh, câu hỏi mới trên Edge. Khi đọc danh mục, bỏ thao tác duyệt lại cả kho cho mỗi khóa bài.

Tra theo câu hỏi bài tập · 8/8 biến thể phát triển không khớp mục đầu trước sửa. Sau chuẩn hóa từ ngữ và giới hạn ở một câu đủ dài có cùng thứ tự từ, kiểm tra lại mục và quyền qua chỉ mục hiện hành. Với câu mơ hồ hoặc có nhiều mục giống nhau, dùng quy trình bình thường. Khi xếp hạng lại, điểm vector từng bị dùng chung giữa các chương của một nguồn. Đã kiểm tra thất bại bằng fixture gồm hai chương rồi sửa khóa thành ID và mục.

Năm nhầm lẫn còn lại trong câu mẫu liên quan đến Snap khi nhập MIDI, núm tự chạy trong Pattern, trình duyệt sample, hụt mức khi nối và tốc độ bass hồi sau kick. Xét nguyên cụm và thiết bị, ưu tiên mốc đo. Kiểm tra riêng Chrome, phần mềm khác, compressor, phân biệt nốt vào trễ và hồi mức. Kiểm tra phát hiện trước sửa 4/5 cách hỏi khác về các thao tác trên chưa đúng mục.

proofRed · 2 lỗi thiếu liên kết từ phần giải thích và cách kiểm tra tới bài ngoại tuyến, 3 lỗi nguồn đổi nội dung khi URL và ghi chú giữ nguyên. Đối chiếu lại toàn bộ bản ghi, bỏ riêng các điểm xếp hạng phát sinh khi truy vấn. Không dùng bản cũ khi nội dung, quyền hoặc chỉ mục đã đổi. Bổ sung bằng chứng cho câu khớp chính xác trường của bài. proofPCRed ghi nhận bước thử lặp hai lần. Khi đã hướng dẫn thao tác, phần luyện tiếp mời người học thử lại trên đoạn khác. Rút gọn ghi chú nếu cả câu đã có trên màn hình.

Live 12 · Bộ kiểm thử phát triển liveRed thất bại trước khi thêm bài. Hai trường hợp còn sai sau khi nhập là Groove trên snare với hi-hat và Pattern toggles của Chop. Bộ nhận diện chung chuyển lầm sang FL Studio. Đã xét tín hiệu Live và loại trường hợp Pattern toggles khỏi quy tắc tạo Pattern. liveFirst gồm câu có và không dấu và thử loại hướng dẫn Live khỏi câu hỏi về FL Studio, Audacity.

Phép thử trình duyệt liveEdge trỏ tới 8793 của mốc trước, cả 18 lượt không khớp. Dừng máy chủ đó và chạy liveChecked với 8794, xác nhận đủ 321 bài và chỉ mục 6d2b6b63b0fc ở từng lượt. Phép đối chiếu liveHttp ban đầu so URL trần, bỏ quên fragment trỏ tới locator nên báo 321 khác biệt. liveHttpChecked so cả URL và vị trí mã hóa, 321/321 đúng. Không sửa dữ liệu hoặc bỏ kiểm tra locator để xử lý sai lệch.

Theo dõi WinError 10054 ở livePC/edge.log, một lần khi asyncio đóng kết nối. Không thấy trên 21 lượt lặp liveRepeat. Nếu tái hiện, đối chiếu trình tự ngắt kết nối trình duyệt và vòng đời socket trong api/e2e.py. Giữ nguyên ghi lỗi đến khi có kiểm thử tái hiện ổn định.

Câu nhạc lý tiếng Việt · Nhầm “trong khi” với trống, “dồn” với đón và “là đảo” không dấu với nốt La. Giữ ràng buộc về các nốt trong hợp âm ba khi nhận diện câu hỏi đảo mấy. Xét chuyển động giữa nốt, ngữ cảnh xếp bè, tiết tấu hòa âm và kiểu kết câu trong coach/chord_search.py, task_concepts.py và knowledge.py. Bài có thể đúng chủ đề nhưng người học vẫn cần tự đối chiếu ví dụ với hợp âm thực tế.

### Tìm bài theo tỉ lệ, tên chương và tên sản phẩm

- Tái hiện 6/7 lỗi ở `omtRatiosRed`. Phép cộng 3+3+2 từng gọi bài trống. Yêu cầu ngữ cảnh âm nhạc cho con số này. Tỉ lệ 1:1, 2:1, 4:1 đi sau cụm đối âm từng bị hiểu nhầm là mã thời gian. Chỉ tách tỉ lệ gắn trực tiếp với thuật ngữ. Kiểm tra cả mốc 2:01 đi cùng và 2:1 sai định dạng sau từ chỉ thời gian.
- Tên Fruity Limiter có lúc mở nhầm Audacity. Nhận tên đầy đủ trong danh mục FL Studio khi chưa có tên phần mềm khác. Hai câu hỏi dài về chủ đề lai và doo-wop từng mở bài cơ bản về cặp câu và hợp âm trong giọng trưởng. Cập nhật từ điển và ngữ cảnh so sánh. 13 kiểm tra tập trung qua trong `omtRatioGreen`. Chạy lại `tests/test_natural_requests35.py`, `tests/test_paraphrases35.py` và `tests/test_rhythm_example35.py` khi đổi danh mục.

### Căn cột đối âm theo dạng sóng

Ban đầu nhãn tên bè chiếm riêng một cột, làm mốc đầu cột thứ ba lệch 95,39 px so với vạch 1,5 s ở 1280×720. Đưa tên bè lên trên lưới. Kiểm thử `frontend/e2e/counterpoint35.spec.ts` chuyển bằng Enter, so vị trí hai phần tử với sai số dưới 3 px, đổi bè, ẩn lưới, lặp, dừng và chuyển sang bài nhịp. Xem `voiceRed` và `partsFinal` trong thư mục thử nghiệm.

### Lịch sử ABX khi kiểm thử đồng thời

Lần `partsFull` lỗi khi chọn Lịch sử ABX với AppTest. Thời gian chờ 10 giây chỉ áp dụng cho lần mở đầu, thao tác tiếp theo dùng mặc định 3 giây. `tests/test_abx_history.py` đặt 10 giây khi tạo hai phiên AppTest, áp dụng cả khi đổi trang. Giữ nguyên từng điều kiện kiểm tra và thời gian chờ của ứng dụng. Ba lần chạy nối tiếp 16 ca trên máy cùng lúc với hồi quy đều đạt.

### Tránh nhầm chỉnh sửa giọng với độ lớn bản phối

Cụm “cắt nhỏ” trong câu hỏi về comping từng làm Coach chọn bài giọng chìm. Đã giữ bối cảnh chỉnh sửa các lượt hát. Đường âm trong tai ca sĩ khi thu và giọng nhỏ trong bản phối được kiểm tra riêng bằng `tests/test_paraphrases35.py` và `tests/teaching_vocal35.tsv`. Các khuyến nghị vẫn cần kiểm tra trên đường tín hiệu tại máy.

### Tìm bài và cách ly chỉ mục

- Trên Edge, tìm “liên ba giả” từng ra bài về bước nhảy, “đối âm 2:1” ra bài về verse, “vocal punch in” không có bài. Bộ lọc cũ tách số và chấp nhận một lần xuất hiện cho nhiều vị trí. Bộ lọc mới xét cụm số theo thứ tự, ưu tiên cụm đầy đủ, đối chiếu thêm các tên thay thế. `shelfBeforeStable` và `shelfAfter` ghi lại chín truy vấn.
- Lần thử `shelfPC` có hai ca trượt vì thư mục cũ chứa chỉ mục eaff177cd966. Cùng mã trên thư mục mới `termShelfFresh` qua 4/4. Máy chủ con của Playwright giờ tạo chỉ mục trong thư mục tạm riêng của ca kiểm thử, giữ qua thao tác khởi động lại trong cùng ca. `termsStale` cố ý truyền lại đường dẫn tới chỉ mục cũ. 8/8 qua với hai worker, hash của tệp trạng thái cũ không đổi. Không xóa hoặc đổi chỉ mục cũ.

### PC · kiểm tra lại lỗi đóng kết nối

Trong `termsFinalPC/edge.log` có một ngoại lệ `WinError 10054` tại `_ProactorBasePipeTransport._call_connection_lost` khi Python 3.11 trên Windows gọi shutdown. Dòng log nằm cạnh các ca ngày học, hội thoại và kéo thả, chưa xác định ca gây lỗi vì chạy hai worker. `termsTransport` lặp ba nhóm đó ba lần (15/15) không thấy lại ngoại lệ. `socketProbe` và `socketKeep` thử 32 GET trên máy chủ E2E riêng gồm đọc bình thường và đóng sớm, tất cả có trạng thái HTTP 200, không tái hiện. Giữ trạng thái theo dõi, không tắt ghi log. Nếu lặp lại, cần đánh dấu từng tiến trình máy chủ và thời điểm ngắt theo worker trước khi sửa vòng đời kết nối.

### Thử nhận diện X

`auralRed` trước khi thêm bài không khớp nguồn, `auralAudioRed` lỗi 7 ca đo trước khi dựng tín hiệu. `auralGreen` qua 28 phép thử. Lượt đầu `auralFocus` dùng chuỗi “B, X” khớp cả trạng thái chưa phát mẫu nào. Đã kiểm tra trạng thái sau khi A phát thực sự rồi mới đổi sang B, so chính nội dung WAV và hệ số phát của X. `auralRepeat` đạt ba lần trên hai worker. Đã sửa khoảng trống ở tiêu đề và phản hồi sau khi xem ảnh, trả tiêu điểm về nút nghe khi sang lượt.

### Tra cứu luyện tai và dừng nghe

Năm lỗi ban đầu ở interferenceRed khi hỏi cặp tần số. Bổ sung kiểm tra phổ từng WAV, hỏi tiếp, thu hồi nguồn, giới hạn biên và ngữ cảnh bài luyện tai. Bốn lỗi tra cứu còn lại trong 22 câu tự biên soạn liên quan đến từ “lúc” và mục từ song ngữ. Lần chạy pairFull có 6 kiểm thử thất bại vì thiếu mục từ và bỏ sót cách hỏi cũ về tâm dạng sóng và tiếng nổ đĩa than. Đã sửa theo ngữ cảnh. Nhận diện tên node Web Audio để loại hướng dẫn công cụ khác khi hỏi về một API cụ thể.

pairPC qua 87/88. Escape ngừng phát nhưng con trỏ còn ở 0,146 s. Đồng bộ thao tác với nút Dừng nghe, không đổi cách chuyển mẫu cùng vị trí. pairFix qua 4/4. Nhãn ví dụ thêm trong nguồn ban đầu chiếm khoảng trống lớn, đã kiểm tra lại ở 1366×768 và ràng buộc chiều cao ghi chú trong acousticLayout. Lượt acousticEdge còn so sánh với mã chỉ mục cũ 406229a10cca. Đối chiếu giá trị mới qua state.json, HTTP và công cụ điều hướng, chạy lại trên cùng 20 trường hợp ở acousticFinalEdge.

### MIDI, mở lại thư viện và điều hướng bài học · 22/12/2026

- midiRed chưa nhận ra các công cụ mới. Sau khi thêm bài, hai câu chỉ ghi Live 12 vẫn trở về FL Studio. Mười hai câu không có tên nút đều trượt trước khi thêm tổ hợp ngữ cảnh. Hiện kiểm cả ba kiểu viết trong nhóm kiểm thử mở. midiAudioRed trượt sáu nhóm tín hiệu. midiAudio có ba lỗi phân đoạn khi dùng mức âm theo khung 1 ms. midiAudioCheck đo ở từng mẫu và kiểm phổ độc lập, sáu nhóm qua.
- liveEditPC qua 89/89. liveFinalPC trượt hai ca Daily khi thư viện chưa mở được, qua 87/89. Ảnh lỗi chỉ cho thấy nút thử lại. Chưa biết có phải kết nối bị ngắt trong lần đó hay không. libraryRed tái hiện tình huống có kiểm soát khi chủ động ngắt GET /home. Đã thử lại đúng một lần với lỗi kết nối khi đọc thư viện, dữ liệu ghi và phản hồi HTTP lỗi không tự gửi lại. libraryFocus 12/12 ở hai worker, cardPC qua 90/90 gồm phản hồi 403. Không tăng ngưỡng chờ hay bỏ qua bài Daily.
- labelRed trượt tám ca. labelGreen còn sáu vì số chương bị coi là mốc thời gian. labelCheck phát hiện chuỗi 12.2.6 giây bị đọc thành 2,6 giây. labelComplete qua chín ca. productCardRed trượt khi thiếu sản phẩm, productCardGreen xác nhận 32 gợi ý đúng và bài bị thu hồi không còn gợi ý. Các tiêu đề dùng để kiểm tra điều hướng đều từ danh mục công khai.
- Ghi log thử nghiệm đầu tiên trùng thư mục midiEval cũ, dừng tại FileExistsError của dev.json. Tệp dev.log tạm bị ghi lại, báo cáo JSON cũ vẫn giữ nguyên. Các lần sau tạo thư mục mới trước khi ghi. Lượt studyFinishRoute còn trỏ tới 8807 nên dừng khi gặp lần chọn sai cũ. Lượt studyVerifiedRoute đã kiểm chứng lại qua 8808.

### 2026-12-22 · Câu hỏi về hợp âm và tiết tấu

- Đã sửa trường hợp dấu nối trong nốt bị loại khi dán câu hỏi, chiều son clave bị nhận là khoảng nghe, và xung đột với bài ii–V–I hoặc bass rải. Giữ mốc nghe riêng và khoảng đo ghi rõ giây.
- Nhận biết ký hiệu bậc 13, át bảy biến âm và mẫu turnaround ở giọng khác. Không dùng B5 sau A7 như nốt biến âm của hợp âm trước. Ví dụ đàn vẫn theo giọng mẫu trong giáo trình, không tự chuyển giọng theo mọi tên hợp âm đầu vào.
- P3 vẫn FAIL. Cần đánh giá độc lập chất lượng giải thích. Không thay đổi tập 300 câu.

Khi kiểm thử ký hiệu trực tiếp, “trong khi” cũng bị nhận là yêu cầu đệm khối. Đã giữ riêng cụm này và “không cùng lúc” của Start knob. Ví dụ B♭7♯9 tính đúng C lên C♯ và giữ D với A♭. Hiện tiêu đề theo mục tiêu thay cho tên bài G7 mặc định khi đọc ký hiệu. Không tự chọn nốt thay đổi nếu người học chỉ ghi alt.

### 2026-12-22 · Xuất bản master trong Audacity

Hai câu hỏi về xuất từng kênh hoặc toàn bài từng bị gửi sang FL Studio khi đã nêu Audacity. Chặn nhánh mặc định đó với Audacity và kiểm tra chéo FL Studio, Ableton Live và Cubase. Ảnh Edge amPC phát hiện “Việc nên thử trước” lặp nguyên xác minh. amRed thất bại trước khi sửa. Giữ riêng thao tác nếu ghi chú nguồn ghép đúng nguyên văn hai trường. amSeparate 11 đạt, amLastPC qua và đã xem ảnh sửa. Không thay đổi các đoạn diễn giải hoặc điều kiện đo.

## 2026-12-22 · Tìm bài theo thao tác FL Studio

- Khi thu hồi chương BW, kết quả có thể lùi về bài EQ tổng quát. mixChecks tái hiện lỗi sau rollback. Đã lọc theo chương điều khiển khớp trước khi kiểm tra quyền. mixGuard kiểm tra tình huống thiếu nguồn.
- Một số mô tả kết quả bị chuyển sang bài chung hoặc công cụ khác. Trong mixNaturalRed, 15/18 cách hỏi mới sai. Bổ sung tổ hợp từ chỉ tác vụ, đối tượng và kết quả trong coach/task_concepts.py. mixNaturalGreen đạt 18/18. Các câu trên là hồi quy công khai, không thuộc thước đo held.
- Trình phát trước đây gộp đỉnh hai kênh. Dùng hai hàng chung trục thời gian cho WAV stereo, giữ RMS toàn tín hiệu. Kiểm tra bốn tiếng vọng ở 0,5, 1, 1,5 và 2 giây. Chế độ giấu đáp án ẩn cả hai hàng và chú giải.

- mixNegRed449 phát hiện 3/9 ca sai khi nhắc hai thao tác nhưng từ chối một thao tác. Chỉ thu hẹp lựa chọn trong nhóm điều khiển FL khi mệnh đề còn lại vẫn xác định được thao tác muốn làm. Kiểm tra cả trường hợp “không chỉ … mà còn …”. mixNegGreen449 qua 60/60.
- mixFullFinal449 có 1 lỗi trên 1.920 ca. Sáu chương Mixer và Playlist đã khai báo trong task_concepts nhưng thiếu từ tương ứng ở music_terms. Đã đồng bộ hai bảng và tạo lại chỉ mục. Giữ nguyên kiểm thử yêu cầu mọi tổ hợp từ đều có mục từ điển.

## 2026-12-22 · Sơ đồ nhịp FL Studio

pocketRed phát hiện 14 ca không đạt trong 17 kiểm thử truy xuất. Phân biệt Quantizer Sensitivity và chế độ giữ đuôi với Start time, tách thao tác sửa chuỗi lặp khỏi Pattern cơ bản. pocketFull465part2 phát hiện kiểu TypeScript khác bản sinh từ FastAPI. Đã chạy python -m api.contracts và kiểm tra lại toàn bộ nhóm bằng pocketContract465. Ảnh pocketPC465 cho thấy mô tả lặp lại ở mẫu rải và nhãn bị ngắt dòng. Gộp thông tin với các nốt đều, giữ mô tả chi tiết trong nhãn truy cập, kiểm tra ảnh sau sửa trong pocketAllPC465.

## 2026-12-22 · NewTone và Pitcher

singRed476 phát hiện 6/12 ca sai. Câu hỏi điều khiển có thể mở bài tổng quát, thậm chí mở ghép nốt Piano roll khi người học đang hỏi tách nốt hát. Bổ sung quan hệ từ và chặn thay thế chương bị thu hồi. singPersonalRed476 phát hiện 7/25 ca sai, gồm việc hỏi chuyển câu hát thành MIDI bị hiểu là đánh giá cao độ. Phân biệt lời nhờ đối chiếu giọng và thao tác chép nhạc, giữ dấu để tránh nhầm “phổ” với “phô”. singPersonalGreen476 qua 25/25 trước khi thêm ca phân biệt dấu, ca mới đã được kiểm tra trong singFull476part.

singNavigation476 ban đầu báo nhầm 13 thẻ khi coi mọi clip là nhận xét bản thu. singAuto476 xác nhận chín bài nhịp và bốn bài đối âm có minh họa ba giây ngay khi mở. Sửa công cụ để phân biệt minh họa có thời lượng với mốc nghe hoặc nhận xét bản thu. Thêm kiểm thử cho cả ba dạng thẻ.

## 2026-12-22 · Câu hỏi tiếng Việt khi viết nhạc

- writeLast500 cho thấy tên biến tấu quá chung lấn át truy vấn vòng lament. writeGuard501 đạt 32/32 sau khi thu hẹp vào biến thể phần đuôi.
- styleGreen500 và styleAud500 phát hiện ba biến thể rồi còn một biến thể của câu chọn cao độ bass trap mở thể đảo. Dùng cụm chuyển êm vì bỏ dấu từ êm sẽ trùng đại từ em. Không xem việc nhắc đến hợp âm là đủ để chọn bài đảo.
- Tìm 3+3+2 có thêm hai ứng dụng đúng trong FL. Kiểm thử cũ chỉ chấp nhận một mục. Giờ kiểm đủ ba tên chính xác và phân biệt thứ tự 3+2+3.
- styleSound500 dừng khi câu hỏi viết lời bridge không tới API. wordsRed500 tái hiện trên trình duyệt. MixCoach.tsx tách cụm về viết lời khỏi ý định xem lại lỗi thường gặp. wordsGreen500 và stylePlayback500 đạt sau sửa.
- genreRed500 phát hiện 13/15 truy vấn bỏ tên thể loại trong câu đi sai hướng dù có chọn thể loại ở trường riêng. genreGreen500 qua 39/39, gồm 9 ca bảo vệ chủ đề và phần mềm. genreOpen500 có 1/64 lỗi khi hỏi hát RnB không dấu. genreHatRed500 tái hiện cả ba biến thể. Giữ hi-hat và velocity rõ nghĩa, xét ngũ cung khi không có tín hiệu trống. genreReopen500 đạt 64/64 trên các biến thể công khai.
- Test đo thể đảo ban đầu bỏ qua họa âm bậc hai của Fa thấp. Kiểm tra tỉ số 0,16 ± 0,005 đúng với tín hiệu tổng hợp, phần hồi quy tương ứng đạt 455/455. Kiểm thử PC thông báo phát nhạc tìm nhầm trong vùng player thay vì vùng Coach. genreAgain500 đạt 2/2 sau khi sửa vị trí truy vấn.

Theo dõi WinError 10054 khi đóng kết nối trên Windows. finalEdge500 ghi một lần ở callback asyncio khi chạy ba worker, 103/103 ca đạt. finalTransport500 chạy riêng bốn ca phát nhạc và thu phóng không tái hiện. Giữ nguyên log để kiểm tra các đợt tiếp theo.

## 2026-12-22 · Khi câu hỏi có lời dẫn hoặc xin ví dụ
- X-Y Controller kèm “ạ” bị nhầm với yêu cầu đoán X. Đã tách trường hợp tên công cụ, giữ chặn dò đáp án ABX. Phân biệt “từ đâu” với mốc đo và giữ phân số chỉ nhịp. Kiểm tra bằng tests/test_lesson_requests35.py.
- Thiếu dấu trước “hãy giải thích” khiến một số câu không còn trùng chương. Sau sửa, vẫn có 5/12 câu về đúng tài liệu nhưng API lại yêu cầu ngữ cảnh trước khi người học thêm “Xin hướng dẫn đơn giản và cho em ví dụ”. api/teaching.py xét chủ đề đứng trước yêu cầu giải thích. Câu hỏi tiếp thực sự vẫn dùng bài cũ. convoQA đã kiểm lại trên Edge.
- Lần đo bổ sung convoNav sai 211/440 do stdin PowerShell US-ASCII thay chữ Việt thành dấu hỏi. Kiểm tra bảng mã và chuỗi nhận tại Python. convoNavUtf8 đúng 440/440 khi kiểm tra Unicode đầu vào. tools.study_navigation35 dùng trực tiếp văn bản UTF-8 và đối chiếu cả mã chương, URL và phiên bản.

## 3.5 · Tìm lát âm trong FL và chương bị cắt
- Bỏ dấu quá sớm khiến lát âm của Fruity Slicer chuyển thành thao tác lật nốt ở Piano roll. Giữ nghĩa của danh từ khi chuẩn hóa. Thử cả “chuyển từng lát”, “chuyen cac lat” đi với Slicer và “lat thu tu not” trong Piano roll. Đã bổ sung mục từ còn thiếu sau khi test_teaching_goals35 phát hiện quan hệ chưa có từ điển.
- Kết quả xếp hạng sau khi kết hợp có thể chứa chương chỉ khớp vector. Trước đây lọc sau khi lấy năm mục khiến một số ứng viên FTS biến mất. coach/hybrid.py trả đúng danh sách đủ điều kiện và giữ thứ tự các kết quả đã được xác nhận. So cả ID và chương. Nếu model có lỗi vẫn dùng FTS5, còn phép đo tools.serving_probe35 phải dừng.

## Chỉnh nốt và chọn DAW trên PC
- Cụm cùng cao độ chưa nói lên thao tác Glue. Giữ bài Dots and Ties khi câu có ký hiệu đường cong, vạch nhịp hoặc dấu nối. Tách thao tác ghép nốt trên hàng Piano roll. Kiểm tra cả tiếng Việt không dấu.
- Các nốt cùng lúc trước đây dùng chung khóa React. Dùng thứ tự sự kiện cố định và chung một tập cao độ giữa hai bản A/B để tránh vẽ lệch hoặc mất nốt. Nốt dài qua mốc được ghi là còn ngân.
- Khi nhiều DAW xuất hiện trong một câu, nhánh tra cứu trước đây có thể chọn thao tác không thuộc DAW đích. Thêm câu hỏi làm rõ và lựa chọn một lần cho FL Studio, Ableton Live, Audacity. Không sửa mặc định hồ sơ. Yêu cầu so sánh rõ hai công cụ vẫn dùng nhánh so sánh.

## Lặp phách trên PC

beatLoopPC có một lỗi sau nhiều vòng. Media có lúc báo thời gian ở đúng cuối đoạn trước khi quay lại đầu, thanh trượt 1 ms cũng có thể làm tròn sang phách sau. Ca lỗi ghi nhận 1,500 giây khi lặp phách hai từ 0,750 đến trước 1,500 giây. rhythmLoop.ts ánh xạ điểm cuối về đầu cửa sổ, giới hạn làm tròn tới mili giây cuối còn trong phách. Frontend dùng chung phép tính khi đổi mẫu và tắt lặp. Giữ nguyên điều kiện kiểm tra nghiêm ngặt. beatLoopPC2 chạy ba lần trên hai worker đều đạt.

## Kiểm tra bản thu khi nhắc công cụ
Tên thao tác từng làm mất mốc đoạn cần đo hoặc khiến Coach đưa hướng dẫn thay kết quả. Ngược lại, “audio clip” có thể bị hiểu là clipping. Tái hiện ở tests/test_personal_review35.py và frontend/e2e/personal-review35.spec.ts. Kiểm tra WAV bằng cách nghe gốc và mono tại 4–4,5 s. Chỉ đoạn này trên fixture mất tín hiệu khi cộng. Không suy ra plugin gây lỗi.

Khi câu nêu hai phần mềm, Coach từng hỏi thừa hoặc lặp lại bước xuất đã xong. coach/editor_choice.py tách vai trò xuất và nhập hoặc thao tác sau khi chuyển. api/teaching.py, api/coaching.py và frontend/src/MixCoach.tsx xử lý lượt hỏi tiếp về project. Kiểm lại bằng test_editor_choice35.py và personal-review35.spec.ts. Chỉ hỗ trợ hai tên rõ ràng trong một bước. Nếu nêu thêm lựa chọn, cần hỏi lại.

af508bc xử lý quy trình hai DAW. Phát hiện thêm đường benchmark MiniLM có thể tính vector cho yêu cầu cần làm rõ dù bộ lọc cuối không cho hiển thị nguồn. coach/hybrid.py đã chặn trước rank_dense và chỉ gửi bước đang hỏi cho encoder cục bộ. Có kiểm thử cho DAW đã loại, nhiều DAW, project, MIDI, WAV và câu chuyển bước.

fc1721b khôi phục 39 khóa chỉ mục. Phát hiện riêng nhầm “muốn” với “muộn”, “về” với “vẽ” và từ “mới” ở phần tự giới thiệu. coach/intent.py, coach/music_terms.py và coach/task_concepts.py xử lý yêu cầu Pattern, thông số Quantize, Key Limiter, từ dẫn và ký hiệu hợp âm. Kiểm tra bằng test_concept_index35 và test_paraphrases35. Vẫn có cụm nhiều nghĩa, cần thêm tín hiệu phân biệt thao tác.

## 2026-12-22 · Lời giảng và thao tác MIDI
fa1f0eb sửa tình trạng chỉ nhận được tên bài nhưng mất nguồn khi nhắc lời giảng đã học. tests/test_concept_index35.py kiểm tra nội dung trùng, phủ định, đổi DAW, thay đổi ký hiệu nốt và thu hồi. Chỉ áp dụng với đoạn đủ dài trỏ tới cùng một chương.
Câu “Tôi muốn thử cổng MIDI Out trong FL Studio” từng chuyển nhầm sang ghi nốt vì bỏ dấu trước lúc nhận dạng động từ. coach/intent.py tách động từ ghi âm khỏi các từ có dấu gần giống, giữ ngữ cảnh thời gian và yêu cầu kiểm tra. Kiểm tra “Em muốn thử thu MIDI” và “Em muốn thử MIDI Out trong Pitcher” trong tests/test_record_intent35.py và frontend/e2e/recording35.spec.ts. “thu MIDI” không dấu vẫn ưu tiên thao tác ghi nốt.

## 2026-12-23 · Hợp âm trong câu tiếng Việt
- Trước khi sửa, viết thường một vòng hợp âm có thể làm mất đích. coach/chord_search.py giới hạn việc chuẩn hóa vào ngữ cảnh ký hiệu và chuỗi. coach/task_concepts.py bổ sung quan hệ giữa nốt, quãng và chức năng. Kiểm lại tests/test_concept_index35.py và tests/test_paraphrases35.py với 40 câu mới và tests/test_natural_requests35.py với lời dẫn của người mới.
- Quan sát ảnh harmonyLive23 cho thấy đúng nguồn nhưng phần giảng dùng ví dụ La thứ khi hỏi Rê thứ. api/pitch_lesson.py, api/coaching.py, coach/minor_cadence.py, frontend/src/MixCoach.tsx tách ví dụ chuyển giọng khỏi đoạn gốc. tests/test_minor_dominant35.py và frontend/e2e/aural35.spec.ts kiểm tra nghe, hỏi tiếp và thu hồi. minorPC23 bắt gặp ví dụ gốc vẫn nhắc La thứ. Giữ nội dung nguồn, thêm nhãn phân biệt. Khi chạy rộng hơn, phát hiện đại từ “Em là người…” làm sai chương. Kiểm tra lại với introMinorFix23.
- Ổ C đầy khi nhiều nhóm Python giữ thư mục tạm và chạy Edge đồng thời. Nhật ký cadenceFull230–3 và cadenceEdge23 có lỗi ghi đĩa, SQLite và bốn ca trình duyệt thất bại. Chỉ dọn vùng tạm pytest đã kết thúc. Tách vùng tạm mỗi nhóm, kiểm dung lượng và chạy trình duyệt riêng.

## 2026-12-23 · Giữ vùng tạm khi kiểm thử lỗi
Cấu hình none dọn lúc kết thúc phiên. Khi bốn nhóm chạy đồng thời, có lúc riêng nhóm cleanFull232 chiếm hơn 900 MB. Chuyển pyproject.toml sang failed để pytest dọn tmp_path của từng ca qua và giữ ca thất bại theo chính sách pytest. Chạy lại cùng 168 tệp trong leanRun230–3. leanMonitor23 không đo được tổng tệp theo ký tự đại diện. leanSample23 lấy mẫu theo bốn đường dẫn cụ thể từ khi lượt chạy đã bắt đầu, khoảng hai giây mỗi lần. Trong 119 mẫu, tổng dung lượng tệp lớn nhất quan sát được 102,11 MiB, mẫu cuối 0 byte. Không coi là đỉnh tuyệt đối hoặc dung lượng của toàn hệ thống.

## 2026-12-23 · WAV đính kèm trong câu hỏi lý thuyết
Trên 1.355 câu tự biên soạn trong tests/teaching_*35.tsv, số lần needs_audio yêu cầu file giảm từ 159 xuống 36. Đây là thống kê hành vi, chưa xác minh mọi ý định. Một số yêu cầu ngắn có thể là câu hỏi về bài đang chọn. coach/intent.py ưu tiên đo cá nhân và mốc thời gian trước khi nhận dạng bài học. tests/test_attachment_lessons35.py so lời hướng dẫn khi có WAV với các lệnh đo thật. frontend/e2e/recording35.spec.ts quan sát Blob tại fetch, vẫn chuyển tiếp nguyên yêu cầu tới FastAPI. Cả postDataBuffer và sizes của Playwright báo 0 cho Blob dài 512.044 byte, nên hai cách đó không đủ xác nhận không gửi âm thanh.

## 2026-12-23 · Nguồn, ghi nốt và xuất tệp
wrapFull230–3 có 5 ca lỗi. Câu “không lấy mọi đầu tiếng” lấn yêu cầu lấy nhịp trong librosa. 6734eec sửa phân biệt yêu cầu khẳng định và phủ định. Một ca hỏi tiếp sau vặn núm trả danh sách trống và một nhóm ví dụ có thêm lỗi nguồn trong lượt chạy đồng thời. recordCheck23 qua 39 ca, stableFull230–3 qua tất cả và recordRepeat23 lặp 120 hội thoại trên bốn luồng dùng cùng chỉ mục, đúng 120/120. Chưa xác định được nguyên nhân một lần mất nguồn. Khi tái hiện, kiểm lỗi đọc chỉ mục, dung lượng và phiên bản dữ liệu trước khi kết luận.
Ảnh wrapOffline23 cho thấy bài xuất từng Insert thiếu tên tùy chọn dù chọn đúng nguồn. Đã sửa ghi chú xuất WAV, thêm cảnh báo thay nhạc cụ khi chuẩn bị MIDI nhiều kênh, phân biệt xuất riêng một Piano roll. Xem stableOffline23/fl-export.png và fl-midi-export.png. exportRed23 lỗi 4/6 trước sửa, exportFix23 qua 114. Chưa thử xuất trực tiếp bằng FL Studio.

## 2026-12-23 · Sau a258fbd
- formCheck23 sai hai cách diễn đạt do “la” không dấu và nốt đón. formRetest23 qua 203. prodContext23 phân nhầm chọn gam từ nốt mở rộng và ứng tác. prodContextB23 qua 4. prodVariants23 nhầm “vẫn để” với “vấn đề”. prodVariantsB23 qua cả 57 câu không dấu.
- soundOffline23 cho thấy D9 bị giải thích bằng G9. ninthRed23 tái hiện năm ca. Đã sửa bằng 71f5d5d. ninthPC23 thiếu thao tác gửi gợi ý. ninthPCb23 sau sửa kiểm đúng D7, D9 và ẩn nhãn khi nghe mù.
- chordOpt23 qua 10/13. Ba ca chờ 5 giây khi máy đồng thời chạy Python, MiniLM, Ollama và Edge. quickCount23 xác nhận cả ba chỉ có một ứng viên. fastRed23 cho thấy nạp mô hình không cần thiết. b486560 tránh thao tác này. fastOpt23 qua 13/13, cùng thời gian chờ. Không thể quy tất cả độ trễ cho riêng bước nạp mô hình.
- Cảnh báo biên WAV ở 35121f9 chỉ dựa trên vị trí đỉnh. Xem EVALUATION.md về giới hạn khi xung rơi đúng mẫu cuối.

- recallRed23 xác nhận khi mở lại hồ sơ đã luyện D9, tiêu đề tự ôn lại là “Xếp nốt G9 từ ký hiệu thế nào?”. Bốn kiểm thử mới thất bại. Đã giới hạn mã bài ôn theo chương và ký hiệu. recallGreen23 qua 53 ca giao diện và 9 ca Edge, xem ảnh ninth-recall.png. reviewPC23 chạy lại lint, unit và build, nhưng PowerShell đã hiểu @pc là tham số mảng. Playwright chưa chạy ca nào với lệnh đó. Đã đặt mẫu lọc trong dấu nháy ở recallPC23.

## 2026-12-23 · Lưu ảnh Edge theo thư mục chạy
recallPC23 có 95 ca qua, 26 ca lỗi ENOENT. Các bài ghép trực tiếp PC_STAGE vào sau đường dẫn tương đối nên gặp hai tên ổ đĩa khi biến này là đường dẫn tuyệt đối trên Windows. frontend/e2e/capture-path.ts phân biệt thư mục chạy với nhãn tệp. Mười tệp dùng chung hàm thay cho nối chuỗi đó. Không đổi nội dung kiểm hoặc thời gian chờ. shotCheck23 qua TypeScript và thử nhãn tương đối với guess-pc. Xem QA-REPORT.md để đối chiếu lượt đầy đủ.

## 3.5.1 · 6773304 và 79a45a4
- Trước sửa tick 1440 ở 1,5 giây bị gán ô 2 phách 1. Sau sửa giữ mặc định 4/4 tới khi có sự kiện và từ chối trước khi tính nếu có đổi nhịp. Mã mixed_meter để trình duyệt hướng dẫn tách tệp.
- Trước sửa đáy tiêu đề ở y=979 tại 1366. Dùng useLayoutEffect đưa nội dung vào vùng nhìn và giữ focus. Lúc đầu gán role status cả khi rỗng tạo hai kết quả cho Analyzer. Chỉ gán khi có thông báo. Sửa trường tùy chọn topic trước khi kiểm tên nhóm.
- Nhầm số ô với số chỉ nhịp và nhầm mục tiêu xếp bè với sáng tác. Phân tích tác vụ trước, xác minh chương khi truy xuất. Không áp dụng gợi ý viết vòng cho câu hỏi về khoảng cách bè hay phối mức kick.
- Hai cảnh báo pytest từ starlette/testclient.py dùng bí danh AnyIO và streamlit/elements/vega_charts.py dùng Altair cũ. Vite bỏ chỉ thị use client của react-router. Không sửa gói phụ thuộc hoặc tắt cảnh báo.

## 3.6 · ed01cb3
Trước sửa, hỏi dễ hơn hoặc đổi độ dài làm mất vòng, đổi xuất riêng sang một bản nghe vẫn dùng hướng dẫn tách kênh. Đã giới hạn dữ kiện phiên, ưu tiên yêu cầu mới, kiểm chương khi quay lại. Mẫu nghe giới hạn 16 ô và 32 giây. Chưa hỗ trợ mọi giọng và mọi cách diễn đạt. Độ chính xác nguồn chính giảm một câu mỗi cấu hình, xem EVALUATION.

## 4.0 beta

- MRR@5 và FL Hit@1 còn đỏ. Cần câu phát triển mở do người độc lập xác minh. Không dùng held để tìm lỗi theo câu.
- meter40 có chênh lệch giữa FFmpeg 7.1 và nội suy 4× tại biên. Tín hiệu sin sai khác tối đa 0,0403 dB. Xung tại biên khối 88,2 kHz lệch 0,4673 dB. Đặt xung ở mẫu cuối cho chênh 84,9673–86,5673 dB, thêm 0,5 giây im lặng thì còn tối đa 0,0673 dB. Đối chiếu tệp có và không đệm bằng tools.peak_reference35. Chưa suy nguyên nhân từ một phép đo và không dùng kết quả này để chứng nhận true peak.
- D không có model thứ hai. Linux, xuất bằng FL Studio thực và thẩm định giảng dạy chưa chạy. Mẫu nghe của lộ trình có tốc độ, giọng riêng. Sổ chỉ giữ số đo và ghi chú khi lưu, không lưu WAV, MIDI hoặc FLP. Ghi chú do người dùng nhập có thể chứa thông tin riêng. Sổ dự án chưa có giao diện xóa từng bản lưu.

### Kiểm tra sau 437bd40

- cancel40 thấy kết nối cục bộ quá 2 giây sau ngắt. Thử ASGI thật qua middleware làm lộ điểm chờ mà mock trả ngay đã bỏ qua. Đổi giám sát của yêu cầu Ollama sau khi đã đọc body sang nhận trực tiếp sự kiện http.disconnect. Không đổi truy xuất, prompt của người dùng hoặc chấm điểm. cancelRed40 thất bại đúng chỗ, cancelGreen40 qua. liveCancel40 đo 218 ms nhưng bước sau yêu cầu hai nguồn khi đề bài chỉ liệt kê tên. cancelDiag40 ghi 47 ms, Qwen thật với một nguồn. Dùng yêu cầu so sánh rõ ở lượt sau hủy, kiểm hai mã fl-delay3 và fl-verb2. cancelPair40 qua cả hai điều kiện, 47 ms.
- pc40 một worker mất 26 s riêng bài recovery. checkPC40 hai worker chạm mức 30 s sau khi đã hiện Đạt mục tiêu, trong kịch bản mở 7 tiến trình Python lần lượt. Đặt riêng 60 s cho toàn kịch bản, giới hạn mỗi restart 10 s và giữ nguyên kiểm lại đúng một kết quả sau từng lần khởi động. Không đổi timeout của ứng dụng hoặc ca khác.
