 # DAW Learning 6.4.1 → 7.0 | Prompt triển khai cho Codex trên PC

## Chỉ thị bắt đầu

Bạn phụ trách triển khai sản phẩm DAW Learning trong VS Code. Đọc hết tài liệu này, kiểm tra dự án đang mở rồi **bắt đầu viết test và sửa mã ngay từ 6.4.1**. Tiếp tục qua 6.5, 6.6, 6.7, 6.8, 6.9 và 7.0. Trực tiếp chạy ứng dụng, biên soạn và nhập các lô dữ liệu hợp lệ, kiểm chứng kết quả, sửa hồi quy rồi bàn giao bằng tiếng Việt. Không dừng ở bản kế hoạch, bộ khung, dữ liệu mô phỏng hay sau mốc đầu.

**Đích sản phẩm** là một người mới có thể dùng tiếng Việt để tạo một đoạn nhạc, nghe ra một khác biệt, tự làm trong FL Studio, nộp MIDI/WAV, nhận một lời khuyên có căn cứ rồi nộp lại để thấy mình tiến bộ ở đâu.

**Đích dữ liệu** là 50.000 mẫu train độc nhất, đã duyệt, đủ quyền và dùng được với cấu hình mục tiêu. Dành riêng khoảng 6.250 dev và 6.250 test. **Ngân sách bên ngoài 0 đồng. Chưa thuê GPU, chưa chạy huấn luyện sản xuất.** Việc thiếu nguồn hoặc người thẩm định phải hiện thành số thiếu thực tế.

| Mốc | Kết quả người học hoặc người vận hành có thể kiểm tra |
|---|---|
| 6.4.1 | Sửa sáu lỗi tiếng Việt, ngăn hiểu sai ví dụ thể loại và báo sai mức sẵn sàng dữ liệu |
| 6.5 | Hội thoại nhiều lượt giữ đúng ý định, có thể sửa, hỏi lại và hoàn tác |
| 6.6 | Nghe, xem và thực hành sự khác nhau giữa R&B, Trap và Modern Pop |
| 6.7 | RAG đưa đúng nguồn cho từng nhận xét, biết từ chối khi thiếu bằng chứng |
| 6.8 | Giao bài → nộp → nhận xét → sửa trong FL Studio → nộp lại → ôn tập |
| 6.9 | Thu thập, thẩm định và đóng gói kho 50K, có sổ theo dõi phần còn thiếu |
| 7.0 | Kiểm định độc lập trên PC, quyết định phát hành và chuẩn bị cho bước huấn luyện sau này |

Khởi động kiểm kê, rà quyền, chuẩn bị phiếu và tìm nguồn của **6.9 ngay trong 6.4.1**. Chạy xen kẽ các lô nhẹ khi tài nguyên cho phép, chỉ một tiến trình ghi kho. Nếu chờ con người, tiếp tục phần độc lập và giữ phần phụ thuộc ở BLOCKED. Không tự ký, tự tạo danh tính hoặc chuyển kết quả thiếu thành PASS.

## 1. Bảo toàn dự án và thiết lập máy

- Repo [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning), nguồn `feature/daw-learning-6-teacher-pc`, bản đã đánh giá `611ce516daae2c6c469204a2b940f7da219ac74c`. Xác minh nhánh, remote, lịch sử, worktree, file chưa commit và tiến trình đang chạy. Tiếp tục trên hậu duệ phù hợp nếu đã có sửa mới. Tạo hoặc tiếp tục `feature/daw-learning-7-teacher-pc`. Khi nhánh lệch, đối chiếu diff và bảo toàn thay đổi của chủ dự án. Không reset, clean, ghi đè, force-push, merge, push hoặc công bố dữ liệu.
- Đọc `AGENTS.md`, `README.md`, `TASKS.md` và `docs/coach-roadmap/v6/`, nhất là NEXT, BUGS, DATA, SOURCES, REVIEW, QA-REPORT, TRAINER và GPU-READINESS. Đối chiếu với mã đang chạy. Tạo `docs/coach-roadmap/v7/`. Giữ API và định dạng cũ khi khả thi, có migration, sao lưu và đường quay lui nếu cần. Giữ DSP tách khỏi UI và Streamlit. Dùng hàm có kiểu, fixture xác định và bằng chứng có thể kiểm tra lại.
- PC Windows, VS Code, PowerShell, đường dẫn có khoảng trắng, Python 3.11, Node theo repo. Máy i5-12400F, RAM 32 GB, RTX 5060 khoảng 8 GB VRAM. Dùng môi trường app sẵn có, giữ riêng môi trường ML. Không tải lại trọng số lớn khi không cần. Ưu tiên CPU, một worker, Edge headless tắt tăng tốc GPU theo cấu hình dự án. Không chạy model lớn đồng thời với trình duyệt. Không tự thay driver, thiết lập màn hình, chế độ nguồn hoặc mở nhiều cửa sổ. Nếu mất hình hay reset driver, dừng tác vụ nặng do mình khởi tạo, ghi bằng chứng và tiếp tục kiểm tra nhẹ an toàn.
- Chỉ PC. Kiểm ở 1366×768 và 1920×1080, thêm mức phóng 125% cho các luồng chính. Bỏ qua mobile. Giữ phong cách tối dịu, bàn phím và trạng thái focus rõ, ưu tiên một thao tác tiếp theo. Giữ Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform, EQ Analyzer. Tránh dựng lại frontend ngoài phạm vi.
- Âm thanh, thư viện cá nhân, lịch sử, thông tin người duyệt và dữ liệu riêng ở máy. Không tự gửi file, đăng nhập tài khoản ngoài, mua dịch vụ, gọi API tính tiền hoặc đưa mẫu riêng vào Git. Luồng cốt lõi phải dùng được khi thiếu mạng, Ollama hoặc model. Giữ ý nghĩa của các cờ thử nghiệm.

### Khởi động an toàn

Chạy từ gốc repo. Kiểm tra môi trường và lệnh thật ở HEAD, ghi rõ nếu tên lệnh đã đổi. Dùng cửa sổ PowerShell riêng để biến môi trường chỉ có hiệu lực trong phiên.

```powershell
git status -sb
git log -3 --oneline
git worktree list
git remote -v
git merge-base --is-ancestor 611ce516daae2c6c469204a2b940f7da219ac74c HEAD
$py = '.venv/Scripts/python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$env:PC_WORKERS = '1'
$env:PYTHONHASHSEED = '0'
$env:DAW_RETRIEVAL = 'fts'
$env:DAW_FL_CONTROLS_PREVIEW = '0'
$env:DAW_OPEN_BROWSER = '0'
& $py --version
node --version
npm.cmd --version
```

Kiểm tra mã thoát ngay sau từng lệnh. Nếu kiểm tổ tiên trả khác 0, xác minh lịch sử và fetch nhánh nguồn khi có quyền truy cập. Không đổi nhánh mù quáng. Không đưa remote chứa thông tin xác thực vào báo cáo.

Nếu có `.corpus6/editorial.sqlite3`, xác nhận không có writer khác, tạo bản sao nhất quán bằng cơ chế backup SQLite của dự án, kiểm integrity và thử phục hồi trong thư mục tách biệt trước khi thay đổi. Sau đó kiểm kho và đường cơ sở.

```powershell
& $py -m tools.warehouse59 check
& $py -m tools.warehouse59 inventory
& $py -m tools.road40 6.1 before7 catalog,probe tools.gate61 audit
& $py -m tools.road40 6.4 before7 probe tools.readiness64 --base 4b --card 4090
```

Bản Windows trong NEXT ghi generation 3 và fingerprint `6b2f8e98116c01e8f89acdb9c61125f5afc0e694a476b04f3ca8edcae52fc36a`. Nếu khác, đối chiếu nhật ký lô, quyền và thu hồi. Kho dựng từ Git có thể thiếu registry hoặc phiếu riêng. Khi chưa có kho, làm theo DATA.md trong thư mục mới và ghi rõ phạm vi tái tạo. Không nhập lặp lô cũ vào kho thật, không xóa trạng thái mới để ép khớp fingerprint.

## 2. Quy trình bắt buộc mỗi mốc

1. Ghi mã lỗi, rủi ro, đầu vào, kết quả mong đợi và bằng chứng trước sửa. Viết test trượt trước khi sửa lỗi. Nếu mã mới hơn đã sửa, giữ test chứng minh và chuyển tiếp.
2. Triển khai từng phần có thể chạy. Chạy lại test đích, test liên quan, lint, typecheck, unit, build, `git diff --check` và luồng PC chịu ảnh hưởng. Chạy ứng dụng thực tế trong thư mục kiểm thử cô lập. Với mốc dữ liệu, kiểm cả đường đọc của app. Không mở DB thật bằng fixture.
3. Với từng lượt chạy, lưu lệnh, SHA Git, dấu vết mã thực bao gồm file mới, phiên bản môi trường, seed, digest nguồn và kho, model thật sự dùng, thời gian, số qua/trượt/bỏ qua, log đã lọc và bằng chứng UI. Giữ lần trượt đầu tiên. Phân biệt PASS, FAIL, BLOCKED và NOT_RUN. Thiếu test, không thu được test, hoặc lệnh chỉ xuất báo cáo chưa đủ để PASS.
4. Nếu hỏng, tìm nguyên nhân, sửa, chạy lại đến khi đạt trong phạm vi cho phép. Không xóa test, hạ ngưỡng, sửa đáp án chuẩn để khớp ứng dụng hay retry cho đến khi may mắn. Không đi tiếp trên phần phụ thuộc đang lỗi. Tiếp tục phần độc lập.
5. Cập nhật `TASKS.md` sau mỗi phần, `docs/coach-roadmap/v7/STATUS.md` và `NEXT.md` sau mỗi mốc. Commit cục bộ từng phần đã kiểm với file chọn rõ, bỏ qua dữ liệu và thay đổi không liên quan. Ghi lệnh tiếp tục, run ID, SHA, việc còn thiếu và cách rollback. Khi chuyển lượt chat, đọc lại trạng thái, xác minh HEAD và tiếp tục từ bước đầu chưa đạt.

## 3. Phiên bản 6.4.1 • Sửa ngay các lỗi đã tái hiện

### A. Phủ định và sửa thông số

Trong `/studio/analyze`, chọn FL Studio, tắt model cục bộ. Mỗi ca mở phiên mới bằng **“Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM”**. Giữ 4/4, R&B, 4 ô và mọi thuộc tính không được phép sửa.

| ID | Câu tiếp theo | Lỗi bản 611ce51 | Bắt buộc sau sửa |
|---|---|---|---|
| N01 | Đừng tăng lên 100 BPM, chỉ chuyển sang Mi thứ | Mi thứ 100 BPM | Mi thứ 88 BPM. Lượt nghe tiếp dài khoảng 10,909 giây |
| N02 | Giữ nguyên giọng, đừng chuyển sang Mi thứ | Mi thứ | Rê thứ 88 BPM |
| N03 | Đừng phát thử | Tạo hai mẫu và hai link MIDI | Không gọi renderer, không tạo clip hoặc link mới, không tự phát |
| N04 | Không giảm 5 bpm | 83 BPM | Giữ 88 BPM |
| N05 | Giảm đi 5 BPM | Hỏi tempo | Đúng 83 BPM |
| N06 | Không phải 88 BPM, ý mình là 95 BPM | Báo không tìm thấy nguồn | 95 BPM, Rê thứ. Lượt nghe tiếp dài khoảng 10,105 giây |

Đọc `coach/music_request.py`, `coach/decisions58.py`, `api/coaching.py`, `api/turn36.py`, `frontend/src/MixCoach.tsx` và `CoachPlayer.tsx` trong cùng thư mục. Sửa phạm vi mỗi mệnh đề trước khi hợp nhất trạng thái. Bảo vệ cả luồng model và fallback. Tránh danh sách câu khớp nguyên văn.

**Kiểm thử** cả sáu ca ở mức parser, API và Playwright. Kiểm tra câu trả lời, trạng thái sau lượt, lượt kế tiếp, số clip, link tải và sự kiện phát. Với clip được yêu cầu, đọc lại MIDI và WAV bằng trình đọc độc lập, kiểm nốt, tempo, số ô và thời lượng phần nhạc theo công thức `bars × 4 × 60 / BPM` cho 4/4. Khai báo sai số theo tick, sample và phần đuôi. Kiểm cả phản hồi cũ về muộn sau khi hủy lệnh. Giữ các ca đại từ “Em”, giọng Em, 4/4, đổi từ 88 sang 95, thêm 5 BPM, nhịp chưa hỗ trợ và R01–R13.

### B. Ngăn ví dụ gây hiểu nhầm

Tạo vòng gốc, yêu cầu nghe rồi thử riêng “Chuyển sang Trap” và “Chuyển sang Modern Pop”. Lưu so sánh thông số, sự kiện MIDI và PCM giải mã. Bản cũ trả cùng Dm → B♭ → F → C và cùng tệp theo từng bản A/B. Trước khi xong 6.6, ghi rõ “Ví dụ hòa âm chung, A/B chỉ so độ ngân”. Không gọi đây là minh họa riêng của từng thể loại. Giữ test xác nhận đổi nhãn đơn thuần không được tính là bài nghe phong cách.

### C. Sửa báo cáo sẵn sàng dữ liệu

Tái hiện `tools/readiness64.py` với 49.998 teaching, 1 intent, 1 review, mỗi task có 1 dev và 1 test, giả lập quyền và token hợp lệ trên fixture. Trước đây `DATA_50000_READY` có thể PASS dù dữ liệu quá lệch. Tách số lượng, chất lượng, độ phủ, độ độc lập, quyền và tokenizer. Trạng thái tổng hợp phải chặn ca này. Bảo toàn báo cáo lịch sử v6 và kiểm các điều kiện mới ở 6.9. Ghi riêng số thật đã đạt từng bước khi một bước sau bị chặn.

**Điều kiện qua 6.4.1** là toàn bộ ca trên có test khóa lỗi, các test cũ liên quan qua và kiểm kê dữ liệu ban đầu đã hoàn thành hoặc ghi rõ phần kho riêng chưa có.

## 4. Phiên bản 6.5 • Hiểu yêu cầu và nhớ ngữ cảnh

- Biểu diễn từng thao tác bằng trường đích, giá trị cũ, giá trị tuyệt đối hoặc độ thay đổi, phạm vi phủ định, phần cần giữ, bằng chứng từ câu người học và mức chắc chắn. Phân biệt yêu cầu sửa, giữ nguyên, sửa lời nói, giả định, giải thích, hỏi thao tác DAW, nghe thử, dừng phát và hoàn tác. Chỉ áp dụng một lần sau khi kiểm tra toàn bộ. Nếu còn hai cách hiểu ảnh hưởng đến bài, hỏi đúng một câu và giữ nguyên phiên bản trước.
- Hỗ trợ tiếng Việt có dấu, thiếu dấu, Anh–Việt, “hạ đi”, “tăng thêm”, “từ … qua …”, BPM viết sát số, tên giọng, dấu thăng giáng, tốc độ tương đối và câu có nhiều mệnh đề. Giữ nguyên câu gốc để phân biệt “đừng”, “dùng”, “đúng”, “ở” và “ô”. Xử lý riêng “không phải … mà …”, “được không?” và “đừng … chỉ …”. Từ chối ngoài biên hỗ trợ mà không tự làm tròn hoặc đổi giọng.
- Dùng revision ID ràng buộc hội thoại với lịch sử và clip. Cho hoàn tác thay đổi gần nhất. Đổi dự án, tạo phiên mới, tải lại, nhấn Enter hai lần hoặc chuyển bài không làm lẫn ngữ cảnh. Nhớ dài hạn theo hồ sơ khi người học đồng ý. Cho xem, sửa, xóa. Giữ riêng bản xem thử và bản đã lưu.
- Kiểm tra các luồng chéo. Ví dụ “giải thích vì sao ở 120 BPM nghe gấp” không sửa vòng, “giữ tempo, đổi sang Trap rồi cho nghe” chỉ phát bản vừa cập nhật, “đổi sang 3/4” phải nêu giới hạn nếu chưa hỗ trợ. “Tăng 5 rồi giảm 2 BPM” từ 88 cho 91 nếu chuỗi rõ. “Tăng 5 hay giảm 2” phải hỏi lại.

**Kiểm thử và điều kiện qua.** Tạo bộ phát triển mới tối thiểu 120 hội thoại, mỗi chuỗi 3–8 lượt, chia đều ca chuẩn và ca dễ nhầm, ghi đáp án trạng thái từng lượt trước khi chỉnh parser. Tách riêng các câu kiểm thử khỏi train. Báo số đúng trên tổng theo từng loại và toàn chuỗi, tỉ lệ hỏi lại đúng, đổi sai, phát sai, bỏ mất ngữ cảnh, p50/p95 độ trễ. Mục tiêu đề xuất ≥95% chuỗi đúng toàn bộ, 0 thao tác bị cấm ở bộ phủ định và 0 rò ngữ cảnh. Test hủy giữa chừng và mất mạng trên PC.

So sánh rule-only với chế độ có model khi model nhỏ đã có sẵn và an toàn. Ghi số lần thực sự gọi, đồng ý, sửa đúng, sửa sai, timeout và fallback. Trường hợp 136/136 trước đây do rule xử lý hết chỉ chứng minh khả năng của rule. Nếu không có model phù hợp, ghi NOT_RUN cho so sánh model và hoàn thành bản ngoại tuyến.

## 5. Phiên bản 6.6 • Dạy phong cách bằng âm thanh

Bám `api/turn36.py`, `coach/practice_score.py`, các bài nghe, Drum Pad và bộ phát sẵn có. Tách hai chế độ trên cùng màn hình.

1. **Nghe hòa âm.** Giữ A ngân dài và B ngắt sớm. Có thể dùng chung một vòng cho nhiều phong cách. Ghi rõ mục tiêu nghe.
2. **Nghe cách phối.** Truyền phong cách và biến thể từ hội thoại đến bộ tạo sự kiện, renderer, MIDI, Waveform và hướng dẫn. Cùng một bản nhạc trung gian phải sinh đúng cả phần nghe lẫn phần tải. Có nút chuyển A/B tại cùng vị trí, lặp vùng, nghe riêng lớp cần học và trở lại bản gốc.

Tạo tối thiểu ba bài đối chiếu có thể lặp cho **mỗi** nhóm R&B, Trap và Modern Pop. Bắt đầu bằng 4 ô Dm → B♭ → F → C ở 88 BPM. Dùng cùng nhịp, hòa âm nền, nhạc cụ và mức nghe khi so một yếu tố. Nêu ô, phách, chi tiết cần nghe, bước làm trong Piano roll hoặc Channel rack, cách tự so và trường hợp ngoại lệ.

| Nhóm | Thử nghiệm minh họa đầu tiên | Kiểm tra khách quan |
|---|---|---|
| R&B, Pop R&B, Neo-Soul | Giữ bass và nhịp, thay xếp bè để các nốt trên di chuyển ít hơn. Bài khác mới thêm nốt màu | So đường đi từng bè, nốt chung, âm vực và cao độ MIDI |
| Trap, melodic trap | Giữ kick, bass và âm sắc, thêm biến thể hi-hat ngắn cuối ô 4 | So vị trí, mật độ và khoảng cách onset trong vùng thay đổi |
| Modern Pop và Pop Ballad | Giữ nốt hợp âm, đổi hình tiết tấu đệm để làm rõ điểm vào hook | So onset, khoảng nghỉ, vị trí nhấn trước và sau hook |

Thêm bài ứng dụng cho Alternative R&B, V-Pop, C-Pop, K-Pop và giao thoa Pop R&B khi có cơ sở. Đây là các lựa chọn sản xuất có thể thử. Không phán bài sai thể loại vì thiếu một công thức. Dùng âm tự tổng hợp, MIDI nguyên tác hoặc tài sản có quyền rõ ràng. Tránh sao chép bài thương mại.

**Kiểm thử và điều kiện qua.** Render nhiều giọng, BPM và số ô gồm cả trường hợp bị giới hạn thời lượng. Đọc lại file MIDI, so nốt, velocity, tempo, kênh trống và phách. Đo waveform thật, vùng im lặng, clipping, lệch thời gian và chênh mức cảm nhận bằng phép đo phù hợp, nêu giới hạn khi clip quá ngắn. Hai mẫu chỉ khác tên, metadata, nhiễu hoặc tăng gain phải trượt nếu mục tiêu là đổi groove. Chứng minh đúng biến thay đổi, các biến giữ nguyên, A/B không bật chồng, không treo nốt, nút tải đúng lượt. Với bài nghe mù, ẩn đáp án đến khi chọn. Ghi riêng đánh giá kỹ thuật và đánh giá bởi người nghe có chuyên môn.

## 6. Phiên bản 6.7 • RAG có thể kiểm chứng

Bản 6.4 ghi nhận FTS5 trên bộ kín chung đạt Hit@1 128/150, Hit@3 140/150, MRR@5 0,8911. Khi lọc FL Studio lần lượt là 126/150, 139/150 và 0,8811. Bộ dev cũ gần bão hòa. Không dùng hai lần lọc cùng ngân hàng như hai tập độc lập.

1. Kiểm `coach/knowledge.py`, `coach/hybrid.py`, `tools/knowledge35.py`, `tools/check_retrieval35.py`, `tools/sources57.py` và `tools/registry60.py`. Chụp baseline FTS5, giữ nguyên lựa chọn ngoại tuyến. Xem lại 511 dòng metadata, ưu tiên vị trí hỏng, phiên bản thiếu và thao tác FL dễ sai. Kiểm tra lại phạm vi quyền trước khi lưu nội dung hoặc tạo embedding.
2. Lập bộ mở bổ sung tối thiểu 150 câu mới theo họ ý định. Có truy vấn tiếng Việt đời thường, thiếu dấu, thuật ngữ Anh, câu nhiều lượt, FL Studio trên Windows, hòa âm, groove, mix, master, nguồn mâu thuẫn và câu không đủ căn cứ. Gắn nguồn phù hợp và ca cần từ chối. Báo riêng mẫu số của phần tìm kiếm được và phần cần từ chối. Không tự đánh dấu nhãn do AI tạo là nhãn chuyên gia.
3. Phân tích lỗi trên dev theo lọc DAW, phiên bản, mục tiêu, từ đồng nghĩa, cắt đoạn, xếp hạng và thiếu nguồn. Thử từng thay đổi độc lập. Giữ ký hiệu nốt, dấu #, số chỉ nhịp, đơn vị và phủ định. Thử tìm kiếm lai hoặc xếp hạng lại trên CPU nếu có tài nguyên sẵn. So độ đúng, tốc độ, RAM và khả năng fallback trước khi chọn. Không viết đáp án theo ID câu.
4. Từng nhận xét phải cho biết căn cứ là phép đo trên bài, tài liệu, ví dụ tự soạn hay gợi ý thẩm mỹ. Tài liệu có tên, vị trí cụ thể, URL, phiên bản áp dụng và thời điểm kiểm. Tách thông tin đọc từ tài liệu khỏi chỉ thị điều khiển chương trình. Khi thiếu nguồn, nguồn bị gỡ hoặc chỉ dẫn khác phiên bản, nói rõ giới hạn, hỏi thêm hoặc đưa cách tự thử có thể hoàn tác. Thu hồi phải vô hiệu cả chỉ mục và cache liên quan.
5. Kiểm chứng nội dung với tài liệu chính thức Image-Line cho FL Studio, MIDI Association cho MIDI, tài liệu kỹ thuật gốc cho đo lường và giáo trình có tác giả rõ cho âm nhạc. Với quan điểm sáng tạo, ghi ngữ cảnh và cho lựa chọn khác. Không lấy sự phổ biến làm bằng chứng. Một đường dẫn hợp lệ chưa chứng minh câu trả lời được nguồn hỗ trợ.

**Kiểm thử và điều kiện qua.** Chạy dev chung, dev FL và bộ mở mới. Giữ ngưỡng từng bộ có thể so sánh **Hit@1 ≥85%, Hit@3 ≥92%, MRR@5 ≥0,90**. Ghi cả số đếm gốc, truy vấn chưa giải được, sai DAW, nguồn hết hiệu lực và độ trễ. Kiểm 0 trích dẫn bịa hoặc bị thu hồi trong các ca đã xác định. Lập phiếu kiểm chứng độc lập từng phát biểu, ưu tiên 35 bài, 24 câu FL cũ và các bài phong cách mới. Thiếu phiếu thì ghi BLOCKED về chuyên môn.

Không đọc ca kín để chỉnh hệ thống. Không chạy lại bộ kín cho ứng viên cũ. Chỉ dùng runner đánh giá được phép sau khi khóa ứng viên mới tại 7.0, mỗi cấu hình một lần. Nếu trượt, giữ nguyên kết quả và phát triển tiếp trên bộ mở.

## 7. Phiên bản 6.8 • Vòng học có nộp lại

Tích hợp vào `api/review.py`, `api/song38.py`, `api/practice.py`, `api/teaching.py`, `coach/studio_review.py` và các màn hình `FirstSong.tsx`, `StudioReview.tsx`, `ReviewBook.tsx`, `CoachMemory.tsx`. Ưu tiên tái sử dụng hợp đồng, lịch sử và cơ chế đồng ý hiện có.

### Luồng mẫu bắt buộc

1. Người học chọn “Làm đoạn Pop R&B 8 ô” và mức mới bắt đầu. Coach nêu một mục tiêu nghe được, ví dụ giữ phần clap ổn định theo mẫu thẳng đã chọn. Cho nghe mẫu, đếm nhịp, chỉ cách làm trên FL Studio PC và cách kiểm tra trước khi nộp.
2. Nhận MIDI hoặc WAV phù hợp. Ghi mục tiêu, BPM, nhịp, mốc bắt đầu, vùng phân tích, phiên bản rubric và độ tin cậy. Nếu thiếu dữ kiện, hỏi tối thiểu. Không suy ra chất lượng mix từ MIDI hoặc kết luận chắc chắn nốt và nhạc cụ riêng từ stereo mix.
3. Trả một điểm làm được, một ưu tiên sửa có bằng chứng nếu có, lý do nghe được, giới hạn, một hành động trong FL và cách kiểm tra lại. Gắn mốc ô/phách hoặc giây để bấm nghe vùng liên quan. Nếu chưa thấy lỗi, không bịa. Tách kết quả kỹ thuật khỏi lựa chọn nghệ thuật.
4. Lưu bản A khi được phép. Học viên sửa, nộp B, nghe A/B cùng đoạn và mức phù hợp. So với cùng mục tiêu, báo phần tốt lên, giữ nguyên, xấu đi hoặc chưa đủ cơ sở. Kiểm tra khác BPM, độ dài, offset, tempo map, bản phối và đơn vị trước khi so. Không so hai bản khác mục tiêu như cùng thang điểm.
5. Giao một bài biến thể cho lần sau, cho ôn lại và kiểm khả năng áp dụng ở bài khác. Lịch sử riêng theo hồ sơ và dự án. Không tăng XP hai lần khi retry, không công nhận thành thạo từ một lần nộp, không coi việc bỏ qua là hoàn thành. Khôi phục được sau reload và đóng ứng dụng giữa chừng.

### Bài kiểm tra có đáp án đo được

- Tạo MIDI nguyên tác 8 ô, 120 BPM, PPQ 480, 4/4, clap phách 2 và 4. Cho một nốt ở ô 3 phách 2 trễ 48 tick, tương đương 50 ms. Bản sửa còn 12 tick, tương đương 12,5 ms. Xác minh đúng nốt, mức giảm lệch tuyệt đối 37,5 ms và không gán cả bản nhạc bị trễ. Thử thêm groove chủ ý để tránh chấm sai khi bài cho phép đánh sau phách.
- Với WAV tự sinh, thử im lặng, tín hiệu cắt đỉnh đã biết, âm lượng thay đổi nhưng timing giữ nguyên, khoảng trống đầu và nhiễu. Chọn sai số theo sample rate và phương pháp đo trước khi chạy. Với file thật không có tham chiếu, chỉ phát biểu điều đo được.
- Kiểm MIDI hỏng, nhiều track, sustain, thay đổi tempo, vận tốc bằng 0, WAV mono/stereo, tệp sai loại, giới hạn dung lượng, retry, hai dự án và xóa dữ liệu. Tệp lỗi không làm mất bài cũ. Kiểm luồng thu hồi đồng ý và xóa lịch sử.
- Hoàn thiện ít nhất một hành trình đầu cuối cho mỗi nhóm R&B, Trap, Modern Pop. Dùng fixture để kiểm phần mềm. Chuẩn bị đợt đánh giá 12 bài học viên có đồng ý nếu có dữ liệu thật, ghi tỷ lệ hiểu phản hồi, sửa được và làm lại ở buổi sau. Không tự tạo học viên hoặc phiếu xác nhận.

**Điều kiện qua kỹ thuật** là cả ba hành trình chạy được trên PC, kiểm lại sau khởi động, phép đo trong sai số, nhận xét khớp dữ liệu và tránh kết luận khi thiếu căn cứ. Bằng chứng học viên tiến bộ phải báo riêng.

## 8. Phiên bản 6.9 • Chuẩn bị 50.000 mẫu train có giá trị

Thực hiện xuyên suốt từ mốc đầu. Ở 6.9 tập trung xử lý phần thiếu, kiểm chất lượng và đóng gói. Dùng `tools/store59.py`, `warehouse59.py`, `groups59.py`, `editor60.py`, `registry60.py`, `review61.py`, `gate61.py`, `freeze61.py`, `projection62.py` và `tokens62.py` trong thư mục tools. Mở rộng theo phiên bản, giữ khả năng đọc lại dữ liệu cũ.

### 8.1. Chỉ tiêu và cách đếm

Mốc tái tạo từ Git có 454 bản thảo cũ + 46 mới, 500 chờ duyệt, cùng một tác giả, 318 chưa rõ thể loại. Ngoài 500 còn 120 ngoài phạm vi, 14 chờ kiểm riêng tư và 2 thiếu nguồn. Kiểm kê lại kho tại máy. Các lý do cùng chặn một bản thảo không được cộng nhiều lần. Bộ 62.500 dòng thử tải và 511 dòng metadata không tính vào số mẫu học.

| Nhiệm vụ chính | Chờ duyệt tại mốc cũ | Train mục tiêu | Dev dự kiến | Test dự kiến |
|---|---:|---:|---:|---:|
| Intent • ý định và trạng thái | 24 | 10.000 | 1.250 | 1.250 |
| Teaching • hướng dẫn làm nhạc | 424 | 30.000 | 3.750 | 3.750 |
| Review • chấm và hướng dẫn sửa bài | 52 | 10.000 | 1.250 | 1.250 |
| **Tổng** | **500** | **50.000** | **6.250** | **6.250** |

Dùng đủ 17 chủ đề theo `tools/quota60.json` trên cùng 50.000 mẫu. Kiểm tổng tự động. Bao phủ cả luyện tai, hòa âm, piano, MIDI, groove, melody, arrangement, sound design, production theo dòng nhạc, vocal, mixing, mastering, FL Studio, A/B và sư phạm. Một mẫu có một task chính, một chủ đề chính, các nhãn phụ không cộng số lượng. Báo phân bố chéo theo độ khó, loại file, thể loại, tiếng Việt có dấu/không dấu, Anh–Việt và tình huống thiếu bằng chứng. Không gán bừa 318 nhãn trống.

**Đơn vị đếm** là một tình huống học độc lập có đầu vào, ngữ cảnh, nhiệm vụ và đáp án đã xác minh. Một chuỗi sửa cùng bài, bản dịch, biến thể đổi tên, key, BPM, nhiễu hay paraphrase chung một bài gốc không được nhân số để đạt quota. Ghi số dòng vật lý, số đơn vị học hữu ích và số nhóm độc lập riêng. Mỗi mẫu chỉ tính một lần sau loại trùng, duyệt, chia nhóm, kiểm quyền và kiểm token trên cấu hình chọn. Không cộng dev, test, fixture, metadata, chunk RAG, câu kiểm thử hoặc câu chưa có đáp án đã duyệt.

### 8.2. Thu thập thật theo thứ tự

1. Rà từng lô có sẵn. Tạo bảng còn thiếu theo nguồn, quyền, chủ đề, tác giả và người duyệt. Sửa metadata khi có chứng cứ. Giữ bản gốc và lý do thay đổi. Xuất hàng đợi theo mức tác động tới người mới.
2. Tìm nhiều nguồn độc lập có thể kiểm chứng. Ưu tiên nguyên tác do nhạc công hoặc giáo viên cung cấp có quyền rõ, dự án MIDI/WAV tự soạn có quy trình đo độc lập, tài nguyên giáo dục mở có giấy phép phù hợp, bài học viên đồng ý riêng, và các cặp bản trước/sau có lời giải thích. Tra cứu tài liệu hãng và giáo trình để xác minh thao tác, thuật ngữ. Lập danh sách nguồn thật, mục tương ứng, ngày kiểm và điều khoản áp dụng.
3. Dùng đường nhập được phép, API hoặc tải chính thức. Giữ giới hạn tốc độ, robots, điều khoản, cache và nhật ký lỗi. YouTube, TikTok, Facebook, khóa học trả phí và trang công khai chỉ lưu liên kết/metadata được phép khi chưa có quyền khác. Không vượt đăng nhập, paywall, DRM hoặc thu thập thông tin cá nhân. Không mặc định quyền train từ quyền xem, mua khóa học hoặc dùng RAG. Nếu mạng bị giới hạn, làm tiếp các lô cục bộ và ghi danh sách nguồn chưa xác minh.
4. **Thực sự tạo và nhập lô đầu** nếu có nguồn độc lập thích hợp. Đề xuất 60 tình huống mới để hiệu chuẩn gồm 12 intent, 36 teaching và 12 review, trải trên ba nhóm nhạc. Ưu tiên tác giả và dự án còn thiếu. Nếu chỉ có cùng nguồn Codex, chuẩn bị ví dụ kiểm thử và phiếu biên soạn, giữ tách khỏi chỉ tiêu train. Không sinh thêm hàng nghìn biến thể cùng nguồn. Không bịa người viết hoặc gọi nhiều phiên model là nhiều tác giả.
5. Đưa từng lô hợp lệ qua kiểm tra, nhập thật, xuất báo cáo và xử lý lỗi. Mốc số mẫu **train đạt** là 100 → 500 → 2.000 → 10.000 → 25.000 → 50.000. Dành nhóm dev/test ngay từ đầu. Cỡ lô ứng viên phải tính từ tỷ lệ qua thực đo. Có thể cần hơn 62.500 ứng viên. Ở mỗi mốc báo tỷ lệ duyệt, lỗi phổ biến, mức tập trung nguồn, số còn thiếu và dự kiến công duyệt dựa trên thời gian thật. Nếu thiếu quyền, dừng xuất phần đó, tiếp tục xác minh phần khác.

### 8.3. Hợp đồng một mẫu

Ánh xạ các trường sau vào schema repo. Tránh tạo kho song song. Mọi thay đổi có schema version, bộ chuyển đổi và test đọc lại.

| Thành phần | Nội dung bắt buộc |
|---|---|
| Danh tính và xuất xứ | ID ổn định, phiên bản, mã tác giả đã xác minh, nguồn gốc, dự án, họ nội dung, các bản cha, ngày, mã băm, loại nguyên tác hoặc tổng hợp |
| Quyền | Chứng cứ theo từng thành phần gồm chữ, nhạc, MIDI, ghi âm và biểu diễn. Tách lưu, trích, dịch, phái sinh, RAG, embedding, train tại máy, đánh giá, chuyển máy thuê, phát hành, hạn và thu hồi |
| Đầu vào | Mục tiêu, trình độ, DAW và phiên bản khi cần, ngôn ngữ, ngữ cảnh tối thiểu, thao tác, tham chiếu tài sản nội bộ, phép đo có thể tính lại |
| Đầu ra | Đáp án, bằng chứng, giới hạn, hướng dẫn FL Studio, cách tự kiểm, câu hỏi làm rõ khi cần, phương án hợp lệ khác |
| Duyệt | Phiên bản rubric, nguồn kiểm chứng, vai trò người duyệt, ý kiến, bất đồng, sửa đổi, trạng thái, lý do loại và lịch sử thu hồi |
| Chất lượng | Nhóm trùng, split, lỗi dữ liệu, trạng thái nhãn, tokenizer, độ dài, token học hữu ích, digest bản xuất |

- **Intent** cần trạng thái trước/sau, thay đổi cho phép, điều bị cấm, quyết định hỏi lại, thao tác nghe. Không đưa đáp án tương lai vào đầu vào.
- **Teaching** cần mục tiêu cụ thể, ví dụ tự làm, bước thao tác tái hiện được, điều cần nghe, lỗi thường gặp và cách xác nhận. Không học thuộc đoạn trang web.
- **Review** cần bài có quyền hoặc dữ liệu đo được kiểm chứng, mốc thời gian, đơn vị, giới hạn và cách kiểm tra sau sửa. Có cả bài đúng, lỗi khách quan, lựa chọn có chủ ý và ca thiếu bằng chứng. Với model văn bản, đầu vào chỉ chứa đặc trưng mà app thực sự tính được lúc sử dụng. Không để model giả vờ nghe trực tiếp WAV. Tách phép đo DSP khỏi phần diễn giải và đánh giá thẩm mỹ.

### 8.4. Quyền, người duyệt và chia tập

- Quyền chưa rõ, hết hạn, bị thu hồi hoặc thiếu bằng chứng phải bị chặn cho mục đích tương ứng. Tách quyền học, lưu tiến độ và dùng để train. Loại dữ liệu nhận diện, đường dẫn riêng, khóa và metadata nhạy cảm. Mọi nguồn trích dẫn phải có thể truy lại trong phạm vi quyền.
- Xuất giao diện hoặc phiếu duyệt hàng loạt ngoại tuyến. Cho người duyệt nghe/xem trước đáp án, xem giải thích sau, chấp nhận, yêu cầu sửa, từ chối hoặc ghi chưa chắc. Đáp án chuyên môn và xác nhận quyền cần người thật có vai trò được xác minh, độc lập với tác giả theo quy định dự án. Không dùng model làm người duyệt cuối. Không nhập phiếu test vào kho thật. Sửa nội dung hoặc đổi nguồn phải duyệt lại đúng phiên bản.
- Rubric kiểm tính chính xác, đủ căn cứ, làm lại được, phù hợp trình độ, rõ giới hạn, có ích cho lần sửa tiếp theo. Sai nốt, sai phép đo, bịa nguồn, hướng dẫn làm mất dữ liệu, nhầm thẩm mỹ thành lỗi bắt buộc đều chặn mẫu. Kiểm chéo độc lập các ca rủi ro cao, ca bất đồng và mẫu phân tầng ở từng lô. Ghi tỉ lệ đồng thuận, bất đồng và cách phân xử. Cách ly cả họ nếu lặp lỗi hệ thống.
- Loại trùng chính xác trước, sau đó tìm gần trùng theo ngữ nghĩa, template, dịch, chuyển giọng, MIDI tương đối, fingerprint audio, cùng phiên thu và dự án. Không nhập nhằng hai câu có phủ định trái nhau. Dùng chỉ mục ứng viên để tránh so toàn bộ từng cặp. Lưu bằng chứng cho từng liên kết nhóm, kiểm ca gộp nhầm.
- Chia theo thành phần liên thông của tác giả, nguồn nội dung gốc, họ, dự án, bài nhạc và phiên bản. Giữ các biến thể cùng phía. Bảo vệ tập kín trước mọi bước sinh, lập chỉ mục và huấn luyện. Tách nội dung tài liệu nền được phép tra cứu khỏi câu hỏi, đáp án và ghi chú đánh giá kín. Cấm đưa đề hoặc đáp án kín vào RAG. Không tách tùy tiện nhóm lớn. Tối thiểu ba nhóm độc lập mỗi task chỉ là điều kiện cần. Nếu không đủ, chỉ rõ cụm nào chặn và cần thêm nguồn gì.
- Kiểm thêm mẫu mới nối hai nhóm cũ khác split, mẫu bị thu hồi lúc đang xuất, thay đổi phiếu sau snapshot, cache cũ, khóa tập test và phục hồi backup. Dừng xuất bản bị ảnh hưởng, vô hiệu hóa cache/adapter liên quan và quay về bản sạch khi cần. Giữ lịch sử quyết định.

### 8.5. Điều kiện đạt và thử tải

Đặt chính sách định lượng có phiên bản trước khi xem kết quả. Mặc định cho yêu cầu này, bảo đảm **ít nhất 50.000 train**, trong đó tối thiểu 10.000 intent, 30.000 teaching, 10.000 review. Đối chiếu 17 chủ đề, công khai phần lệch. Dùng mục tiêu dev/test trong bảng để kiểm độ phủ từng task. Nếu chia nguyên nhóm làm thiếu, báo thiếu và tìm thêm nhóm. Không tự hạ ngưỡng hay đổi tiêu chí sau khi xem kết quả. Ghi trạng thái riêng cho tổng lượng, phân bố, duyệt chuyên môn, chống rò rỉ, quyền, tokenizer, khả năng xuất và chuyển dữ liệu. Độ phủ thiếu phải chặn kết luận đã sẵn sàng.

- Test biên 49.999 và 50.000, lệch task như 6.4.1, thiếu một chủ đề, một tác giả khổng lồ, trùng chéo, một hàng bị thu hồi, thiếu nhãn, mẫu quá dài, sai tokenizer và mất quyền trước khi xuất. Ca đủ mọi điều kiện có thể mô phỏng trong vùng test riêng, không phát biên nhận thật. Báo số thiếu theo từng nhóm, không chỉ lấy 50.000 trừ tổng dòng.
- Chạy thử tải độc lập 1.000, 10.000, 50.000 và 62.500 dòng fixture riêng. Kiểm ngắt giữa phần, resume hai lần, import lại ghi 0, đầy đĩa mô phỏng, file bị sửa, phục hồi từ backup, cùng digest logic với chạy liền. Đo thời gian toàn luồng và từng bước, số dòng thực sự xử lý, RAM đỉnh, dung lượng, tốc độ và thời gian kiểm thu hồi. Không chia tổng dòng cho thời gian chạy nốt phần còn lại.
- Chỉ đóng băng dữ liệu thật khi đủ quyền từng mục đích. Dùng manifest chứa phiên bản, digest, seed, thống kê task/chủ đề/split/nhóm, số token, mã tokenizer, mẫu bị loại và ngày hết quyền. Theo luồng cũ chỉ xuất train/dev được phép, giữ test kín. Kiểm template, EOS, mask phần chỉ dẫn, token nhãn, dòng vượt ngưỡng và tái tạo đầu vào từ app. Nếu thiếu tokenizer mục tiêu, ghi BLOCKED cho cấu hình đó. Không khởi chạy fine-tuning.
- Xuất `DATA-STATUS.md` và JSON có số thực qua từng bước, kể cả khi bằng 0. Nếu chưa đủ 50K, kèm hàng đợi hợp lệ, phiếu cần duyệt, sự cố phải giải quyết, số mẫu/nhóm cần thêm theo task và lệnh resume. Ghi rõ việc Codex đã tự làm được và quyết định nào chỉ con người có quyền xác nhận.

## 9. Phiên bản 7.0 • Kiểm định và bàn giao

### Chạy hồi quy

Đọc lại `tools/road40.py` tại HEAD. Các lệnh sau dùng giao diện runner đã có. Thực thi riêng từng lệnh, kiểm `$LASTEXITCODE`, `run.json`, `steps.jsonl` và log con trước khi chuyển bước. Nếu thay runner, cập nhật test và tài liệu tương đương. Runner có thể trả 1 khi bước con trả 2 vì thiếu điều kiện. Không nhầm với lỗi crash.

```powershell
& $py -m tools.road40 6.4.1 guard641 catalog,python tests/test_revision571.py tests/test_decisions58.py tests/test_readiness64.py
& $py -m tools.road40 6.4.1 pc641 edge revision571
& $py -m tools.road40 6.7 open67 catalog,dev,devFL
& $py -m tools.road40 7.0 full70 catalog,python
& $py -m tools.road40 7.0 web70 web,diff
& $py -m tools.road40 7.0 pc70 edge
& $py -m tools.road40 7.0 open70 catalog,dev,devFL
git diff --check
```

Các lệnh 6.4.1 và 6.7 chạy ngay ở mốc tương ứng. Bổ sung test mới vào từng lần kiểm đích và xác minh các test PC mới có nhãn `@pc` để suite đầy đủ thực sự chạy chúng. Kiểm diff toàn nhánh so với mốc gốc và file staged. Đối chiếu lần chạy Windows 6.4 từng ghi nhận 2.861 Python, 54 frontend unit và 159 Edge. Giải thích thay đổi số lượng. Không lấy số cũ thay kết quả mới.

Khởi động app bằng launcher dự án `start-v2.cmd` trong môi trường tách biệt, kiểm cài sạch, khởi động lại, một backend, tắt sạch, lỗi port, mất mạng, model không sẵn, lịch sử trước nâng cấp, file hỏng và phục hồi sau migration. Kiểm focus bàn phím, không tràn ngang, nút nghe/dừng/tải, hiệu năng và cảnh báo bundle. Lưu ảnh các màn hình chính bằng dữ liệu thử. So thời gian phản hồi với baseline cùng máy, cùng cấu hình, báo nguyên nhân nếu chậm đi.

### Khóa ứng viên và kiểm định kín

Sau khi các nhóm mở đạt, chốt SHA và digest toàn bộ mã, cấu hình, catalog, chỉ mục và bộ kiểm tra. Tạo biên nhận riêng cho 7.0, không sửa lịch sử hay tái dùng bằng chứng cũ làm kết quả mới. Chỉ với ứng viên mới đủ điều kiện và có bộ kín hợp lệ, dùng runner hiện có cho `held` và `heldFL`, mỗi cấu hình một lượt. Không mở đáp án, không sửa ứng dụng theo từng ca. Giữ nguyên mọi kết quả trượt theo digest. Thay tài liệu không tạo quyền thử lại. Nếu thiếu bộ độc lập, ghi BLOCKED. Sau thất bại, quay lại bộ mở và lưu công việc độc lập còn làm được.

### Báo cáo quyết định

Mở rộng logic báo cáo có phiên bản, tránh ghi cứng kết quả mới vào `tools/readiness64.py`. Viết test cho log thiếu, cũ, sai SHA, thiếu suite, báo cáo ghi thành công nhưng điều kiện trượt, sai model và số liệu bị thay đổi. Dùng phép tổng hợp từ bằng chứng nguồn có thể kiểm tra lại.

| Trạng thái | Chỉ được ghi PASS khi |
|---|---|
| SOFTWARE_PC | Hồi quy, UI, launcher và khôi phục trên PC đạt |
| DIALOGUE | Lệnh phủ định, sửa nhiều lượt và trạng thái clip qua điều kiện ở 6.5 |
| STYLE_AUDIO | Đã kiểm đúng ví dụ, sự kiện, âm thanh và bài thực hành |
| RETRIEVAL | Dev, bộ mở mới và cả hai cấu hình kín đạt ngưỡng trên cùng ứng viên |
| TEACHING_FLOW | Ba hành trình thật trong ứng dụng qua cả lần nộp lại |
| EXPERT_REVIEW | Có phiếu thật, đúng phiên bản, đủ phạm vi và đã xử lý bất đồng |
| LEARNING_EVIDENCE | Có kiểm tra độc lập về việc sửa và áp dụng lại ở buổi sau, công bố mẫu số và giới hạn |
| DATA_50000_READY | Toàn bộ điều kiện 6.9 qua trên dữ liệu thật |
| TRAINER_READY / RENTAL_PACKAGE_READY | Từng điều kiện trainer, quyền chuyển, ngân sách và khôi phục theo repo có bằng chứng hiện hành |

Giữ `SPEND_AUTHORIZED=false` và `DO_NOT_RENT` trong nhiệm vụ này. Không gắn MODEL_ACCEPTED nếu chưa có đánh giá độc lập sau huấn luyện thật. Nếu phần mềm đạt mà kho thiếu, cho dùng beta PC với cảnh báo chính xác. Không tuyên bố hoàn tất mục tiêu 50K hoặc đã chứng minh hiệu quả sư phạm. Tách lỗi sản phẩm, phần thiếu dữ liệu và phần chỉ chờ duyệt.

### Hồ sơ bàn giao

Trong `docs/coach-roadmap/v7/` lưu `SUMMARY.md`, `STATUS.md`, `BUGS.md`, `QA-REPORT.md`, `AUDIO.md`, `RETRIEVAL.md`, `TEACHING.md`, `DATA-STATUS.md`, `SOURCES.md`, `REVIEW.md`, `READINESS.md`, `RUNBOOK.md` và `NEXT.md` hoặc liên kết đến tài liệu tương đương. Chỉ commit tài liệu an toàn. Biên nhận đầy đủ, bài nhạc, phiếu và dữ liệu cá nhân lưu cục bộ ngoài Git.

Khi bàn giao, viết ngắn gọn bằng tiếng Việt gồm nhánh, SHA, mốc đã qua, lỗi còn tái hiện, số test thật, kết quả RAG và ba ví dụ người học có thể thử. Nêu số ứng viên, số đủ quyền, số duyệt, số train/dev/test, số còn thiếu theo nhiệm vụ, trạng thái học viên thật, chi phí, lệnh mở app và rollback. Không yêu cầu chủ dự án tự chạy những bước bạn có thể làm. Khi hết phiên, để lại lệnh tiếp tục chính xác và ghi rõ việc chưa chạy.

**Bắt đầu ngay bằng kiểm tra Git, bảo toàn kho, tái hiện N01–N06 và tạo bảng số liệu ban đầu. Tiếp tục cho đến khi đã thực hiện hết phần có thể kiểm chứng trên PC.**
