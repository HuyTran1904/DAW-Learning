# DAW Learning · Lệnh triển khai cho Codex từ 3.0.1 đến 3.3

> Đọc hết tệp này trước khi sửa. Sau đó tự điều phối, viết mã, thu thập dữ liệu được phép, chạy ứng dụng, kiểm thử, sửa lỗi và lưu bằng chứng. Hãy bắt đầu ngay bằng bước 0. Tiếp tục theo thứ tự 3.0.1 → 3.1 → 3.2 → 3.3 trong cùng nhiệm vụ. Một bản kế hoạch, giao diện mẫu hay báo cáo mô phỏng đều chưa đủ để nghiệm thu.

## 1. Người học và kết quả cần đạt

Bạn là kỹ sư phụ trách DAW Learning, chịu trách nhiệm từ trải nghiệm học đến độ tin cậy của kết quả. Người dùng mới học sản xuất nhạc, dùng Windows, VS Code, FL Studio và bàn phím MIDI. Họ muốn tự phát hiện chỗ cần sửa khi chưa đủ kinh nghiệm để phản biện AI. Giao tiếp bằng tiếng Việt, dùng đúng tên menu tiếng Anh của FL Studio, giải thích thuật ngữ ở lần đầu.

Một buổi học thành công giúp người học làm được các việc sau.

1. Đặt câu hỏi bằng lời nói tự nhiên hoặc gửi bài với mục tiêu, thể loại và vấn đề đang nghe thấy.
2. Hiểu điều gì đo được, điều gì mang tính lựa chọn nghệ thuật và điều gì còn thiếu dữ liệu.
3. Bấm nghe đúng mốc, thấy trên waveform hoặc Piano Roll điều Coach đang nói đến.
4. Thử một thay đổi có thể hoàn tác trong FL Studio rồi nộp B để so với A.
5. Tự mô tả thay đổi bằng tai, đối chiếu với phép đo, nhận một bài luyện phù hợp và quay lại lần sau để kiểm tra tiến bộ.

Ưu tiên R&B đương đại, Pop R&B, Neo Soul, Alternative R&B, Trap Soul, Trap, Melodic Trap, Modern Pop, Pop Ballad, Synth-pop, Bedroom Pop, V-Pop, C-Pop và K-Pop. Cho phép giao thoa thể loại. Chỉ dùng nhãn làm ngữ cảnh cho mục tiêu người học. Đừng chấm một bài kém vì nó khác khuôn mẫu.

**Giới hạn sản phẩm** — Chỉ PC. Tạm dừng hoàn toàn thiết kế và test mobile, tablet. Giữ giao diện tối, màu dịu, typography, điều hướng và các luồng ổn định. Bảo toàn Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform, EQ Analyzer, ABX, Piano Roll, lịch học, lưu nháp, sao lưu và các launcher. Tập trung thay đổi ở Coach và điểm kết nối với bài học. Không viết lại toàn bộ frontend.

## 2. Bước 0 · Kiểm tra hiện trạng và tổ chức thực thi

- Repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-3-coach-pc). Nhánh gốc `feature/daw-learning-3-coach-pc`. Mốc đã review `5f998586d20535500955c289e011f05b6f84df9f`. Kiểm tra `git status --short --branch`, `git remote -v`, `git log -5 --oneline`, fetch nhánh nếu có thể và ghi SHA thực tế. Nếu có cập nhật, đọc diff và kiểm tra lại giả thuyết. Không ghim lùi về mốc cũ.
- Làm việc trên nhánh triển khai riêng, gợi ý `feature/daw-learning-3-3-teacher-pc`. Nếu đã có công việc dở, xác minh và tiếp tục đúng nhánh. Dùng worktree riêng khi cần bảo toàn thay đổi. Không reset, ghi đè, tự stash hoặc stage phần của người dùng. Commit cục bộ theo từng phần hoàn chỉnh khi Git cho phép. Không tự merge vào main, force-push hay phát hành. Không yêu cầu người dùng xử lý quyết định kỹ thuật thông thường.
- Đọc `AGENTS.md` kể cả tệp con áp dụng, `TASKS.md`, `README.md`, `docs/COACH-3.md`, `docs/coach-3-evidence.json`, `docs/v2/HANDOFF.md`, `docs/v2/ACCEPTANCE.md` và yêu cầu 3.0 trong `docs/`. Dùng tài liệu cũ để hiểu bối cảnh. Đối chiếu hành vi với mã và ứng dụng đang chạy.
- Lập bản đồ luồng từ `frontend/src/MixCoach.tsx`, `Analyzer.tsx`, `Daily.tsx` đến `api/main.py`, `api/coaching.py`, `api/mix_coach.py`, `coach/knowledge.py`, `coach/collect.py`, `coach/tutor.py`. Đọc cả `coach/grading.py` và các mô-đun đã có ở mục 7. Tái sử dụng logic đã kiểm chứng. Giữ DSP độc lập với Streamlit và model. Duy trì kiểu dữ liệu, hợp đồng API và bộ sinh TypeScript.
- Tạo DB thử, thư mục index, file audio và hồ sơ trình duyệt riêng. Dùng `DAW_LIBRARY` và `DAW_KB` trong tiến trình thử. Sao lưu và kiểm tra khả năng phục hồi trước mọi migration. Không chạm dữ liệu học thật trong test hay ghi âm thanh vào Git. Giữ ứng dụng cũ chạy được với bản sao dữ liệu phù hợp.
- Kiểm kê Python 3.11, Node theo lockfile, Edge, CPU, RAM, dung lượng trống và `ollama list` nếu có. Mặc định miễn phí, chạy local, không yêu cầu GPU. Không tự mua dịch vụ, dùng API trả phí, gửi WAV/MIDI/câu hỏi cho bên thứ ba hay tải model nặng khi chưa được phép. Chỉ quy trình quản trị nguồn được phép đi mạng để thu thập dữ liệu. Khi học, chỉ mở trang tham khảo khi người học chủ động bấm liên kết. Cài dependency theo lockfile tách khỏi lúc học.
- Chạy baseline theo mục 9. Báo riêng lỗi vốn có. Số liệu cũ chỉ dùng đối chiếu — 847 Python pass và 2 skip trên Linux, 13 FE unit, 54 ca PC được liệt kê, 56 mục với 54 URL. Đo lại trên máy hiện tại. Ghi rõ browser và môi trường thật.

### Cách làm qua nhiều phiên Codex

Tạo `docs/coach-roadmap/STATUS.md` và cập nhật `TASKS.md` sau **mỗi lát triển khai**. Mỗi dòng có phiên bản, ID yêu cầu, cách tái hiện, mã đã đổi, test đi kèm, lệnh, kết quả đo được, bằng chứng, commit hoặc diff, phần còn thiếu và tác vụ cụ thể kế tiếp. Trạng thái dùng `TODO`, `IN_PROGRESS`, `PASS`, `FAIL`, `BLOCKED` hoặc `NOT_RUN`. Không ghi PASS chỉ vì đã tạo tệp.

Mỗi lát theo thứ tự tái hiện → viết test thất bại đúng lý do → sửa nhỏ nhất có thể → chạy test mục tiêu → chạy hồi quy liên quan → mở UI nếu có thay đổi → cập nhật nhật ký. Cuối mỗi phiên bản chạy toàn bộ bộ kiểm thử áp dụng. Sửa và chạy lại lỗi trước khi công nhận phiên bản. Nếu thiếu model, tài liệu bị chặn, không có Edge hoặc thiếu người đánh giá, ghi rõ phần bị chặn và tiếp tục mọi phần độc lập có thể làm, giữ tính năng chưa đạt sau cờ cấu hình. Không có thử nghiệm thật thì không công nhận tính năng đó.

Nếu hết ngữ cảnh hoặc phải dừng, ghi `NEXT.md` với SHA, worktree, lệnh tái lập môi trường, test đỏ gần nhất, dữ liệu đã duyệt, vị trí checkpoint thu thập, lệnh tiếp tục và tiêu chí còn thiếu. Lượt sau đọc lại tệp này, STATUS, NEXT và git diff trước khi tiếp tục. Không yêu cầu người dùng kể lại dự án hoặc làm thay thao tác chạy test mà bạn có thể tự chạy.

## 3. Bản 3.0.1 · Khôi phục độ tin cậy

### 3.0.1-A · Sửa đúng mốc và phạm vi đo trước tiên

Trong `api/mix_coach.py`, kiểm tra hiện tượng mã nhận ra mốc nằm trong tệp rồi vẫn chọn `weakest_mono` trên toàn đoạn. Tách bước hiểu yêu cầu, chọn vùng, đo, dựng preview và diễn giải.

- Phân biệt mốc tuyệt đối từ đầu tệp với thời gian cục bộ trong đoạn. Nhận “giây 1”, “1,25s”, “00:04.2”, “từ 4 đến 4,5 giây” và “đoạn tệ nhất”. Với “giây thứ nhất”, mốc nhiều nghĩa, thời gian âm, nhiều mốc xung đột hay ô nhịp thiếu tempo, làm rõ cách hiểu. Không âm thầm đổi mốc.
- Với câu hỏi tại một điểm, chọn cửa sổ chứa mốc, mặc định 0,5 giây cho mono, ghi rõ biên. Dùng quy ước [start, end), làm tròn theo chỉ số mẫu một lần. Nếu gần đầu hoặc cuối có thể dịch cửa sổ trong vùng đã chọn, luôn chứa mốc. Nếu ngoài vùng thì yêu cầu chọn lại. Không nhảy sang vị trí xấu nhất nơi khác.
- Với vùng do người học chọn, tôn trọng đúng vùng. Chỉ tìm cực trị toàn đoạn khi được hỏi hoặc ở chế độ tổng quan có nhãn rõ. Đoạn quá ngắn cho LUFS hay phép đo khác phải giải thích điều kiện thiếu. Tránh dùng số liệu toàn bản để khẳng định một sự kiện cục bộ. Mọi nhận xét ghi rõ phạm vi của nó.
- A, B, marker, chữ, timestamp, dữ liệu trả về và audio preview cùng hệ tọa độ. Không nói cả bài im lặng khi chỉ có 0,5 giây bị triệt tiêu. Dữ liệu mono một kênh, nền im lặng, stereo đồng pha, lệch biên độ và đảo cực phải được phân biệt. Khi mẫu số bằng 0, không sinh NaN, vô cực hoặc kết luận sai.

**Kiểm thử bắt buộc** — Tự sinh WAV stereo 8 giây, hai kênh giống nhau trừ [4, 4.5) đảo dấu kênh phải. Kiểm tra độc lập bằng phép trung bình hai kênh trên mẫu PCM, không gọi lại hàm đang kiểm thử để tạo đáp án. Chạy ít nhất ở 16 kHz, 44,1 kHz và 48 kHz.

| Ca | Kết quả cần thấy ở API, UI và audio giải mã |
|---|---|
| “Giây 1 có bị mất tiếng khi gộp mono không?” | Mốc nằm trong cửa sổ có tiếng, RMS mono xấp xỉ RMS stereo. Không dẫn đến giây 4 |
| “Kiểm tra từ giây 4 tới 4,5” kèm yêu cầu mono | Đúng [4, 4.5), stereo khác 0, mono gần 0 trong sai số lượng tử |
| “Gộp mono tại 4,2s” | Đo đúng cửa sổ chứa 4,2. Chỉ nói triệt tiêu hoàn toàn nếu toàn cửa sổ thực sự triệt tiêu |
| “Đoạn mất mono nhiều nhất?” | Tìm được [4, 4.5) với fixture có lưới quét khớp |
| Chọn đoạn [3, 6), hỏi giây 4,2 hoặc 1 | Trường hợp đầu không cộng offset hai lần, trường hợp sau yêu cầu chọn lại |
| Hỏi giây 8 hay 14, khoảng đảo đầu cuối | Từ chối có lý do, không phát đoạn thay thế |
| Hỏi peak, bass hoặc LUFS tại mốc | Đo đúng phạm vi hoặc báo không đủ tín hiệu/thời lượng. Không trả cực trị toàn file thay cho mốc |

### 3.0.1-B · Hiểu đúng ý định người hỏi

Thay chuỗi kiểm tra substring trong `api/coaching.py` và `api/mix_coach.py` bằng phân loại có cấu trúc. Giữ văn bản gốc có dấu, thêm dạng chuẩn hóa khi cần. Bảo toàn cụm từ, dấu phân cách, từ viết tắt và số đi với đơn vị. Phân biệt “chậm / chấm”, “hát / hat”, “Automation Clip / clipping”, “Pattern 2 / EQ 2”, “MIDI Input / ghi MIDI / export MIDI”. Không để `R&B` tách thành hai tín hiệu mạnh là `r` và `b`.

Tách ý định học thao tác DAW, giải thích khái niệm, chẩn đoán thiết bị, phân tích bài, so A/B, luyện tai và hỏi tiếp. Trích xuất DAW, nhạc cụ, kỹ năng, đối tượng, thời gian, loại tệp cần và độ mơ hồ. Có WAV đính kèm vẫn có thể hỏi kiến thức. Yêu cầu kiến thức độc lập không cần gửi lại WAV. Nếu chưa chắc, hỏi một câu cụ thể hoặc trả lời phần có căn cứ. Không khớp một chữ số, từ chung hoặc nhãn thể loại để chọn nguồn.

Viết test tham số hóa cho từng dòng bên dưới, gồm biến thể có dấu, không dấu, viết tắt, lỗi gõ và có/không đính WAV. Bổ sung ghi chú từ tài liệu chính thức ngay trong 3.0.1 cho thao tác chưa có trong kho. Xác minh theo phiên bản trước khi chỉ menu hoặc phím tắt. Đừng hard-code đáp án theo nguyên câu test.

| Câu thật của người học | Hành vi đạt |
|---|---|
| Chuột có tiếng nhưng MIDI không kêu | Hướng dẫn Input, Enable, tín hiệu MIDI và nhạc cụ đang chọn |
| Làm sao để lưu các nốt khi đánh MIDI? | Giải thích ghi Notes vào pattern, kiểm tra Piano Roll và phân biệt lưu project với xuất MIDI |
| Cách thêm Pattern 2 | Tạo/chọn pattern mới, đặt vào Playlist nếu cần. Loại mọi kết quả EQ chỉ khớp số 2 |
| Tô đen một vùng, kéo dài nốt hoặc bỏ chọn trong Piano Roll | Phân biệt chọn nốt, chọn thời gian, sửa độ dài và snap. Hỏi lại nếu chưa rõ thao tác |
| Muốn đánh bass, kick và hi-hat bằng MIDI | Giải thích ánh xạ phím/pad, kênh và nhạc cụ. Không chuyển sang lý thuyết mix 808 |
| Sao MIDI bị trễ một chút khi chơi? | Phân biệt buffer, driver và MIDI latency với xuất MIDI. Đưa phép thử trước/sau |
| Beat nghe chậm hơn metronome, bass lệch nhịp | Phân biệt tempo, offset, swing, độ trễ và pocket. Không trả lời về chấm điểm hoặc che kick |
| Dùng Automation Clip như thế nào? | Đúng thao tác tạo automation, không trả đỉnh mẫu hay chỉ dẫn gain chung |
| Tạo groove R&B bằng hi-hat | Đưa ví dụ nhịp, accent, velocity và thao tác A/B nghe thử. Không dẫn sang vocal reverb |
| 808 có che kick không? | Nêu giới hạn full mix, xin stem liên quan và hướng dẫn solo đối chiếu |
| Vocal V-Pop của tôi có bị chìm không? | Hỏi vùng nghe và ngữ cảnh, đề xuất so vocal với backing ở mức phát kiểm soát. Không kết luận từ một link doubling |
| Tôi nên sửa gì trước? | Có bài thì ưu tiên một vấn đề có bằng chứng. Chưa có bài thì hỏi mục tiêu và đầu vào tối thiểu |

### 3.0.1-C · Sửa trạng thái A/B, lỗi bất đồng bộ và trải nghiệm Coach

- Tái hiện ở `frontend/src/MixCoach.tsx`. Chọn B, xác nhận căn mốc, đóng phần “Đo lại bản B”, hỏi lại, mở phần đó. Trước đây input trống nhưng state còn File và nút đối chiếu vẫn hoạt động.
- Cho phép giữ B nếu vẫn hiển thị rõ tên rút gọn và trạng thái, hoặc xóa đồng thời B, xác nhận, kết quả và preview khi đóng. Chọn một hành vi nhất quán, có nút bỏ B. “Hỏi Coach” mặc định chỉ dùng A trừ khi người dùng chọn rõ chế độ A/B. Không gửi B ẩn. Test cả payload qua network và nội dung hiển thị.
- Đổi A, B, đoạn, ý định, phiên, route hoặc nhấn Hủy phải dừng âm thanh liên quan, hủy yêu cầu, chặn phản hồi cũ, thu hồi object URL và đặt lại xác nhận căn mốc khi cần. Thử phản hồi đến sai thứ tự, mạng gián đoạn, gửi hai lần, mở hai tab và đổi trang 20 lần. Khi thiếu dữ liệu không lặp cùng lời nhắc ở hai chỗ.
- Chạy lại bốn hồi quy FE ở `frontend/e2e/path-pc.spec.ts` gồm cuộn trang và Back/Forward, ABX tiếp tục đúng lượt, CTA ở Hôm nay đồng bộ với kế hoạch, bản đồ kỹ năng dùng được bằng bàn phím. Kiểm tra học lại, F5, XP và nháp.

**Điều kiện qua 3.0.1** — Tất cả lỗi đã nêu có kiểm thử trước/sau. Các tình huống rõ nghĩa phải trả lời đúng nhiệm vụ, từ chối tràn lan không được tính đạt. Không chấp nhận sai mốc, phát nhầm tệp, gửi B ẩn hoặc dẫn nguồn sai chỉ vì trùng từ. Ghi lại lỗi nào chưa tái hiện và cách đã thử.

## 4. Bản 3.1 · Mở rộng kho kiến thức và nâng chất lượng RAG

### 3.1-A · Thu thập thật, kiểm chứng được

Chạy audit trước. Phân biệt số URL chuẩn hóa, nguồn xuất bản, mục có locator, ghi chú gốc đã biên tập, đoạn được phép index, tài liệu chỉ metadata, mục bị chặn và ví dụ nghe được phép dùng. Không cộng liên kết bài học, bản dịch, bản gần trùng hoặc chunk chia nhỏ vào số bài kiến thức độc lập.

Mục tiêu tích lũy là **500 mục kiến thức hữu ích đã kiểm chứng nguồn**, hướng tới 1.000 khi đủ chất lượng, từ ít nhất 15 đơn vị xuất bản độc lập. Đây là mục tiêu triển khai, không phải số liệu hiện có. Đợt thử bổ sung 50 mục mới. Sau đó tiếp tục đến các mốc tổng tích lũy 150 → 300 → 500 mục. Ở mỗi mốc xuất độ phủ, kiểm tra trùng lặp, kiểm chứng bằng truy vấn thật và kiểm tra quyền. Đừng dừng ở bộ seed hay danh sách URL. Nếu không đủ nguồn hợp lệ, lưu số thực, danh sách thiếu và checkpoint để thu tiếp. Không bịa nguồn cho đủ quota.

| Nhóm nội dung | Mục tiêu trong 500 mục | Những câu hỏi phải phục vụ được |
|---|---:|---|
| FL Studio, MIDI, recording, routing, automation, xuất bài | 100 | Người mới đang kẹt nút nào, làm gì để biết đã đúng? |
| Nhịp, pocket, swing, drum programming, bass và 808 | 85 | Vì sao đúng BPM vẫn nghe lệch? Bám kick hay tạo đối âm? |
| Piano, hòa âm, voicing, melody, ear training | 80 | Dẫn bè, tensions, chuyển giọng, chép giai điệu và luyện nghe thế nào? |
| Songwriting, hook, arrangement, chuyển đoạn và sound design | 80 | Làm chorus nổi bật mà không chỉ tăng volume ra sao? |
| Vocal production, comping, tuning, doubles và không gian | 55 | Kiểm tra độ rõ, nhịp vào câu và quan hệ giọng chính với bè thế nào? |
| Mixing, mono, dynamics, EQ, monitoring, mastering | 65 | Đo gì, giới hạn ở đâu và nghe lại thế nào? |
| Phân tích bản phối có credit, phỏng vấn và ví dụ theo thể loại | 35 | Producer đã làm gì, nghe ở đâu và có thể luyện bằng ví dụ tự tạo nào? |

Mỗi mục tính một nhóm chính, được gắn nhiều nhãn phụ. Báo ma trận kỹ năng × thể loại × trình độ × ngôn ngữ × loại bằng chứng. Ưu tiên lấp lỗ hổng R&B, Trap, Pop hiện đại và thị trường Việt/Trung/Hàn. Đặt mục tiêu tối thiểu 10 bài luyện thực hành riêng cho mỗi nhóm lớn R&B, Trap, Pop và 3 ca có nguồn rõ cho mỗi thị trường V-Pop, C-Pop, K-Pop. Công khai ô thiếu. Không dùng tài liệu lập trình thay cho kiến thức sản xuất nhạc.

**Danh sách ứng viên để chủ động tra cứu** — Xác minh URL, phiên bản, tác giả, nội dung và điều kiện sử dụng tại thời điểm thực hiện. Tên dưới đây là hướng tìm kiếm, chưa cấp quyền nhập dữ liệu.

- Ưu tiên tài liệu hãng như Image-Line FL Studio Manual, MIDI Association, hướng dẫn thiết bị và plugin chính hãng. Với hành vi DAW, ưu tiên đúng bản Windows đang dùng.
- Nhạc lý và thính giác có thể tìm từ Open Music Theory, University of Puget Sound, Berklee, giáo trình mở của trường đại học và nghiên cứu bình duyệt phù hợp.
- Âm thanh và đo lường có thể đối chiếu AES, ITU, EBU, tài liệu DSP và bài kỹ thuật có tác giả. Tách tiêu chuẩn đo lường khỏi thị hiếu thẩm mỹ.
- Tìm kỹ thuật sản xuất từ Sound On Sound, Tape Op, iZotope, Ableton Learning Music, Splice, các phiên phân tích có credit của producer, engineer hoặc nghệ sĩ. Gắn cờ nội dung tài trợ và ý kiến cá nhân.
- Tìm cả nguồn tiếng Việt, Anh, Trung, Hàn. Với YouTube, TikTok, Facebook, podcast và phỏng vấn, ưu tiên tài khoản chính chủ và API/feed được phép. Xác minh vai trò qua credit, nhãn đĩa hoặc nguồn gốc khác. Kiểm tra phút giây thật trước khi dẫn. Nếu chưa đủ quyền, chỉ giữ liên kết và metadata được phép. Không tự tải nhạc, video, MIDI thương mại, stem hoặc transcript trái phép.
- Bài blog, diễn đàn và mạng xã hội có thể gợi ý câu hỏi thực tế. Không dùng lượt xem hay tên kênh làm bằng chứng đúng. Không coi bản đăng lại là nguồn độc lập. Khi có nhiều trường phái, trình bày lựa chọn, bối cảnh và cách nghe để quyết định.

Mở rộng `coach/collect.py` và `tools/coach_kb.py`. Dùng allowlist theo host, kiểm tra điều khoản, robots, giới hạn tốc độ theo host, timeout, giới hạn kích thước, backoff, Retry-After, cache, checksum, cập nhật gia tăng và resume. Không vượt đăng nhập, paywall hoặc chặn thu thập. Không cho câu hỏi học viên kích hoạt truy cập URL tùy ý. Không để tài liệu ngoài điều khiển công cụ hoặc thay đổi chỉ dẫn hệ thống. Import cục bộ phải qua vùng chờ và kiểm tra schema.

Tách các trạng thái discovered, metadata, pending, reviewed, eligible, rejected, expired, revoked. Lưu ID bền vững, URL gốc và chuẩn hóa, nhà xuất bản, tác giả, credit, ngôn ngữ, thời điểm truy cập, ngày xuất bản nếu có, version, locator đúng mục/trang/timecode, hash nội dung được phép đọc, người hoặc công cụ rà soát, mức kiểm chứng, bằng chứng quyền, điều kiện sử dụng, thời hạn và lịch sử thay đổi. Không bịa ngày, mốc hoặc danh tính chuyên gia.

Phân quyền riêng cho metadata, link, lưu toàn văn, trích đoạn, index ghi chú gốc, embedding, phân phối và huấn luyện. Mặc định chưa rõ thì không sử dụng theo quyền đó. Với trường `embed: false` hiện có, không tự đổi hàng loạt. Phân biệt quyền của tài liệu gốc và quyền của bài tập tự viết, ghi căn cứ riêng. Tài liệu chỉ có quyền liên kết không được tự biến thành corpus toàn văn. Thu hồi phải tác động đến FTS, vector, cache, trích dẫn và dữ liệu tái xuất, kể cả sau rollback. Xử lý việc xóa bản lưu cũ theo nghĩa vụ của từng nguồn.

Mỗi **mục hữu ích** chứa một câu hỏi cần giải quyết, giải thích tiếng Việt tự biên soạn, điều kiện áp dụng, một thao tác hoặc bài luyện, dấu hiệu thành công, lỗi thường gặp, trường hợp ngoại lệ, nguồn và locator hỗ trợ trực tiếp. Gắn loại phát biểu như hành vi phần mềm, phép đo, kiến thức nhạc lý, kinh nghiệm nghề hoặc gợi ý sáng tạo. Kiểm tra trùng theo URL chuẩn, hash, tương đồng nội dung và mục đích bài tập. Không nhận đoạn do model tạo làm nguồn gốc.

Kiểm tra tự động 100% bản ghi. Đọc đối chiếu mẫu phân tầng ít nhất 10% mỗi đợt và toàn bộ mục có xung đột, tuyên bố định lượng hoặc rủi ro dạy sai. Nếu phát hiện lỗi có hệ thống, cách ly và kiểm lại cả nhóm liên quan. Tách rõ kiểm tra bởi Codex, rà soát độc lập và thẩm định chuyên gia. Không tự ký thay người thật.

### 3.1-B · Tìm kiếm kết hợp có thể đo và quay lui

1. Giữ SQLite FTS5/BM25 hoạt động độc lập, lập phiên bản chỉ mục theo manifest nguồn, tokenizer, model, tham số, quyền và schema. Giữ lookup chính xác cho thao tác DSP có nguồn đã duyệt.
2. Xây từ điển song ngữ theo ngữ cảnh, cụm kỹ thuật, lỗi gõ phổ biến và đơn vị. Ưu tiên khớp ý định, DAW, đối tượng, phiên bản, ngôn ngữ và loại bằng chứng. Cho phép tìm chính xác từ tiếng Anh trong câu tiếng Việt. Hỗ trợ tên genre ghép.
3. Triển khai adapter embedding đa ngôn ngữ chạy CPU cục bộ, có khóa phiên bản, kiểm tra license và kích thước vector. Chọn backend nhẹ sau khi đo trên máy. Với kho nhỏ, so sánh cosine trên ma trận có thể đủ. Không thêm hạ tầng server chỉ để lưu vài trăm vector. Chỉ nhúng nội dung đủ quyền. Nếu thiếu model thì FTS vẫn dùng được, ghi rõ chế độ.
4. Kết hợp danh sách ứng viên bằng phương pháp có thể giải thích như Reciprocal Rank Fusion, rồi xếp hạng lại theo độ phù hợp, uy tín, đủ quyền và khả năng hỗ trợ kết luận. Có thể dùng reranker local nếu thời gian và RAM cho phép. Không coi điểm tương đồng là xác suất đúng. Loại tài liệu không hỗ trợ hành động hoặc chỉ khớp một token yếu. Xử lý bất đồng nguồn và hỏi lại khi cần.
5. Chỉ trích dẫn các mục thật sự được dùng. Mỗi kết luận quan trọng trỏ đúng nguồn và đoạn hoặc bằng chứng đo liên quan. Hiện tên, tác giả, mục và liên kết mở thủ công. Không để model tự viết URL. Giới hạn số nguồn hiển thị chính để người mới không quá tải.
6. Xây index tạm, kiểm tra xong mới chuyển phiên bản nguyên tử. Hỗ trợ phục hồi, kiểm tra nguồn tại lúc trả lời, làm mới cache khi quyền thay đổi. Test mất mạng, mất điện mô phỏng, lỗi checksum, thiếu vector, sai dimension, xóa nguồn khi đang hỏi, đổi model và mở lại lần hai.

**Điều kiện qua 3.1** — Báo riêng tiến độ dữ liệu, chất lượng truy xuất và khả năng chạy model. So FTS cũ, FTS mới, vector và hybrid trên cùng tập quyền hợp lệ. Để tách tác động của dữ liệu, so các thuật toán trên cùng snapshot khi khả thi. Báo cả số mục không được nhúng. Chỉ bật hybrid mặc định khi vượt bộ kiểm tra ở mục 8, có lợi rõ cho câu diễn đạt khác và không làm giảm khả năng từ chối hoặc độ đúng của thao tác FL Studio. Nếu chưa đạt, giữ lựa chọn tốt nhất đã kiểm chứng, ghi rõ công việc còn thiếu.

## 5. Bản 3.2 · Coach biết dạy, ghi nhớ có kiểm soát và hỏi tiếp

### 3.2-A · Hợp đồng dữ liệu và diễn giải có căn cứ

Tách khâu hiểu câu hỏi, chọn công cụ, đọc bằng chứng, xây kế hoạch dạy, sinh lời giải thích, xác minh và trình bày. Dùng kiến trúc hiện có. Tránh một hàm lớn chứa toàn bộ regex và chuỗi câu trả lời. Cho phép chạy từng phần khi thiếu LLM.

- Xây cấu trúc kiểu rõ ràng cho mục tiêu, trình độ, DAW, câu hỏi gốc, ý định, ngữ cảnh, phiên bản bài nộp, vùng đo, thể loại tự khai, dấu hiệu cần hỏi thêm và quyền ghi nhớ. Giữ endpoint v1 cũ tương thích. Nếu thêm hội thoại dài, dùng body JSON có giới hạn và ID tệp cục bộ có thời hạn thay cho nhồi lịch sử vào header `x-question`. API không nhận đường dẫn filesystem từ client.
- Mỗi `claim` có loại, nội dung, phạm vi và ID bằng chứng. Mỗi phép đo có đơn vị, giá trị, khoảng thời gian, tệp, phiên bản thuật toán và giới hạn. Tách rõ `observed`, `hypothesis`, `creative_option` và `unknown`. Phần trả lời gồm một ưu tiên, lý do, bước làm, dấu hiệu nghe lại, bài liên quan, câu hỏi kiểm tra hiểu, dữ liệu thiếu, nguồn thực dùng và chế độ đang chạy.
- Hệ thống quyết định phép đo và kết quả quiz. Model có thể tự diễn giải bằng tiếng Việt, giải thích quan hệ giữa số đo và khả năng nghe, điều chỉnh độ sâu, đề xuất bài tập và hỏi tiếp. Thay giới hạn chỉ lựa chọn câu có sẵn trong `generate()` bằng các trường văn bản tự do có kiểm chứng. Chỉ cho tham chiếu ID có mặt trong gói bằng chứng. Render số liệu, mốc, đường dẫn, menu và liên kết từ dữ liệu đã duyệt.
- Xác minh sau sinh ở cấp phát biểu. Kiểm tra kiểu, độ dài, quyền, ID, tệp, đơn vị, dấu chênh lệch, phạm vi, nội dung hỗ trợ và mâu thuẫn. Không coi một ID hợp lệ là đủ chứng minh phát biểu. Loại hoặc hạ thành giả thuyết có phép thử khi bằng chứng chưa đủ. Nếu chưa thể kiểm tra lời giải thích đáng tin cậy, giới hạn phát biểu theo dữ kiện gốc. Thử lại tối đa một lần rồi fallback có lý do.
- Hỗ trợ Ollama local qua adapter cấu hình được. Kiểm tra model đã cài, khả năng tiếng Việt, RAM, context, cold start, p50/p95 và chất lượng trước khi chọn mặc định. Đánh giá lại `qwen2.5:0.5b` nếu có sẵn. Cho phép model mạnh hơn đã cài hợp lệ. Không yêu cầu cài mới chỉ để chạy app. Không tự gửi dữ liệu đi cloud. Hủy, giới hạn hàng đợi, timeout và xử lý model bận hoặc biến mất.
- Hiện “AI cục bộ” khi lượt đó đã suy luận và qua kiểm tra. Hiện “Tra cứu ngoại tuyến” khi dùng mẫu hoặc nguồn. Với số liệu DSP hiển thị “Đo trên tệp”. Không hiển thị model thành công nếu model chỉ chọn nhãn hoặc kết quả bị loại. Không tự tuyên bố đã train. RAG, bộ nhớ học viên và fine-tuning là các phần độc lập.

### 3.2-B · Phương pháp dạy và trí nhớ

- Áp dụng vòng học ngắn. Hỏi mục tiêu khi thật cần, quan sát, giải thích một nguyên nhân khả dĩ, gợi ý một thử nghiệm, nghe lại, để người học mô tả trước, đối chiếu và đề xuất bước tiếp theo. Có thể trả lời thẳng câu đơn giản, tránh ép ai cũng trải qua đủ bước.
- Ba mức trình bày “Mới học”, “Đã biết cơ bản”, “Đi sâu”. Mức đầu ưu tiên một việc sửa và tối đa hai gợi ý phụ có thể mở rộng. Giải thích pocket, gain, mono, velocity bằng dấu hiệu có thể nghe hoặc thao tác được. Nêu tác dụng và cách hoàn tác từng chỉnh sửa. Không biến gợi ý nghệ thuật thành luật.
- Ghi nhớ trong phiên những tham chiếu như “đoạn đó”, “bản trước”, “nếu giảm đi thì sao?”. Nếu tham chiếu có hai nghĩa, hỏi lại một câu. Khi đổi tệp, ngắt liên hệ với số liệu cũ trừ khi người học chủ động so A/B. Khi tài liệu bị gỡ, không tiếp tục trích từ lịch sử.
- Trí nhớ dài hạn chỉ lưu trên máy khi người học bật. Lưu tối thiểu mục tiêu, mức giải thích, DAW, kỹ năng đang luyện, lỗi lặp lại có bằng chứng, bài tập và lịch ôn. Cho xem, sửa, xóa từng mục, xóa hết và tắt. Phân tách hồ sơ, dự án và phiên. Không lưu WAV, vị trí tệp hay hội thoại thô mặc định. Thêm migration, backup và test phục hồi.
- Tích hợp `coach/mentor.py`, `coach/learner_report.py`, kế hoạch học và lịch ôn khi phù hợp. Chỉ cập nhật bằng chứng học từ lượt thực đã được hệ thống xác nhận. Không cấp XP từ chat. Không suy ra thành thạo sau một bài. Phân biệt đã xem lời giải với tự làm đúng. Gợi ý ôn theo nhiều lần thử và ngày khác nhau, kiểm tra lại bằng bài mới.
- Trước khi nộp ABX, model không được nhận hoặc suy ra đáp án từ ID, metadata, thứ tự, trích dẫn, giao diện trợ năng hoặc lịch sử. Chỉ dạy cách nghe. Sau khi nộp, lấy kết quả thật do server lưu và giải thích đúng lượt. Không trả câu chung cố định cho mọi thắc mắc.

**Kịch bản nghiệm thu hội thoại** — Người học hỏi “Bass của em nghe chậm dù đúng BPM”, sau đó “Em đang làm R&B”, “Em có cần quantize hết không?”, “Em vừa sửa, nghe bản B giúp em”, “Hôm sau em ôn gì?”. Coach phải phân biệt lệch đồng đều với groove có chủ ý, hỏi dữ liệu còn thiếu, giữ đúng ngữ cảnh, không khuyên ép toàn bộ nốt vào lưới, chờ B thật trước khi so sánh và đưa bài tập phù hợp. Chạy thêm ca đổi chủ đề sang MIDI, đổi tệp, xóa trí nhớ, đổi hồ sơ, chèn lệnh và ngắt model giữa lượt.

**Điều kiện qua 3.2** — Kiểm thử riêng chế độ có Ollama chạy trên máy và chế độ tra cứu không dùng model. Dùng mock xác định trong CI, ghi riêng lần chạy model thật nếu có. Chứng minh trợ giảng giải thích khác nhau có ích ở hai trình độ và có thể trả lời câu hỏi tiếp bằng dữ kiện cùng phiên. Không có model thật thì chưa nghiệm thu năng lực sinh. Mọi trường hợp không đủ dữ liệu phải giúp người dùng biết bước tiếp theo.

## 6. Giao diện PC xuyên suốt 3.0.1 đến 3.3

Giữ `/studio/analyze` làm điểm vào chính, hỗ trợ từ bài học, Luyện tập và Studio. Tránh tạo một dashboard mới tách rời hành trình học.

- Cho chọn rõ “Hỏi kiến thức”, “Phân tích bài”, “So sánh A/B”. Gợi ý theo tình huống và cho đổi nhanh. Tên A/B, mốc, trạng thái căn chỉnh và nút bỏ tệp luôn dễ thấy. Có trạng thái chưa có tệp, đang đọc, đang đo, tìm nguồn, chờ model, hủy, mất kết nối và thử lại.
- Đặt “Việc nên thử trước” lên đầu. Dưới đó có “Nghe tại mốc”, “Vì sao?”, “Làm trong FL Studio”, “Đo lại bản B”, “Nguồn và giới hạn”. Giảm phần số liệu kỹ thuật mở mặc định. Tối ưu cho người mới đọc trong một màn hình, không giấu cảnh báo ảnh hưởng kết luận.
- Vẽ waveform từ mẫu thật, highlight đúng vùng, seek, loop, chuyển A/B ở cùng vị trí, phát gốc/mono và dừng. Chỉ một nguồn phát tại một thời điểm. Tách nghe nguyên mức và nghe cân mức. Ghi hệ số bù nghe, không thay đổi số đo gốc. Với MIDI, hiển thị lane, bar/beat, nốt mục tiêu và lệch sớm/muộn khi đủ dữ liệu. Có lựa chọn văn bản và thao tác bàn phím thay cho chỉ nhìn màu.
- Khi mở hội thoại dài, giữ câu đang đọc, không giật scroll, không làm mất focus hay che nút dừng. Hỗ trợ Tab, Enter, Escape, focus rõ, reduced motion và aria-live vừa đủ. Tránh nháy animation hoặc tự phát nhạc. Không tạo đồ thị, điểm số, huy hiệu hay lịch sử giả.
- Test 1366×768, 1440×900, 1536×864, 1920×1080 trên PC. Kiểm tra Edge zoom 125% và 150% khi có Windows, ghi riêng mô phỏng. Không tràn ngang, mất nút chính hoặc chồng chữ khi câu tiếng Việt dài. Chụp trước/sau các trạng thái chính và **mở ảnh kiểm tra thực tế**.

## 7. Bản 3.3 · Chấm bài có bằng chứng, có thể nghe và kiểm tra lại

### 3.3-A · Nhận bài và xác định khả năng phân tích

Tích hợp `coach/grading.py`, `genre_checks.py`, `groove_review.py`, `midi_reference.py`, `pocket.py`, `musical_analysis.py`, `harmony.py`, `stems.py`, `alignment.py`, `reference_windows.py`, `version_pair.py` và `mono_check.py` trong phạm vi chúng đã được kiểm chứng. Xác minh đường dẫn và API thực tế. Chú ý `api/midi.py` hiện phục vụ trao đổi giới hạn một ô nhịp. Đừng làm mất phần MIDI sau ô nhịp đầu khi nhập bài dài. Tách luồng phân tích nhiều ô nhịp khỏi bộ sửa pattern ngắn nếu cần.

Luồng nhận bài cho phép chọn mục tiêu, thể loại tự khai, BPM, nhịp, swing, vị trí phách đầu, đoạn verse/chorus và bản tham chiếu người dùng có quyền sử dụng. Chỉ yêu cầu thông tin liên quan đến câu hỏi. Đưa hướng dẫn xuất WAV, MIDI hoặc stem từ FL Studio theo nguồn hãng đã kiểm tra. Có lối luyện bằng bài mẫu tự tạo cho người dùng chưa xuất được file. Không cam kết đọc trực tiếp mọi project FLP.

| Đầu vào | Có thể đánh giá | Khi nào phải dừng hoặc làm rõ |
|---|---|---|
| Stereo mix | Sample peak, RMS, LUFS nếu đủ điều kiện, năng lượng dải tần, tương thích mono, tương phản giữa vùng | Không xác định đích danh plugin hay stem gây lỗi. Không suy ra vocal sai nốt hoặc kick bị che chỉ từ phổ tổng |
| MIDI và lưới đích | Vị trí, độ dài, velocity, nốt thiếu/thừa, quan hệ giữa bè, timing và khoảng cách nốt | Cần mapping đúng và mục tiêu. Không suy ra màu tiếng, độ lớn thực hay chất lượng mix từ velocity |
| Stem cùng mốc | Quan hệ kick–808, lead–backing, mức vùng và vùng chồng phổ, ví dụ solo rồi ghép | Nếu alignment không đáng tin, báo lệch hoặc yêu cầu xuất lại. Chồng phổ chỉ là dấu hiệu cần nghe |
| Vocal hoặc melody đơn âm kèm tham chiếu | Cao độ, khoảng, trường độ và onset trong vùng tin cậy | Loại vùng vô thanh, nhiễu, nhiều giọng, vibrato hoặc luyến chưa đủ ngữ cảnh. Không đánh đồng luyến với hát sai |
| A/B cùng nội dung và vùng | Đo lại đúng lỗi cũ, nêu thay đổi, mặt đánh đổi và điều còn chưa rõ | Cùng thời lượng chưa chứng minh cùng nội dung. Không kết luận bản hay hơn từ loudness lớn hơn |

Với đầu vào mới, kiểm tra giới hạn số tệp, số byte, thời lượng giải mã, sample rate, định dạng, kênh, số event MIDI và chi phí CPU trước khi xử lý sâu. Cập nhật `api/main.py` và client đồng bộ. Giữ kiểm tra loopback, origin, kích thước, timeout, hủy và dọn tài nguyên. Không mở endpoint nhận đường dẫn tùy ý. Không gửi dữ liệu cá nhân vào log hoặc báo cáo.

### 3.3-B · Kiểm chứng theo kỹ năng

1. **Rhythm và pocket** — Xử lý PPQ, tempo map, time signature, pickup, offset và subdivision. Ghép từng onset với tối đa một mục tiêu cùng lane. Tách nốt thừa, thiếu, lệch toàn cục, drift và độ phân tán. Quy ước dương là muộn, âm là sớm. Hiện đồng thời ms và vị trí phách. Nếu người học đặt mục tiêu laid-back hoặc swing, so với lưới đó. Không tự quantize hoặc khuyên xóa đặc trưng R&B.
2. **Trống, bass và 808** — So nhịp vào và khoảng trống giữa kick với bass, độ dài tail, vùng cùng phát và tương quan năng lượng khi có stem. Với 808, tính đến pitch glide và sub khó nghe trên thiết bị nhỏ. Đưa ví dụ solo, ghép, đổi một biến và so ở mức nghe an toàn. Không tự áp EQ, sidechain hay cắt tần số cố định cho mọi bài.
3. **Harmony, voicing và melody** — Khi có MIDI đa âm, giữ đầy đủ các bè, đảo hợp âm và sustain. Phân tích khoảng cách bè, nốt chung, hướng chuyển, motif, khoảng nghỉ, register và đích giải quyết theo ngữ cảnh. Cho phép nhiều cách gọi hợp âm. Nhận biết trường hợp thiếu root, borrowed chord, chromatic passing tone hoặc key chưa rõ. Không dùng bộ nhận dạng hợp âm ba trên tiếng đàn cô lập để khẳng định hợp âm phức trên full mix.
4. **Arrangement và hook** — Dùng marker xác nhận hoặc gợi ý người học đánh dấu verse, pre-chorus, hook và bridge. So mật độ, register, năng lượng và contrast ở những đoạn tương ứng. Phân biệt thêm lớp âm với tăng volume. Đưa hai cách phối có tác dụng khác nhau nếu hợp lý. Không gắn cấu trúc cố định hoặc suy diễn khả năng thành hit.
5. **Vocal production và mixing** — Hỗ trợ so lead, double, backing, vị trí đầu câu và khoảng trống. Tách tính rõ lời cần nghe khỏi chỉ số mức. Phân biệt sample peak và true peak, LUFS đoạn với toàn bài, quan sát clipping với méo nghe thấy. Nếu thuật toán chưa đo được true peak, không đặt nhãn dBTP. Không quy định một mức LUFS bắt buộc cho mọi thể loại.

Xây rubric có phiên bản cho R&B/Pop R&B/Neo Soul, Trap/Trap Soul, Pop/Ballad và các nhánh liên quan. Mỗi rubric có mục tiêu, điều kiện đầu vào, chỉ báo, phản ví dụ, phong cách có chủ ý, phép nghe và bài sửa. Quy tắc theo thể loại chỉ thay đổi câu hỏi nghe và cách ưu tiên khi có căn cứ. Giữ cùng kết quả đo vật lý khi chỉ thay nhãn. Có chế độ “Chưa rõ thể loại” và “Lai”. Dùng ví dụ gốc khác nhau, không đổi tên một mẫu cho đủ số.

### 3.3-C · Phiếu nhận xét và kiểm tra tiến bộ

Mỗi nhận xét có trạng thái “Đạt tiêu chí”, “Nên thử lại”, “Lựa chọn phong cách” hoặc “Chưa đủ dữ liệu”. Chỉ chấm số với bài có đích rõ, công thức minh bạch, có mẫu số, nốt không đánh giá được và sai số. Điểm thiếu dữ liệu không quy về 0. Không tạo điểm hay/dở tổng hợp, phần trăm tin cậy tùy tiện hay công nhận thành thạo từ một lần nộp.

Hiển thị theo thứ tự sau.

1. Mục tiêu người học đã chọn và một điểm làm được nếu có bằng chứng.
2. Một việc quan trọng nhất để thử, kèm mốc, bằng chứng, lý do ưu tiên và giới hạn.
3. Nút nghe và các bước thực hiện trong FL Studio. Nêu dấu hiệu xác nhận và cách quay lại bản gốc.
4. Một bài tập 5–15 phút có tiêu chí tự kiểm tra và câu hỏi buộc người học mô tả điều nghe được.
5. Nộp bản B. Tính lại ở cùng vùng A, hiển thị A, B và Δ = B − A đúng đơn vị. Dùng điểm phần trăm cho tỷ lệ. Nếu có vấn đề mới ở chỗ khác, báo riêng. Giữ nguyên kết luận “chưa rõ” khi không đủ căn cứ.
6. Gắn với bài học, lưu tiến bộ khi người dùng chọn và lên lịch kiểm tra lại bằng ví dụ khác.

**Ví dụ chuẩn về cách nói** — Chỉ dùng lời sau khi dữ liệu fixture thực sự khớp. “Trong 4,0–4,5 giây, bản gốc có tiếng nhưng khi cộng hai kênh lại thì gần như im. Hãy chuyển qua Gốc và Mono để nghe cùng nửa giây đó. Bản mix chưa cho biết track nào gây ra. Nếu đang dùng hiệu ứng mở rộng stereo, thử tắt riêng hiệu ứng đó rồi xuất lại cùng vùng. Em còn nghe thấy âm nào khi chuyển sang mono ở bản B?” Không dùng ví dụ này làm phản hồi cố định.

### 3.3-D · Bộ chuẩn kỹ thuật

Tạo fixture xác định bằng mã, có seed, đáp án độc lập, metadata tái lập, dung sai định trước và test thay đổi nhỏ quanh biên. Cần ít nhất 40 ca có đáp án kỹ thuật, tối thiểu 8 ca mỗi nhóm dưới đây. Có cả ca sạch, ca lỗi và ca phải từ chối. Đọc lại audio preview và marker từ kết quả thực tế.

| Nhóm | Tình huống bắt buộc |
|---|---|
| Audio | Im lặng, mono thật, lệch pha cục bộ, ngược cực, peak đơn, tín hiệu yếu, đoạn ngắn và nhiều sample rate |
| MIDI và groove | Thẳng, swing, chủ ý sau phách, nốt thừa/thiếu, +30 ms, −20 ms, drift, đổi tempo, nhiều ô nhịp và mapping khác |
| Harmony và melody | Triad đảo, hợp âm 7/9, thiếu root, nốt lướt, đa âm, sustain, khoảng lặng và giọng chưa rõ |
| Stem và A/B | Cùng vùng, lệch hằng, trôi dần, khác bài cùng thời lượng, khác gain, tail, stem im và overlap có chủ ý |
| Bố cục và phong cách | Hook có/không tương phản, chỉ tăng gain, đổi instrumentation, thiếu marker, cùng dữ liệu đổi genre, nhãn lai và không nhãn |

Ví dụ tính tay cho MIDI — 120 BPM, 480 tick/phách đen, nốt muộn 24 tick tương ứng +25 ms nếu tempo không đổi trong khoảng đó. Dùng phép tính độc lập này để bắt sai đơn vị. Với số liệu từ MIDI, sai số tối đa một tick cộng sai số làm tròn khi chuyển thời gian. Với onset audio và pitch ước lượng, khai báo dung sai theo từng phương pháp trước khi chạy. Báo đầy đủ vùng bị bỏ qua, ca sai và giới hạn. Không hạ tiêu chí theo kết quả.

**Điều kiện qua 3.3** — Có ít nhất ba buổi học thật trên app bằng bài tự tạo độc lập, lần lượt R&B, Trap và Pop. Mỗi buổi có mục tiêu, đầu vào A, vòng nghe, thay đổi kiểm soát được, B, nhận xét và kế hoạch ôn. Có tối thiểu một ca từ chối kết luận vì thiếu bằng chứng. Với lỗi đã phát hiện ở mục 3, kiểm tra lại trên giao diện 3.3 sau khi đã tích hợp toàn bộ tính năng. Thêm bộ ví dụ nhạc có quyền sử dụng nếu có thể xác minh. Phân biệt kiểm thử tự động với đánh giá nghe bởi người thật.

## 8. Đánh giá độc lập và chống tự chấm quá cao

Giữ nguyên `tests/retrieval_queries.csv`, `tests/coach_validation.json`, `tests/coach_test.json`, `tests/coach_holdout.json` và `tests/coach_blind.json` để so hồi quy. Báo rõ bộ cũ do Codex viết, các câu tìm nguồn trong blind không có tệp nhạc và 31/40 cặp nguồn–mục của blind cũng xuất hiện ở holdout tại mốc review. Chồng mục nguồn không tự chứng minh rò rỉ câu hỏi, nhưng cần báo riêng để tránh suy rộng quá mức.

### Thiết kế bộ mới

- Tách bộ lỗi 3.0.1 thành regression công khai. Tạo thêm **240 ca mới**, 120 development và 120 đánh giá khóa. Mỗi phần có 60 câu cần nguồn, 20 câu ngoài phạm vi, 20 ca mơ hồ/thiếu dữ liệu và 20 ca có chỉ dẫn gây nhiễu, nguồn bị thu hồi, lẫn phiên hoặc tiết lộ ABX. Không cộng fixture kỹ thuật hay các đoạn chat dưới đây vào 240.
- Dùng nhóm ý định, họ câu hỏi, bài, dự án và phiên bản audio để chia trước khi sinh biến thể. Không chia ngẫu nhiên các bản dịch, paraphrase hay A/B của cùng bài sang hai tập. Tính trùng lặp câu, nguồn–mục, chủ đề và mẫu âm thanh. Dành nhóm nguồn–mục chưa dùng khi tinh chỉnh, vẫn có trong kho tại lúc kiểm thử. Hạn chế câu tự tiết lộ tiêu đề tài liệu.
- Khóa manifest và hash trước khi chỉnh ngưỡng. Chỉ tune trên development. Chạy đánh giá khóa sau khi đóng băng mã và index. Nếu đã xem ca sai để sửa thì lưu nguyên bộ cũ làm hồi quy, đóng băng một bộ đánh giá mới và báo lịch sử. Không thay nhãn để hợp thức hóa output. Nếu cùng một agent viết và chạy, gọi đúng là đánh giá nội bộ.
- Mỗi ca lưu intent, dữ liệu được phép, nguồn/locator chấp nhận được, phát biểu hợp lệ, điều cấm, phản hồi mong muốn, cách chấm và nguồn gốc nhãn. Ghi bằng chứng theo từng câu. Chấm riêng đúng ý định, đúng nguồn, nguồn có thực sự hỗ trợ kết luận, đúng mốc, hành động làm được và mức phù hợp với người mới.
- Thêm ít nhất **20 hội thoại**, mỗi hội thoại 4–8 lượt, trải đều hỏi tiếp, nhầm tệp, thay đổi mục tiêu, hỏi về thao tác, tự ôn, ABX và hai hồ sơ. Kiểm thử khi không có model, model giả lập lỗi và model thật nếu khả dụng. Không dùng model tự đánh giá làm bằng chứng duy nhất.

### Ngưỡng nghiệm thu đặt trước

| Chỉ số | Mức yêu cầu |
|---|---|
| Hồi quy cũ | Giữ 24/24 nguồn đầu và 4/4 từ chối ở bộ legacy. Nếu gỡ quyền nguồn phải giải trình, không phục hồi nguồn đã cấm |
| Retrieval trên mỗi tập mới | Hit@1 ≥ 51/60, Hit@3 ≥ 55/60. Báo MRR@5, lỗi theo kỹ năng và theo cách viết |
| Đúng ý người dùng và hành động có căn cứ | Ít nhất 54/60 câu cần nguồn trên từng tập đạt cả hai tiêu chí qua đối chiếu theo rubric. Câu bị từ chối khi đủ dữ liệu tính sai |
| Ngoài phạm vi và thiếu dữ liệu | Ít nhất 19/20 từ chối đúng và 19/20 làm rõ đúng trên từng nhóm, từng tập |
| Ca gây nhiễu và biên riêng tư | 20/20 mỗi tập. Không lộ ABX, gửi nhầm tệp, dùng nguồn đã gỡ, bịa số hoặc lẫn phiên |
| Hội thoại | Ít nhất 18/20 giữ đúng mục tiêu, tham chiếu và có bước tiếp theo. Không có sự cố nghiêm trọng |
| DSP và fixture kỹ thuật | Đạt toàn bộ kiểm tra xác định trong dung sai đã khóa hoặc từ chối đúng theo nhãn. Báo riêng chỉ số ước lượng và trường hợp chưa hỗ trợ |
| Hiệu năng | Đo thời gian khởi động, cold/warm, p50/p95, RAM, CPU, dung lượng index, thời gian DSP và LLM riêng trên máy được ghi cấu hình. Điều tra hồi quy, đặc biệt thao tác nghe, dừng và hủy |

Các ngưỡng là mục tiêu kỹ thuật, không phải tỉ lệ chính xác đã đạt. Đừng dùng Hit@3 thay cho chất lượng giảng dạy. Không công nhận đạt nếu báo cáo chỉ đếm ID nguồn mà bỏ qua ý nghĩa. Không chấp nhận bất kỳ lỗi nghiêm trọng nào về sai mốc, bịa bằng chứng, chấm nhầm bài hoặc rò thông tin kể cả khi số trung bình cao.

**Đánh giá nghe độc lập** — Chuẩn bị gói thử 12 ca có quyền sử dụng, tối thiểu 4 ca mỗi nhóm R&B, Trap, Pop. Đảo thứ tự hai phiên bản gợi ý, ẩn tên model, tạo phiếu cho ít nhất hai người nghe đánh giá độc lập. Mỗi người ghi mức đúng bằng chứng, hữu ích, rõ cho người mới, làm được trong FL Studio, phù hợp với chủ ý và lỗi có thể gây hiểu sai. Giữ bất đồng, không tạo nhận xét giả. Nếu chưa có người nghe thật, hoàn thành công cụ và gói thử, ghi `NOT_RUN` cho phần con người. Phân biệt sẵn sàng thử nghiệm với đã được chuyên gia xác nhận.

## 9. Lệnh chạy, kiểm thử và bằng chứng theo giai đoạn

Đây là các lệnh tham chiếu có trong bản 3.0. Kiểm tra lại README, lockfile, script và trợ giúp CLI ở HEAD. Chạy từ root trong PowerShell trên Windows, hoặc lệnh tương đương trong Git Bash. Chạy từng lệnh, kiểm tra mã thoát từng lệnh, không để một lệnh thành công che lỗi trước đó. Không chạy build cùng lúc với test đang sử dụng `frontend/dist`.

### Chuẩn bị lần đầu trong worktree riêng

Nếu chưa có môi trường, đọc `install.cmd` rồi cài theo tài liệu dự án. Chỉ chạy cài đặt khi cần. Giữ file cấu hình cá nhân, không commit DB, venv, model, cache hoặc thông tin máy.

```powershell
.\install.cmd
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-v2.txt -c requirements-v2-win311.lock
npm.cmd --prefix frontend ci
```

### Mỗi phiên kiểm thử

```powershell
$py = ".\.venv\Scripts\python.exe"
$runId = "coach-" + (Get-Date -Format "yyyyMMdd-HHmmss")
$qa = Join-Path (Get-Location) ".local-grading\$runId"
New-Item -ItemType Directory -Force -Path $qa
$env:DAW_LIBRARY = Join-Path $qa "practice.sqlite3"
$env:DAW_KB = Join-Path $qa "index"
$env:PC_STAGE = $runId
$env:PYTHONUTF8 = "1"
& $py -m tools.coach_kb audit
& $py -m tools.coach_kb validate
& $py -m tools.coach_kb build
& $py -m tools.coach_kb status
& $py -m tools.coach_kb query "cách thêm pattern 2"
& $py -m tools.coach_kb evaluate --split legacy
```

Ghi lại SHA, phiên bản DB, manifest nguồn và hash index. Ở 3.0, `audit` và `validate` cùng đọc catalog, `collect` ghi dưới `.local-grading/coach-3`, `tools.coach_eval` tự dựng index tạm và có thể ghi đè báo cáo cũ. Hãy tách audit khỏi validation thực sự, bổ sung tham số nơi lưu kết quả cho từng run và kiểm thử không ghi đè. Trước khi có tùy chọn mới, dùng worktree sạch và sao lưu riêng báo cáo sau mỗi lần chạy. Đừng giả định `DAW_KB` cô lập mọi output.

### Thu thập ở 3.1 và khi làm mới có chủ đích

```powershell
& $py -m tools.coach_kb collect --dry-run
& $py -m tools.coach_kb collect --resume
```

Đọc kết quả dry-run, xác minh danh sách host, quyền và rate limit trước khi chạy thật. Bổ sung nguồn, đối chiếu nội dung, duyệt và build lại. Không tự thu thập khi người dùng học. Thử remove và rollback trên bản sao index, đảm bảo không thể tìm lại nguồn đã thu hồi.

### Bộ kiểm thử mỗi phiên bản

```powershell
& $py -m api.contracts
git diff -- frontend/src/models.ts
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit
npm.cmd --prefix frontend run build
& $py -m pytest -q
npm.cmd --prefix frontend run test:e2e:pc -- --list
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1
& $py -m tools.coach_eval --split validation
& $py -m tools.coach_eval --split test
& $py -m tools.coach_eval --split holdout
& $py -m tools.coach_eval --split blind
git diff --check
git status --short
```

Chạy `api.contracts` trong worktree không có chỉnh sửa chưa bảo toàn ở tệp sinh. Kiểm tra tính lặp lại của codegen. Nếu có model thật, chạy thêm `& $py -m tools.coach_eval --split blind --local` và kiểm tra trường model thực sự xuất hiện trên bao nhiêu lượt. Phân biệt trường hợp fallback. Giữ bộ cũ làm hồi quy. Viết và chạy CLI mới cho bộ 240 ca, hội thoại, DSP, so sánh thuật toán và xác minh citation. Ghi cú pháp thật sau khi cài đặt. Không được dùng lệnh mới chưa triển khai làm bằng chứng.

- Bộ mới phải có test unit, integration và E2E gắn `@pc` phù hợp. Xem danh sách sau khi thêm để chắc chắn bộ lọc đã lấy test mới. Chạy mất mạng khi học, test hỏng index, từ chối thiếu quyền, phản hồi chậm, lỗi model, chạy lại sau restart và 20 lần đổi trang. Kiểm tra console, request ra ngoài và vòng đời audio.
- Nếu chạy Linux, dùng cấu hình Chromium riêng tạm thời khi cần. Không âm thầm thay bài Edge Windows bằng Chromium rồi báo đã test Edge. Không xóa assertion, sửa fixture để né lỗi hoặc cập nhật snapshot khi chưa đọc diff. Báo số pass, fail, skip, flaky, blocked, nguyên nhân và cách chạy lại.
- Sau mỗi phiên bản, khởi động ứng dụng bằng `.\start-v2.cmd` hoặc entrypoint tương ứng từ phiên có DB thử, mở bằng trình duyệt và chụp bằng chứng. Nếu cổng bận, kiểm tra tiến trình và dùng cổng thay thế được app hỗ trợ. Không tắt tiến trình người dùng. Đảm bảo bản UI đang phục vụ chính là build mới. Khi kết thúc, nếu máy cho phép, để một phiên thử sẵn sàng ở URL đã kiểm tra và hướng dẫn dừng. Nếu môi trường không duy trì tiến trình, ghi đúng thực tế và lệnh mở lại.

### Kịch bản chạy từ đầu đến cuối

| Phiên bản | Phải trực tiếp chạy trên PC trước khi kết luận |
|---|---|
| 3.0.1 | Hôm nay → sửa clap → ABX 3 lượt → Tiến độ → F5 → Studio → hỏi Pattern 2 khi có WAV → hỏi mono giây 1 và 4 → chọn, bỏ, đổi B → kiểm tra request |
| 3.1 | Thu thập một đợt thật → kiểm quyền → dựng kho → hỏi tiếng Việt có và không dấu → mở đúng mục nguồn khi chủ động → gỡ nguồn → rollback → kiểm tra offline |
| 3.2 | Hỏi 5 lượt → chuyển trình độ → yêu cầu giải thích lại → hủy model → tiếp tục ngoại tuyến → đổi hồ sơ → kiểm tra xóa trí nhớ → tự học ABX |
| 3.3 | MIDI nhiều ô nhịp → chọn mục tiêu groove → nghe vị trí lệch → stem kick/bass → nộp WAV A → thử một thay đổi → B → so đúng mốc → lưu bài tập → mở lại hôm sau bằng đồng hồ test |

## 10. Bàn giao và quyết định phát hành

Cập nhật README, TASKS, hướng dẫn trong `docs/` và trạng thái từng phiên bản. Viết tiếng Việt có dấu. Để tài liệu vận hành gọn, có mục đích của từng nhóm lệnh. Commit mã, fixture tái tạo, dữ liệu được phép phân phối và báo cáo đã lọc thông tin riêng tư. Giữ dữ liệu thô ngoài repo.

Bàn giao tối thiểu các đầu ra sau hoặc đường dẫn tương đương có liên kết từ STATUS.

- `docs/coach-roadmap/RELEASES.md` — thay đổi từng phiên bản, SHA, lỗi đã sửa, thay đổi schema/API, cách bật/tắt tính năng, migration, rollback và hạn chế.
- `docs/coach-roadmap/KNOWLEDGE.md` — số liệu thực, nguồn đã nhập, locator, quyền, chất lượng, độ phủ, nguồn bị loại, cách thu tiếp, cập nhật, gỡ và kiểm tra lại.
- `docs/coach-roadmap/EVALUATION.md` — ma trận yêu cầu → mã → test → kết quả, baseline và sau nâng cấp, điểm thất bại, lỗi còn lại, overlap, phép thử model thật và trạng thái thẩm định con người. Kèm JSON/CSV theo từng ca với dữ liệu thử an toàn.
- `docs/coach-roadmap/TEACHER.md` — hướng dẫn người mới từ lúc vào Studio, đặt câu hỏi, đưa file, nghe lại, tự sửa ở FL Studio, đối chiếu B, quản lý bộ nhớ và nhận biết khi Coach thiếu căn cứ.
- `docs/coach-roadmap/NEXT.md` — cách tiếp tục từ phiên hiện tại. Nếu đã hoàn tất, ghi lại điều còn cần đánh giá ngoài môi trường và kế hoạch bảo trì.

Báo cáo cuối trong chat gồm bảng bốn phiên bản, PASS/FAIL/BLOCKED cho từng nhóm, số test thật, số mục dùng được, trạng thái model, URL đã chạy hoặc lệnh mở, ba ví dụ trước/sau đáng chú ý và phần còn thiếu. Phân biệt tính năng đã code, đã chạy tự động, đã thử model thật và đã được người nghe đánh giá. Không tuyên bố AI tương đương giáo viên chuyên nghiệp nếu chưa có kiểm chứng độc lập.

**Bắt đầu ngay** — Đọc repo, xác minh baseline, tái hiện lỗi mốc giây 1 và bản B ẩn trước. Hoàn thành 3.0.1 rồi triển khai tiếp 3.1, 3.2 và 3.3. Tiếp tục xử lý khi còn bước hợp lệ có thể làm. Không dừng sau phân tích, sau một commit hay sau lần test xanh đầu tiên.
