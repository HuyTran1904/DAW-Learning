# Phạm vi dữ liệu

| Đơn vị đo | 2553db1 | 8f74d9a | Sau Ableton |
| --- | ---: | ---: | ---: |
| Bản ghi tra cứu được | 113 | 153 | 172 |
| URL khác nhau sau chuẩn hóa | 109 | 149 | 168 |
| Có bộ năm trường bài tập | 51 | 91 | 110 |
| Được phép nhúng riêng nội dung thực hành | 0 | 40 | 59 |

Trong 110 bài có cấu trúc thực hành, 51 từ giáo trình [University of Puget Sound](https://musictheory.pugetsound.edu/mt21c/), 40 từ hướng dẫn Image-Line và 19 từ Ableton. Chưa đạt 150 bài có cấu trúc. Còn thiếu ít nhất 390 bài và 12 nhà xuất bản độc lập để đạt mốc 500/15. Một host hoặc một trang plugin không tương đương một nhà xuất bản.

## Đợt Image-Line

Đối chiếu metadata 50 trang theo robots.txt, 47 có chuỗi định vị, chọn 40 trang đã đối chiếu nội dung. Không nhập 10 trang còn lại. Danh sách URL, mục kiểm tra, thời gian và checksum nằm trong coach/studio_exercises.json. Ví dụ có [Fruity Delay 3](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Delay%203.htm) và [Fruity Reeverb 2](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Reeverb%202.htm). Các câu giải thích và bài luyện tiếng Việt do dự án biên soạn, chưa được giáo viên âm nhạc thẩm định.

- 17 thiết kế âm thanh, 6 mixing, 4 tiết tấu, 4 giọng hát, 3 FL Studio, 2 mastering, 2 bố cục, 2 luyện tai.
- Không lưu bản gốc, không huấn luyện. Chỉ nhúng ba trường question, condition, check của bài tự viết đã cấp quyền. Các trang tham khảo vẫn chặn embed.
- Chạy python -m tools.coach_kb audit và validate để đếm lại. Trong .local-grading/road35/collection/collection.json kiểm tra locator và history trước khi xem xét nguồn thay đổi. Chưa đạt phân bổ các nhóm kiến thức, độ phủ ngôn ngữ nguồn và kiểm định độc lập.

## Đợt Ableton

Collector kiểm tra 19/19 mục từ [Learning Music](https://learningmusic.ableton.com/), đối chiếu từng bài và thêm 19 URL khác nhau. Các báo cáo lưu ở ableton/collection.json. Phân bổ gồm 5 bài tiết tấu, 5 lý thuyết, 4 giai điệu, 2 thể loại, 2 luyện tai và 1 thiết kế âm thanh. Không lưu bản ghi âm hay chép mẫu nốt của tác phẩm. Thử [backbeat](https://learningmusic.ableton.com/make-beats/backbeats.html), [thang ngũ cung](https://learningmusic.ableton.com/advanced-topics/pentatonic.html) hoặc [chia quãng tám](https://learningmusic.ableton.com/advanced-topics/19-tone.html). Các ví dụ thao tác trong FL do dự án biên soạn.

Mốc 150 bản ghi gồm cả ghi chú ngắn. Mốc 150 bài có cấu trúc vẫn thiếu 40. Chưa có kiểm định chuyên môn và chưa xác nhận đủ từng trường theo toàn bộ schema cho các bài cũ.

## Mốc 150 bài thực hành · 20/12/2026

Sau 9ac2938, kiểm tra lại bằng python -m tools.coach_kb audit và validate. Trong 172 bản ghi, có 159 bài với trường giảng dạy và bài tập, 156 URL và 159 cặp URL–định vị khác nhau cho nhóm bài này. Ba trang chung nói về các thao tác khác nhau. Còn 13 bản ghi tra cứu chưa đủ trường bài tập. Chỉ 59 bài cho phép tạo embedding riêng.

- 49 ghi chú cũ được bổ sung trong coach/practice_cards.json. Kiểm tra URL, định vị và nội dung ghi chú trước khi nối bài. Giữ nguyên quyền. 32 nguồn có dấu kiểm tra từ lần thu trước. Trong 18 nguồn được thử lại ở study/collection.json, 17 nguồn khớp định vị. Chưa đưa Utility vào nhóm nâng cấp.
- Bổ sung hai mức giải thích, mục tiêu, kỹ năng và 51 bài tự luyện khác ví dụ ban đầu trong coach/coach_notes.json. Review ở mức biên tập, chưa có giáo viên xác nhận.
- Nhóm theo tên nhà xuất bản trong metadata gồm Image-Line 64, University of Puget Sound 54, Ableton 22, MDN 9, SciPy 3, librosa 3, NumPy 2 và Audacity 2. Cần kiểm chứng tính độc lập của các đơn vị. Thiếu tối thiểu 341 bài và 7 đơn vị cho mục tiêu 500/15. Số trường hiện diện không phản ánh độ đúng về nhạc lý.

## Bổ sung thực hành cho 11 ghi chú · 20/12/2026

Sau 9a99c97, tổng vẫn là 172 bản ghi và 168 URL. Nhóm có bài giảng gồm **170 bài, 166 URL, 170 cặp URL và mục, 12 tên đơn vị xuất bản**. Gồm 64 Image-Line, 54 Puget Sound, 25 Ableton, 9 Mozilla MDN, 5 iZotope, 3 SciPy, 3 librosa, 2 NumPy, 2 Audacity và mỗi đơn vị Splice, Soundtrap, ITU-R có 1 bài. Thiếu ít nhất 330 bài và 3 đơn vị, chưa xác nhận độc lập ở cấp tổ chức. Số bài được nhúng vẫn là 59.

Nguồn cập nhật được xác minh trong lastSource/collection.json và fixedSource/collection.json. Dùng [mục Simpler và Operator](https://www.ableton.com/en/manual/live-instrument-reference/) với hai định vị riêng. Điều chỉnh URL của [bài về verse và chorus](https://izotope.com/community/blog/music-production-tips-to-create-contrast-between-verse-and-chorus) sau HTTP 301 và điểm neo [phỏng vấn Reitzas](https://izotope.com/community/blog/david-reitzas-mixing-the-weeknds-earned-it), giữ khóa mục cũ để tương thích. Các mục khác gồm [Splice](https://splice.com/blog/how-to-make-basslines/), [Soundtrap](https://blog.soundtrap.com/producing-trap-music/), [ITU-R](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) và các ghi chú phối giọng.

Giữ rb-pino ở dạng ghi chú do HTTP 403 và rb-toledo do PDF chưa xác minh theo quy trình hiện tại. Không thu thập lại bằng cách né giới hạn. Nội dung hướng dẫn vẫn cần đánh giá khả năng nghe hiểu.

## 175 bài có bài tập · 20/12/2026

Bộ thu thập tại indep/collection.json đã kiểm tra vị trí và checksum của năm trang. Hai nguồn về [sóng trên dây](https://newt.phys.unsw.edu.au/jw/strings.html) và [độ lệch bồi âm](https://newt.phys.unsw.edu.au/jw/harmonics.html) của UNSW. Hai bài về [CombN](https://doc.sccode.org/Classes/CombN.html) và [Pan2](https://doc.sccode.org/Classes/Pan2.html) của SuperCollider. Một bài về [port](https://csound.com/docs/manual/port.html) của Csound. Dùng metadata và hướng dẫn tiếng Việt tự viết. Ghi tên nhóm biên soạn đối với tài liệu cộng đồng. Không cấp quyền nhúng mới, không huấn luyện. Loại music21 do chuyển hướng 301 và W3C do robots.

Đã chạy validate, audit, đối chiếu ID, mã băm, định vị và đếm theo bản ghi có bài tập. Có 177 bản ghi, 175 bài có bài tập trên 171 URL, 15 tên nhà xuất bản, 59 bài đủ quyền embedding. Cần xác nhận độc lập cấp tổ chức, thẩm định chuyên môn và khả năng hỗ trợ câu trả lời.

## Phân bổ theo mục tiêu chính sau đợt quy trình dự án FL Studio

Chạy `.venv/Scripts/python -m tools.coverage35` tại root. Phép đếm biên tập trong `coach/study_groups.json` dựa trên mục tiêu thực hành, mỗi cặp ID và mục chỉ thuộc một nhóm. Ví dụ, bài sử dụng công cụ FL Studio để luyện nghe stereo được tính theo kỹ năng nghe hoặc mixing. Những bài chưa phân loại xuất hiện trong unassigned. Tệp bị thu hồi trong chỉ mục hiện hành không được tính. Đây là ước lượng phạm vi, cần thẩm định riêng từng bài.

| Nhóm | Đã xếp | Mục tiêu | Còn thiếu |
| --- | ---: | ---: | ---: |
| FL Studio và MIDI | 63 | 80 | 17 |
| Nhạc lý và hòa âm | 51 | 70 | 19 |
| Nhịp, groove và pocket | 27 | 60 | 33 |
| Giai điệu và sáng tác | 15 | 45 | 30 |
| Bố cục | 17 | 40 | 23 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 17 | 35 | 18 |
| Luyện tai | 10 | 20 | 10 |
| Sản xuất theo thể loại | 11 | 35 | 24 |
| Tổng | 301 | 500 | 199 |

309 bài có bài tập gồm 301 bài xếp vào chỉ tiêu và tám bài kỹ thuật bổ trợ. Tránh tính kép các bài đo phổ, xử lý tín hiệu và thao tác lập trình bên dưới. Chưa có bài tập nào nằm ngoài bảng phân loại ở mốc này.

- fft:Discrete Fourier Transform · Implementation details
- mir-rms:librosa.feature.rms
- peak-find:scipy.signal.find_peaks
- resample:scipy.signal.resample_poly
- web-analyse:AnalyserNode · fftSize
- web-gain:GainNode · gain
- welch:scipy.signal.welch
- window:numpy.hanning

## Bổ sung sau 1df3c9e

Đối chiếu lại từng URL với công cụ thu thập và nội dung chỉ dẫn, lưu metadata ở imageExtra/collection.json. Bổ sung ba bài thao tác FL Studio về [thu trong Edison](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Edison.htm), [nguồn điều khiển từ công thức](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Formula%20Controller.htm) và [hai trục XY](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Control%20Surface.htm). Bốn bài thiết kế âm thanh về [Harmless](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Harmless.htm), [Harmor](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Harmor.htm), [Plucked!](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Plucked!.htm) và [BooBass](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/BooBass.htm). Các bài có hướng dẫn, giới hạn và phép thử riêng. Không sao chép nội dung gốc. Không tự động mua hay cài plugin. Chưa chạy FL Studio để kiểm tra bằng tai.

Đã xác nhận 184 bản ghi hợp lệ, 182 bài có bài tập trên 178 URL, 15 tên đơn vị và 59 bài được phép nhúng. Còn 326 bài theo phân bổ.

### Năm bài thiết kế âm thanh sau 6517068

Kiểm tra lại 5/5 trang cùng vị trí hướng dẫn, thời điểm và checksum ở fiveSynth/collection.json. Đối chiếu nguồn, soạn ví dụ tiếng Việt trong coach/coach_notes.json, thêm vào coach/references.tsv, phân loại một lần tại tools/coverage35.json. Không lưu văn bản gốc, huấn luyện hoặc nhúng các trang này. Chưa dùng giấy phép plugin hay chạy DAW để xác minh bằng tai.

- [Sakura](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Sakura.htm) nghe xung gảy và nhiễu của nguồn kích thích.
- [Sawer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Sawer.htm) nghe thay đổi họa âm khi đồng bộ dao động.
- [Morphine](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Morphine.htm) điều chỉnh thời gian chuyển phổ.
- [GMS](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/GMS.htm) kiểm tra sự lặp lại của đầu nốt khi kích lại pha.
- [MiniSynth](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/MiniSynth.htm) kiểm tra triệt tiêu trong chế độ Pulse khi Modifier chạm biên.

189 bản ghi, 187 bài trên 183 URL. Theo phân bổ, 179 bài và 8 bài bổ trợ. Chưa tính bài nào hai lần. 15 tên tổ chức, chưa chứng minh đủ 15 đơn vị độc lập.

### Xuất bản phối sau 0b5f23d

Bài fl-render về phạm vi kết xuất từ [hướng dẫn Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm), vị trí Total Time, biên bản audioExport/collection.json. Chung trang với hai mục có thao tác và đầu ra khác nhau gồm dữ liệu nốt MIDI và kênh Mixer riêng lẻ. Xác minh bằng việc so đoạn được chọn với bài đầy đủ. Tổng 188 bài từ 183 URL, 180 bài có trong chỉ tiêu, 8 bài kỹ thuật riêng. Còn thiếu 320 bài theo phân bổ. Chưa thử xuất từ FL Studio trên máy.

### Piano roll sau 104284c

13 bài mới trên 12 trang Image-Line, tăng 11 URL riêng. Kiểm tra quyền, checksum và từng mục trong pianoManual/collection.json. Trang chính đã dùng cho chọn nốt. Hai bài bổ sung trên trang đó lần lượt thực hành ràng buộc cao độ đầu vào và xếp bè dưới giai điệu. Tách riêng mục tiêu, cách thử và giới hạn. Tổng 201 cặp URL và vị trí. Vẫn chỉ 59 bài được nhúng. Chưa chạy FL Studio để kiểm chứng bằng tai.

- [Riff Machine](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_riff.htm) · Note Progression · Tạo hợp âm từ dòng nốt có sẵn và nhận ra bước thay đổi bè.
- [Piano roll Chopper](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_chp.htm) · Time Multiplier · Đổi mật độ cắt mà giữ nhịp dự án cố định.
- [Piano roll Arpeggiator](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_arpeggiate.htm) · Range pattern · Điều khiển hướng rải qua nhiều quãng tám.
- [Piano roll Flam](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_flam.htm) · Before · Đặt nốt phụ trước tiếng trống chính.
- [Piano roll Claw Machine](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_claw.htm) · Trash every · Tạo khoảng nghỉ lặp lại và nhận ra sự thay đổi mật độ.
- [Piano roll Limit](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_limit.htm) · Limit selector · Đưa dòng nốt vào âm vực dễ chơi và kiểm tra bước nhảy.
- [Piano roll Flip](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_flip.htm) · Flip Horizontally · Phân biệt đảo theo thời gian và đảo theo cao độ.
- [Piano roll Randomizer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_random.htm) · Seed · Thử biến thể có kiểm soát mà giữ bản gốc.
- [Piano roll Scale Levels](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_scale.htm) · Multiply · Dự đoán khác biệt giữa nhân tỉ lệ và cộng cùng một lượng.
- [Piano roll LFO](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_lfo.htm) · Range · Vẽ chuyển động tuần hoàn đúng vùng và đổi số chu kỳ.
- [Piano roll Snap to scale](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm) · Snap incoming MIDI · Phân biệt ràng buộc cao độ khi sửa nốt và khi thu.
- [Piano roll Chord Stamp](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm) · Chord Stamp · Giữ giai điệu trên cùng khi chèn hợp âm.
- [Piano roll Articulate](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_menu.htm) · Articulate · So tiếng ngắt và tiếng liền bằng công cụ chỉnh độ dài.

### Nhạc lý sau b494a3d

12 mục khác nhau trong giáo trình Music Theory for the 21st-Century Classroom của Robert Hutchinson. Kiểm tra hutchinsonBasics/collection.json, tác giả, mục, URL, thời điểm và checksum. Chỉ mục sử dụng bài tập tự viết. Không lưu trang gốc, không bật nhúng hoặc huấn luyện. Tổng 205 bài theo phân bổ và 8 bài kỹ thuật ngoài phân bổ, 206 URL bài học. Chưa có thẩm định của giáo viên.

- [Pitch](https://musictheory.pugetsound.edu/mt21c/Pitch.html) · Nhận biết hướng đi lên hoặc xuống khi đổi phím.
- [Notation](https://musictheory.pugetsound.edu/mt21c/Notation.html) · Dùng khóa Sol để chuyển nốt viết trên khuông sang phím đàn.
- [Octave Registers](https://musictheory.pugetsound.edu/mt21c/OctaveRegisters.html) · Theo dõi số quãng tám qua ranh giới Si và Đô.
- [Accidentals](https://musictheory.pugetsound.edu/mt21c/Accidentals.html) · Chơi lại cao độ có dấu thăng, giáng và bình.
- [Enharmonic Notes](https://musictheory.pugetsound.edu/mt21c/EnharmonicNotes.html) · Chứng minh hai tên nốt có thể cùng chỉ một cao độ.
- [Half Steps and Whole Steps](https://musictheory.pugetsound.edu/mt21c/HalfStepsAndWholeSteps.html) · Đếm chính xác từng bước bán âm trên đàn.
- [Major Key Signatures](https://musictheory.pugetsound.edu/mt21c/MajorKeySignatures.html) · Đọc hóa biểu trưởng và áp dụng dấu hóa khi đổi quãng tám.
- [Minor Key Signatures](https://musictheory.pugetsound.edu/mt21c/MinorKeySignatures.html) · Xác định dấu hóa của giọng thứ từ thang thứ tự nhiên.
- [Scale Degree Names](https://musictheory.pugetsound.edu/mt21c/ScaleDegreeNames.html) · Tìm lại chủ âm, hạ át và át khi đổi gam.
- [Analyzing Chords](https://musictheory.pugetsound.edu/mt21c/AnalyzingChords.html) · Rút gọn hợp âm có bè nhân đôi để tìm gốc và bass.
- [Roman Numeral Chord Symbols](https://musictheory.pugetsound.edu/mt21c/RomanNumeralChordSymbols.html) · Đọc hợp âm bằng số La Mã và chuyển mẫu sang giọng khác.
- [Roman Numerals of Diatonic Seventh Chords](https://musictheory.pugetsound.edu/mt21c/RomanNumeralsOfDiatonicSeventhChords.html) · Phân biệt chất của hợp âm ba nền và khoảng cách đến âm bảy.

### Nhập MIDI và điều khiển sau a2c7079

6 trang khác nhau, đối chiếu vị trí và checksum ở importMidi/collection.json. Tổng 219 bài trên 212 URL, 211 bài trong chỉ tiêu, 8 bổ trợ. Vẫn chỉ 59 bài được phép nhúng. Chưa chạy trực tiếp FL Studio hoặc thiết bị phần cứng.

- [Piano roll MIDI import](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_midi.htm) · Blend with Existing Data · Chọn đúng bè và giữ các nốt đã viết khi nhập MIDI.
- [Import MIDI controller data](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/automation_midiimport.htm) · Realign events · Đồng bộ điều khiển pedal và nốt khi nhập dữ liệu riêng.
- [Event Editor](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/automation_eventeditor.htm) · Turn into Automation Clip · Đưa chuyển động của một núm ra khỏi pattern để chỉnh độc lập.
- [Linking External Controllers](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/automation_linking.htm) · Per-Project Links · Tạo liên kết phần cứng riêng cho một dự án.
- [Browser extra search folders](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_files.htm) · Browser extra search folders · Chỉ định vùng tìm kiếm mẫu để mở lại dự án.
- [Mapping formula](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/automation_internal.htm) · Mapping formula · Đảo chiều biến thiên của tham số so với bộ điều khiển.

### Hướng dẫn Audacity · 12 bài

- [Get Noise Profile](https://manual.audacityteam.org/man/noise_reduction.html) · Chọn nền nhiễu đúng để giữ chi tiết lời hát.
- [Hold](https://manual.audacityteam.org/man/noise_gate.html) · Giữ phụ âm cuối câu khi giảm tiếng nền trong khoảng nghỉ.
- [Q factor](https://manual.audacityteam.org/man/notch_filter.html) · Giảm tiếng ù hẹp và kiểm tra phần nhạc bị ảnh hưởng.
- [Draw EQ Filter Curves](https://manual.audacityteam.org/man/filter_curve_eq.html) · Khoanh vùng chỉnh EQ bằng các điểm neo.
- [Pre-delay](https://manual.audacityteam.org/man/reverb.html) · Tách đầu chữ khỏi phần vang bằng độ trễ.
- [control track](https://manual.audacityteam.org/man/auto_duck.html) · Giảm nhạc theo giọng dẫn bằng track điều khiển.
- [Mid-fade Adjust](https://manual.audacityteam.org/man/adjustable_fade.html) · Thay cách vào đoạn khi hai đầu fade giữ nguyên.
- [Constant Power 1](https://manual.audacityteam.org/man/crossfade_tracks.html) · Chọn kiểu nối hai đoạn bằng cách nghe điểm giữa và kiểm tra đỉnh.
- [Normalize stereo channels independently](https://manual.audacityteam.org/man/loudness_normalization.html) · Giữ tương quan stereo khi chuẩn hóa độ lớn.
- [Make-up target](https://manual.audacityteam.org/man/limiter.html) · Phân biệt ngưỡng bắt đầu giới hạn với trần đầu ra.
- [New Peak Amplitude](https://manual.audacityteam.org/man/amplify.html) · Dự đoán mức đỉnh sau khi chỉnh gain tĩnh.
- [Ratio](https://manual.audacityteam.org/man/compressor.html) · Dự đoán mức ra trên đoạn ổn định bằng đồ thị compressor.

Đối chiếu 12 vị trí bằng audacityManual/collection.json. Phân bổ 3 bài thu giọng, 4 bài mixing, 2 bài bố cục và 3 bài mastering. Chỉ lưu siêu dữ liệu nguồn và bài tự biên soạn. Không cấp quyền nhúng cho 12 bài này. 231 bài có đủ trường trên 224 URL của 15 tên nhà xuất bản, 59 bài thực hành có quyền nhúng. Chưa xác minh độc lập toàn bộ nhà xuất bản hay thao tác trong Audacity.

### Nhịp và bố cục · Ableton Learning Music

- [Make beats](https://learningmusic.ableton.com/make-beats/make-beats.html) · Đọc lưới trống từ trái sang phải.
- [We Will Rock You](https://learningmusic.ableton.com/make-beats/we-will-rock-you.html) · Tách vai trò âm trầm và tiếng sắc bằng tay chân.
- [Single Ladies](https://learningmusic.ableton.com/make-beats/single-ladies.html) · Nghe tiếng snare rơi giữa hai phách.
- [Explore pitch](https://learningmusic.ableton.com/notes-and-scales/notes-and-scales.html) · Phân biệt hướng thay đổi cao độ với âm lượng.
- [Get Up, Stand Up](https://learningmusic.ableton.com/chords/get-up-stand-up.html) · Đặt hợp âm ngắn vào khoảng giữa hai phách trong reggae.
- [Mary Had a Little Lamb](https://learningmusic.ableton.com/chords/mary-had-a-little-lamb.html) · Chọn hợp âm nâng đỡ những nốt quan trọng của câu hát.
- [Good Life](https://learningmusic.ableton.com/make-basslines/good-life.html) · Làm nổi tiết tấu bass trên nền kick đều.
- [Under Mi Sleng Teng](https://learningmusic.ableton.com/make-basslines/sleng-teng.html) · Tạo dấu hiệu quay vòng bằng bè bass trong dancehall.
- [Never Tell You](https://learningmusic.ableton.com/make-basslines/never-tell-you.html) · Tạo cảm giác không gian bằng khoảng nghỉ của bass dub techno.
- [Love Will Tear Us Apart](https://learningmusic.ableton.com/make-melodies/love-will-tear-us-apart.html) · Tạo điểm nổi bằng một bước nhảy trong câu đi liền bậc.
- [Tour de France](https://learningmusic.ableton.com/make-melodies/tour-de-france.html) · Viết hai câu hỏi đáp bằng cách đổi nốt kết.
- [Praxis](https://learningmusic.ableton.com/make-melodies/praxis.html) · Nghe một nhóm nốt đổi vị trí so với phách khi lặp liên tục.
- [Ride](https://learningmusic.ableton.com/make-melodies/ride.html) · Tạo diễn biến chậm trong minimal techno bằng âm sắc.
- [Play with song structures](https://learningmusic.ableton.com/song-structure/song-structure.html) · Phát triển vòng lặp ngắn thành nhiều đoạn có chức năng riêng.
- [Bury It](https://learningmusic.ableton.com/song-structure/bury-it.html) · Tìm dấu hiệu nhận biết sự trở lại của điệp khúc trong synthpop.
- [Award Tour](https://learningmusic.ableton.com/song-structure/award-tour.html) · Đánh dấu chỗ chuyển từ verse sang hook trong hip hop.
- [Ni - Ten - Ichi - Ryu](https://learningmusic.ableton.com/song-structure/ni-ten-ichi-ryu.html) · Nhận biết đoạn nhạc bằng thay đổi mật độ trống.
- [Mommy What's a Record](https://learningmusic.ableton.com/advanced-topics/mommy-whats-a-record.html) · Dịch nguyên hình hợp âm để tạo chuyển động song song.

18 bài gốc, đối chiếu 18 vị trí ở arrangeSources/collection.json. Số URL khác nhau tăng 16. Bài bố trí lớp từ một vòng lặp khác bài đổi thứ tự AAB và ABA. Bài đối chiếu hai lần điệp khúc trở lại khác bài xác định điểm chuyển giữa hai phần kề nhau. Hai cặp này dùng chung trang tham khảo. Không sao chép tác phẩm, lưu audio, giai điệu gốc hoặc cấp thêm quyền huấn luyện, nhúng.

### FabFilter · 32 bài thực hành

Đối chiếu mục hướng dẫn, URL và checksum trong ffManual/collection.json. 17 bài mixing, 9 mastering, 4 sản xuất giọng hát và 2 luyện tai. Bài tập tiếng Việt do dự án biên soạn. Người học có thể dùng công cụ sẵn có để nghe nguyên lý. Không khẳng định chúng tái tạo thuật toán của plugin.

- [Pro-Q 4 · Dynamic EQ](https://www.fabfilter.com/help/pro-q/using/dynamic-eq) · Kiềm một vùng gắt ngắt quãng.
- [Pro-Q 4 · Spectral Dynamics](https://www.fabfilter.com/help/pro-q/using/spectral-dynamics) · Xử lý cộng hưởng di chuyển trong một vùng tần số.
- [Pro-Q 4 · Solo](https://www.fabfilter.com/help/pro-q/using/solo) · Xác định âm gây khó chịu bằng cách nghe riêng một vùng.
- [Pro-Q 4 · Piano display](https://www.fabfilter.com/help/pro-q/using/pianodisplay) · Liên hệ vị trí EQ với tên nốt.
- [Pro-Q 4 · Stereo options](https://www.fabfilter.com/help/pro-q/using/stereo) · Sửa lệch màu giữa hai kênh.
- [Pro-Q 4 · Processing mode](https://www.fabfilter.com/help/pro-q/using/processingmode) · Nghe tác động của chế độ xử lý lên đầu tiếng trống.
- [Pro-Q 4 · Spectrum analyzer](https://www.fabfilter.com/help/pro-q/using/analyzer) · Đọc phổ trầm và quan sát thay đổi nhanh.
- [Pro-Q 4 · EQ Match](https://www.fabfilter.com/help/pro-q/using/eqmatch) · So màu hai lần thu mà vẫn giữ đặc điểm giọng.
- [Pro-Q 4 · Spectrum Grab](https://www.fabfilter.com/help/pro-q/using/spectrumgrab) · Tạo band từ một đỉnh phổ và kiểm tra bằng tai.
- [Pro-C 3 · Dynamics controls](https://www.fabfilter.com/help/pro-c/using/dynamicscontrols) · Đặt giới hạn cho mức giảm của máy nén.
- [Pro-C 3 · Time controls](https://www.fabfilter.com/help/pro-c/using/timecontrols) · Tách phần đầu và thân tiếng khi chỉnh attack.
- [Pro-C 3 · Side chain section](https://www.fabfilter.com/help/pro-c/using/sidechainsection) · Giảm ảnh hưởng của bass lên bộ dò nén.
- [Pro-C 3 · Displays and metering](https://www.fabfilter.com/help/pro-c/using/displays) · Đọc vùng chuyển vào nén trên đồ thị.
- [Pro-C 3 · Input and output options](https://www.fabfilter.com/help/pro-c/using/outputoptions) · So bản nén và bản gốc khi thiết lập gây trễ.
- [Pro-L 2 · Recommended workflow](https://www.fabfilter.com/help/pro-l/using/recommendedworkflow) · Giữ điều kiện so sánh khi đổi preset limiter.
- [Pro-L 2 · Advanced settings](https://www.fabfilter.com/help/pro-l/using/advancedsettings) · Nhận biết lệch ảnh stereo khi giới hạn đỉnh.
- [Pro-L 2 · True peak limiting](https://www.fabfilter.com/help/pro-l/using/truepeaklimiting) · Kiểm tra đỉnh khi tái tạo tín hiệu.
- [Pro-L 2 · Metering](https://www.fabfilter.com/help/pro-l/using/metering) · Phân biệt mức đầu ra với lượng limiter đang giảm.
- [Pro-L 2 · Loudness metering](https://www.fabfilter.com/help/pro-l/using/loudnessmetering) · Phân biệt loudness cả bài với từng đoạn.
- [Pro-L 2 · Oversampling](https://www.fabfilter.com/help/pro-l/using/oversampling) · Nghe ảnh hưởng của oversampling khi limiter làm việc mạnh.
- [Pro-L 2 · Dithering and noise shaping](https://www.fabfilter.com/help/pro-l/using/dithering) · Tránh áp dụng dither hai lần khi hạ độ sâu bit.
- [Pro-L 2 · Input and output options](https://www.fabfilter.com/help/pro-l/using/outputoptions) · Nghe limiter khi đã bù phần tăng mức.
- [Pro-DS · Basic controls](https://www.fabfilter.com/help/pro-ds/using/basiccontrols) · Xác định đúng phụ âm kích hoạt de-esser.
- [Pro-DS · Advanced controls](https://www.fabfilter.com/help/pro-ds/using/advancedcontrols) · So hai cách giảm âm xì của giọng.
- [Pro-DS · Metering](https://www.fabfilter.com/help/pro-ds/using/metering) · Đối chiếu vệt giảm gain với lời hát.
- [Pro-R 2 · Main controls](https://www.fabfilter.com/help/pro-r/using/maincontrols) · Giữ lời rõ mà vẫn nghe được đuôi vang.
- [Pro-R 2 · Decay Rate EQ](https://www.fabfilter.com/help/pro-r/using/decayrateEQ) · Rút ngắn đuôi vang riêng ở vùng trầm.
- [Pro-R 2 · Post EQ](https://www.fabfilter.com/help/pro-r/using/postEQ) · Đổi màu âm vang mà giữ đường tiếng trực tiếp.
- [Pro-R 2 · Impulse response import](https://www.fabfilter.com/help/pro-r/using/irimport) · Kiểm tra giới hạn khi mô phỏng phòng từ đáp ứng xung.
- [Pro-MB · Basic band controls](https://www.fabfilter.com/help/pro-mb/using/basicbandcontrols) · Đọc thời gian vào nén của một band đa dải.
- [Pro-MB · Expert band controls](https://www.fabfilter.com/help/pro-mb/using/expertbandcontrols) · Điều khiển một vùng bằng năng lượng ở vùng khác.
- [Pro-MB · Processing mode](https://www.fabfilter.com/help/pro-mb/using/processingmode) · So tác động của điểm chia khi chưa có nén.

### Shure và danh sách nhà xuất bản

Ba bài thu giọng được đối chiếu với từng mục của tài liệu Shure. Lưu thời gian, checksum và vị trí trong micCheck/collection.json. Không tải âm thanh. Các trang EBU trong ebuCheck bị từ chối HTTP 403 và không được nhập.

- [Giảm tiếng bụp khi thu phụ âm bật hơi](https://www.shure.com/en-US/insights/how-to-record-and-mix-vocals) · pop filter.
- [Phân biệt hiệu ứng gần với việc hát to hơn](https://www.shure.com/en-US/insights/microphone-choice-and-placement-secrets-for-recording) · proximity effect.
- [Giảm âm lọt bằng hướng ít nhạy của micro](https://www.shure.com/en-US/insights/three-reasons-why-mic-placement-matters) · angle of maximum rejection.

Đối chiếu ở cấp nhóm xuất bản hoặc nhóm duy trì tài liệu. Gộp tên miền của cùng một đơn vị. SciPy và NumPy chỉ có bài bổ trợ. Với kho hiện tại, 15 nhóm có ít nhất một bài trong phân bổ mục tiêu. Đây là bằng chứng về đơn vị biên soạn, chưa xác nhận độc lập tài chính hoặc quyền sở hữu cuối cùng. Phần lớn bài vẫn tập trung ở Image-Line, Puget Sound và Ableton.

| Đơn vị và căn cứ | Bài chính | Bổ trợ | Phạm vi |
|---|---:|---:|---|
| [Image-Line](https://www.image-line.com/company-profile) | 121 | 0 | Image Line Software NV phát triển FL Studio. |
| [Ableton](https://www.ableton.com/about/) | 43 | 0 | Gộp kho Learning Music và tài liệu Live. |
| [University of Puget Sound](https://musictheory.pugetsound.edu/) | 66 | 0 | Giáo trình của Robert Hutchinson. |
| [FabFilter](https://www.fabfilter.com/about) | 32 | 0 | Gộp cả sáu bộ hướng dẫn plugin. |
| [Audacity](https://www.audacityteam.org/faq/) | 14 | 0 | Dự án Audacity và cộng đồng biên soạn. |
| [Mozilla MDN](https://developer.mozilla.org/en-US/about) | 7 | 2 | MDN do Mozilla và cộng đồng phát triển. |
| [iZotope](https://www.izotope.com/pages/about-us) | 5 | 0 | Một nhóm bài chuyên môn về xử lý âm thanh, gộp mọi tác giả. |
| [ITU-R](https://www.itu.int/pub/R-REC) | 1 | 0 | Khuyến nghị của bộ phận vô tuyến ITU. |
| [Splice](https://splice.com/terms) | 1 | 0 | Distributed Creation Inc. vận hành trang Splice. |
| [Soundtrap](https://www.soundtrap.com/about) | 1 | 0 | Nền tảng Soundtrap và blog học sản xuất. |
| [UNSW Sydney](https://www.unsw.edu.au/newsroom/news/2020/03/musical-physicist-seeks-new-knowledge) | 2 | 0 | Nghiên cứu âm học của Joe Wolfe tại UNSW. |
| [SuperCollider](https://github.com/supercollider/supercollider) | 2 | 0 | Dự án SuperCollider, bao gồm tài liệu trợ giúp. |
| [Csound](https://csound.com/manual/intro/history-of-the-manual/) | 1 | 0 | Nhóm duy trì tài liệu tham khảo Csound. |
| [librosa](https://librosa.org/blog/posts/1.0/) | 2 | 1 | Nhóm librosa, bài công bố của Brian McFee. |
| [SciPy](https://docs.scipy.org/doc/scipy/dev/governance.html) | 0 | 3 | Dự án SciPy có cơ chế quản trị công khai. |
| [NumPy](https://numpy.org/doc/stable/dev/governance/governance.html) | 0 | 2 | Dự án NumPy có hội đồng điều phối riêng. |
| [Shure](https://www.shure.com/en-US/insights/how-to-record-and-mix-vocals) | 3 | 0 | Bài về thu giọng trong mục Insights của Shure. |

### Mốc 300 · quy trình phiên làm việc trong FL Studio

25 mục có 25 trang hướng dẫn trên website của Image-Line. Báo cáo studioCheck/collection.json xác minh locator và checksum. Sáu URL cũng đã dùng cho mục tiêu khác, ví dụ thư mục tìm kiếm khác với cơ chế tự lưu, chọn cổng đầu vào khác với gửi tín hiệu đồng bộ. Đếm theo thao tác có đầu ra và bài kiểm tra riêng. Có 309 bài đủ trường, 301 thuộc phân bổ, 8 bài bổ trợ. Tổng cộng 294 URL và 309 vị trí, chưa đạt 300 URL riêng. 15 nhóm biên soạn có bài chính và 17 nhóm tính cả bổ trợ. Image-Line chiếm 121/301 bài nên cần tiếp tục đa dạng nguồn.

- [File Settings · Backup (Autosave)](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_files.htm) · Tìm lại một phiên làm việc.
- [File · Save as template](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_file.htm) · Tạo điểm xuất phát cho bài mới.
- [Missing audio files · Recovering missing files](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/app_files.htm) · Nối lại tệp âm thanh bị thiếu.
- [Project Data Folder · Store relative to the project file](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/songsettings_settings.htm) · Tách bản thu của mỗi dự án.
- [Plugin Manager · Verify plugins](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/basics_externalplugins.htm) · Kiểm tra plugin đã cài.
- [Edit · edit history](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_edit.htm) · Hoàn tác có kiểm soát.
- [General Settings · Main GUI Scaling](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_general.htm) · Điều chỉnh kích thước giao diện FL.
- [Performance · Underruns only matter during real-time playback](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/app_opt.htm) · Phân biệt giật khi phát với lỗi trong tệp.
- [Browser · Type to filter](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/browser.htm) · Lọc nhanh danh sách âm thanh.
- [View · Project picker](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_view.htm) · Tìm quan hệ giữa clip và kênh.
- [Channel Rack · Clone selected](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm) · Tạo một kênh cùng âm sắc để viết phần mới.
- [Tools · Switch smart disable for all plugins](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_tools.htm) · Thử giảm tải khi plugin rảnh.
- [Fruity Keyboard Controller · Link assignment](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Keyboard%20Controller.htm) · Dùng nốt hoặc lực đánh làm nguồn điều khiển.
- [Fruity X-Y Controller · Speed knob](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20X-Y%20Controller.htm) · Làm mượt chuyển động hai trục điều khiển.
- [Score Logger · Dump score log to selected pattern](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/recording_scores.htm) · Lấy lại câu đàn vừa chơi khi quên ghi.
- [Mouse and Controller Recording · Recording automation filter](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/recording_automation.htm) · Thu chuyển động núm theo thời gian.
- [Automation Clips · Initialized controls](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_automationclip.htm) · Sửa giá trị núm bị đặt lại khi bắt đầu bài.
- [Audio Clips · Make unique as sample](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_audioclip.htm) · Tách dữ liệu âm thanh trước khi chỉnh một bản sao.
- [Performance Mode · One Clip can play per track](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_performance.htm) · Kích hai lớp âm cùng lúc trong Performance Mode.
- [MIDI Output · Send master sync](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_midi.htm) · Cho thiết bị ngoài nhận lệnh chạy và dừng.
- [Options · Recording precount](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_options.htm) · Chuẩn bị nhịp trước khi ghi.
- [Keyboard shortcuts · Typing keyboard to piano](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/basics_shortcuts.htm) · Đổi giữa phím chơi nhạc và phím tắt.
- [Playlist track headers · Instrument track](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/basics_workflow.htm) · Nối kênh nhạc cụ với Playlist và Mixer.
- [Recording into the Playlist · Audio track](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/recording_audio.htm) · Thu tín hiệu micro vào đúng hàng Playlist.
- [Playlist · Paint mode](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm) · Đặt nhanh nhiều bản lặp trên Playlist.

## Live 12 · Chỉ mục 6d2b6b63b0fc

Mười hai bài thực hành trên ba trang hướng dẫn. Sáu bài nhịp, ba bài bố cục và ba bài giai điệu. Mỗi bài có mục tiêu riêng, thao tác trên bản sao, kết quả cần nghe hoặc nhìn, lỗi thường gặp, giới hạn và mục tham chiếu. Không tính các biến thể câu hỏi, trang bổ sung hoặc bài lập trình vào chỉ tiêu. Xem liveGroove/collection.json để kiểm tra dấu thời gian, checksum và các vị trí trong tài liệu. Chưa chạy Ableton Live hay thẩm định trên thiết bị của người học.

- [15.2.1 Extracting Grooves](https://www.ableton.com/en/manual/using-grooves/) · Trích nhịp nhấn từ phần đang phát.
- [15.1.2 Committing Grooves](https://www.ableton.com/en/manual/using-grooves/) · Ghi độ lệch nhịp vào nốt hoặc dấu Warp.
- [15.3.1 Grooving a Single Voice](https://www.ableton.com/en/manual/using-grooves/) · Giữ hi-hat thẳng khi đổi nhịp snare.
- [15.1.1 Adjusting Groove Parameters](https://www.ableton.com/en/manual/using-grooves/) · Đảo hướng nhấn mà vẫn giữ lưới.
- [17.2 Launch Modes](https://www.ableton.com/en/manual/launching-clips/) · Chọn cách kết thúc một tiếng chèn.
- [17.3 Legato Mode](https://www.ableton.com/en/manual/launching-clips/) · Đổi vòng giữa ô mà không quay về đầu.
- [17.4 Clip Launch Quantization](https://www.ableton.com/en/manual/launching-clips/) · Tách độ trễ khởi chạy clip khỏi nhịp bên trong.
- [17.7 Follow Actions](https://www.ableton.com/en/manual/launching-clips/) · Thử hai hướng chuyển đoạn có xác suất.
- [12.2.2 Chop](https://www.ableton.com/en/live-manual/12/midi-tools/) · Dùng khoảng nghỉ để biến tấu một nốt dài.
- [12.2.3 Connect](https://www.ableton.com/en/live-manual/12/midi-tools/) · Chừa khoảng thở giữa hai nốt trụ.
- [12.2.4 Glissando](https://www.ableton.com/en/live-manual/12/midi-tools/) · Điều khiển thời điểm bắt đầu lướt giữa hai nốt.
- [12.2.8 Recombine](https://www.ableton.com/en/live-manual/12/midi-tools/) · Đổi đường nét giai điệu mà giữ tiết tấu.

Có 323 bản ghi, 321 bài đủ trường, 297 URL và 321 cặp URL cùng vị trí riêng. 313 bài thuộc phân bổ, 8 bài kỹ thuật bổ trợ. 15 nhóm có bài chính, trong đó 55 bài từ Ableton và 121 bài từ Image-Line. Cần tiếp tục đa dạng nguồn và kiểm định riêng quyền xuất bản. Không có thay đổi quyền nhúng. Kiểm tra bằng tools.coverage35 và tools.study_navigation35.

| Nhóm | Bài hiện có | Mục tiêu | Còn thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 63 | 80 | 17 |
| Nhạc lý và hòa âm | 51 | 70 | 19 |
| Nhịp, groove và pocket | 33 | 60 | 27 |
| Giai điệu và sáng tác | 18 | 45 | 27 |
| Bố cục | 20 | 40 | 20 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 17 | 35 | 18 |
| Luyện tai | 10 | 20 | 10 |
| Sản xuất theo thể loại | 11 | 35 | 24 |
| Tổng | 313 | 500 | 187 |

## 21 bài Open Music Theory · a3f6668f9fa5

344 bản ghi, 342 bài có bài tập và 318 URL bài. Mỗi bài mới có một trang riêng và vị trí đối chiếu trong `coach/references.tsv`. Đối chiếu 16 nhóm xuất bản trong phân bổ chính, chưa kiểm định độc lập. Tám bài kỹ thuật bổ trợ nằm ngoài chỉ tiêu. Tỉ lệ 66,8% chỉ đo số bài theo phân bổ.

| Chủ đề | Đã có | Mục tiêu | Thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 63 | 80 | 17 |
| Nhạc lý và hòa âm | 51 | 70 | 19 |
| Nhịp, groove và pocket | 37 | 60 | 23 |
| Giai điệu và sáng tác | 22 | 45 | 23 |
| Bố cục | 28 | 40 | 12 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 17 | 35 | 18 |
| Luyện tai | 10 | 20 | 10 |
| Sản xuất theo thể loại | 16 | 35 | 19 |
| Tổng | 334 | 500 | 166 |

- [Composing a cantus firmus](https://openmusictheory.github.io/cantusFirmus.html) · Tạo một đỉnh cao độ dễ nhớ.
- [Composing a first-species counterpoint](https://openmusictheory.github.io/firstSpecies.html) · Nghe khi hai bè đổi vị trí cao thấp.
- [Composing a second-species counterpoint](https://openmusictheory.github.io/secondSpecies.html) · Đặt nốt lướt vào nửa sau của ô.
- [Composing a third-species counterpoint](https://openmusictheory.github.io/thirdSpecies.html) · Nghe bốn chuyển động trên một nốt nền.
- [Composing a fourth-species counterpoint](https://openmusictheory.github.io/fourthSpecies.html) · Tạo độ căng qua vạch ô mà không đánh lại.
- [Hybrid themes](https://openmusictheory.github.io/hybridThemes.html) · Nối câu hỏi với phần phát triển.
- [Compound period](https://openmusictheory.github.io/compoundPeriod.html) · Nghe hai mức kết trong một cấu trúc dài.
- [Compound Sentence](https://openmusictheory.github.io/compoundSentence.html) · Mở rộng ý trình bày trước khi tăng chuyển động.
- [The Small Ternary](https://openmusictheory.github.io/smallTernary.html) · Đưa ý mở trở lại với điểm kết mới.
- [The small binary](https://openmusictheory.github.io/smallBinary.html) · Phân biệt lặp từng đoạn với quay lại chủ đề.
- [External Expansions](https://openmusictheory.github.io/externalExpansions.html) · Tách phần dẫn và phần kéo dài sau kết.
- [Internal Expansions](https://openmusictheory.github.io/internalExpansions.html) · Kéo dài câu bằng lặp mảnh ở giữa.
- [Analyzing poetry](https://openmusictheory.github.io/analyzingPoetry.html) · Liên kết hình ảnh giữa hai câu hát.
- [Syncopation in pop/rock music](https://openmusictheory.github.io/syncopation.html) · Nghe nhóm 3+3+2 khác với chia ba đều.
- [The "50s doo-wop" progression](https://openmusictheory.github.io/popRockHarmony-dooWop.html) · Thử hai đường về bậc năm trong doo-wop.
- [The "Puff" progression](https://openmusictheory.github.io/popRockHarmony-puff.html) · So hai cách hòa âm cho bass Đô Mi Fa.
- [The lament progression](https://openmusictheory.github.io/popRockHarmony-lament.html) · Viết hai nét hát trên nền bass đi xuống.
- [Circle-of-fifths progression, minor mode](https://openmusictheory.github.io/popRockHarmony-fifths.html) · Nghe hai điểm tựa trong vòng pop/rock thứ.
- [Plagal progressions](https://openmusictheory.github.io/popRockHarmony-plagal.html) · Nhận ra bước về chủ qua hai lần biến cách.
- [Form in pop/rock music – Formal containers and module structures](https://openmusictheory.github.io/popRockForm-containers) · Tạo chuyển hướng ở câu thứ ba của một đoạn pop.
- [Form in pop/rock music – Formal functions](https://openmusictheory.github.io/popRockForm-functions) · Dẫn từ bridge trở lại điệp khúc.

## Bảy bài thu giọng · a7169c6844ae

351 bản ghi, 349 bài đủ trường, 325 URL bài, 349 vị trí nguồn, 17 nhóm xuất bản thuộc phân bổ. 341/500 bài theo mục tiêu (68,2%), tám bài bổ trợ. Hai bản ghi rb-pino và rb-toledo chưa đủ quyền và trường để làm thẻ học.

| Chủ đề | Đã có | Mục tiêu | Thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 63 | 80 | 17 |
| Nhạc lý và hòa âm | 51 | 70 | 19 |
| Nhịp, groove và pocket | 37 | 60 | 23 |
| Giai điệu và sáng tác | 22 | 45 | 23 |
| Bố cục | 28 | 40 | 12 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 24 | 35 | 11 |
| Luyện tai | 10 | 20 | 10 |
| Sản xuất theo thể loại | 16 | 35 | 19 |
| Tổng | 341 | 500 | 159 |

- [Recording Vocals](https://www.soundonsound.com/techniques/recording-vocals) · Matt Houghton · Tạo điều kiện để thử lại câu hát thoải mái hơn.
- [Vocal Comping & Editing](https://www.soundonsound.com/techniques/vocal-comping-editing) · Mike Senior · Giữ đầu chữ khi ghép hai lần hát.
- [Tracking Vocals Without Headphones](https://www.soundonsound.com/techniques/tracking-vocals-without-headphones) · Matt Houghton và Neil Rogers · Phân biệt nhạc lọt từ loa với tiếng phòng.
- [Vocal Recording & Production Masterclass](https://www.soundonsound.com/techniques/vocal-recording-production-masterclass) · Paul White · Tạo một bản hát từ các câu liền mạch.
- [Recording Vocals on a Computer](https://www.soundonsound.com/techniques/recording-vocals-computer) · Paul White · Giữ cảm giác liền mạch khi thu lại một câu.
- [Capturing A Good Vocal Performance](https://www.soundonsound.com/techniques/capturing-good-vocal-performance) · Hugh Robjohns · Đặt lời bài hát để không phải quay đầu khỏi mic.
- [Q. How can I improve my vocal recordings?](https://www.soundonsound.com/sound-advice/q-how-can-improve-my-vocal-recordings) · Nhiều tác giả (Various) · Điều chỉnh tương quan giọng và nhạc khi hát.

## Luyện tai · 406229a10cca

361 bản ghi, 359 bài với 335 URL và 359 vị trí. 351/500 bài đúng phân bổ (70,2% số bài), tám bài kỹ thuật bổ trợ, hai bản ghi ngoài thẻ học. Giữ 17 nhóm xuất bản chính và 59 bài được nhúng. Luyện tai đạt số lượng yêu cầu, còn phải kiểm tra chất lượng dạy bằng người thật.

| Chủ đề | Có | Mục tiêu | Thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 63 | 80 | 17 |
| Nhạc lý và hòa âm | 51 | 70 | 19 |
| Nhịp, groove và pocket | 37 | 60 | 23 |
| Giai điệu và sáng tác | 22 | 45 | 23 |
| Bố cục | 28 | 40 | 12 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 24 | 35 | 11 |
| Luyện tai | 20 | 20 | 0 |
| Sản xuất theo thể loại | 16 | 35 | 19 |
| Tổng | 351 | 500 | 149 |

- [Chirp](https://manual.audacityteam.org/man/chirp.html) · Interpolation · So hai cách quét cùng một quãng cao độ.
- [Noise](https://manual.audacityteam.org/man/noise.html) · Pink noise · Phân biệt nhiễu trắng và nhiễu hồng khi nghe cùng mức.
- [Tone](https://manual.audacityteam.org/man/tone.html) · Waveform · Nghe màu âm thay đổi trong khi nốt gốc giữ nguyên.
- [Tremolo](https://manual.audacityteam.org/man/tremolo.html) · Frequency (Hz) · Đếm tốc độ rung của mức âm trên một nốt dài.
- [Reverse](https://manual.audacityteam.org/man/reverse.html) · end of the audio · Tìm điểm rơi của một tiếng gõ đảo chiều.
- [Echo](https://manual.audacityteam.org/man/echo.html) · Delay time (seconds) · Gõ lại khoảng cách giữa các tiếng vọng.
- [Wahwah](https://manual.audacityteam.org/man/wahwah.html) · moving band-pass filter · Theo dõi vùng sáng chạy qua các họa âm.
- [Distortion](https://manual.audacityteam.org/man/distortion.html) · Hard Clipping · Nhận ra tiếng gắt do xén đỉnh khi đã cân mức.
- [Change Speed and Pitch](https://manual.audacityteam.org/man/change_speed.html) · Speed Multiplier · Nghe nốt cao lên khi cả đoạn chạy nhanh hơn.
- [Beats · Physclips](https://www.animations.physics.unsw.edu.au/jw/beats.htm) · beat frequency · Đếm nhịp phồng khi hai nốt lệch rất ít.

### Bổ sung bài nghe MIDI · 22/12/2026

373 bản ghi, 371 bài có mục tiêu và bài tập, 335 URL bài học, 371 vị trí tham chiếu phân biệt. Trong 371 bài, 363 thuộc phân bổ chính, 8 bổ trợ. 72,6% là tỷ lệ số lượng bài thuộc phân bổ. Mỗi bài có một nhóm chính. 17 nhóm xuất bản chính, 19 tên trong các bài có cấu trúc.

| Nhóm | Hiện có | Mục tiêu | Còn thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 65 | 80 | 15 |
| Nhạc lý và hòa âm | 52 | 70 | 18 |
| Nhịp, groove và pocket | 42 | 60 | 18 |
| Giai điệu và sáng tác | 26 | 45 | 19 |
| Bố cục | 28 | 40 | 12 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 24 | 35 | 11 |
| Luyện tai | 20 | 20 | 0 |
| Sản xuất theo thể loại | 16 | 35 | 19 |
| Tổng | 363 | 500 | 137 |

12 công cụ từ [tài liệu Live 12](https://www.ableton.com/en/live-manual/12/midi-tools/) dùng chung một URL đã có trong kho. Mỗi công cụ có mục riêng, phép thử riêng và hai đoạn âm gốc. Đã kiểm tra locator với collector. Bốn công cụ đã có từ trước vẫn giữ bài gốc.

- 12.2.1 Arpeggiate · Tạo khoảng thở giữa các nốt rải.
- 12.2.5 LFO · Vẽ rung cao độ cho nốt MIDI bằng dao động tuần hoàn.
- 12.2.6 Ornament · Đặt một cú gõ nhẹ ngay trước tiếng trống chính.
- 12.2.7 Quantize · Căn đuôi nốt mà vẫn giữ cách vào phách.
- 12.2.9 Span · Chuyển một câu đàn từ liền tiếng sang ngắt tiếng.
- 12.2.10 Strum · Điều khiển độ lệch thời gian khi quạt hợp âm.
- 12.2.11 Time Warp · Tạo một đoạn tăng tốc cục bộ mà vẫn khớp điểm kết.
- 12.2.12 Velocity Shaper · Di chuyển trọng âm mà không đổi vị trí nốt.
- 12.3.1 Rhythm · Viết hai mẫu trống cùng độ dài nhưng khác số cú đánh.
- 12.3.2 Seed · Tạo vật liệu giai điệu đơn âm trong một khoảng hẹp.
- 12.3.3 Shape · Vẽ đường lên xuống cho giai điệu.
- 12.3.4 Stacks · Nghe vai trò của hợp âm kế tiếp trong một giọng.

## 2026-12-22 · 011f0dc8093f · Hòa âm, phối bè và tiết tấu

403 bản ghi, 401 bài đủ trường trên 365 URL. 393/500 bài trong phân bổ, tương đương 78,6% số lượng. 8 bài bổ trợ được giữ riêng. Còn 107 bài. Số này chưa đo độ chính xác hoặc khả năng dạy.

| Nhóm | Số bài | Mục tiêu | Thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 65 | 80 | 15 |
| Nhạc lý và hòa âm | 70 | 70 | 0 |
| Nhịp, groove và pocket | 44 | 60 | 16 |
| Giai điệu và sáng tác | 28 | 45 | 17 |
| Bố cục | 32 | 40 | 8 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 17 | 25 | 8 |
| Sản xuất giọng hát | 24 | 35 | 11 |
| Luyện tai | 20 | 20 | 0 |
| Sản xuất theo thể loại | 20 | 35 | 15 |

### Nội dung đã đối chiếu

Robert Hutchinson, University of Puget Sound. Mỗi liên kết trỏ tới một chương khác nhau. Báo cáo collector cục bộ nằm trong harmonySources, có checksum, thời điểm đọc và kết quả dò tiêu đề. Bài tập và âm thanh tự biên soạn.

- [Tonicization](https://musictheory.pugetsound.edu/mt21c/Tonicization.html) · Nghe một hợp âm tạm thành điểm nghỉ.
- [Writing Secondary Dominants](https://musictheory.pugetsound.edu/mt21c/WritingSecondaryDominants.html) · Dựng hợp âm dẫn tới một đích đã chọn.
- [Irregular Resolutions of Secondary Chords](https://musictheory.pugetsound.edu/mt21c/IrregularResoltionsOfSecondaryDominants.html) · Theo dõi đường đi khi át phụ đổi đích.
- [Secondary Diminished Chords](https://musictheory.pugetsound.edu/mt21c/SecondaryDiminishedChordSection.html) · Dẫn vào hợp âm bằng nốt cách nửa cung.
- [The Neapolitan Chord](https://musictheory.pugetsound.edu/mt21c/NeapolitanIntroduction.html) · Tìm nốt trầm của hợp âm Napoli đảo một.
- [Types of Augmented Sixth Chords](https://musictheory.pugetsound.edu/mt21c/TypesOfAugmentedSixthChords.html) · Nghe hai bè tách ra tới cùng tên nốt.
- [Descending Chromatic Bass Lines](https://musictheory.pugetsound.edu/mt21c/DescendingChromaticBassLines.html) · Nghe được sáu điểm của đường trầm đi xuống.
- [Key Relationships](https://musictheory.pugetsound.edu/mt21c/KeyRelationships.html) · So sánh hai giọng qua hóa biểu.
- [Modulations with Diatonic Pivot Chords](https://musictheory.pugetsound.edu/mt21c/ModulationsWithDiatonicPivotChords.html) · Đổi vai trò một hợp âm giữa hai giọng.
- [How to Recognize a Key After a Modulation](https://musictheory.pugetsound.edu/mt21c/HowToRecognizeAKeyAfterAModulation.html) · Kiểm tra điểm nghỉ sau khi đổi giọng.
- [Modulations Without Pivot Chords](https://musictheory.pugetsound.edu/mt21c/ModulationsWithoutPivotChords.html) · Đổi giọng ngay ở ranh giới câu.
- [The Fully Diminished Seventh as Pivot Chord](https://musictheory.pugetsound.edu/mt21c/TheFullyDiminishedSeventhAsPivotChord.html) · Nghe cùng một cụm giảm dẫn tới hai giọng.
- [Exceptions Created by Harmonic Sequences](https://musictheory.pugetsound.edu/mt21c/ExceptionsCreatedBySequences.html) · Phát hiện quy luật lặp trong đường hợp âm.
- [Chord Symbol Specifics](https://musictheory.pugetsound.edu/mt21c/ChordSymbolSpecifics.html) · Đọc ký hiệu sáu và mười ba.
- [Altered Dominant Seventh Chords](https://musictheory.pugetsound.edu/mt21c/AlteredDominantSeventhChords.html) · Thử một thay đổi trên hợp âm át bảy.
- [Pandiatonicism](https://musictheory.pugetsound.edu/mt21c/Pandiatonicism.html) · Tạo màu từ một bộ nốt mà không buộc về chủ.
- [Quartal, Quintal, and Secundal Harmony](https://musictheory.pugetsound.edu/mt21c/QuintalHarmony.html) · So sánh độ mở của ba kiểu xếp nốt.
- [Polychords](https://musictheory.pugetsound.edu/mt21c/polychords.html) · Tách hai cụm hợp âm phát cùng lúc.
- [Texture](https://musictheory.pugetsound.edu/mt21c/Texture.html) · Phân biệt số nốt vang và số đường chuyển động.
- [Chorale Texture](https://musictheory.pugetsound.edu/mt21c/ChoraleTexture.html) · Đặt một khối hòa âm dưới từng nốt giai điệu.
- [Arpeggiated Accompaniments](https://musictheory.pugetsound.edu/mt21c/ArpeggiatedAccompaniments.html) · Tạo chuyển động trên nốt trầm giữ dài.
- [Block Chord Accompaniments](https://musictheory.pugetsound.edu/mt21c/BlockChordAccompaniments.html) · Tạo nhịp đệm bằng cả khối nốt.
- [Afterbeats and Offbeats](https://musictheory.pugetsound.edu/mt21c/AfterbeatsOffbeats.html) · Phân biệt đánh sau phách đầu và đánh giữa phách.
- [The 3–2 Son Clave](https://musictheory.pugetsound.edu/mt21c/ThreeTwoClave.html) · Giữ đúng chiều của chu kỳ son clave.
- [Distinctive Bass Lines](https://musictheory.pugetsound.edu/mt21c/DistinctiveBassLines.html) · Viết câu trầm làm dấu nhận diện.
- [Standard Chord Progressions](https://musictheory.pugetsound.edu/mt21c/StandardChordProgressions.html) · Dẫn về đầu câu bằng một vòng turnaround jazz.
- [How to Determine Chord-Scale Relationships](https://musictheory.pugetsound.edu/mt21c/HowToDetermineChord-ScaleRelationships.html) · Tìm bộ nốt khớp hợp âm jazz.
- [Harmonizing the Bebop Scale](https://musictheory.pugetsound.edu/mt21c/harmonizing-bebop-scale.html) · Đặt bốn bè dưới thang bebop trưởng.
- [Incomplete Neighbor](https://musictheory.pugetsound.edu/mt21c/IncompleteNeighbor.html) · Tìm nốt ngoài hợp âm chỉ có một phía đi liền bậc.
- [Impressionism](https://musictheory.pugetsound.edu/mt21c/Impressionism.html) · Thử màu điệu thức trong nhạc ấn tượng.

## 2026-12-22 · 501a2a8e28e6 · Kiểm tra và bàn giao bản master

411 bản ghi đủ điều kiện, 409 bài có đủ trường, 373 URL bài, 409 vị trí riêng. 401/500 theo mục tiêu số lượng (80,2%), 8 bài bổ trợ. Còn 99. Nhóm mastering đã đủ 25 bài về số lượng, bao gồm kiểm tra kỹ thuật và bàn giao. Cần người làm mastering thẩm định bài tập trong điều kiện làm việc thực tế.

| Nhóm | Số bài | Mục tiêu | Thiếu |
|---|---:|---:|---:|
| FL Studio và MIDI | 65 | 80 | 15 |
| Nhạc lý và hòa âm | 70 | 70 | 0 |
| Nhịp, groove và pocket | 44 | 60 | 16 |
| Giai điệu và sáng tác | 28 | 45 | 17 |
| Bố cục | 32 | 40 | 8 |
| Thiết kế âm thanh | 35 | 35 | 0 |
| Mixing | 38 | 55 | 17 |
| Mastering | 25 | 25 | 0 |
| Sản xuất giọng hát | 24 | 35 | 11 |
| Luyện tai | 20 | 20 | 0 |
| Sản xuất theo thể loại | 20 | 35 | 15 |

Tám nguồn mới từ Audacity Manual, đối chiếu từng vị trí qua masterVerifiedSources.

- [Find Clipping · Start Threshold](https://manual.audacityteam.org/man/find_clipping.html) · Tìm đoạn chạm trần liên tiếp trên bản master.
- [Plot Spectrum · Size](https://manual.audacityteam.org/man/plot_spectrum.html) · Kiểm tra cụm tần số thấp trên bản master.
- [Quality Preferences · Conversion](https://manual.audacityteam.org/man/quality_preferences.html) · Phân biệt bộ chuyển đổi lúc phát và lúc xuất.
- [Sample Rates · Bandwidth](https://manual.audacityteam.org/man/sample_rates.html) · Chọn tần số lấy mẫu theo yêu cầu bàn giao.
- [Advanced Mixing Options](https://manual.audacityteam.org/man/advanced_mixing_options.html) · Kiểm tra thứ tự kênh trước khi giao master.
- [Exporting multiple audio files · Split files based on](https://manual.audacityteam.org/man/export_multiple.html) · Tách các bài trong bản master album theo nhãn.
- [Export Audio · Export Range](https://manual.audacityteam.org/man/file_export_dialog.html) · Giữ đúng phần đầu và đuôi bản master.
- [Metadata Tags Editor · Tag and Value fields](https://manual.audacityteam.org/man/metadata_editor.html) · Soát tên nghệ sĩ và thứ tự bài trên tệp giao.

## FL Studio trên PC · 22/12/2026

Bổ sung 15 bài thực hành từ 8 trang Image-Line. Collector xác minh từng mục trong flSourcesVerified/collection.json. Bảy trang đã được dùng cho thao tác khác nên tổng số URL bài riêng tăng từ 373 lên 374. Mỗi bài có câu hỏi, giải thích hai cấp, thao tác thử, điều kiện nghe, phép đối chiếu, lỗi thường gặp và giới hạn riêng. Chỉ lưu metadata, checksum và bài tự biên soạn. Chưa có thẩm định chuyên môn và chưa chạy thao tác trực tiếp trong FL Studio.

| Tài liệu | Thao tác có thể kiểm tra |
| --- | --- |
| [Toolbar](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/toolbar_panels.htm) | So PAT và SONG, đặt tốc độ bằng Tap |
| [Project General Settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/songsettings_settings.htm) | Đặt số chỉ nhịp, kiểm tra độ phân giải PPQ |
| [File](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_file.htm) | Đóng gói FLP và sample |
| [MIDI Settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_midi.htm) | Kiểm tra điểm bắt đầu điều khiển của Pickup |
| [Piano roll Menu](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_menu.htm) | Xem nốt mờ, chuyển quãng tám và ghép nốt |
| [Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm) | Điều khiển thời gian trượt của Slide |
| [Channel Rack](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm) | Nhóm kênh, lặp hàng ngắn và điều chỉnh Swing Mix riêng |
| [Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm) | Dịch nội dung trong khung và kết xuất hàng |

Chạy `python -m tools.coverage35` để đếm lại. 426 bản ghi, 424 bài thực hành, 416/500 theo phân bổ, 8 bổ trợ, 17 nhà xuất bản chính. 136 bài thuộc tài liệu FL Studio trên nhiều nhóm kỹ năng. Riêng nhóm FL Studio và MIDI đã có 80/80. Không tính 13 cặp A/B mới thành bài giảng riêng.

## Bố cục · FL Studio

Tám bài mới giải quyết tám tình huống bố cục độc lập. Collector formIL35v2 xác minh vị trí ở [Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm), [Patterns](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_patterns.htm), [Audio Clip](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_audioclip.htm) và [Automation Clip](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_automationclip.htm). Các ví dụ âm thanh do dự án tổng hợp, không mô phỏng thuật toán time stretch hay crossfade của nhà sản xuất. 40/40 bài bố cục theo số lượng. Chưa thẩm định chất lượng giảng dạy độc lập.

## 2026-12-22 · Mixing trong FL Studio

Collector mixIL35 đã đối chiếu 17 vị trí trong [Mixer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm), [Mixer Menu](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer_mixermenu.htm), [Fruity Limiter](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Limiter.htm), [Parametric EQ 2](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Parametric%20EQ%202.htm), [Reeverb 2](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Reeverb%202.htm), [Delay 3](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Delay%203.htm). Mỗi bài có tình huống, thao tác và cách kiểm tra riêng. Chỉ dùng liên kết và vị trí làm bằng chứng, không nhúng nội dung hướng dẫn của Image-Line. Các mẫu nghe đều tạo từ tín hiệu do dự án tự tổng hợp.

Chỉ mục 46b3b20ada93 có 451 bản ghi được xác thực, 449 bài trên 375 URL, 161 bài thuộc tài liệu Image-Line và 59 bài có quyền nhúng. Đủ 55/55 Mixing. Tính theo hạn mức từng nhóm đã có 441/500 bài và 8 bài bổ trợ. Còn thiếu 17 sáng tác, 16 nhịp, 15 thể loại và 11 sản xuất giọng hát. Số lượng chưa chứng minh chất lượng dạy học.

## 2026-12-22 · Nhịp và độ nhún trong FL Studio

pocketIL16 xác minh đủ 16 vị trí trên [Channel Rack](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm), [Channel Settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/chansettings_misc.htm), [Quantizer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm), [FPC](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/FPC.htm), [NewTime](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Newtime.htm). Chỉ lưu siêu dữ liệu, liên kết và nội dung dạy học tự biên soạn. Chỉ mục daa4144815f0 gồm 465 bài, 465 vị trí trên 376 URL, 17 nhà xuất bản chính, 59 bài được nhúng, 177 bài Image-Line. Nhóm nhịp đủ 60/60 bài theo số lượng. 457/500 tính theo hạn mức từng nhóm, tám bài bổ trợ.

## 2026-12-22 · Giọng hát trong FL Studio

singIL11 đối chiếu 11 vị trí ở [NewTone](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Newtone.htm) và [Pitcher](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Pitcher.htm). Sáu bài về chỉnh sửa sau khi thu và năm bài về xử lý cao độ trong Pitcher. Phần bài tập và âm thanh do dự án tự tạo, trang gốc chỉ dùng để tra cứu. Không cấp thêm quyền nhúng hay huấn luyện.

Chỉ mục ce1f2b3eecda có 478 bản ghi, 476 bài tại 476 vị trí trên 376 URL, 17 nhà xuất bản chính. 188 bài thuộc Image-Line và 59 bài trong toàn kho có quyền nhúng. Đủ 35/35 bài sản xuất giọng hát. Kho có 468/500 bài theo phân bổ và tám bài bổ trợ. Còn 17 bài sáng tác, 15 bài sản xuất theo thể loại.

## 2026-12-22 · Đủ chỉ tiêu phân bổ
Đã kiểm tra 32 vị trí trên 21 bài Splice tại spArt500 và spVocal500. Có một URL đã dùng ở mục khác. Các chủ đề gồm [biến tấu](https://splice.com/blog/how-to-develop-a-melody/), [hợp âm trap](https://splice.com/blog/how-to-make-trap-beat-fl-studio/), [trống](https://splice.com/blog/drum-patterns-different-genres/) và [bass](https://splice.com/blog/how-to-make-basslines/). Ví dụ FL Studio, bài tập và 26 cặp âm thanh là nội dung tự soạn. Không nhúng hay huấn luyện bằng tài liệu Splice.
Chỉ mục 39988793cbdd có 508 bài tại 508 vị trí trên 396 URL, 17 nhà xuất bản chính, 59 bài được nhúng. Gồm 188 bài Image-Line và 32 bài thực hành FL Studio tham khảo Splice. Sáng tác đủ 45 và thể loại đủ 35. Tổng 500/500 theo 11 nhóm và tám bài bổ trợ. Cần chuyên gia kiểm chứng từng nhận định trước khi nghiệm thu.

## 2026-12-22 · Độ phủ nguồn theo phép thử

Chỉ mục 2c4191f4b4c6 giữ 508 thẻ, gồm 220 thẻ cho FL Studio. sliceReleaseNav kiểm đủ câu hỏi và mục tiêu của 220 bài, cả khi đổi chủ đề từ phép đo mono. 59 mã nguồn có bài tập tự soạn được phép nhúng. sliceReleaseFL đo giao giữa nguồn đích và nhóm này, 0/150 trên dev và 0/150 trên held của bộ lớn. Chỉ báo cáo số lượng, không xuất danh sách nguồn đích. Khi đánh giá vector phải công bố riêng độ phủ trước khi diễn giải số câu đúng.

## 2026-12-22 · Chỉ mục ee04976bcf94
508 bài gồm 220 thẻ FL Studio, 151 cặp nghe theo yêu cầu gồm 94 cặp FL. Mười cặp mới minh họa bài đã có, không cộng vào số lượng bài. 30 câu tự soạn trong tests/fl_editing35.tsv được chạy cả có dấu và không dấu. Chỉ dùng làm kiểm tra hồi quy. Quyền embedding giữ nguyên.

## 2026-12-22 · Đếm lại sau sửa tìm kiếm
tools.coverage35.coverage trên 510 bản ghi trả 500/500 ở 11 nhóm, tám bài bổ trợ, 396 URL có bài, 17 nhà xuất bản trong phần phân bổ, không có mục lệch tên miền so với danh mục. 80 vị trí thuộc riêng mục FL Studio và MIDI. Có tổng cộng 220 thẻ FL Studio khi tính cả các mục khác. Phép kiểm tên miền không xác nhận tính độc lập pháp nhân hoặc độ chính xác của bài.

## 2026-12-23 · 4cfef5c
Giữ 510 bản ghi trên ee04976bcf94. cleanGates23/navigation.log xác nhận 508 bài và 220 thẻ FL Studio. Không tính 50 câu mở về thao tác và 40 câu mở về hòa âm vào số bài. 151 cặp nghe trong danh mục gồm 94 cặp FL. Ví dụ chuyển giọng tính theo câu hỏi không tăng các số này.

## 2026-12-23 · 6734eec
stableGate23/navigation.log xác nhận mở đủ 508/508 chương trên chỉ mục b6d03e050216. Có 220 thẻ FL Studio, 220 mục tiêu và 220 câu hỏi dẫn đến đúng bài. Giữ 510 bản ghi, 396 URL, 17 nhà xuất bản theo danh mục và 151 cặp nghe, gồm 94 cặp FL Studio. Bốn bộ composition, studiolistening, beginnermusic và productionpractice thêm 60 + 57 + 60 + 48 câu mở tự biên soạn. Không tăng số nguồn, số bài hoặc số câu độc lập.

## 2026-12-23 · 71f5d5d
Không nhập thêm nguồn. 510 bản ghi, 508 chương, 220 thẻ FL Studio, 396 URL và 17 nhà xuất bản theo danh mục. Hai tệp mở teaching_hearform35.tsv và teaching_studiorequests35.tsv gồm 108 câu phát triển, không tính vào số bài hay kết quả nghiệm thu. Vẫn có 151 cặp trong danh mục, các biến thể hợp âm chín sinh tại thời điểm hỏi không phải bản ghi mới.
