# DAW LEARNING 3.3.1 → 3.5 — AI MUSIC TEACHER

Bạn là Lead Software Engineer, AI Engineer, Audio DSP Engineer,
Music Education Specialist và QA Engineer chịu trách nhiệm toàn bộ
quá trình phát triển dự án DAW Learning.

Repository:
https://github.com/HuyTran1904/DAW-Learning

Branch hiện tại:
feature/daw-learning-3-3-teacher-pc

Commit đã được review:
2553db1af906be305d6a98f0984e8eb9f39c31bb

Hãy kiểm tra HEAD mới nhất trước khi triển khai.

==================================================
I. NGUYÊN TẮC LÀM VIỆC
==================================================

Đọc toàn bộ:

- AGENTS.md
- README.md
- TASKS.md
- docs/coach-roadmap/STATUS.md
- docs/coach-roadmap/NEXT.md
- docs/coach-roadmap/EVALUATION.md
- docs/coach-roadmap/KNOWLEDGE.md
- docs/coach-roadmap/RELEASES.md
- docs/coach-roadmap/TEACHER.md
- DAW-Learning-3.0.1-3.3-Codex-AI-Coach-PC.md nếu có.

Tiếp tục phát triển dự án từ trạng thái thực tế hiện tại.

Không dừng sau khi lập kế hoạch.
Không yêu cầu tôi tự thực hiện những thao tác kỹ thuật mà bạn
có thể thực hiện được.

Chủ động phân tích, viết code, refactor, chạy ứng dụng,
kiểm thử, sửa lỗi và kiểm tra lại.

Có thể sử dụng nhiều sub-agent chuyên trách nếu môi trường hỗ trợ.

Phân chia trách nhiệm:

- Agent 1: Backend, API, database, architecture.
- Agent 2: Data collection, knowledge base, RAG.
- Agent 3: LLM, AI reasoning, AI Teacher.
- Agent 4: Audio DSP, MIDI, music theory.
- Agent 5: Frontend và UX.
- Agent 6: QA, regression, evaluation và independent review.

Agent chính chịu trách nhiệm tích hợp, kiểm tra diff,
giải quyết xung đột và nghiệm thu.

Chỉ phát triển và kiểm thử PC.
Tạm ngưng hoàn toàn mobile và tablet.

Ưu tiên local-first, miễn phí, tiết kiệm tài nguyên.
Không tự sử dụng dịch vụ trả phí.
Không gửi dữ liệu âm thanh cá nhân lên cloud.
Không tự tải model dung lượng lớn khi chưa được phép.

Không phá vỡ tính năng cũ.
Không xóa dữ liệu học tập.
Không ghi đè thay đổi chưa commit của tôi.
Không tự merge main hoặc force push.

Tạo branch triển khai riêng từ nhánh hiện tại nếu cần.

==================================================
II. KẾT QUẢ REVIEW ĐỘC LẬP HIỆN TẠI
==================================================

Phiên bản 3.3 chưa hoàn thành toàn bộ roadmap.

Kết quả đã được kiểm tra độc lập:

- Backend Python: 972 passed, 2 skipped trên Linux.
- Frontend unit: 13/13.
- E2E PC Chromium: 61/61.
- Recovery và zoom: 3 ca bổ sung trong môi trường điều chỉnh.
- Knowledge records: 113.
- Unique URLs: 109.
- Structured educational exercises: 51.
- 51 bài mới đều từ University of Puget Sound.
- Eligible embedding records: 0.
- Fresh Hit@1: 42/60.
- Fresh Hit@3: 44/60.
- Fresh MRR@5: 0.725.

Trong 60 câu hỏi tìm nguồn mới:

- 42 câu đúng nguồn đầu tiên.
- 11 câu sai nguồn đầu tiên.
- 7 câu không tìm được nguồn.

Model Ollama hiện tại chủ yếu sinh câu hỏi phản hồi cuối bài.
Nội dung giảng dạy còn phụ thuộc nhiều vào regex,
keyword matching và template cố định.

Hãy xác minh lại toàn bộ số liệu trên bằng cách chạy dự án.

==================================================
III. VERSION 3.3.1 — CRITICAL BUG FIXES
==================================================

Ưu tiên xử lý toàn bộ lỗi sau trước khi nâng cấp AI.

1. COACH PROFILE AND FILE ISOLATION

Đã tái hiện lỗi:

- Mở hồ sơ A.
- Nộp MIDI và kiểm tra bài.
- Chuyển sang hồ sơ B đã lưu trong cùng tab.
- File MIDI và kết quả của hồ sơ A vẫn tồn tại.

Kiểm tra:

frontend/src/MixCoach.tsx
frontend/src/StudioReview.tsx
frontend/src/CoachMemory.tsx

Khi đổi profile hoặc project:

- Xóa file thuộc ngữ cảnh trước.
- Xóa kết quả phân tích.
- Dừng toàn bộ playback liên quan.
- Hủy request đang chạy.
- Reset marker và conversation context.
- Không để phản hồi cũ ghi đè phiên mới.
- Kiểm tra cả trường hợp đổi tab và cùng tab.

Bổ sung regression test cho tất cả trường hợp.

2. GENRE CHANGE BUG

Khi thay đổi thể loại, StudioReview bị remount và làm mất
file MIDI đã chọn.

Nguyên nhân nghi ngờ:

<StudioReview key={genre} ... />

Refactor quản lý state để:

- Đổi genre không làm mất file.
- Đổi genre không reset form không cần thiết.
- Cập nhật lại nhận xét phụ thuộc thể loại.
- Giữ nguyên số đo vật lý nếu dữ liệu âm thanh không đổi.

3. AUDIO TIMESTAMP PARSING

Kiểm tra coach/intent.py và api/mix_coach.py.

Các trường hợp hiện còn sai:

- Nghe mono ở 1.0-2.0
- Mono tại 00:01–00:02
- Mono ở giây 1 và 4

Hệ thống có thể tự chuyển về vùng 4–4.5 giây
dù người dùng yêu cầu vùng khác.

Hỗ trợ đầy đủ:

- 1s
- 1.25s
- 1,25 giây
- 00:01.250
- 01:20
- 1.0-2.0
- 00:01–00:02
- Từ giây 1 đến giây 2
- Giây 1 và giây 4
- Ô nhịp 3 đến 5 khi đủ thông tin tempo và meter.

Nếu thời gian mơ hồ, yêu cầu làm rõ.
Không tự động tìm vị trí xấu nhất trong toàn file
khi người học đã chỉ định mốc.

Đảm bảo waveform, marker, DSP, preview và kết luận
sử dụng cùng hệ tọa độ thời gian.

4. MIDI VOICING BUG

Kiểm tra coach/studio_review.py.

Đã tái hiện lỗi khi hai MIDI event có cùng timestamp.

Ví dụ:

Note 60 kết thúc đúng lúc Note 64 bắt đầu.

Nếu Note On 64 xuất hiện trước Note Off 60 trong cùng tick,
hệ thống có thể báo hợp âm [60, 64] dù hai nốt không chồng nhau.

Xử lý toàn bộ event cùng timestamp một cách nhất quán,
có xét sustain pedal, channel, track và retrigger.

Xác nhận hai file có cùng ý nghĩa âm nhạc nhưng khác thứ tự
event tương đương phải trả cùng kết quả.

5. GENRE NORMALIZATION

Hiện tại RNB, RnB không được nhận diện như R&B.

Xây dựng genre ontology và alias normalization.

Bao gồm:

- R&B, RNB, RnB, Rhythm and Blues.
- Contemporary R&B.
- Alternative R&B.
- Pop R&B.
- Neo Soul.
- Trap Soul.
- Trap.
- Melodic Trap.
- Modern Pop.
- Pop Ballad.
- Synth-pop.
- Bedroom Pop.
- Indie Pop.
- Dance Pop.
- V-Pop.
- C-Pop.
- Mandopop.
- K-Pop.
- J-Pop.
- Alternative Pop.

Hỗ trợ nhiều genre cùng lúc.

Không áp đặt định kiến âm nhạc theo quốc gia.
Chỉ phân biệt phong cách khi có kiến thức và bằng chứng phù hợp.

6. LEARNING GOAL BUG

Hiện trường goal được gửi đến backend nhưng chưa thực sự
điều khiển kết quả phân tích.

Cùng một WAV, cùng một câu hỏi:

"Tôi nên sửa gì trước?"

Nếu mục tiêu là:

- Kiểm tra mono compatibility.
- Kiểm tra loudness.
- Cải thiện groove.
- Làm vocal rõ hơn.

Coach phải lựa chọn phương pháp phân tích và ưu tiên
phù hợp với từng mục tiêu.

Nếu thiếu dữ liệu phải yêu cầu đúng đầu vào cần thiết.

7. UI VERSION

Kiểm tra toàn bộ nhãn phiên bản.
Hiện sidebar vẫn hiển thị Studio 3.0.

Tạo single source of truth cho version.
Chỉ hiển thị phiên bản phát hành thực tế.

Sau khi hoàn thành 3.3.1:

- Chạy toàn bộ regression.
- Chạy browser E2E.
- Kiểm tra screenshot.
- Kiểm tra console.
- Kiểm tra network.
- Commit riêng.
- Cập nhật TASKS.md và STATUS.md.

==================================================
IV. VERSION 3.4 — KNOWLEDGE INTELLIGENCE
==================================================

Mục tiêu xây dựng kho kiến thức chuyên sâu về Music Production,
Music Theory, Audio Engineering và Music Education.

Không giới hạn ở tài liệu kỹ thuật lập trình.

1. DATA COLLECTION

Thu thập dữ liệu thực tế từ nhiều nguồn uy tín được phép.

Nguồn ứng viên:

- Image-Line FL Studio Manual.
- Ableton Learning Music.
- Ableton Learning Synths.
- Berklee.
- Open Music Theory.
- University of Puget Sound.
- MIDI Association.
- Sound On Sound.
- iZotope.
- Splice.
- FabFilter.
- Waves.
- Native Instruments.
- Tape Op.
- AES.
- ITU.
- EBU.
- Các trường đại học có giáo trình âm nhạc mở.
- Các nghiên cứu Music Information Retrieval.
- Phỏng vấn producer và mixing engineer có credit.
- Kênh YouTube chính thức của producer và hãng âm nhạc.
- Podcast và masterclass có quyền sử dụng phù hợp.
- Nguồn tiếng Việt, Anh, Trung, Hàn và Nhật.

Có thể tìm kiếm nguồn bổ sung từ YouTube, TikTok,
Facebook và các nền tảng khác thông qua phương thức được phép.

Xác minh tác giả, chuyên môn, credit, nội dung và quyền sử dụng.

Không thu thập nội dung rác.
Không vượt đăng nhập, paywall hoặc giới hạn truy cập.
Không sao chép toàn văn, transcript, audio, stem hoặc MIDI
khi chưa có quyền phù hợp.

Với nguồn chỉ được phép tham khảo:

- Lưu metadata và URL được phép.
- Biên soạn bài giải thích và bài tập gốc.
- Gắn locator và nguồn kiểm chứng.
- Phân biệt quyền lưu trữ, index, embedding và training.

2. KNOWLEDGE TARGET

Mục tiêu tối thiểu 500 bài kiến thức có cấu trúc,
hướng tới 1.000 bài khi đạt chất lượng.

Tối thiểu 15 đơn vị xuất bản độc lập.

Phân bổ mục tiêu:

- FL Studio và MIDI: 80.
- Music Theory và Harmony: 70.
- Rhythm, Groove và Pocket: 60.
- Melody và Songwriting: 45.
- Arrangement: 40.
- Sound Design: 35.
- Mixing: 55.
- Mastering: 25.
- Vocal Production: 35.
- Ear Training: 20.
- Genre-specific Production: 35.

Tổng cộng 500 bài.

Thực hiện theo các mốc:

- 150 bài.
- 300 bài.
- 500 bài.
- 1.000 bài nếu có đủ dữ liệu chất lượng.

Không dừng ngay khi tạo xong công cụ collector.
Phải thực sự chạy collector và kiểm chứng dữ liệu.

Không nhân bản nội dung, chia nhỏ đoạn văn hoặc dịch cùng
một bài nhiều lần để gian lận số lượng.

Nếu chưa đủ nguồn hợp lệ, báo cáo trung thực và tạo
checkpoint để tiếp tục thu thập.

3. KNOWLEDGE SCHEMA

Mỗi knowledge item cần có:

- ID ổn định.
- Title.
- Learning objective.
- Original explanation.
- Beginner explanation.
- Technical explanation.
- Practical example.
- FL Studio application khi phù hợp.
- Common mistakes.
- Exceptions.
- Listening exercise.
- Verification method.
- Prerequisites.
- Related skills.
- Genres.
- Difficulty.
- Author.
- Publisher.
- Source URL.
- Source locator.
- Retrieved date.
- Content checksum.
- License và usage rights.
- Review status.
- Confidence basis.

Phân biệt:

- Kiến thức kỹ thuật.
- Kết quả nghiên cứu.
- Kinh nghiệm chuyên môn.
- Lựa chọn nghệ thuật.
- Giả thuyết chưa kiểm chứng.

4. HYBRID RAG

Triển khai thực tế:

- SQLite FTS5/BM25.
- Semantic Embedding.
- Dense Vector Search.
- Hybrid Retrieval.
- Reciprocal Rank Fusion.
- Semantic Reranking.
- Query Understanding.
- Query Expansion.
- Context-aware Retrieval.
- Source Quality Ranking.
- Metadata Filtering.
- Citation Verification.
- Source Revocation.
- Incremental Indexing.
- Index Versioning.
- Rollback.

Đánh giá các model embedding đa ngôn ngữ chạy local,
ví dụ multilingual-e5, BGE-M3 hoặc model phù hợp hơn.

Đánh giá model theo:

- Chất lượng tiếng Việt.
- Khả năng hiểu thuật ngữ âm nhạc.
- RAM.
- CPU.
- Latency.
- License.
- Khả năng chạy offline.

Không tự thay đổi quyền embedding của nguồn cũ.

Xây dựng pipeline hợp lệ cho các bài tập tự biên soạn
có quyền embedding được xác minh.

Không cần triển khai vector database phức tạp nếu
SQLite và cosine similarity đã đáp ứng tốt.

So sánh độc lập:

- FTS only.
- Embedding only.
- Hybrid.
- Hybrid + reranker.

Chỉ bật phương án mặc định sau khi chứng minh chất lượng.

==================================================
V. VERSION 3.4.1 — REAL AI REASONING
==================================================

Đây là phần cực kỳ quan trọng.

Refactor AI Coach hiện tại.

Kiểm tra:

- api/coaching.py
- api/teaching.py
- api/mix_coach.py
- coach/intent.py
- coach/tutor.py
- coach/knowledge.py

Hiện tại model chỉ sinh câu hỏi gợi mở.
Phần lớn nội dung chính được tạo từ template và regex.

Hãy xây dựng kiến trúc cho phép LLM thực sự đảm nhận:

- Hiểu câu hỏi tự nhiên.
- Hiểu mục tiêu người học.
- Hiểu ngữ cảnh hội thoại.
- Tổng hợp nhiều nguồn kiến thức.
- Giải thích nguyên nhân và kết quả.
- Đề xuất cách sửa.
- Xây dựng bài tập.
- Điều chỉnh cách dạy theo trình độ.
- Trả lời câu hỏi tiếp theo.
- Phản biện những giả định sai của người học.

Pipeline mong muốn:

User Input
→ Intent Understanding
→ Conversation Context
→ Learner Profile
→ Evidence Requirements
→ Audio/MIDI Analysis
→ Hybrid Retrieval
→ Evidence Selection
→ LLM Explanation
→ Claim Verification
→ Teaching Strategy
→ Final Response

Giữ deterministic DSP làm nguồn số liệu.

Không cho LLM tự tạo:

- BPM.
- Timestamp.
- LUFS.
- Frequency.
- Pitch.
- Chord detection.
- MIDI timing.
- Điểm số.
- Trích dẫn.
- Kết quả phân tích chưa thực hiện.

LLM được phép diễn giải số liệu thật, đưa giả thuyết
và đề xuất bài tập có căn cứ.

Tách factual claims, measurement, hypotheses,
creative recommendations và unknown information.

Mỗi factual claim phải có evidence hoặc citation phù hợp.

Không sử dụng regex như cơ chế suy luận chính.
Vẫn giữ rule-based validation cho dữ liệu,
bảo mật, số đo và các giới hạn an toàn.

MODEL STRATEGY

Kiểm tra cấu hình máy thực tế:

- CPU.
- RAM.
- GPU.
- VRAM.
- Ollama.
- Model đang có sẵn.

Đánh giá các model local phù hợp thuộc họ Qwen,
Gemma, Llama hoặc lựa chọn tốt hơn nếu có.

Không mặc định Qwen2.5 0.5B đủ khả năng giảng dạy.

Xây dựng model provider abstraction để dễ thay đổi model.

Hỗ trợ:

- Local LLM.
- Offline fallback.
- Optional configurable provider cho tương lai.
- Streaming response nếu phù hợp.
- Cancellation.
- Timeout.
- Retry có giới hạn.
- Model health check.

Không tự kích hoạt cloud hoặc phát sinh chi phí.

Chỉ hiển thị AI cục bộ khi model thực sự sinh phản hồi
và phản hồi đã được kiểm chứng.

==================================================
VI. VERSION 3.5 — PERSONAL AI MUSIC TEACHER
==================================================

1. PERSONALIZED LEARNING

Xây dựng Learner Profile thực sự.

Theo dõi:

- Trình độ hiện tại.
- Mục tiêu dài hạn.
- DAW sử dụng.
- Thể loại yêu thích.
- Kỹ năng đã học.
- Kỹ năng còn yếu.
- Lỗi thường xuyên lặp lại.
- Lịch sử bài nộp.
- Kết quả sửa bài.
- Mức tiến bộ theo thời gian.
- Bài tập đang thực hiện.
- Lịch ôn tập.
- Prerequisite knowledge.

Tích hợp với dữ liệu học hiện có.

Không xác nhận mastery sau một lần làm đúng.
Không cấp XP từ trò chuyện.
Không lưu audio hoặc dữ liệu cá nhân mặc định.

Cho phép xem, chỉnh sửa, xuất và xóa bộ nhớ.

2. CONVERSATIONAL MEMORY

Hỗ trợ hội thoại tự nhiên nhiều lượt.

Phải hiểu các câu như:

- Tại sao lại như vậy?
- Em chưa hiểu lắm.
- Giải thích đơn giản hơn đi.
- Đoạn đó sửa như thế nào?
- Nếu em không muốn quantize thì sao?
- Vậy có nên kéo toàn bộ nốt về đúng lưới không thầy?
- Em đang làm R&B thì sao?
- Bản B đã tốt hơn bản A chưa?
- Ngày mai em nên học gì?
- Em thường mắc lỗi nào nhất?

Không hard-code từng câu hỏi.

Xây dựng cơ chế tham chiếu ngữ cảnh theo:

- Conversation.
- Profile.
- Project.
- Submission.
- Audio segment.
- Skill.
- Learning objective.

3. TEACHING METHOD

AI phải hoạt động theo vòng lặp:

Understand
→ Diagnose
→ Explain
→ Demonstrate
→ Practice
→ Review
→ Correct
→ Reassess
→ Schedule

Mỗi phản hồi ưu tiên cấu trúc:

- Em đang làm tốt điều gì?
- Vấn đề cần ưu tiên là gì?
- Bằng chứng nằm ở đâu?
- Vì sao xảy ra?
- Có thể đây là chủ ý nghệ thuật không?
- Cách sửa cụ thể trong FL Studio.
- Cách nghe để nhận ra sự khác biệt.
- Bài tập thực hành 5–15 phút.
- Tiêu chí tự kiểm tra.
- Bước tiếp theo.

Không bắt buộc hiển thị tất cả mục nếu câu hỏi đơn giản.

Trả lời bằng tiếng Việt tự nhiên, dễ hiểu,
giống một giáo viên music production có kinh nghiệm.

4. ADVANCED MUSIC ANALYSIS

Nâng cấp khả năng đánh giá:

Rhythm:

- Timing accuracy.
- Groove.
- Pocket.
- Swing.
- Velocity.
- Microtiming.
- Tempo drift.
- Syncopation.
- Humanization.

Harmony:

- Chord progression.
- Chord inversions.
- Seventh chords.
- Ninth chords.
- Extended chords.
- Voice leading.
- Chord tensions.
- Borrowed chords.
- Harmonic rhythm.
- Functional harmony.

Melody:

- Motif.
- Repetition.
- Variation.
- Phrasing.
- Interval movement.
- Register.
- Tension and resolution.

Arrangement:

- Intro.
- Verse.
- Pre-Chorus.
- Chorus.
- Bridge.
- Outro.
- Energy curve.
- Instrument density.
- Transitions.
- Hook contrast.

Mixing:

- Frequency balance.
- Spectral overlap.
- Dynamic range.
- Stereo image.
- Mono compatibility.
- Clipping.
- Transients.
- Loudness.
- Kick and bass relationship.
- Vocal intelligibility.

Chỉ đánh giá khi dữ liệu đầu vào và thuật toán đủ khả năng.

Không suy diễn chi tiết chính xác của từng nhạc cụ
từ một stereo mix nếu không đủ bằng chứng.

Phải biết yêu cầu MIDI, stem, tempo map,
reference track hoặc marker bổ sung khi cần.

5. GENRE-SPECIFIC COACHING

Xây dựng rubric thực sự cho từng thể loại.

Cùng một đoạn MIDI không được tự động chấm sai vì
nốt hơi muộn khi người học đang chủ ý tạo laid-back groove.

R&B cần xem xét:

- Pocket.
- Extended harmony.
- Voice leading.
- Syncopation.
- Vocal space.
- Bass movement.
- Dynamics.

Trap cần xem xét:

- 808 relationship.
- Kick interaction.
- Hi-hat variation.
- Rolls.
- Rhythm subdivision.
- Negative space.
- Low-end management.

Modern Pop cần xem xét:

- Hook memorability qua bài nghe có hướng dẫn.
- Section contrast.
- Vocal focus.
- Arrangement.
- Energy development.
- Repetition and variation.
- Sound selection.

Tách tiêu chí kỹ thuật có thể đo khỏi lựa chọn thẩm mỹ
cần người nghe đánh giá.

Không tạo điểm tổng hợp giả hoặc chấm một bài
theo công thức cứng nhắc.

==================================================
VII. FRONTEND — AI TEACHER WORKSPACE
==================================================

Giữ kiến trúc và phong cách thiết kế hiện tại của ứng dụng.

Nâng cấp riêng khu vực AI Coach thành không gian học tương tác.

Bố cục PC đề xuất:

- Sidebar điều hướng hiện tại.
- Khu vực chính dành cho hội thoại và bài học.
- Khu vực phân tích audio/MIDI tương tác.
- Panel phụ hiển thị mục tiêu, kỹ năng và tiến bộ.

Các tính năng cần có:

- Conversation history.
- New conversation.
- File attachment.
- Drag and drop.
- Suggested questions theo ngữ cảnh.
- Interactive waveform.
- Highlight vùng cần chú ý.
- Click timestamp để nghe.
- Interactive MIDI Piano Roll.
- A/B comparison.
- Loop selection.
- Playback speed nếu khả thi.
- Bảng kỹ năng.
- Bài tập tiếp theo.
- Nguồn tham khảo có thể mở.
- Chế độ tập trung.
- Loading, cancel, retry và error recovery.

Không biến UI thành một chuỗi form dài.

Người học phải dễ dàng nhìn thấy ô hỏi Coach
ngay khi vào trang trên màn hình 1366×768.

Giữ màu sắc dịu, hiện đại và tập trung vào nội dung.

Không sử dụng dữ liệu giả để trang trí giao diện.

Giữ nguyên:

- Drum Pad.
- Daily Quests.
- AI Coach.
- Skill Mastery.
- Waveform.
- EQ Analyzer.
- ABX.
- Learning Path.
- Progress.
- Piano Roll.

==================================================
VIII. TESTING AND QUALITY GATES
==================================================

Kiểm thử sau mỗi giai đoạn.

1. Backend

- Unit tests.
- Integration tests.
- API contract tests.
- Regression tests.
- Database migration tests.
- Error handling.
- Data isolation.
- Audio and MIDI fixtures.

2. Frontend

- TypeScript.
- ESLint.
- Unit tests.
- Production build.
- Playwright E2E.
- Keyboard accessibility.
- Console errors.
- Network requests.
- Audio lifecycle.
- Visual regression.

3. Desktop viewport

- 1366×768.
- 1440×900.
- 1536×864.
- 1920×1080.
- Zoom 125%.
- Zoom 150%.

Không test mobile.

4. AI Evaluation

Tạo bộ đánh giá mới độc lập với các tập đã dùng.

Không dùng lại fresh.json như tập độc lập sau khi
đã sử dụng lỗi trong đó để điều chỉnh thuật toán.

Tạo tối thiểu:

- 300 câu hỏi kiến thức mới, chia development và held-out.
- 50 hội thoại nhiều lượt.
- 60 fixture kiểm thử DSP và MIDI.
- 30 tình huống bài nộp có nhiều loại lỗi khác nhau.
- 30 câu hỏi ngoài phạm vi.
- 30 tình huống thiếu dữ liệu hoặc gây nhiễu.

Không sử dụng cùng một lỗi đảo cực mono cho toàn bộ
bài kiểm thử R&B, Trap và Pop.

Phải có nhiều dạng lỗi độc lập:

- Timing lệch cố định.
- Timing drift.
- Swing có chủ ý.
- Note overlap.
- Missing notes.
- Wrong reference notes.
- Velocity không phù hợp mục tiêu.
- Phase cancellation.
- Gain differences.
- Spectral overlap.
- Arrangement thiếu contrast.
- Dynamic problems.
- Vocal pitch deviation.
- Stem misalignment.

Đáp án kỹ thuật phải được tính độc lập
với thuật toán đang kiểm thử.

5. Acceptance criteria

- Hit@1 ≥ 85%.
- Hit@3 ≥ 92%.
- MRR@5 ≥ 0.90.
- Correct clarification ≥ 95%.
- Out-of-scope handling ≥ 95%.
- Không có citation giả trong tập nghiệm thu.
- Không có timestamp hoặc số đo bịa.
- Không có lỗi trộn dữ liệu giữa profile.
- Không có lỗi tiết lộ đáp án ABX.
- Không có lỗi regression nghiêm trọng.
- Không có lỗi console chưa xử lý trong luồng chính.

Đánh giá riêng:

- Retrieval correctness.
- Answer correctness.
- Citation support.
- Musical correctness.
- Teaching quality.
- Actionability.
- Beginner comprehension.
- Conversation consistency.
- Personalization.
- Genre relevance.

Không dùng Hit@1 hoặc Hit@3 làm bằng chứng duy nhất
rằng AI có thể giảng dạy tốt.

Đóng băng tập đánh giá trước khi tinh chỉnh.

Không sửa đáp án test để làm đẹp kết quả.
Không bỏ qua test thất bại.
Không giảm tiêu chuẩn nghiệm thu để tuyên bố hoàn thành.

Nếu một tiêu chí chưa đạt, ghi rõ FAIL hoặc BLOCKED,
phân tích nguyên nhân và tiếp tục cải thiện.

==================================================
IX. PROJECT MANAGEMENT
==================================================

Tạo hoặc cập nhật:

docs/coach-roadmap/STATUS.md
docs/coach-roadmap/NEXT.md
docs/coach-roadmap/ARCHITECTURE.md
docs/coach-roadmap/KNOWLEDGE.md
docs/coach-roadmap/EVALUATION.md
docs/coach-roadmap/TEACHER.md
docs/coach-roadmap/RELEASES.md
docs/coach-roadmap/BUGS.md
docs/coach-roadmap/DATA-COVERAGE.md
docs/coach-roadmap/MODEL-BENCHMARK.md
docs/coach-roadmap/QA-REPORT.md

Sau mỗi giai đoạn phải ghi:

- Công việc đã hoàn thành.
- Công việc chưa hoàn thành.
- File đã thay đổi.
- Bug đã phát hiện.
- Bug đã sửa.
- Kết quả kiểm thử thực tế.
- Số lượng dữ liệu thực tế.
- Model thực sự đã chạy.
- Những giới hạn còn tồn tại.
- Commit SHA.
- Công việc tiếp theo.

Nếu hết context hoặc cần chuyển sang phiên Codex mới,
phải cập nhật NEXT.md chi tiết để phiên sau tiếp tục
ngay mà không cần tôi giải thích lại.

==================================================
X. EXECUTION ORDER
==================================================

Phase 0: Audit repository và chạy baseline.

Phase 1: Sửa toàn bộ lỗi 3.3.1.

Phase 2: Mở rộng knowledge base.

Phase 3: Triển khai embedding và Hybrid RAG.

Phase 4: Nâng cấp LLM reasoning.

Phase 5: Nâng cấp conversational memory.

Phase 6: Nâng cấp personalized teaching.

Phase 7: Nâng cấp music analysis và genre rubric.

Phase 8: Refactor AI Teacher Workspace.

Phase 9: Independent evaluation.

Phase 10: Full regression, performance optimization,
documentation và release readiness.

Thực hiện từng phase theo thứ tự.

Có thể triển khai song song các công việc độc lập.

Nếu gặp khó khăn kỹ thuật, chủ động tìm giải pháp khác
trong phạm vi cho phép.

Nếu một phần bị giới hạn bởi phần cứng, quyền dữ liệu,
model hoặc đánh giá chuyên gia, tiếp tục các phần độc lập
và ghi rõ giới hạn.

Không dừng chỉ vì đã chạy hết test cũ.
Không dừng sau khi viết tài liệu.
Không dừng sau khi tạo skeleton.
Không dừng sau khi hoàn thành một phiên bản nếu vẫn còn
công việc hợp lệ có thể thực hiện.

Kết thúc bằng việc chạy ứng dụng thật, kiểm tra các luồng
học tập chính trên trình duyệt và báo cáo trung thực.

MỤC TIÊU CUỐI CÙNG:

DAW Learning phải trở thành một nền tảng tự học
Music Production có khả năng hướng dẫn người mới,
hiểu mục tiêu cá nhân, phân tích bài nộp, giải thích lỗi,
hướng dẫn cách sửa trong FL Studio và theo dõi tiến bộ
qua nhiều buổi học.

Ưu tiên độ chính xác, khả năng kiểm chứng,
chất lượng sư phạm và giá trị học tập lâu dài.

BẮT ĐẦU TRIỂN KHAI NGAY TỪ PHASE 0.