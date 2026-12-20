# DAW Learning 2.1 · Thiết kế phòng học âm nhạc

## Lệnh cho Codex

Hãy trực tiếp thiết kế, lập trình và kiểm thử giao diện DAW Learning 2.1 trong repository đang mở. Làm việc như một product designer kiêm frontend engineer có kinh nghiệm thiết kế công cụ âm thanh. Đọc hết yêu cầu này, kiểm tra hiện trạng rồi bắt tay vào code ngay. Tự chạy ứng dụng, xem ảnh chụp, sửa những điểm chưa đạt và kiểm thử lại qua từng giai đoạn.

**Ý đồ thiết kế** — Tôi muốn cảm giác đang ngồi trước bàn làm nhạc trong một studio yên tĩnh. Giao diện hiện đại, màu xanh đêm dịu, chữ sáng vừa phải, lưới căn thẳng, nút bấm có chiều sâu nhẹ. Khi chưa phát nhạc, màn hình tĩnh. Khi phát, mắt tôi tự hướng tới vị trí đang nghe. Khi làm sai, tôi biết ngay nên nghe đoạn nào và sửa ở đâu.

Tôi là người mới học FL Studio, chủ yếu dùng laptop Windows và thích R&B, Trap, Pop hiện đại, Ballad. Viết tiếng Việt tự nhiên, giữ thuật ngữ âm nhạc quen thuộc và giải thích ngắn ngay tại thao tác đầu tiên. Ví dụ “Clap là tiếng vỗ tay. Hãy nghe xem tiếng thứ hai có rơi đúng phách 4 không.”

## 1. Quyết định thiết kế cần giữ

Nếu có ảnh đính kèm tên `image(20261219-094759).webp`, dùng ảnh đó làm chuẩn bố cục của màn **Luyện tập hằng ngày**. Nếu không thấy ảnh, làm theo mô tả dưới đây và tiếp tục triển khai. Không lấy chữ, số XP, tên người dùng, nhãn phiên bản hoặc dữ liệu minh họa trong ảnh làm dữ liệu thật.

**Giữ nguyên sáu khu vực sau trên cùng màn hình luyện tập desktop.** Không thay chúng bằng sáu đường dẫn, sáu tab, carousel hoặc các thẻ phải bấm mở. Giữ đúng quan hệ vị trí. Làm dịu khung bao và màu của vùng phụ để dành sự chú ý cho bài đang thực hiện.

| Khu vực | Vị trí như ảnh | Thông tin nhìn thấy ngay |
| --- | --- | --- |
| Waveform | Trung tâm phía trên, chiếm diện tích lớn nhất | Hai dải sóng A/B, mốc thời gian, vạch phát và điều khiển nghe |
| EQ Analyzer | Dưới Waveform, bên trái | Đồ thị tần số, điểm điều khiển, Hz, dB và Q |
| Drum Pad | Dưới Waveform, bên phải | 12 pad, tempo, swing, Tap Tempo |
| AI Coach | Cột phải, trên cùng | Biểu tượng tai nghe hoặc robot, một gợi ý theo bài, thao tác nghe lại |
| Skill Mastery | Cột phải, ở giữa | Kỹ năng đang luyện, bằng chứng tiến bộ và huy hiệu |
| Daily Quests | Cột phải, bên dưới | Tối đa 3 việc hôm nay, tiến độ và trạng thái hoàn thành |

### Khung giao diện

- **Thanh trên** cao khoảng 64–72 px. Trái là biểu tượng sóng và DAW Learning với nhãn 2.1 nhỏ. Giữa là tên chương, bài hiện tại và tiến độ thật. Phải là chuỗi ngày, XP và hồ sơ. Dùng biểu tượng nét mảnh đồng bộ, chữ số thẳng hàng, không gắn viền sáng cho từng chỉ số. Khi thiếu chỗ, rút ngắn thông tin phụ.
- **Thanh trái** rộng 196–216 px. Giữ 5 khu vực Hôm nay, Học tập, Luyện tập, Studio, Tiến độ. Dưới khu vực đang chọn có thể hiện liên kết con như Luyện tai, Nhịp và groove, Piano Roll, So sánh ABX. Vùng đang chọn có nền tím xám và dấu nhấn nhỏ. Cuối thanh hiển thị mục tiêu thời gian nếu người học đã đặt.
- **Trung tâm** co giãn theo chiều ngang. Đầu bảng là tiêu đề bài và độ khó. Tiếp theo là waveform, bộ phát, chọn nguồn nghe, câu hỏi và cách trả lời. Dưới cùng là EQ và Drum Pad chia đều. Không đặt banner quảng cáo hoặc minh họa lớn phía trên bài.
- **Cột phải** rộng khoảng 264–304 px. AI Coach nổi bật nhất trong cột này, sau đó là Skill Mastery và Daily Quests. Bỏ bảng xếp hạng giả. Nếu còn chỗ, có thể hiển thị xu hướng tiến bộ cá nhân có dữ liệu.
- Căn hai mép trên của Waveform và AI Coach. Dùng khoảng cách giữa khối 14–18 px, đệm trong 16–22 px, bo góc 12–16 px. Các hàng dữ liệu nhỏ dùng khoảng cách 8–12 px. Chỉ dùng một lớp nền cho mỗi nhóm chức năng.
- Tại 1440 × 900, hiển thị đủ 6 khu vực trong khung nhìn đầu với zoom 100%. Tại 1366 × 768, vẫn thấy tên và nội dung chính của cả 6 khu vực, ưu tiên hiển thị trọn điều khiển phát và trả lời. Có thể thu thanh trái thành cột icon trước khi giảm cỡ chữ. Không ép mọi nội dung vào một màn hình bằng cách thu nhỏ toàn trang.

## 2. Bảng màu dịu và hiện đại

Tạo token dùng chung trong CSS. Áp dụng nhất quán cho React, SVG và canvas. Dùng bảng màu dưới đây làm điểm khởi đầu và chỉ tinh chỉnh qua ảnh chụp cùng kiểm tra độ tương phản.

```css
:root {
  color-scheme: dark;
  --bg:          #111824;
  --sidebar:     #151E2B;
  --panel:       #1A2330;
  --raised:      #242F40;
  --divider:     #344153;
  --control:     #74849C;
  --text:        #EBEFF6;
  --secondary:   #B5C0D0;
  --muted:       #9FADC1;
  --lavender:    #B8A7E0;
  --wave-a:      #88BDCB;
  --wave-b:      #B8A7E0;
  --action:      #E9B18D;
  --success:     #90C9B0;
  --reward:      #E2BF86;
  --error:       #E6A5A5;
  --on-accent:   #111824;
}
```

| Vai trò | Cách dùng |
| --- | --- |
| Xanh đêm, xanh xám | Phủ phần lớn màn hình. Phân lớp bằng độ sáng và khoảng cách |
| Lavender | Bài đang học, lựa chọn hiện tại, thanh tiến độ và focus |
| Cyan trầm | Sóng A, đường tín hiệu hoặc giá trị đang nghe |
| Đào ấm | Một hành động chính tại mỗi bước. Ví dụ “Nghe mẫu”, sau đó “Kiểm tra bài” |
| Xanh bạc hà | Lưu thành công hoặc đạt mục tiêu, đi cùng chữ và biểu tượng |
| Vàng cát | XP và huy hiệu cỡ nhỏ. Không dùng nền vàng lớn |
| Hồng đất | Báo lỗi có thể sửa, kèm nguyên nhân và thao tác tiếp theo |

- Giảm độ bão hòa của màu trang trí, giữ độ tương phản của chữ. Nút nền đào hoặc lavender dùng chữ xanh đêm. Không phủ opacity lên toàn bộ panel. Đường phân cách nhẹ chỉ dùng để trang trí. Dùng viền rõ hơn nếu cần nhận diện vùng nhập hoặc nút bấm.
- Chỉ cho phép ánh sáng khuếch tán rất nhẹ ở điều khiển đang tác động. Không viền neon quanh mọi thẻ, không gradient cầu vồng, không chữ phát sáng, không nền hạt chuyển động hoặc hiệu ứng thở liên tục. Có thể dùng một dải chuyển sắc xanh xám sang tím xám rất mờ trong AI Coach.
- Dùng Be Vietnam Pro đang có trong repo, phục vụ cục bộ. Tiêu đề trang 26–32 px, tiêu đề khối 17–20 px, nội dung 16 px, nhãn điều khiển 14–16 px, thông tin phụ 12–13 px. Dùng tabular numbers cho BPM, thời gian, Hz, dB và XP. Kiểm tra dấu tiếng Việt ở mọi trọng lượng chữ. Tránh viết hoa cả câu.
- Dùng icon từ lucide-react đã có. Ưu tiên nhãn chữ cho thao tác quan trọng. Dùng chuyển động 120–200 ms khi đổi trạng thái. Hỗ trợ giảm chuyển động. Khi phát chỉ cập nhật những thứ phục vụ nghe và chỉnh sửa. Khi dừng, không để meter hay waveform giả tiếp tục chạy.
- Đảm bảo tương phản chữ thường tối thiểu 4,5:1, thông tin đồ họa và đường biên cần thiết tối thiểu 3:1. Kiểm tra trạng thái mặc định, hover, đang chọn, focus và báo lỗi. Không dùng màu làm dấu hiệu duy nhất.

## 3. Hành vi của 6 khu vực

### Waveform và bài nghe ABX

Tạo màn luyện tập mẫu “Nhận biết thay đổi EQ”. Có một đoạn âm thanh cục bộ dùng được ngay và tùy chọn chọn nguồn riêng nếu luồng hiện tại hỗ trợ. Khi không có dữ liệu, hiển thị lời mời sử dụng mẫu thay cho waveform giả.

- Hiển thị 2 dải sóng A và B căn cùng thời gian, vị trí phát đọc được, điểm đầu/cuối đoạn lặp, thời lượng và âm lượng. Điều khiển nghe A, B, X phải tách biệt với nút nộp đáp án “X giống A” và “X giống B”. Đánh dấu nguồn đang phát bằng nhãn, biểu tượng và trạng thái nhấn.
- Bấm đổi A/B/X không nhảy về đầu đoạn. Chặn phát chồng, xử lý dừng khi rời trang, không tự phát âm. X được cố định trong một lượt. Không thay X khi phát lại. Cân mức khi mục tiêu là nhận biết EQ. Nếu thay đổi tốc độ, phải áp dụng nhất quán cho mọi nguồn.
- Trong **kiểm tra mù**, không để tên tệp, waveform X, điểm EQ, màu lựa chọn, nhãn trợ năng, gợi ý Coach hoặc trạng thái nhiệm vụ tiết lộ đáp án. Giữ hai dải tham chiếu A/B. Khi phát X dùng vạch thời gian trung tính. Không cho sửa tín hiệu tham chiếu giữa lượt. Nút xem lời giải sớm phải kết thúc lượt dưới dạng tự học và không cấp XP.
- Sau khi trả lời, cho nghe lại và giải thích bằng dữ liệu thật. Nếu ví dụ thực sự đã giảm 3,5 dB ở 2,5 kHz, cho xem điểm thay đổi và nghe bypass. Không dùng con số minh họa cho mọi tệp. Phân biệt EQ áp dụng trong mẫu với suy đoán từ phổ.

### EQ Analyzer

- Trục tần số logarit, từ 20 Hz đến giới hạn thấp hơn giữa 20 kHz và nửa tần số lấy mẫu. Có mốc tần số dễ đọc và đơn vị dB đúng loại. Phân biệt phổ tín hiệu với đường đáp ứng EQ. Dùng dữ liệu phân tích có sẵn cho phổ, tính đường đáp ứng từ bộ lọc thực.
- Trong chế độ khám phá, cho chỉnh tần số, gain, Q bằng kéo, bàn phím hoặc nhập số, nghe bypass và hoàn tác. Đồng bộ đồ thị với âm thanh. Giữ nguyên nguồn gốc và có “Đặt lại”.
- Khi làm ABX mù, vùng EQ vẫn hiện cùng kích thước. Hiển thị phổ tham chiếu trung tính và nhãn “Mở chỉnh EQ sau khi trả lời”. Không để người dùng suy ra X từ chuyển động đồ thị.

### Drum Pad

Giữ lưới 2 × 6 trên desktop với 12 pad có âm thanh cục bộ phân biệt được. Dùng Kick, Snare, Clap, Closed Hat, Open Hat, Perc và các biến thể phù hợp. Giữ nhãn Tempo, Swing và Tap Tempo. Cho người học bấm thử, gõ bằng bàn phím nếu không nhập văn bản, điều chỉnh nhịp và mở bộ tạo beat 16 bước hiện có. Swing tác động vào phát nhịp tuần tự, không tạo độ trễ khi gõ pad trực tiếp. Khi thử pad trong bài nghe, tạm dừng mẫu ABX, giữ vị trí và lượt hiện tại. Không chèn âm pad vào tín hiệu đang được chấm.

### AI Coach

Giữ tên, biểu tượng và vị trí như ảnh. Khi chưa kết nối mô hình, ghi rõ “Gợi ý theo bài” hoặc “Hướng dẫn cục bộ”. Dùng phản hồi dựa trên dữ liệu và quy tắc sẵn có. Không hiển thị trạng thái AI đang nghe hoặc đang hoạt động nếu điều đó không đúng. Mỗi lần chỉ đưa một nhận xét ngắn và một hành động cụ thể như “Nghe lại phách 4”. Trước lúc nộp ABX chỉ hướng dẫn cách nghe. Sau khi nộp mới giải thích. Giữ lịch sử nếu hệ thống hiện có hỗ trợ. Không thêm AI mới trong đợt này.

### Skill Mastery

Hiển thị kỹ năng liên quan trực tiếp đến bài, tiến độ có mẫu số và tiêu chí. Phân biệt số lần luyện, số lượt đúng, số bước tự đánh dấu và minh chứng thành thạo. Dùng dữ liệu thật từ lịch sử và hệ thống thành tích. Không suy ra giỏi EQ vì có nhiều XP. Nếu chưa đủ dữ liệu, ghi “Cần thêm lượt luyện” kèm bước có thể thực hiện. Không tạo phần trăm hoặc huy hiệu giả.

### Daily Quests

Tối đa 3 nhiệm vụ phù hợp với bài và lịch ôn, chẳng hạn “Hoàn thành 3 lượt ABX”, “Sửa đúng vị trí clap” hoặc “Ôn một bài đến hạn”. Mỗi dòng có trạng thái, số đã làm và lối mở đúng bài. Chỉ hiển thị phần thưởng khi có quy tắc thật. Tái dùng giao dịch và cơ chế chống ghi trùng của backend. Không thưởng lại khi refresh, nhấn kép hoặc mở hai tab. Tính ngày theo UTC+7. Không ghi phút luyện tập chỉ vì người học mở trang.

## 4. Áp dụng thiết kế cho các khu vực còn lại

Giữ phong cách chung. Màn Luyện tập hằng ngày là bố cục tham chiếu có đủ sáu khu vực. Những trang khác dùng cùng bộ thành phần và điều chỉnh theo tác vụ.

- **Hôm nay** — Thay khối bìa cao quá nửa màn hình laptop bằng thẻ bài chính khoảng 240–290 px tại 1366 × 768. Đặt tiêu đề vừa phải, ảnh nhạc cụ hoặc waveform có ý nghĩa, thời lượng, bước đang làm, “Học tiếp” và “Nghe mẫu”. Đưa thử thách ngắn và mục tiêu tuần lên gần đầu trang. Hạ độ nổi bật của nút ghi phút thủ công.
- **Học tập** — Chia hành trình thành chương, hiện mục tiêu, lý do gợi ý, bài nền, vị trí hiện tại, bài đến hạn và lựa chọn tiếp theo. Dùng quan hệ tiên quyết thật. Đưa tìm kiếm, giáo trình CSV và phần nâng cao về đúng ngữ cảnh. Giữ khả năng xem toàn bộ danh sách.
- **Bài học** — Lấy nghe và thực hành làm trung tâm. Duy trì nhịp “Nghe → Làm → So sánh → Sửa → Kết quả”. Chỉ hiện một hành động chính ở mỗi bước. Khi sai, nói rõ lỗi và cho nghe lại. Khi đạt, nêu điều vừa tiến bộ, cho so sánh, ôn lại hoặc sang bài phù hợp.
- **Studio** — Đưa transport, PAT/SONG, BPM, pattern, lưới, Piano Roll và Playlist lên trước. Gom các liên kết phân tích, dự án và xuất tệp vào thanh công cụ có nhãn. Không để một danh sách liên kết đẩy vùng thực hành xuống dưới màn hình đầu.
- **Tiến độ** — Ưu tiên biểu đồ và lịch sử cá nhân có giá trị học tập. Cho xem mình vừa cải thiện kỹ năng nào, còn vướng ở đâu và hôm nay nên ôn gì. Không dùng dữ liệu xếp hạng cộng đồng giả.

### Hai lỗi ở bản 2.0 phải kiểm tra và sửa nếu còn

1. Ở mốc 86fd3c8, nút chính trong `frontend/src/App.tsx` luôn tới `/practice/clap`. Sau khi người học sửa đúng clap, trang chủ vẫn ghi “Học tiếp” cho bài đã đạt. Dùng trạng thái bài dở thực tế, kết quả gần nhất, lịch ôn và gợi ý hiện hành để chọn hành động. Bài đạt rồi chỉ hiện “Ôn lại” khi phù hợp. Nếu gợi ý dẫn tới groove, không để nút chính ở groove lại đưa về bài clap vừa đạt. Khi hết bài, cho chọn bài tự luyện. Kiểm tra cả refresh và khởi động lại.
2. Ở màn rộng 390 px, tên hàng Kick và Clap biến mất khi cuộn ngang. Kiểm tra quy tắc `.lane small` trong `frontend/src/style.css` và cấu trúc lưới. Cố định cột tên theo chiều ngang, không che nốt. Bảo đảm thanh điều hướng dưới không phủ nút “Kiểm tra bài”, trạng thái lưu hoặc kết quả. Kiểm tra cả bàn phím ảo và vùng an toàn màn hình.

## 5. Responsive và khả năng tập trung

- Từ 1280 px, ưu tiên bố cục ba cột. Từ 1024 đến 1279 px, thu gọn sidebar trước, giữ khu vực nghe rộng. Ở tablet, chuyển cột phụ xuống dưới nếu cần. Tại 390 px, dùng một cột theo thứ tự Waveform, AI Coach, EQ Analyzer, Drum Pad, Skill Mastery, Daily Quests. Giữ đủ sáu phần trên cùng trang bằng cuộn dọc. Pad có thể chuyển sang 3 × 4. Không buộc người học vuốt ngang toàn trang.
- Vùng chạm chính tối thiểu khoảng 44 px. Hỗ trợ bàn phím, trạng thái focus, tên điều khiển khả dụng cho trình đọc màn hình và zoom 200%. Khi tăng cỡ chữ, cho phép trang cao lên thay vì cắt mất nhãn hoặc điều khiển.
- Mặc định hiện đủ các khu vực. Khi đang nghe, dừng hoạt ảnh và trì hoãn hiệu ứng thưởng cho tới khi kết thúc. Không tự đóng, di chuyển, làm mờ chữ hoặc thu nhỏ 6 khu vực khi người học thao tác. Giữ cố định vị trí nút trả lời để phản hồi đến không làm bấm nhầm.

## 6. Phạm vi kỹ thuật

Bắt đầu ở nhánh có V2, tham chiếu `feature/daw-learning-2-frontend` của HuyTran1904/DAW-Learning. Dùng mã mới nhất đang có, không ép quay lại hash cũ. Đọc AGENTS.md, TASKS.md, README.md, docs/v2/HANDOFF.md, ACCEPTANCE.md và PARITY.md. Kiểm tra git status, giữ thay đổi của tôi và tạo nhánh riêng cho 2.1 nếu phù hợp. Không tự merge, push, phát hành hoặc thay launcher mặc định.

Giữ React, TypeScript, Vite, Zustand, FastAPI, SQLite và các phép đo âm thanh đã có. Đọc `App.tsx`, `Journey.tsx`, `Compare.tsx`, `Analyzer.tsx`, `Practice.tsx`, `Roll.tsx`, `Studio.tsx`, `audio.ts`, `style.css` cùng API liên quan trong repo. Tách component có trách nhiệm rõ. Không nhét mọi thứ vào App.tsx. Ưu tiên dùng lại chức năng có thật, chỉ bổ sung dịch vụ hoặc API tối thiểu cần cho giao diện. Nếu sửa schema, chạy `python -m api.contracts` và kiểm thử hợp đồng. Không sửa tay tệp model được sinh tự động.

Tách trạng thái phát dùng chung để một thời điểm chỉ có một nguồn đang nghe ngoài chế độ phối có chủ đích. Web Audio quản lý thời gian. Dùng requestAnimationFrame cho hiển thị, không render lại toàn trang theo từng frame. Dọn AudioContext, listener, timer và object URL khi chuyển bài. Dùng font, icon và âm thanh cục bộ. Không gửi tệp cá nhân ra mạng. Không thêm AI, RAG, training, đăng nhập hay dịch vụ trả phí. Giữ dữ liệu, lịch sử, cơ chế backup, V1 và các tính năng V2 hiện có.

## 7. Triển khai và nghiệm thu theo giai đoạn

Sau mỗi giai đoạn hãy chạy test liên quan, mở ứng dụng thật, chụp và xem lại giao diện với dữ liệu thử, sửa lỗi, chạy lại rồi cập nhật TASKS.md. Không chờ tôi duyệt từng bước. Chỉ commit thay đổi thuộc nhiệm vụ. Nếu một phần bị chặn, tiếp tục phần độc lập và ghi rõ giới hạn.

| Giai đoạn | Việc cần làm | Điều kiện qua |
| --- | --- | --- |
| P0 | Đo hiện trạng, lưu ảnh gốc và baseline kiểm thử | Có bản đối chiếu desktop/mobile và DB thử cô lập |
| P1 | Token màu, typography, thanh trên, điều hướng, khung 3 cột | Đọc rõ tiếng Việt, tương phản đạt, không tràn trang |
| P2 | Làm hoàn chỉnh màn Luyện tập hằng ngày theo ảnh mẫu | Đủ 6 khu vực, hoạt động trên dữ liệu thật, không có nút giả hay lộ đáp án ABX |
| P3 | Đồng bộ Hôm nay, hành trình, bài học, Studio và Tiến độ | Học tiếp đúng bài, sửa clap, nhận kết quả, lưu và mở lại |
| P4 | Tinh chỉnh mobile, âm thanh, bàn phím, tốc độ và hồi quy | Không âm treo, không mất nháp hoặc cộng XP trùng, điều khiển không bị che |
| P5 | So sánh trước/sau và báo cáo | Có ảnh, kết quả test thực tế, giới hạn, lệnh chạy và trạng thái từng hạng mục |

### Ca kiểm thử bắt buộc

1. Kiểm tra 1440 × 900, 1366 × 768, 1024 × 768, 768 × 1024, 390 × 844 và zoom 200%. Đo hộp hiển thị để xác nhận đủ 6 phần trên desktop. Kiểm tra cả ảnh chụp thật và thao tác được. Chụp trạng thái chưa phát, đang phát, trả lời sai, trả lời đúng, thư viện trống và có tiến độ.
2. Mở bài ABX, nghe A/B/X, tua, lặp, đổi nguồn, xem EQ, thử Drum Pad, trả lời và mở lời giải. Kiểm tra X không thay đổi trong lượt, phản hồi đúng thời điểm, không phát chồng và không lộ đáp án. Đối chiếu tín hiệu bằng PCM hoặc dữ liệu đo, không chỉ dựa vào icon.
3. Ở 100 BPM, nhịp 4/4, lưới 1/16, clap thứ hai tại bước 14 trễ 150 ms so với bước 13. Sửa về 13, kiểm tra 0 ms, tải lại, sang bài tiếp theo, quay về Hôm nay và xác nhận hành động chính mới. Ở mobile, chụp sau khi lưới tự cuộn tới nốt cuối.
4. Chạy đủ 5 nhiệm vụ DAW đã có. Thử kéo nốt, undo/redo, đổi PAT/SONG, mute/solo, lưu và tải lại MIDI. Chuyển bài 20 lần, kiểm tra không có âm treo. Thử ngắt backend trong lúc lưu, mở hai tab, nộp lặp và qua nửa đêm UTC+7.
5. Chạy các lệnh dưới đây từ thư mục gốc với môi trường Python 3.11 và dependency phù hợp. Cài bằng npm ci khi cần. Dùng SQLite tạm, không ghi vào thư viện cá nhân. Nếu máy thiếu Edge, có thể dùng cấu hình Chromium riêng cho kiểm tra bổ sung và ghi rõ môi trường. Phân biệt lỗi tái sử dụng cổng khi khởi động lại máy chủ test trên Linux với lỗi nghiệp vụ. Không bỏ qua test để lấy kết quả đẹp.

```bash
npm --prefix frontend run lint
npm --prefix frontend run typecheck
npm --prefix frontend run test:unit
npm --prefix frontend run build
npm --prefix frontend run test:e2e
python -m pytest -q -rs
git diff --check
```

### Bàn giao

Cập nhật `docs/v2/DESIGN.md`, `docs/v2/ACCEPTANCE.md`, `docs/v2/HANDOFF.md` và `TASKS.md`. Ghi trạng thái thực tế, ảnh trước/sau, cách mở đúng màn hình, tên test, kết quả, commit và việc chưa xác minh. Không tuyên bố đã cải thiện khả năng tập trung hoặc duy trì học dài hạn nếu chưa quan sát người thật. Nếu cần tiếp tục ở phiên khác, để lại bước tiếp theo và lệnh chạy cụ thể.

**Bắt đầu ngay từ P0. Ưu tiên hoàn thiện màn Luyện tập hằng ngày trước khi nhân rộng sang trang khác. Mọi thay đổi về màu sắc và bố cục đều phải giữ đủ Waveform, EQ Analyzer, Drum Pad, AI Coach, Skill Mastery và Daily Quests.**
