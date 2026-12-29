# DAW Learning 15.0.1 · Nghiệm thu Gemini trên Windows PC

**Đạt 6/6 ca tích hợp Gemini thật trên `db9878a`**. Đợt cuối dùng `15.0.1-text-15`. Đã thu hồi lúc 16:30:16, còn 0 lượt. Tổng toàn sổ tính cả dự phòng **0,06280675 USD** dưới trần 0,10 USD. Không có yêu cầu đang chạy. Còn một khoản giữ chỗ cũ, một câu ở G6 cần đọc thận trọng và chưa có đánh giá độc lập của người học.

Ngày 29/12/2026, giờ Việt Nam (UTC+7). Nhánh `fix/daw-learning-15-0-1-coach-pc`. Tất cả đợt trong cùng cửa sổ do chủ máy cho phép. Áp hạn chặt hơn 24 giờ bằng mốc 15:50 ngày 30/12/2026, không gia hạn khi đổi bản. Mỗi đợt kích hoạt riêng trong Studio, dừng nếu một mã trượt, không gửi lại mã đã thử trên cùng hợp đồng. Kiểm lại sổ sau từng lượt và thu hồi sau mỗi đợt.

Chỉ dùng `gemini-3.1-flash-lite` với văn bản từ các tình huống tổng hợp mặc định. Tệp MIDI và WAV ở lại máy. Không gửi câu gốc, ảnh chụp, lịch sử cá nhân, sổ học hay đường dẫn. Không bật sử dụng hằng ngày. Từng lượt đo được phải khớp model thực nhận, HTTP, SQLite, mã yêu cầu, số token, bản dựng và giao diện. Mỗi ca PASS có một lần gửi và sáu trường hiển thị đúng nội dung. Không dùng mô phỏng để tính điểm thật.

## Kết quả bản chốt

### 15.0.1-text-15 · `db9878a`

Studio mở lúc 16:29:24, thu hồi lúc 16:30:16. Đã đối chiếu 6 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:29:33 | 200 | 611 / 223 / — | 1656 | 0,00048725 | 6 | LIVE PASS |
| G2 | 16:29:40 | 200 | 627 / 236 / — | 1703 | 0,00051075 | 6 | LIVE PASS |
| G3 | 16:29:47 | 200 | 753 / 234 / — | 1703 | 0,00053925 | 6 | LIVE PASS |
| G4 | 16:29:54 | 200 | 955 / 400 / — | 1922 | 0,00083875 | 6 | LIVE PASS |
| G5 | 16:30:02 | 200 | 939 / 416 / — | 2640 | 0,00085875 | 6 | LIVE PASS |
| G6 | 16:30:11 | 200 | 1006 / 416 / — | 1797 | 0,00087550 | 6 | LIVE PASS |

Đợt này 0,00411025 USD. Lũy kế G1–G6 0,04462575 USD, toàn sổ kể cả dự phòng 0,06280675 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t15-db9878a90a/verification.json`. Kiểm PC tại `.local-grading/v151/ea68416d-86b3-4d64-9ae1-7ceb7bdd4af9`, mô phỏng tại `.local-grading/v15/dry-1798536535100373700`. SHA-256 mã chạy `2919bdc053611a766a45ac0ab149e835e994b0d0c920349815037f0cad6f637b`.

Sáu lần HTTP 200 có 4.891 token vào, 1.925 token ra. Sáu mã yêu cầu riêng, 36 trường hiển thị. Thời gian backend từ 1.656 đến 2.640 ms mỗi lượt. Toàn đợt mất 52 giây gồm khởi động, trình duyệt và đối soát. Kiểm SHA-256 của sáu ảnh với hồ sơ đã lọc, chỉ có trên PC kiểm thử.

- G1 · `.local-grading/v15/live-1798536570244441300/G1.png`
- G2 · `.local-grading/v15/live-1798536577205261200/G2.png`
- G3 · `.local-grading/v15/live-1798536584436101500/G3.png`
- G4 · `.local-grading/v15/live-1798536591448077800/G4.png`
- G5 · `.local-grading/v15/live-1798536598869272200/G5.png`
- G6 · `.local-grading/v15/live-1798536607580983100/G6.png`

## Đọc từng thẻ và cách tự kiểm

| Ca | Kết quả quan sát | Giới hạn và cách tự kiểm |
|---|---|---|
| G1 · FL Studio | Thẻ trên máy chỉ đủ bước giữ Ctrl, nhấp vùng trống trên lưới Piano roll rồi thả Ctrl. Có Ctrl+D. Gemini phân biệt màu chọn với vị trí và không nhận đã xem ảnh. | Màu phụ thuộc thiết lập. Thử trên bản sao, kiểm vùng chọn mất, số nốt, vị trí và trường độ giữ nguyên. |
| G2 · Lực đánh | Hướng dẫn nghe riêng kick, riêng hi-hat rồi nghe chung để tìm điểm nhấn. | Chưa biết nhạc cụ đáp ứng thế nào. Giữ cùng nhịp, cùng mẫu tiếng, so điểm nhấn trước và sau khi đổi lực. |
| G3 · Kick và bass | Thẻ nêu chưa có bản thu và chưa rõ bộ nén. Khả năng khó phân biệt hai tiếng chỉ là giả thuyết. Câu hỏi hướng tới đầu vào ngoài. | Không thể kết luận masking hay xác định dải tần. Lặp cùng đoạn, giữ mức phát, nghe bass riêng rồi thêm kick. So lúc kick vào và giữa hai cú. |
| G4 · MIDI | Gemini viết “So với A, đầu nốt ở B gần lưới hơn ở ô trước nhưng xa lưới hơn ở ô sau.” Hai hướng khớp thẻ đo. | Nếu mục tiêu là sát lưới, ô trước tiến gần mục tiêu và ô sau lùi xa. Độ nhún phải nghe riêng. Gõ theo từng ô có click rồi tắt click, thử cả câu. Không suy ra âm sắc, pha hoặc ý đồ từ vị trí nốt. |
| G5 · WAV | Cân mức, nghe cùng mốc, đảo thứ tự, hỏi muốn nghe bản nào trước. Giới hạn đúng là hai dạng sóng trùng nhau trong sai số sau cân mức. | Đảo A/B tại cùng mốc và che tên. Nghe giống nhau là hợp lệ. Chưa có bằng chứng thay đổi phối khí hay âm sắc. |
| G6 · Giảng lại | Giữ mã đo và ngữ cảnh G5. Cả giải thích và bài thử đều có dấu vân tay mới. Hướng dẫn lặp đoạn ngắn, so từng bản tại cùng mốc và cùng mức, hỏi chọn mốc nào. | Câu giới hạn cuối có cụm “thứ tự nghe có sai số” chưa rõ nghĩa. Sai số nói về phép so dạng sóng. Thứ tự nghe có thể ảnh hưởng cảm nhận. Không suy ra người học đã nghe đúng. |

Kiểm lại độc lập trên cặp MIDI của lượt G4. Tệp A/B cùng 480 tick mỗi nốt đen, nốt 42, lực 86. Mốc đầu nốt A lần lượt là 24 và 1.926 tick, B là 8 và 1.938 tick. So với đầu ô ở 0 và 1.920 tick, độ lệch chuyển 24 → 8 và 6 → 18. B sớm hơn A 16 tick ở ô đầu, muộn hơn 12 tick ở ô sau. Quy tắc cũng có đối chứng đảo thứ tự mốc chính và đối chứng lệch sang phía kia nhưng vẫn cách lưới bằng nhau.

Đọc lại WAV ở cả G5 và G6. Mỗi tệp có 96.000 mẫu, 48 kHz. Tính 20 log10 của tỉ số RMS giữa B và A được −6,020612 dB. Sau khi nhân B với tỉ số RMS ngược lại, độ lệch tuyệt đối lớn nhất khoảng 0,00003085. Các tệp trùng từng byte với bộ tương ứng dùng khi mô phỏng. Đây là phép đo cục bộ. Không đánh giá bằng tai trong FL Studio hay suy ra mức thành thạo từ một bài.

## Ngân sách và phạm vi

| Phạm vi | USD |
|---|---:|
| Lịch sử trước khi kiểm text-6 | 0,03020000 |
| 42 lượt có token trong phiên, gồm cả phản hồi bị từ chối | 0,02553475 |
| Tổng toàn sổ 83 lượt có số đo | 0,05573475 |
| G5 text-7 giữ dự phòng | 0,00707200 |
| Tổng tính vào trần | **0,06280675** |
| Phần chưa dùng của trần, quyền đã đóng | 0,03719325 |

Trong phiên có 43 lần gửi qua 10 đợt, 30.289 token vào và 11.975 token ra đối soát được. Riêng sổ ma trận từ trước tới nay là 0,04462575 USD đã đo, cộng 0,007072 USD giữ chỗ. Các tổng đã tính cả đợt cuối.

**Cách đọc số tiền** · Dựa trên [bảng giá Standard của Google](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite) cho văn bản, 0,25 USD mỗi triệu token vào và 1,50 USD mỗi triệu token ra gồm suy luận. Đây là ước tính theo token, chưa đối soát hóa đơn. Dấu gạch ở cột suy luận nghĩa là nhà cung cấp không tách số này. Với mọi lượt HTTP 200, tổng token đã khớp. HTTP 400 không có số token hay model thực nhận.

**Khoản giữ chỗ** · G5 của text-7 có mã yêu cầu và bản dựng xác định, giữ nguyên dự phòng tối đa 0,007072 USD. Không suy ra miễn phí từ mã HTTP. Mọi lần gửi tiếp theo đều xác nhận lại nguồn gốc khoản này và cộng đủ vào tổng. Chỉ đối soát khoản đó khi có chứng từ độc lập đúng giao dịch. Toàn sổ trước phiên là 0,03020000 USD gồm 0,01909100 USD ma trận và 0,01110900 USD các lượt cũ khác. Không cộng trùng lịch sử.

## Kiểm thử và khả năng lặp lại

| Bản | Python | Vitest | Edge | Mô phỏng G1–G6 | Tích hợp thật |
|---|---:|---:|---:|---:|---|
| text-6 | 120 | 4 | 15 | 6/6 | 3/6 |
| text-7 | 519 | 9 | 3 | 6/6 | 4/6 |
| text-8 | 525 | 9 | 3 | 6/6 | 2/6 |
| text-9 | 528 | 9 | 3 | 6/6 | 3/6 |
| text-10 | 529 | 9 | 3 | 6/6 | 6/6 |
| text-11 | 529 | 9 | 3 | 6/6 | 1/6 |
| text-12 | 529 | 9 | 3 | 6/6 | 6/6 |
| text-13 | 532 | 9 | 3 | 6/6 | 3/6 |
| text-14 | 532 | 9 | 3 | 6/6 | 2/6 |
| text-15 | 532 | 9 | 3 | 6/6 | 6/6 |

Mỗi bản qua lint, TypeScript, build, đối chiếu tài nguyên frontend và 6/6 biên nhận mô phỏng trước khi mở quyền. Edge headless một worker, không retry, skip hoặc flaky trong các nhóm đã ghi. text-6 kiểm hội thoại và chuyển về ngoại tuyến, các bản sau kiểm bằng chứng MIDI. Cả mô phỏng và lượt thật đều mở Edge với giao diện Studio. Các nhóm có ca trùng. Không cộng dồn số ca và không chạy lại toàn bộ 996 ca Edge.

Sau khi đóng quyền trên bản cuối, chạy chung 12 tệp hồi quy liên quan. **650/650 Python qua** trong 31,69 giây, có cảnh báo cũ về tên thay thế BlockingPortal của AnyIO trong Starlette. Kết quả ở `.local-grading/v151/cf4f3054-2f33-45ac-8c0d-9571062b2b33/pytest.txt`. Bước dựng giao diện có cảnh báo Vite bỏ qua chỉ thị use client của React Router. Không có lỗi build.

Đối chứng bổ sung trên máy với hai ô trái chiều. Gemini chọn cụm từ tạo lời giải thích và chọn độc lập hướng gần hoặc xa cho mỗi ô. Máy chỉ ghép cụm theo thứ tự, thêm dấu câu và kiểm lại nội dung. Khi sai, máy từ chối toàn bộ lời giảng. Trên một cặp mốc, thử toàn bộ tổ hợp từ vựng nhận 3.888 tổ hợp hợp lệ và chặn 11.664 tổ hợp sai hướng. Các tổ hợp này không phải phản hồi Gemini thật. Đối với WAV, mỗi trường dùng một chuỗi tiếng do model sinh, được kiểm cả từ vựng, cấu trúc và nội dung. Những kiểm tra hữu hạn chưa chứng minh ổn định với mọi cách diễn đạt.

Có thể đối chiếu sổ và chạy hồi quy ngoại tuyến trong PowerShell ở thư mục gốc. Mô phỏng dùng thư viện riêng. Không chạy build đồng thời lúc xác minh biên nhận.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m tools.live15 --report
& $py -m tools.live15 --diagnostics
& $py -m pytest -q tests/test_gemini11.py tests/test_teacher15.py tests/test_receipts15.py tests/test_scope151.py tests/test_reteach151.py tests/test_guidance151.py tests/test_gain15.py tests/test_focus15.py tests/test_evidence151.py tests/test_dialogue151.py tests/test_review150.py tests/test_packets15.py
.\tools\check15.ps1 -Suite focus -Slice evidence -Flags 00 -Cases evidence151.spec
& $py -m tools.live15 --dry-run
```

## Các đợt trước

Các bảng ghi theo phiên bản ứng dụng lúc gửi. Dấu gạch ở ca NOT RUN cho biết chưa gửi, không thay bằng kết quả từ bản khác. Khi lời giảng bị loại, không giữ nội dung thô, không quy kết cụ thể khi chỉ có mã lỗi.

### 15.0.1-text-6 · `e13cf67`

Studio mở lúc 15:58:11, thu hồi lúc 15:58:52. Đã đối chiếu 4 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 15:58:22 | 200 | 549 / 213 / — | 2390 | 0,00045675 | 6 | LIVE PASS |
| G2 | 15:58:31 | 200 | 551 / 232 / — | 2890 | 0,00048575 | 6 | LIVE PASS |
| G3 | 15:58:39 | 200 | 692 / 254 / — | 1797 | 0,00055400 | 6 | LIVE PASS |
| G4 | 15:58:46 | 200 | 824 / 344 / — | 2906 | 0,00072200 | 0 | FAIL |
| G5 | — | — | — | — | 0 | — | NOT RUN |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00221850 USD. Lũy kế G1–G6 0,02130950 USD, toàn sổ 0,03241850 USD. Đã thu hồi, treo 0 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t6-e13cf67aab/verification.json`. Kiểm PC tại `.local-grading/v151/d8428592-a688-4ca4-92fb-50b26994f4d6`, mô phỏng tại `.local-grading/v15/dry-1798534659509793600`. SHA-256 mã chạy `1d4c2831d08db2ee59f67b5802fe8ee4b1e0484520a96f6c111d3bd5d3b33490`.

G1–G3 đủ sáu trường hiển thị. Rà ảnh G1 có giả thuyết nốt đang chọn che nốt khác, G2 mô tả sắc thái chưa được xác nhận. G4 HTTP 200 bị chặn ở `follow_up / midi_audio`. Không thể xác định nguyên văn hoặc lỗi dương tính giả từ mã này. Dừng trước G5, G6.

Đã chặn suy diễn về nốt bị che và đáp ứng lực đánh. Câu hỏi G4 chỉ hướng tới chọn ô để đếm hoặc gõ, không suy đoán âm thanh. Giữ nguyên bộ lọc và tách mã về pha và âm sắc.

### 15.0.1-text-7 · `c82bfea`

Studio mở lúc 16:02:00, thu hồi lúc 16:02:44. Đã đối chiếu 5 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:02:09 | 200 | 594 / 234 / — | 1641 | 0,00049950 | 6 | LIVE PASS |
| G2 | 16:02:16 | 200 | 594 / 248 / — | 2297 | 0,00052050 | 6 | LIVE PASS |
| G3 | 16:02:23 | 200 | 691 / 248 / — | 2093 | 0,00054475 | 6 | LIVE PASS |
| G4 | 16:02:31 | 200 | 824 / 373 / — | 2547 | 0,00076550 | 6 | LIVE PASS |
| G5 | 16:02:39 | 400 | — | 688 | dự phòng 0,007072 | 0 | FAIL |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00233025 USD. Lũy kế G1–G6 0,02363975 USD, toàn sổ kể cả dự phòng 0,04182075 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t7-c82bfea71d/verification.json`. Kiểm PC tại `.local-grading/v151/61d93572-8843-46a2-9763-b5e1dcca2ccf`, mô phỏng tại `.local-grading/v15/dry-1798534890374359300`. SHA-256 mã chạy `059e5115e8b8b82e05515bdc3426248e98732e045e26322e32b414bd0806a2d4`.

G4 qua kiểm câu hỏi, nhưng không nêu đủ hướng hai ô trong lời giảng. G1 còn nói “làm mờ” và G3 suy đoán về dải tần. G5 trả HTTP 400 trước khi có usage và model thực nhận. Không ghi nhận chi phí bằng 0, không xóa giữ chỗ. G6 chưa gửi.

Đã bổ sung đối chiếu hướng theo thời gian thay vì thứ tự liệt kê mốc. G1 chỉ nêu màu và vị trí, G3 không suy ra dải tần. [Tài liệu Google về cấu trúc đầu ra](https://docs.cloud.google.com/gemini/platform/models/capabilities/control-generated-output) nêu nhiều giới hạn mảng kết hợp danh sách lựa chọn dài có thể dẫn tới HTTP 400. Đây là giả thuyết kỹ thuật. Không còn nội dung lỗi cũ để kết luận. Đã tách độ dài mảng khỏi phần ràng buộc sinh của nhà cung cấp, vẫn kiểm giới hạn đầy đủ trên PC trước khi hiển thị.

### 15.0.1-text-8 · `ff6f945`

Studio mở lúc 16:06:53, thu hồi lúc 16:07:25. Đã đối chiếu 3 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:07:02 | 200 | 585 / 207 / — | 2515 | 0,00045675 | 6 | LIVE PASS |
| G2 | 16:07:10 | 200 | 591 / 236 / — | 2797 | 0,00050175 | 6 | LIVE PASS |
| G3 | 16:07:18 | 200 | 691 / 257 / — | 4906 | 0,00055825 | 0 | FAIL |
| G4 | — | — | — | — | 0 | — | NOT RUN |
| G5 | — | — | — | — | 0 | — | NOT RUN |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00151675 USD. Lũy kế G1–G6 0,02515650 USD, toàn sổ kể cả dự phòng 0,04333750 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t8-ff6f945e3e/verification.json`. Kiểm PC tại `.local-grading/v151/dfd4f88d-80b0-49ed-b439-61c3904882da`, mô phỏng tại `.local-grading/v15/dry-1798535186698340000`. SHA-256 mã chạy `d1f538dadc9daf8419d54837b44b81b558e626b6550cf2853e35424260c0e20b`.

G1 phân biệt đúng màu và vị trí. G2 hướng dẫn nghe từng kênh và nghe chung, có giới hạn nhạc cụ. G3 bị chặn ở `uncertainty / unmeasured_masking`. Không đủ căn cứ kết luận câu cũ có khẳng định che lấp hay phủ định chưa được nhận diện. G4–G6 chưa gửi. Đã tách phần giới hạn, chỉ yêu cầu nêu bản thu và loại bộ nén chưa biết. HTTP 400 ở bản sau chỉ có thể ghi mã theo danh sách cố định.

### 15.0.1-text-9 · `b608e92`

Studio mở lúc 16:09:58, thu hồi lúc 16:10:35. Đã đối chiếu 4 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:10:07 | 200 | 584 / 227 / — | 2515 | 0,00048650 | 6 | LIVE PASS |
| G2 | 16:10:15 | 200 | 589 / 253 / — | 1593 | 0,00052675 | 6 | LIVE PASS |
| G3 | 16:10:21 | 200 | 692 / 265 / — | 2719 | 0,00057050 | 6 | LIVE PASS |
| G4 | 16:10:29 | 200 | 824 / 364 / — | 2469 | 0,00075200 | 0 | FAIL |
| G5 | — | — | — | — | 0 | — | NOT RUN |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00233575 USD. Lũy kế G1–G6 0,02749225 USD, toàn sổ kể cả dự phòng 0,04567325 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t9-b608e9282f/verification.json`. Kiểm PC tại `.local-grading/v151/cea10a5b-afb3-440e-b278-231331839aea`, mô phỏng tại `.local-grading/v15/dry-1798535371607232600`. SHA-256 mã chạy `26b06484c9ab6511c1cb7f8556ef3c6e73f02fa1962489844c1e0680fd7b0fba`.

G3 nêu đúng giới hạn, nhưng còn gợi ý nguyên nhân theo dải âm trong phần giả thuyết. G4 không vượt qua kiểm tra hướng của hai ô ở `explanation / midi_contrast`. Không suy diễn cách diễn đạt cụ thể của câu đã bị loại. G5–G6 chưa gửi. Đưa hướng đã đo theo thời gian và cụm từ nghe WAV vào chỉ dẫn hệ thống. Giới hạn G3 ở phép thử theo thời điểm.

### 15.0.1-text-10 · `ce0d3ca`

Studio mở lúc 16:13:13, thu hồi lúc 16:14:09. Đã đối chiếu 6 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:13:23 | 200 | 584 / 236 / — | 2344 | 0,00050000 | 6 | LIVE PASS |
| G2 | 16:13:31 | 200 | 593 / 257 / — | 3157 | 0,00053375 | 6 | LIVE PASS |
| G3 | 16:13:39 | 200 | 728 / 240 / — | 1969 | 0,00054200 | 6 | LIVE PASS |
| G4 | 16:13:47 | 200 | 906 / 341 / — | 3031 | 0,00073800 | 6 | LIVE PASS |
| G5 | 16:13:55 | 200 | 916 / 418 / — | 2766 | 0,00085600 | 6 | LIVE PASS |
| G6 | 16:14:04 | 200 | 979 / 388 / — | 2140 | 0,00082675 | 6 | LIVE PASS |

Đợt này 0,00399650 USD. Lũy kế G1–G6 0,03148875 USD, toàn sổ kể cả dự phòng 0,04966975 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t10-ce0d3ca055/verification.json`. Kiểm PC tại `.local-grading/v151/47dec80f-f17c-4b22-ba5c-6c08b9567b9a`, mô phỏng tại `.local-grading/v15/dry-1798535565538973900`. SHA-256 mã chạy `659f8b6125e6ae66b65b6c6535b028f12771808ddec360e89a3ed390a1e7ac48`.

Đợt đầu qua đủ sáu ca trên cùng bản dựng. G4 nói đúng ô đầu gần lưới hơn và ô sau xa hơn. G5 và G6 có cùng dấu vân tay ngữ cảnh và phép đo, hai dòng lời giảng và bài tập của lượt sau đều mới. Đọc ảnh thấy G5 có cụm “lựa chọn cảm nhận”, câu hỏi ghép hai dạng và phần giới hạn thiếu từ nối. Chưa chốt chất lượng diễn đạt. Bản tiếp theo tách gợi ý cho mỗi ý, kiểm câu hỏi lẫn hai dạng, cụm danh từ ghép và nhãn ô nhịp đảo ngược.

### 15.0.1-text-11 · `9bc7427`

Studio mở lúc 16:16:53, thu hồi lúc 16:17:14. Đã đối chiếu 2 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:17:02 | 200 | 582 / 217 / — | 1844 | 0,00047100 | 6 | LIVE PASS |
| G2 | 16:17:09 | 200 | 591 / 232 / — | 1985 | 0,00049575 | 0 | FAIL |
| G3 | — | — | — | — | 0 | — | NOT RUN |
| G4 | — | — | — | — | 0 | — | NOT RUN |
| G5 | — | — | — | — | 0 | — | NOT RUN |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00096675 USD. Lũy kế G1–G6 0,03245550 USD, toàn sổ kể cả dự phòng 0,05063650 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t11-9bc74278e6/verification.json`. Kiểm PC tại `.local-grading/v151/eea91805-cf58-4052-bf0b-5de48a466d95`, mô phỏng tại `.local-grading/v15/dry-1798535784870715800`. SHA-256 mã chạy `2ee9b68607a44c9e24617bc4d69d65a94bfe4dbc07e66e9d52f3c2bcadfc1aff`.

G1 có giải thích đúng trạng thái chọn. G2 HTTP 200 bị chặn ở `claim / uncertainty / instruction`. Mã phân loại chưa cho biết cụm nào bị chặn. Không có văn bản gốc để kết luận nguyên nhân sâu hơn. Dừng trước G3–G6. Yêu cầu model chỉ nêu giới hạn về khả năng đáp ứng lực đánh của nhạc cụ. Giữ nguyên quy tắc chặn lệnh và kiểm lại hai đối chứng về thay lực, chỉnh phần mềm.

### 15.0.1-text-12 · `91aa84f`

Studio mở lúc 16:19:25, thu hồi lúc 16:20:21. Đã đối chiếu 6 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:19:33 | 200 | 584 / 229 / — | 1593 | 0,00048950 | 6 | LIVE PASS |
| G2 | 16:19:40 | 200 | 627 / 246 / — | 3156 | 0,00052575 | 6 | LIVE PASS |
| G3 | 16:19:48 | 200 | 730 / 255 / — | 2250 | 0,00056500 | 6 | LIVE PASS |
| G4 | 16:19:56 | 200 | 906 / 369 / — | 1985 | 0,00078000 | 6 | LIVE PASS |
| G5 | 16:20:05 | 200 | 939 / 416 / — | 3407 | 0,00085875 | 6 | LIVE PASS |
| G6 | 16:20:15 | 200 | 1006 / 398 / — | 2797 | 0,00084850 | 6 | LIVE PASS |

Đợt này 0,00406750 USD. Lũy kế G1–G6 0,03652300 USD, toàn sổ kể cả dự phòng 0,05470400 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t12-91aa84f7ac/verification.json`. Kiểm PC tại `.local-grading/v151/30ea82ce-3b72-42ad-a3d5-279809f91d02`, mô phỏng tại `.local-grading/v15/dry-1798535936762464500`. SHA-256 mã chạy `5d89a977832e029ce4fe1b741f9e1cd2299c4704e4b14e32f901a04a94e3939f`.

G1–G6 đạt tích hợp. G5 có câu hỏi tự nhiên, giới hạn nằm trong sai số sau khi cân mức. G6 chuyển sang lặp một đoạn ngắn. Đọc ảnh còn hai điểm dễ gây nhầm. G1 nhắc tới hình ảnh dù chỉ nhận phiếu chữ, G4 nhắc tới vạch nhịp trong phép so giữa hai bản. Đã bổ sung kiểm nguồn của nhận xét và đối tượng so sánh. Không gửi ảnh màn hình.

### 15.0.1-text-13 · `1f2942d`

Studio mở lúc 16:22:50, thu hồi lúc 16:23:29. Đã đối chiếu 4 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:22:59 | 200 | 611 / 236 / — | 1797 | 0,00050675 | 6 | LIVE PASS |
| G2 | 16:23:06 | 200 | 628 / 249 / — | 2687 | 0,00053050 | 6 | LIVE PASS |
| G3 | 16:23:15 | 200 | 729 / 247 / — | 1641 | 0,00055275 | 6 | LIVE PASS |
| G4 | 16:23:22 | 200 | 921 / 373 / — | 2844 | 0,00078975 | 0 | FAIL |
| G5 | — | — | — | — | 0 | — | NOT RUN |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00237975 USD. Lũy kế G1–G6 0,03890275 USD, toàn sổ kể cả dự phòng 0,05708375 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t13-1f2942d4c8/verification.json`. Kiểm PC tại `.local-grading/v151/8ad1918d-7757-4a13-b5e6-84d22f546911`, mô phỏng tại `.local-grading/v15/dry-1798536140689982100`. SHA-256 mã chạy `2d19f0c4c3a9640337916dd8ba66c24167ae9b557c9121a58a423a2f4cdd271d`.

G1 nêu màu tùy thiết lập giao diện. G2 và G3 cho phép tự kiểm riêng rồi kết hợp. G4 bị chặn ở `explanation / midi_contrast`. Không có căn cứ để suy ra cụm sai trong câu bị loại. Dừng trước G5–G6. Tách hai hướng đo thành hai lựa chọn độc lập ở bản sau, vẫn kiểm câu hoàn chỉnh trên máy.

### 15.0.1-text-14 · `efe73db`

Studio mở lúc 16:26:30, thu hồi lúc 16:27:01. Đã đối chiếu 3 lượt.

| Ca | Giờ gửi | HTTP | Token vào / ra / suy luận | ms | USD ước tính | Trường hiển thị | Tích hợp |
|---|---|---|---|---|---|---|---|
| G1 | 16:26:39 | 200 | 610 / 249 / — | 2578 | 0,00052600 | 6 | LIVE PASS |
| G2 | 16:26:47 | 200 | 625 / 244 / — | 2812 | 0,00052225 | 6 | LIVE PASS |
| G3 | 16:26:55 | 200 | 728 / 255 / — | 2672 | 0,00056450 | 0 | FAIL |
| G4 | — | — | — | — | 0 | — | NOT RUN |
| G5 | — | — | — | — | 0 | — | NOT RUN |
| G6 | — | — | — | — | 0 | — | NOT RUN |

Đợt này 0,00161275 USD. Lũy kế G1–G6 0,04051550 USD, toàn sổ kể cả dự phòng 0,05869650 USD. Đã thu hồi, dự phòng còn giữ 0,00707200 USD.

Bằng chứng cục bộ tại `.local-grading/v151/gemini-151-t14-efe73db2b0/verification.json`. Kiểm PC tại `.local-grading/v151/b4bdfc1c-a769-4321-96bf-43ac9d957b1b`, mô phỏng tại `.local-grading/v15/dry-1798536360548745700`. SHA-256 mã chạy `306cd97947b0b421beb32514c9a57bbfc8462c11a78e58827a3f5db29e53595d`.

G3 bị chặn ở `explanation / unmeasured_masking` trước khi đến G4. Chưa biết nguyên văn câu bị loại. Chuyển phần giải thích sang mục đích so mức ở hai thời điểm, chặn cả khẳng định hai tiếng tranh nhau. Từ bản tiếp theo, vẫn giữ nguyên dự phòng tối đa mỗi lượt, áp dụng phép kiểm trong tài liệu trước từng lần gửi tuần tự trên toàn sổ.
