# Phòng thực hành nghe và sửa bản phối trên PC

Đây là hướng dẫn ở mốc v17. Đọc [Coach dự án v17.1–v18](COACH-PRACTICE-PC.md) để dùng bước **Thử C và chọn bản giao**, tự kiểm A, B hoặc C và ôn theo sổ học.

Chặng v16.1 và v17 trên `feature/project-learning-pc`, nền `8b3d899d8177d6422faf0c90064feb0657d9fb7e`. Không đổi phiên bản phát hành. Chỉ cần PC, Edge, Python 3.11 và Node 22. Xem [cài đặt Windows](v15/SETUP-WINDOWS.md) nếu chưa có môi trường. Không cần API key.

## Mở trên Windows

Từ thư mục chứa `start-v2.cmd` trong PowerShell, sau khi cài các gói bằng `npm.cmd --prefix frontend ci` nếu thiếu.

```powershell
npm.cmd --prefix frontend run build
.\start-v2.cmd
```

Vào [Hôm nay](http://127.0.0.1:8765/today). Nếu máy chủ cũ đang chạy, lưu nháp rồi dừng đúng phiên đó bằng Ctrl+C trước khi khởi động bản mới. Muốn dùng dữ liệu tạm, sau khi build dùng `.\.venv\Scripts\python.exe -m api.preview --test` và cổng 4173 trong cửa sổ trình duyệt riêng. Dữ liệu thử mất khi dừng máy chủ tạm.

## Ba sản phẩm có thể tự kiểm

1. [Chưa có DAW](http://127.0.0.1:8765/learn/try). Hạ âm lượng. Đếm theo bốn ô. Tắt tiếng vỗ ở phách 4 của ô cuối. Nghe ẩn tên, thử cả hai và chỉ vị trí khác nhau trước khi hiện tên. Nếu chưa chắc, chọn “Chưa phân biệt được” và ghi điểm còn khó. Tạo sổ, lưu và tải lại. Đổi một phách khác để thử lại. Phách đổi được xác định từ lưới. Phần mô tả do bạn tự viết.
2. [Có vòng lặp](http://127.0.0.1:8765/learn/demo). Dùng Song trong FL Studio, phát triển loop thành 60–90 giây. Lưu WAV A, giữ nhịp và giọng, bỏ một lớp đệm trước điệp khúc ở B. Nếu câu bị hụt, thử bỏ nửa ô. Tại Sửa và chọn, ghi mốc chuyển, nghe hai hướng, ghi lựa chọn và đánh đổi. Thử lại trên loop khác mà không xem gợi ý.
3. [Đề ca sĩ](http://127.0.0.1:8765/learn/brief). Làm rõ tông, nguồn, đầu ra và một vòng sửa. Sang Chọn hướng, đối chiếu A/B tại một câu. Bấm **Nghe mốc chuyển**, chuyển bản, điền nhận xét, gắn vào bản sẽ lưu rồi lưu. Ghi cách xử lý yêu cầu mô phỏng. Tạo C bằng cách chỉ đổi đuôi vang của bản đã chọn. Tại Giao bản C, so lại với bản gốc ở mốc sửa và một câu đối chứng. Bấm nghe từng mốc rồi chuyển sang C ở cả hai. Ghi kết quả tại chữ cuối và tác dụng phụ. Nếu C làm mất chiều sâu, quay lại đúng bản gốc và ghi lý do. Bài thực hành cho phép quyết định này. Gói giao vẫn phải chốt riêng.

Khi không có giọng thật, chỉ nhận xét bố cục. Muốn kiểm lời, dùng giọng được phép, nghe lại cùng một câu ở cùng mức và thử chép chữ cuối khi chưa nhìn lời. Với gói giao, mở lại từng bản, nghe riêng bản tập từ đầu đến cuối, kiểm nguồn, ghi công và ghép lại stems đã hẹn. Hai mã âm thanh khác nhau chỉ cho biết dữ liệu khác nhau. Tên bản tập không chứng minh đã sạch giọng.

Dùng **Lưu phiên bản** để giữ nháp tại bất kỳ bước nào. Hôm nay dẫn về sổ đang làm. Lịch có đề thử lại sau 48 giờ và 7 ngày tính từ lần đầu ghi đủ đầu ra trong sổ dự án đang chọn. Mở ngày tương ứng trong mục tự làm nhạc của lịch. Gợi ý này không tạo lượt học, không đổi điểm hay nâng kỹ năng.

## Ghi nhận và nghe lại

- Sổ được phân biệt theo hồ sơ, tên dự án và loại bài. Bản lưu nối tiếp có mã thao tác riêng. Lỗi kết nối thì bấm lưu lại. Yêu cầu ban đầu giữ nguyên đến khi xác nhận. Nếu đã sửa trong lúc chờ, lưu thêm một lần để giữ phần mới. Khi có xung đột, giữ cửa sổ nháp, đối chiếu bản kia trước khi chọn bỏ nháp.
- Có thể chỉ ghi so sánh trong DAW rồi lưu để nhận phản hồi mô phỏng. Số đo, trạng thái phát trong phiên, nhận xét cá nhân sau phát, phiếu ngoài do người học nhập và bảng kê tự kiểm là các căn cứ riêng biệt. Không căn cứ nào tự xác nhận được khách duyệt, thanh toán hoặc làm chủ kỹ năng.
- Các khóa `refAB`, `refC`, `refPack` trong answers tham chiếu bản ghi bất biến trong cùng sổ. Bản ghi giữ vai trò, mã PCM, mốc từng nguồn, độ dài vùng và lựa chọn. C tham chiếu A hoặc B của bản A/B đã lưu. Kiểm tra được quan hệ dữ liệu, không xác minh độc lập số đo do client cung cấp. Điều kiện trình phát chỉ kiểm đã chạy qua một phần của vùng, không chứng minh người dùng nghe được.
- Đổi A/B làm hết hiệu lực cả kết luận phụ thuộc. Đổi riêng C giữ A/B. Cần nghe lại, gắn nhận xét mới và tự kiểm lại gói theo C. Văn bản và lịch sử vẫn còn. Đổi tên tệp hoặc sửa chữ không làm đổi mã PCM. Dùng bản lịch sử làm nháp không chuyển phiếu và kết luận. Muốn đánh giá bản khác, tạo phiếu mới, lưu trống rồi chọn bản mới. Thiếu liên kết cũ sẽ hiện “Chưa xác định bản đã nghe”.
- Mốc m:ss quy về giây. 0:05 và 00:05 trùng nhau. Với WAV 65 giây, 1:04 hợp lệ và 1:05 ngoài tệp. Đề 60–90 giây giới hạn mốc dưới 1:30. Thời lượng sai đề là lỗi riêng. Khi bố cục khác nhau, mở Căn cùng câu nhạc, nhập mốc riêng của bản thứ hai và dùng nút nghe mốc tương ứng.
- Tua bằng phím mũi tên. Khi lặp và chuyển nguồn, vị trí tính theo thời gian đã đi trong vùng chung, cắt ngắn theo tệp kết thúc trước. Đổi nguồn có khoảng tăng mức ngắn. Vòng lặp trình duyệt phụ thuộc tốc độ cập nhật giao diện, không dùng để cắt mẫu chính xác trong DAW.
- Đỉnh mẫu toàn tệp và trong vùng, RMS trên tất cả mẫu và kênh của vùng được biểu diễn theo dBFS. Không đo true peak hoặc LUFS. Cân thử chỉ giảm bên lớn hơn, giữ nguyên WAV. Vùng ngắn dưới 250 ms hoặc gần im lặng không dùng để cân. Nếu đỉnh cao, kiểm lại Master trong FL Studio, hạ mức nghe, xuất lại và so cùng đoạn. Đỉnh gần 0 dBFS chưa chứng minh méo.
- WAV mono hoặc stereo, tối đa 96 MiB và 5 phút tại API. Phòng nghe giới hạn 96 kHz và 24 triệu mẫu tính cả kênh. Nếu lỗi giải mã hoặc thiếu thiết bị, kiểm loa mặc định, xuất lại PCM 44,1 hoặc 48 kHz và thử ở mức nhỏ. Có thể tiếp tục ghi sổ.

## Quyền riêng tư, xuất và phục hồi

Ở bước Portfolio của bài ca sĩ, Markdown chỉ chọn các trường cố định và mốc. HTML dùng bảy ô công khai viết riêng. Lưu trước khi xem và xuất. Đọc lại để tránh vô tình tự nhập thông tin riêng. Tệp HTML mặc định không kèm WAV. Nếu chủ động chọn ZIP, gắn lại đúng bản đã chọn và C, xác nhận quyền từng tệp. Trình duyệt dựng lại WAV PCM 24 bit từ mẫu giải mã, chỉ 44,1 hoặc 48 kHz với đỉnh không vượt 0 dBFS. Nếu không thể tạo bản sạch, giữ bản văn bản. Giải nén và mở index.html cùng before.wav và after.wav. Nội dung nhận diện qua giọng hát vẫn nằm trong tín hiệu. Không tự đăng lên mạng.

WAV chỉ được đọc qua trình duyệt và API loopback. Không sao chép WAV vào SQLite. Khi tải lại, chọn lại đúng tệp để phát. Giữ riêng các bản WAV và project FL. Trong Hồ sơ, tải bản sao, kiểm tra ZIP, xác nhận tạo thư viện phục hồi riêng rồi chạy lệnh `start-v2.cmd --copy` với mã do ứng dụng hiển thị. Kiểm sổ và lịch sử ở thư viện mới trước khi tiếp tục. Không ghi đè bản gốc. Không cần chuyển đổi bảng SQLite. Hãy dùng bản ứng dụng có kiểm tra liên kết mới để ghi tiếp.

## Nghiệm thu kỹ thuật

Ngày 30/12/2026, Windows, Edge headless với GPU tắt, thư viện tạm, không gọi Gemini. Các tệp .spec.ts trong frontend/e2e, .test.ts trong frontend/src và test_*.py trong tests. Mỗi dòng PASS giới hạn ở hành vi nêu trong bảng. Dự án, lựa chọn và âm thanh thử đều là dữ liệu kỹ thuật tổng hợp. Các phép thử ứng dụng dùng API và SQLite thật, trừ lỗi được chủ động tạo để kiểm cách phục hồi.

| Mã | Kết quả | Bằng chứng và giới hạn |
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

**NOT RUN** · Nghe bằng tai, tiếng bật khi chuyển nguồn trên từng thiết bị, kiểm bản nhạc thật trong FL Studio, kiểm giọng ca sĩ và thử nghiệm 15 người. Các ca U08–U10 chỉ chứng minh số học, thao tác và trạng thái trình phát. Dùng [phiếu trắng](PROJECT-TRIAL-PC.md) để ghi kết quả thực tế.

### Lệnh kiểm lại

Tại gốc dự án trong cửa sổ PowerShell riêng đã có dependency. Các ca tạo dữ liệu thử riêng.

```powershell
Remove-Item Env:GEMINI_API_KEY,Env:GOOGLE_API_KEY -ErrorAction SilentlyContinue
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
$env:DAW_RUN = Join-Path $env:TEMP ("pc17-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "test.db"
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
.\.venv\Scripts\python.exe -m pytest -q --tb=short tests/test_evidence17.py tests/test_projects16.py tests/test_backup10.py tests/test_classroom.py tests/test_selfstudy.py tests/test_song38.py tests/test_self_catalog.py tests/test_depth91.py tests/test_curriculum.py
Set-Location frontend
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run test:unit -- --maxWorkers=2
npm.cmd run build
npm.cmd run test:e2e:pc -- project17.spec project16.spec home10.spec home-resume10.spec song38.spec self-links.spec selfstudy.spec independent.spec projects.spec zoom-pc.spec session-pc.spec --workers=2
```

### Kết quả trên bản dựng cuối

- **PASS** 435 ca Python trong 9 tệp nêu trên, 273 ca Vitest trong 33 tệp, TypeScript, ESLint và build. Kiểm tra `api.contracts.models()` khớp `frontend/src/models.ts`. Danh mục đủ 350 bài, 35 học phần, 6 cấp, 65 kỹ năng. Có cảnh báo deprecation của Starlette và chỉ thị use client khi Vite đóng gói React Router, không chặn build.
- **PASS** 49 ca Edge khác nhau. Lượt hồi quy 47/47 trong 3,7 phút và hai ca bổ sung 2/2 trên cùng bản dựng cho lệch mốc với lịch ôn và phát hiện tệp giao trùng. Không cộng lại các lần chạy trước. Lượt rộng đầu có **FAIL** chờ chọn WAV ở zoom 125%. Sau khi đăng ký filechooser trước khi focus, cả bốn mức zoom đều qua.
- **MOCK** chỉ tình huống lỗi trình duyệt, ngắt kết nối và dữ kiện bài tập mô phỏng. Khi giả lập mất phản hồi sau ghi, máy chủ vẫn nhận yêu cầu thật. Không dùng tệp cá nhân.
- Nhật ký cục bộ trong `.local-grading/pc17` gồm pcheck.log, static.log, accepted.log và extra.log. Ảnh kiểm tra ở các thư mục con của accepted gồm beat17.png, room.png, preview.png, keyboard-100.png đến keyboard-200.png. Thư mục này không đưa lên Git. Chạy lại lệnh trên để tái tạo bằng thư viện tạm.
