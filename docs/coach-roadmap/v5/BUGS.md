# BUGS · PC 5.x

## 5.0 · từ 4d92e2a

leaveRed mất nội dung hoặc thiếu lựa chọn ở 4 đường. leaveGreen trùng thông báo và lỗi chỉ mục khi tệp đang đổi. leaveFix PASS 14/14. audioRed Dm9 sai đã sửa, 5 câu sáng tác còn FAIL đến 5.2. Chờ người duyệt 35 bài, 12 bài pilot, xuất FL, MRR 4.0 FAIL.

## 5.1 · từ 5c3b92b

Tải máy thay đổi do chạy kiểm thử. Không dùng độ trễ để kết luận ưu thế tuyệt đối. preview50 PASS.

## 5.2 · từ 725a833

green52 11 lỗi do làm → lam bị đọc thành La thứ. ui51 lỗi cùng nguyên nhân. front52 trượt 5 selector, fix52 dùng combobox và giữ nguyên giá trị kỳ vọng. limits52 18/19 do kiểm chữ tempo thay vì nguồn fl-tempo. Sửa kiểm nguồn và trạng thái, đợi suite52. pc50 141/145, 2 startup và 2 lỗi lúc tải cao, theo dõi pc52.

## 5.2 · sự cố hiển thị · từ aa6ed68

suite50 PASS 2716 (2 cảnh báo). suite52 bị dừng sau hai lỗi phân loại Trap/Pop. lightRed tái hiện 2/71, đã sửa. pc52 bị dừng sau 25 ca qua. headless52 không đọc được dòng lệnh vì Edge yêu cầu cờ automation. Đã bổ sung cờ trong môi trường kiểm thử.

## 5.3 · CPU · từ 6ae6a5e

intake53 thiếu revision cho 356 hàng, đã thêm checksum bài. corpus53 lọc nhầm ngày trong phiếu, đã sửa. Thiếu quyền và nhóm độc lập. Chưa đánh giá lại đa ngôn ngữ hoặc tập khóa.

## 5.4–5.5 · chỉ CPU · từ 22d095b

Tạm dừng fine-tuning và CUDA theo yêu cầu. Thiếu quyền, không có lô chính thức. Không có số đo throughput hoặc loss.

## 5.6 · CPU · từ ee6d884

0/12 pilot. MIDI minh họa thời điểm, chưa có xác nhận nghe độc lập. Không quy độ lệch thành lỗi bắt buộc sửa.

## 5.7 · PC beta · từ 5c9cd71

Cảnh báo Vite chunk chính 569,32 kB. Chưa chạy lại toàn bộ PC/backend sau khi tạm dừng. Không dùng kết quả mở thay cho nghiệm thu khóa hoặc người thật.

## 5.7 · GPU có giám sát · từ 4f8c5dd

Chưa kết luận nguyên nhân màn hình chớp. Phép phân loại riêng chỉ đạt 9/17. Không tự đổi mặc định.

## 5.5 · diễn tập sau cấp phép · từ 8ae348e

CPU lần đầu khác checksum do thứ tự metadata, đã sửa và chạy lại. Không có bằng chứng model sản phẩm tốt hơn. Không có dữ liệu đủ quyền, không thuê GPU.

## 5.7 · kiểm dữ liệu · từ 9187b2c

genresRed FAIL 18/374 vì nhãn thể loại có nhiều định dạng. Đã sửa và kiểm đủ 374. Không có chữ ký hoặc quyền được tạo thay người duyệt.

## 5.7 · giao diện và truy xuất · từ d116b50

placementRed FAIL thiếu cảnh báo. placementGreen qua và đã xem ảnh 1280×720, không gọi model khi đổi tùy chọn. Độ phủ MiniLM thấp, xem RETRIEVAL.md.

## 5.7 · PC và huấn luyện ngoại tuyến · từ 60b0340

peft57 lỗi tạo thư mục cha, peftFix57 PASS. resumeRed57 thiếu cơ chế ghi bước an toàn, đã kiểm lỗi ghi, dừng, thiếu đĩa và sửa bước. readiness-jzxtcz2i và matrixRed57 FAIL do tra bảng mã thoát bằng dict. Đã tách trạng thái tạo báo cáo khỏi quyết định thuê.

## 5.6–5.7 · nghe giấu nhãn · từ 0011812

Trước đây chỉ so tên đường dẫn và chưa có lệnh nghe hai lượt. Đã chặn trùng nội dung, đối chiếu cửa sổ nghe, mức RMS và trạng thái thu hồi trước khi ghi lựa chọn.

## 5.7 · cách ly model và sửa đường giảng bài · từ e364bea

backend57 2755 qua, 2 trượt. Ca readiness đã nạp mã cũ trước lúc sửa. Ca hợp âm đảo bị bộ phân loại chiếm lượt. isolateRed57 bắt thêm kết nối Ollama từ kiểm thử Rê thứ, isolateGreen57 297/298, còn lỗi hợp âm đảo. Xem DISPLAY.md.

## 5.7 · xác minh trực tiếp · từ ab37a02

Cảnh báo deprecation của Starlette/AnyIO và Streamlit/Altair còn xuất hiện. lessonOffline57 dùng sai tên cấp độ khi chạy probe, đã sửa thành new. Không tính lượt parser là thành công của model.

## 5.7 · bàn giao Windows beta · từ 61fc074

Giữ nguyên hai kết quả truy xuất FAIL. Không có bài pilot, bản xuất FL thật, đánh giá người thật cho 35 bài hoặc dữ liệu huấn luyện đủ quyền. Cài sạch dựa trên cache phụ thuộc của máy, chưa kiểm tra Linux.

## 5.7 · xuất WAV FL Studio 2026 · từ ac24c4e

renderRed FAIL vì gợi ý hạ gain ngay cả khi đỉnh thấp. Đã điều kiện hóa bước sửa và bổ sung giới hạn, kiểm tra nghe lại cho tệp im lặng.

## 5.3 · biên soạn bổ sung và đối chiếu nguồn · từ cbe4632

sourceGreen lỗi biểu thức chuẩn hóa. publicSources57 thiếu checksum ở 2 mục cũ, đã bổ sung nhận diện phiên bản từ bản ghi. editorGreen57 bị lọc nhầm độ trễ thập phân dài, giữ bộ lọc riêng tư và chuẩn hóa độ chính xác đo.

## 5.7 · Giảng thao tác FL Studio và kiểm phiếu độc lập · từ 249522a

controlsRed 8/17 trượt. controlsGreen 16 lỗi vì gọi hàm ngoài phạm vi. controlsFix còn xung đột giữa dời nốt và chỉnh độ dài. controlsPass57 17/17. Ảnh controlsEdge57 cho thấy tìm đúng bài vẫn có thể dẫn sang bài bass. coachStepsRed 8 trượt, coachStepsGreen còn 8 do gắn bằng chứng trùng hoặc sai trường, coachStepsFix đạt 17/17. Kiểm tra cả hướng dẫn, cách tự đối chiếu và từng trích dẫn. panelRed57 thiếu module, panelFix57 qua. bookRed57 1 lỗi do thiếu kiểm HTML. Đã so lại toàn trang cùng phiên bản từng hàng. oldSheet57 từ chối phiếu cũ đúng dự kiến, mã 1.
