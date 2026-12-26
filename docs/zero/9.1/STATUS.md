# DAW Learning 9.1 · Kiểm xuyên cấp ngày 25/12/2026

Nhánh cục bộ `feature/daw-learning-8-teacher-pc`, HEAD `870bbbfffb746cfb53720c5b6396f1b2379b57d5`. Thay đổi 9.1 nằm trong thư mục làm việc, chưa commit. [Cách chạy, đường dẫn sáu bài chuẩn và A01.10, ví dụ trước sau từng cấp](README.md) · [Từng ID và chứng cứ](progress.tsv) · [Mốc trước nâng cấp](baseline.tsv) · [Phiếu thử thực tế](../TRIAL.md).

## Phạm vi

Nội dung chi tiết trong coach/depth91, phiên bản 91 nạp theo ID qua FastAPI. Cùng một bài có ba lối vào, ghi nhận gợi ý, lưu bước, minh chứng riêng, tự kiểm theo tiêu chí, đề 48 giờ và 7 ngày. Không cần gọi model. Giữ mục lục, lịch sử phiên bản 1 và các liên kết cũ. Số dưới đây là số ID khác nhau ở mỗi tầng. Cột thiếu là phần chưa tích hợp.

| Cấp | Đích | Đào sâu và tự rà | Tích hợp và mở nháp | Kiểm luồng | Thử trong FL | Duyệt độc lập | Học viên | Thiếu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 20 | 20 | 20 | 20 | 0 | 0 | 0 | 0 |
| 1 | 50 | 50 | 50 | 50 | 0 | 0 | 0 | 0 |
| 2 | 70 | 70 | 70 | 70 | 0 | 0 | 0 | 0 |
| 3 | 80 | 80 | 80 | 80 | 0 | 0 | 0 | 0 |
| 4 | 80 | 80 | 80 | 80 | 0 | 0 | 0 | 0 |
| 5 | 50 | 50 | 50 | 50 | 0 | 0 | 0 | 0 |
| Tổng | 350 | 350 | 350 | 350 | 0 | 0 | 0 | 0 |

Đọc [bảng 350 ID](progress.tsv) để phân biệt nhóm trọn vẹn với các bài chuẩn vượt cấp. Qua ứng dụng có nghĩa là đi từ mục lục, kiểm nội dung theo dữ liệu, sửa và phục hồi bản nháp trong sổ thử. Kiểm luồng có thêm nộp và tự kiểm. Bằng chứng về kỹ năng thực tế phải ghi riêng. Gợi ý, lịch và minh chứng trong sổ vẫn có phần do người học tự khai. Dữ liệu thử không thay cho bài do người học làm. Tệp WAV được chọn lại ở máy, máy chủ nhận số đo khi lưu sổ và không thể chứng thực nguồn gốc từ số đo.

Mục lục hiện có 45 bài nhận biết, 92 làm theo, 101 biến đổi, 46 tìm lỗi, 66 tự sáng tạo. Cấp 4 có 24/80 tự sáng tạo, còn thiếu 0 để đạt tối thiểu. Cấp 5 có 20/50, còn thiếu 0. [ID đổi dạng và căn cứ](CREATIVE.md). Mỗi bài chỉ đếm một lần.

## Bảo toàn dữ liệu

- 409 tái hiện khi phát lại lịch sử v1 của F01.01 vào sổ rỗng. Tách khôi phục ngoại tuyến khỏi tạo lượt qua API. Lượt cũ đã mở có thể tiếp tục theo v1. Lượt mới trên bài đã nâng cần bản 91. Vẫn chặn ghi đè từ tab cũ.
- 422 tái hiện bằng legacyWavRed91 khi áp yêu cầu WAV mới lên v1. Đóng băng quy tắc v1 theo HEAD cho Z01.08, P02.06 và A01.10, kiểm lại đủ 350 ID. legacyWavFix91 qua 102 ca. Kiểm bản sao và SQLite tạm, không khôi phục đè lên sổ người dùng.
- Công cụ tổng hợp từng nhận nhầm tên ca có cụm “failed attempt”. Giờ kiểm mã thoát, số lượng, kết luận và SHA-256 nhật ký Edge. Không chỉnh nhật ký cũ. Thư mục log riêng .local-grading/road40/zero không đưa vào Git.

## Các lần chạy

Windows PC, Python 3.11.9, Node 22.22.0, npm 10.9.4. Thư viện thử riêng, FTS, tắt model, một worker Edge headless. Các lượt dưới đây độc lập, không cộng dồn. Đổi nhãn trước khi chạy lại. Dùng biến môi trường và lệnh khởi động trong README của thư mục này. Hai thư mục WAV cục bộ ở lượt 75 là nguồn thử của riêng máy, không đóng gói.

~~~powershell
$py = ".\.venv\Scripts\python.exe"
$env:DAW_FACTORY_SILENT = (Resolve-Path ".local-grading/road40/5.7/20261223-153546-flKeysPC").Path
$env:DAW_FACTORY_RENDER = (Resolve-Path ".local-grading/road40/5.7/20261223-153616-oscPC").Path
& $py -m tools.road40 zero py75lessons91 python
& $py -m tools.road40 zero depth75pc edge depth91 independent selfstudy zoom-pc
& $py -m tools.road40 zero backP0191 python tests/test_self_catalog.py tests/test_selfstudy.py tests/test_depth91.py tests/test_rubric75.py tests/test_review76.py tests/test_song38.py tests/test_curriculum.py tests/test_learning_path.py tests/test_classroom.py tests/test_model71.py
& $py -m tools.road40 zero webP0191 web,diff
& $py -m tools.road40 zero moduleP0191 edge depth91 -g "P01[.]"
& $py -m tools.pack91
& $py -m tools.road40 zero py144lessons91 python
& $py -m tools.road40 zero web144pc web,diff
& $py -m tools.road40 zero depth144pc edge depth91 independent selfstudy zoom-pc
& $py -m tools.depth91 depth223pc moduleA0191 moduleA0291b moduleA0391 moduleA0491 moduleA0591 moduleA0691 moduleA0791b moduleA0891 moduleR0191 moduleR0291 moduleR0391 moduleR0491b moduleR0591
~~~

- Mốc 75 bài, source_digest `0a4ba87aa29bc0d1bf506a73e2fbc210393029e4d4eee7437dc1577cf9b4bf85`. py75lessons91 toàn bộ 3.334 qua, 0 trượt, 0 bỏ qua, hai cảnh báo Starlette và Altair. depth75pc 103 qua, 0 trượt, 0 bỏ qua, gồm hai WAV xuất sẵn từ FL, truy cập mục lục, khôi phục, zoom 125% và 150%. Các lượt này có sửa 409 và 422.
- Mốc 85 sau khi đưa P01 và ca Edge tương ứng vào mã. source_digest `31551cab88e006ea7e958537654da0ec25e6860f93abecc87e7d4d6aced30f45`. SHA-256 nội dung ghép theo ID `259c1f60754fea817f8d588418a5b0d632cc1d8f5739f9be63d0a07c856e0b67`. backP0191 196 qua, một cảnh báo Starlette. moduleP0191 12 qua. webP0191 lint, typecheck, build, git diff --check thành công và Vitest 59 qua. Không trượt hoặc bỏ qua trong các bộ này. Kiểu API khớp. build_py so 85 JSON và ba bảng nguồn, có cảnh báo setuptools. Chưa chạy lại toàn bộ pytest tại mốc 85 hoặc cài sạch máy khác.
- Các lượt cũ, kể cả lần trượt do biến môi trường của ca client cô lập và lần tái hiện 422, nằm trong TASKS.md. Cảnh báo Git về chuẩn hóa xuống dòng Windows không làm hỏng kiểm tra thay đổi.

- P02 · Khớp mốc 85 đã kiểm, tiếp tục P02.07 sau ngắt, giữ nguyên chuẩn P02.06. Rà 10 đề về nhấn, cú ma, swing, chia ba, pocket, đuôi hat và lần đổi đoạn. backP0291 235/235, moduleP0291 13/13 Edge gồm trọn P02.05, P02.06 và P02.10, đã xem ảnh P02.10 ở 1366 × 768. build_py đủ 94 JSON. Bảng 350 ID có 94 tích hợp và 26 kiểm luồng. Tiếp P03.01–10.

- P03 · Rà 10 đề, từ dò phần thân đến vai hai đoạn. Ghi giới hạn Root note, Cut itself và loa mô phỏng. backP0391 245/245, moduleP0391 12/12 Edge gồm P03.07 và P03.10 toàn luồng. Xem ảnh P03.10 1366 × 768, build_py đủ 104 JSON. Tiến độ 104 tích hợp, 28 kiểm luồng. Kế P04.01–10. Kiểm thử tự động chưa xác nhận âm thanh trên loa hay nghe bằng người thật.

- P04 · Rà 10 đề, tách gõ, nhớ, kiểm lời và phần chỉ nghe đàn. paths94pc 22/22 cho P02, P03, Z01.08 và A06.05, kiểm bàn phím, liên kết nền, thiếu thiết bị và giữ chế độ học. P04.05, P04.07 và P04.10 đã kiểm nộp. backP0491 255/255, moduleP0491 13/13. Đã xem ảnh P04.10, build_py đủ 114 bài. 114 tích hợp, 31 kiểm luồng, 236 còn thiếu. Tiếp theo P05.01. Mã nguồn f0a98a778849a10760d5a9ca7b01bf70e799c6bf4d2ac659546bc41f011e9a4d. Học liệu 3c78ce6fd93b8b1596d4a028e680a4daad70ff934da3e48775c3dc6b3056d290.

- P05 · Rà đủ 10 đề, kiểm đơn và ghép, mono, phạm vi dùng mẫu, thay nguồn và demo hai màu. Kiểm trọn P05.07 với hai WAV, P05.10 với một WAV. backP0591 265/265, moduleP0591 12/12. Đã xem ảnh P05.10, build_py đủ 124 bài. 124 tích hợp, 33 kiểm luồng, 226 còn thiếu. Tiếp theo P06.01. Mã nguồn d85188477b7f4710ff7099bd7073928f014ddb638188fe410a5920a81a407929. Học liệu 2540deff8dc173ce86d31a8638f6b3c5b20cd358c476d67e937db81e91a5c7a6.

- P06 · Rà 10 đề, làm rõ tắt chế độ lặp ở P06.01. P06.04 so cùng vùng, P06.05 so hai độ dài, P06.10 truy vòng và chọn demo, đã kiểm trọn ba luồng. webP0591 qua lint, typecheck, Vitest 59/59, build và diff tại mốc 124. backP0691 275/275, moduleP0691 13/13. Đã xem ảnh P06.10, build_py đủ 134 bài. 134 tích hợp, 36 kiểm luồng, 216 còn thiếu. Tiếp theo P07.01. Mã nguồn 4a39b34ab6b6b5b5e248e8ee205db46fd18b2a5ecbb108431ed6055eb135e575. Học liệu e6d20dcd55ada1c270a82bd0a02ad60e518228ab77d4a14e8612d1b36934b709.

- P07 · Rà đủ 10 đề. Đã kiểm trọn P07.01 không WAV, P07.07 nguồn phản hồi, P07.08 so cặp, P07.10 nộp đại diện và điền năm hồ sơ QA. Cấp 2 đủ 70 bài tích hợp, 19 ID có kiểm trọn luồng. backP0791 285/285, moduleP0791 14/14. Đã xem ảnh P07.10, build_py đủ 144 bài. 144 tích hợp, 40 kiểm luồng, 206 còn thiếu. Tiếp theo I01.01. Mã nguồn 908799246634a5f6c0202a2f0478a3c15d093b0bbb69af5f9fcb50f1bc392aaf. Học liệu e4c17737122ab0b6dbec113406c7f897a9ee8b5692a86fa57c7c0808b4528c88.

- Bảng tiến độ đã được kiểm bảo toàn ba cột minh chứng ghi tay với inventory144fix 178/178 sau khi tái hiện lỗi trên bảng tạm. Kiểu TypeScript khớp API.

- Mốc 144 · py144lessons91 3.404/3.404, hai cảnh báo Starlette và Altair. web144pc lint, typecheck, Vitest 59/59, build và diff. depth144pc Edge 190/190 trên một worker, gồm mục lục 350 bài qua bàn phím, 144 bài sâu, 40 luồng, hai tệp từ FL và zoom 125%, 150%. Mã nguồn cả ba lượt 3e36b8582e1c46f2c88ecf362a6c283bf6916aa58bfe0361329b0ca4335ad902. Bảng chứng cứ thay các lượt gộp bằng depth144pc, không cộng dồn.

- I01 · Rà 10 đề, phân biệt âm chung với nốt treo, gốc với đáy, nhịp gõ với nhịp đổi hòa âm. Đã kiểm trọn ba luồng I01.05, I01.06 và I01.10. Ba bản đầu I02 đã soạn tách biệt, chưa tính vào tích hợp. backI0191 296/296, moduleI0191 13/13. Đã xem ảnh I01.10, build_py đủ 154 bài. 154 tích hợp, 43 kiểm luồng, 196 còn thiếu. Tiếp theo I02.01. Mã nguồn 8e17fef25254d83c5b98ed62c78da694885a7a8c14e87c326f06402795142538. Học liệu 3784ad93301c73a9c6a4e2d76de5fea308387b52b55098bc36edbd1e106f7f17.

- I02 · Rà 10 đề. Đã kiểm trọn I02.05 và I02.10, đo CC64 ở I02.06 bằng sự kiện thử. keysPedal91 trượt vì mở bảng trước khi khôi phục xong, keysRestore91 qua sau khi đợi đúng dữ liệu, không tăng timeout. Chưa thử bàn phím hay pedal thật. backI0291 353/353, moduleI0291 12/12. Đã xem ảnh I02.10, build_py đủ 164 bài. 164 tích hợp, 45 kiểm luồng, 186 còn thiếu. Tiếp theo I03.01. Mã nguồn 98e4b9f1ab48539683fe5c8d379bba3016492cd13658953360de67b97176b7b3. Học liệu a854c90d006816a19a76d4fab3174d3e0377a67d64d6d862c28a09dc1d6a5095.

- I02 · keysI0291b Edge 13/13 thay lượt moduleI0291 trong bảng, có trọn I02.06. Đã xem lại ảnh sau sửa hiển thị tên tệp và vị trí nút ghi nốt, thử tệp lỗi và khôi phục số đo. keysWeb164b lint, typecheck, Vitest 59, build và diff qua. 164 bài tích hợp, 46 luồng. Kế I03.01.

- I03 · Đọc lại 10 đề. So cùng lời của phiên khúc hai, phân biệt đường chuyển vai với tên đoạn và yêu cầu hai bản trọn để rà câu chuyện. Kiểm trọn I03.05, I03.06 và I03.10. backI0391 363/363, moduleI0391 13/13. Đã xem ảnh I03.10, build_py đủ 174 bài. 174 tích hợp, 49 kiểm luồng, 176 còn thiếu. Tiếp theo I04.01. Mã nguồn 9d293d6bea534b3f1d4406359daf975b67cfe8bcafd93ac2d810dd6413ffe6c7. Học liệu bc3d361a81790b7ef48545f5c2eac4c408f4d116d3d7de08b44324f8fe8c3825.

- I04 · Đối chiếu hướng dẫn thu ngoài của Image-Line và mic của Shure, rà 10 đề. Đã kiểm luồng I04.01, I04.05 và I04.10 có nhánh thiếu thiết bị, không xác nhận thu giọng thật hay đặt mic. backI0491 373/373, moduleI0491 13/13. Đã xem ảnh I04.10, build_py đủ 184 bài. 184 tích hợp, 52 kiểm luồng, 166 còn thiếu. Tiếp theo I05.01. Mã nguồn ae7882950d6c553a60024fa6de6c73ee6215450cecaefb568296e6401397531c. Học liệu f7a0e999273eeb1b12daeece275995cbfc542ccceec7e2457195afdef8a29355.

- I05 · Rà 10 đề, kiểm đủ I05.03, .06 và .10. Đã xem bảng phổ Welch hai mốc, kiểm đổi WAV xóa dòng cũ và mốc ngoài tệp không xóa bảng. webI0591 lỗi thiếu tham số info khi chụp ảnh, sửa xong webI0591b qua lint, kiểu, 59 Vitest, build và diff. Kết quả đo trên tín hiệu kiểm thử không thay nghiệm thu học viên. backI0591 385/385, moduleI0591 13/13. Đã xem ảnh I05.10, build_py đủ 194 bài. 194 tích hợp, 55 kiểm luồng, 156 còn thiếu. Tiếp theo I06.01. Mã nguồn e520f488d94e11227ce77dc9ec22544eb2b9e82e2d020c31b422aef91668991b. Học liệu 988a4f7dc391dd59bd8662479db6360c2e77fefdffb1af9e2194c664d0b202e0.

- I06 · Rà 10 đề, đối chiếu các trang COMP, đường gửi, delay và Automation Clip của Image-Line. Kiểm đủ I06.02, .05, .10. Kiểm lại tiêu đề bảng ba mốc tại I05.03 bằng webMarks91d và threeMarks91d 2/2, không còn tràn. backI0691 395/395, moduleI0691 13/13. Đã xem ảnh I06.10, build_py đủ 204 bài. 204 tích hợp, 58 kiểm luồng, 146 còn thiếu. Tiếp theo I07.01. Mã nguồn 3efb69c6afa68ac418d4002560d61d87e33ef0f018dc1dd3bf39180f5ada05b0. Học liệu 851c4f5be3f0656aee76c70a04b164b1456b636de2cee739c3a082617f0668a7.

- I07 · Rà 10 đề, kiểm đủ I07.01, .03, .07, .10. Lượt đầu backI0791 trượt 2/409 do vòng P02.06 đọc thêm I07.03 rồi quay về P02.06. Nối I07.01 và .03 với kỹ năng F05, giữ P02.06. Đã thử CSV từ phiên tám lượt, kiểm mốc và mở nháp. backI0791b 409/409, moduleI0791b 14/14. Đã xem ảnh I07.10, build_py đủ 214 bài. 214 tích hợp, 62 kiểm luồng, 136 còn thiếu. Tiếp theo I08.01. Mã nguồn eef4aaadca06fa365b99146aaf4ede6fdc451bac350539f035128b1c4d261165. Học liệu 24e31c658fda2646074bb881565dd5f76de14c0fc989bb316f90a6685753de86.

- I08 · Giữ bài chuẩn I08.10, rà đủ nhóm. Kiểm luồng I08.03, .05, .06, .09, .10. Đã tái hiện thiếu dữ liệu định dạng trước khi sửa, kiểm sổ cũ, WAV mono, stereo và đếm khung bằng 0. Đã xem ảnh I08.06. waveFormat91 qua lint, kiểu, 59 Vitest, build và diff. Chưa thử mở gói FLP thật. backI0891 419/419, moduleI0891 15/15. Đã xem ảnh I08.10, build_py đủ 223 bài. 223 tích hợp, 66 kiểm luồng, 127 còn thiếu. Tiếp theo A01.01. Mã nguồn db6f8891a5cad954effc2c79281f8898b4d1c4a7aba35f93804d61059e75b7be. Học liệu c331ff3e62e3d12fc8a6b2d487e559ef41c4d46611866397e3b5da7b18eac18d.

- Kiểm xuyên cấp sau I08 · py223lessons91 qua 3498 ca với 2 cảnh báo. depth223pc qua 295 ca Edge một worker, gồm khôi phục nháp, tự kiểm, zoom và hai WAV đã có từ FL Studio. Không bỏ qua ca nào. 223 bài tích hợp, 66 kiểm luồng. Mã nguồn Edge db6f8891a5cad954effc2c79281f8898b4d1c4a7aba35f93804d61059e75b7be.

- A01 · Rà 10 đề tái hòa âm, bổ sung 9 bài và giữ bài chuẩn. A01.06 và .08 tự chọn hướng đệm, điểm nhường, có lý do đổi dạng riêng và giữ nhãn cũ trong sổ v1. webCreative91 qua lint, kiểu, unit, build và diff. backA0191 429/429, moduleA0191 14/14. Đã xem ảnh A01.10, build_py đủ 232 bài. 232 tích hợp, 69 kiểm luồng, 118 còn thiếu. Tiếp theo A02.01. Mã nguồn 1b3bc60322c2fbecaca089b22a84733dd42729a78660d1580712e21f14c4d29e. Học liệu d98d15de1b66b4e664962019872e8e5114a7460cb531ba4cbbceeae258dac707.

- A02 · Rà hai đường chuyển và bản giữ tông. Từ ảnh phát hiện chỉ dẫn cũ hai phương án, sửa mục tiêu và tự kiểm, bảo toàn sổ v1. Kiểm lại đủ ba WAV, tệp trùng, cờ thiếu và bằng chứng vùng hát. webObjective91 qua đủ 5 bước. backA0291b 440/440, moduleA0291b 14/14. Đã xem ảnh A02.10, build_py đủ 242 bài. 242 tích hợp, 73 kiểm luồng, 108 còn thiếu. Tiếp theo A03.01. Mã nguồn a40972573ac4ff88aed6d0b375e4b1ab064a58bbd451f173fe847ee022cceae0. Học liệu 7ab0e0f0a712940863ed79d58668b9abbf3a8c9a022881ee0c91d6cd0d721497.

- A03 · Rà 10 đề groove, phép tính nhóm ba qua ô tám đơn vị, đổi tick sang ms, dấu chung và ba cảm giác qua ba cảnh. Gắn bảng MIDI tự chọn cho .01, .03, .08. Kiểm trọn .01, .02, .05, .07, .08, .10. backA0391 450/450, moduleA0391 16/16. Đã xem ảnh A03.10, build_py đủ 252 bài. 252 tích hợp, 79 kiểm luồng, 98 còn thiếu. Tiếp theo A04.01. Mã nguồn 095bfd0eb2ce3a192305f1b4418df796638fea648ec463193b6741d7f189272f. Học liệu bd37d5516f89ca899b7b649941c925ffea37e2972d73b52383accd4730f7053a.

- A04 · Rà 10 đề thiết kế âm thanh, kiểm thử riêng .02, .03, .04, .06, .07, .08, .10. Đối chiếu Mixer, đường xuất và WaveShaper. Gắn bảng phổ cho .04, .06, tách kiểm pha bằng tai khỏi số đo năng lượng dải. backA0491 460/460, moduleA0491 17/17. Đã xem ảnh A04.10, build_py đủ 262 bài. 262 tích hợp, 86 kiểm luồng, 88 còn thiếu. Tiếp theo A05.01. Mã nguồn dcb8541783f47b96e40bdf23f6388a739adf42795f2089ab999f765cd63ed3f1. Học liệu 4905c14014f51d3f85c282e00df32882d427b56b17e47d4810dc9174fea912f3.

- A05 · Rà 10 đề từ chỉ đạo tới sản phẩm cho lead, kiểm trọn .01, .02, .04, .05, .06, .08, .10. Tách thanh điệu, ngữ điệu và chuyển âm tiết, ghi hạn chế khi dùng tiếng thay. Bảng MIDI .04 và phổ .06, .07 tùy chọn. backA0591 470/470, moduleA0591 17/17. Đã xem ảnh A05.10, build_py đủ 272 bài. 272 tích hợp, 93 kiểm luồng, 78 còn thiếu. Tiếp theo A06.01. Mã nguồn 577b60a8bffacd539de3bd12324ca2a0d14f40ef9506d32e65e0953acbe7d97f. Học liệu 6d50d2e3472274e9216a0f42c95b514c38c3745446d7b56653892717e0a6f4b4.

- A06 · Giữ đúng bài chuẩn .05, rà đủ 10 đề. Kiểm .06 bằng tín hiệu cùng và đảo cực, mức −12 dB, nhớ mốc, trả gốc, từ mono sang stereo. Ảnh .06 đã hiện tên tệp trong phiên. webPicker91 qua lint, kiểu, 64 Vitest, build và diff. Đề .10 so ba cách sửa với gốc. backA0691 479/479, moduleA0691 17/17. Đã xem ảnh A06.10, build_py đủ 281 bài. 281 tích hợp, 99 kiểm luồng, 69 còn thiếu. Tiếp theo A07.01. Mã nguồn ea02f656cbf146c7b1ca735e2ac5cc6af07b51f38b7bdb9eea62371965370a0f. Học liệu 491acdb09a19f906ff2f16d50e7a17561709c80187af3e9ae5306f3061870b4e.

- A07 · Lượt backA0791 trượt 1/490 do chuyển bài tìm lỗi duy nhất sang sáng tạo. Giữ A07.09 tìm lỗi, viết lại đề mở A07.05 và kiểm đủ năm dạng. Bảng đo phân biệt đoạn với cả tệp, nội suy 4× chưa xác minh dBTP. Kiểm tám luồng gồm lưu số đo và phục hồi. backA0791b 490/490, moduleA0791b 18/18. Đã xem ảnh A07.10, build_py đủ 291 bài. 291 tích hợp, 107 kiểm luồng, 59 còn thiếu. Tiếp theo A08.01. Mã nguồn 76c2bd3e99fbd6b98fb10734a7c77659573838d8a528c1ef12fee4ef70a97162. Học liệu 8c0e509f998d72103f5a95cf0684cb2f6b973e3f19395382beaa9c67de6a637b.

- A08 · Rà 10 đề đổi phong cách, nghe chéo và bảo vệ câu. Hồ sơ ba dự án có hai hướng riêng mỗi đề, chặn hướng trùng, lưu rồi mở sau restart. Cấp 4 đạt 24/80 đề tự sáng tạo. backA0891 501/501, moduleA0891 16/16. Đã xem ảnh A08.10, build_py đủ 301 bài. 301 tích hợp, 113 kiểm luồng, 49 còn thiếu. Tiếp theo R01.01. Mã nguồn 0271b7ede554846a29eb67f4fdd0568a784c96015fe90588e063cea241f19645. Học liệu 0da577bd2c81825b66bd5242e6a7f382996b899c80d1989f6b3bbaff9064d733.

- R01 · Rà 10 đề nhận brief, thời gian thực, nguồn, câu cần hỏi và kiểm hai hướng. Cả 10 ID qua luồng nộp, kiểm và mở lại. backR0191 511/511, moduleR0191 20/20. Đã xem ảnh R01.10, build_py đủ 311 bài. 311 tích hợp, 123 kiểm luồng, 39 còn thiếu. Tiếp theo R02.01. Mã nguồn 54cda533184b1c4b40fc633ba3b1a4d1cdbfe793c4ea1190338ad3d79c072fcf. Học liệu 6460a542426ca6a4caef2e73f31923914f713c8b700b89bd6c8fe4dc0de12295.

- R02 · Rà 10 đề làm việc với nghệ sĩ, sửa thiếu dạng biến đổi ở R02.08, thiết kế hai đường nghe ở R02.03. Ghi hình thức tham gia từng lượt và thử không tự dùng lại lựa chọn cũ. backR0291 521/521, moduleR0291 20/20. Đã xem ảnh R02.10, build_py đủ 321 bài. 321 tích hợp, 133 kiểm luồng, 29 còn thiếu. Tiếp theo R03.01. Mã nguồn e2cf224d11d19de256861ab9d9a880ae3f3c5e1ce2a7659f253f396b6002d60d. Học liệu 064fc1811391ee0936f8d30afa5865cc4cef4a33a685727233e482d676b6994d.

- R03 · Rà 10 đề phản hồi. Kiểm tám lượt ABX với CSV, đo mức cùng vùng, nộp A/B mới hiện đề sửa, đổi A bỏ C cũ và mở lại đúng cặp sau khởi động. backR0391 533/533, moduleR0391 20/20. Đã xem ảnh R03.10, build_py đủ 331 bài. 331 tích hợp, 143 kiểm luồng, 19 còn thiếu. Tiếp theo R04.01. Mã nguồn ba25b2a323bf3558ba7a0e38b32ad68ded3576085bdf4de33fd1223c6c7b0839. Học liệu 2ee117661911d0b3d970309e7480c8dd79a7a0909434f8721cabbf44bd1a1553.

- R04 · Rà 10 đề bàn giao, thử hai thư mục cục bộ. Edge lần đầu 16/20, trượt 2 ca mở bảng trước khi sổ nạp xong và 2 ca nhầm ô chọn thư mục với nộp âm thanh. Đợi kết quả khôi phục, kiểm duy nhất trường thư mục và không có audio. Chọn thư mục tiếng Việt, sổ chỉ lưu số lượng. webManifest91b qua 68 Vitest, lint, kiểu, build và diff. backR0491b 543/543, moduleR0491b 20/20. Đã xem ảnh R04.10, build_py đủ 341 bài. 341 tích hợp, 153 kiểm luồng, 9 còn thiếu. Tiếp theo R05.01. Mã nguồn 19657579fbb670f36fedcd3f2f0f65c31fb9f4bfaf9350ffcbef702eff5abcdb. Học liệu 5f43dbc747a9b5fb7d57b631332a0e5b60024f8e1d3596cccce00aa5e4396a63.

- R05 · Rà 9 bài mới và bài chuẩn R05.10, đủ 35 học phần, 65 liên kết cũ. Xem cả ảnh hồ sơ EP sau khi nhận đề thay đổi. Cấp 5 đạt 20/50 bài sáng tạo. backR0591 552/552, moduleR0591 20/20. Đã xem ảnh R05.10, build_py đủ 350 bài. 350 tích hợp, 162 kiểm luồng, 0 còn thiếu. Tiếp theo kiểm xuyên cấp. Mã nguồn 8e0f5a1a36bf9be9c59a1bdc59a8fe250c804715c6c2c14a0aaeb88fe2fbb0dd. Học liệu 599c6a1a486fe3ae733653b6dc1afcfaba28b234352086c829b5a52d9bef1252.

## Kiểm xuyên cấp trên cùng bản 9.1

Các phép đo sau dùng bản mã `11c6fbbdfe554bb75c55dae2ecc2a4a847bd85469a87b64122a33be62115df16` ngày 25/12/2026. Biên nhận nội bộ nằm trong `.local-grading/road40/zero`. Đây là dữ liệu QA, không nhập vào sổ thật.

- **Sổ dự án**. Lượt đầu chain350pc chặn cả cặp socket nội bộ mà asyncio dùng khi khởi động trên Windows, nên dừng trước yêu cầu đầu tiên. Lượt chain350pcb chỉ cho phép kết nối từ chính hàm socketpair của thư viện chuẩn tới 127.0.0.1. Bỏ biến tắt model. Chặn các lần gọi socket.connect khác trong phép thử FastAPI. Lưu nháp, nộp, tự kiểm trên Z01.08 → Z02.10 → F05.10 → P07.10 → I08.10 → A01.10 → A08.10 → R02.10 → R03.10 → R05.10 với cùng mã sản phẩm. Kiểm thiếu hồ sơ hoặc C bị từ chối, lưu lại cùng yêu cầu không nhân đôi, ghi khác từ tab cũ trả 409. Dùng cùng mã sản phẩm cho một nháp ở dự án khác và kiểm hồ sơ khác rỗng. SQLite kiểm toàn vẹn, đọc lại đúng 30 và 1 bản ghi sau khởi động và ở hai bản sao riêng. Chỉ dùng siêu dữ liệu thử từ sample trong tests/test_depth91.py, không tạo nhạc. Đó là kiểm tra đường đi của dữ liệu, chưa thử trên bản Windows mới cài hay chứng minh có sản phẩm của học viên.
- **Mục lục**. Dựng lại catalog sau khi bỏ cache catalog 25 lần trong một tiến trình trung bình 100,48 ms, tăng so với 4,84 ms trước nâng cấp vì đọc và kiểm tra 350 tệp. Catalog được giữ trong bộ nhớ sau lần dựng đầu tiên. Soạn lại mục lục phía trình duyệt giảm JSON từ 314.486 byte trước nâng cấp xuống 95.539 byte (giảm 69,6%). API tương thích /self/units hiện trả 329.633 byte. Trung vị 10 lần GET bằng TestClient khi đã có catalog là 3,00 ms cho /self/index và 5,32 ms cho /self/units. Z01.08, A08.10 và R05.10 tải riêng lần lượt 9.034, 8.353 và 10.052 byte, trung vị 1,66, 1,79 và 1,52 ms. Đang chạy kiểm thử khác trên cùng PC. Số này không đo thời gian vẽ trang, mạng hoặc hiệu năng trên máy khác.
- **Rà học liệu**. 786 liên kết cần thao tác, 44 nên biết, 2 đọc thêm. 173 bài có hai nhánh chẩn đoán, 168 có ba, 7 có bốn và 2 có năm. Mọi bài .10 có ít nhất ba nhánh. 70 bài không nhận WAV, 159 tùy chọn, 1 thí nghiệm, 26 cần một bản, 89 cần cặp, 3 cần bộ ba và 2 cần cặp trước rồi mới sửa C. Quy định này áp dụng cho lượt chính v91. Giữ điều kiện v1 khi đọc lịch sử.
- **So lời bài**. Ngoài pytest, đối chiếu chéo 3.500 đoạn ở mười trường dự đoán, ví dụ, đề chính, đề ôn hai mốc, ghi chú rà, ngoại lệ, biến thể, điểm kiểm và đối chiếu. Bỏ ID, số, từ chung và tên thể loại, so cosine trên tập cặp từ liền kề với ít nhất ba cặp chung. Không cặp nào đạt 0,55. Đã đọc tám cặp gần nhất, cao nhất 0,355. Trong F01.03 phần luyện đổi cách chia trở thành đề tự phát hiện chỗ mất phách, F03.01 yêu cầu chứng minh bằng cách bỏ nốt và mở lại. P04.05 xét trọng âm và cách phát, A03.07 xét trọng âm và độ rõ cả từ. Những chỗ dùng lại từ vựng không thay cho thẩm định chuyên môn. Xem ghi chú riêng từng ID trong progress.tsv.

## Lượt trước khi chốt

Lượt depth350pc kết thúc với 705 qua, 1 trượt, 0 bỏ qua. Ở F02.06, tìm theo một phần nhãn “Độ chắc chắn” trúng cả ô ghi mốc và danh sách chọn. Đã sửa kiểm thử theo vai trò combobox và tên chính xác, kiểm cả giá trị tùy loại bài. Không đổi nhãn của học viên. Lượt lọc fixLabels91 bị npm.cmd trên Windows diễn giải dấu gạch đứng thành đường ống, chưa khởi chạy ca nào. Dùng lớp ký tự cho fixLabels91b, 18/18 qua. Không cộng các lượt này vào tổng.

Sau rà, bài luyện F01.03 thêm tình huống đếm thầm rồi vào lại để phân biệt vấp phát âm với mất phách. F03.01 đổi âm vực để kiểm nguyên nhân nghe đục. Không đổi đề và tiêu chí. Đã so lại 3.500 đoạn và đọc lại các cặp gần nhất, cao nhất 0,337. Phép thử sổ xuyên sáu cấp đã có trong tests/test_depth91.py, chặn socket.connect trong lúc gửi và đọc yêu cầu sau khi vòng lặp Windows tạo cặp socket nội bộ. Lượt chainreg91 qua 391 ca.

## Chạy lại kiểm thử bản 350 bài

Dùng PowerShell từ gốc dự án và một nhãn mới, tránh trùng thư mục kết quả. Xem phần môi trường ở trên cho hai thư mục thử có sẵn trên máy. Hai tệp xuất từ FL dùng để kiểm phân biệt có tín hiệu với im lặng. Không công bố chúng. Máy khác cần hai bản xuất hợp lệ theo frontend/e2e/independent.spec.ts để chạy đúng phạm vi. Gói wheel chỉ kiểm phần Python và tài nguyên học, chưa phải bộ cài Windows độc lập.

~~~powershell
$py = ".\.venv\Scripts\python.exe"
$env:DAW_DISABLE_LOCAL_MODEL = "1"
$env:DAW_RETRIEVAL = "fts"
$env:PC_WORKERS = "1"
& $py -m tools.road40 zero web350pcb web,diff
& $py -m tools.road40 zero py350lessons91b python
& $py -c "from api.contracts import models; from pathlib import Path; assert models() == Path('frontend/src/models.ts').read_text('utf8')"
$oldPath = $env:PYTHONPATH
$env:PYTHONPATH = (Resolve-Path ".local-grading/pack-tools91/vendor").Path
& $py -m tools.road40 zero install350pcb probe tools.pack91 --wheel
$env:PYTHONPATH = $oldPath
& $py -m tools.road40 zero fixLabels91b edge depth91 -g "F0[123][.]0[136]"
& $py -m tools.road40 zero depth350pcb edge depth91 independent selfstudy zoom-pc
if ($LASTEXITCODE -eq 0) { & $py -m tools.depth91 depth350pcb }
git diff --check
~~~

Ở lần chuẩn bị đầu cần có wheel 0.45.1 trong thư mục vendor trên. Có thể chuẩn bị riêng bằng `& $py -m pip install --target .local-grading/pack-tools91/vendor --no-deps wheel==0.45.1` trước khi ngắt mạng. Phép cài thử gói học dùng pip với --no-index và --no-deps trong thư mục tạm. Đối chiếu 350 tệp và ba TSV với nguồn. Các cảnh báo setuptools về cấu hình và setup.py không chứng minh gói đã cài trên Windows sạch.

## Bản đã kiểm ngày 25/12/2026

[Biên nhận rút gọn của bốn lần chạy](checks.json) giữ tên thư mục, mã thoát, số ca, thời gian và SHA-256 của từng nhật ký. Mã nguồn theo tools.road40 là `4bb05670647f6bf7d5be04ca5417f875ad6b6b57cd4281b6716d2bc55bdf6740`. SHA-256 khi ghép byte của 350 JSON theo ID là `225226ce835af6eddbf3c104d44bd2642a1bef97c45683c52257b32dbb4d8386`. Đối chiếu riêng pyproject.toml. Các tài liệu tiến độ không thuộc mã nguồn tính bởi công cụ.

| Phạm vi | Qua | Trượt | Bỏ qua | Ghi nhận |
|---|---:|---:|---:|---|
| py350lessons91b · pytest | 3.632 | 0 | 0 | 526,45 giây. Hai cảnh báo ngừng hỗ trợ từ Starlette và Altair. |
| web350pcb · Vitest | 68 | 0 | 0 | Lint, typecheck, build và diff đều qua. Kiểu API khớp models.ts. |
| depth350pcb · Edge PC | 706 | 0 | 0 | 3.401 giây kể cả thời gian gọi lệnh. Một worker, chạy ẩn, tắt GPU. |
| install350pcb · cài thử | 1 | 0 | 0 | Wheel cài tạm, so nội dung 350 JSON và ba TSV. |

Lượt Edge trên gồm 350 ca mở và khôi phục nháp, 346 ca nộp và tự kiểm có mở đề ôn, thêm bốn luồng riêng cho Z01.08, P02.06, A01.10 và R05.10. Sáu ca còn lại kiểm điều hướng và khôi phục trợ giúp, phản hồi đến muộn, hai WAV đã xuất từ FL Studio, mục lục qua bàn phím và hai mức zoom. Kiểm 1366×768 và cửa sổ 1920×1080 ở 125% và 150%. Đã xem lại ảnh F02.06 và Z01.08 ở lượt cuối. Cảnh báo thời gian của Playwright tập trung ở tệp chạy 696 ca tuần tự. Bảng progress.tsv chỉ dùng depth350pcb cho hai cột Edge, đã so tập mã của từng cột với toàn bộ giáo trình.

Kiểm ngoại tuyến bằng cách ngăn truy cập ngoài ứng dụng cục bộ và quan sát yêu cầu trong các ca tự học, thử chặn kết nối từ máy chủ khi bỏ biến tắt model, dùng sổ và hồ sơ trình duyệt tạm. Đã thử bản nháp v1, ghi từ hai tab, khôi phục sổ và mở lại máy chủ. Đây là kiểm soát trong môi trường thử. Chưa kiểm trên Windows mới cài hay rút mạng vật lý. Mốc 48 giờ và 7 ngày được kiểm bằng thời gian thử. Chưa có kết quả ghi nhớ thực tế.

## Bước tiếp theo

Không còn ID thiếu ở cột nội dung, tích hợp hay luồng phần mềm. Bắt đầu thử vận hành bằng Z01.08 theo [phiếu PC](../TRIAL.md), tiếp đến F04.02, P02.06, I08.10, A06.05, R05.10 và A01.10 trên bản sao. Ghi phiên bản FL Studio, thiết bị, thao tác, kết quả, cách phục hồi và tham chiếu biên bản theo đúng mã bài. Không ghi dữ liệu QA vào các cột nghiệm thu thực tế.

Còn thiếu thử trực tiếp FL Studio theo từng bài, micro và đường thu thật ở F05.01, mức trầm, stereo và mono theo thiết bị, cấu hình plugin thực ở A06.05, các sản phẩm tự làm của người học, đánh giá giáo viên và thử sau khoảng chờ thật. Không thu thập dữ liệu cá nhân. Có thể tiếp tục bằng phương án dùng tệp cục bộ, thao tác chuột, quan sát và ghi giới hạn theo từng bài.
