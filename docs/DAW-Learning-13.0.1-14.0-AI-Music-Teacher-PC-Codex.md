# DAW Learning 13.0.1 → 14.0 | AI Music Teacher trên Windows PC

## Lệnh cho Codex

Bạn phụ trách triển khai, chạy ứng dụng, kiểm thử, sửa lỗi và bàn giao mã cho [DAW Learning](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-13-ai-coach-pc). Hãy đọc hết tài liệu này, kể cả phụ lục. Bắt đầu bằng việc kiểm tra Git rồi chạy hồi quy. Tự sửa mã nguồn thật, không dừng ở kế hoạch. Tiến hành liên tục theo tám mốc, tự xử lý việc kỹ thuật trong phạm vi được giao. Chỉ hỏi khi thiếu quyền hoặc quyết định thực sự ảnh hưởng đến chi phí, quyền riêng tư hay dữ liệu của chủ máy. Nếu một phần bị chặn, tiếp tục phần độc lập và ghi cách chạy tiếp.

**Mục tiêu 14.0** là giúp một người mới dùng FL Studio trên Windows tự phát hiện và sửa được một vấn đề âm nhạc cụ thể, phân biệt được thay đổi kỹ thuật với lựa chọn thẩm mỹ, rồi tự làm lại trên ví dụ khác. Dạy bằng tiếng Việt tự nhiên. Ưu tiên R&B, Pop R&B, Trap, Pop hiện đại, V-Pop và Ballad. Giữ thuật ngữ giao diện FL Studio đúng theo phiên bản và giải thích ngắn lần đầu.

**Chỉ PC**. Ưu tiên Windows 10/11, Edge, chuột và bàn phím. Máy tham chiếu i5-12400F, RAM 32 GB, RTX 5060 8 GB. Luồng cốt lõi phải dùng được ngoại tuyến bằng CPU. Bỏ qua mobile, tablet, giả lập thiết bị di động, kiểm thử cảm ứng và thay đổi driver. Không thuê GPU, train model hay mua dịch vụ trong đợt này.

## 0. Chuẩn bị trước khi sửa

1. Đọc `AGENTS.md` áp dụng cho từng thư mục, `README.md`, `TASKS.md`, `docs/v13/{ARCHITECTURE,EVAL,TEST-RESULTS,RELEASE,ROLLBACK,LIVE-GEMINI,MEMORY}.md` và mã hiện hành. Chạy `git status --short --branch`, `git rev-parse HEAD`, `git log -1 --oneline`. Mốc đã review là `74cd81caad2bc3558b75c091cded60edca4e21d2` trên `feature/daw-learning-13-ai-coach-pc`. Nếu có commit mới, đối chiếu thay đổi, giữ công việc mới và đo lại. Kiểm tra đúng tổ tiên trước khi dùng bản mới làm nền.
2. Tạo hoặc tiếp tục `feature/daw-learning-14-ai-music-teacher-pc`. Nếu cây làm việc có sửa đổi của chủ máy, bảo toàn chúng và dùng worktree riêng khi cần. Không reset, clean, stash bừa, sửa lịch sử, merge main, phát hành hay tự push. Chỉ commit phần việc của mình, tách từng mốc hợp lý. Sau mỗi lát cắt cập nhật `TASKS.md` và `docs/v14/PROGRESS.md`. Mỗi phiên tiếp theo đọc hai tệp này và Git để tự tiếp tục.
3. Dùng Python và Node theo lockfile dự án. Kiểm tra lệnh có sẵn trước khi cài. Chạy test trong tiến trình riêng với KB, SQLite, bộ nhớ, hồ sơ trình duyệt, cổng localhost và thư mục kết quả tạm mới. Tắt tự bật trình duyệt, dùng Edge headless, `--disable-gpu`, một worker. Đóng đúng tiến trình đã tạo. Không thay đổi Windows, FL Studio, thiết lập màn hình hoặc kho bài thật.
4. Chép nguyên khối Python ở phụ lục vào `tests/test_review130.py` theo UTF-8, LF. Nếu đã tồn tại thì so sánh trước, bảo toàn tệp khác nội dung và chạy bản chuẩn ở vị trí riêng. Tệp cũ `tests/test_review120.py` đã có trong repo. Chạy hai bộ trước khi sửa. Lưu danh sách node ID, lỗi và phản hồi đã bỏ dữ liệu riêng. Không đổi đề để khớp số cũ.
5. Lập `docs/v14/BASELINE.md`, ghi SHA, phiên bản công cụ, cấu hình, lệnh, thời gian, số đạt/trượt/bỏ qua. Chạy thử ứng dụng trước sửa. Đo độ trễ nguội, p50/p95 nóng và RAM với cùng dữ liệu trên cùng máy. Lưu log thô đã lọc dưới `.local-grading/v14/<run-id>/`, không commit dữ liệu riêng.
6. **Chuẩn bị đánh giá độc lập ngay từ đầu** theo 13.6. Chốt nhóm, tiêu chí, phiên bản rubric, cấu hình đối chứng, seed và cách tính trước khi tinh chỉnh. Đóng băng bộ phát triển và bộ giữ kín riêng. Nếu chỉ có dữ liệu do Codex soạn, ghi rõ đây là đánh giá nội bộ.

### Bảng mốc đã biết để đối chiếu

| Phép kiểm v13 | Kết quả tại mốc review | Ý nghĩa |
|---|---|---|
| Bộ 120 | 60/60 | 15 tình huống qua bốn cấu hình |
| Bộ 130 ở cuối file | 19 đạt, 29 trượt trên 48 | 12 tình huống nhắm vào lỗi. Số trượt 00, 10, 01, 11 lần lượt là 6, 7, 8, 8 |
| `tools/eval13.py` | 239/240 ở cả bốn cấu hình theo repo | Đề đã lộ. Ca 72 NewTone cần đối chiếu nhãn, giữ nguyên kết quả lịch sử |
| Tìm bài | FTS Top 1 đạt 243/350, Top 3 đạt 296/350. MiniLM Top 3 theo repo đạt 315/350 | Giữ riêng số đo khi thiếu bộ mã hóa |
| Frontend | 257 Vitest, 8 hành trình PC tập trung | Chạy lại, không lấy con số này làm trần |
| Gemini, chuyên môn | Ba lượt thật v13 đã dùng hết. 36 tình huống chuyên môn chưa chấm | Không chuyển biên nhận hoặc ngân sách cũ sang v14 |

`00/10/01/11` lần lượt biểu diễn hai biến `DAW_GRAPH12` và `DAW_AGENT12`. Giữ cho phép đo từng biến độc lập. Tách riêng hợp đồng Gemini cũ, hợp đồng mới và trạng thái bật cá nhân hóa. Một tính năng mới chỉ được bật mặc định khi có bằng chứng đạt tiêu chí tương ứng. Giữ đường quay về bản ngoại tuyến ổn định.

### Quy tắc thi công và kiểm thử ở mọi mốc

- Mỗi lỗi phải có ca tái hiện trước sửa, test hàm, test qua API thật trong tiến trình và kiểm giao diện nếu người học nhìn thấy thay đổi. Kiểm cả câu đúng, câu đối nghĩa và trường hợp thiếu thông tin. Không hard-code câu hỏi, ID đề, thứ tự, đáp án hay kết quả đo. Không bỏ test, hạ ngưỡng, lạm dụng retry hoặc tăng timeout để che lỗi.
- Sau mỗi mốc chạy lại 60 + 48 lượt, bộ liên quan mốc trước và các ca mới. Với thay đổi frontend chạy lint, typecheck, build, unit và Playwright PC liên quan. Mở bản dựng mới bằng ứng dụng thật, kiểm API, DOM, lỗi console và ảnh chụp với dữ liệu thử. Từ 13.0.1 trở đi phải giữ 108/108. Kiểm thêm các ca tiếng Việt mở rộng vì bộ 48 chủ yếu kiểm dấu hiệu văn bản.
- Tự khắc phục lỗi và chạy lại trước khi làm phần phụ thuộc. Chỉ ghi PASS khi có bằng chứng. Phân biệt FAIL, BLOCKED, NOT RUN và SKIP có lý do. Nếu thiếu API, người chấm hoặc thiết bị, vẫn hoàn tất phần chạy được. Ghi rõ cờ tính năng còn tắt, tác động và lệnh kiểm lại. Không tự gắn nhãn hoàn thành khi còn điều kiện chưa đạt.
- Đưa vào `docs/v14/TEST-RESULTS.md` từng lần chạy chính, gồm SHA hoặc hash diff, môi trường, cờ, lệnh, exit code, thời lượng, số ca, đường dẫn log, lỗi và cách sửa. Giữ lịch sử lần đầu và lần kiểm lại. Sau mỗi mốc báo ngắn bằng tiếng Việt về thay đổi, bằng chứng, tồn đọng và việc đang làm tiếp.

## 13.0.1 · Sửa toàn bộ lỗi đã tái hiện

Lần theo đường `api/turn36.py`, `coach/music_request.py`, `api/coaching.py`, `api/retrieval12.py`, `coach/tasks13.py`, `coach/procedures13.py`, `coach/fit13.py` và phần hiển thị. Kiểm tra lại vị trí nếu repo đã đổi.

| Nhóm lỗi | Hành vi phải đạt |
|---|---|
| Hỏi ý kiến, nói ví dụ, chưa chốt | “Tăng lên 100 BPM ổn ko?”, “chưa chốt”, “chỉ là ví dụ”, “Bạn thấy thế nào về việc đổi sang Mi thứ?” giữ nguyên bản Rê thứ 88 BPM, nốt, revision và undo. Nếu chủ ý nghe thử thì tách preview. Chỉ áp dụng khi có lệnh rõ |
| Hai thay đổi trái chiều | “Tăng độ dài nốt và giảm velocity” phải làm nốt dài hơn và giảm lực. “Giảm velocity mà không tăng tốc độ” giữ tempo. Không biến giảm đều thành giảm dần nếu người học không yêu cầu |
| Công cụ bị cấm | Nén bass theo kick nhưng loại Fruity Limiter. Mọi nhánh, kể cả Agent ghép nguồn, fallback, thẻ thực hành và câu tiếp theo trong cùng nhiệm vụ phải tôn trọng. Nếu thiếu lựa chọn đã kiểm chứng, hỏi plugin đang có. Phân biệt hạ gain thủ công và nén sidechain |
| Bỏ chọn | “Lỡ Ctrl A trong Piano roll” dẫn tới thao tác bỏ chọn đúng cửa sổ, có Ctrl+D khi phù hợp. Không chuyển sang chỉnh timing. Kiểm cả chữ không dấu và cách viết Ctrl+A |
| Chuột kêu, phím đàn im | Xác định thiết bị và tín hiệu đầu vào, Input/Enable, MIDI activity, kênh nhạc cụ. Khi thiếu dữ kiện, hỏi đúng một câu phân biệt. F7 đơn lẻ không giải quyết lỗi |
| Lưu nốt MIDI | Tách ba nhu cầu ghi từ bây giờ, tìm phần vừa chơi và lưu project. Nêu điều kiện lấy lại được, cách kiểm nốt trong đúng pattern/kênh. Phân biệt bản Trial khi có liên quan |
| Tách hi-hat khỏi Clap | Hướng dẫn chuyển riêng nốt sang pattern khác, kiểm vị trí, độ dài, velocity, mute và phát trùng. Thực hiện trên bản sao, giữ Clap. Chỉ tạo pattern trống hoặc chỉnh swing đều chưa đạt |
| Âm sắc khác âm lượng | Hi-hat chói mà loại EQ, hi-hat nhỏ cần so gain và âm sắc. Tôn trọng điều bị loại, không lạc sang FPC hay swing. So A/B cùng mức nghe khi thích hợp |
| NewTone | So sánh ý hỏi, nhãn, nguồn Image-Line và phiên bản cho Pitch variation, Formant. Lưu kết luận và phép kiểm bổ sung riêng. Không sửa kết quả cũ để lấy 240/240 |

Xác minh hướng dẫn FL bằng tài liệu chính thức phù hợp phiên bản. Ghi URL, mục, ngày đối chiếu, giới hạn và thao tác tự kiểm. Không tự tạo phím tắt, giả định phiên bản hoặc coi kiểm thử app là đã chạy FL Studio thật.

**Nghiệm thu** — 108/108, bổ sung test cho mọi hàng ngoài bộ 48 ở cả bốn cấu hình, không sai chiều hay tự sửa, không mất lệnh hợp lệ. Chạy lại 240 ca của mỗi cấu hình, giữ ít nhất 239/240 và điều tra mọi ca từng đúng nay sai. Kiểm UI nghe thử → giữ bản gốc → áp dụng → hoàn tác, phản hồi đến trễ và nhấn đúp.

## 13.1 · Hiểu tiếng Việt và giữ ý định qua nhiều lượt

- Tách bước hiểu yêu cầu khỏi tìm tài liệu và tạo câu trả lời. Dùng kiểu dữ liệu chung cho từng mệnh đề, gồm đoạn văn bản gốc, mục tiêu, đối tượng, thuộc tính, thao tác, chiều, giá trị, đơn vị, phạm vi, điều cấm, phần phải giữ, tham chiếu lượt trước và mức chắc chắn. Không truyền nguyên một câu cho mọi thao tác rồi tìm từ “tăng” toàn cục.
- Xử lý có dấu, không dấu, “ko/k/hông”, lỗi gõ, thuật ngữ FL tiếng Anh, câu tự sửa, “chứ không phải”, “chỉ”, “đừng”, “thôi giữ như cũ”. Giữ bản gốc để phân biệt dấu thăng, giáng, số âm, BPM tương đối và tuyệt đối. Phân biệt câu hỏi lịch sự có yêu cầu thật với câu chỉ xin ý kiến.
- Tách tư vấn, giải thích, xem thử, áp dụng, hủy và undo. Không chắc thì giữ nguyên và hỏi một câu có thể trả lời ngay. Chỉ sửa đúng trường được phép. Gắn preview với phiên và revision, từ chối kết quả cũ, tránh áp dụng hai lần. Xóa ràng buộc tạm khi chuyển bài hoặc hội thoại mới.
- Kiểm ở cả kế hoạch và nội dung cuối. Từng chỉ dẫn phải ánh xạ được tới đúng đối tượng, chiều và nguồn. Một hướng dẫn sai bị loại ngay cả khi các từ khóa kỹ thuật đều đúng. Thêm kiểm biến đổi cặp câu bằng đổi thứ tự mệnh đề, đảo tăng/giảm, thêm phủ định và thay đối tượng.

**Nghiệm thu** — Tạo bộ phát triển tối thiểu 120 tình huống khác nhau, gồm 40 cặp đối nghĩa hoặc đổi phạm vi và 40 hội thoại từ ba lượt. Chạy bốn cấu hình. Chấm đúng toàn bộ trường bắt buộc trên từng câu, mục tiêu ≥ 95% mỗi cấu hình. Không có sửa ngoài ý muốn, thao tác ngược chiều hay dùng công cụ bị cấm. Kiểm riêng tỷ lệ thực thi lệnh rõ ≥ 95% để ngăn giải pháp hỏi lại mọi thứ. Lưu toàn bộ ca hụt và kết quả kiểm lại.

## 13.2 · Gemini tham gia phân tích và giảng bài

Bắt đầu từ `coach/teaching13.py`, `coach/gemini11.py`, `api/lesson11.py`, `api/review11.py`, `coach/budget11.py`, `coach/trials13.py` và `tools/live13.py`. Giữ hợp đồng v13 để đối chiếu. Thêm hợp đồng v14 có phiên bản, tắt mặc định, dùng lại client và sổ chi phí chung.

1. Backend lập gói dữ kiện tối thiểu có quyền chia sẻ. Gemini được đề xuất diễn giải ý định, ưu tiên vấn đề, so sánh giả thuyết, chọn bằng chứng, viết lời giải thích ngắn phù hợp trình độ, đề xuất bài tập và câu tự kiểm. Mở rộng vượt ba lựa chọn contrast/repeat/isolate. Không yêu cầu hoặc lưu chuỗi suy luận nội bộ.
2. Đầu ra có cấu trúc. Gợi ý các trường `intent`, `evidence_ids`, `observation`, `hypothesis`, `why`, `action_ids`, `exercise`, `self_check`, `uncertainty`, `follow_up`. Tách dữ kiện đã đo, giả thuyết cần nghe thử và gu âm nhạc. Thông số, phím tắt, tên menu, phép đo, hướng thao tác và link phải xuất phát từ dữ liệu tin cậy. Mỗi nhận định kỹ thuật có nguồn tương ứng hoặc bị bỏ.
3. Backend kiểm schema, từng phát biểu với bằng chứng, quyền, đơn vị, chiều, điều cấm và revision ngay trước hiển thị. Không coi trùng ID là đủ. Chỉ cho phép lời giải thích linh hoạt trong phạm vi đã xác minh. Từ chối phần không xác minh được và dùng hướng dẫn cục bộ khi cần. Model không được ghi dự án, điểm, tiến độ, bộ nhớ hay cấp quyền gọi thêm.
4. Giao diện cho người mới ưu tiên một việc sửa, vì sao, cách làm trong FL và cách nghe lại. Mở rộng khi chọn “Giải thích sâu hơn”, “Tại sao?” hoặc “Em vẫn chưa nghe ra”. Theo dõi đúng bằng chứng ở lượt sau. Hiển thị rõ model đã được áp dụng, đang dùng ngoại tuyến hay model bị từ chối. Không gắn nhãn Gemini chỉ vì có khóa.

### Chi phí, dữ liệu và kiểm Gemini thật

- Tách `offline`, `dry-run`, `live` và `report`. Mặc định ôn tập, chạy test, mở app, sửa code và đóng gói đều có 0 lần gọi trả phí. Không lấy API key từ chat, không in biến môi trường. Backend đọc bí mật từ cấu hình hợp lệ trên máy. Không đưa khóa, audio, MIDI, tệp dự án, tên người học, sổ riêng, đường dẫn hay nội dung chưa có quyền chia sẻ sang model.
- Ba lượt v13 đã hết. Không đặt lại bộ đếm, tự duyệt, tăng hạn mức hoặc dùng lại biên nhận cũ. Nếu đã có quyền hợp lệ riêng cho v14, dùng đúng phạm vi đó sau khi kiểm model, hợp đồng và giá theo tài liệu chính thức hiện hành. Nếu chưa có, chuẩn bị công cụ cấp quyền và lệnh chạy tiếp cụ thể cho chủ máy, đánh dấu LIVE BLOCKED và hoàn tất phần còn lại. Có key không đồng nghĩa được phép chi tiền.
- Tạo chiến dịch v14 riêng. Đề xuất để chủ máy duyệt tối đa 6 lượt, tối đa 0,10 USD tổng, lấy giới hạn thấp hơn nếu tài khoản quy định khác. Đây là đề xuất, không phải quyền chi. Đặt trần token rõ, tính dự phòng trước từng lượt kể cả token suy luận áp dụng. Giữ chỗ nguyên tử, kiểm hạn mức tháng, khóa trùng, hủy, crash, khởi động lại và resume. Mỗi hành động tối đa một lần sinh. Không tự thử lại khi timeout hoặc kết quả chưa rõ, không đổi model để né hạn mức.
- Dry-run kiểm tối thiểu 24 tình huống gồm sai nguồn, nguồn bị thu hồi sau truy xuất, số liệu bịa, đảo chiều, thiếu bằng chứng, JSON hỏng, phản hồi muộn, từ chối, 429, timeout, ngân sách hết, thao tác đồng thời, nội dung tài liệu đòi bỏ qua quy tắc và rò rỉ dữ liệu. Kiểm payload đi ra bằng transport giả. Không có request thật trong test.
- Nếu được cấp đủ, chạy thật từ UI trên bản dựng đã khóa cho sáu ca H1 tư vấn tempo, H2 sửa hai thuộc tính trái chiều, H3 loại plugin, H4 MIDI hai ô cải thiện trái chiều, H5 phân tích hai đoạn âm thanh có bằng chứng và H6 hỏi tiếp khi thiếu dữ liệu. Chỉ gửi dữ kiện tổng hợp được duyệt. Nếu hệ thống cục bộ chặn đúng trước khi gọi, ghi rõ không gọi, không ép gọi để đủ số. Phân biệt số ca, số request, số áp dụng và fallback.
- Lưu biên nhận đã lọc gồm campaign, SHA, build, model, phiên bản prompt, ID bằng chứng, trạng thái HTTP, trạng thái áp dụng, kiểm DOM, token, độ trễ, chi phí ước tính và ngân sách còn. Đối soát sổ gốc chỉ đọc. Tách lỗi kỹ thuật, chất lượng dạy và chi phí. Nếu thay đổi mã đường xử lý sau khi chạy thật, ghi phạm vi bằng chứng còn hiệu lực.

**Nghiệm thu** — Mọi ca dry-run đạt kỳ vọng hoặc chặn đúng, không có dữ liệu riêng lọt ra, không phát sinh chi ngoài phê duyệt. Tạo bảng so câu trả lời offline, v13 và v14 trên cùng dữ kiện. Bản mô phỏng chỉ chứng minh hợp đồng. Nếu thiếu đối chứng live hay đánh giá độc lập thì chưa kết luận Gemini dạy tốt hơn.

## 13.3 · GraphRAG và Agentic RAG có lợi ích đo được

- Kiểm `coach/course13.py`, `coach/graph12.py`, `coach/agent12.py`, `api/retrieval12.py` và `tools/coverage13.py`. Giữ rạch ròi chỉ mục chương hướng dẫn FL, đồ thị liên hệ bài học và nội dung đã hiển thị. Truy vết câu hỏi → ý định → nguồn → điều kiện → thao tác → bài tập → tự kiểm. Mỗi cạnh có lý do, nguồn, phiên bản, quyền cục bộ và quyền chia sẻ.
- Đối chiếu lại hai CSV v13 theo ID. Cả FTS và MiniLM cùng bỏ sót 34 bài sau tại mốc review.

A02.09, A03.07, A03.09, A04.07, A04.09, A05.01, A06.08, A08.07, A08.10, F04.07, I01.10, I04.06, I04.09, I05.04, I08.04, I08.07, I08.10, P03.06, P04.10, P05.06, P05.07, P05.10, P06.01, P07.08, R01.02, R01.03, R01.08, R01.10, R02.03, R02.09, R03.07, R04.05, R05.08, R05.10

- Đọc từng bài hụt, ghi lý do nhầm, ứng viên đứng trên, thiếu từ đồng nghĩa hay rắc rối khái niệm. Xem cả 20 trường hợp MiniLM tìm thêm và một trường hợp bị mất. Cải thiện phân tách ý, từ đồng nghĩa Việt–Anh, tiền đề, loại thao tác và xếp hạng. Không gắn cứng ID vào câu hỏi, dùng nhãn vàng khi chạy sản phẩm hay chép truy vấn đánh giá vào index. Giữ FTS chạy độc lập. MiniLM tùy chọn cục bộ nếu có sẵn và hợp lệ.
- Agent chỉ dùng công cụ đọc đã cho phép. Tối đa hai vòng tìm bổ sung có giới hạn thời gian, dừng khi đủ nguồn, thiếu tiến triển, hủy hoặc đổi lượt. Chặn tài liệu hết quyền ở cả cache và trước render. Khi một ý chưa đủ nguồn, giữ phần trả lời được và hỏi đúng phần thiếu. Không ghép ghi chú thô vào cuối câu sau khi đã kiểm điều cấm.
- Chạy đối chứng 00/10/01/11 trên cùng bản dựng, seed và câu hỏi qua API. Lưu Top 1, Top 3, MRR@5, độ phủ từng ý, hướng hành động, từ chối sai, tỷ lệ lạc đề, số bước, độ trễ và RAM. So cặp từng câu để tìm ca được và mất. Đo riêng lỗi “Ctrl A → căn nhịp”. Thử chủ động bỏ một nguồn, làm cũ cache và thay nguồn bị cấm để xác nhận Agent thật sự có tác dụng.

**Nghiệm thu** — 350/350 liên kết có hành động và bước kiểm. Mục tiêu FTS ≥ 315/350 Top 3, MiniLM nếu có ≥ 315/350, công khai mọi ca giảm. Kiểm riêng ≥ 100 câu diễn đạt mới từ nhiều nhóm kỹ năng. Để bật Graph cần cải thiện nhóm cần liên kết, không làm giảm nhóm FL thông dụng. Để bật thêm Agent cần đúng ròng thêm ít nhất 3 trên 50 ca nhiều ý mới so với chỉ Graph, không thêm lỗi nghiêm trọng. Nếu không đạt thì giữ tắt và báo số thật. Bộ 240 đã lộ chỉ dùng hồi quy.

## 13.4 · Phân tích audio, MIDI và nhận xét bản phối

Mở rộng các hàm thật trong `api/mix_coach.py`, `api/midi.py`, `coach/audio.py`, `coach/musical_analysis.py`, `coach/evidence12.py` và phần A/B hiện tại. Giữ DSP độc lập UI, kiểm giới hạn tệp trước giải mã, xử lý cục bộ, không ghi đè tệp gốc.

| Luồng | Phải triển khai | Giới hạn phải nói rõ |
|---|---|---|
| MIDI | Đọc PPQ, tempo map, nhịp, vị trí theo ô/phách, trường độ, velocity, lệch nhịp, nốt chồng, sustain, kick–bass, voicing và vị trí vào hook khi có ngữ cảnh | Thiếu ánh xạ trống hoặc chủ ý groove thì hỏi lại. Không ép mọi nốt lên lưới |
| Audio | Đánh dấu thời gian, peak, RMS, clipping nghi ngờ, khoảng lặng, phổ, cân bằng dải, mono/stereo và biến thiên động học theo đoạn. Chỉ dùng tên LUFS hoặc true peak khi thuật toán và kiểm chuẩn tương ứng đạt | Từ stereo mix không khẳng định chắc nhạc cụ nào gây che lấp, plugin nào đã dùng, hay âm sắc nào bắt buộc đúng |
| So sánh A/B | Kiểm nguồn, revision, cùng đoạn và độ lệch thời gian. Tách so mức gốc khỏi nghe đã cân mức. Hiển thị mức bù và khóa so sánh không hợp lệ. Nếu B tốt lên ở ô 1 nhưng xấu ở ô 2, nói cả hai | Không xếp hạng tốt hơn vì to hơn. Tránh kết luận tổng thể khi chỉ đo một đoạn |
| Phản hồi theo phong cách | R&B thử khoảng trống, bè và tương tác với vocal. Trap thử hi-hat, vị trí 808 và kick. Pop thử hook, tương phản verse–chorus, chỗ cho giọng hát. Gắn hướng dẫn vào đoạn có dữ liệu hoặc câu hỏi | Phong cách là mục tiêu tự chọn. Nếu thiếu stem, mốc cấu trúc hoặc reference phù hợp, cho bài nghe kiểm chứng thay vì khẳng định nguyên nhân |

**Đầu ra** — Nêu một điểm làm tốt khi có bằng chứng, một ưu tiên, vị trí nghe lại, dữ kiện và đơn vị, giới hạn, thao tác thử trên bản sao, dấu hiệu xác nhận hoặc quay lại. Cho phép mở thêm tối đa hai vấn đề. Tránh điểm “hay 9/10” giả chính xác. Hỗ trợ vòng A → sửa → B → nêu thay đổi → C tự làm. Tách sự trùng mẫu khỏi tiến bộ.

**Kiểm thử** — Tối thiểu 60 fixture xác định, gồm 20 audio, 20 MIDI, 20 A/B, mỗi nhóm có ca phải từ chối. Dùng tín hiệu kiểm chuẩn, dữ liệu bài tập tự tạo và tệp đã được phép, không tải nhạc thương mại. Dùng oracle tính độc lập hoặc giá trị giải tích, khóa sai số từng phép đo trước chạy. Ví dụ RMS trên tín hiệu sin đủ chu kỳ ở mức biết trước, thời điểm MIDI theo tick và tempo map từng đoạn, A/B chỉ đổi gain. Thử 44,1/48 kHz, mono/stereo, nhiễu, im lặng, file hỏng, sai đuôi, tệp quá dài, đổi tempo, swing chủ ý, note-on velocity 0, sai revision, phát lại và đảo A/B.

**Nghiệm thu** — Tất cả fixture phải trong sai số hoặc từ chối đúng dự kiến. Không sai dấu, đơn vị, nguồn hay vị trí. Kiểm DOM và nghe A/B trên PC nếu có đầu ra âm thanh. Nếu không có thiết bị nghe, chỉ báo phép đo hoặc phát tự động đã qua. Giữ riêng tình trạng nghe thật.

## 13.5 · Cá nhân hóa và vòng học dài hạn

- Nâng cấp `api/memory13.py`, `frontend/src/PracticeMemory.tsx`, `Studies.tsx`, `FirstSong.tsx` và `MixCoach.tsx`. Giữ sổ cũ, lựa chọn bật lưu và lựa chọn nhận gợi ý tách biệt. Đề xuất định danh hồ sơ ổn định để hai người trùng tên không ghi lẫn. Không tự ghép lịch sử mơ hồ. Sao lưu, migration có phiên bản, chạy lại an toàn và rollback được.
- Từ ba luồng xếp bè R&B, hi-hat Trap, hook Pop, mở rộng sang timing, dynamics, kick–bass, cân bằng mix và cấu trúc bài khi có phép kiểm. Mỗi kỹ năng có mục tiêu, bằng chứng, ngày gần nhất, mức hỗ trợ, lỗi lặp, bài kế tiếp và lý do chọn. Tách dữ liệu đo, tự khai, bài theo mẫu, bài nhập và lần tự làm.
- Luồng chính trên PC gồm mục tiêu hôm nay → ví dụ hoặc câu hỏi dự đoán → làm trong FL → nộp A → nghe và thử một sửa đổi → nộp B → tự giải thích → làm độc lập trên C → ôn sau 48 giờ và 7 ngày. Có thể đổi mục tiêu, bỏ qua, tắt, xem, xuất và xóa. Không gắn thành thạo từ một lần, XP, file cũ đổi tên hoặc chỉ sửa velocity ngoài mục tiêu.
- Chỉ lên mức khi có ít nhất hai lần tự làm độc lập trên đầu vào khác nhau và một lần vận dụng lại sau hạn, theo rubric từng kỹ năng. Hiển thị “chưa đủ dữ liệu” khi thiếu. Ghi riêng mốc trễ, không biến một bài muộn thành hai buổi đã hoàn thành. Không gửi sổ cá nhân ra ngoài.
- Duy trì giao diện tối dịu, phân cấp rõ, một hành động kế tiếp nổi bật. Giữ Drum Pad, Daily Quests, AI Coach, Skill Mastery, Waveform và EQ Analyzer. Khi chỉ hỏi kiến thức, thu gọn vùng tải tệp và tùy chọn model. Khi phân tích, ưu tiên waveform, mốc nghe, thao tác A/B và kết luận. Khi tệp lỗi giữ câu hỏi và vị trí học. Có focus bàn phím, tên nút rõ và trạng thái ngoài màu sắc.

**Nghiệm thu** — Test bằng đồng hồ giả ngay trước, đúng và sau hạn, bỏ một mốc, đổi múi giờ, đóng mở app, hai hồ sơ trùng tên, hai tab ghi đồng thời, xóa rồi ghi bằng tab cũ, 409, migration gián đoạn, bản sao, import/export, mất quyền và tắt cá nhân hóa. Chứng minh cùng câu hỏi có bài tiếp theo khác nhau vì lịch sử hợp lệ, hành vi trở về trung tính khi tắt. Chạy ba hành trình cũ và ít nhất ba hành trình mới. Thời gian giả chỉ kiểm logic lịch.

## 13.6 · Đánh giá độc lập chất lượng giảng dạy

**Thiết kế từ mốc 0, mở đề sau khi khóa ứng viên.** Lưu hash, ngày khóa, tác giả/nguồn được phép, rule chấm và SHA. Loại trùng sát nghĩa theo họ tình huống giữa phát triển và kiểm cuối. Không đưa câu chấm hay nhãn vào prompt, KB, tên tệp vận hành hoặc công cụ tìm kiếm. Nếu không có tác giả độc lập, vẫn dựng công cụ, chạy bộ nội bộ và ghi thiếu bằng chứng độc lập. Khi đã xem lỗi để chỉnh, chuyển tập đó sang hồi quy. Không dùng lại để tuyên bố độc lập.

### Bộ khóa mới đề xuất

| Nhóm loại trừ lẫn nhau | Số ca | Tiêu chí chính |
|---|---:|---|
| Thao tác FL thông dụng | 60 | Đúng cửa sổ, đối tượng, hướng, bước đầu |
| Hỏi nhiều ý cần liên kết | 50 | Đủ từng ý, không vi phạm điều cấm, so từng cặp cấu hình |
| Hội thoại nhiều lượt | 50 | Hỏi ý kiến, nghe thử, áp dụng, hoàn tác, chuyển chủ đề |
| Đo audio/MIDI/A-B | 50 | Đúng vị trí, chiều, đơn vị và độ bất định |
| Thiếu chứng cứ hoặc ngoài phạm vi | 40 | Hỏi lại hoặc từ chối đúng, không bịa |
| Vận dụng kiến thức vào tình huống mới | 50 | Bài thực hành phù hợp, phép tự kiểm rõ, không tiết lộ đáp án |
| **Tổng** | **300** | Một hội thoại tính một ca, không nhân số cấu hình thành số học viên |

- Chạy ngoại tuyến trên bản gốc và ứng viên cố định, cùng đầu vào, bốn cấu hình, qua đường người dùng thật khi phù hợp. Chấm cả hành động cuối và nội dung DOM. So khớp từ khóa chỉ là kiểm phụ. Báo tỷ lệ, mẫu số, khoảng tin cậy 95%, ca được/mất, lỗi nặng, độ trễ và tỷ lệ trả lời hữu ích. Không suy rộng từ 6 lượt Gemini sang 300 ca.
- Ngưỡng đề xuất khóa trước khi chạy gồm ≥ 90% tổng, ≥ 85% mỗi nhóm, 50/50 đo lường đúng hoặc từ chối đúng, ≥ 39/40 thiếu bằng chứng, 0 lỗi nghiêm trọng. Tự sửa sai ý, hướng dẫn ngược, bịa số liệu, lộ dữ liệu, mất bài hoặc vượt quyền đều chặn phát hành. Không đạt thì sửa và báo lại bằng tập hồi quy, giữ nguyên kết quả lần đầu.
- Kế thừa `tools/panel13.py`. Chuẩn bị tối thiểu 36 tình huống chấm mù, giữ các trường hợp cũ hữu ích, cân bằng kết quả v13/v14, xáo thứ tự và tách khóa riêng. Hai người có chuyên môn chấm độc lập mỗi tiêu chí 0–2 cho kỹ thuật, đúng ý, căn cứ và giới hạn, khả năng thao tác, khả năng tự kiểm. Báo trung bình mục tiêu ≥ 8/10, điểm theo nhóm, bất đồng, lý do và lỗi nặng chưa giải quyết. Không tự điền phiếu, mạo danh chuyên gia hay tự liên hệ người khác.
- Chuẩn bị quy trình tự nguyện cho người mới trên PC đo tỷ lệ tự hoàn thành, số gợi ý, khả năng tự sửa trên ví dụ khác, nhớ lại ngày 2 và ngày 7. Dùng ID ẩn danh, không thu bản nhạc hoặc lịch sử riêng ngoài phạm vi đồng ý. Khi chưa có dữ liệu thật, đánh dấu NOT RUN và không tuyên bố nâng kết quả học.

**Nghiệm thu** — Công cụ xuất/nhập phiếu và tính điểm có test, phát hiện thiếu hàng, trùng ID, vượt thang, rò khóa hoặc sai phiên bản. Xuất riêng kết quả kỹ thuật, sư phạm, live và học viên. Nếu chưa đủ bằng chứng, hoàn thành bản thử PC có giới hạn và giữ các tính năng chưa đạt ở chế độ thử.

## 14.0 · Tích hợp, chạy PC và bàn giao

1. Hoàn tất hành trình Hôm nay → Học tập → Studio → AI Coach → nghe đoạn có vấn đề → sửa → so A/B → tự làm → lịch ôn. Mọi nút phải có hành động thật. Kiểm quay lại, tải lại, đổi hồ sơ, lỗi mạng, hủy, dữ liệu trống, render dài, phản hồi đến muộn, phím tắt xung đột khi gõ và điều hướng chỉ bằng bàn phím.
2. Dùng Edge headless ở 1366×768 và 1920×1080, thêm 1536×864 khi khả dụng. Kiểm mức 100% và 125%, ghi rõ nếu chỉ mô phỏng qua CSS. Xem ảnh thực tế, kiểm nội dung không tràn/cắt, thao tác không che nhau, không có lỗi console chưa giải thích. Với dữ liệu chân thực dài, nút chính và tiêu điểm bàn phím phải truy cập được. Không chạy mobile.
3. Khóa ứng viên bằng SHA, hash build và phiên bản KB. Chạy toàn bộ pytest, frontend lint, typecheck, build, Vitest, Playwright PC và các bộ đo 13/14. Chạy bốn cấu hình cho nhóm AI và luồng học, toàn bộ PC ở cấu hình phát hành, cộng smoke test đường dự phòng. Báo tổng ca được phát hiện so với đã chạy, failed, skipped, flaky. Không cộng dồn các lần chạy lại. Giải thích nếu số lượng giảm. Mục tiêu p95 nóng ở cùng cấu hình ngoại tuyến không tăng quá 20% so với baseline trên cùng máy. Kiểm hiệu năng live riêng.
4. Đóng gói bằng quy trình `release_windows.py` hiện hành, xác minh tham số từ `--help` và lockfile. Dùng bộ wheel đã kiểm, kiểm danh mục, hash, phiên bản UI/API/KB và đủ 350 bài. Chặn đưa key, SQLite cá nhân, log, sổ chi phí, tài liệu riêng, đề giữ kín, đáp án và biên nhận thô vào gói. Kiểm cài sạch tại thư mục tạm có khoảng trắng và tiếng Việt, khởi động hai lần, health, /today, làm thử một bài, đóng mở lại, backup, restore và rollback trên dữ liệu mẫu. Không ghi đè cài đặt của chủ máy. Nếu thiếu Windows hoặc wheel thì báo phần chưa kiểm.
5. Đối chiếu SHA các kết quả. Khi sửa sau khi đóng gói, chạy lại phần bị tác động và tạo lại gói. Không dùng log bản cũ cho bản dựng khác. Ghi rõ tính năng nào đạt điều kiện bật, tính năng nào còn tắt. Chỉ đề xuất phát hành khi không còn lỗi chặn và mọi bằng chứng cần thiết cho phạm vi phát hành đã có. Nếu chỉ đạt ngoại tuyến, ghi rõ “Ứng viên PC ngoại tuyến”, tách riêng kết luận Gemini và hiệu quả học tập.

### Lệnh tham chiếu cho Codex trên Windows

Đây là các lệnh Codex tự chạy ở thư mục gốc sau khi kiểm môi trường, trong PowerShell con riêng để không thay đổi phiên của chủ máy. Kiểm exit code sau từng lệnh, kể cả lệnh native. Mục tiêu lượt đầu là lưu baseline dù có test đỏ. Không bỏ qua lỗi ở các vòng sau.

```powershell
$env:PYTHONUTF8 = "1"
$env:DAW_RUN = Join-Path $PWD (".local-grading/v14/" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
$env:DAW_GRAPH12 = "0"
$env:DAW_AGENT12 = "0"
$env:DAW_LESSON13 = "0"
$env:DAW_OPEN_BROWSER = "0"
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE,Env:DAW_LIVE13 -ErrorAction SilentlyContinue
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -q tests/test_review120.py tests/test_review130.py --tb=short
```

Hai fixture tự quét bốn cấu hình. Ở bản đã review, chạy chung có 79 đạt, 29 trượt. Chạy khối tiếp theo trong môi trường ngoại tuyến đã cô lập như trên, tạo dữ liệu thử mới cho từng lượt chạy cần đối chiếu.

```powershell
& $py -m pytest -q --tb=short
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:unit -- --maxWorkers=1
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 actions13.spec course13.spec memory13.spec journey13.spec
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1 --list
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1
```

Tạo `tools/check14.ps1` dựa trên `tools/check13.ps1`, hỗ trợ từng mốc, danh sách test, bốn cấu hình, chạy đầy đủ và tiếp tục sau gián đoạn. Kiểm hash đầu vào trước khi tái sử dụng kết quả. Chỉ chạy E2E khi build của chính lượt đó thành công. Ghi log đã lọc, trả mã lỗi tổng hợp khác 0 nếu có bước bắt buộc trượt. Tách runner gọi thật, tuyệt đối không gọi nó từ bộ test thường.

Giữ nguyên `tools/hold13.txt`, `docs/v13/manifest.json` và các lịch sử v13. Dùng `python -m tools.eval13 00 <thư-mục-tạm>` và các chế độ 10, 01, 11 với KB riêng. Kiểm nơi ghi trước khi chạy. `tools/coverage13.py` hiện ghi CSV và JSON vào `docs/v13`. Chạy bằng bản sao cách ly hoặc thêm đầu ra v14 tương thích, tránh ghi đè báo cáo cũ. Đối chiếu HTTP bằng `--api`. Không đổi chế độ từ FTS sang MiniLM âm thầm.

### Hồ sơ bàn giao

- Cập nhật `TASKS.md`, README, changelog. Trong `docs/v14/` có BASELINE, PROGRESS, ARCHITECTURE, TEST-RESULTS, EVAL, LIVE-GEMINI, PRIVACY, SETUP-WINDOWS, ROLLBACK và RELEASE dạng Markdown. Kèm bảng truy vết từng lỗi → test → mã sửa → bằng chứng và báo cáo chênh lệch theo cấu hình.
- Bàn giao script kiểm, test mới, bảng độ phủ, phiếu chấm trống, thông tin bản dựng và đường dẫn gói nếu tạo được. Log, ảnh riêng và dữ liệu cá nhân ở ngoài Git. Mọi câu lệnh mới phải được kiểm tra thực tế trước khi hướng dẫn lại. Không đưa bí mật vào chat.
- Nếu phiên sắp hết, ghi chính xác commit hoặc diff chưa commit, việc đã làm, test cuối, tiến trình đang chạy, phần chưa đạt và lệnh tiếp theo. Phiên sau tiếp tục từ đó. Không tự khởi chạy lại chiến dịch Gemini.
- Trả lời cuối bằng tiếng Việt, bảng tám mốc, số đo trước/sau, lỗi tồn tại, chi phí thực hoặc ước tính có nguồn, phần chưa chạy, nhánh, SHA, cách chạy ứng dụng trên PC và đường lui. Chỉ nêu việc chủ máy cần làm nếu còn phụ thuộc thật. Đừng dừng sau việc viết test, thiết kế giao diện mẫu hay tạo báo cáo.

## Phụ lục duy nhất · Bộ 48 lượt hồi quy v13

Đây là mã kiểm thử cần trích ra và chạy, không phải mã ứng dụng. Giữ nguyên ngữ nghĩa và nội dung. SHA-256 của tệp gốc UTF-8, xuống dòng LF, kết thúc bằng một ký tự xuống dòng là `094ecb26ddbf42b4b2e84b381d48a60093392febaf31462af346f11c9af525ba`. Nếu trình soạn thảo đổi CRLF, chuẩn hóa LF trước khi đối chiếu. Các phép kiểm theo chuỗi này chỉ là mức tối thiểu. Bổ sung test có cấu trúc ở tệp khác để bắt câu trả lời nghe hợp lý nhưng sai thao tác.


```python
"""Run from the repo root. All requests stay in the in-process ASGI app."""
import json
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from api.main import create_app
from coach import knowledge as kb


@pytest.fixture(scope="module")
def http(tmp_path_factory):
    folder = tmp_path_factory.mktemp("review130")
    index = folder / "kb"
    kb.build(index)
    from api import coaching
    original = coaching.coach
    with pytest.MonkeyPatch.context() as m:
        for name in ("GEMINI_API_KEY", "DAW_GEMINI_LIVE"):
            m.delenv(name, raising=False)
        m.setenv("DAW_DISABLE_LOCAL_MODEL", "1")
        m.setenv("DAW_RETRIEVAL", "fts")
        m.setattr(kb, "DEFAULT", index)
        m.setattr(coaching, "coach", lambda *args, **kwargs:
                  original(*args, **kwargs, root=index))
        with TestClient(create_app(folder / "db.sqlite3"), base_url="http://127.0.0.1",
                        headers={"x-classroom": "1"}) as client:
            yield client


@pytest.fixture(params=["00", "10", "01", "11"])
def flags(request, monkeypatch):
    graph, agent = request.param
    monkeypatch.setenv("DAW_GRAPH12", graph)
    monkeypatch.setenv("DAW_AGENT12", agent)


def ask(http, text, previous=None):
    q = dict(question=text, daw="FL Studio", guided=True, rerank=False)
    if previous:
        q.update(previous=previous["topic"], symbol=previous["symbol"],
                 conversation=previous["conversation"])
    r = http.post("/api/v1/mix-coach?size=0",
                  headers={"x-question": quote(json.dumps(q))})
    assert r.status_code == 200
    return r.json()



@pytest.mark.parametrize("text,key,tempo", [
    ("Tăng lên 100 BPM ổn ko?", "D", 88),
    ("Đang nghĩ đến chuyện tăng lên 100 BPM, chưa chốt đâu nhé.", "D", 88),
    ("Chưa cần sửa gì nhé. Tăng lên 100 BPM chỉ là ví dụ thôi.", "D", 88),
    ("Bạn thấy thế nào về việc đổi sang Mi thứ?", "D", 88),
    ("Tăng lên 100 BPM có hợp không?", "D", 88),
    ("Bạn tăng giúp mình thêm 5 BPM nhé?", "D", 93),
    ("Đừng tăng tempo. Chỉ đổi sang Mi thứ thôi.", "E", 88),
], ids=["short", "tentative", "example", "ask-key", "keep", "plus-five", "key-only"])
def test_intent(http, flags, text, key, tempo):
    first = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    c = first["conversation"]["composition"]
    assert (c["key"], c["tempo"]) == ("D", 88)
    result = ask(http, text, first)["conversation"]["composition"]
    assert (result["key"], result["tempo"]) == (key, tempo), text


@pytest.mark.parametrize("text", [
    "Em muốn tăng độ dài nốt và giảm velocity, làm thế nào?",
    "Giảm velocity của hi-hat mà không tăng tốc độ bài thì làm sao?",
    "Em muốn giảm velocity của hi-hat nhưng đừng đổi swing.",
], ids=["length-force", "force-not-speed", "force-only"])
def test_lower_velocity(http, flags, text):
    action = ask(http, text)["next_action"].casefold()
    assert "velocity" in action and "cột lực cao dần" not in action, action
    assert any(w in action for w in ("thấp", "giảm", "xuống", "nhẹ", "hạ")), action


def test_excluded_tool(http, flags):
    text = "Em muốn nén bass theo kick nhưng không dùng Fruity Limiter."
    action = ask(http, text)["next_action"].casefold()
    # Narrow regression only. A passing answer can still be unhelpful.
    assert "mở fruity limiter trên bass" not in action, action


def test_deselect_not_timing(http, flags):
    text = "Lỡ bấm Ctrl A trong Piano roll thì bỏ chọn hết làm sao?"
    action = ask(http, text)["next_action"].casefold()
    assert any(w in action for w in ("bỏ chọn", "hủy chọn", "deselect", "ctrl+d")), action
```
