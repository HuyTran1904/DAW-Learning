# DAW Learning 15.0.1 · Phiên làm việc qua đêm trên Windows PC

**Giao việc cho Codex.** Hãy tiếp quản tại trạng thái hiện có, sửa các lỗi bên dưới, kiểm thử từng mốc và bàn giao bằng chứng vào cuối phiên. Đọc toàn bộ file kể cả phụ lục. Tự chạy lệnh, đọc kết quả, điều tra lỗi và tiếp tục. Đừng kết thúc ở bước lập kế hoạch hoặc chờ tôi xác nhận từng mốc. Đây là phần tiếp nối của 15.0.1 trong [repository DAW-Learning](https://github.com/HuyTran1904/DAW-Learning/tree/fix/daw-learning-15-0-1-coach-pc).

## 1. Bắt đầu bằng việc tiếp quản an toàn

Chỉ làm PC Windows, Edge headless, FL Studio và người học tiếng Việt. Giữ nguyên hướng 15.0.1, khả năng học offline, giao diện Studio và các dữ liệu hiện hữu. Không chuyển sang 16.0, kiểm mobile, train, đổi model hay thuê GPU. Không đổi driver, nguồn điện, cấu hình ngủ hoặc thiết lập bảo mật. Không tắt chương trình cá nhân. Không tự mở quyền Gemini, gửi dữ liệu ra ngoài, push, merge hay phát hành. Có thể tạo commit cục bộ tách riêng các thay đổi của phiên.

**Đọc trước khi ghi bất cứ thứ gì vào checkout.** Kiểm `AGENTS.md`, `TASKS.md`, `docs/v15.0.1/REVIEW.md`, `docs/v15.0.1/PROGRESS.md` và mã thật. Xem cả file chưa commit. Tôn trọng phần sửa mới hơn của chủ máy. Không dùng reset, clean, stash tự động hoặc ép chuyển nhánh khi có việc dở.

```powershell
git status -sb
git log -5 --oneline
git diff --stat
git diff --cached --stat
git diff --name-only b1b1b62 HEAD
$oldRun = ".local-grading\v151\4f3f2427-2cfb-4a61-832b-02bc77ae8158"
if (Test-Path $oldRun) {
    Get-ChildItem $oldRun -File | Sort-Object LastWriteTime -Descending |
        Select-Object -First 20 Name,Length,LastWriteTime
    Get-Content "$oldRun\revision","$oldRun\status.jsonl" -ErrorAction SilentlyContinue |
        Select-Object -Last 25
}
```

| Mốc từ lần push đã xem | Ý nghĩa |
|---|---|
| `fix/daw-learning-15-0-1-coach-pc` ở `2f1442cc77683173b6f0d7dae2059f079bc5f281` | Commit cuối chỉ thêm tài liệu so với `b1b1b629a86d784d776a2f7f844e6cc0758b3f23`. Kiểm lại nếu HEAD đã đi tiếp. |
| Lượt Windows cũ trên `b1b1b62` | Lúc bàn giao đã ghi 5.594 Python, 258 Vitest, lint và build qua, Edge 434/991. Còn ma trận 4 × 52. Đây là ảnh chụp tiến độ cũ. Hãy đọc kết quả thực tại máy. |
| `.local-grading/v151/kit3` | Gói thử cũ, cài đặt và kiểm tra đang dở lúc bàn giao. Kiểm `install.log`, `pytest.log`, kiểm khởi động, sao lưu và nâng cấp. Không ghi đè kit3. |
| Phiên công cụ 50470 và 37183 | Chỉ là dấu vết tra cứu. Không coi đây là PID Windows. Xác minh tiến trình bằng lệnh thực tế, thư mục đầu ra và log thay đổi. |

**Xử lý theo tình trạng tìm được**

- Nếu vẫn chạy, không khởi động thêm full test, build hoặc ghi lên mã, dist, DB, KB hay bộ cài mà tiến trình cũ đang dùng. Theo dõi log theo đợt 5–10 phút. Trong lúc đó đọc diff, chuẩn bị test trong thư mục tạm, hoặc dùng worktree tách biệt với code, dist, venv, thư viện và cổng riêng. Đừng cho hai bộ Edge nặng tranh tài nguyên. Nếu checkout có thay đổi quan trọng chưa commit, không bỏ qua chúng khi chọn nơi làm việc.
- Nếu đã xong, đối chiếu `revision`, `inputs.sha256`, `status.jsonl`, `*.done`, `*.out`, `*.err`, `edge*.time`, `coverage*.json` và `build.sha256`. Đối chiếu hash và bản dựng theo hồ sơ cũ. Ghi riêng kết quả đúng SHA, đánh dấu thiếu dữ kiện nếu thiếu log.
- Nếu phiên cũ đã dừng, ưu tiên sửa các lỗi đã tái hiện rồi chạy toàn bộ một lần trên ứng viên mới. Không tiêu thêm vài giờ hoàn thành bản cũ đã bị thay thế. Chỉ dùng `-RunId` để nối đúng lượt có cùng HEAD, fingerprint, tham số và môi trường khi runner chấp nhận. Đổi HEAD, kể cả commit tài liệu, phải dùng GUID mới. Không sửa marker. Nếu không còn log vì đây là máy khác, ghi rõ rồi tiếp tục bằng mã hiện tại.
- Kiểm xem cổng 8765 có được dùng trước các bài cần cổng cố định. Dùng cổng tạm cho test hỗ trợ. Nếu không rõ tiến trình của ai, giữ nguyên và tiếp tục việc khác.

## 2. Kết quả rà soát độc lập cần giữ

Đã kiểm tra bản Git `2f1442c` trong môi trường Linux Python 3.11.18, Node 24 và Chromium headless. Đây là đối chứng tham khảo cho Windows.

- **278/278 Python** gồm 165 lượt hồi quy cũ, 38 lượt `tests/test_review150.py` và 75 lượt trong bốn tệp test 151. **258/258 Vitest**, lint, TypeScript và build đạt. **12/12** ca trình duyệt mới ở bốn spec 151 đạt. `tools.transfer151` có 12/12 kết quả True.
- Bốn cấu hình Graph/Agent giữ 239/240 theo cách chấm gốc, 240/240 khi đối chiếu thêm nguồn Quantizer. Khi chạy Linux chỉ bỏ phép đọc RAM bằng PowerShell trong bản sao công cụ. Sáu ca G1–G6 **mô phỏng** đạt khi thay Edge bằng Chromium trong bộ chạy thử. Không có lệnh gọi Gemini thật.
- `coach.quota15.build()` trả về `7ebce143602948657a62a5ca3eb3e15559f6c6ccec175a82b674df87e406f622`, khớp runtime đã ghi. Việc này không thay thế đối chiếu toàn bộ tệp Windows.
- **Có thêm 38 lượt mới trong phụ lục cuối file này.** Đã chạy riêng trên bản push, 8 lượt đạt và 30 lượt trượt. 30 lượt gồm 7 tình huống ngôn ngữ × 4 cấu hình và 2 tình huống bằng chứng. Con số này không phải tỷ lệ sai chung. Không viết lại các tính năng đã đạt trừ khi cần để sửa lỗi xác nhận được.

## 3. Cách vận hành khi tôi vắng mặt

Dự trù một đêm khoảng 6–8 giờ, điều chỉnh theo tiến độ thực. Không cố kéo dài khi đã xong. Mốc thời gian dùng để lên lịch. Nếu công cụ vẫn chạy được, theo dõi kiểm thử tới khi có kết quả. Ưu tiên sửa sớm và dành khoảng 3 giờ cuối cho kiểm tổng cùng bộ cài. Lần full trên `749a1c1` mất khoảng 2 giờ 37 phút, không dùng kết quả đó để nghiệm thu mã mới.

| Thời gian gợi ý | Kết quả cần có |
|---|---|
| 0–30 phút | Đối soát việc dở, ghi log gốc và tái hiện ca mới. |
| 30–120 phút | Sửa nhầm Pattern, hủy lệnh, nhiều kênh và trường độ. |
| 120–210 phút | Đồng bộ bài Trap, kiểm giả thuyết WAV, hội thoại nhập bằng bàn phím. |
| 210–270 phút | Kiểm tích hợp PC, sửa phần còn đỏ, kiểm cách công cụ báo lỗi và khóa mã. |
| Thời gian còn lại | Kiểm toàn bộ, Gemini mô phỏng, bộ cài, phục hồi và báo cáo. |

Sau mỗi mốc, chạy test, cập nhật `TASKS.md` và lưu tiến độ ngắn vào `.local-grading/v151/overnight/STATE.md`. Ghi SHA, giờ địa phương, thay đổi, ca trượt, lệnh gần nhất, mã thoát, GUID, đường dẫn log và lệnh kế tiếp. Nếu bị ngắt, đọc trạng thái, đối chiếu Git và tiến trình rồi tiếp tục. Khi đã khóa bản chạy, ghi tiến độ vào thư mục log riêng, gom cập nhật tài liệu sau lượt kiểm để không làm đổi fingerprint giữa chừng.

Một lỗi lặp lại thì chẩn đoán nguyên nhân trước khi thử lại. Không dùng retry để che flaky. Thiếu wheel, quyền, người nghe hoặc FL Studio thật chỉ chặn đúng phần đó. Không tự cài dịch vụ chạy nền lâu dài, tạo lịch tự khởi động hoặc gửi tin cho người khác.

## 4. Kiểm tra đỏ và sửa theo thứ tự

Trích nguyên khối Python ở phụ lục thành `tests/test_overnight151.py`. Không ghi đè tệp đã tồn tại nếu có thay đổi riêng. Giữ nguyên `tests/test_review150.py`. Chạy các lệnh dưới trong một PowerShell con chuyên kiểm offline, từ gốc repo. Mỗi lượt đánh giá dùng thư mục mới. Kiểm mã thoát từng lệnh, không truyền key hay cờ live cho tiến trình con.

```powershell
$py = ".\.venv\Scripts\python.exe"
Remove-Item Env:GEMINI_API_KEY,Env:GOOGLE_API_KEY,Env:DAW_GEMINI_LIVE,Env:DAW_LIVE13,Env:DAW_LIVE14,Env:DAW_LIVE15 -ErrorAction SilentlyContinue
$env:DAW_RUN = Join-Path $PWD (".local-grading\v151\" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
$env:DAW_KB = Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY = Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL = $env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = "1"
$env:DAW_GRAPH12 = $env:DAW_AGENT12 = $env:DAW_OPEN_BROWSER = "0"
$env:DAW_LESSON13 = $env:DAW_LESSON14 = "0"
$env:DAW_RETRIEVAL = "fts"
& $py -m pytest -q tests/test_overnight151.py --tb=short
```

Ở lần đầu, giữ đầy đủ log ca chưa đạt. Nếu số ca đạt đã cao hơn mốc ghi nhận, xác minh đầu vào rồi giữ phần đã sửa. Không bỏ test, đổi nhãn, giảm ngưỡng, hard-code nguyên câu hoặc ép UI hiện một câu chỉ để qua assertion. Bổ sung kiểm ngược để tránh sửa một trường hợp làm sai trường hợp còn lại.

### A · Tránh hướng dẫn sai thao tác trong FL Studio

Đọc `coach/clauses14.py`, `api/drums15.py`, `api/windows14.py`, `api/teacher15.py`, `api/mix_coach.py`. Kiểm tra đường fallback sau khi parser trả rỗng. Mọi chỗ hiển thị và gửi đi cần dùng cùng một kết quả phân tích có kiểu.

1. **Chuyển sai nhạc cụ.** “Em muốn chuyển riêng clap ra Pattern 2, giữ hi-hat trong Pattern 1.” Giao diện hiện hướng dẫn cắt hi-hat và phiếu preview ghi giữ clap. Xác định rõ kênh chuyển, kênh giữ, Pattern nguồn và đích. Kiểm cả chiều ngược, cùng kênh, khác kênh, đích đã có nốt. Trước khi hướng dẫn Ctrl+X phải xác định đúng vùng trên bản sao. Không hứa Pattern trống do F4 cấp chính là số 2. Nếu không rõ thì hỏi lại. Giữ chặn tiết lộ đáp án bài nghe mù.
2. **Hủy lệnh vẫn đổi nháp.** Sau vòng Rê thứ 88 BPM, “Tăng thêm 8 BPM, hủy lệnh vừa rồi” vẫn lên 96. Hai cách nói khác ở phụ lục cũng trượt. Giữ toàn bộ bản nháp trước lượt hủy, kể cả tempo và giọng. Phân biệt hủy toàn bộ với loại trừ một vế. “Tăng lực kick, đừng tăng lực snare, à thôi, bỏ hết” không được qua đường dự phòng để tạo phiếu tăng kick. Khi chưa xác định hướng, giữ nguyên trạng thái và hỏi đúng phần còn thiếu.
3. **Bỏ mất kênh.** “Tăng velocity kick và snare, giảm lực hi-hat, đừng đổi tempo” đang mất snare. Xử lý nhiều đích dùng chung động từ, cả khi đảo thứ tự. Giữ đầy đủ ràng buộc “giữ nguyên tempo và giữ snare”. Nếu có mâu thuẫn thì không thực thi ngầm một phần.
4. **Nhầm trường độ và lực.** “Đừng giảm velocity kick, chỉ rút ngắn nó thôi” trả về bài lực hi-hat. Phải nhận đúng nốt kick, rút ngắn đuôi nốt, giữ đầu nốt và lực. Giữ cảnh báo sample one-shot khi phù hợp. Kiểm kéo dài, rút ngắn và thiếu tiền ngữ.

**Đạt A** khi nhóm `-k "draft or targets or split or length"` của phụ lục đạt 32/32, bộ intent không hồi quy và Edge xác nhận đúng cả hành động lẫn phiếu xem trước ở hai chiều Pattern. Không gửi khi chỉ xem.

### B · Phản hồi Trap và WAV bám sát phép đo

- **Trap.** Đã tái hiện qua UI PC. Với kênh 10, nốt 36/42/38 có lực A = 70/85/90, B đúng = 84/76/90, B sai = 84/76/86, giao diện local phân biệt được và báo kiểm lại snare. Hai phiếu Gemini lại có cùng thao tác, dữ kiện và giới hạn. Phiếu còn bảo dịch đầu nốt và rút đuôi 808 dù mục tiêu là giữ nguyên vị trí. Đọc `api/inspect14.py`, `coach/focus15.py`, `frontend/src/Inspection14.tsx`, `frontend/src/Workshop151.tsx` và chỉ thị MIDI tại `coach/teacher15.py`.
- Phân biệt bài luyện lực theo ánh xạ được xác nhận với phân tích groove chung. Truyền ngữ cảnh bài học theo schema được kiểm tra. Server tự tính chênh lệch kick, hat, snare và trạng thái giữ vị trí, độ dài, nốt khác. Ràng buộc mục tiêu và kết quả vào revision. Đồng bộ thẻ, hướng dẫn, giải thích, dữ kiện, payload, lượt hỏi tiếp và quyền chuyển sang C. Nêu đúng lỗi snare −4 khi xác định được. Chỉ nêu vai trò kênh sau khi xác nhận ánh xạ. MIDI chưa cho biết chất lượng âm thanh. Thiếu ánh xạ thì hỏi hoặc đưa sang thực hành tay. Không làm mất tính năng kiểm timing thông thường.
- **WAV.** Hai bản có cùng dạng sóng sau cân mức, B bằng nửa A. Bộ kiểm đã loại câu về thêm lớp nhạc nhưng lại nhận “Có thể bản sau nghe rộng hơn vì có thêm tiếng piano” và “Có thể bản sau nghe khác vì có thêm tiếng guitar”. Đây là lời thử tự tạo, không phải trích lời Gemini thật. Sửa theo loại dữ kiện và giới hạn kết luận, tránh chỉ thêm vài từ cấm. Kiểm đủ sáu trường, lời giảng lại và câu hỏi gợi ý. Chỉ nhận nhận xét có căn cứ về mức phát, cùng mốc, đảo A/B, sai số và cảm nhận có thể giống nhau. Khi không kiểm chứng được, giữ thẻ local và lý do rõ ràng. Giữ lời giải thích hợp lệ. Kiểm cặp yếu chưa chắc chắn và cặp thực sự khác dạng riêng.
- **Đạt B** khi hai test `-k "gain_scope or trap_feedback"` đạt, nhóm evidence qua và Edge chứng minh preview phân biệt bản đúng/sai, không lộ file và không gợi ý chỉnh ngoài mục tiêu. Thử ít nhất một dữ liệu chưa dùng để viết quy tắc.

### C · Gõ câu hỏi tiếp cũng giữ được mạch học

Các nút hỏi tiếp có kiểm thử ba lượt. Khi gõ bằng bàn phím, bước local nhận ra hi-hat nhưng thông tin trong phiếu mới mất `focus`, `tried`, `reported` và điều kiện giữ kênh. Tái hiện đúng ba câu trong `test_night_written_follow`. Tương đương về ý định cần dẫn đến cùng dữ kiện tối thiểu dù bấm nút hay gõ. Khi đã solo, tránh giao lại việc solo.

Tận dụng `api/turn36.py`, `api/teacher15.py`, `frontend/src/Teacher15.tsx` và `frontend/src/MixCoach.tsx`. Dùng trạng thái có cấu trúc, phân biệt báo cáo của học viên với dữ kiện đo. Bảo toàn quyền từng lượt, giới hạn phiên, cô lập tab và hồ sơ, không gửi lời gốc. Không tin dữ kiện đo tự khai từ client. Khi đổi chủ đề, đổi revision, thu hồi quyền, hết hạn hoặc nhận phản hồi muộn, không áp dụng nhầm phiếu. Không tự chuyển sang Gemini khi đang local.

**Đạt C** khi 4/4 ca `-k written_follow` qua. Thêm kiểm đối chiếu ở giao diện và transport giả lập cho cả gõ, bấm nút và đổi giữa hai cách trong cùng phiên. Kiểm trường hợp học viên đổi ý và câu “cái sau” khi chưa có tiền ngữ.

### D · Kiểm chéo và tiết kiệm thời gian

Dùng runner hiện có. Trong vòng sửa chỉ chạy pytest chọn lọc và test frontend liên quan. Chạy từng lệnh tương ứng dưới đây một lần khi hoàn thiện mỗi nhóm. Không chạy song song các lệnh ghi chung `frontend/dist`. Nếu đổi mã dùng chung, chọn lại các nhóm chịu ảnh hưởng. `focus` chưa tự chọn các test mới trong phụ lục, hãy chạy riêng hoặc tích hợp chọn đúng nhóm. Đặt ca giao diện mới trong spec `@pc` thích hợp và bảo đảm được phát hiện ở `final` lẫn nhóm ma trận tương ứng.

```powershell
powershell.exe -NoProfile -File .\tools\check15.ps1 -Suite focus -Slice intent
powershell.exe -NoProfile -File .\tools\check15.ps1 -Suite focus -Slice evidence
powershell.exe -NoProfile -File .\tools\check15.ps1 -Suite focus -Slice dialogue
powershell.exe -NoProfile -File .\tools\check15.ps1 -Suite focus -Slice teaching
```

- Chạy lại ba luồng R&B, Trap, Pop, gồm đường tự tập khi chưa xuất được từ FL Studio. Không ghi nhận một câu tự khai thành đã làm chủ kỹ năng. Giữ kiểm lịch 48 giờ, 7 ngày bằng đồng hồ giả. Không chờ nhiều ngày. Không tự chấm thay người học.
- `tools.transfer151` hiện in kết quả True/False. Đối chiếu từng dòng và số lượng. Nếu có thể, thêm mã thoát thất bại khi thiếu, trùng hoặc có ca False và test riêng cho chính công cụ. Không chấp nhận exit 0 khi điểm thực tế sai. Với `tools.eval15` đọc từng ID trong JSON của bốn cấu hình. Bảo toàn thước đo cũ và tiêu chí `source151` riêng.
- Trước lúc chạy tổng, kiểm `git diff --check`, danh sách test và tệp thay đổi. Chốt SHA mã ứng viên bằng commit cục bộ chỉ gồm thay đổi của phiên khi an toàn. Nếu có chỉnh sửa của người dùng chưa thể tách, lưu chính xác diff và fingerprint, không tự nhận bản test là HEAD sạch. Không chỉnh file ứng viên, chạy build khác hoặc thay phụ thuộc trong khi chờ. Xem xét chặn sớm bước Edge dài khi Python, lint hoặc unit đã thất bại, có test chứng minh runner vẫn báo FAIL và giữ log.

## 5. Nghiệm thu cuối đêm

**Trước khi khóa** chạy trong môi trường offline ở trên với thư mục `score` chưa tồn tại. Nếu cần chạy lại, tạo thư mục mới. Kiểm kết quả và mã thoát sau từng lệnh. Với lỗi thật, điều tra và sửa trước khi sang kiểm tổng.

```powershell
& $py -m pytest -q tests/test_review120.py tests/test_review130.py tests/test_review140.py tests/test_review150.py tests/test_overnight151.py --tb=short
& $py -m tools.transfer151
& $py -m tools.eval15 "$env:DAW_RUN\score"
```

Mục tiêu 165 + 38 + 38 = **241/241** lượt gốc và phụ lục, 12/12 chuyển tình huống, không mất ID đã đạt ở 00, 10, 01, 11. Nếu bổ sung test, báo thêm riêng. Chỉ sau khi đạt mới thực hiện `final` một lần trên ứng viên mới. Chọn GUID riêng và lưu ngay vào STATE.

```powershell
$runId = [guid]::NewGuid().ToString()
Write-Output $runId
powershell.exe -NoProfile -File .\tools\check15.ps1 -Suite final -RunId $runId
$finalExit = $LASTEXITCODE
Write-Output "final exit $finalExit"
```

1. **Đang chạy.** Quan sát tiến độ qua thời gian cập nhật, `status.jsonl`, `edge*.time` và hoạt động tiến trình. Không xem im lặng stdout là treo. Nếu không tiến triển, xem lỗi và tiến trình con trước khi dừng đúng tiến trình thử mình quản lý. Không kill theo tên ứng dụng. Không giảm số ca để vừa thời gian. Chỉ tiếp tục đúng RunId nếu đầu vào được xác nhận. Lượt Edge đang dở có thể phải chạy lại cả bước.
2. **Kiểm đầy đủ.** So số ID ở `list.out` với `edge.out`, `selection.out` với từng `edge-00/10/01/11.out`, xem cả `coverage*.json` và lỗi callback. Mốc cũ 991 + 4 × 52 chỉ để phát hiện mất test. Tính cả ca mới. Không cho PASS khi còn thiếu ID, trùng, skip, retry, flaky hoặc tiến trình ngắt. Rà ảnh 1366×768, 1536×864, 1920×1080, CSS zoom 100% và 125%, bàn phím, focus và nút gửi.
3. **Gemini.** Khi build hợp lệ, chạy `.\.venv\Scripts\python.exe -m tools.live15 --dry-run` trên đúng mã mới. Xác minh G1–G6, sáu trường hiển thị, biên nhận trùng runtime, số lượt và đường fallback. Kiểm riêng ba lượt trong cùng phiên vì G6 chạy riêng chưa chứng minh ghi nhớ. Ghi `MOCK PASS` nếu đạt. **Không chạy --run, --resume của tools.live15 hay cấp quyền chi tiền trong phiên này.** Gemini thật để `LIVE BLOCKED`. Không ghi log bí mật, audio, hội thoại riêng hoặc đường dẫn cá nhân.
4. **Bộ cài.** Nếu code chạy có thay đổi, dựng kit mới bằng `release_windows.py`, chỉ rõ `--wheels`, `--preview-wheels` và `--output` riêng dưới `.local-grading/v151`. Xác minh trước kho wheel theo lock và các lệnh đã thành công trong repo. Không ghi đè kit3 hoặc lấy kết quả kit cũ. Đối chiếu ZIP SHA-256, `pc15.json`, 350 bài, nội dung không kèm key, dữ liệu thử riêng hay thư viện cá nhân. Giải nén vào thư mục thử mới có dấu và khoảng trắng, chạy `install.cmd --no-pause`, kiểm phụ thuộc và các test thực sự có trong kit.
5. **Lưu và khôi phục.** Dùng `tools.kit14` với thư mục kit đã cài để kiểm bốn lần khởi động, lưu và khôi phục. Sau đó `tools.upgrade15` với thư mục kit đó để đối chiếu sổ 15.0. Bản gốc đối chiếu ở `.local-grading/v151/source15` phải đúng `202f76bb`. Nếu thiếu, trích bằng `git archive` vào nơi mới an toàn. Mỗi lệnh cần một `DAW_RUN` mới là con trực tiếp của `.local-grading/v151`. Ví dụ dưới giả định `$kit` đã được gán đường dẫn tuyệt đối đến thư mục cài thử chứa `pc15.json`. Chỉ kiểm launcher khi cổng 8765 trống. Không dùng thư viện người học.

```powershell
$env:DAW_RUN = Join-Path $PWD (".local-grading\v151\" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
& $py -m tools.kit14 $kit
# Kiểm mã thoát, giữ log, xác minh source15 và cổng 8765 trước lệnh kế.
$env:DAW_RUN = Join-Path $PWD (".local-grading\v151\" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:DAW_RUN | Out-Null
& $py -m tools.upgrade15 $kit
```

6. **Nghiệm thu con người.** Giữ hai phiếu mù 36 cặp trong `.local-grading/v151/blind3/forms` nếu còn, không tự điền hoặc gửi ra ngoài. Nếu câu trả lời của bản vá đã đổi, tạo bộ mới đúng phiên bản ở thư mục khác, tách đáp án và ghi seed. Không nhận là đã nghe thật hoặc thực hành trên FL Studio nếu không có người kiểm.

## 6. Báo cáo để tôi đọc sáng hôm sau

Cập nhật `TASKS.md`, `docs/v15.0.1/PROGRESS.md` và `docs/v15.0.1/REVIEW.md`. Tạo `docs/v15.0.1/validation.json` tổng hợp đã lọc theo từng run, SHA đã kiểm, fingerprint, mã runtime, hash kit, lệnh, mã thoát, thời gian và kết quả. Không gộp số của phiên cũ với mã mới. Tách SHA mã đã kiểm với commit tài liệu sau đó. Không đưa log thô, tệp âm thanh, khóa, sổ hay phiếu mù vào Git.

Kết thúc bằng bản tóm tắt tiếng Việt ngắn gồm **đã sửa**, **bằng chứng trước và sau**, **thời gian**, **trạng thái PC, bộ cài, Gemini mô phỏng, Gemini thật, học viên**, **việc còn thiếu** và **một lệnh tiếp tục đúng trạng thái nếu cần**. Ghi PASS, FAIL, IN PROGRESS, BLOCKED hoặc NOT RUN theo thực tế. Nếu vẫn còn việc tự làm được và phiên còn hoạt động, làm tiếp thay vì chỉ hướng dẫn tôi.

## Phụ lục · 38 lượt kiểm thử bổ sung

Lưu khối dưới vào `tests/test_overnight151.py`. Đây là bài kiểm bổ sung đã tái hiện vấn đề ở bản push. Không thay thế bộ 38 lượt cũ. Với test Trap, giữ được kiểm đường `style=Trap` và `goal=groove`. Nếu bổ sung trường nhận dạng bài, thêm test với trường tường minh và kiểm tương thích cho client cũ. Hành vi tổng quát khi chưa xác nhận ánh xạ không được suy đoán nhạc cụ.

```python
"""New PC 15.0.1 regression cases. No provider call or real learner data."""
from io import BytesIO
import json
import mido
import numpy as np
import pytest
from coach import teacher15
from coach.inspection14 import revision
from tests.test_focus15 import render
from tests.test_review150 import ask, flags, http
from tests.test_teacher15 import valid


def preview(r):
    assert r.get("teacher15"), r.get("next_action")
    return r["teacher15"]["preview"]


@pytest.mark.parametrize("text,key,tempo", [
    ("Tăng thêm 8 BPM, à khoan, đừng làm gì cả.", "D", 88),
    ("Tăng thêm 8 BPM, hủy lệnh vừa rồi.", "D", 88),
    ("Tăng thêm 8 BPM, thôi bỏ đi, để y như cũ.", "D", 88),
    ("Chuyển sang Mi thứ, tăng 4 BPM, à không, giữ nguyên cả hai.", "D", 88),
    ("Giảm 4 BPM, đừng chuyển sang Mi thứ.", "D", 84),
], ids=["old-control","cancel","retract","both","partial-control"])
def test_night_draft(http, flags, text, key, tempo):
    base = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    result = ask(http, text, base)
    c = result["conversation"]["composition"]
    assert (c["key"], c["tempo"]) == (key, tempo), result["next_action"]


def test_night_targets(http, flags):
    r = ask(http, "Tăng velocity kick và snare, giảm lực hi-hat, đừng đổi tempo.")
    p = preview(r)
    assert sorted(p["steps"]) == sorted([
        "force kick +1 selection", "force snare +1 selection", "force hi-hat -1 selection"])
    assert "keep tempo loop" in p["constraints"]


def test_night_split(http, flags):
    r = ask(http, "Em muốn chuyển riêng clap ra Pattern 2, giữ hi-hat trong Pattern 1.")
    action = r["next_action"].lower()
    steps = " ".join(preview(r)["steps"]).lower()
    for value in (action, steps):
        assert "clap" in value and "hi-hat" in value, value
        assert "giữ clap" not in value and "chọn riêng nốt hi-hat" not in value, value


def test_night_length(http, flags):
    r = ask(http, "Đừng giảm velocity kick, chỉ rút ngắn nó thôi.")
    assert "kick" in r["next_action"].lower() and "hi-hat" not in r["next_action"].lower()
    assert preview(r)["steps"] == ["length kick -1 selection"]


def test_night_written_follow(http, flags):
    a = ask(http, "Cho kick mạnh hơn và hi-hat nhẹ hơn, giữ snare, giữ nguyên nhịp.")
    b = ask(http, "Cái sau em vẫn chưa nghe ra", a)
    c = ask(http, "Em đã solo rồi, nghe chung vẫn bị chìm", b)
    p = preview(c)
    assert p["focus"] == "hi-hat" and "solo hi-hat" in p["tried"], p
    assert "masked in mix" in p["reported"]
    assert {"keep tempo loop", "keep force snare"} <= set(p["constraints"])


def test_night_gain_scope(http):
    x = .32 * np.sin(2 * np.pi * 500 * np.arange(48000) / 48000)
    a, b = render(x), render(x / 2)
    r = http.post("/api/v1/inspect14", params=dict(ext="wav", size=len(a),
                  expected=revision(a), aligned=True, role="mix"),
                  content=a+b, headers={"x-teacher15":"preview"})
    assert r.status_code == 200 and r.json()["pair"]["same_shape"]
    packet = http.app.state.tickets15[r.json()["teacher15"]["id"]].packet
    data = valid(packet)
    data["action_ids"] = packet.preview()["actions"]
    data["hypothesis"] = "Có thể hai bản nghe giống nhau sau khi cân mức."
    assert teacher15.validate(packet, data)
    # Negative examples are deliberately synthetic, never quotes from Gemini.
    for claim in ("Có thể bản sau nghe rộng hơn vì có thêm tiếng piano.",
                  "Có thể bản sau nghe khác vì có thêm tiếng guitar."):
        with pytest.raises(ValueError):
            teacher15.validate(packet, dict(data, hypothesis=claim))


def drum(kick, hat, snare):
    f = mido.MidiFile(type=0, ticks_per_beat=480)
    tr = f.add_track()
    for pitch, v in [(36, kick), (42, hat), (38, snare)]:
        tr.append(mido.Message("note_on", channel=9, note=pitch, velocity=v))
        tr.append(mido.Message("note_off", channel=9, note=pitch, time=120))
    buf = BytesIO()
    f.save(file=buf)
    return buf.getvalue()


def test_night_trap_feedback(http):
    a = drum(70,85,90)
    outcomes = []
    for snare, ok in [(90,True),(86,False)]:
        r = http.post("/api/v1/inspect14", content=a+drum(84,76,snare),
            params=dict(ext="mid", size=len(a), expected=revision(a),
                        aligned=True, style="Trap", goal="groove"),
            headers={"x-teacher15":"preview"})
        assert r.status_code == 200
        obj = r.json()
        assert obj["drums"]["ok"] is ok
        p = preview(obj)
        content = json.dumps([p["steps"],p["facts"],p["constraints"]],
                             ensure_ascii=False).lower()
        outcomes.append(content)
    assert outcomes[0] != outcomes[1], outcomes
    for content in outcomes:
        assert "snare" in content and "dịch riêng đầu nốt" not in content
        assert "rút đuôi 808" not in content
```
