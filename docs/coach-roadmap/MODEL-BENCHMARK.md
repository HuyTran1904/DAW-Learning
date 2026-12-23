# Đánh giá mô hình tại máy

## Truy xuất

Dùng [MiniLM đa ngôn ngữ](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) với [ONNX lượng tử hóa](https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/tree/2c4055b12046f11709e9df2c122e59ffbdc2f900), Apache-2.0 theo thẻ mô hình gốc. CPU 2 luồng, 384 chiều, trung bình theo attention mask và cosine. 118.3 MB trọng số và 17.1 MB tokenizer trên đĩa. Chưa đo đỉnh RAM riêng của mô hình. Không có tải tự động. Hash hai tệp cố định trong coach/hybrid.py.

Trên 20 câu held của tools/eval_studio35.tsv liên quan 40 bài FL mới, kết quả ở 58409af như sau.

| Cách xếp | Hit@1 | Hit@3 | MRR@5 |
| --- | ---: | ---: | ---: |
| FTS | 14 | 14 | 0.7000 |
| Dense | 9 | 12 | 0.5208 |
| RRF | 15 | 17 | 0.8000 |
| RRF và xếp lại | 17 | 17 | 0.8500 |

Trung vị 57.75 ms/câu cho cả bốn phép đo sau khi có cache. Lượt đầu khi tạo cache trên dev mất 659.98 ms. Kết quả này chỉ áp dụng cho thử nghiệm trong bench/held.json. Trên API chỉ xếp lại các nguồn có hỗ trợ từ FTS, cần DAW_MINILM và DAW_RETRIEVAL=rerank. Mặc định dùng FTS. Không đạt ngưỡng Hit@3 và MRR.

Để lặp lại tại máy đã chuẩn bị, chọn thư mục output mới và đặt DAW_KB riêng.

```powershell
$env:PYTHONPATH="$PWD/.local-grading/road35/deps"
$env:DAW_KB="$PWD/.local-grading/road35/check-again/index"
.venv/Scripts/python -m tools.compare_studio --model .local-grading/road35/minilm --split held --output .local-grading/road35/check-again/held.json
```

Môi trường phụ dùng onnxruntime 1.22.1, tokenizers 0.21.4, flatbuffers 25.2.10. Không đưa trọng số vào git.

## Sinh bài luyện

Ollama qwen2.5:0.5b trên CPU, model a8b0c5157701. Endpoint embed trả 501. Chat xác minh được kế hoạch hai nguồn Delay và Reeverb trong 7.75 giây, Newtone 3.17 giây, Soft Clipper 3.30 giây. Xem ollama/ollama.log. Trình duyệt trên 8767 cũng trả bài hai nguồn. Đây là ba ca chạy chức năng. Chưa có bằng chứng mô hình đủ tốt làm gia sư tự do, chưa so sánh mô hình lớn hơn hoặc kiểm định chất lượng lời giảng.

## Đo sau 5eaf5cf

profileMini/held.json so sánh cùng 20 câu FL trên kho 170 bài có cấu trúc. Bản MiniLM lượng tử hóa có 59 bài được phép nhúng, dùng CPU. Máy đồng thời chạy hai worker Edge nên thời gian chỉ để tham khảo. Đỉnh working set toàn tiến trình trước tải là 47,38 MiB, sau thử 539,49 MiB, không phải riêng phần cấp phát cho trọng số. Nạp mô hình 1124 ms. Lượt so sánh tốn 2,81 giây CPU trong 2,13 giây thực, có nhiều luồng. Lượt gọi lại đúng hàm hybrid.search với bộ đệm nóng tốn 1,531 giây CPU, trung vị 38,07 ms, P95 42,07 ms.

| Cách tìm | Đúng đầu | Ba vị trí đầu | MRR@5 |
|---|---:|---:|---:|
| FTS5 | 14 | 14 | .7000 |
| Dense | 8 | 11 | .4792 |
| RRF | 15 | 17 | .8000 |
| RRF xếp lại | 17 | 17 | .8500 |
| Đường gọi thật khi bật rerank | 14 | 14 | .7000 |

Bước kiểm tra của ứng dụng giữ lại ứng viên có hỗ trợ từ FTS. Không lấy số xếp lại độc lập làm kết quả ứng dụng. Các ca kiểm tra công cụ ở tests/test_compare_studio35.py. Không đọc câu hay nhãn held để sửa từ điển.

## Thử tên rút gọn trong mục lục FL Studio

Trước khi giới hạn theo nền tảng, productMini trên cùng 20 câu chuyên đề held ghi FTS5 19/20, dense 8/20, RRF 19/20, xếp lại độc lập 17/20 và đường gọi thực tế 19/20. Với đường gọi thực tế, Hit@3 cũng là 19/20 và MRR@5 .95. productEval trên 150 câu tổng quát giảm từ 119 xuống 118 ở Hit@1, MRR .8278. Hai bộ đánh giá khác nhau. Chưa bật mô hình mặc định.

## Đo cuối trên đường gọi của ứng dụng

workflowMini dùng chỉ mục a0aeeee77fc5c9566af03983eaf41bc293ba7824fe4dd01563048a94552f717f. Lọc ứng viên chỉ dẫn thao tác theo phần mềm được nêu rõ. Không sửa bộ câu hỏi đóng băng. Trên 20 câu FL Studio held, FTS5 và đường gọi opt-in đều 19/20 cho Hit@1 và Hit@3, MRR@5 .95. Dense 8/20, RRF 19/20, xếp lại độc lập 17/20 ở vị trí đầu. Thời gian gọi sau khi có cache, trung vị 50,21 ms và P95 72,71 ms, CPU 1,953 giây cho 20 câu. Đỉnh working set 549,61 MiB tính cả tiến trình. Chạy cùng lúc với kiểm thử, không dùng để suy ra tốc độ máy khác. Không thấy lợi ích số câu đúng khi bật embedding trên bộ này. Không đổi mặc định.

## preciseMini · chỉ mục f82a3b666f8f

MiniLM đa ngôn ngữ chạy CPU trên máy với 59 bài tự biên soạn được phép. Bộ 20 câu FL Studio held cho Hit@1 lần lượt FTS 19, dense 8, RRF 19, xếp lại 17, đường gọi ứng dụng 19. Đường gọi ứng dụng Hit@3 19/20, MRR@5 0,95. Lượt đã có cache mất trung vị 56,62 ms, p95 78,83 ms. Nạp mô hình 1125,8 ms. Đỉnh bộ nhớ toàn tiến trình trước và sau chạy là 47,37 và 535,32 MiB. Đo khi có nhiều kiểm thử chạy đồng thời. Không dùng kết quả chuyên đề để thay thế tập tổng quát hoặc bật mặc định.

## instrumentsMini · d6f165db3a17

MiniLM thực chạy trên CPU với 59 bài được phép nhúng. Bộ 20 câu FL held đạt Hit@1 lần lượt FTS 18, dense 8, RRF 19, xếp lại 17, đường gọi ứng dụng 19. FTS giảm một so với preciseMini. Trên dev, truy xuất nhầm hạt với hi-hat và tác vụ đồng bộ echo với ví dụ Web Audio. Chưa sử dụng nhãn held để thay đổi thuật toán.

P3 · spokenMini, MiniLM multilingual ONNX CPU 2 luồng và 59 bài có quyền. Trên 20 câu FL dev, FTS và luồng phục vụ đều đúng đầu 20/20. Trên 20 câu FL held tách riêng, FTS 18, dense 8, hybrid 19, rerank 17, phục vụ 19 (MRR 0,95). Trung vị 45,91 ms, p95 51,46 ms khi nóng, peak 538,17 MiB. Chưa đủ bằng chứng để đổi mặc định.

Qwen2.5:0.5b trên CPU, teachLive có 12/12 phản hồi đúng định dạng từ Ollama qua API nội bộ Python ở bốn chủ đề. Lượt đầu mất 4,65 giây, các lượt tiếp theo 1,35–2,41 giây. lessonAligned xác nhận thêm bốn lượt trong Edge. Việc chọn nội dung có ràng buộc, không thể suy ra tính chính xác của giảng dạy chỉ từ tỷ lệ phản hồi.

soundMini trên d23b604373da vẫn 59 bài được nhúng và MiniLM CPU 2 luồng. FTS, dense, hybrid, rerank, phục vụ đạt lần lượt 18, 8, 19, 17, 19 nguồn đầu trên 20 câu FL held. Dev phục vụ 20/20. Khi chạy cùng các suite, held phục vụ trung vị 51,23 ms, p95 87,16 ms và đỉnh 536,02 MiB. Giữ cấu hình mặc định.

Sau 0b5f23d, guidedDialog dùng lại 50 hội thoại, Qwen2.5:0.5b CPU và phiên bản 98ee259ae5f1. 76 lượt lập bài thay vì 60 trong lần trước, 12 câu gợi mở, 2 dự phòng và 10 làm rõ. p95 trên 88 phản hồi có mô hình 2,67 giây khi chạy đồng thời nhiều chương trình kiểm thử. Không so tốc độ trực tiếp với máy rảnh. Trên guidedMini, 20 câu FL held có kết quả FTS 18, dense 8, hybrid 19, rerank 17 và phục vụ 19, p95 280,26 ms, peak 550,57 MiB, chạy song song với Qwen và hồi quy. Không đổi mặc định.

Bản cuối 363a391b6cf6 · renderDialog 50/50 luồng, 88/100 lượt có đầu ra cục bộ được chấp nhận. p95 2,12 giây. renderMini FL held trên 20 câu, 18 FTS, 8 dense, 19 hybrid, 17 rerank, 19 phục vụ. p95 khi đã nạp 51,01 ms và peak 549,96 MiB. Có tải đồng thời, không coi các lần đo là so sánh hiệu năng kiểm soát.

workMini · 59 bài có quyền, MiniLM ONNX CPU trên 20 câu FL dành riêng. FTS 18, dense 8, hybrid 19, rerank 17, serving 19. p95 42,47 ms và 551,51 MiB. Không thay mặc định.

perfMini · MiniLM ONNX CPU, 59 bản ghi có quyền. Trên 20 câu FL giữ riêng, FTS 18, dense 8, hybrid 19, rerank 17 và serving 19. Nạp 1061,39 ms, đỉnh 540,74 MiB, serving nóng p95 39,30 ms. Không thay thiết lập mặc định. teacherUI kiểm tra qwen2.5:0.5b trên Ollama cục bộ thật qua Edge, so sánh Harmless với Harmor, hỏi nguyên nhân, giải thích cơ bản rồi chuyển sang thế đảo. Bốn lượt có model_id và nguồn. Chưa đánh giá sư phạm.

audMini · Xenova/paraphrase-multilingual-MiniLM-L12-v2 trên CPU. Chỉ mục 3ec80a03bbd6, 59 bài cho phép nhúng. Trên 20 câu held chuyên biệt, FTS 18/20, dense 8/20, hybrid 19/20, rerank 17/20, serving 19/20. Đường serving có MRR@5 0,95, p50 35,90 ms, p95 52,83 ms sau khởi động, cả tiến trình đạt đỉnh 541,14 MiB khi có kiểm thử song song. Tập hẹp chưa đủ để bật hybrid mặc định. latestTeacher dùng qwen2.5:0.5b trong bốn lượt trình duyệt.

hostMini · Chỉ mục 2e1f09af73a3, MiniLM trên 59 bài có quyền nhúng. Sau lọc phần mềm, 20 câu held chuyên biệt vẫn có 18/20 FTS, 8/20 dense, 19/20 hybrid, 17/20 rerank và 19/20 serving. Đỉnh tiến trình 540,8 MiB. Đo trong khi chạy hồi quy, không dùng để so sánh độ trễ.

platformOllama · Dùng Edge bật Ollama ở cổng ứng dụng 8778. FL Studio, Noise Reduction và Compressor mỗi chủ đề hai lượt. Trong sáu lượt này Qwen 2.5 0.5B lập bài theo nội dung đã được giới hạn. Chuyển từ FL Studio sang Cubase khi thiếu nguồn trả model_id rỗng. Kiểm tra có gọi mô hình và chọn đúng nguồn, chưa kiểm chứng khả năng dạy tự do hoặc hiểu bài của người học.

rhythmMini · 4d0b5521f4cd, 59 bài có quyền nhúng. Chạy MiniLM đa ngôn ngữ trên CPU. Bộ held giới hạn 20 câu có FTS 18, dense 8, hybrid 19, rerank 17, serving 19 đúng đầu. Serving p50 41,17 ms, p95 48,08 ms, đỉnh tiến trình 534,02 MiB trong lúc chạy kiểm thử khác. Giữ FTS mặc định. rhythmOllama · 6/6 lượt Edge với qwen2.5:0.5b, gồm hỏi lại về nhịp và đổi sang chủ đề khác. Âm thanh do DSP tổng hợp. Chưa có thẩm định độc lập về diễn giải.

fabMini · 8bc23a033a96. MiniLM đa ngôn ngữ trên CPU. 59 bài được nhúng, 20 câu mỗi bộ. Hit@1 dev/held lần lượt FTS 19/18, dense 10/8, hybrid 19/19, rerank 19/17 và serving 20/19. P95 sau khởi động bộ held 51,63 ms, đỉnh 536,3 MiB trong lúc chạy hồi quy song song. Bộ nhỏ không chứng minh chất lượng toàn kho. Giữ cấu hình mặc định. fabOllama · Edge với qwen2.5:0.5b, 6/6 có model và đúng liên kết, chưa chấm mức độ dễ hiểu.

mixFinalEdge · PC Edge 1366×768 với qwen2.5:0.5b. 6/6 lượt đầu đúng mô hình và ID nguồn. Khi chọn Nghe ví dụ A/B, âm thanh do DSP cục bộ tạo, không gọi Ollama. Đã thử cả A và B, dừng và đổi bài, không có lỗi console, tràn ngang hoặc yêu cầu HTTP ra ngoài. Không đo khả năng học hay độ dễ nghe trên thiết bị thật.

micMini · e91c71ec757d, tập 20 câu held giới hạn. MiniLM trên CPU, Hit@1 lần lượt FTS 18, dense 8, hybrid 19, rerank 17 và serving 19. P95 sau khởi động 35,96 ms, đỉnh bộ nhớ tiến trình 551,48 MiB khi chạy song song. micEdge 6/6 đúng nguồn, dùng qwen2.5:0.5b, hiển thị bài thực hành, không kết luận về bản thu khi thiếu tệp.

sessionMini · eaff177cd966. MiniLM trên CPU, 59 bài cho phép nhúng. Trên 20 câu held hẹp, Hit@1 FTS 18, dense 8, hybrid 19, rerank 17, serving 19. Serving p95 nóng 42,2 ms, đỉnh tiến trình 541,08 MiB. Không thay mặc định.

recordOllama · qwen2.5:0.5b trên máy, trả đúng nguồn chính cho cả 6 câu về nhật ký nốt, ghi chuyển động, giá trị đầu, đếm trước, track nhạc cụ và track thu âm trên trình duyệt. Không kết luận về chất lượng sư phạm chỉ từ đối chiếu ID.

routeFinalMini · MiniLM đa ngôn ngữ trên CPU, 59 bài được phép. Lần chạy phraseMini thiếu onnxruntime trên đường dẫn Python, đã dùng môi trường .local-grading/road35/deps có sẵn, không cài lại. Trên 20 câu mỗi tập, khớp đầu dev/held FTS 19/18, dense 10/8, hybrid 19/19, rerank 19/17, serving 20/19. P95 nóng trên held 97,38 ms, tiến trình đạt đỉnh 540,7 MiB trong lúc kiểm thử đồng thời. Giữ mặc định FTS. routeEdge chạy thật qwen2.5:0.5b với 5 câu thao tác trên PC, trả đúng 5 mục dự kiến. Chưa chấm chất lượng bởi giáo viên.

liveMini · Chỉ mục 6d2b6b63b0fc, 59 bài được phép. MiniLM CPU trên 20 câu mỗi tập, kết quả khớp đầu dev/held lần lượt FTS 19/18, dense 10/8, hybrid 19/19, rerank 19/17, serving 20/19. P95 nóng held 93,21 ms và đỉnh tiến trình 541,55 MiB khi đang chạy hồi quy. qwen2.5:0.5b qua Edge trong liveChecked 6/6 đúng ID với hai phần giải thích và kiểm tra. Chưa thẩm định nội dung bởi giáo viên.

### a3f6668f9fa5 · omtFinalMini và omtFinalEdge

MiniLM trên CPU, 59 bài đủ quyền. Số câu đúng đầu trên 20 câu dev và 20 câu held lần lượt là FTS 19/18, dense 10/8, hybrid 19/19, rerank 19/17 và serving 20/19. P95 nóng held 230,76 ms, đỉnh tiến trình 540,55 MiB khi chạy đồng thời nhiều bộ kiểm thử. Không dùng số này để kết luận tốc độ trên máy nhàn. Giữ FTS mặc định. Trên Edge chạy thật Qwen 2.5 0.5B qua Ollama cho 7 câu mới, đúng ID 7/7 và khớp tham chiếu phần giải thích và kiểm tra. Chưa có giáo viên thẩm định độc lập.

`singMini` trên a7169c6844ae, 59 bài đủ quyền nhúng. Đúng đầu dev/held trên 20 câu mỗi tập với MiniLM CPU và các cấu hình FTS 19/18, dense 10/8, hybrid 19/19, rerank 19/17, serving 20/19. P95 nóng held 89,22 ms và đỉnh tiến trình 535,6 MiB khi chạy hồi quy. Chưa đổi mặc định. `singEdge` qua 7 lượt ngoại tuyến, 7 lượt qwen2.5:0.5b trên PC. Không có bằng chứng cho phép suy từ 7 lượt sang chất lượng dạy của toàn bộ mô hình.

`auralMini` với MiniLM CPU trên 59 bài đủ quyền, 20 câu mỗi tập. Đúng đầu dev/held theo FTS 19/18, dense 10/8, hybrid 19/19, rerank 19/17, serving 20/19. P95 nóng held 54,65 ms, đỉnh tiến trình 552,8 MiB khi chạy đồng thời các phép thử. Chưa đổi mặc định. `auralEdge` trên Edge qua 10 lượt ngoại tuyến và 10 lượt Ollama qwen2.5:0.5b với căn cứ giải thích và kiểm tra. Phát âm A/B bằng DSP trên máy.

### 011f0dc8093f · 2026-12-22

harmonyMini, MiniLM CPU trên 59 bài tập có quyền nhúng. Held 20 câu, FTS 18, dense 8, hybrid 19, rerank 17 và serving 19 đúng đầu. P95 nóng 49,14 ms, đỉnh tiến trình 540,91 MiB. Không ngoại suy kết quả này cho 401 bài. Không đổi mặc định.

harEdge qua Edge với 28 câu công khai, hai chế độ ngoại tuyến và qwen2.5:0.5b qua Ollama. 56/56 lượt khớp nguồn, liên kết phần giải thích và cách kiểm tra. Khi yêu cầu nghe, hệ thống tạo hai đoạn tổng hợp trên máy và phát B, không gửi tệp hoặc gọi mô hình cho bước phát. Thử nghiệm không cho phép suy ra độ chính xác sư phạm của câu trả lời tự do.

### 501a2a8e28e6 · 2026-12-22

amMini dùng MiniLM CPU cho 59 bài tập có quyền. Đúng đầu trên 20 câu cho từng tập dev và held lần lượt là FTS 19 và 18, dense 10 và 8, hybrid 19 và 19, rerank 19 và 17, serving 20 và 19. P95 nóng held 123,27 ms, đỉnh tiến trình 552,39 MiB trong lúc chạy hồi quy. Không đổi cấu hình mặc định. amEdge trả đúng nguồn, giải thích và kiểm tra cho 8 câu mới ở cả chế độ ngoại tuyến và Ollama qwen2.5:0.5b. Câu hỏi về thao tác không phát sinh đo âm thanh.

amDialogues trên 501a2a8e28e6 qua kiểm tra tự động 50/50. Trong 100 lượt có 88 lượt được xác nhận dùng qwen2.5:0.5b, p95 3,587 giây. Hai lượt dùng bài ngoại tuyến và mười lượt cần làm rõ. Chưa có thẩm định độc lập.

## 2026-12-22 · 39988793cbdd

styleModels500 kiểm tra 32 câu mới x hai chế độ. finalModel500 kiểm tra lại 15 câu có ô thể loại riêng và một câu không dấu ở cả hai chế độ với Ollama qwen2.5:0.5b cục bộ. Mỗi lượt trả đúng chương, có giải thích và phép kiểm chứng gắn với nguồn, không tự nhận xét bản thu. Không dùng điểm này để suy ra chất lượng giảng dạy hoặc khả năng tổng quát hóa của mô hình. Không có huấn luyện hay gọi dịch vụ trả phí.

finalMini500 gặp lỗi thiếu onnxruntime trên đường dẫn mặc định. localMini500 chạy được sau khi đặt PYTHONPATH tới .local-grading/road35/deps có sẵn. Dùng MiniLM đa ngôn ngữ CPU trên 59 bài được phép nhúng, không thay đổi quyền. Bộ dev và held chuyên biệt có 20 câu mỗi bộ. Số câu đúng đầu lần lượt là 19 và 18 với FTS, 10 và 8 với dense, 19 và 19 với hybrid, 19 và 17 với rerank, 20 và 19 với đường phục vụ có kiểm tra từ khóa. P95 khi đã nạp trên held là 66,81 ms, đỉnh 552,36 MiB. Đo khi có kiểm thử khác chạy nên chỉ dùng tham khảo. Giữ nguyên mặc định. Bộ này không thay thế 150 câu độc lập của P3.

## 2026-12-22 · MiniLM trên cả bộ kiến thức

Đã chạy Xenova/paraphrase-multilingual-MiniLM-L12-v2 qua ONNX CPU với trọng số cục bộ đã kiểm tra, phiên bản bộ mã hóa 0fef4aa6e0f3. Xem sliceReleaseFL và EVALUATION.md. Ở tập 150 câu held, không có nguồn đích nào thuộc 59 nguồn có bài tập được phép nhúng. Đường truy vấn thực có kiểm tra nguồn đạt đúng 125 câu đầu, 137 câu trong ba kết quả và MRR@5 0,8711 bằng FTS5. Không có lý do bật MiniLM mặc định trên tập này. Trên 20 câu FL Studio held riêng, đúng 19 câu đầu khi bật model và 18 khi tắt. Kết quả có phạm vi nhỏ.
sliceReleaseUI và sliceReleaseOptIn chạy cùng 15 truy vấn công khai ở hai chế độ trả lời trong Edge. Với mỗi cấu hình tìm kiếm, 15 lượt ngoại tuyến và 15 lượt thực sự dùng qwen2.5:0.5b qua Ollama. Không có trường hợp trả lời ngoại tuyến được tính là suy luận. Chưa có đánh giá của người học.

## Đo thực tế trên ee04976bcf94

beatReview kiểm lại 50 hội thoại, mỗi hội thoại hai lượt. Qwen2.5:0.5b chạy cục bộ qua Ollama trên CPU. 79 kế hoạch, chín gợi ý phản hồi có model, hai lượt dùng hướng dẫn ngoại tuyến và mười lượt làm rõ. Trong 88 lượt dùng model, p95 là 2,072 giây. 90 câu có liên kết nguồn. Kiểm tra tự động qua 50/50, chưa có điểm sư phạm.
beatMini dùng MiniLM trên CPU với 59 nguồn đủ quyền. Trên 150 câu held, đường có lọc có trung vị 44,93 ms, p95 58,4 ms, đỉnh bộ nhớ toàn tiến trình 620,79 MiB. Vẫn giữ FTS5 mặc định. Đo cùng các bài thử khác, không cam kết thời gian này trên máy khác.

## transferDiagnosis · 2026-12-22
transferMini lần đầu thiếu onnxruntime. Dùng PYTHONPATH trỏ đến .local-grading/road35/deps có sẵn cho transferMiniCPU và transferDiagnosis. MiniLM CPU qua tools.serving_probe35 trên hai bộ 150 câu. Với held, đường phục vụ đạt 125 đầu, 137 trong ba và MRR 0,8711, 0 thay đổi hạng nguồn đúng, 0 bỏ chương. P95 88,26 ms trong lúc có kiểm thử khác. Chỉ 59 nguồn được phép nhúng và 0/150 đích held đủ điều kiện. tools.compare_studio chuyên biệt 20 câu mỗi tập đạt 20/20 dev và 19/20 held so với 18/20 cho FTS ở held. Giữ mặc định FTS5. transferOllama có chín lượt qwen2.5:0.5b được xác minh và ba lượt hỏi lại, không dùng điểm này thay đánh giá người học.

## f21f53b · 2026-12-22
midiFinalReview dùng qwen2.5:0.5b CPU qua Ollama. 50 hội thoại, 100 lượt, 79 kế hoạch, chín phản hồi gợi mở có model, hai hướng dẫn ngoại tuyến và mười lượt hỏi lại. 88 lượt có model, p95 2,182 giây. 90 câu gắn nguồn. Các kiểm tra tự động đạt, không dùng thay điểm sư phạm.
midiFinalMini chạy MiniLM 0fef4aa6e0f3. Trên 150 câu held, 0 nguồn đích thuộc 59 nguồn đủ quyền nhúng. FTS5 và đường phục vụ có lọc cùng đạt 126/138/0,8778 (Hit@1, Hit@3, MRR@5). Dense 0/0/0, hybrid trước lọc 126/136/0,8649, rerank trước lọc 18/18/0,12. Đường phục vụ có trung vị 46,79 ms, p95 60,41 ms, đỉnh 621 MiB cho tiến trình. Các phép đo cùng lúc với kiểm thử khác. Bộ riêng FL Studio held 20 câu, FTS đúng đầu 18 và MiniLM có lọc 19. Chưa đủ cơ sở đổi mặc định.

## 4cfef5c · 2026-12-23
cleanMini23 đo Xenova/paraphrase-multilingual-MiniLM-L12-v2, bản 0fef4aa6e0f3, CPU. Held có 0 đích thuộc 59 nguồn đủ quyền nhúng. FTS5 và cấu hình phục vụ cùng đạt 127/139/0,8844 theo Hit@1, Hit@3 và MRR@5. Dense 0/0/0, hybrid thô 127/137/0,8716, xếp hạng lại thô 18/18/0,12. Trung vị 62,16 ms, p95 120,9 ms, đỉnh 619,66 MiB khi chạy đồng thời các tác vụ khác. Bộ FL Studio riêng có 20 câu held, 18 đúng đầu bằng FTS5 và 19 với MiniLM có lọc. Không đổi mặc định.
cleanModel23 qua 14 lượt Edge trên 8835 với tùy chọn Ollama. 12 lần API trả qwen2.5:0.5b, hai lần minh họa Rê thứ dùng phép tính tại chỗ. cleanOffline23 qua 28 lượt, không model. Kiểm tra nguồn đầu, không lẫn số đo, không yêu cầu trình duyệt ra ngoài. Dữ liệu 88/100 lượt có model là phép đo cũ midiFinalReview trên f21f53b.

Đã chạy lại toàn bộ hội thoại trên 4cfef5c trong cleanReview23 bằng tools.teacher_dialogues35. 50/50 qua kiểm tra tự động, 79 lượt lập kế hoạch, chín lượt phản tư, hai lượt ngoại tuyến và mười lượt cần làm rõ. 88 lượt xác minh chạy Qwen trên CPU. P95 2,562 giây trong lúc có kiểm thử khác. 90 lượt có mã nguồn liên kết hợp lệ. Độ chính xác nội dung và tính sư phạm chờ đánh giá riêng.

## 2026-12-23 · 6734eec, chỉ mục b6d03e050216
- stableMini23 chạy MiniLM đa ngôn ngữ ONNX cục bộ. Trên 150 câu held, FTS5 và chế độ phục vụ đều đạt 128/140/0,8911 theo thứ tự Hit@1, Hit@3 và MRR@5. Dense đơn lẻ không có đích đủ quyền trong 150 câu, dù có 59 nguồn đủ quyền. Hybrid chưa áp dụng bộ lọc phục vụ đạt 128/138/0,8782. Xếp lại riêng đạt 18/18/0,12. Không chuyển mặc định sang mô hình.
- Trên 20 câu FL Studio tách riêng, FTS5 đạt 18/19/0,925. Hybrid và chế độ phục vụ đạt 19/19/0,95. Bộ nhỏ này không đại diện cho kho 508 bài. P95 249,59 ms với mô hình đã nạp trên bộ FL và 428,14 ms ở lượt thử 150 câu, có tác vụ đồng thời. Đỉnh bộ nhớ tiến trình lượt 150 câu là 602,68 MiB.
- stableReview23 chạy thật qwen2.5:0.5b CPU trong Ollama. Có 79 lượt lập hướng dẫn, 9 lượt phản hồi, 2 lượt ngoại tuyến và 10 lượt làm rõ. P95 của 88 lượt dùng mô hình là 2,825 giây. 90 lượt kèm nguồn qua kiểm mã. Không dùng kết quả này suy ra chất lượng giải thích.

## 2026-12-23 · b486560
- MiniLM cục bộ trên CPU. Ở fastMini23, 121/150 lượt không cần xếp lại. tools.serving_probe35 vẫn tính lại đầy đủ các biến thể và xác nhận khớp từng thứ hạng. Thời gian kiểm chứng tách khỏi thời gian phục vụ.
- soundMini23 và fastMini23 đo trung vị từ 108,61 xuống 38,58 ms, P95 từ 184,92 xuống 139,04 ms cho 150 câu. Máy chạy kèm các tác vụ khác nhau nên không quy toàn bộ chênh lệch cho thay đổi mã.
- latencyPairs23/timing.json kiểm soát thứ tự gọi sau khi làm nóng. Lặp tám lần ba câu về Rê thứ, D9 và Fruity Limiter. Mỗi câu có đúng một ứng viên. Đảo thứ tự gọi đầy đủ và gọi qua đường phục vụ. 24/24 cặp trùng phiên bản và kết quả. Trung vị 81,500 ms khi tính đầy đủ và 28,292 ms khi bỏ xếp lại. Đây chỉ là thời gian tìm nguồn cho ba câu trên máy này.
- FTS5 và MiniLM có kiểm soát đều đạt 128/150, 140/150 và MRR@5 0,8911. Lai không giới hạn thứ hạng đạt 128/150, 138/150 và 0,8782. Trong bộ FL Studio riêng 20 câu, FTS5 đạt 18/20, 19/20 và 0,925. MiniLM đạt 19/20, 19/20 và 0,95. Chưa đủ cơ sở đổi mặc định.
- chordReview23 dùng Ollama qwen2.5:0.5b trên CPU với FTS5. 79 lượt lập kế hoạch và 9 lượt phản hồi dùng mô hình. 10 lượt làm rõ và 2 lượt ngoại tuyến. P95 của 88 lượt có mô hình là 4,638 giây trong khi máy chạy nhiều tác vụ. chordModel23 kiểm tra riêng 32 lượt qua Edge gồm 30 lượt dùng Qwen và hai lượt tính nhạc lý tại chỗ.
