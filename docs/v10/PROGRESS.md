# Tiến độ thực hiện trên PC

10.0.0 · Đã tái hiện thiếu ba bảng sổ và ba lỗi Edge trên mốc f6f37c6. Quét 1.312 tệp, 373 đường cần xét gồm 205 tệp QA, 350 ID hợp lệ. v10baseline qua web, kiểm tra diff. Xem docs/v10/BASELINE_AUDIT.md. Chưa duyệt nghe.

10.0.1 · fixBackup10 56/56 Python gồm hai DB, WAL, dữ liệu sai, lỗi công bố, bản cũ, lưu song song. fixWeb10 68 Vitest, lint, kiểu và build qua. fixUI10 13/13 Edge, qua đường bàn phím 350 bài, mở lại đúng bước, khôi phục, kiểm modal 8 kích thước. Tại 800×900 chữ đậm từ 0 lên 16 px, lề 56 về 0, nút Ở lại ở y=465,75. Đã xem ảnh. Chưa thử Windows sạch và chưa có kiểm chứng người học.

10.0.2 · Giai đoạn đầu của lõi âm thanh. Tách nhịp thiết bị khỏi cặp ABX, thêm PCM 24 bit, kiểm đỉnh bus Studio, bộ nhớ đệm và điều phối phát. engine10 trượt kiểu Float32Array, sửa bảo toàn kiểu bộ đệm. engine10b đạt 72 Vitest, lint, kiểu, build, diff. engine10bUI 12/13 trượt kỳ vọng byte WAV cũ. export10 kiểm lại đủ năm nhiệm vụ và cả hai định dạng 44,1/48 kHz × 24 bit đúng 9,6 giây, còn tiếng sau mốc 8, MIDI nhập lại được. Không đổi PCM để đo của học viên.

10.0.3 · Thay DSP 12 pad và thêm nghe thử 12 bộ, mức lực, ngắt đuôi Hat mở, lịch theo đồng hồ Web Audio. drum10 trượt hai phép kiểm dấu của mẫu cuối −0. Để mẫu cuối mặc định +0. drum10b đạt 75 Vitest gồm 12 × 12 pad tại hai tốc độ, drum10bUI 11/11 kể cả kiểm choke và loop. Đã xem ảnh và tách hộp chọn khỏi kiểu chữ tiêu đề, sẽ kiểm lại. pcTime ở lượt này 25,6 ms lần đầu, 4,2 ms trung vị năm lần tiếp gồm hai biến thể chưa đệm. Chưa đánh giá tai người.

10.0.4 · Lõi tiếng phím và bass. keys10 phát hiện đuôi kick vắt vào vị trí clap đáng lẽ im. Khôi phục cửa sổ 230 ms với mép cuối 6 ms cho bài nhịp, giữ đuôi Studio. keys10b qua 78 Vitest gồm kiểm cao độ, lực, DC, độ dài, kiểu, build và 4/4 Edge trên Studio, Piano Roll, luyện tập và chọn kit. Piano mặc định Grand Piano, bass Finger Bass. Đang làm phòng nghe để thử các tiếng khác.

10.0.5 · synth10 qua lint, kiểu, 81 Vitest, build và diff. DSP cho 14 màu mô phỏng, 7 nguồn âm, hai giọng unison, ADSR, lọc cộng hưởng và LFO. Kiểm hai kênh, độ dài, DC, biên độ và gộp mono. Chưa có tiếng thu nhạc cụ Đông Á được cấp quyền hoặc thẩm định âm sắc.

10.0.6 · Studio có WAV từng bè cùng trục và cùng hệ số giảm đỉnh với bản tổng. stems10 83 Vitest, lint, kiểu, build, diff và stems10UI 2 Edge qua. So cộng PCM trước lượng tử ở hai tốc độ, sai lệch nhỏ hơn 1e-6, giữ khoảng im trước clap. Còn rà tác phẩm, phong cách và bản dài ngoài Studio.

10.0.7 · Cặp so tiếng pad và phím 9.1/10, tham chiếu sine cho Synth, cân năng lượng RMS trên cùng vùng bằng giảm bản lớn hơn, tùy chọn mono. Vitest 85/85 gồm triệt tiêu khi hai kênh ngược dấu, 12 cặp so và giữ tín hiệu gốc. Chưa xác minh cảm nhận và toàn bộ chủ đề A/B.

10.0.8 · /studio/sound dùng hai nguồn chung mốc, A/B/X, tua, vòng chọn, mono, âm lượng, tốc độ đổi cao độ, phím tắt, tải B và phiếu nghe. lab10 qua web/diff, lab10UI 7/7 Edge. Ảnh listen phát hiện h2 quá lớn và SVG hẹp hơn thanh tua, chuyển sửa .9. Chưa chứng minh chất lượng nghe hay time stretch.

10.0.9 · design10 web/diff đạt. Giới hạn kiểu thanh bên, hệ biến design10, sửa dạng sóng và cỡ h2, đã xem ảnh. design10UI 9/10, chỉ 200% trượt vì kỳ vọng hai vùng hiện cùng lúc trong chiều cao 494 px. zoom10 4/4 trên 8 trang giữ nguyên kiểm tra 100–150%, riêng 200% kiểm cuộn tới từng vùng và không tràn ngang.

10.0.10 · Trang Hôm nay ưu tiên Z01.01, sổ gần nhất, đề ôn đến hạn hoặc bài tiếp. Sáu lựa chọn có thể bỏ qua. Tách số bài tự kiểm khỏi số kỹ năng đủ bước. home10 85 Vitest, lint/kiểu/build/diff, home10UI 11 Edge gồm mở 350 bài bằng phím, chọn hướng và đổi mục tiêu, lưu và mở lại ba sổ. Ảnh home cho thấy lúc đang tải lịch tuần cần thông báo riêng, sửa trong .11.

10.0.11 · Mặc định học từng phần, giữ sổ đầy đủ, bố cục tập trung / thu gọn / cạnh FL, toàn màn hình và cỡ chữ. stage10 qua web/diff, 11/13 Edge. Cập nhật kiểm thử tới đúng phần và phân biệt bước thực hành với tự kiểm. stage10b 4/4 Edge, đã xem ảnh thực hành và thử giữ nội dung khi đổi phần.

10.0.12 · 15 sơ đồ thao tác theo tài liệu Image-Line tại /studio/fl và 22 chủ đề A/B/X, gồm WAV giọng tự chọn giữ cục bộ. fl10 qua 108 Vitest gồm thay đổi tín hiệu và ngưỡng đỉnh, lint/kiểu/build/diff. fl10UI 4/4 Edge, kiểm 15 sơ đồ và dữ liệu thử WAV không phát sinh POST. Phần nhạc nền là tín hiệu luyện ngắn. Chưa xác minh trên FL Studio hay giọng thật.

10.0.13 · tools.audit10 đối chiếu ID, liên kết trước/sau, thiết bị thay thế, mốc nghe, thực hành, chẩn đoán, tiêu chí và hai đề ôn mỗi bài. LESSON_AUDIT.tsv giữ trạng thái thủ công riêng và thêm SHA-256 từng bài. 350 đạt điều kiện cấu trúc, 70 không yêu cầu WAV. curr10 403 Python đạt, một cảnh báo. Chưa xác nhận nghe hay nghiệp vụ FL cho từng bài.

10.0.14 · Đề xuất giải thích hạn ôn, gợi ý, tự kiểm mức 0 lặp ở nhiều đề và tệp im. Coach trong Studio đọc sổ theo yêu cầu, chia 6 phần và 3 độ sâu, phân biệt số đo đã lưu với đoạn Studio. coach10 web/diff đạt, coach10UI 3/3 Edge gồm sổ thật cục bộ chưa có WAV, đối chiếu 120 BPM và trở lại bước 2. Chưa nghiệm thu người học. Không gọi model.

10.0.15 · Tách StudyMedia, StudyCatalog, CalendarStudy, studyLabels. Tải riêng giáo trình, phòng nghe và sơ đồ. split10 108 Vitest, web/diff đạt. split10UI 7/8 gồm kiểm lỗi mở thiết bị mô phỏng và đóng ngữ cảnh. Phím mũi tên có thể đến trước khung hình tiếp theo, chuyển focus đồng bộ. split10b web và 3/3 lần lặp Edge đạt. Tải Hôm nay 252 ms, Luyện tập 285 ms, gọi start lần đầu 55,2 ms và trung vị năm lượt tiếp 2,8 ms, JS heap 8.598.436 byte trong một lần đo.

10.0.16 · CI nhanh cho feature/daw-learning-10-**, PR với nhóm Windows cũ, release/10.** hoặc workflow_dispatch comprehensive chạy đầy đủ Edge PC. tools.assets10 kiểm 83 bản ghi DSP và chặn tệp nhạc độc lập chưa duyệt. Kiểm cục bộ audit10, assets10 và diff qua. Máy thiếu PyYAML, đã phân tích YAML bằng js-yaml của frontend. Chưa chạy trên GitHub, không công bố bản phát hành.

10.0.17 · all10py đạt 3.640 Python, 2 cảnh báo. Trong khi chạy Edge trên bản đã dựng, bổ sung phối 5 bè 17 hướng (1/4/8/16/24 ô), xử lý 15 bài giọng từ WAV riêng, kiểm kê 115 cấu hình DSP. 17 ca dựng và 15 ca biến đổi PCM đạt. tools.listen10 đo 608 tín hiệu, không gắn cờ. Sửa danh sách tệp Windows, cài ZIP thử vào thư mục mới đạt 37/37 Python. Thiếu Tcl/Tk cho tiện ích cũ. pkgarr10 1/1 Edge từ ZIP, 24 ô V-Pop dựng 723 ms. Chờ lượt tổng sau khi ghép.

10.0.17 · all10UI 217/217 Edge trên bản trước khi ghép. v10merge 143/143 Vitest, lint, kiểu, build và diff đạt. v10mergeUI 20/21, hai tab gửi nội dung giống hệt được nhận là gửi lại hợp lệ. Đổi tab cũ về bước khác và xác nhận HTTP 409, đọc lại sau tải trang. Sửa bộ chọn trùng nhãn, tab10b qua 4/4. Gói Streamlit cũ có 66 lỗi thu thập pytest do phụ thuộc ngoài gói, đang tách kiểm gói và mã nguồn.

10.0.17 · py10final đạt 3.640 Python trong 662,14 giây, 2 cảnh báo. tools.bank10 đo 193 cấu hình, không gắn cờ. Đã sửa đóng gói Streamlit thiếu tài liệu tra cứu, Pydantic và conftest, giữ kiểm toàn mã nguồn riêng. Kiểm gói đạt 7/7. homeWaitRed tái hiện nháy Z01.01 và 0/350 khi chờ đọc sổ của Z01.02. Đã chặn hiển thị số chưa tải, thêm thử đọc lại. Lint và build riêng v10-updated đạt. Chờ kiểm Edge trên gói mới.

10.0.17 · legacy3 cài ngoại tuyến đạt 1.355 Python, 279 bỏ qua trong môi trường thiếu API, một cảnh báo. Gói React verified còn thiếu tệp hỗ trợ kiểm sao lưu. Tách study_fixtures và thêm test_song38, giữ kiểm hồi quy cũ. zip10UI xác nhận ca đọc chậm, lỗi và thử đọc lại. Bộ chọn Chọn lộ trình trùng đoạn hướng dẫn, đổi sang truy vấn nút. Thêm chỉ dẫn nghe theo 68 mục tiêu, Vitest 144/144, lint và build v10-demo đạt.

10.0.17 · Đối chiếu gói candidate-final với nguồn trùng 41 tệp API, 533 tệp coach và 34 tệp giao diện đã dựng. Cài mới đạt 72 Python, một cảnh báo. Edge auditions10 350/350 ở 960×1080. 68 liên kết trực tiếp, 212 trường hợp tự đối chiếu và 70 không cần WAV. 801 lần đo ghi hai bảng, lặp lại trùng byte. v10pcfinal 219/220 vì chọn hai nhãn ở ca hai tab trước khi sửa. Đang chạy rc10pc và rc10edge, sửa nhãn phòng sau xem ảnh.

10.0.17 · v10depth Edge qua 696/696, 350 mở sổ và 346 luồng nộp. Bốn luồng đặc thù trong independent và selfstudy. rc10py 3.641/3.641, hai cảnh báo. rc10web qua lint, kiểu, 144 Vitest, build và diff sau khi sửa tiêu đề Studio, hướng dẫn giọng và tách Channel Rack khỏi màn hình hai lượt thu.

10.0.18 · Bản thử PC lưu tại .local-grading/v10-win. 72 Python và 12 Edge trên gói cài cuối, khởi động API thật trên thư viện tạm và xác nhận 350 ID. rc10pc 225/225, rc10edge 32/32, rc10latest 34/34. Đối chiếu Playwright --list khớp 922 tên ca có lượt đạt qua nhiều bản dựng. Đã ghi 350 dòng kiểm giao diện, 20 ảnh, hiệu năng, bản kê và giới hạn trong docs/v10/TEST_RESULTS.md, CHECKS.json và ACCEPTANCE.md. Chưa đủ điều kiện phát hành. Chờ thẩm định từng bài, từng tiếng, giọng có quyền, FL Studio, học viên, phần cứng, Windows sạch và CI. 212 bài có lối nghe chung cần tiếp tục biên soạn ví dụ riêng khi phù hợp. Chưa commit, push hoặc merge.

10.0.18a · Đọc WAV cục bộ theo đoạn 0,25–12 giây. Vitest src/wavWindow10.test.ts đạt 5/5, gồm RIFF có khối lẻ, PCM 16/24/32, float mở rộng, tệp hỏng và phép đo khoảng im. Chưa xác nhận đường nghe qua Edge.

10.0.18b · Máy nghe theo đoạn WAV tại bước Nghe thử. deskEdge10 đạt web, Edge 4/5 do bộ chọn khớp hai danh sách. deskFix10 đạt 5/5 với hai worker và hai WAV FL Studio, gồm đổi C, khóa khi trùng sau cân RMS, đặt lại khi gộp mono, thử tệp lỗi và kiểm yêu cầu mạng. Chưa kiểm bằng tai hoặc mọi thiết bị.

10.0.18c · 78 cặp bài tập rời 120 BPM. Vitest contrasts10.test.ts đạt 81/81 sau khi kiểm trị tuyệt đối mẫu cuối để chấp nhận cả −0. Kiểm 156 tín hiệu, độ khác sau cân mức, trần đỉnh mẫu, DC, lưới MIDI 4/4 và 5/8, không đè phím cùng kênh. Chưa chứng minh cảm nhận hoặc nhập vào FL thực tế.

10.0.18d · Đọc độc lập tệp tải qua tools.contrasts10. 156 WAV và 156 MIDI hợp lệ, hai lượt khớp. Đã bổ sung kiểm CI, gói Windows chấp nhận đúng chunk arrange10, 7/7 kiểm thử đóng gói. rollEdge10 trượt 2/22 vì đếm cả tệp ẩn và khớp nhãn bố cục. Đã sửa bộ chọn và bỏ thanh lưu nổi ở bước Nghe thử sau khi xem ảnh. pcEar10 đã qua nhóm ear10 trong lúc đang duyệt 350 mã.

10.0.18e · pcEar10 đạt 31/31 Edge, gồm kiểm đủ 350 mã. pcmApi10 đạt 403/403 Python, cảnh báo AnyIO. Đã ghi đúng 78 bài có ví dụ, 134 bài cần bản riêng, 68 liên kết và 70 bài không có bước nghe. finalEar10 sau bổ sung lựa chọn Chưa chắc và làm rõ hướng dẫn đạt 230/230 Vitest, lint, kiểu, build, diff và 14/14 Edge. ZIP nội bộ v10-listening chứa 350 JSON, 609 tệp API, coach và frontend/dist trùng từng byte.

10.0.18f · Cài offline v10-listening mới đạt 72/72 Python, một cảnh báo AnyIO. Bản cài trả đúng 350 bài và bốn đường dẫn khi chạy api.preview.run trên loopback tạm. deskLong10 đạt 7/7 Edge, đã thử WAV stereo 24 giây ngoài bài nộp, triệt pha khi mono và giải phóng phiên phát lặp lại. Đang kiểm riêng 212 bài với hai WAV xuất sẵn từ FL.

10.0.18g · winEar10 đạt 17/17 Edge trên bản cài. 212/212 máy nghe đã phát cặp WAV riêng và kiểm 78 cặp ví dụ qua Web Audio. Thêm đo thời điểm pad xuất hiện, chạy 3 lượt từng gói và ghi rõ chênh thời gian chờ Playwright trong PERFORMANCE.md. Đối chiếu PC_COVERAGE.tsv đủ 932 tên qua nhiều bản dựng, 23 ảnh, 350 mã. Bản nội bộ tại .local-grading/v10-listening. Chưa ký duyệt phát hành, còn kiểm người nghe và người học, giọng có quyền, FL Studio thực tế, thiết bị, Windows sạch và CI. Chưa commit hay đẩy GitHub.
