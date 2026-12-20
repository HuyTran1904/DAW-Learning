# DAW Learning 3.0 · PC

## Mở ứng dụng trên Windows

Trên máy đã có Python 3.11, Node 22 và Edge, từ thư mục gốc, cài các gói theo lockfile. Cần mạng lúc cài. Không cần Ollama để tra cứu. Lệnh build chạy trước khi mở phiên. Tránh build khi đang học hoặc kiểm thử trên cùng thư mục dist.

```powershell
.\install.cmd
.\.venv\Scripts\python.exe -m pip install -r requirements-v2.txt -c requirements-v2-win311.lock
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m tools.coach_kb build
.\start-v2.cmd
```

Mở http://127.0.0.1:8765/studio/analyze. Nếu cổng đang bận, dùng phiên đang chạy khi cùng bản. Launcher V1 vẫn là start.cmd. Phiên do Codex mở dùng SQLite thử riêng, đường dẫn ghi trong .local-grading/coach-3/preview-path.txt. Sau khi dừng phiên đó, để tiếp tục với đúng DB thử, đặt $env:DAW_LIBRARY = Get-Content .local-grading/coach-3/preview-path.txt trước khi chạy launcher. Mở PowerShell mới để dùng lại mặc định .local-grading/v2/preview.sqlite3.

## Thử một câu hỏi

- Không cần tệp để hỏi cách bật MIDI. Mở nguồn bằng tay. Không tự động truy cập link khi học.
- Chọn WAV A. Có thể bấm Đo âm thanh, Đo 10 giây cuối hoặc nhập mốc rồi bấm Đo đoạn. Hỏi “Sao gộp mono lại mất tiếng?”. Thời gian tính từ đầu file. So A gốc với A mono. Trường hợp hai kênh đối cực, im lặng là kết quả dự kiến. Cửa sổ đo dài nửa giây, có lọc nền yếu. Lỗi ngắn hoặc nằm giữa hai cửa sổ có thể bị bỏ sót.
- Trong FL Studio thử Stereo separation trên Insert rồi trả về ban đầu. Đối chiếu [Mixer, Mono vs Stereo](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm#:~:text=Mono%20vs%20Stereo). Bỏ thử một hiệu ứng và xuất WAV B cùng vùng, cùng nhịp, không bỏ khoảng lặng đầu. Mở Đo lại bản B, chọn tệp và xác nhận căn mốc. Backend kiểm thời lượng và cửa sổ. Không tự phát hiện được hai bản khác nội dung nhưng bằng thời lượng. Độ chênh số đo không cho biết bản nào hay hơn.
- Tệp được gửi đến máy chủ loopback mỗi lần hỏi. Không ghi tệp vào DB Coach. Khi đổi tệp và rời trang, trình duyệt hủy yêu cầu, dừng preview và xóa kết quả. Tác vụ CPU đã chạy có thể tiếp tục tới khi trả về. Mỗi lần hỏi đo lại từ dữ liệu đã chọn. Không có bộ nhớ trò chuyện dài hạn. Dùng tên vấn đề cụ thể khi hỏi tiếp.
- Luyện tập → Hỏi về bài này giữ nguyên bài ABX, chỉ hướng dẫn nghe. Bảng chỉ hiện kết quả khi máy chủ đã ghi nhận trả lời hoặc tự học. Không đưa X cho model. Coach không có đường cấp XP.
- Tùy chọn Dùng Ollama trên máy chỉ dùng qwen2.5:0.5b có sẵn tại 127.0.0.1:11434. Kiểm tra bằng ollama list, không tự tải. Bản này ưu tiên CPU. Model nhận câu hỏi, nhãn thể loại tự khai, đoạn ghi chú và số đo, không nhận WAV hay URL. Model tạo JSON với ID, câu dẫn, chỉ dẫn trích từ các lựa chọn có căn cứ và câu hỏi nghe lại. Giới hạn có chủ ý để ngăn bịa số hoặc lệnh. Nếu sai cấu trúc, thiếu model hay hết giờ, quay về ghi chú có nguồn. Đây là sinh có ràng buộc, không phải hội thoại tự do. Không huấn luyện.

## Quản lý nguồn

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m tools.coach_kb audit
& $py -m tools.coach_kb collect --dry-run
& $py -m tools.coach_kb collect --resume
& $py -m tools.coach_kb validate
& $py -m tools.coach_kb build
& $py -m tools.coach_kb status
& $py -m tools.coach_kb query "808 che kick thì kiểm tra thế nào?"
& $py -m tools.coach_kb evaluate --split legacy
& $py -m tools.coach_eval --split validation
& $py -m tools.coach_eval --split blind --local
```

Chỉ collect dùng internet, giới hạn theo host và danh sách coach/references.tsv. Không nhận URL người học. Đọc robots, không đi theo chuyển hướng. Khi gặp 429 dừng host, kiểm tra Retry-After trong báo cáo trước khi tiếp tục. Chạy collect không cờ để làm mới. Báo cáo .local-grading/coach-3/collection.json giữ metadata, mốc kiểm tra và checksum. Bản ghi thay đổi cần được rà thủ công. Không tự chuyển vào chỉ mục. Ngừng dùng ngay nguồn có vấn đề bằng remove.

Lệnh import nhận tệp cục bộ CSV, JSONL, JSON array hoặc đối tượng items từ API, RSS/Atom, PDF. Dữ liệu đi vào pending.json tách biệt. Nhập tệp được phép và đã tin cậy. Với PDF cần pdftotext và tệp cùng tên đuôi .rights.json chứa allow_read bằng true, license, url, page và locator. timestamp nếu có dùng H:MM:SS. Không cấp quyền tự động từ metadata. Không dùng tệp người học làm nguồn. Sau khi đối chiếu nội dung và quyền, biên tập riêng một bài thử gốc, cập nhật seed, ledger và mã SHA256 UTF-8 của ghi chú trong coach/coach_notes.json. Không sao chép nguyên văn vào ghi chú. Không nhập nguồn chưa duyệt, lời nhạc, audio hay transcript.

Dữ liệu ban đầu có 30 mục, 29 URL, 65 liên kết bài học riêng. Đợt thu 20/12/2026 kiểm tra 31 URL gồm ba đường dẫn librosa latest lỗi 404 đã thay bằng phiên bản 0.11.0, một W3C bị robots loại, 27 trang có tiêu đề và locator. Một mục lục chỉ giữ metadata. Có 26 mục bài tập tự viết từ bảy nhóm xuất bản theo danh mục. Image-Line 4, University of Puget Sound 3, MDN 9, SciPy 3, NumPy 2, librosa 3, Audacity 2. Mixer trùng URL cũ nhưng khác mục. Tổng 56 mục, 54 URL. Không xác nhận quyền lưu, trích toàn văn hay huấn luyện bất kỳ trang gốc nào. Chỉ nội dung biên tập và metadata được sử dụng. Không có chuyên gia ký duyệt. Kiểm tra metadata không thay cho thẩm định pháp lý từng tài sản. Thiếu ví dụ thu âm có credit cho V-Pop, C-Pop, Alternative R&B, Trap Soul và nhiều nhánh Pop. Dữ liệu tiếng Anh cùng ghi chú tiếng Việt. Tìm kiếm FTS5 với BM25, chuẩn hóa và xếp hạng theo trường. Không embedding. Không nạp lại trang nguồn khi khởi động.

## Gỡ nguồn và quay lui

```powershell
$scratch = ".local-grading\coach-3\check-rollback"
& $py -m tools.coach_kb build --root $scratch
& $py -m tools.coach_kb remove fl-midi --root $scratch
& $py -m tools.coach_kb rollback --root $scratch
& $py -m tools.coach_kb status --root $scratch
```

Để gỡ trên kho thật, dùng remove với ID và bỏ --root. Giữ revoked.json khi phục hồi. Rollback không phục hồi quyền đã thu hồi. Các thế hệ cũ còn ở đĩa nhưng không được cấp cho truy vấn bị thu hồi. Nếu sai schema hay checksum, chạy build để tạo lại từ ledger. Mốc mặc định là .local-grading/coach-3/index, có thể đặt DAW_KB tới thư mục riêng. Khi fingerprint đổi, bản dựng sao chép thế hệ tương thích vào tệp tạm, giữ hàng không đổi ở cùng vị trí rồi cập nhật FTS cho các hàng khác. Nếu đổi thứ tự, nhiều hàng có thể cần lập chỉ mục lại.

Trong Hồ sơ tải bản sao SQLite, kiểm tra rồi phục hồi thành tệp riêng bằng quy trình V2. Dừng đúng phiên trước khi dùng start-v2.cmd --copy ID. Quay lại 2.2 trong thư mục Git riêng ở 3c366a8, cài và build lại ở đó với bản sao DB. Không thay schema DB học viên trong đợt 3.0.

## Kiểm thử

```powershell
& $py -m api.contracts
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit
npm.cmd --prefix frontend run build
& $py -m pytest -q
npm.cmd --prefix frontend run test:e2e:pc -- --list
npm.cmd --prefix frontend run test:e2e:pc -- --workers=3
```

Các bài thử WAV kiểm soát được tạo trong tests/test_mix_coach.py và frontend/e2e/coach-flow.ts. Không phải bản nhạc thực. Dùng máy Windows có Edge. Chưa kiểm tra thính giác chủ quan, trải nghiệm dài hạn hay mobile. Tập đánh giá do Codex biên soạn, không đại diện tỷ lệ đúng ngoài đời. Không dùng lại blind để điều chỉnh rồi nhận là độc lập.

### Phiếu đánh giá mù

Hai người nghe độc lập dùng mã người chấm và mã ca, không hiển thị chế độ sinh. Đảo thứ tự A/B. Mỗi người tự điền trước khi xem kết quả người kia.

| Mã ca | Người nghe | Mốc và phép đo kiểm lại | Nguồn, mục | Hỗ trợ / thiếu / mâu thuẫn | Hành động có thực hiện được | Lý do chọn A/B hoặc chưa rõ |
|---|---|---|---|---|---|---|

Ghi bất đồng theo mã ca, giữ cả hai ý kiến và phép thử để phân giải. Hiện chưa có dữ liệu người nghe.

## Đối chiếu nguồn và giới hạn hiệu lực

- Các trang [Input MIDI](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_midi.htm) và [Mixer](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/mixer.htm) là tài liệu hãng cho kiểm tra Enable và Stereo separation. Hướng dẫn không xác nhận phiên bản FL Studio hoặc thiết bị người dùng đã cài.
- Đối chiếu [Welch](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html), [RMS theo khung](https://librosa.org/doc/0.11.0/generated/librosa.feature.rms.html) và [Verse-Chorus Form](https://musictheory.pugetsound.edu/mt21c/VerseChorusForm.html) theo từng mục. Đọc thông tin [quyền sử dụng MDN](https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Attrib_copyright_license). Bản đóng gói không chứa toàn văn.
- Hai ứng viên ngoài đợt thu tự động, chỉ để rà soát, chưa vào index. [Znews về producer Việt](https://znews.vn/nguoi-dung-sau-su-noi-tieng-cua-ca-si-viet-post1250780.html) nhắc Touliver và Tell Me Why. Cần nguồn credit gốc và mốc nghe trước khi đưa ra nhận định riêng cho bài. [Phỏng vấn Derrick Sepnio](https://english.cw.com.tw/article/article.action?id=3054) mục Derrick Sepnio in Taiwan, vai trò phối khí trong dự án của ABAO. Không gán nhãn C-Pop cho bản thu bản địa chỉ vì nhà sản xuất làm việc trong thị trường Mandopop.
- Nếu gỡ một nguồn, các nguồn khác vẫn có thể khớp một phần từ khóa. Ví dụ trong thử nghiệm gỡ fl-midi, truy vấn MIDI input không trả nguồn cấm nhưng gợi ý khác về xuất MIDI không đủ để hướng dẫn đầu vào. Không dùng kết quả đó chẩn đoán thiết bị.

## Kết quả 20/12/2026

Index a625dd38f271cfd7b863e403f23cb6043eb66c9a9eda6b51c3ee09bc624f8070. Các trường hợp lỗi và thời gian đo ghi trong .local-grading/coach-3/. Bộ test và holdout từng được dùng rà nguồn phụ và lỗi từ thông dụng. Chỉ dùng bộ blind để báo kết quả sau cùng. Nhãn do cùng tác giả xây và cùng họ kỹ năng trong kho. Không có người học độc lập hay bản thu thương mại trong tập này. Một số câu có tên công cụ khớp trực tiếp tài liệu, vì vậy chưa suy rộng được sang hội thoại tự nhiên.

| Phép đo trên blind | FTS cũ | FTS mới |
|---|---:|---:|
| Hit@1 |20/40|39/40|
| Hit@3 |22/40|40/40|
| MRR đến hạng 5 |0,525|0,9875|
| Từ chối ngoài phạm vi |8/10|10/10|
| Truy xuất p50/p95, ms |1,47 / 6,13|8,26 / 11,68|

Cùng 60 câu, ở blind-offline.json và blind-model.json, đúng nguồn đầu 39/40, từ chối ngoài 10/10 và thiếu bằng chứng hoặc chèn lệnh 10/10. Mô hình thực sự được gọi ở 40/40 câu cần nguồn. Thời gian phản hồi backend ngoại tuyến p50/p95 11/18 ms, với CPU qwen2.5:0.5b là 3,27/4,45 giây. Lượt đầu của đợt cuối 3,35 giây, có thể model còn nóng. Không coi đó là cold start. Trong lần đổi từ GPU sang CPU trước đó ghi 9,05 giây. Không đo thời gian tải cài đặt. Không có kết quả hybrid.

Đối chiếu chỉ dẫn với ghi chú, cả 40 chỉ dẫn model dùng đúng đoạn có ID trong gói. Đối chiếu với nhu cầu, 39 khớp mục tham chiếu, 1 chưa đủ (ca 2 hỏi Automation Clip, lấy Fruity Balance ở hạng 1, đúng mục ở hạng 2), không phát hiện mâu thuẫn với ghi chú. Không đổi nhãn để chấp nhận ca 2. Chưa xác nhận độc lập nội dung gốc bởi chuyên gia cho cả 40. Đo kiểm mono và so stem là các phép thử riêng, không nằm trong 40 câu tra cứu.
