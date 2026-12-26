# Nhiệm vụ Codex • DAW Learning từ Zero đến Pro, tự sản xuất nhạc khi tắt AI

Hãy trực tiếp nâng cấp giáo trình, bài tập, giao diện học và kiểm thử trong repository [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-8-teacher-pc), lấy nhánh `feature/daw-learning-8-teacher-pc` làm mốc. Hãy làm việc như một kỹ sư phần mềm phụ trách sản phẩm giáo dục âm nhạc, đồng thời chịu trách nhiệm về tính đúng đắn của nội dung và cách đánh giá học viên. Viết nội dung cho người học bằng tiếng Việt tự nhiên. Dùng FL Studio trên Windows làm DAW chính.

**Mục tiêu đầu ra** là người học có thể mở một project trống, xác định ý đồ, tự viết và phát triển chất liệu âm nhạc, chọn tiếng, phối khí, thu hoặc biên tập, mix, kiểm tra bản xuất, nhận phản hồi và bàn giao sản phẩm. Họ phải làm lại được trên một đề khác, giải thích được quyết định và tự phát hiện điều cần sửa. “Pro” là tên cấp học và mức thử thách nghề nghiệp. Chỉ công bố kết quả đào tạo thực tế khi có bằng chứng.

## 1. Bắt đầu bằng một lượt kiểm tra có tác dụng thực tế

1. Đọc các tệp AGENTS.md áp dụng, kiểm tra nhánh, HEAD, trạng thái Git, công việc dở và tài liệu chạy thử. Nếu đã ở nhánh hậu duệ dành cho nhiệm vụ này, tiếp tục ở đó. Giữ nguyên thay đổi của người dùng. Tránh reset, ghi đè, tự merge, push hoặc phát hành. Nếu khác nhánh, cô lập thay đổi trên nhánh làm việc cục bộ hoặc worktree phù hợp khi có thể.
2. Xác minh cấu trúc hiện hành trước khi sửa. Bắt đầu từ README.md, TASKS.md, docs/CURRICULUM_SPEC.md, docs/coach-roadmap/v8, coach/curriculum.py, coach/lesson_guides.tsv, coach/lesson_checks.tsv, coach/lesson_resources.tsv, coach/learning_path.py, coach/rubric75.py, coach/review76.py, api/studies75.py, frontend/src/songCourse.ts, FirstSong.tsx, Studies.tsx, LessonBody.tsx và các test liên quan. Tìm mã thay thế nếu tên đã đổi.
3. Đi theo luồng thật từ dữ liệu tới màn hình. Lập bảng nội dung được khai báo, nội dung thực sự mở được trên React, nội dung chỉ có ở Streamlit, bài có tương tác, bài chỉ đọc, cách lưu và khôi phục. Đừng suy ra rằng một tính năng đã có mặt ở cả hai giao diện chỉ vì có mã Python.
4. Mốc tham khảo 8.0 có 65 kỹ năng gồm 15 cơ bản, 37 trung cấp, 13 nâng cao, lộ trình bài nhạc đầu tiên 10 chặng, 5 phong cách, cùng các bài luyện tai và bài nộp. Đếm lại trên HEAD và công bố chênh lệch. Lập bảng ánh xạ từng ID cũ sang bài mới, ghi rõ giữ, mở rộng, tách hay dùng chung. Không cộng trùng bài từ nhiều màn hình.
5. Chạy kiểm thử nền phù hợp trước khi thay đổi. Xác định điều kiện nào phụ thuộc Windows, thiết bị nghe hoặc FL Studio. Làm tiếp các phần có thể thực hiện trong môi trường hiện tại. Ghi rõ lỗi có từ trước.
6. Sau kiểm tra, triển khai ngay một luồng học hoàn chỉnh từ mở bài đến lưu, đóng, mở lại và làm đề mới. Tiếp tục các đợt tiếp theo trong cùng phiên khi khả thi. Không dừng sau kế hoạch, tài liệu, giao diện mẫu hoặc một loạt tiêu đề.

## 2. Các điều kiện bắt buộc của chế độ tự học

- Sau khi cài đặt, toàn bộ đường học chính chạy cục bộ khi ngắt Internet, không cài Ollama, không có trọng số model, MiniLM, embedding, LLM, API key hay GPU. Cho phép kết nối loopback của ứng dụng. Không tự tải model, tài nguyên học hay font. Không gọi model để xếp bài, tạo đề, giải thích, chấm bài hoặc khôi phục tiến độ.
- Đặt “Tự làm nhạc” ở vị trí dễ thấy. Người học vào được từ màn hình chính mà không cần mở chat. Ẩn điều khiển AI trong luồng này, giữ các chức năng AI cũ ở khu vực riêng. Khi mở một bài từ đường dẫn trực tiếp hoặc tải lại trang, điều kiện tắt AI vẫn có hiệu lực ở cả client lẫn server.
- Dùng bài biên soạn sẵn, quy tắc rõ ràng, phép đo có thể kiểm tra, câu hỏi gợi mở, nghe A/B, nhật ký và nhận xét của con người. Học viên tự đưa ra quyết định. Không có nút làm hộ beat, hòa âm, phối khí, mix hoặc hoàn thiện bài nộp.
- Ưu tiên plugin có sẵn trong phiên bản FL Studio người học đang dùng. Với công cụ tùy phiên bản, nêu phương án tương đương. Cho phép học bằng chuột, bàn phím máy tính và tai nghe. Nếu cần mic, giọng ca, loa thứ hai hay người cộng tác, nói rõ trước khi bắt đầu. Có nhánh thay thế để tập phần tương đương và ghi rõ kỹ năng nào chưa được kiểm chứng.
- Dùng tài nguyên đã có quyền sử dụng trong repo, tệp hợp lệ do người học chọn hoặc tín hiệu thử phi âm nhạc phục vụ đo lường. Với bài sáng tạo, để học viên tự viết, chơi, thu và xuất. Không tải nhạc có bản quyền, dùng tài sản chưa rõ quyền, tự động soạn sẵn sản phẩm âm nhạc hoặc lưu tệp học viên vào Git. Nếu thiếu học liệu, thiết kế phương án thực hành bằng tài nguyên hợp lệ và ghi phần còn thiếu.
- Tôn trọng mô hình lưu trữ cục bộ hiện có. Không tự ghi âm hoặc lưu audio/MIDI thô. Giải thích tệp nào cần chọn lại sau khi mở ứng dụng. Giữ bản sao thử riêng cho kiểm thử. Không chạy migration thử trên thư viện cá nhân.

## 3. Quy mô và cách tính 350 bài

Mục tiêu là **350 bài học hoàn chỉnh** trên sáu cấp, bao gồm bài cũ đạt chuẩn sau khi ánh xạ. Dùng 35 học phần, mỗi học phần 10 bài làm khung biên soạn. Mỗi mã dưới đây là một học phần. Mỗi bài có một mục tiêu thực hành riêng. Một bài có thể xuất hiện ở nhiều lộ trình nhưng chỉ được tính một lần.

Một câu hỏi trắc nghiệm, một level khó hơn của cùng câu, việc đổi BPM, giọng, nhạc cụ, ngôn ngữ hay tên thể loại không tự tạo thành bài mới. Năm dạng luyện tập ở mục 5 thuộc bài hoặc chuỗi bài, không nhân số lượng. Đồ án có thể dùng làm bài tích hợp trong 350 bài nếu nó có mục tiêu riêng. Các sản phẩm đầu ra ở mục 4 là yêu cầu thực hành, không tự cộng thêm vào số bài.

Mỗi học phần phải có phần luyện nghe, thao tác DAW, sửa lỗi và ít nhất một nhiệm vụ độc lập. Phân bổ theo đặc thù chuyên môn. Không sao chép cùng một bài thành mười phiên bản khác tên. Để các bài dùng chung một sản phẩm đang phát triển khi hợp lý, có bản lưu trước và sau từng quyết định.

### Level 0 • Chưa biết gì • 20 bài

| Mã | Học phần | Kỹ năng cần dạy và kiểm chứng |
|---|---|---|
| Z01 | Buổi đầu với FL Studio | Chọn thiết bị, đặt mức nghe vừa phải, mở project trống, tên và vị trí lưu, Browser, Channel Rack, Piano roll, Playlist, Mixer, Pattern và Song, phát đúng vùng, lưu phiên bản, đóng và mở lại. |
| Z02 | Nghe, đếm và đưa âm thanh vào dự án | Âm thanh và MIDI, nguồn phát và hiệu ứng, cao/thấp, to/nhỏ, dài/ngắn, pulse, tempo, ô nhịp, click, nhận diện vai trò trống và bass, kéo audio vào Playlist, xử lý mất tiếng, xuất WAV và nghe lại. |

### Level 1 • Nền tảng • 50 bài

| Mã | Học phần | Kỹ năng cần dạy và kiểm chứng |
|---|---|---|
| F01 | Nhịp và tai nghe | Giữ phách, phách mạnh/nhẹ, chia phách, khoảng nghỉ, đếm qua điểm nối, nghe sớm/trễ, ghi lại lỗi và thu lại. |
| F02 | Cao độ và bàn phím | Tên nốt, quãng tám, cung và nửa cung, quãng, âm chủ, trưởng/thứ, âm giai, gõ hoặc hát lại, đối chiếu số MIDI khi nhãn quãng tám khác nhau. |
| F03 | Hợp âm và câu nhạc | Hợp âm ba, thế đảo đơn giản, nốt chung, vai trò bass, hợp âm và giai điệu, nhắc lại và biến đổi, kết câu. |
| F04 | Lập trình nhạc cụ | Độ dài, velocity, snap, quantize có kiểm soát, pattern trống, tương quan kick/bass, humanize có mục đích, vòng lặp liền mạch. |
| F05 | Tín hiệu và cân bằng | Input, insert, bus, master, clipping, fader, pan, mute/solo, nghe mono, cân mức A/B, lưu và kiểm tra bản xuất. |

### Level 2 • Từ loop đến demo • 70 bài

| Mã | Học phần | Kỹ năng cần dạy và kiểm chứng |
|---|---|---|
| P01 | Phân tích bài tham khảo | Tự chọn tệp hợp lệ, đánh dấu cấu trúc, mật độ, vai trò âm sắc và khoảng trống, diễn đạt thành yêu cầu riêng, tránh sao chép. |
| P02 | Drum programming và groove | Điểm nhấn, ghost note, swing, nhịp thẳng và chia ba, quan hệ giữa các bè trống, fill, giữ groove khi đổi đoạn. |
| P03 | Bass và vùng trầm | Cao độ, trường độ, âm vực, tương tác với kick, đuôi 808, lựa chọn âm sắc, kiểm low end trên nhiều hệ thống khi có điều kiện. |
| P04 | Melody, lời và hook | Motif, đường nét, câu hỏi–đáp, khoảng thở, trọng âm lời Việt, độ rõ của lời, khả năng hát lại, phát triển hook qua nhiều đoạn. |
| P05 | Chọn tiếng và thiết kế âm thanh | Vai trò nhạc cụ, nguồn âm, envelope, filter, transient, texture, layering, cắt sample hợp lệ, thay tiếng khi mix quá chật. |
| P06 | Bố cục và năng lượng | Thoát vòng lặp, intro, verse, pre-chorus khi phù hợp, hook, bridge, outro, cách tạo tương phản, chuyển đoạn bằng thêm hoặc bớt chất liệu. |
| P07 | Sản xuất demo | Chọn mục tiêu, giới hạn số lớp, thu hoặc lập trình lead, cân bằng ban đầu, kiểm điểm nối, lấy phản hồi và chốt một phiên bản có mở đầu và kết thúc. |

### Level 3 • Sản xuất độc lập • 80 bài

| Mã | Học phần | Kỹ năng cần dạy và kiểm chứng |
|---|---|---|
| I01 | Hòa âm ứng dụng | Chức năng, hợp âm 7 và mở rộng, thế đảo, dẫn bè, tension và release, thay thế hợp âm để hỗ trợ melody. |
| I02 | Piano và biểu cảm | Phối hợp hai tay, đệm theo lead sheet, comping, arpeggio, pedal, âm vực, cảm giác chạm, thu và sửa mà giữ ý đồ biểu diễn. |
| I03 | Phối khí toàn bài | Đường phát triển qua nhiều đoạn, câu đáp, đối âm đơn giản, điểm nhìn của người nghe, thay đổi mật độ, viết lại đoạn hai, kết bài. |
| I04 | Thu và biên tập vocal | Chuẩn bị phiên thu, vị trí mic, lấy nhiều take, comping, hơi thở, timing, cao độ và phụ âm, kiểm với nhạc nền. |
| I05 | Mixing cân bằng và EQ | Routing, headroom, phổ, che lấp, sửa bằng chọn tiếng hoặc phối khí trước, so EQ ở cùng độ lớn cảm nhận. |
| I06 | Dynamics và không gian | Attack, release, compression, sidechain, transient, reverb, delay, chiều sâu, panorama, automation và kiểm mono. |
| I07 | Nghe phản biện và sửa mix | Chọn đoạn tương đương của reference, ABX khi thích hợp, ghi mốc nghe, lập giả thuyết, ưu tiên một lỗi, thử lại ở bối cảnh khác. |
| I08 | Hoàn tất bài độc lập | Quản lý phiên bản, tự đặt hạn, xuất pre-master, kiểm đầu/đuôi, trình bày hai lựa chọn nghệ thuật, nhận phản hồi và bảo vệ bản cuối. |

### Level 4 • Nâng cao • 80 bài

| Mã | Học phần | Kỹ năng cần dạy và kiểm chứng |
|---|---|---|
| A01 | Tái hòa âm | Secondary dominant, modal interchange, tritone substitution, passing chords, extended và altered chords, nhiều phương án cho cùng một giai điệu, giải thích cách xử lý nốt căng. |
| A02 | Chuyển giọng và viết bè | Chuyển giọng qua hợp âm chung hoặc trực tiếp, giọng xa, bass pedal, bè trên, harmonic rhythm, đổi tông phù hợp âm vực và cao trào. |
| A03 | Groove chuyên sâu | Microtiming, tương quan sớm/trễ giữa các bè, nhịp chồng, nhịp lẻ khi có mục đích, biến đổi groove theo ca từ, kiểm sự nhất quán khi đổi tempo. |
| A04 | Bản sắc âm thanh | Tạo bảng âm sắc riêng, resampling từ nguồn hợp lệ, xử lý song song, tương phản âm sắc, layer có kiểm pha, tạo độ mới bằng cách bỏ lớp. |
| A05 | Vocal production nâng cao | Chỉ đạo take, giữ cá tính, bè đôi, bè hòa âm, ad-lib, xử lý âm gió, độ rõ lời, hiệu ứng cuối câu, phối khí nhường chỗ cho giọng. |
| A06 | Mix nâng cao | Bus, saturation, parallel compression, dynamic EQ, multiband, mid/side, tương tác pha, automation theo câu, so với cách xử lý đơn giản hơn. |
| A07 | Mastering và kiểm tra bản giao | Loudness và động học, limiter, clipping, peak nội suy và giới hạn, độ cân bằng âm sắc qua thiết bị, định dạng, bản nén, độ nhất quán giữa các bài. |
| A08 | Thực hành theo phong cách | Cùng một yêu cầu, đề xuất hai hướng phối có chủ đích. Đổi phong cách mà giữ nhận diện giai điệu, lập luận về groove, hòa âm, giọng, không gian và đối tượng nghe. |

### Level 5 • Thực hành nghề nghiệp • 50 bài

| Mã | Học phần | Kỹ năng cần dạy và kiểm chứng |
|---|---|---|
| R01 | Làm việc từ brief | Làm rõ mục đích, khán giả, lịch, giới hạn âm vực, định dạng, tiêu chí duyệt, mâu thuẫn của đề, phương án cắt giảm khi thiếu thời gian. |
| R02 | Làm việc với nghệ sĩ | Chuẩn bị buổi thu, nhận diện ưu tiên của ca sĩ, hướng dẫn có tôn trọng, quản lý take, chọn phương án theo câu chuyện và phản hồi. |
| R03 | Sửa bài theo phản hồi | Chuyển các câu như “chưa đủ mở” thành giả thuyết nghe được, đề xuất hai cách sửa, ghi thay đổi, so sánh mù, xử lý ý kiến mâu thuẫn. |
| R04 | Quản lý và bàn giao | Thu gọn project, đặt tên, stems, instrumental, bản nghe thử, thông tin nguồn và credit, quyền sử dụng, manifest, kiểm mở lại và phục hồi. |
| R05 | EP và portfolio | Định hướng nghệ thuật, chọn bài, tạo thống nhất mà giữ khác biệt, thứ tự bài, nghe xuyên suốt, nhật ký sản xuất và trình bày case study. |

### Phong cách cắt ngang các cấp

Duy trì Pop R&B, Neo-Soul, Modern Pop, Trap và Pop Ballad. Bổ sung dần Funk, Disco, City Pop, Hip-hop, EDM, Indie, V-Pop, C-Pop và phối khí đương đại có chất liệu Á Đông. Mỗi phong cách cần có một đề nghe, một bài thay đổi quyết định phối khí và một đề độc lập. Chỉ ghi đã hỗ trợ khi cả ba dùng được. Không áp một tempo, nhạc cụ, thang âm hay cách mix cố định cho cả nền văn hóa. Không tự gán nguồn gốc cho chất liệu khi chưa kiểm chứng.

Dùng một tình huống xuyên suốt tùy chọn là Pop R&B hiện đại, hơi retro, sáng vừa phải, có groove Funk và nét Việt Nam hoặc Đông Á, không dùng saxophone. Người học tự chọn cách thể hiện qua phát âm, khoảng nghỉ, luyến, cách phân vai và âm sắc. Yêu cầu giải thích hai lựa chọn cụ thể và nghe thử khi bỏ một yếu tố. Đây là một đề thực hành, không áp cho mọi học viên.

## 4. Sản phẩm theo cấp và bài thi không có mẫu

| Cấp | Sản phẩm cần lưu trong hồ sơ | Cách kiểm tra độc lập |
|---|---|---|
| 0 | Một project mở lại được và một WAV nghe được | Bắt đầu lại từ project trống, tự tìm và sửa một nguyên nhân mất tiếng, chỉ đúng tệp vừa xuất. |
| 1 | Năm loop có mục đích khác nhau | Làm vòng mới không nhập MIDI đáp án, đánh dấu điểm nối và tự phát hiện một lỗi nhịp hoặc cân bằng. |
| 2 | Năm demo có cấu trúc và điểm kết, gồm ít nhất một bản phát triển từ loop cũ | Tự hoàn thiện một demo mới khi đổi ít nhất hai điều kiện, chẳng hạn vai trò lead và cách tạo tương phản. |
| 3 | Năm bài hoàn chỉnh, mỗi bài có mục tiêu, ít nhất hai phiên bản và quyết định cuối | Một đề mới từ project trống, có giới hạn thời gian tự chọn, không mở lời giải, tự nghe và sửa sau một lần nghỉ. |
| 4 | Ba sản phẩm theo ba brief khác nhau | Một đề tập trung vào nghệ sĩ hoặc lead, một đề đổi phong cách, một đề sửa bản phối có vấn đề. Mỗi đề cần chọn giữa ít nhất hai giải pháp hợp lý. |
| 5 | Một EP tối thiểu ba bài và portfolio kèm lịch sử sửa, thông tin nguồn và gói giao | Có thay đổi yêu cầu giữa chừng, nhận phản hồi, giao lại phiên bản và kiểm mở gói. Nếu dùng brief mô phỏng hoặc tự phản biện, ghi đúng trạng thái. |

Các sản phẩm có thể phát triển từ bản trước. Ghi quan hệ phiên bản, không biến nhiều lần xuất cùng nội dung thành nhiều dự án độc lập. Bài thi chuyển giao phải có chất liệu hoặc bối cảnh mới. Luôn cho phép học viên tự học, tự xuất và hoàn thành các mốc tự kiểm khi không có người duyệt.

## 5. Mẫu bài học và nguyên tắc giảm dần hướng dẫn

Mỗi bài hiển thị tên dễ hiểu, mục tiêu nghe được, thời lượng dự kiến, đầu vào, nơi thao tác, sản phẩm cần nộp, tiêu chí thành công và cách sửa khi bí. Cho người mới thấy ngay thao tác đầu tiên. Dùng từ Việt trước, kèm đúng tên điều khiển tiếng Anh của FL Studio khi cần. Nêu phiên bản đã xác minh, tránh bịa đường dẫn menu. Giải thích thuật ngữ ở lần xuất hiện đầu tiên.

Thiết kế năm dạng thực hành theo thứ tự dưới đây. Mỗi bài chỉ đánh dấu những dạng phù hợp, mỗi học phần phải bao phủ cả năm và có bài tự làm thực sự.

1. **Nhận biết.** Nghe hoặc quan sát, dự đoán thay đổi trước khi xem số đo. Với nghe mù, giấu tên tệp gợi ý, đáp án, mốc, đồ thị tiết lộ, lời nhắc và nút tải đáp án đến khi chốt lựa chọn. Giữ điều khiển bàn phím và nhãn trung tính cho trình đọc màn hình.
2. **Làm theo.** Nêu từng thao tác, kết quả mong đợi và dấu hiệu khi làm sai. Thay một yếu tố mỗi lần nếu đang cô lập nguyên nhân.
3. **Biến đổi.** Thay bối cảnh hoặc điều kiện âm nhạc. Hỏi người học dự đoán trước, nghe lại và giải thích vì sao giữ hoặc bỏ.
4. **Sửa lỗi.** Đưa triệu chứng và dữ kiện đủ dùng, chưa tiết lộ thủ phạm. Yêu cầu ít nhất hai giả thuyết với bài phức tạp, một phép thử loại trừ và bản sửa so được với bản cũ.
5. **Tự sáng tạo.** Chỉ đưa brief, giới hạn, mục tiêu và tiêu chí. Không có đáp án MIDI, project dựng sẵn hay chuỗi thao tác bắt buộc. Sau khi nộp, người học tự đánh dấu mốc nghe, chọn một thay đổi và bảo vệ quyết định.

Gợi ý có ba mức mở chủ động, lần lượt là câu hỏi định hướng, cách kiểm tra, thao tác cụ thể. Ghi mức hỗ trợ cao nhất theo từng lượt. Mở công cụ tiếp cận, chú giải thuật ngữ hoặc xử lý lỗi kỹ thuật không đồng nghĩa cần trợ giúp âm nhạc. Nếu xem lời giải, vẫn được hoàn thành lượt luyện và có đề khác để thử lại độc lập.

Đầu mỗi cấp có bài chẩn đoán thực hành để người có kinh nghiệm vào đúng phần còn yếu. Cho phép học thẳng, xem lại bài nền và đổi hướng học. Khi bỏ qua, lưu lý do nếu phù hợp, không trao thành thạo. Dùng lịch ôn hiện có, thêm lần thực hiện lại sau ít nhất 48 giờ với đề đã đổi cho kỹ năng trọng tâm. Cho phép luyện ngay trong thời gian chờ.

## 6. Ba bài chuẩn phải làm chạy được trong ứng dụng

### Bài A • Z01 • Bấm Play nhưng không nghe tiếng

- Đầu vào là một project thử và một tệp âm thanh ngắn hợp lệ trên máy. Cho phép người học dùng bản thu của mình. Giải thích cách phát ở mức vừa phải và cách dừng.
- Lượt có hướng dẫn yêu cầu đặt tệp lên Playlist, phát ở Song, nhìn đồng hồ tín hiệu của kênh và Master, tắt rồi bật lại một kênh, lưu một bản riêng. Nêu sự khác nhau giữa tắt kênh, phát sai vùng và chọn sai chế độ.
- Đề mới yêu cầu tìm nguyên nhân mất tiếng trong một tình huống khác. Nếu ứng dụng không có kết nối trực tiếp với FL Studio, sử dụng câu hỏi phân nhánh dựa trên những gì người học quan sát, yêu cầu họ thực hiện lại trong DAW. Không tuyên bố đã đọc trạng thái Mixer.
- Đầu ra gồm WAV nghe được, đường đi tín hiệu người học tự mô tả và một bước kiểm tra họ đã dùng. Đo có tín hiệu chỉ là một phần bằng chứng. Yêu cầu đóng, mở lại và nghe chính bản giao.

### Bài B • P02 • Vì sao bass và kick chưa ăn nhau?

- Học viên dùng loop tám ô của mình. Ghi vị trí cần nghe trước khi xem đồ thị. Xuất A, chọn một thay đổi về điểm vào hoặc độ ngân của một nốt bass, xuất B cùng vùng, cùng tempo, giữ các yếu tố còn lại.
- Nghe solo, nghe ghép, sau đó nghe trong toàn mix. So A/B cùng mức hợp lý. Khi không có stem hoặc MIDI xác nhận, mô tả điều có thể nghe được và giới hạn suy luận.
- Hiển thị số đo riêng cho nhát thiếu, thừa, sớm, trễ, độ lệch có dấu và thay đổi theo từng ô. Không mặc định bản sát lưới nhất là hay nhất. Hỏi “Bản nào làm đầu kick rõ hơn mà vẫn giữ độ lơi bạn muốn? Bạn nghe thấy ở đâu?” Chấp nhận giữ A nếu có lý do.
- Lượt chuyển giao đổi tempo và kiểu nhấn, tự làm một đoạn mới không có mẫu đích. Ghi giải thích của người học cùng kết quả tự kiểm.

### Bài C • A01 kết hợp R03 • Bản phối có màu riêng mà giọng vẫn rõ

- Dùng tình huống R&B ở mục 3 với một đoạn hát hoặc lead hợp lệ do học viên chọn. Giữ nguyên phần chính để đối chiếu. Học viên tự làm hai bản đệm khác cách dẫn bè, khoảng trống hoặc chức năng hòa âm. Không cung cấp sẵn vòng hợp âm hay giai điệu hoàn chỉnh.
- Ghi hai mốc nghe cụ thể. Mốc thứ nhất cần giải thích tác dụng của điểm căng và cách xử lý. Mốc thứ hai đánh giá phần đệm có tranh chỗ với giọng hay không. Nghe cân mức, thử mono và thử bỏ một lớp.
- Sau lượt đầu, đưa phản hồi mô phỏng “Đoạn điệp khúc cần mở hơn nhưng giọng vẫn gần, giữ nguyên tempo”. Học viên đề xuất hai cách sửa, chọn một, xuất bản mới và giải thích cái giá phải trả. Khuyến khích giữ phương án cũ khi có bằng chứng nghe thuyết phục.
- Lượt độc lập dùng chất liệu khác và một giới hạn mới. Chấm theo độ phù hợp brief, tính mạch lạc, độ rõ của lead, hiệu quả khi so A/B và lý do lựa chọn. Tách tự đánh giá khỏi nhận xét của người nghe khác.

## 7. Chấm bài có căn cứ và theo dõi năng lực

Phân biệt bốn loại bằng chứng trên màn hình và trong dữ liệu.

| Loại | Có thể ghi nhận | Giới hạn |
|---|---|---|
| Đo tự động | Định dạng, khoảng im lặng, timing MIDI, mức đỉnh, chênh lệch âm lượng và các chỉ số có thuật toán phù hợp | Nêu đơn vị, điều kiện, sai số và nguồn. Không suy diễn phong cách, cảm xúc hoặc chất lượng nghệ thuật từ một số đo. |
| Tự nghe | Mốc cụ thể, điều nghe được, giả thuyết, lựa chọn, lý do, mức chắc chắn | Ghi là tự đánh giá. Không tự điền lời nhận xét thay học viên. |
| Làm lại độc lập | Đề khác, lượt khác, không xem lời giải, sản phẩm riêng, giải thích và tự sửa | Không coi cùng một tệp đổi tên là lần làm độc lập. Khác dấu nhận diện tệp cũng chưa tự chứng minh độc lập. |
| Người duyệt | Nghe, xem bằng chứng, ghi đánh giá và lý do | Chỉ xác nhận khi có người thật thực hiện. Không sinh phiếu đánh giá giả, không buộc có người duyệt để được học tiếp. |

Mỗi bài chọn tiêu chí phù hợp từ các trục thực hiện kỹ thuật, nghe và xác định vấn đề, quyết định âm nhạc, tự sửa, giải thích và vận dụng sang bài khác. Viết mô tả quan sát được cho từng mức của từng tiêu chí. Ví dụ cho trục tự sửa:

| Mức | Biểu hiện |
|---|---|
| Chưa đủ dữ liệu | Thiếu bản cần so hoặc hai bản không cùng điều kiện. Chỉ rõ cách bổ sung. |
| 0 | Đã thử và có đủ bằng chứng nhưng chưa xác định được vấn đề cụ thể. |
| 1 | Sửa được sau khi xem hướng dẫn trực tiếp và chỉ ra chỗ đã sửa. |
| 2 | Tự chọn được thay đổi, so trước/sau cùng mốc và giải thích vì sao giữ hay bỏ. |
| 3 | Tự phát hiện vấn đề trong đề mới, kiểm một giả thuyết khác và đánh giá tác dụng phụ trong toàn bài. |

Tách “đã xem”, “đã luyện có hỗ trợ”, “đã nộp”, “đã tự kiểm”, “đã làm lại độc lập”, “đã được xác nhận” và “bỏ qua”. Ánh xạ vào trạng thái sẵn có thay vì phá lịch sử. Phân biệt kỹ năng người học tự khai với kỹ năng đã được xác nhận. Giữ nguyên yêu cầu duyệt ít nhất hai lần thực hiện độc lập và lý do bằng văn bản nếu hệ thống đang áp dụng. Với học viên tự học, hiển thị thành quả tự kiểm đầy đủ. Không dùng số phút, điểm trắc nghiệm, checklist, XP hoặc một tệp đạt thông số để cấp chứng nhận.

Khi người học gặp khó, đưa một hành động kế tiếp có lý do. Nếu còn thiếu dữ liệu, giúp chuẩn bị đúng đầu vào. Nếu sai thao tác, dẫn tới bài nền đúng chỗ. Nếu hiểu nhưng chưa nghe ra, quay lại cặp so sánh dễ hơn. Nếu làm được hai lần, đề nghị áp dụng vào project khác. Các quy tắc phải kiểm thử được và người học luôn có quyền chọn bài khác.

## 8. Hai vấn đề cần tái hiện và sửa nếu còn tồn tại

### 8.1. Timing của hi-hat

Kiểm tra cách tính chênh lệch tập hợp trong `coach/rubric75.py`. Ở bản đã xem, một onset lệch một tick có thể tạo hai vị trí khác lưới. Giữ chỉ số khớp lưới tuyệt đối nếu bài cần, ghi rõ tên và tách khỏi số nhát chơi lệch. Không làm mất khả năng đọc báo cáo cũ.

- Ghép onset một–một theo vai trò nhạc cụ, kênh, cao độ và thời gian trong cửa sổ công bố trước. Khi có nhiều ứng viên, ưu tiên số cặp hợp lệ lớn nhất rồi tổng sai lệch tuyệt đối nhỏ nhất, có quy tắc phá hòa ổn định. Không dùng lại một onset. Kiểm tra cả hai phía ranh giới ô nhịp.
- Tách cửa sổ dùng để ghép khỏi dung sai để kết luận đúng bài. Với bài theo lưới, có thể yêu cầu chính xác. Với bài biểu cảm, xem quan hệ với bè mốc và ý đồ. Tránh dùng một ngưỡng mili giây chung cho mọi thể loại.
- Với tempo cố định, `delta_ms = delta_ticks * 60000 / (BPM * PPQ)`. Với tempo thay đổi, dùng bản đồ tempo nếu được hỗ trợ, nếu không thì báo giới hạn. Dương là trễ, âm là sớm. Chỉ hiển thị độ chính xác phép đo cho phép.
- Viết test tại PPQ 480, 120 BPM, đặt cửa sổ ghép đủ lớn và mốc thử đủ xa các mốc khác. Khớp tuyệt đối cho sai lệch 0. Trễ 1 tick cho một nhát đã ghép, khoảng +1,04 ms, không thiếu/thừa. Trễ 50 tick cho một nhát khoảng +52,08 ms khi còn trong cửa sổ. Thêm ca sớm, thiếu, thừa, trùng, sát biên, hai ứng viên tranh cùng một nốt, chia ba và PPQ khác. Tách trường hợp ngoài cửa sổ. Giới hạn chi phí xử lý dữ liệu đầu vào.
- Giữ bài MIDI bốn ô 120 BPM như một bài có ràng buộc rõ. Nếu thêm bài tự do, tạo cấu hình riêng, không nới âm thầm điều kiện của bài cũ. Tránh suy luận chất lượng mix từ MIDI.

### 8.2. Giải thích đúng vị trí đã chọn

Kiểm tra `Studies.tsx`, `api/studies75.py` và `coach/review76.py`. Khi chọn ô 3 rồi nhấn “Tại sao?”, lời giải phải bám đúng ô 3, kể cả khi ô 4 đang được ưu tiên. Chuyển ID mục đã chọn và revision của lượt nộp theo hợp đồng phù hợp. Server kiểm tra ID thuộc báo cáo đang mở. Mục không hợp lệ hoặc dữ liệu đã thay đổi phải có thông báo, không lặng lẽ trả lời ô khác. Tách “Vì sao ở đây?” và “Nên sửa gì trước?”. Không gửi audio hoặc gọi model cho lời giải tự học. Có test cho đổi ô liên tục, bản A/B mới, phản hồi đến muộn và hủy thao tác.

## 9. Giao diện và triển khai kỹ thuật

- Tích hợp vào lộ trình có sẵn, đặc biệt “Làm bài nhạc đầu tiên”, cây kỹ năng, luyện tai, lịch học, lịch sử A/B và portfolio. Tránh tạo một ứng dụng thứ ba, một danh sách 350 thẻ độc lập hoặc một phiên bản dữ liệu khác cho mỗi giao diện.
- Trên màn hình đầu có “Tôi chưa từng dùng DAW”, “Tôi đã biết làm beat”, “Tôi muốn hoàn thiện bài đang làm” và “Kiểm tra trình độ”. Cho người học tìm theo mục tiêu, thể loại, thời gian và thiết bị. Màn hình hôm nay ưu tiên một nhiệm vụ thực tế và nút tiếp tục đúng chỗ.
- Trên màn hình bài học luôn rõ việc cần làm, cần nghe gì, nộp gì và làm gì khi gặp khó. Phần lý thuyết dài thu gọn được. Có nhìn lại A/B, đánh dấu mốc, ghi chú, lưu nháp, cảnh báo rời trang, trạng thái lỗi giữ bản tốt trước đó. Khi tệp mới thất bại, gắn nhãn kết quả cũ để không gây nhầm.
- Bài từ Level 3 trở lên có chế độ “Chỉ xem đề”. Ẩn gợi ý mặc định, cho phép mở theo yêu cầu và ghi lại mức hỗ trợ. Màn hình hồ sơ cho thấy bằng chứng nào còn thiếu, sản phẩm đã hoàn thiện và việc tiếp theo. Đảm bảo điều khiển bàn phím, độ tương phản, không phân biệt A/B bằng màu đơn thuần, có nút dừng và không tự phát âm thanh.
- Tái sử dụng cấu trúc hiện có. Nếu cần mở rộng, dùng dữ liệu có kiểu, tách nội dung khỏi logic hiển thị, một nguồn dữ liệu chuẩn. Giữ DSP độc lập với UI. Chọn định dạng phù hợp repo và tạo kiểm tra tự động cho dữ liệu.
- Mỗi bài có ID ổn định, phiên bản nội dung, ID liên kết cũ, cấp, học phần, mục tiêu, tiên quyết, thời lượng, thiết bị, đầu vào và quyền sử dụng, giải thích, thao tác DAW, mốc nghe, lỗi hay gặp, hướng khắc phục, gợi ý, bài nộp, tiêu chí, giới hạn, đề chuyển giao và quy tắc ôn. Trường không áp dụng cần lý do rõ ràng. Mỗi bài chỉ hiển thị dữ liệu cần ở bước hiện tại.
- Mỗi lượt làm gắn hồ sơ, project, phiên bản bài, phiên bản đề, thời điểm, mức hỗ trợ, bằng chứng đo, tự nhận xét, lựa chọn A/B và quan hệ với lượt trước. Luôn tách dữ liệu thử và dữ liệu thật. Tôn trọng cấu hình lưu cục bộ, không đổi nghĩa các đánh giá cũ. Hỗ trợ đọc dữ liệu trước nâng cấp, thử chạy nâng cấp hai lần, sao lưu và khôi phục trên bản sao riêng. Kiểm cả thư viện chính, sổ bài nhạc và lịch ôn trình duyệt nếu được dùng. Nêu rõ dữ liệu nào chưa nằm trong bản sao.
- Tạo kiểm tra ID trùng, liên kết hỏng, vòng lặp tiên quyết, bài không thể truy cập, tiêu chí rỗng, bài không có đầu ra, yêu cầu công cụ chưa học, đáp án bị lộ và nội dung gần trùng. Gắn cờ bài gần trùng để đọc lại. Không tự xác nhận chất lượng sư phạm bằng số ký tự hay kết quả lint.

## 10. Thứ tự thực hiện và cách tiếp tục

1. **Kiểm kê và bảo toàn.** Chốt baseline, ánh xạ 65 kỹ năng hoặc số thực tế, xác định nội dung thiếu và cách chạy ngoại tuyến. Ghi ngắn vào tài liệu dự án.
2. **Làm luồng học thật trước.** Tạo ba bài chuẩn A, B, C, một lượt tự kiểm và một đề chuyển giao cho mỗi bài. Cho phép mở trực tiếp bài mẫu để kiểm thử. Kiểm tra trên UI thật khi tắt AI, sau đó sửa các vấn đề ở mục 8 nếu tái hiện được.
3. **Hoàn thành phần cơ bản.** Biên soạn và tích hợp 20 bài Level 0 cùng 50 bài Level 1. Nghiệm thu từ người chưa biết gì đến vòng lặp tự làm. Các đợt sau tiếp tục theo từng học phần 10 bài, tái sử dụng bài đã đạt.
4. **Từ loop đến bài hoàn chỉnh.** Hoàn thành Level 2 và 3, nối các dự án qua từng chặng. Kiểm tra đường học cho người có kinh nghiệm và khả năng hoàn thành sản phẩm khi chỉ xem đề.
5. **Đào sâu và bàn giao.** Hoàn thành Level 4 và 5. Tạo brief, phản hồi mô phỏng có nhãn, đề thay thế và hồ sơ EP. Bài nâng cao phải có đánh đổi, nhiều lời giải hợp lý và kiểm chứng trong bối cảnh toàn bài.
6. **Rà soát và kiểm thử cuối.** Chạy kiểm thử toàn bộ phù hợp, đối chiếu số bài theo trạng thái, đọc lại từng học phần, rà ví dụ, hạn chế và tính nhất quán. Cập nhật README, TASKS và hướng dẫn trải nghiệm.

Duy trì một bảng tiến độ trong repo, ưu tiên tài liệu hiện có. Với từng học phần ghi số bài dự kiến, đã biên soạn, đã tích hợp mở được, đã kiểm kỹ thuật, đã được người thật duyệt và đã thử với học viên. Phân biệt rõ các cột, không cộng dồn. Mỗi đợt xong cập nhật tệp thay đổi, test, lỗi còn lại và ID kế tiếp. Khi tiếp tục phiên mới, đọc bảng và kiểm tra lại mã trước khi làm tiếp. Nếu gặp giới hạn thực sự, lưu trạng thái chạy được và chỉ rõ phần chưa làm. Không cắt giảm chất lượng, bỏ cấp học hoặc sinh bài đệm để báo đủ số lượng.

## 11. Nghiệm thu có thể lặp lại

Chọn lệnh thực tế từ dự án. Kiểm tra Python, frontend lint, typecheck, unit, build và E2E. Dùng cơ sở dữ liệu tạm, kiểm tra không làm thay đổi thư viện thật. Thêm ít nhất các kịch bản sau.

| Kịch bản | Điều kiện đạt |
|---|---|
| PC sạch sau cài đặt, tắt AI và ngắt mạng ngoài | Mở học, tìm bài, xem nội dung, thực hành, lưu và mở lại. Test phát hiện và báo lỗi nếu có lời gọi model, kể cả Ollama qua localhost, hoặc tải tài nguyên bên ngoài. |
| Học viên mới | Từ trang chính tới bài A, xử lý tình huống, lưu, khởi động lại, quay về đúng bài và tiếp tục. |
| Người có kinh nghiệm | Đi qua chẩn đoán, chọn đúng kỹ năng, làm đề mới không cần bấm hoàn thành mọi bài trước đó. |
| Học viên xem gợi ý | Được lưu thành quả có trợ giúp. Đề mới khác điều kiện và mức hỗ trợ tính riêng. |
| Người tự học không có giáo viên | Học tiếp và hoàn thiện hồ sơ được. Không xuất hiện dấu duyệt của người thật. |
| Bài nghe mù | Chưa chốt lựa chọn thì không lộ đáp án qua văn bản, tên tải, nhãn tiếp cận hoặc đồ thị. Sau chốt, phát lại đúng cặp có lời giải. |
| Nộp A/B | Xử lý đúng bản sửa tốt hơn, tệ hơn hoặc có đánh đổi. Tệp sai, mất kết nối, nộp lại và đổi lựa chọn không làm mất hoặc tráo kết quả. |
| Bài mở | Hai phương án hợp lý khác nhau đều có đường hoàn thành. Không chấm rớt chỉ vì khác mẫu hay mức LUFS. |
| Hồ sơ cũ | Mở được dữ liệu cũ, liên kết tiến độ đúng, không cấp thêm thành thạo. Kiểm sao lưu, phục hồi và hủy chỉnh sửa trên bản thử. |
| Giao diện | Kiểm 1366×768, 1920×1080, zoom 125%, tiếng Việt có dấu, bàn phím, dừng nghe và cuộn tới hành động chính. |
| Đồ án | Đi từ project trống tới lưu bản đầu, phản hồi, sửa, bản cuối và gói giao. Xác nhận không cần AI ở bất kỳ bước nào. |

Giới hạn bằng chứng phải rõ. Kiểm thử dùng fixture chỉ chứng minh phần mềm xử lý đúng dữ liệu thử. Test trình duyệt không thay thế vòng nhập MIDI, chỉnh và xuất lại thật trong FL Studio. Nếu không có Windows hoặc FL Studio, cung cấp quy trình kiểm tra thủ công gồm tệp vào, thao tác, kết quả mong đợi, dấu hiệu lỗi và chỗ ghi kết quả. Không tự ghi PASS. Không hạ ngưỡng, xóa test hoặc thay đổi đề kiểm định kín để làm đẹp báo cáo.

Chuẩn bị phiếu thử nghiệm tự nguyện cho ba nhóm gồm mới hoàn toàn, biết làm loop nhưng hay bỏ dở và đã hoàn thành nhiều bài. Đo đầu vào, số lần cần gợi ý, khả năng hoàn thành sản phẩm, khả năng nhận ra lỗi và tự sửa, khả năng làm đề khác sau 48 giờ và một tuần. Dùng đề tương đương, tránh lặp nguyên đáp án. Khi có thể, cho người nghe độc lập so sánh ẩn danh trước/sau ở mức nghe phù hợp. Không tự tuyển, gửi dữ liệu hoặc tạo kết quả học viên. Khi chưa có người tham gia, ghi “Chưa đánh giá hiệu quả học tập”.

## 12. Điều kiện bàn giao và báo cáo bắt buộc

Kết thúc mỗi đợt bằng các thông tin có thể kiểm tra được.

- Đã thay đổi nội dung, tệp và luồng nào. Học viên làm thêm được việc gì ngay khi tắt AI.
- Bảng số lượng thực tế theo từng cấp, số bài cũ được nâng cấp, số bài mới và số bài còn thiếu. Chỉ tính bài có nội dung thực, mở được, có yêu cầu thực hành và tiêu chí kiểm tra.
- Hướng dẫn chạy ngắn trên Windows, cách vào ba bài chuẩn, cách thử offline, cách lưu và phục hồi.
- Các lệnh đã chạy, môi trường, kết quả, thất bại và việc chưa xác minh. Tách kiểm kỹ thuật, kiểm trong DAW và kết quả học viên.
- Những quyết định còn có thể thay đổi, giới hạn đã biết và bước tiếp theo cụ thể nếu còn dở.

Chỉ ghi “đã hoàn thành triển khai 350 bài” khi đủ số bài thực dùng được theo các cấp, đường tự học không cần AI, dữ liệu cũ được bảo toàn và kiểm thử liên quan có kết quả rõ. Nếu còn thiếu điều kiện, báo mức hoàn thành thực tế. Không dùng nhãn “đã chứng minh đào tạo từ Zero đến Pro” khi chưa có đánh giá học viên phù hợp.

**Bắt đầu ngay từ mã nguồn và luồng học hiện có. Ưu tiên để học viên được tự làm, nghe sự khác biệt, tự sửa và hoàn thành sản phẩm của chính mình.**

