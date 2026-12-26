# Đo tại máy phát triển

Intel Core i5-12400F, RAM 32 GB, Edge headless tắt GPU, 1366×768, một worker cho bài đo. Cùng phép đo trong frontend/e2e/performance10.spec.ts. Mốc 9.1 dùng pcTime91. Lượt 10.0 v10mergeUI đã có nhạc cụ, phối bè và giọng. Chạy song song với pytest và có thêm kiểm giáo trình ở lượt 10.0. Một mẫu mỗi lượt, các tiến trình nền khác nhau. Số dưới đây dùng để tìm điểm cần đo sâu hơn.

| Phép đo | 9.1 | 10.0 v10mergeUI |
|---|---:|---:|
| Mở Hôm nay tới .continueSelf | 306 ms | 267 ms |
| Điều hướng tải lại Luyện tập tới pad hiện | 318 ms | 346 ms |
| Click Kick tới gọi start đầu tiên | 55,2 ms | 26,2 ms |
| Trung vị 5 lần tiếp | 2,3 ms | 3,0 ms |
| ScriptDuration | 94,27 ms | 72,346 ms |
| JS heap ở cuối | 6.913.124 byte | 10.362.568 byte |
| Toàn bộ thư mục dist | 974.273 byte | 1.085.365 byte |

Thời gian từ khi click tới gọi start bao gồm chuyển trạng thái, tạo nguồn âm và hai biến thể chưa được đệm ở lần 2 và 3. Chưa bao gồm DAC, loa, thời gian khởi động Python hay độ trễ của thiết bị. Đo JS heap ngay cuối bài không chứng minh có hoặc không rò bộ nhớ. Không suy ra phần trăm cải thiện chung. Kiểm thêm trên máy yếu và khi chạy dài.

## Chi phí dựng tiếng

```powershell
frontend/node_modules/.bin/esbuild.cmd frontend/scripts/bench-bank.ts --bundle --platform=node --outfile=.local-grading/bench10.cjs
node .local-grading/bench10.cjs
```

Một lượt làm nóng, sau đó 15 vòng, mỗi vòng tạo đủ 12 pad. Mã 9.1 từ legacyDrum, 10.0 dùng Pop, biến thể đầu tiên, lực 100/127. Đo khi các bài kiểm đang chạy. 9.1 tạo 687.936 byte PCM tại 22.050 Hz, trung vị 22,01 ms mỗi vòng, CPU tiến trình 250 ms cho cả 15 vòng. 10.0 tạo 1.253.760 byte tại 48.000 Hz với đuôi riêng, trung vị 54,07 ms, CPU 812 ms. Khi tái sử dụng cùng mảng qua PcmCache, trung vị 0,0017 ms và số đọc CPU thấp hơn độ phân giải bộ đếm. Thời gian này chỉ đo tìm lại mảng, chưa sao chép vào AudioBuffer, trộn hoặc phát tín hiệu. Mỗi cache giới hạn 8 MiB.

Không kèm tệp sample thu sẵn. Chi phí dựng lần đầu và dung lượng PCM cao hơn do thay đổi thiết kế. Các lượt gõ thay đổi bộ, lực, tốc độ mẫu hoặc biến thể có thể cần dựng lại. Cách kiểm là gõ cùng một pad ít nhất sáu lần và lặp lại sau khi đổi bộ.

## Lượt giao diện cuối

rc10latest dùng hai worker, với phiên kiểm khác cũng đang chạy. Thời gian Hôm nay 511 ms sau khi thêm bước chờ đọc mục lục và sổ, Luyện tập 281 ms, Kick lần đầu 25,3 ms, trung vị 5 lần tiếp 2,9 ms. ScriptDuration 78,658 ms, JS heap cuối 8.311.988 byte, dist 1.098.373 byte. Phần dựng năm bè 24 ô V-Pop trong worker báo 718 ms. Cùng lượt kiểm năm nguồn dùng một thời điểm start và xuất WAV, MIDI. Thời gian đo worker không bao gồm thời gian tải xuống hoặc nghe. Mốc Hôm nay nay đợi dữ liệu tiêu đề và liên kết thực, trước đây có thể đọc được liên kết khi chưa có tiến độ. Vì vậy không so hai giá trị đó như cùng một phép đo hoàn tất tác vụ.

rc10perf lặp ba lần sau khi các bộ khác kết thúc. Hôm nay mất 451, 457 và 488 ms. Luyện tập mất 177, 169 và 168 ms. Trung vị ba lượt là 46,3 ms từ nhấn Kick tới lệnh start lần đầu và 2,4 ms cho trung vị lần tiếp. ScriptDuration trung vị 84,776 ms và JS heap trung vị 7.673.200 byte. Dùng bộ đo này để đối chiếu khi thay đổi phiên bản tiếp theo.

## Chi phí bước nghe trong sổ

So hai lượt dựng rc10web và finalEar10. Tổng frontend/dist từ 1.098.373 byte ở lần đo rc10latest lên 1.135.673 byte, tăng 37.300 byte. JS của SelfStudy tăng từ 80,72 kB lên 114,55 kB trước nén, từ 27,56 kB lên 39,49 kB gzip. Thư viện xuất MIDI được tách thành tệp arrange10 chung 5,08 kB. Việc dựng ví dụ chỉ chạy khi hiển thị đúng bước. Dùng WAV riêng chỉ đọc tiêu đề và hai đoạn dài tối đa 12 giây. Với stereo 96 kHz, hai đoạn Float32 cần tối đa 18.432.000 byte cho mảng mẫu trước các bản sao phát, dữ liệu đọc và bộ nhớ tạm.

deskLong10 chạy trên bản cài tách biệt. Tín hiệu kiểm 24 giây stereo, hai nửa khác tần số, hai kênh ngược dấu. Đã mở hai đoạn 12 giây, gộp mono khóa trả lời X vì triệt tiêu, mở stereo và phát lại. Đổi mốc sau mỗi lần phát và kiểm không còn AudioContext ở trạng thái running, lặp tám lần với đoạn một giây. Chưa đo bộ nhớ tiến trình sau hàng giờ hoặc độ trễ tại đầu ra vật lý.

## Thời điểm hiển thị pad trên Edge

Khi chạy riêng từng gói ba lượt trên máy thử, thời gian từ điều hướng đến lúc Playwright xác nhận nút có trung vị 186 ms ở gói trước (perfPreviousEar10) và 297 ms ở gói mới (perfEar10). Mã nguồn cũng cho 292 ms (perfSourceEar10). Chênh lệch đủ lớn để kiểm lại cách đo. Đã bổ sung một dấu hiệu suất trong trình duyệt tại khung requestAnimationFrame đầu tiên mà nút có kích thước và hiển thị.

| Lượt | Khung đầu thấy nút, ms | Playwright, ms | Trung vị Kick lần đầu / lặp, ms |
|---|---|---|---|
| framePreviousEar10 | 192,2 · 196,1 · 157,5 | 263 · 209 · 176 | 50,2 / 2,6 |
| frameEar10 | 159,9 · 157,6 · 197,0 | 175 · 172 · 314 | 51,2 / 2,1 |

Khoảng đo của hai gói chồng nhau. Mốc 314 ms kèm mốc nội bộ 197 ms, nên chưa thể quy toàn bộ độ trễ chờ của Playwright cho hiển thị. Ba lượt mỗi nhóm chưa đủ kết luận bên nào nhanh hơn. Dấu hiệu đo trong trình duyệt có thể đi trước lúc phần cứng vẽ lên màn hình. Dùng `npm.cmd --prefix frontend run test:e2e:pc -- performance10 --repeat-each=3`, một worker, trỏ DAW_TEST_ROOT đến từng thư mục cài rồi đối chiếu PC_METRICS.
