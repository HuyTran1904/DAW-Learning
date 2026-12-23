# Vận hành kho Coach

Bản 3.1 có 113 bản ghi tìm kiếm, 109 URL sau khi bỏ fragment và chuẩn hóa host. Không dùng con số này làm số bài hoàn chỉnh. 51 bài mới có đủ câu hỏi, điều kiện, thao tác, dấu hiệu, lỗi và ngoại lệ, cùng tác giả Robert Hutchinson, University of Puget Sound. Đã kiểm tra trang, locator, checksum và đọc mẫu theo nhóm. [Mục lục](https://musictheory.pugetsound.edu/mt21c/MusicTheory.html) và [điều kiện](https://musictheory.pugetsound.edu/mt21c/colophon-1.html). Ghi chú và bài luyện tiếng Việt tự viết. 6 ghi chú thao tác mới từ [Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_patterns.htm) trong 3.0.1. URL, ngày, locator và checksum chi tiết ở coach/coach_notes.json. Không lưu toàn văn, không nhập nhạc.

Kiểm tra nội bộ bằng đúng câu của 51 bài tìm thấy 51 mục đầu, chỉ phản ánh khả năng tìm lại. Chưa xác minh độc lập 500 mục và 15 nhà xuất bản. Còn thiếu đặc biệt về nghệ sĩ Việt, Trung, Hàn, stem được phép dùng và bài tập theo thể loại. Các bài lập trình cũ không được tính vào chỉ tiêu. Các đường dẫn librosa trả 404, audio-spec bị robots chặn. Không nhập lại tự động. Mọi mục hiện bị loại khỏi embedding. Chưa đo được lợi ích của vector. FTS5 là mặc định.

Dùng biến môi trường như mục 9 trong prompt. Chọn thư mục mới cho mỗi lượt. Lệnh collect duy nhất cần mạng. Dùng --resume với chính thư mục đó khi bị ngắt. Tách dữ liệu chờ khỏi ghi chú đã duyệt. Nếu checksum thay đổi cần đối chiếu lại, không tự xuất bản.

```powershell
$py = ".venv/Scripts/python"
$out = ".local-grading/coach-" + (Get-Date -Format yyyyMMdd-HHmmss)
& $py -m tools.coach_kb collect --dry-run
& $py -m tools.coach_kb collect --resume --output $out
& $py -m tools.coach_kb audit --output $out
& $py -m tools.coach_kb validate --output $out
& $py -m tools.coach_kb build
& $py -m tools.coach_kb status
& $py -m tools.coach_kb evaluate --split legacy --output $out
& $py -m tools.coach_eval --split blind --output $out
```

Trên bản sao index, thử remove fl-pattern rồi rollback. Danh sách thu hồi được áp dụng cả khi quay lại thế hệ trước. File SQLite cũ vẫn nằm trong thư mục quản trị nên cần xử lý riêng nếu có nghĩa vụ xóa.

## Kiểm kê theo lớp

Tệp checkpoint riêng `.local-grading/road33/collect/collection.json` có 89 URL lịch sử, trong đó 84 mục metadata có locator và 5 lượt loại, gồm một đường dẫn cũ sai. Đây là tập nguồn collector, không bao gồm toàn bộ 30 ghi chú cũ. So sánh checksum 83 bản có checksum với checkpoint không thấy sai khác. Ba URL librosa cũ từng trả về 404, một trang bị robots chặn và một liên kết Step Sequencer trả 404 đã được thay bằng [Channel Rack](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm). Không cộng URL lỗi hoặc lịch sử vào mục mới.

[Ma trận kiểm kê](inventory.json) phân nhóm theo kỹ năng, nhãn, trình độ, ngôn ngữ nguồn và bằng chứng. Dấu hỏi là metadata thiếu. 16 host chưa phải 16 nhà xuất bản độc lập. 30 ghi chú kế thừa chưa có trường nhà xuất bản riêng. Bộ 51 bài mới có 6 nhịp, 34 hòa âm và 11 bố cục theo nhãn chính nội bộ, cùng một đơn vị xuất bản. Các bài học lý thuyết dùng ví dụ Việt do dự án viết, không gắn thể loại tùy tiện. Khoảng cách tới mục tiêu nếu chỉ đếm 51 bài có đủ trường là 449 bài, còn phải thẩm định chất lượng. Các nhóm còn thiếu gồm thu âm, xử lý vocal, mix, ba thị trường châu Á và phân tích ca khúc có credit.

Không đổi quyền của nguồn sang cho phép embedding. Hiện can_embed chỉ kiểm tra quyền riêng của bài tập tự viết, không có bản nào được cấp. Adapter CPU ở coach/review.py là mã thử nghiệm tách khỏi tìm kiếm lúc học. Kiểm tra model thật, quyền tương ứng và đánh giá trên cùng snapshot là điều kiện còn thiếu trước khi đưa hybrid vào luồng chính. Chưa có công cụ tự xử lý mọi nghĩa vụ xóa bản lưu hoặc phân xử xung đột nguồn.


## Bổ sung sau 3.3

Xem [phạm vi dữ liệu](DATA-COVERAGE.md) và [kiểm thử MiniLM](MODEL-BENCHMARK.md). Chỉ kích hoạt xếp hạng thử nghiệm có chủ ý. Sau khi cập nhật mã và nguồn, chạy python -m tools.coach_kb build trên kho đích. Bản thử dùng DAW_KB riêng. Cần mở rộng nguồn ngoài Image-Line và Puget Sound, nhất là sản xuất giọng, bố cục và thực hành theo phong cách.

## Kiểm tra các mục chung URL

coach.collect nhóm ứng viên theo URL và đối chiếu từng locator khi tải trang một lần. Dữ liệu lưu bao gồm locators với kết quả theo chuỗi, locator tổng hợp, checksum và thời gian lấy. Resume chỉ bỏ qua trang khi đủ bằng chứng cho mọi mục đang yêu cầu. Checkpoint cũ chưa có locators sẽ cần đối chiếu lại. Loại các khối script, style, template và noscript trước khi tìm. Có thể đối chiếu nhãn alt của ảnh mà không tải ảnh. Luôn đọc lại ngữ cảnh, quyền sử dụng và tác giả trước khi nhập. Không dùng việc tìm thấy chuỗi thay cho thẩm định chuyên môn.

### Thực hành xuất bản nghe

Mục Song mode · Total Time dùng cùng trang Image-Line với tách Mixer và MIDI. Ba mục có đầu ra khác nhau. Kiểm tra tài liệu và vị trí trong audioExport/collection.json. Chỉ nhập văn bản bài học tự viết vào chỉ mục. Không gọi phần mềm FL Studio. renderAudit xác minh dữ liệu sau khi chỉnh yêu cầu kiểm tra một tệp WAV. Bản ghi có dữ liệu và vị trí nguồn, cần thẩm định sư phạm.

Piano roll · xem danh mục 13 thao tác trong DATA-COVERAGE. Tệp coach/coach_notes.json, coach/references.tsv và tools/coverage35.json. Tài liệu nguồn chỉ lưu định vị và metadata. Không thay quyền embedding.

6951b34 · 12 bài Audacity đưa tổng số bài đủ trường lên 231, gồm 223 thuộc 11 mục tiêu. Vị trí từng bài ở DATA-COVERAGE.md. Không lưu nội dung gốc, không huấn luyện. Từ khóa về tiếng ồn đều dẫn tới [Noise Reduction](https://manual.audacityteam.org/man/noise_reduction.html). Chưa có hướng dẫn thao tác đã đối chiếu cho Cubase, REAPER, Logic Pro và nhiều DAW khác. Nhận diện được tên phần mềm chỉ giúp lọc hướng dẫn không tương thích.

Sau 0d5209c · 283 bản ghi, 281 bài với 272 URL và 281 vị trí. 273 bài thuộc phân bổ, 8 bổ trợ. 16 tên nhà xuất bản, chưa xác nhận độc lập. Chỉ 59 bài cho phép nhúng trường bài tập đã cấp quyền. Các trang FabFilter chỉ dùng để dẫn nguồn. Không tải plugin, không sao chép nguyên văn hay huấn luyện. Kiểm tra lại bằng python -m tools.coverage35 và python -m tools.coach_kb audit.

Dùng python -m tools.coverage35 để kiểm tra publishers.curriculum, publishers.supplementary và publishers.unverified. Đối chiếu đúng tên và host HTTPS theo tools/publishers35.json. Bài chưa phân nhóm và host chưa xác minh không làm tăng số nhà xuất bản trong phân bổ. Đọc bảng nguồn ở DATA-COVERAGE. Khi có thay đổi về đơn vị biên soạn, kiểm tra lại bằng chứng trước khi sửa bản đồ tên miền. Tách biệt quyền dẫn nguồn và quyền nhúng. Khi gặp HTTP 401 hoặc 403, collector bỏ qua các URL tiếp theo của host đó trong lượt hiện tại.

Mốc 300 · 25 bài có mục tiêu mới trong tài liệu FL Studio. Quyền tham khảo và ghi chú tự biên soạn, không nhúng bài mới. 59 bài cũ được phép nhúng các trường thực hành theo phạm vi trước đây. Đối chiếu từng vị trí ở DATA-COVERAGE và studioCheck/collection.json. Chưa thực hành trên bản cài FL Studio thật.

## Mục lục trong Coach

Chuyển bảng phân loại từ tools/coverage35.json sang coach/study_groups.json. API và báo cáo phạm vi dùng chung coach/study_groups.py. GET /api/v1/study-cards trả tên nhóm, mục tiêu, câu hỏi, nhà xuất bản, mục nguồn và khóa bài. Chỉ hiển thị các bài có trường giảng dạy, đã phân nhóm, còn được phép trong kho và khớp chỉ mục đang dùng. Không trả nội dung bài hay tệp học viên. Xác nhận lại mục và quyền tại thời điểm chọn, kể cả khi khôi phục chỉ mục cũ. Các chương dùng chung trang có khóa riêng. Không thay đổi quyền nhúng.

Để kiểm tra có bài nào bị mất khi phân nhóm, chạy tests/test_study_catalog35.py. Để so sánh đường dẫn trực tiếp và tìm bằng câu mẫu của chính bài, chạy `.venv/Scripts/python -m tools.study_navigation35` trên bản mặc định. Dùng chỉ mục tạm mới, không cần tệp học viên.

Thêm 12 bài Live 12 tự biên soạn từ ba chương chính thức trong DATA-COVERAGE. Chỉ nhập URL, vị trí, thông tin kiểm tra và nội dung thực hành gốc. Không lưu audio, MIDI hay bản sao trang, không tải plugin. Không bật nhúng hoặc huấn luyện. Ưu tiên đúng phần mềm khi gặp hi-hat kèm groove hoặc Pattern toggles của Chop. Bài MIDI Glissando yêu cầu âm sắc nhận MPE. Tùy chọn tách chain được đối chiếu thêm với [mục 26.9.1 về Drum Rack](https://www.ableton.com/en/manual/instrument-drum-and-effect-racks/).

### Open Music Theory · 21 bài

[Open Music Theory](https://openmusictheory.github.io/), K. Shaffer, B. Hughes, B. Moseley và cộng sự, Hybrid Pedagogy Publishing. Sách gốc dùng [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Các bài tập, câu hỏi và âm minh họa do dự án xây dựng. Chỉ lưu siêu dữ liệu, đường dẫn và nội dung tự soạn. Không nhập toàn văn, trích nguyên văn, dùng âm thanh của sách, nhúng hoặc huấn luyện từ tài liệu này.

Đối chiếu [danh sách chương](DATA-COVERAGE.md) và mục cụ thể trong `coach/references.tsv`. Dữ liệu thu thập cục bộ tại `omtCheck/collection.json` có thời điểm kiểm tra và checksum. Đối chiếu từng mục trước khi duyệt lại nếu trang thay đổi. Trạng thái editorial vẫn cần giáo viên xem xét. Số bài được phép nhúng giữ ở 59.

### Đối chiếu Sound On Sound

Bảy trang kỹ thuật và hỏi đáp của [Sound On Sound](https://www.soundonsound.com/what-is-sound-on-sound). Kiểm tra vai trò và bài viết của [Matt Houghton](https://www.soundonsound.com/author/matt-houghton), [Mike Senior](https://www.soundonsound.com/news/learn-mix-mike-senior), [Neil Rogers](https://www.soundonsound.com/techniques/session-notes-steven-james-adams), [Paul White và Hugh Robjohns](https://www.soundonsound.com/sound-advice/tips-home-studio-users-sos-podcast). Trang hỏi đáp ghi công tập thể Various. Chưa có xác nhận của từng tác giả hoặc chuyên gia độc lập.

Xem [liên kết bài gốc](DATA-COVERAGE.md), vị trí ở `coach/references.tsv` và siêu dữ liệu tại `vocalsProbe`, `vocalsLocate` trong thư mục kiểm tra. Chỉ dùng tiêu đề, tác giả, liên kết và mốc đối chiếu. Nội dung bài, thao tác và ví dụ bằng tiếng Việt do dự án tự viết. Không sao chép bài gốc, không đưa nguồn vào embedding hoặc training. Kỹ thuật trên tài liệu cũ cần kiểm tra lại đường nghe và ghi trong phần mềm đang dùng. Trang hướng dẫn micro của Shure kiểm tra được nhưng chưa đưa vào số bài mới.

### Luyện tai · mười bài tự soạn

Chín mục của [nhóm viết Audacity Manual](https://manual.audacityteam.org/man/credits.html) và [bài giao thoa của Physclips](https://www.animations.physics.unsw.edu.au/jw/beats.htm), một [tài liệu giảng dạy vật lý](https://www.animations.physics.unsw.edu.au/jw/what_is_physclips.html) từ UNSW. Gộp miền animations vào cùng đơn vị UNSW. Xem DATA-COVERAGE cho từng trang và `coach/references.tsv` cho vị trí. Đối chiếu robots.txt, checksum và tên mục tại `.local-grading/road35/auralSources/collection.json`. Kiểm tra được 11 trang, không đưa DTMF vào nhóm bài này.

Bài bằng tiếng Việt và phép thử âm do dự án tự viết. Chỉ lưu thông tin tham chiếu của trang gốc. Không sao chép mẫu âm, toàn văn, huấn luyện hay nhúng tài liệu gốc. Các thí nghiệm đơn giản hóa hiệu ứng để cô lập một dấu hiệu nghe, không bảo đảm mô phỏng đúng thuật toán hoặc bản phát hành cụ thể của phần mềm.

### MIDI Tools của Live 12 · c032b3c36e6b

Dùng [chương 12 trong tài liệu Ableton](https://www.ableton.com/en/live-manual/12/midi-tools/) để kiểm chứng hành vi từng công cụ. Đã chạy coach.collect.collect với 12 mục, tuân theo robots.txt, lưu siêu dữ liệu và kết quả vị trí tại midiToolsSources/collection.json. Trang có nội dung động, checksum phản ánh đúng lần thu thập của từng nhóm. Giữ lịch sử của bốn bài cũ. Không lưu nguyên văn trang, âm thanh, MIDI của hãng hoặc ảnh giao diện. Chỉ cho phép tra cứu nội dung bài tập tiếng Việt do dự án biên soạn. Chưa cấp quyền embedding hay huấn luyện cho 12 mục này.

Mẫu trong coach/midi_listening.py dựng tín hiệu từ nốt tự soạn. Seed và Shape dùng hai câu cố định để nghe tác động của âm vực và đường nét. Không gọi Live hoặc mô phỏng thuật toán ngẫu nhiên của hãng. Mỗi ví dụ chỉ được cấp theo yêu cầu, gắn với một bài có nguồn còn hiệu lực.

### 2026-12-22 · Mở rộng từ giáo trình của Robert Hutchinson

30 mục `mtlab-*` có trong [bảng nguồn](DATA-COVERAGE.md). Kiểm tra được vị trí của 30/30 mục, đối chiếu [thông tin ấn bản và quyền](https://musictheory.pugetsound.edu/mt21c/colophon-1.html). Lưu siêu dữ liệu, câu hỏi, ghi chú và bài tập tiếng Việt tự soạn. Không lưu trích đoạn, bản nhạc, âm mẫu của trường hoặc thêm quyền nhúng và huấn luyện. 59 bài cũ đủ quyền nhúng bài tập. Tình trạng biên soạn nội bộ cần giáo viên kiểm tra độc lập.

Giữ riêng bài tiến hành ii–V–I với bài kết vòng iii–vi–ii–V. Khi đọc câu hỏi, dấu sắc trong “lúc” được giữ để nhận ra “cùng lúc” và phân biệt với yêu cầu nghe vào một thời điểm. Hướng 3–2 hoặc 2–3 liền với son clave không thay cho khoảng thời gian có đơn vị giây.

### 2026-12-22 · Kiểm tra và bàn giao bản master

[8 trang Audacity Manual](DATA-COVERAGE.md) mới cho kiểm tra dạng sóng, phổ, chuyển đổi, tần số, kênh, vùng, album và thẻ. Đã kiểm tra tiêu đề hoặc vị trí 8/8 trong masterVerifiedSources. Dữ liệu lưu gồm siêu dữ liệu, checksum, ghi chú và bài tập độc lập. Không thêm quyền nhúng hay training. Bài tập không yêu cầu gửi tệp ra ngoài máy. Việc mở thẻ không xác nhận người học đã kiểm tra bản master.

## 2026-12-22 · 500 bài theo phân bổ
Xem [phân bổ thực tế](DATA-COVERAGE.md). 01a2d91 thêm 17 bài sáng tác và 3f63c0b thêm 15 bài theo thể loại. Trong Tìm bài học, chọn FL Studio và tìm 3+3+2 để thử trống Jersey hoặc bass reggaeton. Dùng câu hỏi viết hook một nốt để nghe hai cách đặt cùng bốn tiếng Sol. Các ví dụ ngắn chỉ cô lập một kỹ thuật. Kiểm tra trên một vòng nhạc tự tạo trong FL Studio trước khi áp dụng cho cả bài.

## 2026-12-22 · Chỉ mục 2c4191f4b4c6

Từ điển bổ sung Fruity Slicer · Slice và Dump beat to piano roll. Số thẻ, URL và quyền nguồn giữ nguyên. 59 nguồn có bài tập gốc cho phép tạo vector. Cả hai nửa của bộ kiểm tra 300 câu đều không có câu nhắm đến 59 nguồn đó. Không dùng kết quả truy xuất thuần vector để suy diễn chất lượng cho nguồn chưa được phép nhúng. Đợt này không thêm nguồn hoặc đổi giấy phép.

## ee04976bcf94 · Nhận diện ý định chỉnh sửa
coach/music_terms.py và coach/task_concepts.py bổ sung các thao tác cắt loop, tạo biến thể nhịp và nối nốt. Không thêm nguồn, không thay đổi quyền sử dụng. 151 cặp A/B, 94 cặp gắn với FL Studio. Âm thanh tổng hợp tại chỗ chỉ để minh họa một thay đổi theo bài học.

## Khớp lời giảng · fa1f0eb
Dữ liệu vẫn ở ee04976bcf94. Dùng chữ trong mục tiêu và giải thích nhập môn tự biên soạn làm chỉ mục phụ trong bộ nhớ. Kết quả vẫn phải được xác nhận theo chương có quyền sử dụng trong chỉ mục đang hoạt động. Không sao chép thêm trang nguồn, thay đổi giấy phép hay thêm nguồn được nhúng. Xem ARCHITECTURE.md và EVALUATION.md.

## 2026-12-23 · Chuyển giọng theo yêu cầu
4cfef5c giữ chỉ mục ee04976bcf94. Với chương Diatonic Chords in Minor của Robert Hutchinson, nội dung nguồn và phép tính chuyển giọng được phân biệt trên màn hình. Nếu quyền chương bị thu hồi thì hỏi tiếp không phát lại minh họa. Kiểm tra bằng tests/test_minor_dominant35.py. Xem TEACHER.md để nghe lại trong FL Studio.

## 2026-12-23 · Chỉ mục b6d03e050216
f83794e bổ sung khóa từ điển cho năm mục nhạc lý đã có trong kho. 6734eec cập nhật hai ghi chú tự biên soạn cho fl-export và fl-midi-export cùng liên kết trong practice_cards.json. Đã đối chiếu [hướng dẫn xuất tệp](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm) và [Tools](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_tools.htm) ngày 23-12-2026. Giữ checksum tài liệu thu thập ban đầu, cập nhật dấu kiểm ghi chú, giữ quyền nguồn và số bài. Xác minh thao tác trong sản phẩm của Image-Line còn cần kiểm thực tế.

## 2026-12-23 · Diễn giải theo ký hiệu
Giữ b6d03e050216. 71f5d5d tính nốt theo bậc và làm rõ rằng hợp âm trong chương gốc có thể khác yêu cầu. Phần giải thích thay đổi chỉ khi có một chương hợp lệ trong hai chương Jazz Chord Basics hoặc How to Write Jazz Chords. Không gán bản thu hoặc ví dụ tự tính cho tác giả. b486560 chỉ bỏ qua xếp lại khi không thể thay đổi lựa chọn. Bộ lọc quyền vẫn áp dụng.

## 3.5.1 · Thao tác FL Studio trên Windows, đối chiếu 23/12/2026
- Image-Line, [Piano roll Menu, Select](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_menu.htm) và [Playlist, Select](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm) xác nhận Deselect bằng Ctrl+D. [Xuất tệp](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm) dùng để kiểm tra vùng render. [Trial](https://support.image-line.com/action/knowledgebase?ans=296) phân biệt xuất âm thanh với mở lại dự án đã lưu. Hỏi đúng bản và triệu chứng trước khi áp dụng. Không kết luận giấy phép từ lỗi xuất.
- Đây là liên kết đối chiếu hướng dẫn hiện hành. Văn bản tiếng Việt tự viết, chưa thẩm định, không nhập nội dung gốc, không cấp thêm quyền lưu, trích dẫn nguyên văn, nhúng, huấn luyện hay phân phối. Giữ 510 bản ghi, 508 bài có bài tập, 396 URL của nhóm 508 bài.

## 3.7
Thẻ nền chưa ghép thành năm hành trình sản xuất có đầu ra và hai phép thử nghe mỗi dòng. coach/labs37.tsv nối từng bài qua source đến kho phiên bản b6d03e05, dùng tác giả, mục và liên kết hiện hành. 35 bài và 10 cặp đều tự biên soạn, chưa qua thẩm định. Nguồn hỗ trợ kỹ thuật riêng chứ không chứng nhận lựa chọn thẩm mỹ. Không sao chép media và không cấp thêm quyền huấn luyện.
