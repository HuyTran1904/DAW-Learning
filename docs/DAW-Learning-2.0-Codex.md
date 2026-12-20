# DAW Learning 2.0 · Lệnh triển khai cho Codex trong VS Code

**Nhiệm vụ của bạn là xây lại toàn bộ giao diện người học bằng React và TypeScript, kết nối với nghiệp vụ Python hiện có qua FastAPI, triển khai đủ 5 tính năng và kiểm thử từng giai đoạn.** Hãy làm trực tiếp trong repository DAW-Learning đang mở. Bắt đầu bằng kiểm tra mã nguồn, sau đó viết code và chạy ứng dụng ngay trong phiên này. Tài liệu này thay thế kế hoạch tiếp tục mở rộng giao diện Streamlit trong prompt 5 tính năng cũ. Bạn có thể dùng riêng tài liệu này.

## 1. Kết quả cần bàn giao

Hãy đóng vai người phụ trách sản phẩm, thiết kế trải nghiệm, kỹ sư triển khai và kiểm thử. Tự quyết định những chi tiết kỹ thuật có thể đảo ngược. Ghi lại quyết định quan trọng và lý do. Không yêu cầu tôi chạy lệnh, sửa code hay duyệt từng màn hình thay bạn khi bạn có thể tự thực hiện. Chỉ dừng phần phụ thuộc nếu thực sự thiếu thông tin, quyền truy cập hoặc cần một quyết định có thể làm mất dữ liệu. Tiếp tục các phần độc lập.

Tôi học FL Studio trên Windows, có đàn MIDI và đang bắt đầu với R&B, Trap, Pop hiện đại và Ballad. Tôi cần một ứng dụng tiếng Việt mà người chưa biết nhạc lý có thể dùng ngay. Từ lần mở đầu, hãy cho tôi nghe một đoạn nhạc, sửa một lỗi nhỏ, nghe kết quả và biết cách làm lại trong FL Studio. Khi quay lại hôm sau, tôi muốn tiếp tục đúng bài, đúng bước, đúng bản nháp.

**Bài mẫu quyết định chất lượng của bản 2.0** là “Sửa tiếng clap vào trễ”. Trong một buổi học ngắn, người mới phải tự nghe mẫu, tìm tiếng clap lệch, dịch nốt, so sánh trước/sau, nhận phản hồi dựa trên dữ liệu, lưu và mở lại. Hoàn thiện luồng này trước khi nhân rộng thiết kế sang toàn bộ giáo trình. Đừng lập trình riêng một bản demo chỉ chạy với dữ liệu mẫu.

| Hạng mục bắt buộc | Nơi người học sử dụng | Chứng cứ tối thiểu |
| --- | --- | --- |
| 1. Hành trình tương tác | Học tập | Chọn đích, mở bài nền, lưu rồi tiếp tục đúng bước |
| 2. XP, chuỗi ngày và thành tích | Hôm nay và Tiến độ | Lịch sử thật, chống thưởng trùng, ngày Việt Nam |
| 3. Piano Roll | Bên trong bài học và Luyện tập | Sửa nốt bằng tay, nghe A/B, mở lại MIDI |
| 4. Mô phỏng quy trình FL Studio | Luyện tập | Làm đủ 5 nhiệm vụ, xuất và mở lại sản phẩm |
| 5. Phản hồi sau bài | Ngay sau khi nộp và lịch sử | Nêu đúng lỗi, cho sửa lại, đo thay đổi và lưu được kết quả |

**Giới hạn đợt này** — Đóng phạm vi sau nghiệm thu 2.0. Giữ các khả năng AI, tra cứu, chấm bài, phân tích và quyền riêng tư đang có. Có thể viết giao diện và lớp gọi mới cho chúng. Không đổi mô hình, trọng số chấm, kho RAG, thuật toán DSP hoặc quy tắc xác nhận thành thạo chỉ để phù hợp với giao diện. Không thu thập dữ liệu, huấn luyện, thêm API trả phí, đăng nhập bắt buộc hay telemetry. Phản hồi học tập mới dùng quy tắc có thể kiểm chứng cục bộ. Chờ chủ dự án nghiệm thu trước khi làm AI Teacher.

## 2. Nền tảng dự án và nguyên tắc bảo toàn

Repository tham chiếu là [HuyTran1904/DAW-Learning](https://github.com/HuyTran1904/DAW-Learning). Mốc đã khảo sát là main tại `694ff35`, có Phòng học cùng các trang Streamlit, Python 3.11 và SQLite. Lấy checkout hiện tại làm căn cứ. Nếu có thay đổi mới hoặc đã có một phần 2.0, kiểm tra rồi kế thừa. Không checkout ngược về mốc tham chiếu, không áp lại patch cũ một cách máy móc.

- Đọc `AGENTS.md`, `README.md`, `TASKS.md`, `pyproject.toml`, các hướng dẫn trong thư mục con, tài liệu kiểm thử, `app.py`, launcher Windows, `release_windows.py` và workflow CI. Kiểm tra nhánh, trạng thái Git và thay đổi người dùng. Giữ nguyên phần việc ngoài phạm vi. Không tự reset, clean, stash, force push, merge main hay ghi đè file cá nhân.
- Tạo hoặc tiếp tục nhánh `feature/daw-learning-2-frontend` nếu thích hợp. Khi cây làm việc có thay đổi, cô lập phần của mình hoặc dùng worktree riêng trên nền phù hợp. Không bỏ sót công việc người dùng cần giữ. Chỉ stage tệp thuộc nhiệm vụ. Commit cục bộ sau mỗi mốc đạt khi Git cho phép. Không tự phát hành hoặc gửi dữ liệu ra ngoài.
- Ở mốc tham chiếu, `app.py` dùng `practice.sqlite3` cạnh chính nó. Với V1, chạy một bản sao mã sạch biệt lập hoặc cơ chế test có sẵn. Với V2, cho phép cấu hình đường dẫn DB qua môi trường ở tiến trình server. Xác minh đường dẫn thực đang dùng trước khi seed, migrate hay chạy test. Dùng DB tạm mới cho mỗi lượt test. Không trỏ fixture, lệnh xóa hoặc khôi phục thử vào dữ liệu thật.
- Giữ V1 chạy được như phương án dự phòng trong suốt quá trình chuyển đổi. Không nhúng Streamlit vào iframe trong V2. Không xóa mã V1 khi chuyển launcher mặc định. Khi chuyển ứng dụng, đóng tiến trình ghi trước, tạo snapshot SQLite bằng API backup, kiểm tra và thử phục hồi trên bản sao. Giữ bản gốc và bản sao bên ngoài thư mục build. Ưu tiên schema bổ sung có phiên bản, giao dịch, kiểm tra chạy lại an toàn và tương thích ngược.
- Tuân thủ quy ước của repo về hàm có kiểu, fixture xác định và DSP độc lập UI. Mỗi nhận xét về bài làm phải chỉ ra bằng chứng, giới hạn và cách nghe hoặc đo lại. Không suy ra thành thạo từ một lượt nộp.

### Bản đồ mã cần đọc trước khi tách giao diện

| Phạm vi | Đầu mối trong repo hiện tại |
| --- | --- |
| Điều hướng, tìm kiếm và trang chủ | `app.py`, `coach/studio_ui.py`, `studio_search.py`, `learning_home.py`, `coach/ui/cover.py` |
| Giáo trình và gợi ý | `curriculum.py`, `curriculum_ui.py`, `learning_path.py`, `priorities.py`, `daily_practice.py`, `lesson_checks.py`, các tệp TSV |
| Tiến độ, lịch ôn, minh chứng | `progress.py`, `weekly.py`, `assessments.py`, `history.py`, `restore.py` |
| Audio, MIDI và thực hành | `beat_lab.py`, `keyboard_practice.py`, `midi_reference.py`, `lesson_audio.py`, `starter_project.py`, `ab_player.py`, `abx_ui.py` |
| Đóng gói và hồi quy | `install.cmd`, `start.cmd`, `requirements-win311.lock`, `tests/browser_abx.py`, `tests/browser_audio_smoke.cjs`, `.github/workflows/windows-tests.yml` |

Tên tệp Python rút gọn trong bảng nằm dưới `coach/`. Kiểm tra phiên bản thực tế rồi lập bảng đối chiếu từng tính năng cũ, đường dẫn mới, trạng thái, test và điểm còn thiếu trong `docs/v2/PARITY.md`. Đếm cả chức năng giấu trong expander, tải tệp, lịch sử và mở lại bài. Không coi việc có menu cùng tên là đã chuyển xong.

## 3. Thiết kế trải nghiệm trước khi mở rộng

### Cấu trúc điều hướng

Chỉ để 5 điểm đến chính. Dùng nhãn tiếng Việt và biểu tượng nhất quán. Thanh bên thu gọn trên desktop, thanh điều hướng dưới trên điện thoại. Khi vào bài tập, ưu tiên vùng nghe và biên tập, có nút quay lại rõ ràng.

| Khu vực | Nội dung chính | Đường dẫn gợi ý |
| --- | --- | --- |
| Hôm nay | Bài đang học, bài nghe nhanh, mục tiêu và tiến độ tuần | `/today` |
| Học tập | Hành trình, bài học, giáo trình, gợi ý và ôn tập | `/learn`, `/learn/:skillId` |
| Luyện tập | Luyện tai, nhịp, MIDI, Piano Roll, phòng thực hành DAW | `/practice` |
| Studio | Phân tích, so sánh A/B và ABX, stem, chấm bài, dự án, portfolio | `/studio` |
| Tiến độ | Lịch sử học, kỹ năng, lịch tuần/tháng, XP, thành tích | `/progress` |

Đưa cài đặt, lưu/khôi phục và quyền riêng tư vào menu hồ sơ cục bộ. Phần nhập CSV và công cụ người duyệt nằm trong khu vực nâng cao. Giữ tìm kiếm không dấu, truy cập gia sư có sẵn và đường dẫn sâu. Back, Forward, refresh và mở lại app phải giữ đúng ngữ cảnh. Xử lý ID không tồn tại bằng cách cho về điểm an toàn.

### Hướng mỹ thuật và tiêu chuẩn sử dụng

- Thiết kế như phòng học âm nhạc hiện đại cho người trưởng thành. Nền than tối, lớp bề mặt tách nhẹ, tím lavender cho trạng thái đang học, màu đào cho hành động chính, xanh bạc hà cho kết quả đạt. Dùng hình minh họa nhạc cụ nguyên gốc, có thể tái sử dụng bìa hiện tại. Tạo phân cấp bằng cỡ chữ, khoảng trống và bố cục. Hạn chế khung lồng nhau, gradient dày, bảng số liệu và hiệu ứng gây nhiễu lúc nghe.
- Lập bộ biến thiết kế cho màu, chữ, cỡ, khoảng cách, bo góc, bóng, chuyển động và focus. Font hỗ trợ đầy đủ dấu tiếng Việt, tải cục bộ, có fallback. Nội dung ngắn, thân thiện. Giữ thuật ngữ DAW thông dụng và giải thích ở lần đầu. Ví dụ “Snap giúp nốt bám vào lưới nhịp”.
- Trang Hôm nay có một nút nổi bật “Bắt đầu học” hoặc “Học tiếp”. Cho phép bỏ qua thiết lập mục tiêu và học ngay không cần đàn, tệp, tài khoản hay cài FL Studio. Hiển thị tiến bộ có thật. Với thư viện trống, dùng lời mời làm việc nhỏ thay vì một dãy số 0. Người quay lại thấy rõ lần trước dừng ở đâu.
- Bài học gồm các bước ngắn “Nghe mẫu → Tự làm → So sánh → Sửa → Kết quả”. Mỗi bước có một hành động chính. Đưa trình phát và thao tác đầu tiên lên phần nhìn thấy ngay khi mở bài mẫu. Cho mở lý thuyết, tài liệu, tiêu chí và ghi chú khi cần. Lưu nháp tự động, báo rõ đang lưu, đã lưu, lỗi và thử lại. Chỉ dùng checklist cho việc người học thực hiện bên ngoài app hoặc cần tự nhận xét.
- Ưu tiên nghe trước khi đọc. Không tự phát âm, không khởi động nhiều nguồn âm đồng thời ngoài chế độ phối có chủ đích. Không mở popup chặn giữa bài. Giữ cùng vị trí phát khi đổi A/B nếu bài yêu cầu. Tránh lộ đáp án qua tên tệp hoặc hai hình sóng khác nhau trong thử thách nghe mù.
- Có trạng thái tải, trống, lỗi, hết hạn, ngoại tuyến, lưu xung đột và phục hồi. Hỗ trợ Tab, Enter, Esc, focus dễ thấy, nhãn trợ năng, giảm chuyển động và tăng zoom. Chữ thường tương phản tối thiểu 4,5:1. Vùng chạm chính khoảng 44 px trở lên. Không dùng riêng màu để biểu đạt đúng/sai. Với canvas, cung cấp cách chọn và chỉnh nốt bằng bàn phím cùng trường số có nhãn.

### Tiêu chí trải nghiệm cần đo

Kiểm tra ở 1440 × 900, 1366 × 768, 768 × 1024, 390 × 844 và zoom 200%. Ở 1366 × 768 và 390 × 844, nút phát mẫu của bài đầu phải xuất hiện không cần cuộn hay mở khối nội dung. Từ trang Hôm nay đến nghe mẫu tối đa hai thao tác có chủ đích. Chỉ vùng biên tập và bản đồ được cuộn ngang. Không để thanh cố định che nốt, nút lưu hoặc phản hồi.

Mục tiêu thử với người mới là bắt đầu nghe trong 30 giây, hoàn thành bài mẫu trong 3–5 phút và tự giải thích được mình vừa sửa gì. Tách số đo tự động khỏi quan sát người thật. Viết kịch bản thử ngắn, ghi thời gian, chỗ mắc kẹt và số lần cần trợ giúp. Nếu chưa có người thử, ghi “chưa xác minh với người học”. Không bịa kết quả hoặc lấy thời gian Playwright làm thời gian người học.

## 4. Kiến trúc đích và hợp đồng dữ liệu

Xây frontend độc lập dưới `frontend/` với React, TypeScript strict, Vite và router. Dùng Tailwind hoặc CSS variables cho hệ thống giao diện, Radix hoặc shadcn/ui cho phần tử cần trợ năng, Motion nếu cần chuyển cảnh và Zustand cho trạng thái biên tập phức tạp. Tránh thư viện trùng vai trò. Chốt phiên bản tương thích, lưu lockfile, ghi lại phiên bản Node dùng để build. Dùng Vitest, Testing Library và Playwright. Không yêu cầu người học chạy Node sau khi đóng gói.

Tạo FastAPI dưới `api/` hoặc cấu trúc phù hợp với repo. Tách nghiệp vụ từ UI V1 thành hàm hoặc dịch vụ Python dùng chung nếu cần. Lớp dịch vụ không import Streamlit, không đọc session_state hoặc nhận trực tiếp đối tượng request. API mới và V1 cùng sử dụng nghiệp vụ đã kiểm thử. Tách dependency FastAPI khỏi các bài test V1 thuần nếu cần, cập nhật lock và gói Windows. Giao diện React dùng dữ liệu thật qua API. Chỉ dùng mock trong test và bản thử giao diện được ghi rõ.

- Bản phát triển dùng Vite proxy tới API loopback. Bản phát hành để server Python phục vụ frontend đã build cùng nguồn với API trên `127.0.0.1`. Phân biệt lỗi API với fallback route của SPA. Không mở server ra LAN mặc định. Giới hạn origin và yêu cầu ghi cục bộ phù hợp, không cho client gửi đường dẫn hệ thống tùy ý. Kiểm tra tệp sai định dạng, quá lớn, hỏng hoặc trống. Không ghi âm thanh và nội dung riêng tư vào log.
- Dùng model có kiểu và OpenAPI. Đặt tiền tố `/api/v1` cho phiên bản giao thức, độc lập tên sản phẩm 2.0. Trả lỗi có mã ổn định, lý do có thể xử lý và thông báo tiếng Việt ở UI. Không đưa stack trace ra người học. Tạo kiểu TypeScript từ schema hoặc kiểm tra tương thích trong CI.
- Server giữ bản ghi chuẩn về bài, tiến độ, lần nộp, điểm và lịch ôn. Frontend chỉ giữ trạng thái tương tác tức thời, nháp và cache có thể làm mới. Thay đổi dữ liệu phải cập nhật đồng bộ trang chủ, bản đồ, kết quả và lịch sử. Khi server lỗi, giữ nháp và cho thử lại với cùng khóa gửi.
- Mỗi lần nộp có `attempt_id`, ID bài và bài tập, phiên bản nội dung, phiên bản bản nháp, dữ liệu thao tác và thời điểm server xác nhận. Dùng khóa duy nhất của DB để chống gửi lặp. Cùng ID và nội dung thì trả lại kết quả đã lưu. Cùng ID mà nội dung khác thì báo xung đột. Kiểm tra quyền ghi theo phiên bản để hai tab không âm thầm ghi đè nhau. Điểm và kết quả do server tính từ dữ liệu đã kiểm tra.
- Trình biên tập dùng một mô hình nốt chung cho Piano Roll, step sequencer, Playlist và xuất MIDI. Giữ cao độ MIDI, tick bắt đầu, độ dài tick dương, velocity, track, PPQ, tempo và nhịp. Phân biệt nốt với clip tham chiếu pattern. Không làm tròn phá hỏng nốt nằm giữa các bước khi chuyển giao diện.
- Web Audio lập lịch phát từ đồng hồ audio. Dùng requestAnimationFrame để vẽ playhead. Khi kéo nốt, phản hồi tại trình duyệt và đồng bộ sau thao tác. Không gửi request theo từng pixel hoặc khung hình. Hủy lịch phát, node và object URL khi đổi bài. Chặn âm bị treo khi mất focus, rút MIDI hoặc dừng vòng lặp. Web MIDI là tùy chọn nếu môi trường hỗ trợ, có phương án chuột, bàn phím và tệp MIDI thay thế.
- Gói Windows cài được từ thư mục có khoảng trắng và tiếng Việt. Bản phân phối kèm frontend build, phông chữ, âm thanh, tài nguyên và các wheel cần thiết cho chế độ ngoại tuyến hiện có. Phân biệt rõ yêu cầu mạng của cài từ source với bản cài offline. Chạy thử khi ngắt mạng sau cài đặt.

### Nhóm API tối thiểu cần lập hợp đồng và test

| Nhóm | Hành vi |
| --- | --- |
| Health và thư viện | Kiểm tra server, phiên bản schema và lỗi mở thư viện mà không lộ đường dẫn riêng |
| Home, curriculum, learning path | Đọc gợi ý, bài gần nhất, tiến độ, chặng học, lý do đề xuất |
| Lessons và media | Đọc nội dung, nguồn, mẫu nghe, tệp MIDI và thông tin thời lượng |
| Drafts và attempts | Lưu, mở lại, phát hiện xung đột, nộp, lấy kết quả, sửa và so hai lần |
| Progress, reviews và rewards | Nhật ký phút, minh chứng, lịch ôn, XP, chuỗi, thành tích |
| Practice và studio | Pattern, Playlist, xuất tệp, phân tích, A/B, ABX, phiên bản và chức năng cũ |
| Settings và backup | Cấu hình, sao lưu, kiểm tra snapshot, phục hồi có xác nhận và phương án quay lại |

## 5. Đặc tả bắt buộc của 5 tính năng

Các mục 5.1–5.5 là tiêu chí sản phẩm. Thứ tự thi công theo P0–P8 ở mục 6. Một tính năng có thể đi qua nhiều giai đoạn. Đánh dấu hoàn thành sau khi cả UI, lưu trữ, kiểm thử và khả năng mở lại đều đạt.

### 5.1. Bản đồ hành trình học tập

- Dùng coach/curriculum.py, learning_path.py, priorities.py, daily_practice.py, progress.py, lesson_checks.py và assessments.py. Đọc toàn bộ bài học từ dữ liệu hiện tại, giữ nguyên ID và quan hệ tiên quyết. Không tạo thêm một giáo trình độc lập hoặc ghi cứng số bài.
- Từ Phòng học, cho mở “Hành trình của tôi”. Mặc định hiển thị chặng hiện tại, bài vừa học, bài đang làm và 1–3 lựa chọn tiếp theo. Có chế độ xem toàn lộ trình, tìm kiếm, lọc theo mục tiêu và quay về vị trí hiện tại. Trên điện thoại chuyển sang danh sách dọc.
- Mỗi bài mở được thông tin ngắn gồm mục tiêu, thời lượng dự kiến, bài nền cần học, ví dụ nghe nếu có và nút bắt đầu hoặc tiếp tục. Hiển thị lý do đề xuất. Không khóa cứng người muốn xem trước. Trạng thái “đã làm đủ bước”, “đến hạn ôn” và “đã có minh chứng thành thạo” phải phân biệt được.
- Giữ hành vi mở lại bài dở gần nhất, thời gian đã gắn với bài và lịch ôn. Sau khi lưu, bản đồ và trang chủ phải cùng phản ánh một trạng thái.

**Nghiệm thu** — Với thư viện trống, chọn mục tiêu bass_808, kiểm tra các bài nền xuất hiện đúng thứ tự. Lưu một bước, đóng rồi mở lại app, tiếp tục đúng bài. Kiểm tra thêm người có bài đến hạn ôn, đã hoàn tất mọi checklist và thư viện cũ thiếu timestamp.

### 5.2. XP, chuỗi ngày luyện và thành tích

- Tạo nhật ký sự kiện SQLite có khóa chống ghi trùng. Phân biệt ngày luyện theo UTC+7 với thời điểm lưu UTC. Lưu lượt nộp đã xác nhận, sự kiện và các phần thưởng liên quan trong cùng giao dịch. Nếu một bước ghi lỗi thì hoàn tác toàn bộ. Dùng ID nỗ lực ổn định và khóa nghiệp vụ, ngăn cộng lặp khi nhấn hai lần, tải lại, mở nhiều tab hoặc gửi lại request sau mất kết nối.
- Quy tắc mặc định có thể cấu hình và giải thích được. Cộng 5 XP cho lần đầu hoàn thành hợp lệ một bài tập có kiểm tra, thêm 5 XP cho lần đầu đạt mục tiêu của bài tập đó và 5 XP cho lần ôn đến hạn đã thực hiện theo lịch. Khóa từng loại thưởng theo bài tập và phiên bản nội dung, riêng ôn tập theo kỳ đến hạn. Nộp lại sau khi sửa được nhận phần đạt mục tiêu còn thiếu. Cho phép luyện lại tự do.
- Một ngày được tính vào chuỗi khi có ít nhất một lượt thực hành hợp lệ đã lưu, kể cả luyện lại không nhận XP. Mở app, bật nhạc, bấm đáp án tùy ý, tự ghi phút hay đánh dấu checkbox không tự sinh XP. Giữ nguyên nhật ký phút cũ và ghi rõ ngày có ghi phút khác ngày có bài thực hành. Không tạo lịch sử giả. Nếu hôm nay chưa luyện, vẫn giữ chuỗi kết thúc hôm qua. Hiển thị chuỗi hiện tại và tốt nhất.
- Thêm ít nhất 4 thành tích có điều kiện thật, ví dụ hoàn tất bài thực hành đầu tiên, luyện 3 ngày liên tiếp, sửa đúng một nốt lệch và phối xong một đoạn 4 ô nhịp. Hiển thị điều kiện, lịch sử XP và cách đạt mốc kế tiếp. Giữ giao diện nhẹ, cho tắt hiệu ứng. Không suy ra trình độ âm nhạc từ XP.

**Ví dụ kiểm tra số điểm** — Một bài mới có lần nộp thực hành hợp lệ nhưng sai được 5 XP, sửa đúng thêm 5 XP, gửi lại cùng lượt được thêm 0 XP, luyện lại tự do thêm 0 XP và hoàn thành một kỳ ôn hợp lệ thêm 5 XP. Tổng 15 XP. Định nghĩa rõ dữ liệu tối thiểu của một lượt thực hành cho từng loại bài. Với bài sửa nốt, phải có bản làm thực sự được chỉnh, đủ dữ liệu kiểm tra. Không thưởng cho việc gửi nguyên trạng thái khởi tạo.

**Nghiệm thu** — Kiểm thử với đồng hồ cố định quanh 23:59 và 00:01 giờ Việt Nam, ngày nghỉ, hai tab, nộp sai rồi sửa đúng, nộp lặp, tải lại, sao lưu và khôi phục SQLite. Không mất dữ liệu cũ, không thưởng trùng.

### 5.3. Piano Roll tương tác trong bài học

- Tích hợp vào midi_edit, piano_triads và bass_808. Tái sử dụng logic phù hợp trong keyboard_practice.py, midi_reference.py, beat_lab.py và mido. Người học không cần có đàn MIDI để hoàn thành các bài.
- Có phím đàn nghe thử, tên nốt, vạch ô nhịp và phách, playhead, phát/dừng, lặp vùng chọn, BPM, metronome, zoom và cuộn. Tạo, chọn nhiều, di chuyển, đổi độ dài bằng mép phải, đổi velocity, xóa, sao chép, undo/redo, bỏ chọn bằng Esc. Snap gồm 1/4, 1/8, 1/16, 1/32 và tự do. Có nút thao tác tương đương trên cảm ứng và bàn phím. Không chiếm phím tắt khi đang nhập văn bản.
- Lưu nốt theo số MIDI, tick bắt đầu, độ dài tick, velocity và PPQ. Khi đổi BPM, giữ vị trí nhạc. Giải thích cách gọi quãng tám và cho xem số MIDI để tránh nhầm C4/C5. Có nháp theo bài, chỉ hiện “Đã lưu” sau xác nhận, có cách phục hồi và đặt lại với xác nhận. Hỗ trợ nhập/xuất MIDI cho phạm vi đã hỗ trợ và nêu giới hạn tệp rõ ràng.
- Tạo ít nhất 3 bài làm được từ đầu tới cuối gồm sửa nốt clap vào trễ ở 100 BPM, dựng hợp âm ba trưởng và rút ngắn nốt bass chồng sang phách sau. Cho mở bài sửa clap từ groove để nối với phòng thực hành. Cho nghe mẫu, nghe bản của tôi, so A/B cùng tempo, xem nốt nào cần sửa, nghe lại rồi nộp lại. Cho xem gợi ý theo yêu cầu.
- Chấm theo mục tiêu từng bài với dung sai công khai. Đối chiếu nốt thiếu, thừa, sai cao độ, thời điểm và trường độ khi phù hợp. Không mặc định mọi swing hay cách chơi sau phách đều sai. Bài sáng tạo dùng gợi ý và tự đánh giá.

**Ca đối chứng** — Với lưới thẳng 4/4, 16 bước đánh số từ 1, mẫu có clap ở bước 5 và 13. Bản thử có clap ở 5 và 14. Với PPQ 2400, vị trí đúng của tiếng thứ hai là tick 7200, bản thử ở tick 7800. Chênh +600 tick tương ứng +150 ms tại 100 BPM. Sửa về bước 13 phải hết lỗi đó. Test cả nốt sớm, sai pitch, thiếu, thừa và đúng biên dung sai. Tính lại theo PPQ thật của tệp.

**Nghiệm thu** — Ở 100 BPM, nhịp 4/4, một ô dài 2,4 giây và một bước 1/16 dài 150 ms. Dùng fixture lệch đúng một bước để kiểm tra chiều và độ lệch. Kiểm tra kéo nốt ở mép lưới, tự do, hoàn tác, đổi BPM, lưu nháp, nhập lại MIDI đã xuất và dừng âm khi rời trang.

### 5.4. Phòng thực hành mô phỏng quy trình FL Studio

Tạo khu vực “Thực hành DAW” liên thông với Piano Roll. Dùng giao diện riêng, tên thao tác quen thuộc và âm thanh tổng hợp hợp lệ. Ghi rõ đây là mô phỏng học tập. Người dùng không cần cài FL Studio, mua plugin hoặc cấp quyền điều khiển máy. Không tuyên bố mở hoặc lưu được tệp FLP.

- Dùng lại logic của coach/beat_lab.py, đối chiếu hành vi beat_lab_ui.py và xây giao diện React mới với bốn bè Kick, Clap, HiHat, Bass, 16 bước mỗi ô 4/4. Cho nghe từng bè, solo, mute, đổi âm lượng, sao chép và chỉnh nhịp. Dùng chung dữ liệu giữa lưới bước, Piano Roll và audio, tránh hai phiên bản lệch nhau.
- Hỗ trợ tạo, đặt tên, nhân bản và tách pattern. Có Playlist tối thiểu 4 ô nhịp, kéo thả hoặc nút đặt clip, di chuyển, nhân bản, cắt ngắn và xóa. Phân biệt PAT phát pattern đang chọn và SONG phát Playlist. Có tín hiệu âm lượng, chỉ báo mute/solo, thông báo dễ hiểu khi phát nhưng không có tiếng.
- Giữ khả năng xuất WAV/MIDI và mở lại dữ liệu đã hỗ trợ. Lưu bài mô phỏng để tiếp tục sau khi mở lại. Khi chuyển trang hoặc mở trình phát khác, dừng âm thanh trước đó. Có chế độ làm theo hướng dẫn từng bước và chế độ tự luyện.

Triển khai ít nhất 5 nhiệm vụ độc lập, mỗi nhiệm vụ có trạng thái đầu, mẫu nghe, gợi ý, điều kiện xác nhận bằng dữ liệu, nút làm lại và hướng dẫn chuyển thao tác sang FL Studio.

| Nhiệm vụ | Cách xác nhận |
| --- | --- |
| Đặt clap vào phách 2 và 4 | Với lưới 16 bước đánh số từ 1, clap nằm ở bước 5 và 13 theo mẫu bài này |
| Tách hi-hat khỏi pattern Clap | Pattern riêng giữ đúng vị trí hi-hat, Clap còn nguyên, phát SONG không bị nhân đôi tiếng |
| Sửa tình huống mất tiếng | Tìm đúng track đang mute trên Playlist, bật lại để SONG có tín hiệu, giữ nguyên nốt |
| Sửa bass bị dài | Rút đuôi đúng nốt, giữ nguyên thời điểm bắt đầu và cao độ, nghe A/B sau sửa |
| Phối một đoạn 4 ô nhịp | Sắp xếp các clip theo mẫu, tạo một biến thể ở ô cuối, phát đúng vùng trong SONG và mở lại bản đã lưu |

Cung cấp ít nhất một mẫu R&B và một mẫu Trap để người học chọn. Phân biệt yêu cầu cụ thể của bài với quy tắc thể loại. Nếu hướng dẫn thao tác thật phụ thuộc phiên bản FL Studio, đối chiếu tài liệu chính thức hoặc ghi rõ giới hạn, không bịa phím tắt.

**Nghiệm thu** — Chạy đủ 5 nhiệm vụ bằng trình duyệt. Kiểm tra PAT/SONG, mute/solo, nốt đầu và cuối, phát lặp nhiều vòng, không nhân đôi audio sau khi chuyển trang, khôi phục sau khi đóng ứng dụng. Xác minh tín hiệu phát bằng đo audio hoặc dữ liệu PCM ngoài việc nhìn biểu tượng phát.

### 5.5. Màn hình hoàn thành và phản hồi cá nhân hóa

- Sau khi nộp bài, phân biệt “Đã luyện”, “Cần thử lại”, “Đạt mục tiêu bài này” và “Đã lưu đủ bước”. Chỉ dùng trạng thái thành thạo theo cơ chế minh chứng hiện có. Không hiển thị thành công, bật hiệu ứng hoặc cộng XP nếu lưu thất bại.
- Dựa trên dữ liệu thật, hiển thị một việc đã làm tốt, một điểm ưu tiên sửa, thao tác cụ thể và nút nghe lại. Ví dụ, khi đo được đúng chênh lệch, viết “Clap thứ hai vào trễ 150 ms. Ở 100 BPM, kéo sang trái một ô 1/16 rồi nghe lại.” Nếu không có lần trước thì ghi “Lần luyện đầu tiên”. Nếu thiếu dữ liệu thì nói rõ cần thêm gì.
- Với bản đã sửa, cho so sánh trước và sau cùng đoạn, hiển thị thay đổi có đơn vị và giới hạn kết luận. Nếu kết quả đạt hết, gợi ý một biến thể khó hơn. Không bịa lỗi cho đủ nội dung. Chỉ hiển thị XP mới thực nhận, tiến độ và lịch ôn có thật.
- Một nút chính theo tình huống, “Sửa và nghe lại” hoặc “Học bài tiếp theo”. Có lối về Phòng học và xem lại kết quả. Giữ đúng bản nháp khi quay lại. Hiệu ứng ngắn, tắt được, không tự phát âm thanh, không chặn thao tác. Hiển thị lời động viên cụ thể thay cho khen chung chung.

**Nghiệm thu** — Kiểm tra lần đầu, làm sai, sửa đúng, làm lại bài đã đạt, ôn đúng hạn, không còn bài tiếp theo, không có bản trước và lỗi ghi dữ liệu. Gợi ý phải dẫn tới đúng bài hoặc đoạn cần sửa.

## 6. Thứ tự thi công và kiểm thử từng giai đoạn

**Quy trình lặp bắt buộc ở mọi giai đoạn** — Xác định tiêu chí trước khi sửa, triển khai một phần dùng được, viết test, chạy test liên quan, khởi động bản vừa sửa, thao tác thực tế, xem kết quả và sửa lỗi. Chạy lại ca từng lỗi cùng hồi quy liên quan. Ghi vào `TASKS.md` và `docs/v2/ACCEPTANCE.md` trước khi chuyển mốc. Sau P1, mọi thay đổi giao diện phải được kiểm tra ít nhất ở desktop và mobile. Mỗi mốc có commit riêng khi khả thi.

Dùng trạng thái “Chưa làm”, “Đang làm”, “Đạt”, “Bị chặn” hoặc “Chưa kiểm chứng”. Không đánh dấu đạt nếu thiếu bằng chứng bắt buộc. Nếu lỗi nằm ở bước nền, sửa trước khi mở rộng phần phụ thuộc. Vẫn tiếp tục các việc độc lập. Không dừng xin xác nhận sau mỗi mốc.

### P0 · Khảo sát, đo bản cũ và thử khôi phục

**Làm** — Chạy baseline trong môi trường cô lập, lập bảng đối chiếu tính năng, đường dẫn DB và phụ thuộc. Kiểm kê 20 trang và 65 bài ở mốc tham chiếu, lấy số thực từ phiên bản đang chạy. Lưu ảnh Hôm nay, bài đầu, Luyện tai, công cụ phân tích và lịch sử với dữ liệu giả lập. Đo số thao tác tới lần nghe đầu, vị trí nút phát, vị trí lưu và chiều dài bài.

**Kiểm thử** — Chạy pytest V1, thử browser hiện có. Mở DB mới và DB theo schema cũ với dữ liệu giả lập. Tạo snapshot, phục hồi vào thư mục khác, đối chiếu ID, số bản ghi, nội dung ghi chú, thời điểm, tiến độ và khả năng mở lại bằng V1. Thử snapshot hỏng mà DB đích vẫn nguyên vẹn.

**Đạt khi** — Có baseline, bảng đối chiếu, kế hoạch chuyển đổi và cách quay về V1 đã thử. Phân biệt lỗi có sẵn và lỗi phát sinh. Không tác động DB thật.

### P1 · Thiết kế và prototype tương tác

**Làm** — Xây bộ thành phần và một prototype React chạy được. Thiết kế Hôm nay cho người mới và người quay lại, bài học tập trung, bài clap, kết quả sai/đúng và hành trình thu gọn. Dùng fixture cục bộ có nhãn. Phát được mẫu thật bằng nút. Ghi quyết định vào `docs/v2/DESIGN.md` cùng hình ảnh trước và sau.

**Kiểm thử** — Chạy kiểm tra kiểu, build, test component và Playwright. Dùng bàn phím và cảm ứng giả lập để đi trọn luồng. Kiểm tra đủ các kích thước ở mục 3, focus, chữ dài, giảm chuyển động, độ tương phản và trạng thái lỗi. Đo vị trí nút nghe và số lần bấm.

**Đạt khi** — Người học có thể nghe trong tối đa hai thao tác từ Hôm nay, không phải mở expander. Không có nút giả trong luồng mẫu. Phân biệt rõ prototype với bản đã lưu dữ liệu thật.

### P2 · Nối React, FastAPI và SQLite

**Làm** — Tách dịch vụ Python, thêm API có kiểu, migration bảng mới và cơ chế khởi động. Thay dữ liệu mẫu của Hôm nay và bài mẫu bằng dữ liệu server. Thêm test hợp đồng, kiểm soát phiên bản nháp và xử lý lỗi.

**Kiểm thử** — So sánh cùng fixture giữa Python hiện tại và API mới cho danh sách bài, thứ tự tiên quyết, gợi ý và tiến độ. Test request sai, ID không tồn tại, tệp hỏng, DB chỉ đọc, ghi hai tab, request lặp, migration chạy hai lần và khôi phục. Tắt server khi lưu, khởi động lại rồi thử lại. Kiểm tra API và UI cùng đọc đúng DB tạm.

**Đạt khi** — Đọc, sửa, lưu và mở lại qua UI thật sau khi khởi động lại backend. Lỗi lưu không làm mất nháp. Ứng dụng Streamlit vẫn chạy với dữ liệu tương thích.

### P3 · Điều hướng, Hôm nay và buổi học đầu tiên

**Làm** — Hoàn thiện 5 khu vực chính, thiết lập tùy chọn, chọn mục tiêu, tìm kiếm, tiếp tục, nghe A/B, ghi thêm phút, hiển thị tiến độ tuần và liên kết tới bản xuất gần nhất. Chỉ hiển thị điểm đến dùng được. Chức năng đang chuyển có thể mở riêng V1 với nhãn rõ ràng trong bản phát triển. Xóa liên kết tạm trước khi chuyển mặc định.

**Kiểm thử** — Thử dữ liệu trống, bài dở, bài đã xong, mục tiêu chưa chọn, ghi thêm 15 phút có và không gắn với bài, đổi ngày UTC+7, Back, refresh, tìm không dấu và mở thẳng URL. Xác nhận trả lời thử thách nghe không tự làm xong bài.

**Đạt khi** — Mọi đường vào bài giữ đúng ID. Sau lưu và quay lại, tiêu đề và hành động chính nằm trong tầm nhìn, nhật ký không cộng hai lần.

### P4 · Một bài học hoàn chỉnh từ đầu đến cuối

**Làm** — Dùng bài clap 100 BPM cho một phần hoạt động thật của Piano Roll và phản hồi. Phát mẫu, sửa nốt, nghe bản của tôi, kiểm tra, nhận phản hồi, thử lại, so sánh, lưu, mở lại và đi tới bài tiếp theo. Lấy dữ liệu từ API và quy tắc thật. Giữ lại bản trước để so sánh. Chuẩn bị sự kiện lượt nộp cho P5. Không hiện điểm thưởng chưa tính.

**Kiểm thử** — Thử ca đối chứng 5.3, một lỗi sớm, trường hợp không có nốt, đã đúng và hủy thao tác. Đo tín hiệu hoặc dữ liệu kết xuất. Kiểm tra lưu nháp khi đang sai, đóng ứng dụng rồi sửa tiếp, mô phỏng lỗi ghi và gửi lại. Đo lại trải nghiệm theo P0.

**Đạt khi** — Một test E2E có thể thực hiện trọn vòng học bằng thao tác UI, không cần sửa DB, không mock kết quả. Có bằng chứng trước/sau và không có thao tác tự xác nhận thay cho kết quả đã đo. Chỉ sau mốc này mới nhân rộng giao diện bài học.

### P5 · Hành trình, XP, chuỗi và phản hồi dùng chung

**Làm** — Hoàn thành 5.1, 5.2 và phần dùng chung của 5.5. Chuyển giao diện giáo trình, gợi ý, đánh dấu, ôn tập và minh chứng sang React. Phân loại từng bài theo cách thực hành, dùng nội dung hiện có, ghi rõ phần cần thực hiện trong DAW bên ngoài. Giữ nguyên bài chưa có bộ đo tự động ở dạng tự kiểm tra có hướng dẫn. Không tự gán điểm đo.

**Kiểm thử** — Chạy kiểm tra dữ liệu toàn bộ ID bài và quan hệ tiên quyết, phát hiện vòng lặp, liên kết hỏng, thiếu tài nguyên, ghi đè tiến độ. Chạy các ca 5.1, 5.2 và 5.5. Test đồng thời từ hai tab, rollback khi ghi XP bị lỗi, đủ bốn điều kiện thành tích bằng fixture, chuỗi ngày và lịch ôn.

**Đạt khi** — Các bài có thể mở từ bản đồ, kết quả được đối chiếu ở cả ba nơi Hôm nay, Hành trình và Tiến độ. Không lẫn điểm thưởng, tự đánh dấu và minh chứng. Thành tích cần môi trường DAW phải kiểm tra lại qua UI tại P6.

### P6 · Piano Roll đầy đủ và phòng thực hành DAW

**Làm** — Hoàn thành 5.3 và 5.4, tích hợp màn kết quả, XP và mở lại nháp vào mọi bài có kiểm tra. Hoàn thiện ít nhất 3 bài Piano Roll và 5 nhiệm vụ DAW. Khi hai nhiệm vụ có cùng nội dung, tái sử dụng dữ liệu và tránh thưởng trùng cho cùng mục tiêu. Kiểm tra trải nghiệm với chuột, bàn phím và thao tác chạm.

**Kiểm thử** — Chạy các ca 5.3–5.5. Kiểm tra round-trip giữa lưới bước, Piano Roll, Playlist, tệp MIDI và mở lại dự án. So âm thanh kết xuất với lịch sự kiện dự kiến, kiểm tra thời lượng, đuôi nốt, điểm nối vòng lặp, mute/solo và phát SONG không nhân đôi. Thử ít nhất 20 vòng lặp và 20 lần chuyển bài, kiểm tra âm treo, listener hoặc lịch phát tích lũy. Test luồng không có MIDI vật lý. Phân biệt thiết bị thật và mô phỏng trong báo cáo.

**Đạt khi** — Có thể tạo một đoạn 4 ô nhịp từ đầu, sửa, nghe, xuất và mở lại. Có kết quả đo cho âm thanh, bằng chứng nhận thành tích đúng và khôi phục được nháp sau khi thoát.

### P7 · Chuyển toàn bộ công cụ và hoàn thiện giao diện

**Làm** — Hoàn tất bảng đối chiếu V1, gồm luyện tai, bài tập, gia sư hiện có, phân tích, chấm bài, đối chiếu, lịch sử, quản lý dữ liệu, phục hồi, nhập CSV, phụ trợ và chức năng nâng cao. Dùng chung thiết kế và trình phát. Kiểm tra cả tính năng ít dùng bằng cách đọc menu, mã và test cũ. Thêm test Playwright riêng cho React. Test trình duyệt V1 không đủ xác minh V2.

**Kiểm thử** — Cùng bộ tệp giả lập, so sánh các phép đo V1 và V2 với dung sai ghi rõ, giữ đơn vị, mốc audio, cảnh báo và giới hạn kết luận. Thử WAV 120/300 giây, đoạn cuối 10 giây, phiên bản A/B, ABX, metadata, MIDI, CSV, xuất và phục hồi. Chạy kiểm thử không mạng cho các luồng cục bộ và kiểm tra các URL sâu sau khi reload.

**Đạt khi** — Từng hàng trong PARITY.md có hành vi tương đương đã kiểm chứng. Không còn chức năng bắt buộc phụ thuộc giao diện V1, dữ liệu giả, nút chết hoặc màn “sắp ra mắt”. Nếu thiếu chức năng quan trọng, giữ V1 là mặc định.

### P8 · Nghiệm thu Windows, chuyển mặc định và đường lui

**Làm** — Cập nhật launcher, bộ cài, bản phân phối, tài liệu và CI. Tạo lệnh chạy V2 riêng trước, giữ lệnh V1 riêng. Chỉ đổi mặc định khi đủ điều kiện ở mục 7. Kiểm tra tiến trình dừng sạch, cổng đang bận, trình duyệt chưa mở, môi trường mới và nâng cấp từ V1. Ghi quyết định chuyển đổi trong báo cáo.

**Kiểm thử** — Chạy toàn bộ Python, frontend, Playwright, hồi quy V1, kiểm tra bản phát hành Windows với Python 3.11 và Edge hoặc Chromium. Cài sạch trong thư mục có dấu và khoảng trắng, mở bằng nhấp đúp, chạy lại khi ngắt mạng, thử cả nâng cấp, đóng mở, khôi phục, quay lại V1 rồi trở về V2 trên DB thử. Xác nhận dữ liệu tạo trong V2 còn nguyên sau vòng kiểm tra. Không tự phục hồi một snapshot cũ đè lên dữ liệu mới.

**Đạt khi** — Có bằng chứng chạy Windows thật hoặc CI Windows tương ứng. Nếu chỉ kiểm tra được Linux, vẫn hoàn thành code, test, gói thử và cấu hình CI, ghi rõ phần Windows còn mở. Giữ nguyên launcher mặc định cho đến khi xác minh được. Chưa chuyển sang AI.

## 7. Lệnh chạy, bằng chứng và quyết định phát hành

### Lệnh tham chiếu

Xác nhận môi trường, phiên bản và lệnh có thật trước khi chạy. Các lệnh V1 sau dành cho thư mục kiểm thử cô lập với Python 3.11 đã kích hoạt, chạy từ thư mục gốc. Không khởi chạy V1 trong thư mục có thư viện cá nhân cho mục đích kiểm thử. Kiểm tra yêu cầu trình duyệt và Node trong repo.

```bash
python -m pytest -q -rs
python tests/browser_abx.py --capture before
python tests/browser_abx.py --full
python tests/browser_abx.py --weekly
python tests/browser_abx.py --long
python tests/browser_abx.py --questions
git diff --check
```

Khi cần quan sát V1 thủ công, dùng terminal riêng chạy `python -m streamlit run app.py --server.address 127.0.0.1` trong bản sao tách biệt. Các kịch bản browser V1 có cơ chế dựng máy chủ thử riêng. Không sửa test V1 để biến lỗi thành pass.

Thiết lập các lệnh V2 sau hoặc lệnh tương đương có ghi trong README. Đây là giao diện lệnh cần tạo mới nếu repo chưa có. Dùng một package manager và một lockfile. Từ P1, tạo lockfile trước khi dùng npm ci. Từ P2, cấu hình E2E tự mở API và UI bằng cổng test cùng thư viện tạm. Đóng đúng tiến trình do test tạo ra.

```bash
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend run typecheck
npm --prefix frontend run test:unit
npm --prefix frontend run build
npm --prefix frontend run test:e2e
python -m pytest -q -rs
git diff --check
```

Chạy phát triển ở hai terminal riêng, ví dụ `python -m uvicorn api.main:app --host 127.0.0.1 --port 8765` và `npm --prefix frontend run dev` sau khi cấu hình DB phát triển. Bản phát hành dùng một launcher cho người học. Giữ quy trình cài đặt nhất quán với repo. Thêm job CI cho React, hợp đồng API, bài học mẫu và cài đặt Windows. Không hạ mức yêu cầu của CI hiện hành.

### Kịch bản nghiệm thu xuyên suốt

Thực hiện qua UI trên bản build thật với DB mới, rồi lặp phần thích hợp trên bản nâng cấp có dữ liệu cũ.

1. Mở Hôm nay, bỏ qua thiết lập, vào bài clap bằng tối đa hai thao tác tới khi phát âm thanh. Chọn mẫu R&B và mục tiêu groove trong luồng phù hợp.
2. Tạo lỗi clap thứ hai ở bước 14 thay vì 13 tại 100 BPM. Nghe, nộp, xác nhận gợi ý đúng hướng và số đo. Tải lại khi đang sai rồi dịch nốt về 13, nghe A/B và nộp lại.
3. Kiểm tra điểm lần đầu, điểm sau khi sửa và điểm khi gửi lặp. Mở thêm một tab. Không cộng thêm XP cho cùng lần nộp. Kiểm tra thay đổi trên bản đồ, lịch sử và trang chủ.
4. Tách hi-hat khỏi pattern Clap, sửa một track đang mute, cắt đuôi bass, tạo biến thể cuối đoạn rồi phát SONG đủ 4 ô. Xuất WAV và MIDI, kiểm tra độ dài, âm thanh và nốt khi mở lại.
5. Rời bài rồi quay lại. Tắt backend trong lúc lưu, xác nhận nháp chưa mất, khởi động lại, thử lại và kiểm tra không có hai bản ghi. Kiểm tra lỗi đầu vào và trường hợp chưa đủ minh chứng.
6. Dùng đồng hồ thử cho thời điểm qua nửa đêm UTC+7, thử ngày có luyện và ngày nghỉ. Sao lưu và phục hồi vào thư viện khác. Mở lại app, đối chiếu ghi chú, sự kiện, điểm, bản nháp, lịch ôn, dự án, trạng thái tiếp tục và đường dẫn tới bài sau.

### Bằng chứng cần giữ

- `TASKS.md` chứa bảng P0–P8 với kết quả, rủi ro, bước tiếp theo. Cập nhật sau mỗi phần làm được. `docs/v2/PARITY.md` theo dõi toàn bộ chức năng V1. `docs/v2/DESIGN.md` ghi quyết định giao diện. `docs/v2/ACCEPTANCE.md` tổng hợp cách tái hiện và bằng chứng.
- Mỗi ca ghi phiên bản, môi trường, fixture, thao tác hoặc lệnh thực chạy, kỳ vọng, quan sát, kết quả, giới hạn và đường dẫn log/ảnh. Lưu ảnh desktop và mobile từ trình duyệt thật với dữ liệu thử. Tách “đã kiểm tra ảnh”, “đã đo tín hiệu”, “đã nghe bởi người thử” và “đã thử với người học”. Không tuyên bố đã nghe nếu chỉ đo mẫu PCM.
- Ghi riêng số test đạt, lỗi, bỏ qua và chưa chạy. Kèm lý do, lỗi có từ baseline và phần chưa xác minh. Không dùng số test cũ để mô tả kết quả mới. Không xóa test, giảm assertion, tăng timeout tùy tiện hoặc đổi fixture để che lỗi.
- Cập nhật `README.md` bằng tiếng Việt cho cài từ source, chạy bản Windows, mở lại V1, vị trí dữ liệu, backup, restore và xử lý lỗi. Không commit database cá nhân, WAV người dùng, token, môi trường ảo, node_modules hoặc log riêng tư. Tệp bằng chứng lớn nên được giữ trong artifact kiểm thử.

### Điều kiện chuyển sang V2 mặc định

Chỉ chuyển khi toàn bộ 5 tính năng có dữ liệu thật và test đạt, bảng đối chiếu không còn chức năng thiếu, luồng chính hoạt động trên desktop và mobile, bộ cài Windows đã qua kiểm tra, có bằng chứng sao lưu và quay lui, không còn lỗi làm mất dữ liệu, sai kết quả học tập, âm bị treo hoặc chặn luồng học. Nếu còn một điều kiện chưa đạt, giữ V2 ở chế độ chạy thử riêng và nói rõ việc còn thiếu. Cải thiện động lực học dài hạn vẫn là giả thuyết cần người dùng thật đánh giá.

### Tiếp tục qua nhiều lượt Codex

Trước khi hết ngữ cảnh hoặc khi phải tạm dừng, cập nhật `docs/v2/HANDOFF.md`. Ghi nhánh, commit gần nhất, thay đổi chưa commit, mốc hiện tại, phần hoàn tất, lỗi tái hiện được, test đã chạy, trạng thái DB thử, câu lệnh khởi động và hành động đầu tiên của phiên sau. Không chứa bí mật. Khi bắt đầu lại, đọc tài liệu này, kiểm tra Git và test liên quan, tiếp tục từ phần đầu tiên chưa đạt. Nếu còn khả năng làm việc, tiếp tục ngay trong phiên hiện tại.

### Báo cáo cuối cho tôi

Viết ngắn bằng tiếng Việt. Nêu cách mở bản có thể dùng ngay, trạng thái từng tính năng, ảnh trước/sau, kết quả test theo nhóm, commit, cách quay lại bản cũ và phần chưa kiểm chứng. Nêu rõ đang chạy thử riêng hay đã đổi mặc định. Không báo đã push, triển khai lên máy tôi hoặc hoàn tất kiểm thử người thật nếu thiếu bằng chứng.

**Bắt đầu ngay từ P0. Hãy triển khai, chạy thử, sửa lỗi và tiếp tục đến P8 trong phạm vi thực tế có thể thực hiện.**
