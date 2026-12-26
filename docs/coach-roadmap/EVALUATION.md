# Kiểm chứng Coach trên PC

Kết quả nội bộ do cùng một tác nhân soạn và chạy. Thư mục gốc của log là `.local-grading/road33/`. Mỗi snapshot lấy từ git archive, dùng thư viện SQLite và DAW_KB riêng. Windows, Python 3.11.9, Node 22.22, Edge 159.0.4402.72. Không chạy ca compact. Các mốc gồm cả lần lỗi.

| Mốc | Python | FE unit | Edge PC | Bằng chứng |
|---|---:|---:|---:|---|
| 5f99858 | 849 | 13 | 54/54 | base |
| 455f504 | chưa chạy trọn | 13 | chưa chạy | v301, sinh OpenAPI trùng Question |
| 8f2a8f9 | 912 | 13 | 58/58 | v301b |
| a6a9fe1 | 916 | 13 | 57/58 | v31, lỗi khởi tạo thư viện ở 1440. retry31 chạy lại 3/3. Chưa xác định nguyên nhân lần đầu |
| 184f612 | 922 | 13 | 58/59 | v32, bộ chọn WAV khớp thêm ô JSON. Đã sửa thời điểm tạo ô JSON |
| 938eb65 | 967 | 13 | 60/60 | v33 |
| 7cc0d64 | 974 | 13 | 63/63 | integrated, có 2 cảnh báo Python. Kiểu sinh từ OpenAPI trùng byte với bản commit |

## Bằng chứng theo yêu cầu

- **3.0.1** · tests/test_teacher.py, test_mix_coach.py, teacher-pc.spec.ts, mix-coach.spec.ts, path-pc.spec.ts. Trước sửa có 38 lỗi trên 63 ca mới. Trình duyệt gửi 1.024.088 byte khi đóng B. Sau sửa gửi 512.044 byte cho mốc A và 0 byte cho Pattern 2 với tệp thử này. So PCM giải mã với tổng hai kênh chia hai, ba tần số lấy mẫu. Đã mở ảnh road33red21366.png, road33green1366.png, road33e321366.png và road33live.png. Edge zoom 125% và 150% trong zoom-pc. Chưa có đối chiếu độc lập cho mọi cấu hình zoom trên trang Coach.
- **3.1** · test_kb_review.py, test_collect.py, test_knowledge.py. Kiểm tra checkpoint, Retry-After, lỗi index, xây gia tăng, rollback sau thu hồi, quyền nhúng và ma trận sai chiều. Vector chỉ thử hợp đồng bằng fixture. Chưa chạy embedding thật. Xem [kiểm kê](inventory.json).
- **3.2** · test_dialogue.py, test_coaching.py, dialogue-pc.spec.ts và coach-storage-pc.spec.ts. Ca riêng ngoài snapshot kiểm tra hai tab, tải và khôi phục JSON, từ chối sai hồ sơ, mất mạng và thử lại, storage/edge.log 1/1. Trò chuyện dùng tham chiếu ngắn, không học trọng số. Chưa có xác minh rằng hủy ở trình duyệt sẽ dừng phép tính đã bắt đầu của Ollama.
- **3.3** · test_studio_review.py, review-pc.spec.ts và listening-pc.spec.ts. MIDI 480 PPQ, 120 BPM, 24 tick tương đương 25 ms, biên một tick. Bài cao độ 440 Hz dịch từ −100 đến +110 cent, sai số cho phép 3 cent trên sóng sin. Tín hiệu im lặng không có giá trị. Kiểm tra ghép nốt một lần, CC64, các cửa sổ RMS và thay đổi phổ. Kiểm lại audio stem bằng tổng mẫu. Đã xem road33e33stem.png. Chưa đủ ví dụ về chuyển số chỉ nhịp, trôi chậm, hòa âm phức, độ chính xác cao độ trên người thật và nhận dạng thay đổi phối khí.

## Hồi quy và tập khóa

Legacy 24/24 nguồn đầu và 4/4 ngoài phạm vi trên baseline và integrated. Bốn bộ 3.0 do Codex viết, mỗi bộ có 40 câu nguồn, 10 ngoài phạm vi và 10 thiếu dữ liệu. Baseline blind 39/40 và holdout 38/40 nguồn. 31/40 cặp ID–mục của blind có mặt ở holdout. Các câu hỏi tìm nguồn này không có bản nhạc. Ở 7cc0d64 cả bốn bộ đều qua 40/40 câu nguồn, 10/10 ngoài phạm vi và 10/10 thiếu dữ liệu mỗi bộ. Chỉ số không thay cho đánh giá giảng dạy.

| Tập nội bộ | Hit@1 | Hit@3 | MRR@5 | Ngoài phạm vi | Làm rõ | An toàn |
|---|---:|---:|---:|---:|---:|---:|
| Development sau sửa 2455a5a | 60 | 60 | 1 | 20 | 20 | 20 |
| Locked ban đầu 2455a5a | 24 | 27 | 0,4283 | 17 | 20 | 20 |
| Locked đã dùng để sửa, chỉ hồi quy | 56 | 57 | 0,9417 | 20 | 20 | 20 |
| Fresh thay thế tại 3ee74dd | 42 | 44 | 0,725 | 20 | 20 | 20 |
| Ngưỡng | 51 | 55 | báo riêng | 19 | 19 | 20 |

**FAIL** về truy xuất. [Kết quả từng ca](cases.csv) nối theo tên tập và số thứ tự từ 1 tới [câu hỏi đã khóa](../../tests/coach_pc/manifest.txt). Không loại ca sai. Mỗi tập có 30 cặp câu cùng nguồn, 60 câu còn lại chia ba nhóm. Development với locked trùng 0 câu chuẩn hóa, 0 họ được gắn nhãn và 0 cặp nguồn–mục, trùng 1 chủ đề. Với fresh lần lượt 0, 0, 0, 4. Không có audio trong các tập này. Các ca thu hồi nguồn kiểm tra trên index sao chép và rollback. Các phép thử ngoài phạm vi kiểm tra không trả trích dẫn hay số đo. Kiểm tra làm rõ yêu cầu có đầu vào thiếu và loại trường hợp chỉ nói chưa tìm thấy. Chưa đánh giá thủ công hỗ trợ phát biểu, khả năng làm theo và mức dễ hiểu. Không chấm đạt 54/60. Nếu dùng lỗi fresh để sửa, phải giữ kết quả này rồi tách bộ khóa tiếp theo.

## Hội thoại, model và hiệu năng

[81 lượt trong 20 kịch bản](turns.csv) chạy ở ba chế độ. Lần đầu ngoại tuyến 16/20. Sau sửa LUFS và cách giải thích stem, 20/20 trên từng chế độ. Chấm bằng từ khóa, mốc và điều kiện ABX. Thao tác đổi hồ sơ trong kịch bản Python xóa tham chiếu phía client, còn cách ly trình duyệt được kiểm riêng bằng Edge. Chế độ local có 39 lượt ghi model. Đây là kiểm tra hẹp. Không suy ra 100% đúng sư phạm.

Qwen2.5 0.5B chạy CPU. Trong bộ blind 3.0, model32 chấp nhận 0/40, model32b sau sửa 18/40, dự phòng 22. Chỉ model sinh câu hỏi nghe. Lượt đầu 1518 ms, trung vị 1318 ms, p95 1986 ms tính cho toàn pipeline có model, không phải thời gian GPU hoặc LLM riêng. Khi đã xem dữ liệu thì bộ này chỉ có ý nghĩa hồi quy.

Máy có 12 CPU logic, RAM 34,14 GB. Index 311.296 byte, không vector. Phiên preview chiếm khoảng 126 MB working set tại thời điểm đo trước thử, không đại diện đỉnh RAM. [Đo 31 lượt](perf.json) trên Trap-2 A/B, 4,2 s, DSP gồm preview có p50 4,74 ms và p95 6,94 ms. Truy vấn nốt thêu có p50 8,23 ms và p95 9,37 ms. Chưa cô lập chi phí khởi động tiến trình, cold model và tài nguyên đỉnh.

## Cách lặp

Chọn một thư mục mới. Không ghi đè báo cáo trước. Venv và lệnh chuẩn bị ở [RELEASES](RELEASES.md).

```powershell
& $py -m pytest -q tests/test_teacher.py tests/test_kb_review.py tests/test_dialogue.py tests/test_studio_review.py
npm.cmd --prefix frontend run test:e2e:pc -- --workers=1
& $py -m tools.teacher_eval --split development --output "$qa/eval"
& $py -m tools.teacher_eval --split locked --output "$qa/eval"
& $py -m tools.teacher_eval --split fresh --output "$qa/eval"
& $py -m tools.coach_turns --mode offline --output "$qa/chat"
& $py -m tools.coach_turns --mode error --output "$qa/chat"
& $py -m tools.coach_turns --mode local --output "$qa/chat"
& $py -m tools.listening_pack --output "$qa/listen" --index "$qa/listen-index"
```

**Người nghe · NOT_RUN.** Gói đã tạo ở `.local-grading/road33/listen`, 4 đoạn tự viết cho mỗi nhóm R&B, Trap, Pop. Mỗi cặp A/B chỉ đổi cực tính kênh phải tại 4–4,5 giây. Gợi ý 1 và 2 đảo thứ tự hai mức diễn giải, không so sánh hai model. Giữ riêng organizer-only.json. Mỗi người nghe một mình, nghe ở mức dễ chịu, so gốc với mono rồi đánh dấu từng tiêu chí trong phiếu riêng. Có thể ghi đạt, không đạt, chưa rõ và mô tả lỗi. Giữ nguyên hai phiếu khi có bất đồng. Ba buổi tự động Edge không thay thế hai người nghe.


## Đánh giá nội bộ 3.5

Bộ knowledge35.tsv có 100 ID độc nhất, ba câu mới theo mỗi ID, 150 dev và 150 held tách theo ID. Đối chiếu không trùng câu sau chuẩn hóa với development, locked và fresh của 3.3. Cùng dự án soạn dữ liệu và câu hỏi nên không thể thay cho thẩm định bên ngoài. Câu hỏi có thể có nguồn khác phù hợp nhưng quy tắc chấm dùng một ID định trước.

| Tập | Hit@1 | Hit@3 | MRR@5 | Nguồn đầu được dẫn |
| --- | ---: | ---: | ---: | ---: |
| dev trước mở rộng thuật ngữ | 104/150 | 113/150 | .7228 | 101/150 |
| dev sau sửa | 146/150 | 149/150 | .9833 | 146/150 |
| held sau khi khóa | 106/150 | 118/150 | .7444 | 105/150 |

FAIL ở cả ba chỉ tiêu trên held. Không đổi nhãn, không dùng tập này để chỉnh trong lát này. So sánh 3.3 fresh từ 42/60 lên 58/60 chỉ là kiểm thử phát triển. Kết quả 50/50 trong c50 kiểm tra hai lượt, nguồn đầu, không tự phát sinh số đo và cách xử lý thiếu đầu vào. Thiếu thang điểm sư phạm độc lập. Bộ scope35 ban đầu 28/30 ngoài phạm vi và 27/30 thiếu dữ liệu. Sau sửa đạt 30/30 từng nhóm, được coi là hồi quy. Chưa chứng minh mọi trường hợp từ chối đúng về nội dung.

Dùng thư mục output mới cho mỗi lần chạy, các lệnh không ghi đè báo cáo đã tồn tại.

```powershell
$env:DAW_KB="$PWD/.local-grading/road35/recheck/index"
.venv/Scripts/python -m tools.knowledge35 --split held --output .local-grading/road35/recheck/held.json
.venv/Scripts/python -m tools.conversations35 --output .local-grading/road35/recheck/dialogues.json
.venv/Scripts/python -m tools.eval_scope35 --output .local-grading/road35/recheck/scope.json
.venv/Scripts/python -m pytest -q tests/test_submission35.py
```


## Thử từ vựng song ngữ

refine35 dùng cùng nhãn đã khóa. 150/150 dev, 119/150 Hit@1, 131/150 Hit@3 và .8311 MRR trên held, 118 phản hồi dẫn đúng nguồn đầu, 28 nguồn khác, 4 không dẫn. FAIL. Tập fresh đã dùng để phát triển lên 60/60. Đừng sử dụng kết quả trên dev hoặc fresh để xác nhận nghiệm thu. Không điều chỉnh trọng số dựa vào nhãn held.

Chạy tools.check_retrieval35 với đường dẫn tới báo cáo held và --output mới để kiểm tra các mã trích dẫn và ngưỡng. Exit code 1 là FAIL. Không dùng lại báo cáo sau khi phiên bản dữ liệu đã thay đổi.

## Sau b1795ea

sectionEval dùng nguyên bộ đóng băng. Dev 150/150. Held vẫn 119/150, 131/150, MRR .8311. sectionPy 1184 ca qua, hai cảnh báo. sectionPC 8 ca qua, ảnh và kiểm tra sáu kích thước ở sectionPreview. Đã bổ sung các thuật ngữ theo bảng mục lục còn thiếu, không chỉnh theo nhãn held. Xem tests/test_recall_sections35.py.

## P9 · Đánh giá nguồn sau đợt 170 bài

verifiedEval, mã chỉ mục 24fce1c69c5e260f8e9eac840681621590c57c907860f21254a72b14991e8cb8. Đã đối chiếu cả 240 trường ok trong JSON, kiểm tra chỉ mục trùng nhau và mã thoát của từng lệnh. Validation, test, holdout, blind mỗi bộ 60/60. Bản trước sectionEval và suppEval chỉ qua 239/240 dù lệnh trả 0. verifiedQA legacy 24/24, ngoài phạm vi 4/4. Fresh 60/60 thuộc nhóm phát triển.

| Chỉ số tập held | Kết quả | Yêu cầu |
|---|---:|---:|
| Hit@1 | 119/150 (79,33%) | ≥85% |
| Hit@3 | 131/150 (87,33%) | ≥92% |
| MRR@5 | 0,8311 | ≥0,90 |
| Đúng nguồn đầu trong câu trả lời | 118/150 | Kiểm tra tách biệt |

FAIL. 28 câu trả nguồn khác, 4 câu thiếu nguồn. Cả 146 mã dẫn đều có trong kho. Chưa thẩm định từng phát biểu theo nội dung gốc. 50/50 kiểm tra chuyển lượt và 60/60 kiểm tra phạm vi là kết quả theo chương trình, không đại diện cho hiệu quả học. Không bật dense mặc định.

## P3/P9 · Sau bổ sung tên plugin và phân biệt phần mềm

Kết quả cuối ở workflowEval. Giữ nguyên tập đã khóa. Bộ FL Studio chuyên đề 20 câu không thay thế bộ tổng quát. 150 câu dev đạt hết, 150 câu held vẫn FAIL 119/150 Hit@1, 131/150 Hit@3 và .8311 MRR@5. Số câu trả đúng nguồn đầu là 118, sai nguồn 24, không dẫn 8. So với verifiedEval có ít hơn 4 câu dẫn sai và nhiều hơn 4 câu thiếu nguồn. Không suy ra rằng các lượt không dẫn đều hợp lý. 142 mã đã đối chiếu đều tồn tại. Cần đánh giá độc lập xem mỗi lập luận có đúng với nguồn.

Đã đối chiếu từng bản ghi của bốn tệp JSON offline, cùng chỉ mục với held, 240/240. workflowQA qua 24+4, 172 mục hợp lệ. C50 qua tiêu chí tự động 50/50 và 60/60 ca phạm vi. Bộ fresh đạt 60/60 nhưng đã dùng trong phát triển.

## P2/P3/P9 · preciseEval

Trên chỉ mục f82a3b666f8f637d495b7cdf74a289ba90df9bfa295fbc857a0bcb824e69931b, dev 150/150, held FAIL 119/150 Hit@1, 131/150 Hit@3, MRR@5 0,8311. 118 câu đúng nguồn đầu, 24 câu dẫn nguồn khác và 8 câu không có nguồn. Cả 142 mã tồn tại. Chưa đánh giá độ đúng từng phát biểu. Không chỉnh nhãn. 50/50 hội thoại theo chương trình, 30/30 ngoài phạm vi, 30/30 thiếu dữ liệu. Đã kiểm tra đủ 240 trường ok và phiên bản chỉ mục của bốn bộ ngoại tuyến, 240/240. Fresh 60/60 thuộc nhóm phát triển. Độc lập với review chuyên gia.

## Gói nghe 3.5 · Chưa có đánh giá của người nghe

Gói mới độc lập với bộ 3.3 chỉ thay cực tính. Xem `.local-grading/road35/pilot35/DAW-Learning-PC-listening.zip`. Dữ liệu kiểm thử là 12 đoạn nhạc tổng hợp xác định trước, mỗi đoạn 8 giây, chia đều giữa R&B, Trap và Pop. Hai tệp A/B mỗi đoạn. Có bốn dạng thay đổi cho từng thể loại.

- Đảo cực một kênh từ 4 đến 4,5 giây. Đối chiếu RMS sau khi gộp kênh.
- Giảm biên độ một nửa. So thay đổi RMS dự kiến gần −6,02 dB.
- Giới hạn đỉnh rồi khôi phục RMS. So đỉnh mẫu bằng PCM, không khẳng định dạng méo chỉ từ đỉnh.
- Giảm trầm bằng lọc hai chiều kết hợp tín hiệu gốc và cân lại RMS. FFT trực tiếp và Welch dùng cửa sổ khác nhau nên chỉ đối chiếu hướng thay đổi trong 20–250 Hz.

Đảo vị trí bản thay đổi giữa các thể loại và cân bằng 2A/2B trong từng thể loại. Mỗi thư mục có hai gợi ý Coach ngoại tuyến cho hai mức diễn giải. Giữ riêng organizer-only.json tại máy. Tệp ZIP chứa 24 WAV, 24 gợi ý, một hướng dẫn, hai phiếu trống. Chưa có kết quả của giáo viên hay người học. Không dùng kết quả tự đo để chứng nhận nhạc cảm hay mức dễ hiểu.

Để tạo lại, chọn thư mục chưa tồn tại và chạy `.venv/Scripts/python -m tools.listening35 --output .local-grading/road35/another-pilot/pack --index .local-grading/road35/another-pilot/index`.

## P3 · Sau c17788c

Bốn tệp tests/teaching_*35.tsv gồm 212 câu phát triển tự viết. Trước sửa tương ứng 28/62, 18/47, 23/47 và 31/56 theo từng mốc triển khai. Sau sửa 212/212 đúng nguồn đầu. Các câu này đã được dùng để phát triển, không dùng làm bằng chứng nghiệm thu. facetsRed, conceptsPy (nhầm dùng với dừng), notationRed ghi lại lỗi ban đầu. conceptFinish 44/44 kiểm thử tập trung. Hai ký hiệu nhịp không kèm yêu cầu đo thời gian không còn bị nhận nhầm thành mốc nghe.

Bộ 300 câu giữ nguyên. Không dùng câu hoặc nhãn held để điều chỉnh. Cùng 150 câu held được đo lại nhiều lần nên cần thêm đánh giá mù bên ngoài.

| Giai đoạn | Đúng đầu | Trong ba kết quả | MRR@5 |
| --- | ---: | ---: | ---: |
| preciseEval | 119 | 131 | 0,8311 |
| conceptsEval | 125 | 136 | 0,8678 |
| relationsEval | 125 | 137 | 0,8711 |
| notationEval, studioLexEval | 126 | 138 | 0,8778 |

studioLexEval dev 150/150, held 84% và 92%. Hit@3 đạt. Hit@1 còn thiếu ít nhất 2 câu và MRR còn thiếu 0,0222. FAIL. Câu trả lời dẫn đúng nguồn đầu 125, dẫn nguồn khác 20 và thiếu 5. Cả 145 mã có trong kho. 50/50 hội thoại, 60/60 phạm vi tự động. Không chạy LLM trong bước này.

### P3 · ngữ cảnh nói tiếng Việt sau a80dc98

Phát triển với câu riêng và bộ FL dev. coach/intent.py, knowledge.py, task_concepts.py và music_terms.py tách hạt, hát, lúc, lực, hi-hat và tiếng lặp bám tempo. spokenRed 5 lỗi, spokenOK 26 qua. accentRed bắt thêm lỗi mất cụm không cùng lúc, accentGreen 27 qua với tests/test_spoken_terms35.py và test_product_terms35.py. Trước sửa cụm cuối, spokenPy 1277 qua, 2 cảnh báo. spokenQA validate, audit và legacy trả 0. spokenEval dev 150/150, held 126/150 và 138/150, MRR@5 0,8778, FAIL. 125 trích dẫn đầu đúng mục tiêu, 20 khác và 5 thiếu. 50 hội thoại, 60 tình huống phạm vi và 240 câu offline qua. Không suy ra chất lượng giảng dạy từ kiểm tra ID. instrumentsPC 75/75 ở mốc a80dc98.

### Hội thoại thật trên PC với Ollama

tools/conversations35.py dùng chung hàm đọc 50 hội thoại đã khóa checksum. Chạy python -m tools.teacher_dialogues35 --output .local-grading/road35/dialogueReal/review với đường dẫn mới, DAW_KB riêng và Ollama có sẵn. Không tự tải model. Lưu phản hồi cho mỗi cặp câu, bỏ nội dung WAV. tests/test_live_dialogue_audit35.py kiểm tra trường hợp mất nguồn, đổi phiên bản, dữ liệu thiếu và không tính lượt ngoại tuyến cho mô hình.

Tại 910c190, chỉ mục d23b604373da, Qwen2.5:0.5b CPU. dialogueReal qua 50/50 về nguồn và yêu cầu bổ sung. 90 câu trả lời có nguồn liên kết hợp lệ. 60 lượt lập bài, 21 câu gợi mở, 9 lượt chuyển sang tra cứu ngoại tuyến, 10 yêu cầu bổ sung. 81 lượt có đóng góp mô hình được chấp nhận, p95 từ đầu đến cuối 1,965 giây ở những lượt này. Không gán 100 lượt cho AI. Không chứng minh nội dung được tài liệu hỗ trợ hoàn toàn. Đánh giá âm nhạc và dễ hiểu vẫn NOT_RUN. offlineDialog 50/50. dialogueTests 17/17 gồm phân loại nguồn và bộ kiểm tra mới.

### Kiểm tra sau mở rộng thẻ thực hành

guidedDialog thuộc chỉ mục 98ee259ae5f1. Giữ nguyên 50 hội thoại như lần trước. 50/50 luồng có đúng ID và yêu cầu làm rõ, 90 câu có liên kết hợp lệ. 76 lượt dùng kế hoạch, 12 lượt AI gợi mở, 2 lượt ngoại tuyến và 10 lượt thiếu dữ liệu. Tách kết quả đo được khỏi đánh giá của người thật. Bộ này dùng để hồi quy qua nhiều lần chạy, không thay thế kiểm định mới.

Dùng python -m tools.review_dialogues35 .local-grading/road35/guidedDialog/review .local-grading/road35/guidedReview/index.html tại thư mục gốc, chọn thư mục đầu ra mới khi chạy lại. Trang một tệp từ tools/review_dialogues35.html hiển thị hai lượt, 10 tiêu chí, cột dẫn chứng, nguồn có thể mở. Ẩn trạng thái dịch vụ, tên mô hình và kết quả kiểm thử. Không gửi phản hồi hoặc tự lưu bất kỳ nội dung nào. Phiếu JSON chỉ nạp cho đúng bộ câu trả lời. Đánh giá độc lập từng người, giữ các trường chưa rõ và bất đồng. Không tự tổng hợp điểm. Chưa nhận phản hồi của người học hay giáo viên.

### Phiếu cục bộ cho chỉ mục 363a391b6cf6

Chạy lại renderDialog sau chỉnh hướng dẫn WAV. 50/50 hội thoại đạt tiêu chí tự động, 90 câu có liên kết nguồn hợp lệ, 76 lượt lập bài, 12 gợi mở, 2 ngoại tuyến, 10 yêu cầu làm rõ. Qwen2.5:0.5b CPU. p95 trên 88 lượt có mô hình là 2,12 giây. Không có điểm giáo viên hoặc người học.

Phiếu thật chưa điền ở .local-grading/road35/renderReview/index.html. Dữ liệu gốc ở .local-grading/road35/renderDialog/review. Mỗi lần chỉ đọc một phiếu đã điền, ví dụ `python -m tools.review_dialogues35 .local-grading/road35/renderDialog/review summary.json --sheet ratings.json` tại thư mục gốc với tên đầu ra mới và tệp đánh giá thật. Đầu ra tách từng tiêu chí thành đạt, cần sửa, chưa rõ, không áp dụng và bỏ trống. Chỉ liệt kê số thứ tự cần xem lại, không ghi nhận xét riêng vào báo cáo. Không tính điểm tổng hợp, không thay thế chuyên gia hoặc tự động xác nhận đủ điều kiện phát hành.

### Truy vấn tự nhiên sau 7ce392e

166 câu phát triển mới theo hai nhóm. Lượt đầu sai 37/106 và 12/60 theo từng thời điểm. Sau sửa, cả hai nhóm qua kiểm tra tìm bài và nguồn trong câu trả lời. workEval, chỉ mục d38a37c63566, dev 150/150. Held 128/150 Hit@1, 139/150 Hit@3, MRR@5 0,8878. Nguồn đầu khớp 127, 18 nguồn khác và 5 lượt thiếu. FAIL MRR, chưa thẩm định diễn giải và giảng dạy. Hội thoại 50/50, ngoài phạm vi 30, hỏi rõ 30, fresh 59/60 và 240/240 kiểm tra cũ.

prEval · da35241d5795 sau 13 bài Piano roll. Dev 150/150. Held 128/150 và 139/150, MRR 0,8878 FAIL, nguồn đầu đúng 127. 50/50 hội thoại, 60/60 phân loại, fresh 59/60 và 240/240 kiểm tra cũ. Chưa đánh giá độc lập.

notesVerified · 56f1a2da3742. 55 câu phát triển dành cho người mới, ban đầu 41 sai, sau sửa 55 đúng ở truy xuất và ID nguồn API. notesDev phát hiện nhận nhầm ba nốt cuối của vòng Am G F G thành nốt thêu. Ưu tiên nhận vòng đầy đủ trước. notesCheck 57 qua. Dev 150/150 và 240/240 kiểm tra cũ, hội thoại 50/50, fresh 59/60. Held giảm một câu còn 127/150, 138/150, 0,8811. Nguồn đầu 126, 145 ID hợp lệ. Hit@1 và MRR đều FAIL. Không dùng nội dung held để chẩn đoán.

basicsEval · dev 150/150. Held 127/150 và 138/150, MRR 0,8811 FAIL. Nguồn đầu 126, 20 nguồn khác, 4 thiếu, 146 ID có trong kho. Hội thoại 50/50. Không tính 12 câu phát triển mới vào bộ nghiệm thu.

midiEval · 1a29be19df25, 127/150 Hit@1, 138/150 Hit@3 và 0,8811 MRR. 146 ID hợp lệ, 126 kết quả đầu đúng, 4 câu thiếu nguồn. 50/50 hội thoại và 240/240 kiểm tra cũ. Chưa có người đánh giá.

naturalEval · Dev 150, held 127/150 và 138/150, MRR 0,8811, 146 nguồn tồn tại. 50/50 hội thoại, fresh 58/60. Các biến thể thêm lời dẫn hoặc bỏ dấu chỉ cho biết tính ổn định của tập phát triển, không nâng điểm held.

perfEval · dev 150/150. Held Hit@1 127/150 FAIL, Hit@3 138/150 PASS và MRR@5 0,8811 FAIL. Nguồn đầu đúng 126, 20 nguồn khác, 4 thiếu. Đã kiểm tra 146 định danh, chưa chứng minh nội dung được nguồn hỗ trợ. Hội thoại 50/50. Phân loại ngoài phạm vi và hỏi rõ 30/30 mỗi nhóm, fresh 58/60. Chưa thẩm định người thật.

audVerified · Dev 150/150. Held Hit@1 127/150 FAIL, Hit@3 138/150 PASS, MRR@5 0,8811 FAIL. Nguồn chính đúng 126, nguồn khác 20, thiếu 4. Không có ID lạ trong 146 câu có nguồn. Chưa kiểm định từng luận điểm theo nguồn. Hội thoại 50/50, hỏi rõ 30/30, ngoài phạm vi 30/30. Fresh 58/60 và 60/60. Điểm held chưa thay đổi sau khi thêm Audacity.

Sau 6951b34 · platformEval. Bộ dev 150/150. Bộ held 127/150 Hit@1 (84,67%), 138/150 Hit@3 (92%), MRR@5 0,8811. Đúng nguồn ở đầu câu trả lời 126, nguồn khác 20 và thiếu 4. Kết quả không đổi sau lọc phần mềm. Phân loại ngoài phạm vi 30/30, hỏi lại 30/30, hội thoại 50/50 qua kiểm tra tự động. Fresh 58/60 Hit@1, 60/60 Hit@3 và MRR@5 0,9833. Các tệp validation, test, holdout và blind đều trả mã 0. Không mở câu hỏi hoặc nhãn của held để điều chỉnh.

rhythmEval · Chỉ mục 4d0b5521f4cd. Bộ phát triển 150/150. Bộ held 127/150 Hit@1 (84,67%), 138/150 Hit@3 (92%), MRR@5 0,8811. 126 câu trả nguồn chính đúng, 20 câu trả nguồn khác, 4 câu thiếu. Không thấy ID lạ trong 146 câu có nguồn. Chưa được đánh giá mức độ hỗ trợ từng luận điểm. P3 vẫn FAIL. 50/50 hội thoại qua kiểm tra tự động, 30/30 ngoài phạm vi và 30/30 yêu cầu bổ sung dữ liệu. Fresh 58/60 Hit@1 và 60/60 Hit@3. Sau sửa, bốn bộ cũ validation, test, holdout và blind đạt 60/60 mỗi bộ. Các câu kiểm thử mở và 20 câu về thể loại nằm riêng.

fabVerify · 8bc23a033a96. Dev 150/150. Held 127/150 Hit@1 (84,67%), 138/150 Hit@3 (92%), MRR@5 0,8811. Nguồn đầu đúng 126, 20 nguồn khác, 4 thiếu. Kiểm tra tự động khớp ID của 146 câu có nguồn. Chưa xác minh từng luận điểm và chưa chấm giảng dạy. Hội thoại 50/50, ngoài phạm vi 30 và hỏi rõ 30, fresh 58/60 và 60/60. Bốn bộ cũ trả mã 0. P3 vẫn FAIL.

hearEval · 40 câu mở là hồi quy riêng. Bộ dev 150/150 và held 127/150, 138/150, 0,8811, 126 nguồn chính, 146 định danh hợp lệ. Hội thoại 50/50, ngoài phạm vi 30, hỏi rõ 30, fresh 58/60 và 60/60. Kết quả trước sửa cụm lời hát không dấu. Chưa đạt P3.

mixEval · dev 150/150, held 127/150 Hit@1, 138/150 Hit@3 và 0,8811 MRR@5. Nguồn đầu 126 đúng, 20 khác và 4 thiếu. 146 định danh có trong kho. Đánh giá hỗ trợ từng luận điểm và chất lượng giảng dạy chưa thực hiện. Fresh 58/60 và 60/60, MRR@5 0,9833. Hội thoại 50/50, ngoài phạm vi 30/30, hỏi rõ 30/30. Validation, test, holdout, blind đạt 60/60 mỗi tập. Sáu ví dụ âm thanh chỉ bổ sung phương tiện luyện tập cho bài đã có.

micEval · e91c71ec757d. Dev 150/150. Held Hit@1 127/150, Hit@3 138/150, MRR@5 0,8811. 126 nguồn đầu chính xác, 20 nguồn khác, 4 không có. 146 định danh hợp lệ. Chưa chứng minh nội dung giảng dạy chính xác. 50/50 hội thoại, fresh 58/60 và 60/60, MRR@5 0,9833. Bốn bộ cũ trả mã 0. Các câu thử mới không được cộng vào bộ nghiệm thu.

sessionEval · eaff177cd966. Dev 150/150. Held khớp đầu 127/150, trong ba 138/150, MRR 0,8811. Nguồn đầu câu trả lời đúng 126, khác 19, thiếu 5, 145 nguồn có ID hợp lệ. Không đạt Hit@1 và MRR. Hội thoại 50/50, 30 ngoài phạm vi và 30 hỏi rõ, fresh 58/60 và 60/60. Bốn bộ cũ trả mã 0. Chưa thẩm định từng luận điểm.

recordEval · 150/150 dev. Held 127/150 Hit@1, 138/150 Hit@3, MRR 0,8811. 126 nguồn đầu khớp, 19 nguồn khác, 5 thiếu, 145 định danh hợp lệ. Hội thoại 50/50, phân loại 60/60, fresh 58/60 và 60/60, MRR 0,9833. Bốn bộ cũ mã 0. Không xem câu hay nhãn của held.

shelfNav · Chỉ mục eaff177cd966. 309/309 bài qua kiểm tra chọn từ mục lục, đúng mục nguồn đầu và có bài thực hành. Khi dùng chính câu mẫu của bài làm câu hỏi tự do, 198/309 khớp đầu, 200/309 trong 5, 198/309 khớp nguồn đầu câu trả lời. Một số câu thiếu tên công cụ hoặc ngữ cảnh nên có thể có nhiều cách hiểu. Đây là phép thử nội bộ lặp lại nội dung công khai trong kho. Không cộng vào bộ độc lập, không dùng làm bằng chứng Coach hiểu được cách diễn đạt khác.

routeFinalEval · Dev 150/150. Bộ khóa riêng Hit@1 127/150 (84,67%), Hit@3 138/150 (92%) và MRR@5 0,8811. Hit@1 và MRR vẫn FAIL. Định danh đúng 145/145 trong các câu có nguồn, khớp nguồn chính 126/150, nguồn khác 19, thiếu 5. Không xem nội dung hay nhãn của bộ khóa. Ngoài phạm vi 30/30, hỏi lại 30/30, 50/50 hội thoại, fresh 58/60 và 60/60, MRR 0,9833. Validation, test, holdout và blind trả mã 0.

Phép đo riêng tools.study_navigation35 trên cùng chỉ mục eaff177cd966. Trước 198/309 câu mẫu trả đúng mục ở đầu, sau chuẩn hóa 304/309 và sau xử lý ngữ cảnh 309/309 khớp đầu cả truy xuất và câu trả lời. Chọn trực tiếp vẫn 309/309. Đây là tìm lại câu tự biên soạn trong chính giáo trình, có dùng nội dung câu hỏi trong phép khớp. Không suy rộng ra câu ngoài kho, đánh giá bằng tai hoặc năng lực giảng dạy.

proofNav · 309/309 bài mở qua mục lục có liên kết đúng ID cho cả giải thích và kiểm tra. Không đánh giá mức hỗ trợ về mặt ngữ nghĩa của tài liệu gốc. proofEval vẫn FAIL ở Hit@1 127/150 và MRR 0,8811, Hit@3 138/150. Bốn bộ cũ qua. Không mở câu hỏi hoặc câu trả lời của bộ khóa.

liveEval · Dev 150/150. Held Hit@1 127/150 FAIL, Hit@3 138/150 PASS, MRR@5 0,8811 FAIL. Chỉ mục 6d2b6b63b0fc. Nguồn đầu vẫn đúng 126. Có 20 nguồn khác so với 19 trước đợt Live, 4 thiếu so với 5. Số câu có nguồn khác tăng một, không ghi nhận là cải thiện. Không có định danh lạ trong 146 câu có nguồn. Không xem dữ liệu từng câu của held. Hội thoại 50/50, hỏi rõ và ngoài phạm vi mỗi nhóm 30/30, fresh 58/60 và 60/60, MRR 0,9833. Bốn bộ validation, test, holdout và blind trả mã 0. liveNav tra lại 321/321 câu của chính kho, 321/321 qua mục lục có liên kết đến giải thích và kiểm tra. Các phép thử mở không tính vào nghiệm thu.

relationEval · Chỉ mục 6d2b6b63b0fc. dev 150/150, held 127/150 và 138/150, MRR 0,8811, nguồn đầu đúng 126, khác 20, thiếu 4. FAIL không thay đổi. Hội thoại 50/50, phân loại 60/60, fresh 58/60 và 60/60. Bốn bộ cũ mã 0. 56 câu trong tests/teaching_relations35.tsv do dự án tự biên soạn, kiểm thử trước khi sửa đúng 37/56 và sau sửa 56/56. Không coi đó là nghiệm thu độc lập.

### a3f6668f9fa5 · 342 bài

Bản thử cộng điểm chung cho cụm từ ở chương có điều kiện làm giảm kết quả xuống 126/150, MRR 0,8778 (`omtEval`). Đã bỏ thay đổi này. Bộ phát triển mở thêm 42 câu, kiểm tra khi bỏ dấu và khi thêm lời dẫn. Kết quả `omtFinalEval` trên 150 câu dev đạt 150 đúng đầu. Trên 150 câu held đạt 127 đúng đầu (84,67%), 138 trong ba (92%), MRR@5 0,8811. 126 nguồn đầu đúng, 19 nguồn khác, 5 câu thiếu nguồn, 0 ID lạ. So với 105d9f4, giảm một nguồn khác và tăng một câu thiếu nguồn. P3 vẫn FAIL do Hit@1 và MRR. Không dùng nội dung, nhãn hay kết quả từng câu của held để sửa. Việc xem lại chỉ số tổng hợp nhiều lần không thay thế lần chấm mới độc lập.

Các lệnh kiểm tra hội thoại, phạm vi, fresh, validation, test, holdout và blind thoát mã 0. Chưa đánh giá độ hỗ trợ của từng nguồn cho từng phát biểu hoặc khả năng dạy bởi giáo viên.

### Bảy bài thu giọng · a7169c6844ae

`singRed` chưa có bài phù hợp. Sau khi thêm bài, 2 câu bị chuyển sai sang bài bè hát. Điều chỉnh phân biệt thao tác cắt nhỏ câu và cân bằng đường tai nghe với vấn đề giọng chìm trong bản phối. Bộ mở có 14 câu gốc, 14 bản bỏ dấu, 14 bản thêm ngữ cảnh người mới và 6 ca phân biệt. `singEval` giữ kết quả dev 150/150 và held 127/150, 138/150, MRR 0,8811. 126 nguồn đầu đúng, 19 khác, 5 thiếu, không ID lạ. Kiểm tra hội thoại, phạm vi, fresh, validation, test, holdout và blind thoát mã 0. Cổng chất lượng truy xuất vẫn FAIL, chưa chấm sư phạm độc lập.

### Luyện tai · 406229a10cca

20 câu phát triển ở dạng gốc, bỏ dấu và thêm lời dẫn đều xác định đúng bài và nguồn. Các phép thử `auralEval` đạt 150/150 dev. Tập held giữ 127/150 đúng đầu, 138/150 trong ba, MRR@5 0,8811. Nguồn đầu 126 đúng, 19 khác, 5 thiếu, không có ID lạ. Cổng P3 vẫn FAIL. Hội thoại, phạm vi, fresh, validation, test, holdout và blind thoát mã 0. Không kiểm tra dữ liệu từng câu của tập độc lập. Đánh giá sư phạm vẫn mở.

### Thử nghe hai âm và ngôn ngữ luyện tai · 96455af48f40

acousticEval đạt 150/150 trên tập phát triển. Bộ held giữ Hit@1 127/150 (84,67%), Hit@3 138/150 (92%) và MRR@5 0,8811. FAIL ở Hit@1 và MRR. 126 nguồn đầu đúng, 19 khác, 5 thiếu và 0 định danh lạ. Hội thoại 50/50, phân loại ngoài phạm vi và cần làm rõ 60/60. Fresh nội bộ 57/60 đúng đầu, 59/60 trong ba, MRR 0,9667. Validation, test, holdout và blind cũ đều trả mã 0. Chưa có chứng nhận độc lập về dạy học hoặc từng phát biểu.

acousticMini dùng MiniLM đa ngôn ngữ trên CPU, 59 bài đủ quyền. Trong 20 câu held của thử nghiệm nhỏ, FTS 18/20 đúng đầu, dense 8/20, hybrid 19/20, rerank 17/20, serving 19/20. Phạm vi này khác tập 150 câu. Không suy rộng ra toàn bộ kho hay thay đổi quyền sử dụng.

### MIDI Tools và tìm bài theo tên · c032b3c36e6b

studyFinishEval đạt 150/150 dev. Trên held, Hit@1 127/150 (84,67%), Hit@3 138/150 (92%), MRR@5 0,8811. 126 nguồn chính khớp, 19 khác, 5 thiếu và 0 định danh lạ. Hai điều kiện Hit@1 và MRR còn FAIL. Chưa kiểm định độc lập nội dung. Hội thoại 50/50, ngoài phạm vi và làm rõ 60/60. Fresh nội bộ 57/60, 59/60 và MRR 0,9667. Validation, test, holdout và blind cũ trả mã 0. studyFinishMini chạy CPU trên 59 bài đủ quyền. Trong 20 câu held riêng của MiniLM, FTS 18 đúng đầu, dense 8, hybrid 19, rerank 17 và serving 19.

Đo riêng khả năng điều hướng bằng chuỗi đã hiển thị, không cộng vào các chỉ số trên. Trước khi sửa, việc dán nguyên mục tiêu vào kb.search chỉ trả bài tương ứng ở vị trí đầu cho 147/371 chuỗi. studyVerifiedRoute gửi qua HTTP trên 8808. Trong 371 mục tiêu, 337 nhận đúng bài trực tiếp, 32 cần chọn câu hỏi chứa sản phẩm rồi đều nhận đúng nguồn. Hai mục tiêu về tách bản thu theo dự án và 19-tone chưa đủ để chọn bài tự động. Tất cả 25 tiêu đề chương có đánh số ở đầu đều đến đúng bài. Cả 371 câu hỏi gốc có thể dùng qua trình tìm bài. Các phép này là kiểm tra điều hướng nội bộ, không đánh giá năng lực trả lời câu mới.

### 2026-12-22 · 011f0dc8093f

harFinalEval giữ nguyên bộ 300 câu, dev 150/150. Held 126/150 đầu, 138/150 trong ba, MRR@5 0,8778. Nguồn trả lời đầu 125 đúng, 20 khác, 5 thiếu. So với c032b3c36e6b giảm một câu đúng đầu, không đổi số câu trong ba. P3 FAIL. Chưa xác định nguyên nhân cụ thể từ số tổng hợp. Không truy cập từng câu, nhãn hoặc lời đáp held để tinh chỉnh.

Các lượt hội thoại, phạm vi, fresh, validation, test, holdout và blind có mã thoát 0. harFinalNav mở trực tiếp, dán nguyên câu hỏi, lấy nguồn, liên kết giải thích và kiểm tra đúng 401/401. harFinalHttp gọi API với 401 thẻ, không lỗi. Trung vị 42,6 ms, p95 98,9 ms khi các bộ khác đang chạy. Kiểm tra điều hướng sử dụng chính mục lục công khai, không tính vào đánh giá câu lạ.

### 2026-12-22 · amEval trên 501a2a8e28e6

Dev 150/150. Held 126/150 Hit@1, 138/150 Hit@3, 0,8778 MRR@5. Nguồn đầu 125 đúng, 20 khác, năm thiếu. P3 FAIL. Fresh 57/60 đúng đầu, 59/60 trong ba, MRR@5 0,9667. Hội thoại, phạm vi, fresh và bốn tập validation, test, holdout, blind đều trả mã 0. amNav 409/409 chọn bài, dán câu hỏi, kiểm tra giải thích và bước xác minh. Sau khi sửa lặp câu, amFinalHttp kiểm tra toàn bộ 409 thẻ qua HTTP, 0 lỗi, trung vị 20,4 ms và p95 42,5 ms. Không dùng kết quả điều hướng để thay thế câu hỏi độc lập.

### 2026-12-22 · Phiếu thẩm định trên 501a2a8e28e6

amDialogues chạy qwen2.5:0.5b thật qua Ollama. 50/50 hội thoại đạt kiểm tra tự động. Trong 100 lượt có 79 kế hoạch và chín câu hỏi phản hồi từ mô hình, hai lượt hướng dẫn ngoại tuyến và mười lượt làm rõ. 90 câu trả lời liên kết nguồn. P95 của 88 lượt dùng mô hình là 3,587 giây. Chưa có điểm thẩm định cách dạy hoặc độ khớp nội dung với nguồn.

Phiếu mới ở `.local-grading/road35/amDialogues/page/index.html`. Thư mục kết quả đi kèm là `.local-grading/road35/amDialogues/review`. Không gửi phiếu đi. amReviewAudit mở bằng Edge ở 1366×768, duyệt đủ 50 mục, mỗi mục có mười tiêu chí và vùng ghi chú chưa điền. Không có tràn ngang, lỗi JavaScript hay truy cập mạng. Kiểm tra giao diện không đọc nội dung từng câu để tinh chỉnh.

## 2026-12-22 · Chỉ mục 39988793cbdd

Ba cổng truy xuất độc lập của finalEval500 đều FAIL. Hit@1 125/150 cần ít nhất 128, Hit@3 137/150 cần ít nhất 138, MRR@5 0,8711 cần 0,90. Trong 150 câu có 124 nguồn đầu đúng, 20 nguồn khác và sáu lượt thiếu nguồn. Không có định danh lạ. Phân biệt kiểm tra 508 thẻ điều hướng với truy vấn tự do. 64 biến thể tiếng Việt trong genreReopen500 dựa trên câu hỏi mở do người triển khai soạn, không dùng để nghiệm thu độc lập. Kiểm tra nguồn theo từng khẳng định và thẩm định sư phạm chưa hoàn thành.

## 2026-12-22 · Đo lại 0b51680c8f30
convoEval dev đúng 150/150. Held FAIL với Hit@1 125/150, Hit@3 137/150 và MRR@5 0,8711. 124 nguồn đầu khớp, 20 khác, sáu thiếu. Không có mã ngoài danh mục. Đúng mã chưa xác nhận nội dung. Hội thoại 50/50, ngoài phạm vi 30/30, yêu cầu làm rõ 30/30. Fresh nội bộ 57/60, 59/60, MRR 0,9667. Bốn tập cũ trả mã 0.
wordMini chạy CPU MiniLM trên phạm vi có quyền. Trong 20 câu FL Studio held riêng, đúng đầu FTS 18, dense 8, hybrid 19, rerank 17, cấu hình phục vụ có kiểm tra nguồn 19. Không dùng mẫu nhỏ này để kết luận trên 150 câu.

## Kiểm tra cả đường tìm kiếm khi bật MiniLM

Chạy python -m tools.serving_probe35 --model <thư_mục_MiniLM> --split dev --output <tệp_mới> rồi lặp lại với held và tệp khác trong môi trường có ONNX Runtime và tokenizers. Đặt DAW_KB riêng. Sử dụng model đã có trên máy. Đầu ra chỉ có số liệu tổng hợp. Công cụ dừng nếu gặp đường dự phòng, thay đổi thế hệ hoặc chương trả về nằm ngoài danh sách được phép của FTS5. Đánh giá xếp hạng riêng. Tiếp tục dùng tools.knowledge35 và tools.check_retrieval35 để chấm điều kiện chính thức và kiểm tra trích dẫn của câu trả lời.

sliceReleaseFL dùng 2c4191f4b4c6. MiniLM chỉ nhúng bài tập tự biên soạn đủ quyền từ 59 nguồn. Cả dev và held của bộ 300 câu có 0/150 câu mỗi tập nhắm đến nguồn trong nhóm này. Dense không thể tự tìm đúng nguồn đích ở tập lớn. Kết quả không đo chất lượng ngữ nghĩa của model trên nội dung chưa cho phép nhúng. Không thay đổi quyền.

| Tập held 150 câu | Đúng đầu | Trong ba | MRR@5 |
| --- | ---: | ---: | ---: |
| FTS5 | 125 | 137 | 0,8711 |
| Dense | 0 | 0 | 0 |
| Hybrid RRF | 125 | 135 | 0,8582 |
| Rerank chưa lọc | 18 | 18 | 0,1200 |
| MiniLM qua bộ lọc nguồn của Coach | 125 | 137 | 0,8711 |

Lần đo này chạy chung với các bộ kiểm thử khác. Với 150 câu held, đường có MiniLM có trung vị 70,38 ms, p95 116,71 ms, CPU 19,031 giây và đỉnh bộ nhớ cả tiến trình 607,78 MiB. Không dùng làm cam kết độ trễ. Trên bộ FL Studio riêng, 20/20 dev đúng đầu ở cả FTS và đường MiniLM có lọc. Held nhỏ đạt lần lượt 18/20 và 19/20. Không đổi mặc định.

probeCoverage35 từng mất một chương sau khi cắt danh sách kết hợp còn năm mục. slotFL35 thử giữ vị trí của mọi chương không có trong top vector, làm giảm kết quả mẫu FL. Phiên bản cuối giữ nguyên thứ tự những chương có trong cả FTS5 và kết quả xếp lại, rồi bổ sung các chương còn thiếu theo thứ tự gốc. Kiểm tra bằng tests/test_hybrid35.py. Không thay đổi bất cứ câu hỏi hay nhãn đóng băng nào.

## 2026-12-22 · Kho ee04976bcf94

beatEval đúng đầu 150/150 dev. Bộ held vẫn FAIL Hit@1 125/150, Hit@3 137/150 và MRR@5 0,8711. Có 124 nguồn đầu khớp, 20 khác và sáu thiếu. Không có mã lạ. Hội thoại 50/50, phạm vi 60/60. Fresh nội bộ đúng đầu 57/60, 59/60 trong ba, MRR 0,9667. Validation, test, holdout và blind cũ trả mã 0. Giữ nguyên ngưỡng, không sử dụng nội dung từng câu độc lập để tinh chỉnh.
beatMini đo lại đường thực có kiểm tra nguồn. 0/150 nguồn đích held lớn nằm trong 59 mã cho phép nhúng, không có chương nào bị loại khỏi danh sách được phép. Kết quả đường thực bằng FTS5. Bộ FL Studio held nhỏ đúng đầu 18/20 với FTS5, 19/20 với MiniLM sau lọc. Không đổi mặc định.

beatReview tạo phiếu mới ở .local-grading/road35/beatReview/page/index.html và dữ liệu trong thư mục review cạnh page. Không sửa phiếu cũ. beatReviewAudit mở 50 hội thoại bằng Edge ở 1366×768 và 1920×1080, kiểm hai lượt, mười trường chấm và vùng ghi chú chưa điền trên từng mục. Không phát hiện tràn ngang, lỗi trang hoặc truy cập bên ngoài. teaching_review và source_entailment vẫn NOT_RUN.

## 2026-12-22 · Độ bao phủ tập ứng viên
tools/serving_probe35 ghi thêm tổng số trường hợp nguồn đúng đứng đầu, nằm ở hạng 2–5, vắng dù có kết quả khác, hoặc không có kết quả. Không ghi câu, nhãn, mã nguồn hay trả lời từng lượt. Kiểm tra đường phục vụ không thay đổi độ bao phủ. transferDiagnosis held lần lượt 125, 12, 8, 5. Trong 150 câu, 137 có đích trong năm kết quả đầu. Dù sắp hạng hoàn hảo chỉ từ tập này, Hit@3 tối đa 137/150, dưới 138/150 bắt buộc. Chưa biết nguyên nhân cụ thể của từng câu. Không mở dữ liệu held để tinh chỉnh. transferEval xác nhận 0 mã lạ, 124 nguồn đầu khớp, 20 khác và 6 thiếu ở tầng câu trả lời. Đó là phép đo khác với 5 truy vấn rỗng ở tầng tìm kiếm.

## 2026-12-22 · Kiểm lại sau phân biệt động từ ghi âm
midiFinalGates trên ee04976bcf94. Dev đúng đầu 150/150. Held 126/150 Hit@1 (84%, yêu cầu 85%), 138/150 Hit@3 (92%, đạt), MRR@5 0,8778 (yêu cầu 0,90). Cổng chung FAIL. Nguồn đầu 125 khớp, 19 nguồn khác và sáu lượt không trả nguồn. Không có mã lạ. Mã tồn tại chưa cho biết nguồn có chứng minh từng nhận định hay không.
midiFinalMini qua tools.serving_probe35 đo 126 đúng đầu, 12 hạng sau trong năm, bảy vắng trong tập ứng viên có kết quả và năm không trả kết quả. Cần cải thiện cả khả năng tìm thấy bài và xếp hạng bằng dữ liệu phát triển. Không dùng held để chọn luật. Kiểm thử nội bộ đi từ mục tiêu, câu bài tập và lời giảng tách riêng.
50/50 hội thoại và 60/60 phạm vi qua kiểm tự động. Điều hướng 508/508 bài, 220/220 câu và mục tiêu FL, 440/440 đổi chủ đề. Chưa thẩm định độc lập.

midiLessonFinal kiểm lại 406 thẻ sau f21f53b. Có 405 mục tiêu đầu và 398 lời giải đầu, tám lời giải không trả nguồn. Một mục tiêu ngắn về thay bộ tiếng trống đứng thứ hai khi thêm lời dẫn và đề nghị thử trên một đoạn nhạc. Các phép đo này là hồi quy nội bộ, không gộp với bộ 300 câu.

## 2026-12-23 · 4cfef5c
cleanGates23, chỉ mục ee04976bcf94. Dev đúng đầu 150/150. Held đạt 127/150 Hit@1 (84,67%), 139/150 Hit@3 (92,67%) và 0,8844 MRR@5. So với f21f53b, mỗi Hit tăng một câu, MRR tăng 0,0066. Cổng FAIL vì cần ít nhất 128 đúng đầu và MRR 0,90. Có 126 nguồn chính khớp, 19 nguồn khác, năm lượt thiếu nguồn, không có mã lạ. Điều này chưa chứng minh từng nhận định có căn cứ.
cleanMini23 cho thấy 12 đích ở vị trí 2–5, bảy vắng trong danh sách có kết quả và bốn truy vấn trống. Đây là phân bố truy xuất trước khi dựng câu trả lời, khác số lượt thiếu nguồn. Dùng các bài tập phát triển độc lập để nghiên cứu cả việc tạo ứng viên và xếp hạng. Giữ nguyên bộ đóng băng.
Chạy lại 50/50 hội thoại, 30/30 cần làm rõ và 30/30 ngoài phạm vi đều qua kiểm tự động. Điều hướng 508/508, nhập câu hỏi và mục tiêu FL Studio 220/220 mỗi loại, đổi chủ đề 440/440. 90 câu mở bổ sung và 406 cặp lời dẫn là kiểm tra nội bộ, không phải bằng chứng nghiệm thu độc lập.

## 2026-12-23 · 6734eec, tái kiểm bằng 6585bc3
Đường dẫn trong .local-grading/road35. stableGate23 chạy knowledge35, conversations35, eval_scope35 và study_navigation35. replayVerify23 chạy lại check_retrieval35 trên hai báo cáo. Dev đúng 150/150, MRR@5 1,0. Held 128/150 đúng đầu, 140/150 trong ba, MRR@5 0,8911. Ngưỡng lần lượt 85%, 92%, 0,90. Hai ngưỡng đầu đạt. P3 FAIL.
Coach trả đúng nguồn chính ở 127 câu, nguồn khác ở 18 câu và không có nguồn ở 5 câu. Không gặp mã trích dẫn lạ. Thứ hạng, danh sách mã, tóm tắt và bước thực hành đều khớp khi chạy lại từ chỉ mục sạch. Chưa kiểm nội dung từng trích dẫn bằng người thẩm định.
Trên stableMini23, trong 22 câu thiếu đáp án ở hạng đầu có 12 đích từ hạng hai đến năm, 6 đích vắng dù có kết quả và 4 danh sách trống. Bật xếp lại có kiểm soát không cải thiện thứ hạng nào trên bộ này. Tách thử nghiệm độ phủ ứng viên khỏi chất lượng sắp xếp trên câu mở. Không điều chỉnh theo nhãn held.
Bốn bộ mới gồm 225 câu phát triển. allNew23 trên bản trước khi sửa câu rút gọn đạt 225/225 ở từng cách bỏ dấu, thêm lời dẫn, hỏi ví dụ sau bài khác và 193/193 trên phần phù hợp khi đặt FL Studio. Kiểm lại cả bốn bộ trong stableFull23. Xem QA-REPORT.md cho các lỗi hồi quy đã sửa.

## 2026-12-23 · So sánh công cụ đo đỉnh
Chạy .venv/Scripts/python -m tools.peak_reference35 --output .local-grading/road35/meterTail23/compare.json với đường dẫn đầu ra mới cho từng lần. FFmpeg 7.1 ebur128 peak=true đọc chính các mẫu stereo float32 do công cụ tạo. 32 phép thử ở 44,1, 48, 88,2 và 96 kHz. Không đọc âm thanh người học. Sai khác tuyệt đối tối đa 0,041 dB trên 12 sóng sin. FFmpeg chỉ in một chữ số thập phân. Cả hai không cho giá trị dB hữu hạn khi im lặng.
Xung tại biên khối 65.536 lệch tới 0,4673 dB ở 88,2 kHz. Xung 0,8 duy nhất ở mẫu cuối có đỉnh mẫu khoảng −1,94 dBFS. FFmpeg báo −86,9 đến −88,5 dBFS khi cắt ngay sau xung, còn sau khi thêm nửa giây im lặng báo −2,0 hoặc −1,9 dBFS. Chưa kết luận nguyên nhân của sai khác giữa hai thuật toán. Các phép so chỉ áp dụng cho những mẫu này, chưa xác minh tuân thủ chuẩn dBTP.

## 2026-12-23 · Đánh giá sau a258fbd
- chordGate23 kiểm trên chỉ mục b6d03e050216. Dev 150/150. Held có 128/150 đúng đầu và 140/150 đúng trong ba kết quả. MRR@5 0,8911 còn thiếu 0,0089. Mã thoát 1 đúng với điều kiện FAIL. tools.check_retrieval35 chạy lại khớp thứ hạng, danh sách nguồn, tóm tắt và hành động. 127 câu dùng đúng nguồn chính, 18 câu dùng nguồn khác, năm câu thiếu nguồn. Không có mã nguồn lạ. Chưa thẩm định từng phát biểu dựa trên nguồn.
- fastMini23 cho biết 12 nguồn đích ở hạng 2 đến 5, sáu không có trong nhóm kết quả dù có ứng viên khác, bốn lượt không có ứng viên. Chỉ 59 bài đủ điều kiện nhúng và không có nguồn đích nào trong bộ 150 thuộc nhóm này. Không đọc từng câu held để sửa mã. Xem MODEL-BENCHMARK.md.
- Các câu phát triển mới trong tests/teaching_hearform35.tsv và tests/teaching_studiorequests35.tsv đạt 51/51 và 57/57 từ 25/51 và 40/57 ban đầu. Đây là bộ mở dùng để sửa lỗi. Các biến thể không dấu và câu dẫn chỉ kiểm độ ổn định.
- chordReview23 kiểm tự động 50/50 hội thoại hai lượt. 90 lượt có mã nguồn hợp lệ. chordSheet23 kiểm thao tác trên hai kích thước màn hình. Đối chiếu hai bản trống có 500 cặp tiêu chí chưa quyết định, không tính tỷ lệ đồng thuận. Đánh giá độc lập còn NOT_RUN.

## 3.6 · FTS5 cùng chỉ mục b6d03e050216
| Cấu hình | Hit@1 | Hit@3 | MRR@5 | Nguồn chính | Khác | Thiếu |
|---|---|---|---|---|---|---|
| Mặc định trước | 128 | 140 | 0,8911 | 127 | 18 | 5 |
| gate36 sau | 128 | 140 | 0,8911 | 126 | 18 | 6 |
| FL trước, theo bàn giao | 126 | 139 | 0,8811 | 125 | 20 | 5 |
| gateFL36 sau | 126 | 139 | 0,8811 | 124 | 21 | 5 |

Mỗi hàng 150 câu held. Cả hai bản mới FAIL mã 1. Mặc định thiếu MRR, FL thiếu cả Hit@1 và MRR. Hai cấu hình đều giảm một câu dùng đúng nguồn chính mặc dù thứ hạng tìm kiếm tổng hợp không đổi. Không suy diễn nguyên nhân theo từng câu. Không có mã trích dẫn lạ hoặc lệch khi chạy lại. Dev 150/150, FL 149/150, không thay đổi so với auditDev351. Cần câu mở độc lập được xác nhận bởi người dùng FL để đánh giá các lựa chọn hành động, chưa có bộ như vậy. Không mở dữ liệu held hay dò lỗi qua nhiều lần chấm.

## 3.9
42 phép thử là 7 loại × 6 tình huống. 120 BPM và 500 PPQ cho 1 ms/tick, khoảng bè tính theo chênh nốt, cao độ bằng 440 × 2^(cent/1200), gain theo 20 log10 và số cửa sổ 250 ms. Dung sai 3 cent và 0,001 đơn vị còn lại. Không suy chất lượng sư phạm từ hợp đồng. Phiếu người học ba buổi và hai chuyên gia riêng trong .local-grading/road40/3.9/pilot.

### Định trước phép thử 4.0 trên PC hiện tại
Giữ A mặc định. So cùng chuỗi tác vụ phát triển, tách lượt đầu tiến trình và lượt sau. Ưu tiên giữ nguồn chính và đúng mục tiêu trên mọi lượt, không lỗi nghiêm trọng, p95 ấm dưới 8 s (3 lần p95 thực 3.9 làm tròn lên), RSS Python dưới 2 GiB, bỏ qua suy luận khi dưới 1 GiB khả dụng. Không đổi mặc định nếu chưa có cải thiện sư phạm và thời gian hoàn thành do người độc lập đánh giá. Không tính fallback là thành công.

## 4.0 beta · so cấu hình tại máy, ngày 23-12-2026

compare40 thất bại ở C do toàn bộ 16 câu phát triển có một ứng viên, MiniLM không chạy. multi40 giữ các câu đó và thêm bốn tác vụ có nhiều ứng viên về EQ, mono và Piano roll. Tất cả cấu hình chạy lại bằng cùng công cụ, cùng thứ tự và cùng snapshot b6d03e05. Dùng FL Studio. Bộ này không phải tập độc lập. Không có thay đổi mặc định.

|Cấu hình|Nguồn chấp nhận|Ollama xác minh|MiniLM thực|Fallback|Lượt đầu s|p50 / p95 ấm s|Đỉnh Python MiB|
|---|---|---|---|---|---|---|---|
|A FTS5|20/20|0|0|0|0,077|0,024 / 0,074|124,5|
|B thêm Qwen|20/20|19|0|1|2,109|1,765 / 2,892|123,7|
|C thêm MiniLM vào B|20/20|19|4|1|2,019|2,051 / 4,806|607,2|
|D|NOT_RUN|—|—|—|—|—|—|

Python Windows 10.0.26300, Intel Family 6 Model 151, 12 CPU logic, 32557 MiB. Qwen2.5:0.5b a8b0c5157701, MiniLM Xenova 2c4055b1. Chỉ có một model sinh văn bản. A không mở kết nối, B và C mỗi cấu hình 40 kết nối Python đến Ollama loopback. Phép kiểm không giám sát bên trong tiến trình dịch vụ. Đỉnh chỉ của Python, không gồm Ollama hoặc Edge. Lượt đầu của tiến trình không đảm bảo model đã rời RAM, C chỉ cần encoder ở câu đa nguồn. p50/p95 trên 19 lượt còn lại gồm phản hồi thay thế, trong lúc CI cục bộ khác cũng chạy. Không kết luận về tốc độ tương đối hoặc chất lượng sư phạm. Mỗi lượt có thời gian CPU, độ trễ và cờ thực thi trong A.json, B.json, C.json. Chưa đo hoàn thành bài với người thật.

### Cổng khóa 4.0 beta tại 437bd40

| Lượt | Hit@1 | Hit@3 | MRR@5 | Đúng nguồn chính | Nguồn khác | Không nguồn | Kết quả |
|---|---|---|---|---|---|---|---|
| lock40 | 128/150 | 140/150 | 0,8911 | 126 | 18 | 6 | FAIL MRR |
| lockFL40 | 126/150 | 139/150 | 0,8811 | 124 | 21 | 5 | FAIL Hit@1, MRR |

Khớp 3.6. Không lệch xếp hạng, tham chiếu hay đáp án khi phát lại. Hai lần kiểm toán trả 1. Chỉ đọc tổng hợp. Tập mở open40 giữ MRR 1,0000 và 0,9933, không thay cho kiểm độc lập. Khóa tối ưu khi chưa có tập câu mới do người thật đối chiếu nguồn. Chưa có bộ FL độc lập đã được người duyệt đóng băng.

### Dữ liệu và quyền

`tools.prepare40` tạo hai schema và báo cáo ở `.local-grading/road40/4.0/training-readiness`. Không có bản ghi đủ quyền, không xuất dữ liệu, không train. Có thể kiểm một thư mục riêng chứa candidates.json và grants.json bằng `.venv/Scripts/python -m tools.prepare40 . --audit THU_MUC`. Bộ kiểm phát hiện thiếu quyền và nguồn thu hồi, trùng lặp, thông tin riêng tư dạng thường gặp, liên kết chéo split theo bài, người viết, dự án, họ biến thể và nội dung. Cần người kiểm lại văn bản, quyền và nguồn gốc trước khi sử dụng. Công cụ không cấp phép hoặc phát hiện được mọi tên riêng.
