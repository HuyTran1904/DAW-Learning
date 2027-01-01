# Nền tảng PC · v19.5–20.5

Nhánh `feature/project-learning-pc`, nền `d8b917e5f3f332af48eedae75322478d4009b8d3`. Ứng dụng V2, cùng sổ SQLite, bộ phát Web Audio và bộ xuất PCM. Không yêu cầu khóa API. Lệnh chạy trên Windows từ thư mục dự án đã có môi trường là `.\start-v2.cmd`. Vào Học tập → Bổ trợ → Nền tảng. Các đường dưới đây tính từ `/learn/foundation`.

Trước sửa, 25 kiểm thử Foundation và sao lưu qua. Ba ca mới trượt đúng ở lộ đáp án lưới, hết đề nghe và kết luận cấu trúc từ hai ô. Mỗi lượt dùng thư viện thử riêng, không ghi vào sổ thật. Xem thêm [lộ trình ban đầu](FOUNDATION-PC.md) và [bản đồ](audit/FOUNDATION_MAP.md).

| Mốc | Vào bài | Mã chính và thay đổi | Kiểm tra | Giới hạn |
|---|---|---|---|---|
| v19.5 | Tự luyện, Bản 16 ô | foundation_drills, foundation_journal, foundation_piece, FoundationPractice và FoundationPiece · ẩn đáp án, giữ trợ giúp theo nội dung, giữ đề ôn, chỉ vị trí lặp và nghỉ | 32 pytest, build, 12 Edge qua | Đánh dấu khoảng nghỉ từ bốn ô để nghe lại, không đo gu |
| v20.0 | Sáu chặng | api/foundation và FoundationPath · sáu chặng, sáu phần mở rộng, nghe và tự kiểm | 33 pytest, Vite và 1 Edge qua | Câu tự kiểm không cấp điểm |
| v20.1 | Phòng phím từ F02/F03 | VoicingLab, foundation, foundationScore, FoundationPiece · nghe, giữ A, đảo, nhập nguyên nốt, hoàn tác | 34 pytest, 282 Vitest, typecheck, 1 Edge qua sau nối bộ theo dõi sự kiện thật | Đoạn nhập giữ nguyên cao độ khi đổi giọng |
| v20.2 | Tự luyện → Mức thử | foundation_drills và FoundationPractice · nhận biết, dựng, vận dụng. Phân biệt phím, chính tả, tên nốt và phím chung | 35 pytest, Edge dựng âm giai qua sau đợi phát trọn âm chủ | Chọn nốt bằng bàn phím ảo, chưa đo thao tác tay |
| v20.3 | Hôm nay → Luyện tai nhanh | foundation_drills, FoundationPractice, audio · 10 nhóm nghe, phát chậm, so âm và giải thích | 36 pytest, Edge dừng giữa chừng và phát lại qua | Bù mức RMS chỉ giảm âm. Chưa xác nhận tai người |
| v20.4 | Bản 16 ô → Viết câu | PhraseTools và foundationScore · thế đảo, nghe lớp, tác động kick và bass, chọn điểm chuyển, nhập nhịp chia nhỏ | 36 pytest, typecheck, 5 Vitest, 1 Edge qua | Một đoạn nhập riêng mỗi ô. Thay đoạn cần xác nhận |
| v20.5 | Bản 16 ô → Mốc dự án | ProjectSteps, SelfStudy và foundation_piece · sáu sản phẩm, mở đúng lượt và ô sau bài bù, từ chối nháp cũ | 37 pytest, typecheck, lint, 2 Edge qua | Nghe và lý do là tự khai. Chưa có chấm nghệ thuật |

## Học và kiểm lại

- [Sáu chặng](http://127.0.0.1:8765/learn/foundation/path) có 6 chủ đề và 6 mục mở rộng. Chọn ví dụ để nghe, tự bấm phím hoặc lưới, tự kiểm rồi vào bài gốc. Đường học liên kết trực tiếp đến các bài F01–F03, A01.06 và A02.01. Đã đối chiếu thêm P02.03, P03.08 và I01.04 khi chọn nội dung. Không thêm ID vào 350 bài.
- [Bài bậc ii](http://127.0.0.1:8765/learn/self/F03.02) → Chọn hợp âm trong giọng. Thử hạ Fa♯ về Fa, sau đó sang Sol trưởng, chọn gốc La, bấm La–Đô–Mi, thử nối tới Đô–Mi–Sol. Nếu đề đòi cùng phím thì giữ đúng cao độ. Nghe riêng bass rồi chọn ô nhận. [Phòng phím](http://127.0.0.1:8765/learn/foundation/keys) có thể tách nốt, nghe khối và giữ A. Nhãn tĩnh trên phím là tên tham chiếu. Đáp án quãng còn xét cách viết. Nút 1/2 phát A/B khi đã giữ A, Esc dừng.
- [Tự luyện](http://127.0.0.1:8765/learn/foundation/practice?skill=grid) → chọn mức, nghe trọn, nhập tay. Mẫu và bài có trợ giúp không cấp kết quả độc lập. Nút Đề mới bỏ qua nội dung đã mở. Một lần xem ghi theo sổ, kỹ năng và nội dung, không cộng lần trả lời. Hai nội dung phù hợp mới hẹn 48 giờ, rồi 7 ngày từ lúc ôn đạt. Khi đến hạn, ưu tiên đề tự làm cả khi đang luyện nhận biết. Lịch gắn với hồ sơ. Đề đã sửa không được tính lại bằng cách đổi mã.
- [Luyện tai](http://127.0.0.1:8765/learn/foundation/practice?skill=ear&seed=4000) dùng cùng bộ phát. Chọn Trọng tâm nghe, phát A/B hoặc giảm tốc, chọn một đáp án hoặc báo chưa nghe ra. So nốt ba, tách bass và chọn sở thích ở câu phù hợp sau khi nộp. Tín hiệu RMS được giới hạn về mức đích khi đủ lớn. Không dùng kết quả này để kết luận mức nghe cảm nhận ngang nhau.
- [Bản 16 ô](http://127.0.0.1:8765/learn/foundation/piece) → Mốc dự án. Chọn mốc trước khi tự viết, ghi lý do, lưu nháp, nghe rồi nộp. Vào Viết câu để thử thế đảo, nghe từng lớp, nhắc hai ô, chọn điểm chuyển. Tab Sửa và xuất lưu số ô sửa, A/B và WAV. Muốn chuyển mốc, lưu ghi chú ở mốc cũ trước. Mỗi lượt đã lưu có thể xem lại trong Bằng chứng. Khi đi qua Bài bù, chọn Về ô đang sửa để phục hồi đúng phiên bản. Lưu tiếp tạo một bản mới.
- Các lớp lưới có bốn phách. Đoạn nhập từ bài luyện giữ nguyên sự kiện trong một ô 4/4 với 480 xung mỗi phách, theo BPM của tác phẩm. Tiết tấu được gán tiếng vỗ. Công cụ không tự biến phím ngoài giọng thành nốt thuộc giọng. Đoạn giữ cao độ tuyệt đối nên đổi chủ âm của lưới không chuyển giọng đoạn đó. Nhập lại vào ô có đoạn cần xác nhận thay đoạn. Hoàn tác giới hạn trong trình sửa. Nên giữ bản lưu trước khi đóng.
- Nếu đo WAV xuất ngoài ứng dụng, giữ tệp gốc riêng. Phép so khớp byte chỉ áp dụng cho cùng bản web. Trên bản giao khác, chỉ có số đo tín hiệu và tự khai, không suy số lớp, tên hợp âm hay chất lượng nghệ thuật.

## Phân biệt nội dung trong bộ đề

| Kỹ năng | Nhận biết | Tự dựng hoặc sửa theo vòng ban đầu, bỏ mẫu | Vận dụng |
|---|---:|---:|---:|
| Vị trí vỗ | 28 | 15 | 96 |
| Lưới tiết tấu | 2 | 19 | 64 |
| Quãng | 14 | 35 | 188 |
| Âm giai | 14 | 13 | 14 |
| Hợp âm | 14 | 20 | 629 |
| Tìm lỗi và sửa | 14 | 20 | 21 |

Chạy `tests/test_foundation_progress.py` để duyệt tổ hợp hữu hạn. Mỗi cột tính riêng. Không cộng giữa các mức. Ở phần quãng, gốc, độ dời có hướng và tên đích xác định một câu. Hợp âm dùng chủ âm, loại giọng, bậc, ràng buộc bass và cách giữ nốt chung. Không đếm các thế xếp được chấp nhận như các đề riêng. Bài công thức âm giai có 13 bối cảnh sau khi bỏ mẫu nhưng chỉ hai chuỗi bước khác nhau. Chúng không chứng minh người học đã chọn đúng phím ở các giọng đó. Phần vận dụng cần nhập đủ tám phím. Các bài nhận biết chỉ là bước đầu và không cấp mức tự dựng.

Các cột đếm khóa nội dung `identity` khác mẫu hướng dẫn của kỹ năng đó. Trong 189 tổ hợp quãng và 630 tổ hợp hợp âm ở mức vận dụng, mỗi nhóm có một tổ hợp trùng mẫu. Ở mức nhận biết lưới chỉ có hai vị trí nghỉ phân biệt. Số đề mới thực sự còn phụ thuộc nội dung người học đã thấy.

Ngoài vòng ban đầu có 192 mẫu nghe thêm khoảng trống và 128 lưới mới trước khi dùng đến kho vận dụng. Mười nhóm Luyện tai nhanh có 128 nội dung theo dữ liệu kích âm và câu hỏi. Các biến thể có cùng vị trí đổi vỗ không được đếm lại. Số tổ hợp cho biết độ phủ kỹ thuật, chưa chứng minh độ khó tương đương đối với từng người.

## Chạy lại trên Windows

Dùng PowerShell ở thư mục gốc và thư viện thử mới. Bộ E2E tạo máy chủ và SQLite riêng cho mỗi ca. Thư mục `pc-dist` tách bản kiểm thử khỏi `frontend/dist` của ứng dụng thường ngày. Biến chọn bản dựng riêng chỉ có hiệu lực với máy chủ thử `api.e2e`.

```powershell
$p = (Resolve-Path .venv\Scripts\python.exe).Path
$env:DAW_RUN = Join-Path $PWD (".local-grading\foundation20\" + [guid]::NewGuid())
New-Item -ItemType Directory -Force $env:DAW_RUN | Out-Null
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "test.db"
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:GEMINI_API_KEY = $null
$env:GOOGLE_API_KEY = $null
$env:DAW_GEMINI = "0"
$env:DAW_OLLAMA = "0"
& $p -m tools.audit_foundation
& $p -m pytest -q --tb=short tests/test_foundation_audit.py tests/test_foundation_drills.py tests/test_foundation_journal.py tests/test_foundation_piece.py tests/test_backup10.py tests/test_foundation_progress.py tests/test_selfstudy.py tests/test_depth91.py tests/test_study_catalog35.py tests/test_projects16.py tests/test_project_coach.py tests/test_project_handoff.py tests/test_song38.py
& $p -c "from api.contracts import models; from pathlib import Path; assert models()==Path('frontend/src/models.ts').read_text('utf8')"
Set-Location frontend
npm.cmd run lint
npm.cmd run test:unit -- --maxWorkers=2
$env:DAW_PC_ISOLATED_BUILD = "1"
npm.cmd run build -- --outDir "$env:DAW_RUN/pc-dist"
node .\node_modules\@playwright\test\cli.js test foundation.spec foundation-path.spec home10.spec home-resume10.spec project16.spec project17.spec selfstudy.spec journey.spec --grep '@pc' --workers=2
Remove-Item Env:DAW_PC_ISOLATED_BUILD
Set-Location ..
git -c core.safecrlf=false diff --check
```

## Đối chiếu nghiệm thu PC

| Mã | Bằng chứng và phạm vi kết luận |
|---|---|
| T01 | Edge `foundation-path.spec.ts` mở trên máy chủ mới, chặn URL ngoài máy và endpoint AI. Từ lưới sang nháp, tải lại, xuất WAV và đo lại cùng bản. Python `test_no_outbound` chặn kết nối khi đọc bài. Máy Windows vẫn có thể có mạng ở tiến trình khác. |
| T02 | `foundation.spec.ts` mở đề lưới 1 ở chế độ kiểm tra, ô 1 trống, lời giải chưa hiện. Xin gợi ý, tải lại, xem lời giải, chuyển đề. `foundation-path.spec.ts` kiểm sửa đúng có hỗ trợ và vào lại kiểm tra sau khi dựng âm giai. Python kiểm sáu dạng. |
| T03 | `test_foundation_journal.py` kiểm cùng thao tác và lần bấm lặp. `test_foundation_progress.py` kiểm đổi mã trùng nội dung, mở nghe không ghi điểm. Edge mở hai tab, máy chủ từ chối lưu trên bản cũ và tab hai giữ nội dung chưa lưu. |
| T04 | Đã xin trợ giúp hết 15 đề nghe cũ. Thử hàng trăm mẫu trước hạn, giữ được đề mới và đến đúng giờ có thể tự làm. Kiểm trường hợp đang ở buổi nhận biết khi đến hạn và việc chọn liên tiếp 45 đề quãng mà chỉ xem. |
| T05 | Kiểm bằng đồng hồ kiểm thử truyền vào Python. Hai kỹ năng, hồ sơ và sổ tách đúng, ôn 48 giờ, 7 ngày, hoãn, sai, sửa và gợi ý. Sổ cùng hồ sơ dùng chung lịch kỹ năng, không dùng chung nháp. Chưa có theo dõi người thật qua một tuần. |
| T06 | `test_structure`, `test_complete_bank` và `test_voicing_range_and_inversion` kiểm bước sai dù tổng vẫn là 12, tên khác nhưng cùng phím, sai bass, giữ phím so với giữ tên, thế đảo và vùng phím. Dùng các quy tắc cao độ, không gán cảm xúc. |
| T07 | Edge dừng trước khi hết tiếng, đổi lượt, giả lập thiếu thiết bị. Với bài sửa, phải nghe A rồi B. Sửa tiếp kể cả sửa ngược về giá trị trước vẫn phải nghe B lại. Thử tự động chỉ chứng minh trình phát chạy đủ. |
| T08 | Edge và Vitest kiểm giữ thế đảo, điểm vào 360 xung ở giữa phách, xác nhận thay đoạn, hoàn tác, lưu và tải lại. Nguồn phát và WAV cùng đọc sự kiện đã lưu. |
| T09 | Python đối chiếu chỉ ô 1 và 9, lặp nguyên, đổi lớp và chọn điểm chuyển ở ô 5. Với khoảng nghỉ dài, giữ quyền nộp và yêu cầu nghe lại, không cấp xác nhận dựa trên độ dài lời giải thích. Người nghe quyết định giá trị của khoảng nghỉ. |
| T10 | Edge A/B và xuất, nạp lại, đổi kick, nạp WAV cũ rồi xuất mới. Chỉ đúng bản mới khớp lại. Tệp ngoài vẫn giữ được để tự so và xem thông tin tín hiệu. |
| T11 | Đã tạo tệp lưu thử bằng các mô-đun Foundation và sao lưu đọc từ Git tại `d8b917e`. Phục hồi bằng mã hiện tại, chạy nâng cấp hai lần, sao lưu và phục hồi lần nữa. Đối chiếu nguyên hàng SQLite của cả hai bảng Foundation với tệp nguồn. Giữ hai lượt lưới, hẹn 173000 theo giờ thử, cờ xác nhận, nháp, bản nộp và ô 9. Xem thêm ca tự động `test_legacy_event_shape_and_backup_twice` và `test_v18_notebook_before_and_after`. |
| T12 | Kiểm 1280×720 và 1440×900 ở Phòng phím, phím nóng, dừng tiếng, bài bù trở về đúng bản và ô. `selfstudy.spec.ts` duyệt mục lục 35 học phần, mở 350 bài bằng Enter, so tiêu đề, mục tiêu nghe và focus khi trở về. Nhóm dự án kiểm Bốn ô, demo, phối cho ca sĩ, phóng 100–200%. Đối tác trong kịch bản là tình huống thực hành. |

### Lỗi tái hiện được và cách kiểm sau sửa

- Vào Tự luyện → Đặt tiết tấu với `seed=1`. Trước sửa đề tự làm in vị trí kèm độ dài. Nay chỉ người học yêu cầu trợ giúp hoặc xem phản hồi sau nộp mới thấy đáp án. Đổi sang đề kiểm tra sau bài vừa làm xong không giữ đáp án cũ.
- Mở bài quãng và bấm Đề mới nhiều lần mà chưa trả lời. Trước sửa có thể xoay giữa hai câu. Đến hạn ôn trong Luyện tai nhanh từng dẫn tới câu nhận biết khác. Đã tách tập nội dung đã mở, có trợ giúp và tự làm. Số lần xem không cộng số lần trả lời.
- Để trống 14 ô ở giữa các sự kiện, hoặc chọn điểm chuyển khác ô 9. Bằng chứng xét khoảng nghỉ và so phần sau với mẫu lặp tính từ điểm chuyển đã chọn. Không lấy việc có đủ lớp để đánh giá cách phát triển ý.
- Mục lục mới chia học phần. Hai ca cũ tìm phần tử của mục lục cũ. Cập nhật thao tác lọc và di chuyển theo học phần, giữ so khớp từng bài và kiểm tra trả focus.
- Dựng lại giao diện trong lúc ứng dụng khởi động từng làm FastAPI dừng khi thiếu thư mục assets. `api/main.py` giữ API và báo 503 cho giao diện chưa sẵn sàng, tự phục vụ tệp khi đã có. Ca mới kiểm cả hai thời điểm. Khi một bản dựng đang được ghi vào thư mục chung, Edge từng nhận 503 ở A01.10 và ca so hai bản dự án. Dùng bản dựng riêng theo lệnh trên để tránh thay tài nguyên đang kiểm.

## Kết quả kỹ thuật trên Windows

- **PASS** Kiểm kê 350 bài, 35 học phần, 6 cấp, 65 liên kết kỹ năng. Không thêm mã bài. Không sửa Streamlit, Coach hay cấu hình dịch vụ AI.
- **PASS** Python 470/470 trong 13 tệp ở lệnh trên. Bao gồm giải lại đề nghe từ vị trí phát thực trong dữ liệu A/B và dựng lại lưới từ thời điểm, độ dài từng tiếng để kiểm chéo bộ chấm. Mô hình OpenAPI khớp `frontend/src/models.ts`. Đọc thử tệp cũ hai vòng đều qua.
- **PASS** ESLint, TypeScript, Vite và 283/283 Vitest trong 36 tệp. Có cảnh báo Starlette/AnyIO về tên cũ của BlockingPortal, chỉ thị use client trong React Router và gói JS chính 619,62 kB sau rút gọn. Chưa đánh giá tốc độ trên máy cấu hình thấp.
- **PASS** Kiểm thử bố cục bằng Edge trên năm màn hình ở cả 1280×720 và 1440×900. Đo chiều cao và chiều rộng tài liệu, chiều rộng vùng thao tác, kiểm cột phải 320–340 px, cuộn, trạng thái phản hồi, focus, lỗi trang và console. Đã xem ảnh. Cột phải dùng chung vùng cuộn với phần làm bài. Ưu tiên phím nghe trên lưới, chỉ báo đúng mới dùng màu xanh. Đã sửa thông báo có A khi chưa lưu, thay ký hiệu vị trí bằng tên tiếng, phách và xung, dịch nút đo WAV. Mỗi ô chỉ có một đoạn nhập. Khi thao tác trên màn hình thấp, một số phần phụ và bằng chứng cần cuộn bên trong vùng học.
- **PASS** Bản dùng hằng ngày `frontend/dist` khớp cả 68 tệp của bản kiểm tra riêng. Đã khởi chạy `api.preview` với thư viện thử trên 127.0.0.1:8765, nhận 200 cho Hôm nay, Sáu chặng, Phòng phím, Tự luyện và Bản 16 ô. API lộ trình có 12 mục. Đã dừng riêng tiến trình thử. Lệnh `.\start-v2.cmd` phục vụ bản đã dựng. Khi lấy mã sang máy Windows khác đã cài phụ thuộc, chạy `npm.cmd --prefix frontend run build` từ gốc trước khi mở.
- **MOCK** Lỗi thiết bị âm thanh, sự cố gửi và nhận dữ liệu, đồng hồ lịch ôn, nhánh giáo viên mô phỏng của kiểm thử dự án cũ. Các phép thử này không dùng để kết luận tai nghe, kết quả học sau một tuần hay năng lực của AI thật.
- **NOT RUN** Gemini thật, thiết bị âm thanh vật lý, thao tác bên trong FL Studio, cảm nhận mức âm giữa các phiên bản, độ khó tương đương và tác động đào tạo với người mới. [Phiếu quan sát năm người](FOUNDATION-PILOT.md) để trống. Chưa chạy toàn bộ bộ kiểm thử ngoài phạm vi hồi quy đã liệt kê.
- Các tệp cục bộ ở `.local-grading/foundation20` gồm `releasepy.log`, `deliveryunit.log`, `delivery.log`, `savecheck.log`, `compat.log`, `smokepc.log` và `gallery.html` với 15 ảnh. Những tệp này nằm ngoài Git.

### Chốt hồi quy Edge

**PASS sau chạy lại** 62/62 ca phân biệt theo tệp và tên ca. Gồm 22 Foundation, 12 dự án cơ bản, 21 dự án nâng cao, 4 tự học, 2 Hôm nay và 1 hành trình. Edge chạy ẩn trên Windows với GPU trình duyệt bị vô hiệu hóa. Không cộng trùng lượt chạy.

**FAIL đã xử lý** Lượt đầu trên bản giao cuối có 58 qua và 4 lỗi chọn nút. Khi chưa có bản A, câu hướng dẫn chứa cùng chuỗi “Lưu nháp” với nút, khiến Playwright dừng vì tìm thấy hai phần tử. Đã chọn đúng vai trò nút và tên đầy đủ. Cả 5 ca chạy lại trong `savecheck.log` đều qua, gồm đủ 4 ca lỗi. Sau khi làm rõ phản hồi cho lớp lặp ở ô 5 hoặc 9, chạy lại 470 ca Python và 3 ca Edge liên quan, tất cả qua trong `evidencepy.log` và `evidence.log`. Ảnh Bằng chứng cho thấy liên kết nghe lại ô 9 của trống và ô 12 của bass. `git diff --check` qua. Không còn ca lỗi chưa xử lý trong nhóm đã nêu.
