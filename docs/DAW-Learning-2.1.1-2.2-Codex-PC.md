# DAW Learning 2.1.1 và 2.2 • Prompt triển khai cho Codex trên PC

Làm việc trực tiếp trong [DAW-Learning](https://github.com/HuyTran1904/DAW-Learning/tree/feature/daw-learning-2-frontend), nhánh `feature/daw-learning-2-frontend`. Bạn phụ trách code, thiết kế sản phẩm và kiểm thử. Hãy triển khai trọn hai phiên bản theo thứ tự dưới đây, chạy ứng dụng, tự kiểm tra và sửa đến khi đạt tiêu chí. Kế hoạch chỉ là bước mở đầu. Tiếp tục sang giai đoạn kế khi đã kiểm chứng giai đoạn trước, không chờ tôi nhắc.

**Mục tiêu của người học** là mở ứng dụng trên máy tính, biết hôm nay nên làm gì, nghe được sự khác biệt, tự sửa bài và tin vào tiến độ đã lưu. Người mới có thể chưa biết ABX, Q, dB hay Piano Roll. Mỗi màn hình phải giúp họ thực hiện được một bước cụ thể. Giữ phong cách studio hiện đại, màu dịu và khả năng thao tác nhanh bằng chuột, bàn phím.

| Thứ tự | Phạm vi | Điều kiện chuyển bước |
|---|---|---|
| 0 | Xác nhận mã nguồn, tạo bộ test PC, đo bản gốc | Tái hiện được hai lỗi hoặc có bằng chứng chúng đã được sửa trên HEAD |
| 1 • 2.1.1 | Đồng bộ clap, nhiệm vụ, XP và lịch ôn | Một lần thực hành được phản ánh nhất quán trên mọi màn hình |
| 2 • 2.1.1 | Chấm ABX theo lượt phát hợp lệ | Đoán khi chưa phát, xem lời giải, gửi lặp đều được xử lý đúng |
| 3 • 2.2 | Trang Hôm nay, điều hướng và hệ thống giao diện | Người mới thấy ngay bước đầu, người quay lại tiếp tục đúng chỗ |
| 4 • 2.2 | Hoàn thiện sáu khu vực Luyện tập và phản hồi sau bài | Nghe, so sánh, sửa và thử lại liền mạch trên PC |
| 5 | Kiểm thử hồi quy, kiểm tra ảnh và bàn giao | Có bằng chứng chạy thật cho từng hạng mục và báo cáo giới hạn |

## Quy tắc xuyên suốt

- **Chỉ PC.** Ưu tiên Windows 10/11, Edge hoặc Chrome, chuột và bàn phím. Tạm ngưng toàn bộ thiết kế, tối ưu, chạy test và chụp ảnh điện thoại, máy tính bảng hay giả lập cảm ứng. Giữ nguyên các ca ngoài phạm vi cho đợt sau. Không xóa test hoặc làm yếu kiểm tra cũ để có kết quả xanh.
- Giữ React, TypeScript, FastAPI, SQLite và Web Audio hiện có. V1 vẫn hoạt động theo mặc định hiện tại. Giữ đường dẫn, thư viện bài, dữ liệu cá nhân, lịch sử, bản nháp, dự án và tính năng sao lưu. Giữ DSP độc lập với Streamlit. Âm thanh xử lý cục bộ.
- Chưa làm AI mới, RAG, huấn luyện, tài khoản, leaderboard, dịch vụ trả phí hay thay toàn bộ framework. Giữ AI Coach với nhãn **Gợi ý theo bài**. Chỉ mô tả điều hệ thống thực sự đo được.
- Đọc `AGENTS.md`, `TASKS.md`, `docs/v2/HANDOFF.md`, `docs/v2/ACCEPTANCE.md` và `docs/v2/PARITY.md`. Tôn trọng thay đổi sẵn có. Không reset, xóa dữ liệu, dừng tiến trình lạ, tự push, merge, tạo tag hay phát hành. Tách thay đổi theo hai phiên bản để có thể kiểm tra và hoàn tác riêng.
- Sau mỗi giai đoạn, chạy các test liên quan, mở bản build mới, kiểm tra luồng thật bằng Playwright và xem ảnh. Ghi vào `TASKS.md` phần đã làm, lệnh, kết quả, giới hạn và bước kế tiếp. Lỗi do thay đổi vừa làm phải được sửa rồi chạy lại. Nếu một môi trường bị chặn, tiếp tục phần độc lập và ghi rõ điều chưa kiểm chứng. Không công bố đạt khi còn lỗi bắt buộc.
- Nếu phải tiếp tục ở phiên khác, đọc biên bản bàn giao, đối chiếu `git diff` rồi làm tiếp từ tiêu chí đầu tiên chưa đạt. Không dựng lại từ đầu.

## 0. Chuẩn bị và tái hiện trên PC

Mốc đã được review là `0f306782f49b200d497979a12c139e65fb3cf8c4`. Kiểm tra HEAD thực tế, đọc diff mới hơn và điều chỉnh theo cấu trúc hiện hành. Không checkout ngược về mốc review. Lưu tên nhánh, SHA, phiên bản môi trường và trạng thái working tree ban đầu.

### Tách riêng bộ kiểm thử PC trước khi chạy E2E

- Đọc `frontend/playwright.config.ts`, `frontend/e2e/server.ts`, `api/e2e.py` và toàn bộ tệp spec. Tạo script **`test:e2e:pc`** trong `frontend/package.json` và cấu hình/lựa chọn ca dành riêng cho desktop. Dùng chung fixture và logic kiểm thử với bộ hiện hữu. Giữ nguyên khả năng chạy bộ đầy đủ về sau.
- Đánh dấu ca PC rõ ràng, kể cả ca độc lập không mang tên độ rộng. Rà các vòng lặp tham số và lời gọi `setViewportSize` trong từng test. Ví dụ `daily-controls.spec.ts` có một ca 1440×900 đổi sang 720×450 ở giữa. Tách riêng đoạn kiểm tra kích thước nhỏ trước khi chạy. Lọc tên bằng mỗi từ khóa “390” sẽ bỏ sót nhiều trường hợp.
- Chạy `npm.cmd run test:e2e:pc -- --list` và đối chiếu danh sách. Chỉ chạy bộ PC. Không chạy `npm run test:e2e` toàn bộ hoặc script bao ngoài tự gọi test mobile. Kiểm tra cả script Python/CI trước khi dùng. Không vô hiệu hóa kiểm thử chung trong repo.
- Dùng SQLite tạm cho từng ca, cổng động và fixture sạch. Không dùng `practice.sqlite3` cá nhân. Đảm bảo Playwright phục vụ đúng bản build vừa tạo. Nếu gặp lỗi chiếm cổng khi khởi động lại, kiểm tra vòng đời tiến trình và socket trong fixture, chạy lại ca recovery trên cùng dữ liệu. Ghi rõ thay đổi ở test runner, không can thiệp cấu hình máy người dùng.

### Hai tình huống bắt buộc có test hồi quy

1. Từ `/practice`, mở “Sửa đúng clap”, nghe mẫu, kiểm tra, sửa nốt clap thứ hai từ trễ 150 ms về 0 ms tại 100 BPM, đợi lưu nháp, nộp, về `/today` và quay lại `/practice`. Ở bản đã review, lần thực hành đầu tiên trên DB mới nhận 10 XP nhưng nhiệm vụ vẫn 0/1. Kiểm tra cả sau F5.
2. Trên DB mới, vào `/practice`, chọn “X giống A” ba lượt khác nhau mà không phát âm thanh. Bản đã review cho hoàn thành 3/3. Ghi riêng số lượt chấm, lượt đúng và tiến độ nhiệm vụ. Đáp án X là ngẫu nhiên, không mặc định ba lần đều đúng hay đều sai.

Viết test mô tả kết quả đúng và xác nhận chúng thất bại vì nguyên nhân mong đợi trước khi sửa. Nếu HEAD đã khắc phục, giữ test hồi quy và bỏ qua phần sửa trùng. Lưu ảnh gốc ở 1366×768 và 1920×1080 cho trang Hôm nay, Luyện tập, bài clap và trạng thái kết quả. Dùng dữ liệu giả lập cục bộ có thể tái tạo.

## 1. Phiên bản 2.1.1 • Đồng bộ nhiệm vụ clap

**Điểm xuất phát để điều tra.** Tại mốc review, `api/classroom.py` truyền mã dạng `clap/1` vào `rewards.grant`. `api/rewards.py` dùng cùng mã cho huy hiệu và lịch ôn, còn `api/daily.py` truy vấn `exercise='clap'`. Xác minh lại trên HEAD và đối chiếu hàng dữ liệu thật trong DB thử.

- Dùng chung quy tắc tạo và đọc định danh bài giữa nơi ghi nhận, cấp thưởng, lịch ôn và Daily Quests. Xác định rõ nhiệm vụ áp dụng cho đúng bài clap nào. Không dùng khớp chuỗi rộng khiến bài khác cũng hoàn thành nhiệm vụ. Hỗ trợ khóa cũ nếu có bằng chứng tồn tại trong dữ liệu cũ, tránh đổi khóa làm cấp lại XP.
- Chỉ đánh dấu đạt khi có lượt luyện hợp lệ đã lưu, đúng bài, `passed=1` và đúng ngày theo `LOCAL_ZONE` của dự án, UTC+7. Trường hợp chưa tạo bảng trả về trạng thái trống an toàn. Đọc lại kết quả đã có trong ngày ngay sau cập nhật, người dùng không phải làm lại bài.
- Cập nhật đồng bộ trang Hôm nay, Daily Quests, huy hiệu, lịch ôn, XP và chuỗi ngày khi đổi trang, quay lại tab, tải lại hay qua nửa đêm. Tách rõ nhiệm vụ trong ngày và thành tích tích lũy. Giữ quy tắc cấp điểm hiện hành cho lần đầu luyện, lần đầu đạt và ôn đúng lịch. Hiển thị số XP thực nhận từ server.
- Giữ “Học tiếp” chuyển tới bài phù hợp sau khi hoàn thành. Không ghim người học vào clap đã xong hoặc làm mất nháp một bài khác. Nếu chưa lưu được, báo trạng thái và cho thử lại an toàn.

**Kiểm thử giai đoạn 1.** Mở rộng `tests/test_classroom.py`, `tests/test_classroom_rewards.py`, `tests/test_classroom_daily.py` và các ca Playwright liên quan. Ít nhất một test chạy qua đường nộp bài thật rồi đọc Daily Quests trên cùng DB.

| Ca | Kết quả bắt buộc |
|---|---|
| DB mới, chưa làm, bài sai, bài khác | Nhiệm vụ clap 0/1 |
| Lần thực hành đầu đã chỉnh và đạt ngay | 1/1, thưởng theo quy tắc hiện có, fixture gốc +10 XP |
| Lần luyện đầu chưa đạt rồi sửa đúng | 1/1, cộng phần thưởng còn thiếu đúng một lần |
| Gửi lại cùng mã sau mất phản hồi, hai tab, F5, khởi động lại | Tiến độ và XP ổn định, không trùng lịch ôn |
| 23:59 → 00:00 UTC+7 | Nhiệm vụ ngày mới 0/1, lịch sử và thành tích cũ còn nguyên |
| Khôi phục bản sao dữ liệu 2.1 | Đọc đúng kết quả cũ, không cấp lại điểm |

Chạy test Python liên quan, build, kiểm tra luồng clap trên PC và đối chiếu UI với phản hồi API. Chỉ đóng lỗi sau khi đã thấy **1/1** trên chính luồng trước đó bị sai.

## 2. Phiên bản 2.1.1 • Lượt ABX hợp lệ và kết quả đáng tin

Đọc `frontend/src/Daily.tsx`, `frontend/src/deck.ts`, `api/daily.py` và `api/main.py`. Phạm vi lỗi là bài EQ hằng ngày ở `/practice`. Kiểm tra hồi quy công cụ so sánh độc lập ở `/studio/compare`. Giữ tính mù của X và quy tắc ABX không cấp XP.

### Luồng nghe dành cho người mới

1. Khi vào bài, hiện “Nghe A và B, rồi nghe X. Chọn bản giống X.” Hiển thị nhãn rõ cho A gốc, B chỉnh EQ, X bí mật. Cho nghe theo thứ tự tùy ý, nghe lại tự do và giữ vị trí khi đổi nguồn.
2. Hiện trạng thái đã phát của từng nguồn, ví dụ “Đã phát 2/3 · Còn X”. Khóa hai nút trả lời đến khi đủ A, B, X trong cùng lượt. Nút “Nghe lại X” của Coach dùng cùng cơ chế. Khi chưa đủ, chỉ rõ bước còn thiếu bằng chữ và biểu tượng.
3. Dùng mốc khởi đầu **500 ms phát thực tế cộng dồn cho mỗi nguồn trong cùng lượt**, đặt tên hằng số, có test biên và giải thích trong tài liệu. Đo thời gian bằng đồng hồ âm thanh khi nguồn đang chạy, âm lượng trong app lớn hơn 0. Với vòng lặp ngắn, cộng thời gian thực qua các vòng. Không lấy độ dài tệp, độ nhảy khi tua hay thời gian chờ làm bằng chứng. Tốc độ phát không nhân đôi thời gian thực.
4. `Deck.load` đang tải trước cả ba tệp. Fetch, decode, bấm rồi dừng ngay, audio bị trình duyệt chặn, đang mute, pause, pad, metronome, EQ tự chỉnh hoặc chuyển bài không được cộng nhầm. Chốt khoảng phát đúng một lần khi đổi nguồn, dừng, kết thúc, tua, thay tốc độ hoặc hủy component. Không để callback cũ cộng sang lượt mới.
5. “Xem lời giải” luôn mở được dưới dạng tự học. Báo trước rằng lượt này không được tính. Sau khi xem, không thể đổi thành lượt chấm. “Lượt mới” tạo ID mới và xóa trạng thái nghe của lượt trước. F5 với lượt đã nộp phải hiện lại kết quả. Nếu lượt chưa nộp bị mất trạng thái nghe khi tải lại, giải thích rõ và cho nghe lại.

### Ràng buộc dữ liệu

- Thiết kế kiểm tra ở cả giao diện và API. Server chỉ nhận lựa chọn A/B khi có đủ thông tin phát hợp lệ gắn đúng ID lượt và nguồn. Có thể dùng bản ghi tiến độ phát gọn theo lượt, đồng bộ khi đủ mốc thay vì gửi theo từng khung hình. Chặn gửi đáp án trực tiếp khi thiếu điều kiện, trả lỗi có cấu trúc và không làm lộ X. Với ứng dụng cục bộ, chỉ xác nhận phần mềm đã phát, không tuyên bố đo được người dùng có nghe hay không.
- Không để prefetch, trả lời bị từ chối, xem đáp án hay mất mạng tăng thống kê. Gửi lại cùng lựa chọn đã lưu trả đúng kết quả cũ, kể cả sau tải lại. Hai tab gửi khác nhau thì giữ bản ghi đầu, thông báo xung đột rồi đồng bộ. Khi còn chờ xác nhận, tránh gửi trùng và giữ khả năng thử lại.
- **Daily Quests** đếm tối đa 3 lượt chấm hợp lệ trong ngày, đúng hay sai đều là lượt luyện. **Skill Mastery** trình bày số đúng trên tổng lượt hợp lệ của mẫu, phạm vi thời gian và giới hạn. Ví dụ với ba lượt hợp lệ đều sai, nhiệm vụ là 3/3 và tỷ lệ là 0/3. Không suy diễn thành thạo EQ tổng quát từ một mẫu.
- Giữ lịch sử 2.1, đánh dấu hoặc tách nhóm dữ liệu cũ thiếu bằng chứng phát. Không quy thành các lượt đã xác minh hay tự xóa lịch sử. Nếu đổi schema, kiểm tra migration chạy lặp an toàn, DB mới, DB cũ, backup và restore. Tái sinh `frontend/src/models.ts` bằng `python -m api.contracts` khi đổi hợp đồng. Kiểm tra các kiểu khai báo thủ công trong frontend.
- Giữ mức RMS tương đương, X trùng A hoặc B và cố định trong một lượt. Trước khi nộp, tránh lộ đáp án qua thông báo, tiêu đề, waveform X, thuộc tính hỗ trợ đọc màn hình hoặc trạng thái EQ. Giữ kiểm thử bộ lọc gốc 2,5 kHz, −6 dB, Q = 1 trước cân mức.

**Kiểm thử giai đoạn 2.** Thêm unit test bằng đồng hồ kiểm soát được cho 0, 499 và 500 ms, chia nhiều lần phát, tua, pause, mute, tốc độ, loop và đổi nguồn nhanh. Test API thiếu điều kiện, sai ID, gửi trùng, hai tab, `study`, đổi ngày và restore. E2E dùng Web Audio thật trong trình duyệt, chờ trạng thái được xác nhận, tránh chờ số giây cố định. Cập nhật bài test cũ gửi ngay đáp án để đi qua luồng nghe thật. Không bỏ các assertion về đồng bộ, xung đột hay mức tín hiệu.

Chạy lại test giai đoạn 1 và toàn bộ bộ PC. Hiển thị được cả hai kết quả **0/3 sau ba lần cố đoán khi chưa phát** và **3/3 sau ba lượt hợp lệ**. Ghi mốc 2.1.1 vào tài liệu rồi tiếp tục 2.2.

## 3. Phiên bản 2.2 • Giao diện PC và trang Hôm nay

Giữ cấu trúc studio của 2.1. Dùng trang Hôm nay để dẫn vào bài, trang Luyện tập để thao tác và trang Tiến độ để nhìn lại. Đừng nhân bản toàn bộ bảng công cụ ở mọi trang.

### Hệ thống hình ảnh dùng chung

- Rà `App.tsx`, `night.css`, `daily.css`, `console.css`, `style.css` và các component thực tế. Tập trung màu, kiểu chữ, khoảng cách và trạng thái điều khiển vào biến dùng chung. Dọn quy tắc trùng theo từng khu vực. Giữ Be Vietnam Pro, icon Lucide và tài nguyên có sẵn chạy offline.
- Dùng bảng màu 2.1 làm gốc. Chỉnh nhẹ nếu cần đạt độ tương phản. Giữ nền phẳng, đường viền mảnh, hiệu ứng sáng nhẹ ở phần tử đang phát hoặc có focus. Không để nhiều khối phát sáng liên tục.

| Vai trò | Màu nền tảng | Cách dùng |
|---|---|---|
| Nền và thanh bên | `#111824`, `#151E2B` | Tách vùng điều hướng khỏi nơi thực hành |
| Bảng và nút phụ | `#1A2330`, `#242F40` | Tạo hai mức phân cấp |
| Chữ chính và phụ | `#EBEFF6`, `#B5C0D0` | Giữ rõ dấu tiếng Việt và thông số nhỏ |
| Xanh dịu và tím lavender | `#88BDCB`, `#B8A7E0` | Nguồn A, B và trạng thái đang chọn |
| Cam đào | `#E9B18D` | Hành động chính với chữ tối |
| Xanh mint và hồng dịu | `#90C9B0`, `#E6A5A5` | Kết quả kèm biểu tượng và chữ |

- Dùng nhịp khoảng cách 4/8 px, khoảng cách giữa bảng 12–16 px, bo góc vừa phải. Nội dung thường 14–16 px, nhãn phụ tối thiểu 12 px, số liệu dạng tabular. Kiểm tra tương phản chữ thường từ 4,5:1, chữ lớn và thành phần tương tác quan trọng từ 3:1. Có hover, focus-visible, nhấn, đang tải, lỗi và vô hiệu hóa rõ ràng.
- Dùng tiếng Việt nhất quán cho hành động và hướng dẫn. Giữ các tên kỹ thuật phổ biến như EQ, ABX, BPM, MIDI và Drum Pad. Giải thích ngắn ở lần đầu hoặc qua trợ giúp bàn phím. Giữ nhận diện sáu khu vực, tránh trình bày song ngữ lặp lại mọi nơi. Đồng bộ nhãn trong điều hướng, hướng dẫn, thông báo và tên truy cập.
- Chuyển trạng thái 120–200 ms, phản hồi khi nhấn pad ngay. Tôn trọng `prefers-reduced-motion`. Tránh làm layout nhảy, hiệu ứng che nút, âm báo bất ngờ và animation cạnh tranh với bài nghe.

### Trang Hôm nay và các màn hình còn lại

- Trên `/today`, đặt bài học nên làm ngay ở vị trí dễ thấy nhất. Có tên bài, lý do luyện, thời lượng dự kiến, bước hiện tại và một nút chính thay đổi theo trạng thái “Bắt đầu”, “Học tiếp” hoặc “Ôn lại”. Người mới chưa có dữ liệu được giới thiệu bài đầu mà không cần hiểu tên công cụ.
- Dùng phần trống trên desktop cho kế hoạch ngắn trong ngày, bài đến hạn và kết quả gần nhất có thể hành động. Ví dụ khi có dữ liệu thật, hiện “Clap thứ hai · Trễ 150 ms → Đúng nhịp trong bài này” kèm “Nghe lại”. Dùng chung nguồn tiến độ với Daily Quests. Phân biệt thời lượng dự kiến, phút tự ghi và thời gian đã đo. Không tự cộng phút khi mở trang.
- Khi hoàn thành, hiển thị ngay điều đã cải thiện, phạm vi kết luận và một bước kế. Cho làm lại, nghe lại hoặc đi tiếp. Khi chưa đạt, ưu tiên một lỗi có thể sửa và một hướng dẫn thực hành. Giữ bản nháp khi rời màn hình rồi trở lại.
- Rà `/learn`, `/practice/clap`, các bài bass và hợp âm, `/studio`, `/progress`, lịch, hồ sơ và Portfolio. Đồng bộ tiêu đề, breadcrumb khi cần, điều hướng hiện tại, nút quay lại, vùng trống, lỗi và trạng thái đang lưu. Giữ tính năng hiện có và tránh ép mọi trang thành cùng một bố cục.
- Với Piano Roll, giữ nhãn track, vạch phách và nốt dễ phân biệt, điểm phát rõ, chọn và kéo nốt chính xác, hoàn tác, làm lại, nghe mẫu và nộp bài luôn tiếp cận được. Phím tắt không được cướp thao tác khi đang nhập số hoặc văn bản.

**Kiểm thử giai đoạn 3.** Chạy ứng dụng với hồ sơ mới, đang học dở, vừa đạt, vừa trượt, đến hạn ôn và có lỗi lưu. Kiểm tra tuyến Hôm nay → Học tiếp → nộp → quay lại → F5. Thử Tab, Shift+Tab, Enter, Space và Escape cho hành động tương ứng. So ảnh trước/sau với cùng dữ liệu, kiểm tra độ tương phản thực và không để mất focus. Chạy lại test giai đoạn 1–2.

## 4. Phiên bản 2.2 • Phòng Luyện tập trên desktop

Giữ thanh điều hướng bên trái, tiêu đề gọn trên cùng, bài nghe ở trung tâm, EQ Analyzer và Drum Pad bên dưới, cột phải gồm AI Coach, Skill Mastery và Daily Quests. Trên màn hình rộng, giới hạn chiều rộng hợp lý và tận dụng khoảng trống cho waveform, số liệu và hướng dẫn. Ưu tiên nút nghe và lựa chọn đáp án. Những điều khiển hiếm dùng có thể thu vào “Tùy chỉnh” với trạng thái rõ ràng.

### 4.1. Waveform và trình phát

- Vẽ hai dạng sóng từ dữ liệu PCM thật, rõ đỉnh và phần đuôi, cùng thang thời gian và tỷ lệ biên độ để so sánh. Nhãn A/B, nền lưới nhẹ, vùng lặp, vị trí phát và thời gian hiện tại rõ ràng. Dùng nhãn trung tính cho X. Giữ thao tác tua, giới hạn đoạn, tốc độ, bỏ lặp, âm lượng và phát tiếp đúng vị trí.
- Khi chuyển A/B/X, âm thanh, đường phát và trạng thái nút đồng bộ. Xử lý đổi nguồn nhanh, dừng, tải lỗi và bật lại sau khi trình duyệt chặn phát. Không để hai nguồn ABX chồng lên nhau. Tránh render lại cả trang theo từng khung hình.

### 4.2. EQ Analyzer

- Hiện rõ trục tần số logarit và đơn vị. Phân biệt phổ tín hiệu dBFS với đường đáp ứng bộ lọc dB. Chỉ vẽ đến giới hạn Nyquist theo sample rate thật. Với 22.050 Hz, giới hạn là 11.025 Hz. Ghi rõ phổ tức thời hay tổng hợp từ mẫu.
- Trước khi trả lời, thông báo lý do khóa phần chỉnh EQ. Sau khi nộp hoặc xem lời giải, hiện điểm điều khiển, tooltip Hz/dB/Q, giá trị đọc được bằng bàn phím, đường cong cập nhật theo bộ lọc thật. Cho kéo, nhập số, đặt lại, hoàn tác, nghe EQ và so với bản bypass cùng vị trí. Giải thích Q bằng ví dụ về độ rộng vùng tần số.
- Dùng đúng thông số khi giải thích. Cắt 6 dB tại 2,5 kHz là cài đặt bộ lọc trước cân mức. Không gán mức giảm đó cho mọi điểm trên phổ sau cân mức.

### 4.3. Drum Pad

- Giữ đủ 12 pad và phím `A S D F G H J K L Z X C`. Làm rõ phím tắt, tên tiếng, trạng thái đang nhấn và nhịp đang chạy. Rà âm của từng pad, BPM, swing, Tap Tempo, phát/dừng và liên kết 16 bước. Bấm pad hoặc đổi bài phải xử lý nguồn đang phát nhất quán.
- Thử gõ nhanh, giữ phím, đổi tab và nhập BPM. Không kích hoạt pad khi sử dụng phím tắt hệ thống hoặc gõ trong ô nhập. Không để nút sáng kẹt khi mất focus. Giữ âm thanh và phản hồi hình ảnh đồng bộ.

### 4.4. AI Coach

- Mỗi lượt chỉ ưu tiên một gợi ý nghe và một thao tác có ích. Trước khi nộp, gợi ý vị trí hoặc đặc điểm âm thanh, tránh tiết lộ X. Sau khi nộp, giải thích dựa trên mẫu và kết quả. Ví dụ “Nghe tiếng vỗ tay ở giây 0,5. So độ sáng của A và B rồi thử X.” Nút nghe lại trỏ đúng mẫu hoặc đoạn liên quan.
- Nếu không có dữ liệu thì hướng dẫn người dùng tạo dữ liệu. Không tự nhận đã nghe bản phối, suy đoán năng lực hay hiển thị phần trăm tin cậy giả.

### 4.5. Skill Mastery

- Ghi rõ kỹ năng, số lượt đúng, mẫu được dùng và bước luyện tiếp. Trạng thái chưa có dữ liệu phải khác 0 lượt đúng trên 3 lượt đã làm. Khi chưa đủ bằng chứng, gợi ý thử lại hoặc so trên một mẫu khác. Giữ liên kết huy hiệu. Không dùng XP hay số lần mở trang thay cho năng lực.

### 4.6. Daily Quests và động lực học

- Mỗi nhiệm vụ hiển thị động từ rõ, đích đến đúng, tiến độ thật, dấu hoàn thành và cách luyện tiếp. “Luyện ABX” khác với “Trả lời đúng 3 lần”. “Sửa đúng clap” mở đúng bài. Nhiệm vụ đã xong không tự cộng điểm lần nữa.
- Khi vượt mốc, cập nhật ngay tại chỗ bằng dấu tích, thanh tiến độ và thông điệp ngắn. Chỉ hiện XP nếu server vừa cấp. Không phát lại hiệu ứng khi F5. Sau khi đủ nhiệm vụ, cho chọn ôn tập hoặc kết thúc phiên. Không ép người học kéo dài chuỗi ngày.

**Kiểm thử giai đoạn 4.** Mở bài EQ, đổi nguồn trong lúc phát, chỉnh vùng lặp, tua, đổi tốc độ, chọn đáp án, xem giải thích, kéo EQ, kiểm tra bypass và hoàn tác. Thử ca đúng, sai, tự học và thử lại sau lỗi. Chạy kiểm tra 12 pad bằng chuột và bàn phím cùng fixture PCM, 20 vòng phát, 20 lần đổi bài, giải phóng AudioContext, timer và listener. Test Playwright phải kiểm tra hành vi thật ngoài ảnh. Tách riêng nhận xét thính giác cần người nghe và số đo tự động.

## 5. Nghiệm thu và bàn giao

### Ma trận PC bắt buộc

Kích thước bên dưới là vùng nội dung trình duyệt theo CSS pixel. Ghi nhận cả zoom, hệ điều hành, trình duyệt và kích thước viewport thực tế.

| Viewport | Kiểm tra trọng tâm |
|---|---|
| 1280×640 | Mô phỏng cửa sổ PC thấp. Bài nghe, tiến độ nghe và nút trả lời nằm trong khung đầu. Cho phép cuộn dọc tới công cụ phụ |
| 1280×720 | Sáu khu vực chính vừa khung ban đầu. Sửa điểm tràn ở mép dưới khoảng 2 px của bản cũ |
| 1344×756, 1366×768 | Đối chiếu ảnh mẫu. Đủ sáu khu vực, nhãn và nút không chồng, không bị cắt |
| 1440×900, 1536×864 | Giữ cân đối hai cột công cụ và cột hướng dẫn |
| 1920×1080 | Tận dụng độ rộng, tránh kéo dài dòng chữ và khoảng trống vô nghĩa |

- Ở zoom 100% và chiều cao từ 720 px trong bảng, kiểm tra toàn bộ sáu khu vực chính trên `/practice` ở trạng thái ban đầu. “Bài tập khác” được phép nằm bên dưới. Khi mở phần nâng cao, hiện lỗi hoặc tăng zoom, cho phép cuộn dọc tự nhiên. Luôn giữ nội dung và nút điều khiển truy cập được. Không thu nhỏ toàn trang bằng transform, giấu thành phần, cắt overflow hay dùng chữ quá nhỏ để qua test.
- Kiểm tra riêng zoom trình duyệt PC 125% và 150% trên màn hình desktop rộng nếu môi trường hỗ trợ. Không dùng giả lập điện thoại. Phân biệt thay viewport với zoom thực. Không cuộn ngang toàn trang, trừ cuộn cục bộ có chủ ý trong timeline hoặc Piano Roll.
- Kiểm tra bằng bounding box, khả năng click thực tế, điều hướng bàn phím và xem lại ảnh. Với ảnh so sánh, cố định dữ liệu, nguồn ngẫu nhiên trong fixture và thời điểm phát. Không thay ảnh chuẩn trước khi xem khác biệt.
- Tại 1366×768 và 1920×1080, kiểm tra trọn phiên từ Hôm nay → clap → nhận kết quả → nhiệm vụ 1/1 → luyện ABX đủ ba lượt → xem tiến độ → tải lại. Xác nhận không mất dữ liệu, lỗi console chưa xử lý hoặc âm thanh tiếp tục sau khi rời bài.

### Lệnh tham chiếu cho Windows PowerShell

Dùng phiên bản công cụ và quy trình cài đặt hiện hành của repo. Các lệnh dưới đây chạy từ thư mục gốc có `.venv` đã chuẩn bị. Nếu thiếu môi trường, tự thiết lập theo tài liệu của dự án. Chạy từng lệnh, kiểm tra mã thoát và khắc phục lỗi trước khi ghi nhận kết quả. Dùng lệnh tương đương nếu máy đang chạy Linux, ghi rõ nền tảng đã kiểm tra.

**Khảo sát và cài dependency frontend** trước khi thay đổi. Nếu đang có phiên dev dùng chung, thực hiện trong môi trường riêng để không làm gián đoạn.

```powershell
git status --short --branch
git rev-parse HEAD
git log -3 --oneline
.\.venv\Scripts\python.exe --version
node --version
npm.cmd --version
npm.cmd --prefix frontend ci
```

**Sau khi tạo script PC ở giai đoạn 0**, kiểm tra danh sách trước khi chạy. Nếu thay API, sinh lại model trước khi build, rồi kiểm tra diff.

```powershell
npm.cmd --prefix frontend run test:e2e:pc -- --list
.\.venv\Scripts\python.exe -m api.contracts
git diff -- frontend/src/models.ts
```

**Trong từng giai đoạn**, chạy nhóm Python/TypeScript bị ảnh hưởng và mở bản build mới. Ví dụ sau khi sửa luồng clap và ABX, bổ sung tên spec mới nếu cần.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_classroom.py tests/test_classroom_rewards.py tests/test_classroom_daily.py
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e:pc -- daily.spec.ts daily-controls.spec.ts lesson.spec.ts rewards.spec.ts recovery.spec.ts
```

**Cuối mỗi phiên bản**, chạy lại bộ hồi quy đầy đủ thuộc phạm vi PC. Rà trước để loại riêng trình gọi test mobile nếu HEAD có bổ sung. Không bỏ qua ca PC lỗi. Khi có ca bỏ qua vì thiếu Windows, Edge, phần cứng hoặc môi trường, ghi đúng lý do.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run test:unit
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e:pc
git diff --check
git status --short --branch
```

### Bằng chứng và báo cáo cuối

- Lưu ảnh trước và sau cùng kích thước, log và kết quả trong `.local-grading/pc-2.1.1-2.2/` hoặc vị trí tương đương đã được gitignore. Ghi đường dẫn thực tế. Không đưa DB cá nhân, tệp âm thanh riêng, secret hoặc dependency vào Git.
- Cập nhật `TASKS.md`, `docs/v2/ACCEPTANCE.md` và `docs/v2/HANDOFF.md`. Ghi cách chạy app PC, chạy riêng test PC, thay đổi dữ liệu nếu có, cách khôi phục bản cũ, kết quả từng giai đoạn và việc còn lại. Giữ phần lịch sử nghiệm thu trước.
- Trả lời bằng tiếng Việt. Mở đầu bằng kết luận riêng cho **2.1.1** và **2.2**. Với mỗi lỗi ghi cách tái hiện, nguyên nhân, thay đổi, test chứng minh và giới hạn còn lại. Lập bảng số ca đạt, lỗi, bỏ qua theo giai đoạn. Đính kèm đường dẫn ảnh đối chiếu, danh sách tệp chính và lệnh chạy trên Windows. Nêu rõ mobile tạm hoãn và mọi kiểm tra thủ công chưa thực hiện.
- Chỉ báo hoàn thành khi hai lỗi tiến độ đều có test hồi quy đạt, sáu khu vực hoạt động thật, trang Hôm nay dẫn đúng bài, các màn hình PC đã được kiểm tra, dữ liệu cũ được bảo toàn và người dùng có thể mở bản mới bằng quy trình được ghi lại.

**Bắt đầu ngay từ giai đoạn 0. Tự triển khai, chạy thử, kiểm tra kết quả và sửa lỗi cho đến hết giai đoạn 5 trong phạm vi PC.**
