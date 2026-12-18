# Delivery plan

[Đối chiếu Phase 0–8 và kết quả 18/12/2026](BIG_UPGRADE_STATUS.md). Các số liệu ban đầu bên dưới là mốc lịch sử.

## Roadmap nâng cấp gia sư DAW-Learning · 16/12/2026

**Đích của bản 1.0** là để người mới hoàn thành một vòng học trên bản nhạc của mình. Người học chọn mục tiêu, nộp A, nghe đúng đoạn, hiểu bằng chứng và giới hạn, thử một thay đổi trong FL Studio, so với B ở mức nghe tương đương, lưu quyết định và nhận bài luyện tiếp theo. Người học có thể chọn giữ A và giải thích vì sao.

**Điểm xuất phát.** Ba rubric local đã chạy qua UI gồm arrangement Pop theo marker, pocket R&B theo stem và grid, low end Trap theo hai stem cùng mốc. Đã có 22 nguồn, 7 ca tổng hợp thuộc 4 bài gốc, 77 test và nghiệm thu Edge. Số ca bài thật có người duyệt hiện bằng 0. Đọc [biên bản nghiệm thu](GRADING.md) trước khi thay đổi baseline.

### Lịch và trách nhiệm

Ước lượng để lập kế hoạch là **8–12 tuần cho bản 1.0 tập trung vào ba rubric hiện có**, với một người làm kỹ thuật, có bài được phép sử dụng và producer dành thời gian duyệt hằng tuần. Đây là khoảng dự kiến. Thời gian chờ audio, người nghe hoặc phê duyệt quyền dùng có thể dời mốc phát hành. Mở rộng rubric và thử model là các quyết định sau pilot.

| Mốc | Việc triển khai | Điều kiện nghiệm thu |
|---|---|---|
| M0 · Tuần 1 | Chụp baseline trên checkout sạch. Ghi phiên bản analyzer, corpus, rubric và cấu hình chạy. Chọn bốn nhóm ưu tiên, lập danh sách ca cần xin quyền và người duyệt. | Tái tạo được 7 ca, chạy baseline và đối chiếu JSONL. Mỗi ô thiếu dữ liệu có người phụ trách và trạng thái. |
| M1 · Tuần 1–3 | Làm màn hình duyệt local. Người duyệt nghe và đánh dấu đoạn độc lập trước khi mở gợi ý máy, sau đó ghi bằng chứng, lựa chọn khác hợp lý và lý do đồng ý hoặc bác bỏ. | Hai người có thể duyệt độc lập cùng một ca. Lưu được đồng thuận, bất đồng và lịch sử sửa. Xuất rồi nhập lại bảo toàn nhãn, quyền, ID và mốc nghe. |
| M2 · Tuần 2–4 | Cải thiện luồng A/B. Cho đặt marker trên waveform hoặc nhập giây bằng bàn phím, nhảy tới bằng chứng, loop đúng vùng và hiển thị trạng thái cân mức. Lưu lựa chọn A, B hoặc chưa nghe rõ cùng lý do. | Ca có marker chạy được trên desktop và cửa sổ 390 px. Đổi take hoặc grid làm mới kết quả. B lệch mốc yêu cầu căn lại trước khi so theo thời gian. Thử với người mới bằng một project FL Studio thực tế. |
| M3 · Tuần 3–6 | Thu bài Pop/V-Pop có vocal, pop ballad, contemporary hoặc Pop R&B và melodic trap. Chạy ba rubric hiện có, đối chiếu với nhãn người nghe và phân tích từng lần máy bắt lỗi oan. | Có báo cáo riêng cho từng rubric và loại đầu vào. Người đọc lần được từ nhận xét về đoạn audio được phép nghe, mục tài liệu, bằng chứng và thao tác kiểm chứng B. |
| M4 · Tuần 5–7 | Cải thiện RAG bằng câu hỏi tiếng Việt do người học thực sự dùng. Ghi câu hỏi không dấu, tiếng lóng, câu pha thuật ngữ Anh và câu thiếu dữ kiện. Producer đánh dấu mục nguồn phù hợp và các câu nên từ chối. | So FTS5 hiện tại với bản cải tiến trên cùng bộ câu hỏi giữ riêng. Báo số câu tìm đúng mục trong top 3, số trích dẫn sai ngữ cảnh và số câu từ chối đúng. Chỉ thử embedding local khi log chỉ ra nhóm câu bị bỏ sót. |
| M5 · Tuần 7–9 | Nối kết quả A/B với lịch sử dự án và bài luyện tiếp theo. Dùng các take đã lưu và phản tư để chọn tiêu chí cần luyện lại. Kiểm tra mở lại, đổi phiên bản schema, backup, khôi phục và xóa dữ liệu. | Mở phiên mới vẫn biết đã thử thay đổi nào, chọn bản nào và vì sao. Kiểm thử việc mất đường dẫn WAV, lưu lặp, hủy giữa chừng và nâng cấp từ DB hiện có. Việc xác nhận thành thạo tiếp tục cần nhiều lần thể hiện. |
| M6 · Tuần 9–12 | Pilot trên máy Windows với người mới và producer. Cho người mới tự hoàn thành vòng học, ghi nơi bị kẹt, sửa lỗi, chạy lại test và diễn tập phát hành. | Có báo cáo pilot, ví dụ lỗi còn lại và quyết định phát hành cho từng rubric. Chạy offline, test trình duyệt, kiểm tra khôi phục backup. Khi có quyền push đúng đích, đối chiếu commit local và remote. |

Phần kỹ thuật thuộc người triển khai. Chủ audio xác nhận quyền nghe, lưu, dùng để đánh giá, huấn luyện và phân phối theo từng mục đích. Producer chịu trách nhiệm nhãn nghệ thuật. Người học thử giao diện và quyết định A/B. Trong khi chờ bài thật, có thể làm công cụ duyệt, waveform, bộ ca thiếu dữ kiện và kiểm thử migration bằng fixture.

### Kế hoạch dữ liệu và đánh giá

- **Quy mô pilot đề xuất** là 12 bài gốc cho vòng khám phá đầu tiên, hướng tới 3 bài mỗi nhóm ưu tiên. Một bài có thể mang nhiều nhãn nhưng chỉ đếm một lần theo ID gốc. Chọn ít nhất một ca mỗi nhóm để hai người duyệt độc lập. Mở rộng theo lỗi và khoảng trống thực tế. Quy mô này phục vụ tìm lỗi ban đầu, chưa đủ để tuyên bố độ chính xác chung.
- **Mỗi rubric** cần ca đã ổn, ca có vấn đề định vị được, ca có nhiều lựa chọn âm nhạc hợp lý và ca thiếu đầu vào. Giữ audio, stem, MIDI, A/B và remix cùng bài trong cùng split. Đặt riêng các bài test trước khi chỉnh luật hoặc truy hồi. Ghi manifest phiên bản để so hai lần chạy.
- **Đánh giá năm tiêu chí riêng.** Với vị trí, ghi chênh lệch thời gian hoặc phần giao giữa vùng máy và vùng người nghe đánh dấu. Với bằng chứng, nguồn và thao tác, ghi số nhận xét được người duyệt xác nhận trên tổng số đã duyệt. Với bắt lỗi oan, đếm trên số ca người nghe xác định đã đạt mục tiêu. Báo thêm số lần từ chối khi thiếu dữ liệu, cỡ mẫu và các ca bất đồng.
- **Quyết định phát hành.** Mọi ca hồi quy bắt buộc phải qua. Mọi trích dẫn phải phân giải được tới mục đã kiểm tra. Chặn phát hành rubric nếu tái hiện được việc bịa mốc nghe, kết luận sai vai trò stem hoặc xuất dữ liệu sai quyền. Chốt ngưỡng chất lượng âm nhạc cùng người duyệt sau vòng khám phá và trước khi mở tập test. Nếu một rubric thiếu bài thật, giữ trạng thái thử nghiệm cho riêng rubric đó.

### Thứ tự mở rộng sau pilot

| Ưu tiên | Kỹ năng và đầu vào | Giới hạn cần hiển thị và bài kiểm tra |
|---|---|---|
| 1 · Pop/V-Pop và ballad | Hook, lead và backing vocal với marker và stem vocal đã căn. Dùng WAV stereo để nghe chuyển đoạn. | Người nghe xác nhận hook có nổi theo ý đồ. So A/B khi mute hoặc thay mức đúng một lớp đệm. Bổ sung ca chorus tối giản vốn đã đạt mục tiêu. |
| 2 · R&B | Pocket nhiều bè, bass–drums và voicing khi có grid, MIDI hoặc stem phù hợp. | Xác minh origin, tempo và ý đồ subdivision. So cách đặt một nốt hoặc một voicing. Cho phép các reviewer chọn khác nhau. |
| 3 · Trap | Độ dài và tuning 808, pattern hi-hat và tương tác kick/808. Dùng stem, nốt tham chiếu và MIDI khi cần. | Tách attack trượt cao độ khỏi phần ngân đủ ổn định. Thử ca 808 dài có chủ ý và ca chỉ có stereo. Kiểm chứng bằng nghe cùng kick trong toàn mix. |
| 4 · Các nhánh thể loại | Synth-pop, dance-pop, alternative R&B, neo-soul, Trap Soul và các nhánh còn thiếu theo ma trận độ phủ. Ngôn ngữ, thị trường và kỹ năng được lưu riêng. | Chỉ mở rubric khi có nguồn đúng ngữ cảnh, ví dụ nhiều tác giả, ca đối chứng và phép kiểm tra lặp lại được. |

### Model và chi phí

Giữ bộ luật và số đo làm baseline. Khi có model Ollama đã cài, đo độ trễ trên máy người học, độ đúng trích dẫn, hành vi khi model tắt và khả năng từ chối. So bản dùng model với baseline trên cùng mục tiêu và bài nhạc. Chỉ lập thử nghiệm fine-tune khi xác định được lỗi lặp lại, có quyền huấn luyện, đủ nhãn duyệt và một tập bài mới để so với RAG. Chi phí thuê reviewer, mua quyền audio hoặc dùng compute trả phí cần được chủ dự án duyệt trước.

### Backlog cho phiên triển khai đầu tiên

1. Gắn phiên bản cho baseline, chạy test và lập ma trận thể loại × kỹ năng × đầu vào × trạng thái duyệt.
2. Chọn một ca Pop có marker, một ca R&B có grid và một ca Trap có stem để thiết kế phiếu duyệt. Dùng fixture hiện có trong lúc xin quyền bài thật.
3. Thiết kế bản ghi review tách khỏi kết quả máy. Thêm kiểm thử hai người bất đồng, thu hồi quyền và xuất dữ liệu trước khi nối UI.
4. Nối màn hình duyệt với trình phát local và xuất một ca round-trip. Ghi số ca, kết quả test, quyết định và việc tiếp theo vào TASKS.md.

## Các mốc kỹ thuật đã triển khai

1. Local WAV analyzer and deterministic feedback with synthetic tests.
2. Delivered: persist named project versions, compare metrics and delete individual versions in SQLite.
3. Delivered: starter skill graph and prerequisite navigation.
4. Delivered: course resources, practice checklist and SQLite progress. Tested with two synthetic takes and a fresh application session.
5. Delivered: reference comparison with original or level-matched previews, overlaid spectra and band differences.
6. Delivered: paired waveform and spectrogram views for reference comparison.
7. Delivered: local stem level comparison and shared-band listening checks.
8. Delivered: time-local stem comparison with ranked listening intervals.
9. Delivered: evidence-based coaching cards and opt-in local Ollama question selection. Live inference still needs a machine with a local model.
10. Delivered: recheck the baseline tutor exercise against a revision and persist listening notes per ordered version pair.
11. Delivered: prioritize unlocked study tasks from the latest saved take per project and the learner's checklist.
12. Delivered: daily time budgets, weekly goal notes and suggested production practice blocks.
13. Delivered: portfolio profiles, version measurements, listening reviews and JSON export.
14. Delivered: dashboard with today's budget, practice priorities and products marked for revision.
15. Delivered: weekly comparison of planned production time, self-reported practice and saved takes in Vietnam local time.
16. Delivered: twelve skills from foundations to a Pop demo and human rubric reviews across saved takes.
17. Delivered: extended seven-domain curriculum, syllabus mapping with deadlines, human-confirmed mastery, assignment overview and historical practice patterns.
18. Delivered: advanced local audio lab, FLAC, monophonic melody assessment, time-domain stereo and dynamics, Mel analysis, synchronized A/B loops and stem activity estimates.
19. Delivered: grounded local question routing and privacy settings including backup and deletion. See TESTING.md for acceptance evidence and outstanding user-side checks.
