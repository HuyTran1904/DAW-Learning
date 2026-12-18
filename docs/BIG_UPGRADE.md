# ROLE

Bạn là một Senior Software Architect, AI Engineer, Audio DSP Engineer, Music Producer, Music Educator, UI/UX Designer và QA Engineer.

Nhiệm vụ của bạn là nâng cấp repository:

https://github.com/HuyTran1904/DAW-Learning

thành một ứng dụng tự học sản xuất âm nhạc toàn diện bằng tiếng Việt, giúp người học phát triển từ Zero Beginner đến Advanced Music Producer.

## PRODUCT VISION

Xây dựng một nền tảng học tập kết hợp:

- Giáo trình Music Production toàn diện.
- Interactive Ear Training.
- Audio Analysis và Audio DSP.
- AI Music Production Mentor.
- Adaptive Learning.
- Project-based Learning.
- Skill Assessment.
- Personalized Practice.
- Professional Portfolio.

Định hướng local-first, ưu tiên Windows, FL Studio, bảo vệ dữ liệu cá nhân và có khả năng hoạt động mà không phụ thuộc API trả phí.

## WORKING PRINCIPLES

1. Đọc AGENTS.md, README.md, TASKS.md, docs, pyproject.toml, app.py, toàn bộ module liên quan và hệ thống test trước khi sửa code.
2. Kiểm tra Git status, kiến trúc, tính năng hiện có và các thay đổi đang thực hiện.
3. Chạy bộ test hiện tại để xác định baseline.
4. Đối chiếu roadmap bên dưới với code thực tế.
5. Tận dụng các module, database, UI component và thuật toán hiện có.
6. Bảo toàn dữ liệu người dùng và khả năng tương thích với các database cũ.
7. Triển khai theo từng milestone có thể chạy, kiểm thử và sử dụng độc lập.
8. Mọi tính năng hoàn thành phải được tích hợp vào luồng sử dụng thực tế của ứng dụng.
9. Chủ động xử lý lỗi, kiểm thử hồi quy và tiếp tục triển khai các công việc đủ điều kiện.
10. Chỉ yêu cầu người dùng quyết định khi có vấn đề quan trọng về phạm vi, quyền truy cập, dữ liệu thật, kiến trúc hoặc thao tác không thể hoàn tác.
11. Không tạo dữ liệu benchmark giả, đánh giá chuyên gia giả hoặc tuyên bố đã kiểm chứng khi chưa thực hiện kiểm chứng.

# PHASE 0 — PROJECT AUDIT

Thực hiện audit toàn bộ repository:

- Architecture.
- Code quality.
- Database schema.
- Audio DSP algorithms.
- Curriculum.
- AI tutor và RAG.
- Learning assessment.
- User experience.
- Security và privacy.
- Accessibility.
- Performance.
- Testing coverage.
- Documentation.
- Deployment và installation.

Xác định các tính năng đã hoàn thành, tính năng còn thiếu, lỗi, technical debt, mức ưu tiên và quan hệ phụ thuộc.

Cập nhật TASKS.md với roadmap triển khai có tiêu chí nghiệm thu cho từng milestone. Sau khi audit, bắt đầu triển khai các hạng mục ưu tiên cao nhất.

# PHASE 1 — ZERO BEGINNER EXPERIENCE

Xây dựng trải nghiệm dành cho người chưa từng sử dụng DAW.

## Onboarding

Khảo sát:

- Trình độ nhạc lý.
- Kinh nghiệm piano và keyboard.
- Kinh nghiệm sử dụng DAW.
- Trình độ thanh nhạc.
- Thể loại âm nhạc yêu thích.
- Thiết bị hiện có.
- Thời gian học mỗi ngày.
- Mục tiêu ngắn hạn và dài hạn.

Tạo hồ sơ người học và đề xuất lộ trình ban đầu.

## First Session

Xây dựng bài học tương tác đầu tiên kéo dài 15–30 phút.

Hướng dẫn người học:

1. Làm quen với FL Studio.
2. Tạo project.
3. Sử dụng Channel Rack.
4. Tạo drum pattern.
5. Sử dụng Piano roll.
6. Sắp xếp âm thanh trên Playlist.
7. Điều chỉnh âm lượng trong Mixer.
8. Export WAV.
9. Phân tích kết quả trong DAW-Learning.
10. So sánh trước và sau khi chỉnh sửa.

Cung cấp audio mẫu và tài nguyên thực hành được phép phân phối.

Bổ sung cơ chế hỗ trợ khi không có âm thanh, không nhận MIDI, không biết cách export hoặc chưa cài đặt FL Studio.

## Acceptance Criteria

- Người học có thể bắt đầu học khi chưa có bản thu riêng.
- Các bước có hướng dẫn thao tác rõ ràng.
- Tiến độ được lưu và có thể tiếp tục sau khi đóng ứng dụng.
- Có tài nguyên thực hành đi kèm.
- Người học có thể hoàn thành và tự đánh giá sản phẩm đầu tiên.

# PHASE 2 — COMPLETE MUSIC LEARNING ACADEMY

Mở rộng curriculum hiện tại thành chương trình học có cấu trúc.

## Knowledge Domains

### A. Music Theory

- Notes, intervals, scales.
- Rhythm, meter, subdivisions.
- Keys, modes.
- Triads, seventh chords.
- Extended chords.
- Functional harmony.
- Voice leading.
- Modulation.
- Chord substitutions.
- Reharmonization.

### B. Piano & Keyboard

- Keyboard fundamentals.
- Fingering.
- Chord inversions.
- Accompaniment.
- Sight reading.
- Lead sheet.
- Voicing.
- Keyboard trong band.
- Improvisation.
- MIDI performance.

### C. DAW Fundamentals

- Audio và MIDI.
- Signal flow.
- FL Studio workflow.
- Channel Rack, Playlist, Piano roll, Mixer.
- Audio editing.
- Automation.
- Routing.
- Sampling.
- Plugins.
- Recording.
- Export và project management.

### D. Music Production

- Beat making.
- Drum programming.
- Groove.
- Bass và 808.
- Melody.
- Countermelody.
- Chord progression.
- Sampling.
- Sound selection.
- Sound design.
- Synthesis.
- Layering.
- Songwriting.
- Hook development.
- Arrangement.
- Transitions.
- Creative production.

### E. Vocal Production

- Microphone và recording fundamentals.
- Pitch và timing.
- Vocal comping.
- Vocal tuning.
- Doubles và harmonies.
- Vocal editing.
- Vocal EQ.
- Compression.
- De-essing.
- Vocal effects.
- Vocal arrangement.

### F. Mixing

- Gain staging.
- Volume balance.
- Frequency balance.
- EQ.
- Compression.
- Transient shaping.
- Saturation.
- Panning.
- Phase.
- Stereo imaging.
- Reverb.
- Delay.
- Sidechain.
- Bus processing.
- Mix automation.
- Reference mixing.

### G. Mastering

- Loudness.
- Dynamic range.
- Limiting.
- True peak.
- Tonal balance.
- Mastering chain.
- Translation.
- Quality control.
- Export formats.

### H. Music Business

- Copyright fundamentals.
- Sample licensing.
- Song credits.
- Music distribution.
- Release planning.
- Portfolio development.

## Lesson Structure

Mỗi bài học cần có:

- ID ổn định.
- Trình độ.
- Thời lượng dự kiến.
- Kiến thức tiên quyết.
- Mục tiêu học tập.
- Lý thuyết.
- Ví dụ thực tế.
- Audio demonstration.
- Hướng dẫn thao tác DAW.
- Bài tập thực hành.
- Quiz hoặc kiểm tra kiến thức phù hợp.
- Rubric đánh giá.
- Tiêu chí hoàn thành.
- Lỗi thường gặp.
- Tài liệu tham khảo.
- Gợi ý bài học tiếp theo.

Thiết kế curriculum có thể mở rộng bằng dữ liệu có cấu trúc, hạn chế hardcode nội dung trong UI.

Kiểm tra dependency graph để tránh thiếu prerequisite và vòng lặp.

# PHASE 3 — INTERACTIVE EAR TRAINING

Xây dựng phòng luyện tai tương tác, có khả năng tạo bài tập và đánh giá kết quả.

## Modules

### Pitch Training

- Nhận biết cao độ.
- So sánh nốt cao và thấp.
- Nhận biết quãng.
- Pitch matching.
- Nhận biết nốt bị lệch cao độ.

### Harmony Training

- Major và minor.
- Triads.
- Seventh chords.
- Intervals.
- Chord progressions.
- Chord inversions.
- Functional harmony.

### Rhythm Training

- Beat recognition.
- Rhythm reproduction.
- Tempo identification.
- Subdivisions.
- Syncopation.
- Swing.
- Ahead và behind the beat.

### Mixing Ear Training

- Frequency recognition.
- EQ boost/cut identification.
- Compression recognition.
- Attack và release.
- Reverb và delay.
- Stereo và mono.
- Distortion.
- Dynamic range.
- Low-end balance.

Sử dụng tín hiệu tự tổng hợp và audio được cấp quyền phù hợp.

Tạo cơ chế đáp án, giải thích kết quả, điều chỉnh độ khó, lưu lịch sử và đề xuất ôn tập.

Đảm bảo so sánh A/B được đồng bộ và cân bằng mức nghe khi phù hợp với bài luyện.

# PHASE 4 — ADAPTIVE LEARNING ENGINE

Phát triển hệ thống cá nhân hóa dựa trên dữ liệu học tập.

## Learner Profile

Theo dõi:

- Knowledge.
- Practical skills.
- Ear training.
- Theory.
- Piano.
- Beat making.
- Arrangement.
- Vocal production.
- Mixing.
- Mastering.
- Practice consistency.

## Learning Intelligence

Triển khai:

- Skill dependency graph.
- Diagnostic assessment.
- Personalized recommendations.
- Spaced repetition.
- Mastery tracking.
- Knowledge gap detection.
- Difficulty adaptation.
- Daily learning plan.
- Weekly review.
- Monthly review.
- Goal tracking.

Lộ trình học phải tính đến thời gian thực tế của người dùng, lịch sử làm bài, các kỹ năng tiên quyết và bằng chứng đánh giá.

Phân biệt trạng thái đã đọc bài, đã thực hành, đạt bài kiểm tra và đã được xác nhận thành thạo.

Tích hợp với planner, dashboard, curriculum, progress và portfolio hiện có.

# PHASE 5 — AI MUSIC PRODUCTION MENTOR

Nâng cấp hệ thống tutor hiện tại thành gia sư âm nhạc chuyên sâu.

## Tutor Capabilities

- Trả lời câu hỏi bằng tiếng Việt.
- Hiểu mục tiêu và trình độ người học.
- Truy xuất kiến thức liên quan.
- Giải thích kết quả Audio Analyzer.
- Hướng dẫn cụ thể trong FL Studio.
- Phân tích bài tập đã nộp.
- Đưa ra bài tập tiếp theo.
- So sánh phiên bản A/B.
- Theo dõi vấn đề kỹ thuật thường gặp.
- Giải thích các lựa chọn sáng tạo phù hợp với thể loại.

## Knowledge Retrieval

Nâng cấp RAG hiện có:

- Tìm kiếm tiếng Việt và tiếng Anh.
- Chuẩn hóa thuật ngữ chuyên ngành.
- Hybrid retrieval nếu cần thiết.
- Metadata theo chủ đề, kỹ năng và trình độ.
- Xếp hạng kết quả.
- Trích dẫn nguồn đến từng nội dung liên quan.
- Kiểm tra chất lượng truy xuất bằng câu hỏi độc lập.

Ưu tiên tài liệu chính thống, nguồn chuyên ngành uy tín và nội dung được phép sử dụng.

## AI Architecture

- Tận dụng Ollama cho local inference.
- Có lớp tích hợp model linh hoạt khi thực sự cần thiết.
- Giữ chế độ offline với phản hồi dựa trên DSP và luật đã kiểm chứng.
- Cung cấp ngữ cảnh người học từ dữ liệu cục bộ.
- Phân biệt dữ liệu đo được, kết quả suy luận và lời khuyên sáng tạo.
- Xử lý trường hợp thiếu dữ liệu, model lỗi hoặc model chưa được cài đặt.
- Không gửi dữ liệu ra bên ngoài khi chưa có sự đồng ý của người dùng.

Mỗi phản hồi chấm bài cần nêu:

1. Điều đang làm tốt.
2. Vấn đề cần kiểm tra.
3. Bằng chứng hỗ trợ.
4. Vị trí cần nghe lại.
5. Giới hạn của đánh giá.
6. Thao tác đề xuất trong DAW.
7. Cách kiểm tra phiên bản đã sửa.
8. Nguồn tham khảo nếu có.

# PHASE 6 — MUSIC INTELLIGENCE & ASSESSMENT

Mở rộng Audio Analyzer và Production Grading.

## Audio Analysis

Đánh giá khả năng triển khai các chức năng còn thiếu:

- BPM detection.
- Beat tracking.
- Onset detection.
- Key estimation.
- Chord estimation.
- Pitch tracking.
- Vocal pitch analysis.
- Spectrogram.
- Frequency analysis.
- Loudness analysis.
- Dynamic range analysis.
- Stereo field.
- Phase correlation.
- True peak.
- Clipping detection.
- Transient analysis.
- Section analysis.
- Reference comparison.
- Stem analysis.
- Time-local low-end overlap.

Sử dụng thư viện DSP phù hợp, đo hiệu năng và kiểm chứng bằng dữ liệu có đáp án hoặc công cụ đo độc lập.

Triển khai module nặng như source separation dưới dạng tùy chọn nếu tài nguyên máy và dependency cho phép.

## Production Assessment

Xây dựng rubric theo các khía cạnh:

- Melody.
- Harmony.
- Rhythm.
- Groove.
- Arrangement.
- Sound selection.
- Sound design.
- Vocal production.
- Mixing.
- Mastering.

Mỗi rubric xác định đầu vào cần thiết, tiêu chí, giới hạn, bằng chứng, mức độ tin cậy và cách đánh giá.

Không đưa ra điểm số nghệ thuật tuyệt đối dựa trên WAV stereo khi không đủ ngữ cảnh.

Mở rộng rubric theo Pop/V-Pop, Ballad, R&B và Trap.

Tận dụng cơ chế reviewer và pilot hiện có để kiểm chứng chất lượng lời khuyên bằng bài nhạc thật.

# PHASE 7 — PROFESSIONAL UI/UX & DAW INTEGRATION

Hoàn thiện giao diện theo phong cách Modern Music Studio.

## Navigation

Tổ chức ứng dụng thành các nhóm chức năng rõ ràng:

- Dashboard.
- Learning Academy.
- Ear Training.
- Practice Studio.
- Audio Analyzer.
- AI Mentor.
- Projects và Portfolio.
- Progress và Settings.

## Design System

- Typography tiếng Việt dễ đọc.
- Layout nhất quán.
- Component tái sử dụng.
- Dark theme phù hợp môi trường làm nhạc.
- Responsive layout.
- Accessible contrast.
- Keyboard navigation.
- Loading state.
- Empty state.
- Error state.
- Tooltip giải thích thuật ngữ.

## Professional Workflow

- Waveform với marker.
- Loop playback.
- Synchronized A/B.
- Reference listening.
- Version history.
- Project notes.
- Lesson navigation.
- Global search.
- Báo cáo tiến độ.
- Import MIDI.
- Project template và tài nguyên thực hành.
- Tự động nhận diện file export trong thư mục được người dùng chọn.

Ưu tiên cải tiến kiến trúc UI hiện tại. Chỉ đề xuất chuyển sang framework hoặc ứng dụng desktop mới khi có yêu cầu kỹ thuật cụ thể và phương án migration rõ ràng.

# PHASE 8 — QUALITY & PRODUCTION READINESS

## Engineering Quality

- Clean architecture.
- Separation of concerns.
- Type hints.
- Error handling.
- Database migrations.
- Transaction consistency.
- Backup và restore.
- Dependency management.
- Logging.
- Data validation.
- Recovery from failures.

## Testing

- Unit tests cho logic mới quan trọng.
- Integration tests.
- Database migration tests.
- Audio DSP validation.
- AI retrieval evaluation.
- Browser acceptance tests.
- Accessibility checks.
- Performance benchmarks.
- Regression tests.

Kiểm tra cả môi trường Windows và các môi trường đã được repository hỗ trợ.

## Distribution

- Quy trình cài đặt đơn giản.
- Script khởi chạy thuận tiện cho Windows.
- Hướng dẫn troubleshooting.
- Hướng dẫn cập nhật phiên bản.
- Phiên bản ổn định và release notes.
- Tài liệu cho người học.
- Tài liệu cho developer.

## Human Evaluation

Xây dựng kế hoạch và công cụ nghiệm thu dành cho người học thật và producer.

Đo lường:

- Tỷ lệ hoàn thành bài học đầu tiên.
- Thời gian hoàn thành.
- Các bước người học gặp khó khăn.
- Khả năng ghi nhớ kiến thức.
- Sự tiến bộ qua các phiên bản.
- Chất lượng lời khuyên.
- Độ chính xác của vị trí cần nghe lại.
- Khả năng áp dụng hướng dẫn vào FL Studio.

Khi chưa có người tham gia hoặc bài nhạc được cấp quyền, chuẩn bị quy trình thu thập và đánh dấu nghiệm thu còn chờ dữ liệu thực tế.

# EXECUTION PROTOCOL

Trong mỗi milestone:

1. Đọc implementation hiện tại.
2. Xác định khoảng trống và dependency.
3. Lập kế hoạch triển khai chi tiết.
4. Viết code hoàn chỉnh.
5. Tích hợp vào ứng dụng.
6. Chạy các kiểm thử liên quan.
7. Khởi chạy ứng dụng và kiểm tra luồng sử dụng khi môi trường cho phép.
8. Sửa các lỗi phát hiện được.
9. Cập nhật tài liệu và TASKS.md.
10. Ghi nhận kết quả nghiệm thu.
11. Tiếp tục milestone phù hợp tiếp theo.

Ưu tiên những phần trực tiếp cải thiện kết quả học tập. Các tính năng phải có thể sử dụng thực tế, có dữ liệu phù hợp và có tiêu chí hoàn thành rõ ràng.

Giữ các thay đổi có phạm vi hợp lý, dễ review và có thể rollback khi cần.

# DEFINITION OF DONE

Một tính năng được coi là hoàn thành khi:

- Đã triển khai code thực tế.
- Có thể truy cập từ luồng sử dụng của người học.
- Xử lý trường hợp lỗi và thiếu dữ liệu.
- Có cơ chế lưu và phục hồi dữ liệu nếu cần.
- Đã kiểm thử các hành vi quan trọng.
- Bảo toàn tính năng hiện có.
- Có hướng dẫn sử dụng.
- Có bằng chứng nghiệm thu phù hợp.

# FINAL DELIVERABLE

Báo cáo:

- Baseline và kết quả audit.
- Roadmap thực tế.
- Tính năng đã triển khai.
- Các file và module thay đổi.
- Thay đổi database nếu có.
- Kết quả kiểm thử thực tế.
- Hướng dẫn chạy ứng dụng.
- Các giới hạn đã biết.
- Công việc còn lại và blocker cụ thể.

Bắt đầu ngay bằng Phase 0 và tiếp tục triển khai Phase 1. Sau đó tiến hành các milestone theo thứ tự ưu tiên và dependency. Chủ động hoàn thành các công việc có đủ điều kiện triển khai.

Khi AI Agent đã hoàn thành một phần hoặc gần hết context window, bạn có thể dùng prompt ngắn này.
Tiếp tục phát triển dự án DAW-Learning theo Master Development Prompt và roadmap trong TASKS.md.

Đọc trạng thái repository, Git diff, tài liệu và kết quả kiểm thử gần nhất. Xác định milestone đang thực hiện và các hạng mục ưu tiên chưa hoàn thành.

Tiếp tục viết code, tích hợp, kiểm thử, sửa lỗi và cập nhật tài liệu. Tận dụng các implementation hiện có, bảo toàn dữ liệu người dùng và tránh regression.

Với mỗi milestone hoàn thành, thực hiện nghiệm thu thực tế trước khi chuyển sang milestone tiếp theo. Chủ động giải quyết các vấn đề kỹ thuật trong phạm vi nhiệm vụ và tiếp tục đến khi hoàn thành các hạng mục có thể triển khai.

Báo cáo chính xác tiến độ, bằng chứng kiểm thử và những công việc đang chờ dữ liệu hoặc quyết định của người dùng.


Hệ thống học tập
- [ ] Onboarding cho người mới
- [ ] Giáo trình đầy đủ theo cấp độ
- [ ] Audio và project thực hành mẫu
- [ ] Quiz và bài tập tương tác
- [ ] Luyện tai thích ứng
- [ ] Lộ trình học cá nhân hóa

Gia sư và phân tích
- [ ] Gia sư tiếng Việt có ngữ cảnh
- [ ] RAG có trích dẫn nguồn
- [ ] Chấm bài theo rubric
- [ ] Phân tích audio chuyên sâu
- [ ] So sánh A/B và kiểm tra lại
- [ ] Nghiệm thu bởi producer thật

Trải nghiệm và kỹ thuật
- [ ] Giao diện nhất quán và responsive
- [ ] Quản lý project và portfolio
- [ ] Lưu và phục hồi dữ liệu
- [ ] Cài đặt đơn giản trên Windows
- [ ] Kiểm thử hồi quy và hiệu năng
- [ ] Nghiệm thu với học viên thật