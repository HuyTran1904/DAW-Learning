# Tự sửa bản phối cùng Coach · Windows PC

Ngày kiểm 30–31/12/2026. Mã nguồn nền `feature/project-learning-pc` tại `4d429c98271e676567241c97d29d22057d1b6306`. Đây là thay đổi cục bộ, chưa phát hành. Dữ liệu thử tách khỏi sổ học viên.

## Chạy và tự kiểm trong 10 phút

Xem [cài đặt Windows](v15/SETUP-WINDOWS.md) nếu máy chưa có Python, Node và Edge. Sau khi cài phụ thuộc, mở PowerShell tại thư mục gốc.

```powershell
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m api.preview --test
```

Dùng cửa sổ riêng tư tới http://127.0.0.1:4173/today. Máy chủ thử dùng thư viện tạm. Nếu muốn mở ứng dụng bình thường sau khi build, chạy `.\start-v2.cmd` và vào http://127.0.0.1:8765/today. Không cần khóa API. Đóng máy chủ thử bằng Ctrl+C sau khi kiểm.

| Thời gian | Thao tác | Điều cần đối chiếu |
|---|---|---|
| 0–2 phút | Mở [Thử làm nhạc ngay](http://127.0.0.1:4173/learn/try), tạo sổ, mở **Coach dự án**. Hạ âm lượng. Bỏ tiếng vỗ cuối ở ô bốn. | Dùng 1 và 2 để đổi bản. Mở **Nghe ẩn tên**, để từng phương án phát có tiếng. Gõ tay qua điểm nghỉ, ghi phách và điều nghe được rồi mới hiện tên. Esc đóng lượt. |
| 2–4 phút | Nêu một giả thuyết, lưu nháp. Về **Hôm nay** và tiếp tục đúng nháp. Thử đi hết sáu bước, lưu kết quả. | Còn phách và chữ đã viết. Lượt mới giảm gợi ý. Nếu chưa phân biệt được, giữ nguyên đánh giá đó. |
| 4–6 phút | Mở [Demo](http://127.0.0.1:4173/learn/demo) và chọn tình huống. Thử chọn chỉ có stereo, thiếu mốc hoặc mốc ngoài tệp. | Coach hỏi thêm. Mở đúng WAV để nghe lại. Với bè, đọc hai nốt cùng lúc từ Piano roll. Với mức nghe, nghe mốc chính, cân thử theo RMS rồi nghe ẩn tên. |
| 6–9 phút | Với ba bản tự thu đã chuẩn bị, mở [Phối cho ca sĩ](http://127.0.0.1:4173/learn/brief). Ghi yêu cầu, so A/B và lưu lựa chọn B. Tại **Thử C và chọn bản giao**, giữ nguyên B, thử giảm đường gửi reverb ở một câu trên bản sao C. | Ghi đúng mốc của bạn và một câu đối chứng. Nghe cả hai bản ở từng mốc, giữ mức tương đương. Chỉ ghi tác dụng phụ bạn thực nghe. Nếu chọn bỏ C, thử chốt B ở **Bản giao cuối**. Viết nháp riêng cho ca sĩ. |
| 9–10 phút | Điền nguồn, quyền, ghi công, ký hiệu hai bản, mở thử bản có giọng và bản tập, kiểm cả stems nếu đã hẹn. Tự kiểm gói B, lưu, tải lại rồi xem lịch. | Đúng lựa chọn và phiên bản, vẫn còn lần thử C và nháp riêng. Đổi điều kiện stems phải kiểm lại. Không có WAV thì chỉ thử ghi sổ, bỏ trống điều chưa kiểm. |

Mốc 0:25 và 0:42 chỉ dùng trong ca kiểm thử tổng hợp 65 giây. Tình huống so lời và độ rộng là lựa chọn tự báo trong đề mô phỏng. Tín hiệu sin thử đường phát không có ca sĩ.

## Tự học khi tắt AI

Trong phòng nghe, 1/2 đổi nguồn, L bật hoặc tắt lặp, Esc dừng. Space phát hoặc dừng khi focus ở vùng làm việc. Khi focus trên nút, Space kích hoạt nút đó. Trình duyệt giữ phím nhập cho ô văn bản. Trên màn hình hẹp, cuộn riêng khung nghe và cột Coach. Nút Lưu phiên bản ở thanh dưới. Sau tải lại, mở lại WAV đã dùng để nghe. Nội dung PCM không lưu trong sổ.

| Tình huống | Một thay đổi và dấu hiệu cần kiểm | Bài gốc / lựa chọn khác |
|---|---|---|
| Nhịp | Đổi đúng một tiếng vỗ, kiểm vị trí ở phách khác | F01.01 / F04.05 |
| Từ vòng lặp đến điệp khúc | Tắt một lớp trước điệp khúc. Gõ qua chỗ chuyển để kiểm độ liền | P06.04 / P06.07 |
| Chữ cuối bị chìm | Thử giảm riêng đường gửi. So lại không gian ở câu khác | I06.06 / A05.04 |
| Kick và bass | Giữ kick, rút một nốt bass. Kiểm đà ở ô sau | P03.05 / I06.05 |
| Giai điệu và bè | Từ nốt do bạn ghi, thử dời một nốt đệm. Kiểm sức căng có chủ đích | F03.03 / A01.01 |
| Bản lớn hơn | Cân mức nghe, giấu tên. Đảo thứ tự và thử đoạn khác | F05.05 / I07.01 |

Từng bước có giải nghĩa và ví dụ. Ít gợi ý giữ một giả thuyết. Tự làm khởi đầu ẩn gợi ý, yêu cầu xử lý thay đổi từ khách. Người học có thể đổi mức và chọn bài khác. Một lượt tự nhận xét không cấp kỹ năng. Ở **Làm lại**, xem lý do, lưu kết quả, chọn lượt mới hoặc quay về dự án. Giữ nguyên lịch ôn sau 48 giờ và 7 ngày tính từ lần đủ điều kiện đầu tiên trong sổ. Thử đề khác. Có thể ẩn gợi ý cá nhân rồi lưu để giữ lựa chọn.

## Kiến trúc và bảo toàn dữ liệu

- **Trước khi sửa.** Kiểm lại Git, quy ước, luồng giao diện, hợp đồng và kiểm tra lưu trữ. Nhóm nền 22 Python, 9 Vitest và build qua. Tái hiện V01 tệp đo muộn chui sang sổ khác và V04 mức 0 vẫn cho hiện đáp án. U09 cũ kiểm phòng nghe, chưa bao phủ tệp giao.
- **Phát và đo.** `audio.ts` dựng lưới, Web Audio theo dõi mức và vị trí. `AudioSession` giữ WAV trong phiên. `region17.ts` đo RMS, đỉnh và cân nghe bằng giảm mức. `ListeningRoom` dùng Canvas và đồng hồ phát, `SignalGate` chỉ cộng đoạn có tín hiệu và tiến độ hợp lệ. Ngưỡng WAV bằng giá trị nhỏ hơn giữa 240 ms và 55% độ dài, vùng tối thiểu 250 ms. Nhảy quá 120 ms, mute, im lặng hoặc mất trạng thái phát sẽ ngắt quãng tính. Không kiểm tra loa, tai người nghe, LUFS hoặc chất lượng phối qua cổng này.
- **Liên kết.** `DeliveryFiles` hủy việc cũ, kiểm chủ sở hữu trước khi ghi. `handoff.ts` và `api/projects16.py` tách bản nền, quyết định về C, vai trò giao và tự kiểm. Đổi lựa chọn hoặc nội dung tệp liên quan làm mất hiệu lực đúng liên kết. Bản tự khai thiếu mã PCM được ghi riêng. Tạo vòng sửa từ C dùng vị trí B cho bản nền mới, giữ lịch sử cũ. Đổi nhãn bước 5 trong kiểm thử để phản ánh việc có thể giao A, B hoặc C. U10 đợi tín hiệu thật ở từng phương án.
- **Sổ.** Dùng tiếp SQLite `project_v16`, từng phiên bản bất biến, kèm khóa thao tác và kiểm tra phiên bản cha. Không sửa hay xóa hàng cũ. `coachId` nhận diện lượt, `coachRef` trỏ bản lưu tự nhận xét. Hồ sơ, sổ và loại bài là biên của trí nhớ. Trùng PCM, đổi tên, đổi thứ tự, cùng biến thể hoặc chỉ ghi chú không chứng minh đề mới. Không gán yếu từ một lượt. Sổ cũ có `refPack` gắn C vẫn đọc theo nghĩa cũ. Giữ giới hạn 144 trường, 700 ký tự mỗi giá trị và 3 WAV. Khôi phục ZIP sang thư viện riêng, không ghi đè thư viện hiện hành.
- **Chia sẻ.** Markdown, HTML và ZIP tách bản thử C khỏi bản giao. Kiểm nội dung, quyền và mã mẫu trước khi xuất cặp minh chứng. HTML văn bản không đính kèm âm thanh. ZIP có audio dùng hai bản trước/sau đã cho phép. Chỉ chép nháp phản hồi sang kết quả công khai khi bấm nút. Kiểm lại nội dung trước khi chia sẻ. Không tự gửi, không xác nhận khách đã duyệt.
- **Coach.** `api/project_coach.py` chọn bài qua catalog tự học và liên kết kỹ năng hiện hữu. Tách mô tả, phiếu nhập tay, số đo tệp, điều chưa rõ, giả thuyết và phép thử. Phòng luyện tai dùng xáo trộn và phản hồi tại máy. Với hòa âm, người học đọc nốt từ MIDI, Coach không tách bè từ stereo. Phân tích WAV/MIDI chuyên sâu của MixCoach vẫn ở Studio.
- **AI tùy chọn.** **Khoanh vùng** hoặc **So lại → Hỏi thêm → Xem trước khi gửi** tạo phiếu cục bộ qua `projects16/preview`. Chỉ lấy mã tình huống, mức hỗ trợ và lựa chọn kết quả. Máy chủ dựng câu hỏi, mã tham chiếu ngẫu nhiên và thao tác từ danh sách nội bộ. Không gửi câu tự do, tệp, mốc cá nhân, sổ, giá hay danh tính. Dùng lại Tutor, phiếu hết hạn, hạn mức và trình kiểm tra của teacher15. Khi đã được cấp quyền hằng ngày hợp lệ vẫn cần xác nhận gửi. Với dự án, model chọn cách giải thích và câu hỏi trong tập câu an toàn của tình huống. Không tự chấm, ghi vào sổ hay quyết định giao. Đổi dữ kiện sẽ bỏ lượt cũ. Khi lỗi, giữ hướng dẫn trên máy.

## Nghiệm thu kỹ thuật

Chạy tại thư mục gốc với Edge và môi trường riêng. Các ca trình duyệt dùng máy chủ FastAPI và SQLite tạm. So sánh mô hình dùng bộ mô phỏng HTTP. Không cấp quyền cho thư viện thật. Tránh dựng giao diện đồng thời với test biên nhận vì quyền AI gắn với mã nhận diện bản dựng.

```powershell
$env:GEMINI_API_KEY = $null
$env:GOOGLE_API_KEY = $null
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit -- --maxWorkers=2
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -c "from api.contracts import models; from pathlib import Path; assert models() == Path('frontend/src/models.ts').read_text(encoding='utf-8')"
.\.venv\Scripts\python.exe -m pytest -q --tb=short tests/test_projects16.py tests/test_evidence17.py tests/test_backup10.py tests/test_project_handoff.py tests/test_project_coach.py tests/test_classroom.py tests/test_selfstudy.py tests/test_song38.py tests/test_self_catalog.py tests/test_depth91.py tests/test_curriculum.py tests/test_teacher15.py tests/test_dialogue151.py tests/test_evidence151.py tests/test_guidance151.py tests/test_packets15.py tests/test_reteach151.py tests/test_scope151.py tests/test_gain15.py
Push-Location frontend
node .\node_modules\@playwright\test\cli.js test coach-practice.spec project17.spec project16.spec home10.spec home-resume10.spec song38.spec self-links.spec selfstudy.spec independent.spec projects.spec zoom-pc.spec session-pc.spec journeys15.spec --grep '@pc' --workers=2 --output=../.local-grading/pc18/edge-recheck
Pop-Location
```

Dùng phiên PowerShell riêng để không ảnh hưởng cấu hình của cửa sổ khác. Log kiểm thử ở `.local-grading/pc18/`, không đưa lên Git. Đã kiểm FastAPI khớp models.ts, 350 ID, 35 học phần, 6 cấp, 65 kỹ năng. Python 967/967 trên cùng mã nhận diện đầu và cuối lượt, có cảnh báo deprecation của Starlette/AnyIO. Vitest 275/275 trong 34 tệp, lint, TypeScript và build qua. Vite bỏ qua chỉ thị “use client” của React Router. Edge headless qua 70/70 trong khoảng 6,3 phút trên giao diện Hôm nay mới. Ba ca bổ sung về chủ đề, ZIP tắt AI và ZIP có AI mô phỏng đều qua. Ca bổ sung về chuyển sang ngoại tuyến khi có lời giảng ngoài phạm vi cũng qua. Có ca trùng giữa các lần chạy nên không cộng chúng thành số kiểm thử độc lập. Sau đó thu gọn bố cục 720p và kiểm lại nhóm bị ảnh hưởng.

**Các lỗi đã gặp trong quá trình làm.** V01 và V04 có kiểm thử trượt trước sửa. V02 ban đầu nhập lại chính giá trị cũ, sau đó sửa ca kiểm để thật sự đổi nháp. Đã sửa lỗi thu hẹp kiểu dữ liệu hướng dẫn ở TypeScript, hợp đồng chủ đề bằng danh sách có kiểu, ESLint ở phím Space, trạng thái Tutor trùng locator của lưu sổ và nút tối mất tương phản. Một máy chủ thử nạp lớp preview trong lúc đang viết mã và hai ca biên nhận chạy trùng khi Vite đổi build từng trượt. Đã tách thứ tự và chạy lại. Không tắt bảo vệ khóa bản dựng. Cấu hình người dùng sau mốc đầu có thêm StudioShell và TodayHeroCard, nên kiểm cả luồng mới và trang Học tập.

Log cục bộ gồm `pcpy.log`, `lastpy.log`, `finalstatic.log`, `releasecheck.log`, `extra.log`, `scope.log` và `lastpc.log`. Lệnh Edge trên chạy danh sách hiện tại, đã có thêm ba ca so với lần chạy 70. Lệnh kiểm lại giao diện sau khi thu gọn, chạy trong frontend sau khi build, là `node .\node_modules\@playwright\test\cli.js test coach-practice.spec project17.spec project16.spec home10.spec -g 'V0[1-9]|V1[0-4]|U01|T01|T02|First session personal' --workers=2 --output=../.local-grading/pc18/lastpc`.

Mỗi dòng chỉ đánh giá hành vi ghi trong bảng. Tệp Python ở tests/, Vitest ở frontend/src/, Edge ở frontend/e2e/. MOCK chỉ ranh giới dịch vụ mô phỏng hoặc lỗi do kiểm thử tạo ra. Các chỉ số kỹ thuật không đánh giá khả năng nghe, tiến bộ thật hay thu nhập.

| Mã | Trạng thái | Ca kiểm và căn cứ |
|---|---|---|
| T01 | PASS | work16.test.ts và project16.spec.ts, PCM từ nhịp tổng hợp chỉ khác tại phách sửa, lưu và mở lại lưới. |
| T02 | PASS | StudyHome.test.ts và project16.spec.ts, liên kết đúng theo đầu vào của hồ sơ thử. |
| T03 | PASS | project16.spec.ts, tiếp tục sổ và nháp qua màn hình. |
| T04 | PASS | project16.spec.ts, clap và ba lượt EQ khởi động không hoàn thành dự án. |
| T05 | PASS | project16.spec.ts và test_song38.py, tách chờ kiểm và đã tự kiểm. |
| T06 | PASS | project16.spec.ts, thay mục tiêu báo kiểm lại, chặng bỏ cần lý do. |
| T07 | PASS | StudyHome.test.ts và project16.spec.ts, chọn bài nền từ tình huống, cùng đích ở hai trang. |
| T08 | PASS | project16.spec.ts, lọc 15 phút, bỏ lọc và trả về 350 bài. |
| T09 | PASS | studyReview.test.ts và project16.spec.ts, đồng hồ thử cho mốc 48 giờ, 7 ngày và lưu lại ghi chú. |
| T10 | PASS | project16.spec.ts, đề ca sĩ mô phỏng, phản hồi chỉ xuất hiện sau khi lưu lựa chọn. |
| T11 | PASS | project16.spec.ts, work16.test.ts, WAV thử, thiếu tệp và phiếu theo phiên bản. |
| T12 | PASS | test_projects16.py và project16.spec.ts, hồ sơ trùng tên dự án và hai tab xung đột. |
| T13 | PASS | project16.spec.ts, Markdown tách thông tin riêng và hai sổ việc tự khai. Không có giao dịch. |
| T14 | PASS | project16.spec.ts và test_backup10.py, tải ZIP, xem trước và phục hồi riêng. |
| T15 | PASS | project16.spec.ts, home-resume10.spec.ts và zoom-pc.spec.ts, ngắt yêu cầu, mô phỏng thiếu thiết bị và kiểm focus. |
| U01 | PASS | project17.spec.ts, lưu biến thể không WAV, tải lại và nghe ẩn tên trong hồ sơ mới. |
| U02 | PASS | project17.spec.ts, phiếu bản 1 và căn cứ A/B còn sau khi thay C và tải lại. |
| U03 | PASS | project17.spec.ts và evidence17.test.ts, đổi tên, thay B, lấy bản lịch sử làm nháp mà không chuyển kết luận. |
| U04 | PASS | evidence17.test.ts, test_evidence17.py và project17.spec.ts, WAV 65 giây, 1:04, 1:05, 9:59, 0:60, 0:05 và 00:05. |
| U05 | PASS | project17.spec.ts, hai nút × hai lỗi mô phỏng. Với lỗi mất phản hồi, route.fetch gửi thật, đọc sổ qua API xác nhận SQLite đã ghi, rồi mới abort. Kiểm cùng payload và đúng một bản sau tải lại. |
| U06 | PASS | project17.spec.ts, project16.spec.ts và test_projects16.py, chặn tạm phản hồi, sửa trong lúc chờ, tranh chấp hai tab và tách hồ sơ. |
| U07 | PASS | test_evidence17.py, sổ không liên kết kiểu cũ, phiếu đổi bản trước nâng cấp, tham chiếu mới, phục hồi, ghi tiếp và từ chối archive có liên kết sai. |
| U08 | PASS | region17.test.ts và project17.spec.ts, sóng sin 200 Hz, 44,1 kHz, tỷ lệ biên độ 2:1, sai số chênh RMS dưới 0,01 dB so với 6,02 dB. Kiểm im lặng, 120 ms và tệp hỏng. |
| U09 | PASS | project17.spec.ts, đổi nguồn khi lặp, căn 0:12 với 0:21, dừng khi rời, trả kết quả đọc muộn và đổi sổ. |
| U10 | PASS | project17.spec.ts, hộp thoại ẩn tên và hình, hai phương án, chưa phân biệt, đổi phách hoặc mốc rồi làm lại. Không chấm cảm thụ. |
| U11 | PASS | project17.spec.ts, so B/C tại 0:25 và 0:42, chọn bỏ C trong đề mô phỏng, thiếu giọng, instrumental và stems, phát hiện hai bản giao trùng sau đổi tên. |
| U12 | PASS | project17.spec.ts, HTML khớp xem trước, ký tự HTML là văn bản, từ chối WAV sai và thiếu quyền. Kiểm CRC ZIP, bỏ chunk JUNK, mở hai WAV 65 giây ở chế độ offline. |
| U13 | PASS | project17.spec.ts, Edge zoom 100%, 125%, 150%, 200%, focus và lưu bằng bàn phím. Mô phỏng NotAllowedError khi phát. |
| V01 | PASS | coach-practice.spec.ts, trì hoãn đo tệp giao, A → B và A → B → A, hai hồ sơ trùng tên sổ, lỗi đường truyền mô phỏng. |
| V02 | PASS | coach-practice.spec.ts và project17.spec.ts, quay lại B sau C và kiểm B, A, C, mở vòng sửa tiếp. |
| V03 | PASS | test_project_handoff.py, evidence17.test.ts, coach-practice.spec.ts, tách thay C với thay B, stems, thay tệp giao, lý do và sửa chữ. |
| V04 | PASS | signalGate.test.ts, coach-practice.spec.ts và U13, mute, mức 0, vùng im lặng, tua, lỗi quyền phát và nghe lại hợp lệ. |
| V05 | PASS | project17.spec.ts, đổi clap, nghe ẩn tên, ghi, mất phản hồi lưu, mở lại nháp từ Hôm nay, làm lượt mới. |
| V06 | PASS | test_project_coach.py, đủ và thiếu ở sáu tình huống, tra bài gốc và bài khác. project17.spec.ts kiểm gợi ý từ mục tiêu, nốt nhập tay, thay đệm, cân RMS, nghe ẩn tên và tải lại. |
| V07 | PASS | project17.spec.ts và test_project_coach.py, stereo, thiếu nốt, mốc ngoài tệp, hai mốc trùng. |
| V08 | PASS | project17.spec.ts, thử B/C ở hai vùng, giữ B, nháp khách, tự kiểm gói, lịch và tải lại. Không yêu cầu teacher15. |
| V09 | PASS | test_project_coach.py, project17.spec.ts, khóa thao tác, ghi thành công rồi mất phản hồi, xung đột, không dời lịch gốc. |
| V10 | PASS | test_project_coach.py và project17.spec.ts, hai căn cứ độc lập, ẩn gợi ý, nhận xét ở đề khác, cách ly hồ sơ. |
| V11 | PASS | MOCK. test_project_coach.py và coach-practice.spec.ts, hợp lệ, quá hạn, timeout, sai JSON, mốc/bài/kết luận bịa và thay WAV khi chờ. Phản hồi ngoài phạm vi bị chặn, giả thuyết tại máy vẫn lưu và mở lại được. |
| V12 | PASS | MOCK. coach-practice.spec.ts kiểm dữ liệu gửi. project17.spec.ts kiểm hai vai trò B/C, quyền và bản xuất chỉ văn bản hoặc có audio trong cả hai cấu hình tắt AI và mô phỏng. |
| V13 | PASS | test_project_handoff.py và test_project_coach.py, ZIP tạo bằng cấu trúc trường v17, ZIP có ghi nhớ mới, đọc, so sánh, ghi tiếp và kiểm thư viện gốc không đổi. Qua API, nháp 144 trường và 700 ký tự được giữ nguyên sau khi từ chối trường thứ 145, ký tự thứ 701 và nội dung vượt 256 KiB. Chưa thử ZIP cá nhân. |
| V14 | PASS | project17.spec.ts, Edge với 4 mức zoom, mở bằng bàn phím, Esc, dừng khi điều hướng, mở đúng bước và thấy nút lưu. |

## Xem bằng chứng

Sau khi thu gọn phòng nghe và ghi rõ tốc độ của mẫu nghe riêng trên Hôm nay, nhóm Edge liên quan qua **22/22**. Ở 1280×720, hai nút Dừng nghe WAV và Nghe ẩn tên đều nằm trọn trong khung. Đã thử zoom trình duyệt 100%, 125%, 150% và 200%. Nhóm Python cuối qua 967/967. Ca giới hạn yêu cầu vừa bổ sung được chạy riêng cùng các ca còn lại của `test_project_coach.py` trong `bounds.log`, qua **17/17**, gồm 16 ca trùng với nhóm trước. Sau khi bổ sung, lệnh Python trên sẽ chọn thêm một ca. Bảng dưới mốc kiểm kỹ thuật bao gồm 15 mục T, 13 mục U và 14 mục V.

Trong thư mục cục bộ `.local-grading/pc18`, mở `gallery.html` để chọn từng ảnh. Hai cỡ màn hình kiểm tra là 1280×720 và 1440×900. Các ảnh `intro` ghi bài đầu, `coach` ghi lúc nêu giả thuyết, `missing` ghi giới hạn khi chỉ có stereo, `trade` ghi đánh đổi ở hai mốc, `pack` ghi tự kiểm B và `recall` ghi căn cứ của hai lượt độc lập. Chỉ dùng dữ liệu thử. Nhật ký và ảnh ở máy này không được đưa vào Git. Khi chạy lại Playwright, ảnh nằm trong thư mục chỉ định bằng `--output`.

## Giới hạn

- **NOT RUN** với Gemini thật, không phát sinh chi phí. MOCK chứng minh đường truyền qua Tutor, lọc phản hồi và chuyển về hướng dẫn cục bộ. Chưa đánh giá độ tự nhiên của phản hồi thật.
- **NOT RUN** với FL Studio, thiết bị nghe, giọng thật và người học thực tế. Dùng [phiếu trống cho 15 người](PROJECT-TRIAL-PC.md) khi có đồng ý và dữ liệu phù hợp. Cần nghe độc lập trước khi xem quyết định.
- **NOT RUN** với dữ liệu thật của chủ máy, ứng dụng di động và toàn bộ các bộ kiểm thử ngoài phạm vi liệt kê. Không có chứng nhận kỹ năng, giao dịch hoặc xác nhận khách hàng.
