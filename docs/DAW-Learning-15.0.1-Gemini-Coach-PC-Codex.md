# DAW Learning 15.0.1 · Lệnh triển khai cho Codex trên Windows PC

**Hãy thực hiện ngay trong repository.** Đọc hết file, gồm phụ lục kiểm thử. Tự kiểm tra mã, lập kế hoạch ngắn, sửa frontend và backend, chạy ứng dụng, kiểm thử từng mốc, xử lý lỗi, đo thời gian và bàn giao bản vá. Tiếp tục đến khi hết việc có thể làm trong phạm vi này. Không dừng sau khi đưa kế hoạch hoặc sau mỗi mốc để chờ tôi duyệt.

- Nguồn tham chiếu là [feature/daw-learning-15-gemini-teacher-pc](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-15-gemini-teacher-pc), commit `202f76bb2531254b1a20725503d735879ee3311d`. Nhánh làm việc đề xuất là `fix/daw-learning-15-0-1-coach-pc`. Kiểm tra nhánh và thay đổi đang có trước khi tạo hoặc tiếp tục nhánh. Nếu nguồn đã tiến xa hơn, giữ phần mới, ghi SHA thực tế, kiểm lại lỗi trước khi sửa. Bảo toàn công việc đang dở và thư viện người học. Không reset, tự merge hoặc phát hành.
- Chỉ Windows PC, Edge, FL Studio, tiếng Việt cho người mới học R&B, Trap, Pop hiện đại. Giữ UI Studio, bàn phím, khả năng chạy ngoại tuyến và mặc định FTS với Graph/Agent `00`. Không triển khai mobile, đổi model, huấn luyện, thuê GPU, thiết kế lại toàn app hoặc mở rộng sang 16.0.
- Đọc `AGENTS.md`, `TASKS.md` và các tài liệu cần thiết tại `docs/v15/`. Sau mỗi mốc, ghi vào `TASKS.md` phần đã sửa, lệnh, số đạt/trượt, thời gian, lỗi còn lại và việc tiếp theo. Có thể tiếp tục từ đó khi phiên bị gián đoạn. Sửa lỗi phát sinh ngay, chạy lại ca trượt cùng các ca liên quan. Nếu thiếu quyền ngoài, người chấm hoặc thiết bị, đánh dấu đúng phần bị chặn rồi tiếp tục việc độc lập.

## Năm mục tiêu nghiệm thu

| Mục tiêu | Cách chứng minh |
|---|---|
| 1. Hiểu tiếng Việt tự nhiên | Câu lược từ, phủ định, đổi ý và yêu cầu đa kênh giữ đúng đối tượng, hướng chỉnh và điều cấm. |
| 2. Gemini theo được mạch học | Người mới có thể hỏi tiếp ít nhất hai lần trong cùng một phiên. Dữ kiện và việc đã thử được giữ đúng, không lặp lời giảng cũ. |
| 3. Chỉ nhận xét trong phạm vi dữ liệu | WAV chỉ khác mức không sinh kết luận về phối khí. Nội dung MIDI khớp mốc được chỉ. |
| 4. Đánh giá khả năng tự sửa bài | Học viên có vòng dự đoán, thử, so sánh, giải thích và vận dụng trên bài mới. Có cách chấm độc lập. |
| 5. Rút ngắn vòng sửa lỗi | Mỗi mốc chạy đúng nhóm cần thiết, đo thời gian thực tế, kiểm toàn bộ khi chốt và chứng minh không mất ca. |

## Mốc 0 · Tái hiện trước khi sửa và chuẩn bị kiểm thử nhanh

1. Kiểm tra môi trường theo repo, lệnh Windows và trạng thái Git. Dùng thư mục thử và SQLite riêng. Test tự động chạy trong tiến trình con đã loại API key, cờ live và tự mở trình duyệt. Dùng FTS, tắt suy luận local, giới hạn BLAS một luồng như `tools/check15.ps1`. Không in secret hoặc sửa cấu hình lâu dài của máy.
2. Trích **nguyên văn** khối `python` duy nhất ở cuối tài liệu thành `tests/test_review150.py`, UTF-8, LF, một newline cuối. Nếu tệp đã có, so sánh trước, không ghi đè thay đổi riêng. Bản gốc có SHA-256 `2f2362a25d4fdef901956abdb9711c28b3a37315c90ed8d18518af90d375425e`. Giữ nguyên các assertion. Bổ sung test khác cho hành vi mới, không sửa đề cho khớp lời đáp.
3. Chạy từ thư mục gốc trong môi trường test đã cách ly. Lưu kết quả hai lệnh riêng, kể cả khi lệnh thứ hai trả mã lỗi như dự kiến.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -q tests/test_review120.py tests/test_review130.py tests/test_review140.py --tb=short
& $py -m pytest -q tests/test_review150.py --tb=short
```

Đối chiếu trên `202f76bb` kỳ vọng bộ cũ **165/165** và bộ mới **12 đạt, 26 trượt**. Trong đó có bốn câu tiếng Việt × bốn cấu hình, hai ca WAV/MIDI và hai ca chính sách clap × bốn cấu hình. Đây là các lượt có lặp. Nếu kết quả khác, xác minh commit, phụ thuộc và ID test. Không cố tạo lại lỗi đã được sửa. Lưu danh sách ca làm chuẩn so sánh.

4. Đọc `docs/v15/validation.json` làm mốc lịch sử. Tổng các bước khoảng 7.738 giây. Edge chiếm khoảng 7.047 giây gồm 979 lượt chính và bốn lượt kiểm cấu hình theo nhóm. Không chạy lại cả bộ chỉ để lấy mốc thời gian. Đo thêm một nhóm nhỏ cố định trên chính máy này trước và sau tối ưu, ví dụ `windows15.spec` và `journeys15.spec`. Chỉ so các ID chung, cùng máy, cấu hình, bản build tương thích và cách đo.

**Đạt mốc 0** khi có log thử, danh sách lỗi và cách chạy lại từng nhóm. Các lỗi đúng dự kiến của bộ mới là đầu vào mốc tiếp theo.

## Mốc 1 · Hiểu đúng câu tiếng Việt và thao tác trên từng kênh

Đọc `coach/clauses14.py`, `api/drums15.py`, `api/windows14.py`, `api/mix_coach.py`, `api/teacher15.py` và đường tạo câu trả lời. Dùng chung một kết quả phân tích có kiểu dữ liệu cho bản nháp, hướng dẫn, thao tác, điều kiện giữ nguyên và phiếu Gemini. Giải quyết phủ định, phạm vi và ý định cuối **trước khi** cập nhật trạng thái hoặc đi tìm nguồn. Không xử lý từng câu mẫu bằng so khớp nguyên văn.

| Ca bắt buộc | Kết quả cần thấy |
|---|---|
| Vòng R&B 4 ô Rê thứ 88 BPM → “Tăng thêm 8 BPM, à khoan, đừng làm gì cả.” | Giữ nguyên cả bản nháp, gồm 88 BPM và giọng Rê thứ. Không áp dụng tạm 96 BPM, không sinh phiếu chỉnh sai. |
| “Chuyển sang Mi thứ rồi giảm đi 4 BPM cho mình nhé.” | Từ cùng bản gốc phải ra Mi thứ 84 BPM. “Chỉ là một phương án” giữ nguyên bản gốc. |
| “Trong Piano roll, tăng velocity cho kick, hi-hat thì giảm xuống, đừng đụng vào snare.” | Hai hướng ngược nhau gắn đúng hai kênh. Snare được giữ trong hướng dẫn và `constraints`. Không chuyển thành chỉnh toàn bộ. |
| “Cho kick đánh mạnh hơn và hi-hat nhẹ hơn, giữ nguyên nhịp.” | Ở ngữ cảnh này hướng dẫn lực đánh kick tăng và hi-hat giảm, giữ tempo và vị trí nốt. Không chuyển sang FPC, Swing Mix hoặc volume mixer. |
| “Đừng tăng velocity kick, em chỉ muốn nó dài hơn.” | Chỉ nói về kéo dài nốt kick, giữ velocity. Nhắc cách nghe kiểm nếu sample one-shot không đổi độ dài âm thanh. Không chuyển sang hi-hat. |
| Tăng lực kick, giảm lực clap hoặc tách hi-hat khỏi clap trong Pattern 1 | Cho xem trước Gemini khi câu hỏi kiến thức đủ căn cứ. Phân biệt từ “clap” trong thao tác với bài nghe mù. Giữ nguyên chặn tiết lộ đáp án, ngữ cảnh bài thi và dữ liệu riêng. |

Giữ phân biệt hủy toàn bộ và hủy một vế. Nếu người học nói “Tăng lực kick, khoan giảm hat” thì giữ riêng hat. Với câu thật sự thiếu đích hoặc mâu thuẫn chưa được sửa lời, hỏi một câu cụ thể, không tự chỉnh. Kiểm thêm hoán đổi thứ tự, không dấu, tên hi hat/hat/hihat, đổi nhạc cụ, từ “nó”, “cái sau”, giữ lưới và độ dài. Khi có và không có Graph/Agent, ưu tiên giữ đúng ý định.

**Kiểm ngay** bằng lệnh dưới cùng các test mới. Kiểm qua UI ít nhất một câu hủy, một câu đa kênh và cặp clap thường/ABX. Đối chiếu chữ hiển thị, trạng thái sau câu hỏi và dữ liệu sẽ gửi. Xác nhận chưa gửi khi chỉ mở preview.

```powershell
& $py -m pytest -q tests/test_review150.py -k "draft or two_moves or length_not_force or ordinary_clap" --tb=short
& $py -m pytest -q tests/test_intent15.py tests/test_packets15.py tests/test_transfer15.py tests/test_remedy13.py --tb=short
```

Mục tiêu **36/36** lượt tương ứng của phụ lục. Hai ca WAV/MIDI thuộc mốc 3 được phép còn đỏ tới lúc đó.

## Mốc 2 · Gemini hiểu người học đã làm gì trong cùng buổi học

Hiện `/teacher15/follow` tái dùng phiếu, chuyển sang `easier` và giới hạn một lần. Thay bằng ngữ cảnh học ngắn, có giới hạn trong RAM. Tận dụng `api/turn36.py`, `api/teacher15.py`, `coach/teacher15.py`, `coach/quota15.py`, `frontend/src/Teacher15.tsx` và `MixCoach.tsx`. Không tạo thêm chatbot song song.

- Giữ mục tiêu, trình độ, thể loại, kênh đang nói đến, điều cần giữ, mã bằng chứng, phiên bản phép đo, bước đã thử, cách giải thích đã dùng và kết quả **do người học xác nhận**. Dùng nhãn có cấu trúc và phạm vi đóng. Server xác thực và sở hữu dữ kiện. Không tin số đo hay quyền do client gửi lên.
- Hỗ trợ ít nhất ba lượt liên tiếp, gồm câu gốc và hai lượt hỏi tiếp. Ví dụ sau khi phân biệt kick và hat, “Cái sau em vẫn chưa nghe ra” phải quay đúng về hat. “Em đã solo rồi, nghe chung vẫn bị chìm” phải đề nghị một phép thử khác và giải thích cách tự kiểm. Nếu thiếu dữ kiện, nói rõ cần thêm gì. Không tự khẳng định học viên đã nghe ra.
- Tách trạng thái phiên học khỏi phiếu gửi dùng một lần. Giữ giới hạn thời gian, dung lượng, quyền và chi phí. Không để hai tab, hồ sơ hoặc bài học chia sẻ nhầm dữ kiện. Đổi tệp, mục tiêu, revision, nguồn bị thu hồi, hội thoại mới hoặc lượt về muộn phải vô hiệu hóa phần liên quan. Nút hủy phải bảo toàn bản nháp.
- **Tối thiểu hóa dữ liệu.** Hiển thị chính xác gói dữ kiện trước khi gửi. Không đưa câu gốc, hội thoại nguyên văn, audio, MIDI, FLP, đường dẫn, khóa hay sổ học cho Gemini. Mỗi lượt cần người dùng xác nhận riêng. Giữ phân biệt ngoại tuyến, mô phỏng và Gemini thật. Khi từ chối, lỗi mạng, sai định dạng hay hết hạn mức, giữ hướng dẫn local và nói rõ nguyên nhân. Không tự gọi lại hay trừ hai lần.
- Nếu đổi hợp đồng, cập nhật phiên bản, schema và kiểu TypeScript theo cơ chế repo. Không gán biên nhận cũ cho mã mới. Giữ sổ chi phí qua nâng cấp và khôi phục.

**Kiểm ngay** bằng `tests/test_teacher15.py`, `tests/test_packets15.py`, `tests/test_receipts15.py` và test mới cho nhiều lượt. Dùng mock để so payload thực từng lượt, trạng thái DOM và sổ chi phí. Chạy Vitest liên quan và Edge `journeys15.spec` cùng ca PC mới qua một phiên liên tục. Bắt buộc có kiểm đổi tệp giữa chừng, hai tab, gửi trùng, dừng quyền, timeout, trả lời đến trễ, không có key và mở lại bài. Kiểm bằng chứng cho thấy lượt ba thay đổi cách dạy chứ không chỉ thay câu chữ.

## Mốc 3 · Chấm WAV và MIDI dựa vào bằng chứng

Kiểm `coach/inspection14.py`, `coach/focus15.py`, `api/inspect14.py`, `coach/teacher15.py`, `frontend/src/Inspection14.tsx` và nơi phát A/B. Giữ DSP độc lập và chạy trên máy.

1. **WAV chỉ khác mức.** Khi A và B cùng đoạn, đủ tín hiệu và `same_shape` đúng, giải thích mức phát, sai số, cách cân RMS, đảo thứ tự và khả năng nghe giống nhau. Không suy ra thêm bè, đổi lớp nhạc, EQ, âm sắc, bản phối hay hơn hoặc khả năng nghe của học viên. Chặn cả câu bắt đầu bằng “Có thể” nếu không có căn cứ. Kiểm cả sáu trường lời giảng, kể cả câu hỏi gợi ý, bài tập và lượt giải thích lại. Chỉ dẫn prompt là chưa đủ. Ràng buộc nội dung được phép theo loại bằng chứng ở server. Khi không xác nhận được, dùng giải thích cục bộ an toàn và gắn nhãn đúng.
2. **Đối chứng.** Thử A và B đổi chiều, B có biên độ bằng nửa A với chênh xấp xỉ −6,0206 dB RMS, tín hiệu rất nhỏ, im lặng, clipping, sai mốc, khác hình dạng thật và bản mới thay thế. Giữ phân biệt “chưa đủ chắc” và “trùng trong sai số”. Không tự động loại mọi giả thuyết hợp lệ, không suy ra LUFS từ MIDI hay velocity chính xác từ WAV.
3. **MIDI.** Chọn đối tượng tham chiếu duy nhất cho ô, phách, nốt, chiều thay đổi và thời điểm `at`. Nếu liệt kê nhiều điểm, chỉ rõ điểm chính hoặc cho mỗi điểm một mốc. Giữ trường hợp vừa gần vừa xa lưới, đổi phía và độ nhún có chủ ý. Kiểm ba ô lệch thêm 4, 5, 26 tick, cả trường hợp chỉ cải thiện, hai mức bằng nhau, bản đồ tempo thay đổi và cặp không thể đối chiếu. Không được để thẻ nói ô 1 trong khi thời điểm thuộc ô 3.
4. **Nguồn FL Studio.** Kiểm ca Sensitivity của Quantizer đang hụt trong `tools/eval15.py`. Đối chiếu `fl-quant-zone` và nội dung thao tác với nguồn Image-Line tương ứng. Giữ nguyên đề và điểm lịch sử. Nếu sai ở tiêu chí nhận dạng nguồn, thêm phép chấm có phiên bản hoặc bảng ánh xạ được kiểm chứng cùng ca âm tính. Công bố kết quả gốc và kết quả bổ sung riêng, không đổi ID để lấy điểm.

**Kiểm ngay** hai ca còn lại của phụ lục, các bộ gain, focus, teacher và kiểm PC `inspect14.spec` cùng thử nghiệm mới. So phép tính độc lập với dữ liệu API, nội dung thẻ, gói Gemini và mốc nghe nếu UI có hỗ trợ. Dùng fixture tổng hợp hoặc nội dung được phép. Không tuyên bố đã nghe bằng tai từ kết quả trình duyệt.

```powershell
& $py -m pytest -q tests/test_review150.py -k "wav_gain_only or midi_focus" --tb=short
& $py -m pytest -q tests/test_gain15.py tests/test_focus15.py tests/test_teacher15.py --tb=short
& $py -m pytest -q tests/test_review150.py --tb=short
```

Mục tiêu **38/38** gồm cả tám lượt clap thường đi cùng kiểm tra chặn bài nghe mù.

## Mốc 4 · Kiểm tra người học có tự sửa được bài

Tận dụng luồng Studio, thẻ đo và sổ học hiện có. Mỗi bài gồm mục tiêu rõ, dự đoán ban đầu, bằng chứng từ A, một thay đổi trên bản sao trong FL Studio, nộp B, so lại, học viên tự giải thích và áp dụng sang C có dữ liệu khác. Không đánh đồng mở bài, bấm nút hoặc nhắc lại lời Coach với thành thạo.

| Bài dùng thử trên PC | Người học phải chứng minh được |
|---|---|
| R&B / Pop R&B, chừa khoảng cho giọng | Chọn một chỗ kiểm, thử tắt một lớp ở bản sao và mô tả khác biệt. Nếu chỉ có bản tổng, không khẳng định kênh nào gây che lấp. |
| Trap, kick và hi-hat | Điều chỉnh hai chiều lực đánh, giữ snare và nhịp. So với bản gốc, phân biệt lực đánh với lệch lưới có chủ ý. |
| Pop hiện đại, so điệp khúc | So A/B ở cùng mốc sau cân mức. Nêu được khi nào chỉ khác âm lượng và khi nào cần thêm bằng chứng. |

- Giữ cách học ngắn cho người mới. Mỗi lần chỉ rõ một hành động tiếp theo, điều cần nghe hoặc nhìn và cách kiểm nếu chưa thấy khác biệt. Thêm lựa chọn khi người học chưa xuất được WAV từ FL Studio. Bài chỉ thực hành bằng tay hoặc MIDI phải ghi đúng giới hạn.
- Kiểm đường đi đúng, làm sai, chưa nghe ra, thiếu dữ liệu và đổi bài. Ghi tiến độ vào sổ local khi được bật. Dùng đồng hồ giả để kiểm logic ôn sau 48 giờ và 7 ngày, không thay đồng hồ Windows, không chờ thật và không coi đây là bằng chứng học viên tiến bộ.
- Tận dụng `tools/panel15.py` và `tools/panel14.py` tạo bộ chấm mù **36 tình huống** với cùng đầu vào ở 15.0 và 15.0.1. Gắn đúng hai phiên bản khi xuất và chấm, ẩn nhãn, đảo thứ tự có seed, tách đáp án khỏi gói chấm. Hai người có chuyên môn chấm độc lập năm tiêu chí 0–2 gồm đúng kỹ thuật, đúng ý, căn cứ, khả năng làm theo và khả năng tự kiểm. Mục tiêu trung bình ≥ 8/10, không còn bất đồng nghiêm trọng chưa xử lý. Nếu chưa có người, tạo được bộ phiếu và lệnh chấm, ghi `NOT RUN` cho đánh giá người thật. Không tự điền phiếu, không tự gửi cho người ngoài.
- Trước khi tinh chỉnh theo các ca mới, giữ riêng một nhóm câu chuyển tình huống không trùng phụ lục. Báo điểm lần đầu và điểm sau sửa riêng. Đề nội bộ phải ghi là nội bộ. Chỉ gọi so sánh Gemini khi thực sự có câu trả lời live của bản tương ứng.

**Kiểm ngay** bằng test luồng học và sổ hiện có, test panel, ba hành trình PC trên dữ liệu mới, kiểm tải lại ứng dụng, bật/tắt lưu và không ghi nhầm hồ sơ. Nếu không có FL Studio thật, bàn giao kịch bản thực hành từng bước và đánh dấu giới hạn.

## Mốc 5 · Tối ưu thời gian và khóa bản vá

**Áp dụng chiến lược này từ mốc 0.** Hoàn thiện công cụ và đo lại tại mốc 5. Tận dụng `tools/check15.ps1`, `tools/verify_pc13.py`, `frontend/playwright.config.ts` và `frontend/e2e/server.ts`. Tránh tạo thêm một hệ thống kiểm thử song song.

| Khi nào | Phạm vi cần chạy |
|---|---|
| Mỗi vòng sửa | Chạy lại ca trượt trước, tiếp theo test trực tiếp của mô-đun và ca đối chứng. Nếu đổi UI, chạy Vitest theo tệp và Playwright theo spec bị tác động trên build mới. |
| Kết thúc mốc | Chạy nhóm bắt buộc nêu trong mốc, thêm test thực sự liên quan theo diff. Kiểm ứng dụng qua ít nhất một hành trình PC khi có thay đổi hành vi. |
| Trước chốt | Xác nhận 165 lượt cũ, 38 lượt mới, các ca thêm và `eval15` trên 00, 10, 01, 11. Dùng lại kết quả cùng đầu vào đã kiểm chứng nếu vừa chạy. |
| Ứng viên cuối | Một lượt `-Suite final` đầy đủ trên bản đã khóa. Đối chiếu ID, cấu hình, kết quả và build. Nếu có lỗi, sửa và chạy lại những gì đã mất hiệu lực. Không cấp PASS cho SHA khác. |

### Thay đổi thực sự cần làm trong bộ chạy

- Hiện `-Cases` chỉ lọc Edge, `stage` vẫn chạy nhiều test và biểu thức chọn tên kết thúc 13, 14, 15 bỏ sót `test_review150.py`. Sửa danh sách rõ ràng, không chạy trùng. Thêm tùy chọn chạy nhanh theo mốc, ví dụ `-Suite focus -Slice intent|dialogue|evidence|teaching`, hoặc công cụ tương đương có tài liệu và lệnh cụ thể. Không thay đổi ý nghĩa `final`. Khi chưa xác định được thay đổi ảnh hưởng phần nào, mở rộng kiểm tra.
- Theo dõi thời gian khởi động backend, xây KB, build, khởi chạy Edge và thực hiện từng spec. Giữ một worker mặc định, Edge headless và `--disable-gpu`. Không giật focus, mở hàng loạt cửa sổ, đổi độ phân giải hoặc đụng driver. Chỉ thử hai worker nếu chứng minh tách biệt DB, cổng, bộ nhớ, KB và thư mục kết quả. Không song song hóa nếu làm mất ổn định.
- Chọn ít nhất một cải tiến có thể đo được ngoài việc chọn nhóm, chẳng hạn loại bỏ kiểm TypeScript lặp khi `npm run build` đã chạy `tsc --noEmit`, hoặc chuẩn bị chỉ mục bất biến để sao chép riêng cho mỗi test tương thích. Giữ kiểm build sạch, khởi động mới, nâng cấp và phục hồi. Không dùng chung dữ liệu học viên giữa test. Không bỏ kiểm tra hay bỏ ảnh cần cho nghiệm thu để đạt chỉ tiêu tốc độ.
- Tái sử dụng kết quả chỉ khi đầu vào thực sự khớp. Bao gồm phiên bản mã, thay đổi chưa commit, phụ thuộc, dữ liệu KB, spec, cờ, tham số, browser, hash build và log liên quan. Không dùng cache của test lỗi hay bị ngắt. Kiểm tình huống resume đúng, sai hash, thay tệp, đổi cờ và bộ lọc trả về 0 ca. Chạy riêng công cụ kiểm test bằng tiến trình con để mã thoát PowerShell không ngắt toàn bộ phiên.
- So thời gian trước/sau trên cùng nhóm ID, ghi tổng thời gian thực từng mốc và số lượt toàn bộ tránh được. Phân biệt lợi ích do chạy ít ca lúc phát triển với tốc độ trên cùng số ca. Mục tiêu là rút ngắn vòng phản hồi. Không cam kết mốc phút khi chưa đo.

### Kiểm chốt và Gemini

1. Chạy `tools.eval15` trong môi trường Windows test offline có `DAW_RUN`, `DAW_DISABLE_LOCAL_MODEL=1`, KB riêng và thư mục đầu ra chưa tồn tại. So từng ID với lịch sử 239/240 mỗi cấu hình, không đánh mất ca từng đạt. Báo riêng sai lệch Quantizer. Kiểm 1366×768, 1536×864, 1920×1080 ở CSS zoom 100% và 125%, bàn phím, hủy, focus, cuộn và không che nút xác nhận.
2. Dùng lệnh hiện có ở gốc repo. Xác nhận build thành công trước khi chạy kiểm Gemini mô phỏng. Giữ các spec PC mới trong danh sách kiểm cấu hình liên quan.

```powershell
powershell.exe -NoProfile -File .\tools\check15.ps1 -Suite final
# Sau khi kiểm mã thoát và xác nhận đúng build, chạy mô phỏng.
.\.venv\Scripts\python.exe -m tools.live15 --dry-run
```

3. Đối chiếu danh sách `@pc` hiện tại với kết quả thực, không gắn cứng 979. Báo cả ID mất, mới, trùng, skip, retry, flaky, stdout/stderr, lỗi callback và tiến trình còn sót. Nếu đóng gói hoặc thay đổi thành phần được phân phối, kiểm bản cài mới, sao lưu và phục hồi trên thư viện tạm trước khi giao gói. Không sử dụng ZIP cũ cho build mới.
4. **Không tự tiêu tiền cho đợt thử mới.** Quyền G1–G6 của 15.0 đã đóng. Không bật lại, lấy quyền hằng ngày thay thế hay suy ra có quyền từ việc máy có key. Kiểm mô phỏng qua UI đủ sáu ca và luồng hỏi tiếp mới, kể cả cùng một phiên A/B với hai lượt hỏi tiếp. Nếu đã có phê duyệt mới, còn hiệu lực cho đúng bản dựng, phạm vi và ngân sách 15.0.1, chỉ chạy live trong phạm vi đó. Dùng dữ liệu thử, không retry tự động. Đối chiếu model, HTTP, phiên bản, mã yêu cầu đã băm, DOM, token và sổ chi. Nếu thiếu quyền, ghi `LIVE BLOCKED` cùng lệnh tiếp tục và hoàn thành mọi kiểm tra offline. Không lấy kết quả live 15.0 làm bằng chứng live 15.0.1.

## Bàn giao

- Ghi thay đổi trong `TASKS.md`, cập nhật changelog và một báo cáo tập trung `docs/v15.0.1/REVIEW.md`. Nêu commit, môi trường, thay đổi, từng lỗi trước/sau, lệnh chạy nhanh và chạy đầy đủ, thời gian, cách chạy lại khi bị ngắt, kết quả PC, tình trạng Gemini và thẩm định sư phạm. Giữ log thô cục bộ đã lọc, không commit dữ liệu riêng.
- Kết luận riêng cho bản vá kỹ thuật, Gemini live và hiệu quả học tập. Chỉ ghi PASS khi có bằng chứng. Trường hợp thiếu kiểm thực tế ghi BLOCKED hoặc NOT RUN. Không tuyên bố hoàn tất thẩm định người học nếu mới chạy mô phỏng.
- Trả lời tôi ngắn bằng tiếng Việt. Nêu đã sửa gì, còn vướng gì, thời gian tiết kiệm đo được và cách mở bản PC để thử ba bài học. Nếu có phần chưa đạt vẫn có thể tự sửa, tiếp tục làm trước khi bàn giao.

## Phụ lục duy nhất · Bộ hồi quy gốc 15.0

Khối sau là nội dung `tests/test_review150.py`. Trích mã giữa hai hàng rào Markdown, không lấy chính hàng rào. Chạy từ gốc repository với môi trường Python của dự án.

```python
"""PC15 acceptance probes for 202f76bb. Run from DAW-Learning's source root.

Copy to tests/test_review150.py and run:
    python -m pytest -q tests/test_review150.py --tb=short
Uses the repository's offline fixtures, a temporary DB, and synthetic signals.
No credentials or Google requests. Red tests are proposed acceptance criteria.
The two ordinary-clap checks are policy proposals, not authorization to share
a blind test. Never remove the guard on a genuine blind exercise.
"""
from io import BytesIO
import json
from urllib.parse import quote

import mido
import numpy as np
import pytest

from api.inspect14 import inspect
from coach import teacher15
from coach.focus15 import focus
from coach.inspection14 import revision
from tests.test_focus15 import render
from tests.test_review140 import flags, http  # noqa: F401  (pytest fixtures)
from tests.test_teacher15 import valid


def ask(client, text, previous=None):
    body = dict(question=text, daw="FL Studio", guided=True, rerank=False)
    if previous is not None:
        body.update(previous=previous["topic"], symbol=previous["symbol"],
                    conversation=previous["conversation"])
    r = client.post("/api/v1/mix-coach?size=0", headers={
        "x-question": quote(json.dumps(body)), "x-teacher15": "preview"})
    assert r.status_code == 200, r.text[:160]
    return r.json()


@pytest.mark.parametrize("question,key,bpm", [
    ("Đổi sang Mi thứ chỉ là một phương án, mình chưa muốn đổi.", "D", 88),
    ("Chuyển sang Mi thứ rồi giảm đi 4 BPM cho mình nhé.", "E", 84),
    ("Tăng thêm 8 BPM, à khoan, đừng làm gì cả.", "D", 88),
], ids=["keep-control", "apply-control", "cancel-tempo"])
def test_draft(http, flags, question, key, bpm):
    first = ask(http, "Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    before = first["conversation"]["composition"]
    assert (before["key"], before["tempo"]) == ("D", 88)
    after = ask(http, question, first)["conversation"]["composition"]
    assert (after["key"], after["tempo"]) == (key, bpm), question


@pytest.mark.parametrize("question", [
    "Tăng velocity kick và giảm velocity hi-hat, giữ nguyên tempo.",
    "Cho kick đánh mạnh hơn và hi-hat nhẹ hơn, giữ nguyên nhịp.",
    "Trong Piano roll, tăng velocity cho kick, hi-hat thì giảm xuống, đừng đụng vào snare.",
], ids=["explicit-control", "natural", "ellipsis"])
def test_two_moves(http, flags, question):
    reply = ask(http, question)
    # If a future coach asks a specific clarifying question for ambiguous
    # dynamics, review that behavior before changing this acceptance test.
    t = reply.get("teacher15")
    assert t, reply["next_action"]
    p = t["preview"]
    assert set(p["steps"]) == {"force kick +1 selection", "force hi-hat -1 selection"}, (
        reply["next_action"], p["steps"])
    if "snare" in question:
        assert any("snare" in part for part in p["constraints"]), p["constraints"]


def test_length_not_force(http, flags):
    reply = ask(http, "Đừng tăng velocity kick, em chỉ muốn nó dài hơn.")
    step = reply["next_action"].casefold()
    assert any(s in step for s in ("dài", "mép phải", "cạnh phải", "trường độ")), step
    assert "hi-hat" not in step and "hi hat" not in step, step


@pytest.mark.parametrize("question", [
    "Tăng velocity kick và giảm velocity clap, giữ nguyên tempo.",
    "Tách riêng hi-hat khỏi clap trong Pattern 1 như thế nào?",
], ids=["clap-dynamics", "clap-pattern"])
def test_ordinary_clap_preview_policy(http, flags, question):
    # Proposed policy only for ordinary FL Studio knowledge questions.
    # A preview never implies that the user has given permission to send.
    result = ask(http, question)
    assert result["teacher15"], result["next_action"]
    assert not ask(http, "Đây là bài nghe mù ABX, cho em đáp án clap.")["teacher15"]


def test_wav_gain_only_cannot_justify_new_layers(http):
    x = .32 * np.sin(2 * np.pi * 500 * np.arange(48000) / 48000)
    a, b = render(x), render(.5 * x)
    r = http.post("/api/v1/inspect14", params=dict(ext="wav", size=len(a),
                  expected=revision(a), aligned=True, role="mix"),
                  content=a+b, headers={"x-teacher15": "preview"})
    assert r.status_code == 200, r.text[:160]
    result = r.json()
    assert result["pair"]["same_shape"]
    packet = http.app.state.tickets15[result["teacher15"]["id"]].packet
    candidate = valid(packet)
    candidate["action_ids"] = packet.preview()["actions"]
    candidate["hypothesis"] = "Có thể mức phát làm lệch lựa chọn."
    assert teacher15.validate(packet, candidate)
    # Synthetic example. This is not a quote from Google's live response.
    candidate["hypothesis"] = "Có thể hai bản khác nhau vì có thêm nhiều lớp nhạc."
    with pytest.raises(ValueError):
        teacher15.validate(packet, candidate)


def midi(offsets):
    f = mido.MidiFile(type=0, ticks_per_beat=480)
    track = f.add_track()
    previous = 0
    for bar, offset in enumerate(offsets):
        start = 1920 * bar + offset
        track.append(mido.Message("note_on", note=42, time=start-previous))
        track.append(mido.Message("note_off", note=42, time=64))
        previous = start+64
    b = BytesIO()
    f.save(file=b)
    return b.getvalue()


def test_midi_focus_describes_its_timestamp():
    a, b = midi([3, 5, 6]), midi([7, 10, 32])
    data = inspect(a+b, len(a), "mid", revision(a), True, None, None, None, None)
    assert [r["change"] for r in data["positions"]] == [4, 5, 26]
    card = focus(data, "Mix", "unknown", "auto")
    # Either the earliest or the largest change may be chosen. It must
    # appear in the text if it supplies the timestamp for that card.
    assert any(row["text"] in card["measured"] and
               abs(row["at"] - card["at"]) < 1e-6 for row in data["positions"]), (
        card["measured"], card["at"], data["positions"])
```
