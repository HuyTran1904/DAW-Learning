# 9.1 · Tự học chuyên sâu

[Trạng thái triển khai và kiểm thử](STATUS.md) · [Theo dõi từng bài](progress.tsv)

## Kiểm kê trước sửa

HEAD 870bbbfffb746cfb53720c5b6396f1b2379b57d5, đúng mốc. Python 3.11.9, Node 22.22.0, npm 10.9.4. Chỉ có tài liệu 9.1 chưa theo dõi trước sửa. [Danh sách cố định](baseline.tsv) giữ ID, phiên bản, dạng, 65 khóa cũ kể cả đích chung, mục tiêu, loại minh chứng dự kiến và điều phải dạy cách kiểm. 350 hàng, sáu cột nội dung đều không rỗng và không trùng nguyên văn trong từng cột. Không dùng bản chụp làm dữ liệu hiển thị.

- T thao tác và quan sát, D hồ sơ hoặc khôi phục, L đối chiếu tai, M sự kiện nốt và chủ ý, W âm thanh và mốc so, E phương án sáng tạo. Phân loại biên tập sơ bộ, không buộc tải tệp cho mọi bài W. Mục tiêu là biến kết quả mong đợi ở cột cuối thành phép kiểm có thể bác bỏ. Xem [kiểm kê cũ](../BASE.md) về lesson_guides, checks, resources, FirstSong, Studies, ABX. Giữ quyền mở 65 kỹ năng và sổ cũ. Không chuyển tự khai thành xác nhận.
- Bản đầu nạp 314.486 byte JSON cho /self/units, trung bình 4,84 ms dựng catalog trên 25 lần bỏ cache trong tiến trình, chưa tính HTTP. Chỉ ba ID buộc WAV. Mọi bản nộp bắt marker, tự kiểm bắt sáu điểm. Bài cấp cao giấu phần thực hành, dùng câu hỏi học phần. Mọi ID thiếu đề tuần riêng, chưa có rubric chuyên môn. A06.05 trỏ A06.04 theo thứ tự, không trỏ I06.02 về nén. CalendarStudy chỉ tính 48 giờ. Không coi mở tiêu đề bằng Edge là đã kiểm luồng.
- Chuẩn theo thứ tự Z01.08, F04.02 (velocity, ôn độ dài tại F04.01), P02.06, I08.10, A06.05, R05.10. Giữ riêng A01.10 để kiểm giao thoa. Cấp 4 có 8 bài sáng tạo, cấp 5 có 5. Cần thêm ít nhất 16 và 15 sau biên soạn.
- Trước sửa, tools.road40 zero before91 python tests/test_selfstudy.py tests/test_self_catalog.py tests/test_song38.py tests/test_review76.py tests/test_rubric75.py qua 75 ca, một cảnh báo thư viện. Cơ sở thử riêng. Sổ self_v1 thêm dòng theo khóa hồ sơ, dự án, bài, revision. Không chạm songs_v1 và lịch MIDI trên trình duyệt.

## Đối chiếu nguồn và phạm vi

Tra cứu 24/12/2026 theo ngày máy. Tài liệu trực tuyến của Image-Line có thể thay đổi theo phiên bản. Các mục bên dưới chỉ dùng biên tập, ứng dụng không tải chúng. Chưa xác nhận trực tiếp edition hay plugin cụ thể của người học.

- [Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm) cho làn sự kiện và độ dài.
- [Mixer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm) cho đường đi và tín hiệu tổng.
- [Maximus](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Maximus.htm) và [Maximus Controls](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Maximus_Controls.htm) cho đường truyền, bộ chia, dải LOW và xử lý MASTER. Ví dụ và câu hỏi viết riêng, không chứa nhạc hoặc preset.

## Lưu và ôn

Mở sổ cùng tên hồ sơ và dự án. Chọn cách học, lưu nháp để giữ bước hiện tại. Mở thuật ngữ không tăng hỗ trợ. Mức gợi ý lưu ngay, chỉ hiện sau khi máy chủ ghi thành công. Ghi lại tệp ở máy riêng, chọn lại khi nghe. Mở lịch ôn tính từ lần tự kiểm đầu tiên theo UTC+7. Làm sớm là luyện, không ghi nhận đã chờ. Mỗi mốc cần tự khai độc lập trên đề tương ứng và bằng chứng mới.

Dừng máy chủ sau khi lưu, sao chép cả thư viện và sổ .songs.sqlite3 trước nâng cấp. Tiếp tục bản nháp cũ với tiêu chí v1. Chọn đề mới sau tự kiểm để chuyển sang 9.1. Lịch sử giữ nguyên. Nếu quay về ứng dụng v1, dùng cặp tệp sao lưu v1 trong thư mục riêng vì bản cũ không hiểu trường mới. Không ghi đè sổ hiện hành. Xem [lịch ôn MIDI và JSON riêng](../GUIDE.md) và [phiếu thử](../TRIAL.md).

## Z01 · kiểm tra biên tập

Mười đề tách nguồn gõ, chỗ lưu, tệp trùng tên, ô lệnh, nốt, khoảng chờ, đường Mixer, chặng mất tiếng, nhánh lưu và phiên bàn giao. Z01.08 bắt tệp, Z01.02 kiểm bằng đường dẫn thay mốc nghe. Vị trí chức năng tra theo [Audio Settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_audio.htm), [Toolbar](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/toolbar_panels.htm), [Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm), [Channel Rack](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm), [Menu](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_file.htm) và [Export](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm). Không xác nhận thao tác trên máy người dùng.

## Chạy và kiểm lại trên Windows

Từ thư mục gốc sau khi đã cài các phụ thuộc theo README.

~~~powershell
$env:DAW_DISABLE_LOCAL_MODEL="1"
$env:DAW_RETRIEVAL="fts"
$env:PC_WORKERS="1"
npm.cmd --prefix frontend run build
.\start-v2.cmd
~~~

Dùng [mục lục](http://127.0.0.1:8765/learn/self) hoặc [Z01.08](http://127.0.0.1:8765/learn/self/Z01.08), [F04.02](http://127.0.0.1:8765/learn/self/F04.02), [P02.06](http://127.0.0.1:8765/learn/self/P02.06), [I08.10](http://127.0.0.1:8765/learn/self/I08.10), [A06.05](http://127.0.0.1:8765/learn/self/A06.05), [R05.10](http://127.0.0.1:8765/learn/self/R05.10) và [A01.10](http://127.0.0.1:8765/learn/self/A01.10). Tắt mạng ngoài sau khi cài. Thử bản nháp mới bằng thư viện riêng, chọn lại tệp sau khi mở lại sổ.

~~~powershell
.\.venv\Scripts\python -m tools.road40 zero pyRepair91 python
.\.venv\Scripts\python -m tools.road40 zero backF0291 python tests/test_self_catalog.py tests/test_selfstudy.py tests/test_depth91.py tests/test_rubric75.py tests/test_review76.py tests/test_song38.py tests/test_curriculum.py tests/test_learning_path.py tests/test_classroom.py tests/test_model71.py
.\.venv\Scripts\python -m tools.road40 zero webF0291 web,diff
.\.venv\Scripts\python -m tools.road40 zero moduleF0291 edge depth91 -g "F02[.]"
.\.venv\Scripts\python -m tools.pack91
~~~

Đổi nhãn cho lần chạy mới để giữ duy nhất một thư mục mỗi nhãn. Đọc steps.jsonl và run.json ở .local-grading/road40/zero. Công cụ tools.depth91 ghi lại progress.tsv từ danh sách nhãn Edge thành công. Truyền đủ các nhãn cần giữ, hoặc dùng một lượt tổng hợp kiểm hết bài đã viết. Không dùng nhãn cũ nếu tệp bài đã đổi hoặc vừa được checkout lại. Tệp theo dõi là ảnh chụp lần kiểm, các cột thực hành ngoài FL, thẩm định và học viên cần sổ bằng chứng riêng trước khi có thể đánh dấu.

## Sáu thay đổi tiêu biểu

| Cấp | Thiếu ở bản trước | Học viên luyện và tự kiểm |
|---|---|---|
| 0 · Z01.08 | Ít chỉ dẫn khi vạch không chạy | Theo nguồn và cột mức, tách lỗi thiết bị khỏi lỗi vùng, phục hồi từng chặng rồi thử WAV A ngoài FL. |
| 1 · F04.02 | Chỉ đổi một cột lực | Hoàn tác rồi đổi riêng đuôi, kiểm nguồn phát trọn và tự chọn trọng âm. Lưu hai phép kiểm trong sổ. |
| 2 · P02.06 | Dễ quy lỗi cho lưới | Đánh dấu cú tốt và cú mờ, tắt bốn cách, tách sai biên xuất, chọn độ lơi từ cặp WAV và số MIDI tùy chọn. |
| 3 · I08.10 | Liệt kê năm bài | Chốt tiêu chí dừng từ đầu, thử một sửa sau nghỉ, so ba mốc và truy mã năm dự án. Có thể giao A nếu B chỉ to hơn. |
| 4 · A06.05 | Mới nêu nén dải và bỏ qua | Hiểu đường cong và vùng chia, cân mức, so trung tính với chỉnh tay, kiểm tác dụng phụ. Ghi riêng C chưa thử nếu thiếu plugin. |
| 5 · R05.10 | Một ô giao tệp tổng | Ghi người nghe và vai trò, nhận hai thay đổi sau nộp, kiểm đường tương đối, mã gốc, hai chỗ nối và chi phí. |

## Kiểm tra chuyên môn F03–F05

F03 dùng câu và cách xếp của chính người học. F03.08 có hai cặp so dùng chung một bản để tách ảnh hưởng của nền khỏi độ dài. F03.10 đối chiếu đường trên của hai nền khi tắt bass rồi nghe cả vòng trong WAV. Không có nhạc, MIDI hay đáp án sáng tác đi kèm.

Trong F04, đối chiếu [Snap trong Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm), [Start time và chế độ giữ độ dài](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_qnt.htm) và [Make unique trong Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm). Với F05, tham khảo [Mixer và gộp mono](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm) cùng [mức tín hiệu và quá tải](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer_levelsandmixing.htm). Ghi nhận theo tài liệu Image-Line ngày 24/12/2026 trên máy kiểm. Đối chiếu tài liệu không xác nhận đã thao tác thiết bị, plugin hay dự án của học viên.

## P02 và P03 · kiểm phạm vi áp dụng

P02.03 đo khoảng giữa đầu nốt trước khi nghe cách chia. P02.05 và P02.10 giữ một điểm lơi có chủ đích và kiểm lại trong tổng. P02.06 giữ luồng hai tệp WAV và so MIDI tùy chọn.

Với P03.05 và P03.06 đã tra [Image-Line, Miscellaneous Channel Settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/chansettings_misc.htm) về bàn phím đặt nốt gốc, Cut Groups và giới hạn với nốt Piano roll. Đối chiếu [đường bao âm lượng](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/chansettings_ins.htm) khi cần thử phần nhả. Không giả định mọi nhạc cụ phản ứng như Sampler. Kiểm lại bằng nghe từng nốt và chỗ chuyển trên phiên bản tại máy. P03.07 tách kiểm loa thật khỏi đường nghe lọc tạm. Ghi rõ thiết bị chưa có và trả đường kiểm trước khi xuất.

## P04 và P05 · giọng, nguồn và cách kiểm

Khi dạy P04.05, dùng hướng chuyển giữa hai âm tiết như một giả thuyết để tự nghe theo giọng quen. [Kirby và Ladd, TAL 2016](https://www.isca-archive.org/tal_2016/kirby16_tal.html) khảo sát một tập ca khúc tiếng Việt giới hạn. Bài không quy mỗi dấu thành một hướng nốt bắt buộc. Tự đọc, tự hát, nghe tệp đã thu và phản hồi của người khác là bốn loại bằng chứng riêng.

Với P05, đối chiếu điều khiển [đường bao và bộ lọc](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/chansettings_ins.htm) và [tay nắm fade trên Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm). Thử trên clip sao và giữ tệp thu gốc riêng. Nếu bản cài thiếu điều khiển, ghi phần chưa kiểm thay vì suy ra từ phiên bản trực tuyến.

### Chứng cứ rà soát ngoài ứng dụng

Ba cột DAW, Duyệt độc lập và Thử học viên chứa tham chiếu tới biên bản đã có thật. Công cụ tổng hợp giữ các cột đó theo ID. Cột cuối là SHA-256 của JSON bài học với xuống dòng LF. Khi phiên bản, tệp hoặc nội dung đã đổi, công cụ dừng trước khi ghi bảng nếu còn chứng cứ cũ. Đối chiếu và lưu riêng biên bản cũ với đúng phiên bản trước khi kiểm lại, không chuyển xác nhận cũ sang bài mới. Dòng có đủ tham chiếu vẫn cần đọc biên bản để biết kết quả.

### Tài liệu nghe và lý thuyết bổ sung

P06–P07 dùng cách gọi theo chức năng đoạn, tham khảo [Open Music Theory về hình thức pop và rock](https://openmusictheory.github.io/popRockForm-containers.html). Các phép thử thay đổi vai, rút đoạn và giấu màn hình dùng chính sản phẩm của người học.

## I01 · nghe hòa âm trong câu

I01.01 so cách nghe theo chức năng với cách nghe dựa vào âm giữ và đổi màu. Đối chiếu [Modal Schemas trong Open Music Theory](https://human.libretexts.org/Bookshelves/Music/Music_Theory/Open_Music_Theory_2e_%28Gotham_et_al.%29/07%3A_Popular_Music/7.12%3A_Modal_Schemas). I01.02–04 phân biệt gốc, nốt thấp và khoảng cách tới câu chính theo [Seventh Chords của University of Tennessee](https://musictheorymaterials.utk.edu/wp-content/uploads/2018/10/Seventh-chords.pdf) và [Chord Symbols](https://human.libretexts.org/Bookshelves/Music/Music_Theory/Open_Music_Theory_2e_%28Gotham_et_al.%29/06%3A_Jazz/6.02%3A_Chord_Symbols).

I01.06 dùng nghĩa hẹp của nốt treo có chuẩn bị theo [Nonharmonic Tones của Andre Mount](https://human.libretexts.org/Bookshelves/Music/Music_Theory/Fundamentals_Function_and_Form_%28Mount%29/02%3A_Diatonic_Polyphony_and_Functional_Harmony/2.05%3A_Nonharmonic_Tones). I01.07–10 yêu cầu giữ đúng câu do người học tự viết để so hai cách xử lý. Tên lý thuyết không quyết định cách phối nào phù hợp.

## I02 · đối chiếu phím và pedal

Bảng đo ở các bài có hỗ trợ nhận MIDI loại 0 hoặc 1 với PPQ dương, tối đa 512 KiB và 256 đầu nốt. Đọc thời gian kể cả khi tempo đổi. Mốc tính từ đầu tệp. Nếu thiếu sự kiện tempo trước nốt, báo rõ mặc định. Theo dõi nhả phím và CC64 cùng track, cùng kênh. Nốt trùng chồng, thiếu nhả và thiếu trạng thái pedal có ghi chú riêng. Chỉ các dòng người học chọn mới đi vào trường timing của sổ. Mã tệp rút gọn để đối chiếu, không thay bằng chứng xuất xứ. Không ghi MIDI thô hay tên track vào sổ.

Đối chiếu [MIDI Association, bảng Control Change](https://midi.org/midi-1-0-control-change-messages), [Image-Line MIDI Settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_midi.htm) và [Piano roll](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm). Kiểm ngày 24/12/2026 theo hướng dẫn trực tuyến. Foot pedal controls note off có thể làm thay đổi độ dài nốt ghi thay vì chuyển CC64 tới plugin. Kiểm trên bản cài, bộ điều khiển và nhạc cụ thực trước khi kết luận.

## I04 · thu giọng và xử lý take

Ngày 25/12/2026 đã kiểm [tài liệu Audio Recording của Image-Line](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/recording_audio.htm) về edition hỗ trợ, ASIO trên Windows, vị trí lấy tín hiệu EXT, MIX và FX cùng đường nghe lại. Các nhãn có thể khác bản cài. Đối chiếu [hướng dẫn thu giọng của Shure](https://info.shure.com/en-US/insights/how-to-record-and-mix-vocals) và [Microphone Techniques for Recording](https://www.shure.com/en-US/docs/education/Microphone-Techniques-for-Recording) khi thử ảnh hưởng khoảng cách, hướng và phản xạ phòng. Tệp có sẵn cho luyện nghe và biên tập, không xác nhận kỹ năng đặt mic, kiểm đường thu hay vận hành thiết bị.

## I05 · từ nghe đến đo

Đối chiếu [Mixer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm) và [Fruity Parametric EQ 2](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Parametric%20EQ%202.htm) về đường gửi, Peaking, tần số giữa và BW. Kiểm theo tài liệu ngày 25/12/2026, chưa thao tác plugin trên một bản cài cụ thể.

I05.03, .06 và .08 có bảng đo tùy chọn trong sổ, dùng cùng coach.audio.analyze với Audio Analyzer. WAV được xử lý trên máy. Welch dùng cửa sổ Hann tối đa 4096 mẫu, chồng nửa cửa sổ, trung bình công suất các kênh. Lưới tần số cách nhau theo tần số lấy mẫu chia số mẫu cửa sổ. Tỷ lệ dùng toàn phổ làm mẫu số, dải tính từ biên dưới đến trước biên trên. Tổng có thể thấp hơn 100%. Phần ngoài miền đo, im lặng và đuôi ngắn hơn một bước cửa sổ cần thận trọng. Không suy độ rõ, cao độ cơ bản hay cộng hưởng chỉ từ đỉnh. So tối đa ba đoạn gần nhất trên mỗi bản, lưu riêng các dòng đã chọn vào sổ. Đổi bản khác sẽ xóa các dòng đo để tránh đối chiếu nhầm.

## I06 · độ động và không gian

Đối chiếu hướng dẫn Image-Line ngày 25/12/2026. [Fruity Limiter](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Limiter.htm) có hai nút ATT ở hai trang khác nhau. Bài nén dùng COMP, kiểm đường tín hiệu và không chọn lệnh chỉ gửi điều khiển nếu vẫn cần nghe kick qua đường cũ. [Fruity Reeverb 2](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Reeverb%202.htm) và [Fruity Delay 3](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Delay%203.htm) dùng trên kênh nhận riêng, phân biệt khoảng chờ, thời gian tắt và hồi tiếp. [Automation Clip](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist_automationclip.htm) dùng điều khiển gốc của Mixer. Thao tác thực tế phải kiểm lại theo bản cài và dự án. Không suy đã thử plugin từ số đo WAV.

## I07 · nghe phản biện

I07.03 mở So sánh ABX trong thẻ riêng. Chọn CSV đã xuất sau tám lượt để kiểm mốc, độ dài, mức bù và thứ tự lựa chọn. Sổ chỉ đọc tệp được chọn qua bộ kiểm CSV của coach.abx_history, không nhập lịch sử dùng chung. Tệp cũ thiếu thông tin cân mức ghi rõ chưa biết. Chỉ lưu tóm tắt đã chọn vào nháp. Mức hiển thị làm tròn đến 0,01 dB. Mã rút gọn giúp đối chiếu phiên chứ không chứng minh danh tính, quyền dùng, sự trung thực hay khả năng nghe. Các ca Edge dùng tín hiệu kiểm thử, lựa chọn cố định và thư mục tạm để kiểm phần mềm.

## I08 · chốt và phục hồi dự án

Đối chiếu [File Menu](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/menu_file.htm) về New from template, Save as và Zipped loop package, [Export](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm) về chế độ Tail, khu vực xuất, độ sâu bit và Trim PDC silence ngày 25/12/2026. Nén dự án vào ZIP không bảo đảm đầy đủ plugin, giấy phép hoặc thư viện bên trong nhạc cụ. Cần kiểm đường dẫn trên bản sao. Không chuyển tài nguyên ra ngoài máy trong phép thử.

Trong I08 sổ hiển thị tần số lấy mẫu, kiểu mã hóa WAV, số kênh và số khung bằng 0 liên tiếp ở mỗi mép sau giải mã float32 trên mọi kênh. Không có âm trong toàn tệp thì không xác định hai biên. Nhiễu hoặc dither có thể khiến số khung bằng 0 rất ít dù nghe yên. Dữ liệu cũ vẫn mở được, cần nạp lại WAV để có thông tin mới. Kết quả kiểm tra tệp không xác nhận điều người học nghe thấy.

## Đối chiếu kiến thức A01 và A02

- A01 dùng [Tonicization](https://musictheory.pugetsound.edu/mt21c/Tonicization.html), [Writing Secondary Dominants](https://musictheory.pugetsound.edu/mt21c/WritingSecondaryDominants.html) và [Mode Mixture](https://musictheory.pugetsound.edu/mt21c/ModeMixture.html) để phân biệt nhấn đích tạm thời, mượn màu và đổi tâm. Kiểm thêm [Dorian](https://human.libretexts.org/Courses/Sierra_College/Equipping_the_Musical_Ear/11%3A_Modes/11.02%3A_Characteristics_of_Each_Mode/11.2.02%3A_Dorian), [thay thế hợp âm](https://viva.pressbooks.pub/app/uploads/sites/12/2024/01/substitutions.pdf), [át mở rộng và biến âm](https://viva.pressbooks.pub/app/uploads/sites/12/2020/01/OMT-Altered-and-Extended-Dominants.pdf) và [thay thế tritone](https://www.hooktheory.com/support/musicreference?concept=music-concepts-tritone-substitution).
- A02 đối chiếu chuyển giọng [qua hợp âm chung](https://musictheory.pugetsound.edu/mt21c/ModulationsWithDiatonicPivotChords.html), [không qua hợp âm chung](https://musictheory.pugetsound.edu/mt21c/ModulationsWithoutPivotChords.html), [âm trì tục](https://musictheory.pugetsound.edu/mt21c/PedalPoint.html) và [phân tích vùng hát thường xuyên](https://www.sciencedirect.com/science/article/pii/S0892199720302903). Phân bố nốt giúp đặt câu hỏi cho người hát. Khả năng biểu diễn cần kiểm trực tiếp.
- Các nguồn dùng để đối chiếu khái niệm. Học viên dùng chất liệu riêng, tự nghe để quyết định. A02.10 yêu cầu nộp ba WAV cùng vùng trong một lượt. Riêng A01.10 chỉ mở C sau khi nộp A/B và nhận thay đổi yêu cầu.

## Kiểm tra groove trong A03

Đối chiếu [Global Swing và mức từng kênh](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/channelrack.htm) cho A03.02 và [Timebase](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/songsettings_settings.htm) cho A03.08. Bảng MIDI tùy chọn ở A03.01, .03, .08 đọc lệnh đánh của tệp xuất. Kiểm BPM mặc định, gốc thời gian, kênh và PPQ trước khi trừ các thời điểm. Ở tempo không đổi, 6 tick với 96 PPQ bằng 37,5 ms tại 100 BPM và 30 ms tại 125 BPM. Bài A03.10 so từng phiên qua ba bối cảnh. Tốc độ thứ hai được kiểm riêng theo phách, tránh buộc hai tempo khác nhau có cùng thời lượng WAV.

## Đường tiếng ở A04

Đối chiếu [Mixer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm), [vùng và tùy chọn xuất](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm) và [WaveShaper](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/plugins/Fruity%20WaveShaper.htm). A04.02 dùng xuất WAV thông thường để phân biệt tín hiệu trước và sau insert với bản đã qua Master. A04.04 và .06 có bảng phổ tham khảo để kiểm thay đổi phân bố năng lượng ở cùng mốc. Bảng này không đo pha tương đối giữa hai nguồn, không nhận diện plugin. Ghi riêng phép nghe tắt nhánh, bù mức và gộp mono.

## Đường kể và giọng hát ở A05

Đối chiếu [Kirby và Ladd, Tone-melody correspondence in Vietnamese popular song](https://www.isca-archive.org/tal_2016/kirby16_tal.pdf) cho việc nghe chuyển động giữa âm tiết trong A05.02. Học viên kiểm lời và chủ đích của chính lượt thu, không dùng một đường cao độ làm khuôn chấm phương ngữ. A05.01 ghi rõ phần tự luyện. A05.03 cần hai lượt diễn độc lập để tự kiểm bè đôi. Lead thay ở A05.10 cho phép làm sản phẩm nhưng chưa xác minh phát âm, cách thu hoặc làm việc với ca sĩ.

## A06 và đường nghe WAV

Ghi mốc rồi chọn WAV của mình. Mở **Đường nghe**, chọn **Nhớ điểm**, dùng **Nghe lại** để đổi chế độ ở cùng đoạn. Mid = (L + R) / 2. Side = (L − R) / 2 được đưa giống nhau ra cả hai tai để nghe phần chênh. Chọn **Gốc** để trở lại stereo với mức bù đang đặt. Nút **Trả gốc** đưa cả mức bù về 0 dB. Giảm mức nghe bản to hơn trước khi so. Các nút chỉ tác động lên trình phát cục bộ. Thay WAV hoặc mở lại trang sẽ bỏ cài đặt tạm. A06.06 cần WAV hai kênh khi nộp, cho phép nháp khi mới có mono. Nội dung hai kênh có thể giống hệt nhau. Cần nghe trước khi kết luận.

## A07 và vùng đo bản giao

Đối chiếu [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en), [Fruity Limiter](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Limiter.htm) và [Export Project Dialog](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/fformats_save_export.htm). Đo trên tệp gốc bằng bộ phân tích hiện có và pyloudnorm. Crest factor dùng đỉnh mẫu chia RMS cùng vùng. Đỉnh 4× dùng bộ lọc nội suy trong coach.acoustics, chưa xác nhận đạt chuẩn dBTP. Mốc thời gian thuộc đỉnh mẫu. Đo tối thiểu 0,5 giây và tối đa 11.520.000 mẫu cộng các kênh mỗi lượt. Tệp dài có thể chọn từng đoạn và ghi phạm vi, chưa xác nhận số tích hợp toàn bài. A07.08 có đường nhập CSV tám lượt từ phòng ABX, độc lập với nghe có nhãn trong sổ.

## Từ ý tưởng đến gói giao thử

- A08.10 dùng ba dự án khác nhau từ A05.10, A08.10 và A06.10. Với mỗi đề ghi **hai hướng** có lý do riêng, mã bản đầu và bản cuối. Khi mở sổ cũ, phần v1 vẫn giữ điều kiện cũ.
- R01.10 luyện đọc yêu cầu, giữ giới hạn thu và ước lượng thời gian theo chính máy đang làm. R02 cho chọn tự thực hiện, mô phỏng hoặc có người tham gia theo tự khai. Mỗi đề mới chọn lại. Không đưa danh tính, thỏa thuận hay tệp người khác vào bài tập khi chưa được phép.
- R03.05 mở phòng ABX trong thẻ khác. Lưu dự đoán trước, nghe đủ tám lượt rồi xuất CSV để đối chiếu ở sổ. R03.10 nộp A và B trước, ghi lại yêu cầu vừa nhận và thêm C vào cùng lượt. Nếu thay A hoặc B, cần nộp cặp mới để tiếp tục. Hai đề ôn dùng cặp trước và sau.
- R04.09, R04.10 và R05.09 có **Đối chiếu thư mục với bảng kê**. Mỗi dòng một đường từ bên trong thư mục, ví dụ `Mix/Bai01_v2.wav`. Chọn thư mục **bản sao** đang chuẩn bị giao, kiểm cả tệp thiếu lẫn tệp thừa. Chọn lại sau khi thay đổi tệp. Trình duyệt so tên và kiểm kích thước bằng 0 tại máy. Nút **Ghi kết quả đối chiếu** chỉ đưa số lượng vào nháp. Nhập đường tương đối vào ghi chú riêng nếu muốn giữ lại bằng chứng. Đối chiếu tên không thay cho mở kiểm nội dung, số kênh, nguồn hay plugin.
- R05.10 dành cho bộ ba tác phẩm riêng trở lên. Ghi dự án gốc, phiên bản, vai trò, tài liệu nguồn và giới hạn. Sau lần nộp đầu, thử yêu cầu đổi trên bản sao, nghe xuyên rồi mở từ vị trí khác. Không cần tải cả gói hoặc công bố EP.

## Phép thử tại FL Studio

Dùng bản cài hợp lệ sẵn có trên PC, ghi edition, phiên bản, thiết bị và mã dự án thử, tránh thông tin cá nhân. Chạy kiểm tra trên bản sao. Với từng ID, xem đầu vào, phần **Chuẩn bị và kỹ năng nền**, câu dự đoán, những dấu cần quan sát và cách khôi phục ở mỗi bước. Làm đề độc lập trên dự án khác, kiểm từng mốc và đối chiếu phần giới hạn. Đóng rồi mở lại bản sao bằng mã, đối chiếu đầu ra với lần trước. Khi sai, ghi đúng bước, nhánh tự cứu đã thử và kết quả. Đường thay thế thiếu mic, plugin, phím hay hệ phát phải ghi rõ phần chưa thử.

Lưu biên bản bên ngoài sổ cá nhân. Cột DAW trong progress.tsv chỉ ghi tham chiếu bằng chứng sau khi xác nhận trên đúng phiên bản học liệu. Tương tự cho thẩm định chuyên môn độc lập và phiếu học viên tự nguyện. Xem [phiếu thử người học](../TRIAL.md). Không dùng dữ liệu kiểm thử tự động làm bằng chứng của các nhóm này.
