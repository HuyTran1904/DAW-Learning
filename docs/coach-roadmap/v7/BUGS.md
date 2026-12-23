# BUGS · DAW Learning 7 PC

## 6.4.1 · phủ định và kiểm kê · từ 611ce51

N01–06 sai đích và phát khi bị cấm, H01 ba style chung PCM/MIDI, Q01 lệch task lọt cổng. red641 14 trượt, redEdge641 6 trượt. guard641 trượt 1/181 vì từ chối toàn lượt vẫn giữ chủ đề, đã sửa. Hòa âm hiện ghi rõ chỉ so độ ngân. Bộ v6 thêm tối thiểu train theo task. Chính sách 6.9 kiểm thêm 17 chủ đề và dev/test.

## 6.5 · Sửa lệnh nhiều lượt · từ d81c899

red65 trên d81c899 đạt 66/120, 282/372 lượt, sai trạng thái 72, hỏi đúng 24/30, vi phạm cấm 6. Giữ oracle 3881db72e5c0e3559ccfb897225a20680e907fac9e85b3d8971ae616c9b2380e.

## 6.6 · Chín bài phối · từ 473736e

red66 thiếu chức năng. redTimbre66 trượt vì thay số lượng hi-hat làm đổi tiếng sau ô 4. Cố định seed theo tick và nốt.

## 6.7 · Tìm nguồn và hỏi lại · từ 6e2cb65

red67 7 lỗi gồm 6 trường hợp cần hỏi lại và thiếu phiên bản mục nguồn. before67 sai chuẩn xuống dòng, đã sửa trước lấy baseline.

## 6.8 · Nộp lại bài 8 ô · từ 1e5d3bf

red68 thiếu module. Bài kiểm soát chỉ chấm 16 nốt cùng mục tiêu. Chưa có học viên xác nhận.

## 6.9 · Kho và kiểm tải · từ ef1a045

redLoad69 thiếu số dòng resume. redPolicy69 thiếu chặn phân bố, empty69 đếm rỗng như đạt. Đã sửa. audit69 và coverage69 exit con 2 do thiếu điều kiện.

## 7.0 · Ứng viên PC · từ ee2e5c3

red70 thiếu bộ đối soát. Cảnh báo 575,63 kB ở web68. Chưa xác nhận toàn bộ ứng viên.

## 7.0 · Sửa hồi quy trước khóa · từ 5366846

full70 211904-c9ce5f ở 5366846 trượt 1, qua 3071. melodyRed70 trượt 1/9. redContext70 trượt 2/2 trước sửa. Không dùng kết quả này để khóa.

## 7.0 · Phân biệt nguồn và phiên bản · từ 64a07cc

pc70 214059-78d9a4 ở 64a07cc trượt 2/172 do hai phần dùng chung nhãn và hướng dẫn thiếu tên bản A. Chưa dùng kín.

## 7.0 · Bàn giao beta PC 23/12/2026 · từ 0b09abd

Không còn tái hiện các lỗi ở full70 và pc70 trước. Bộ kín trượt MRR@5 cả hai và Hit@1 của FL. Giữ khóa trên b17bf4fa. Thử nghiệm bổ sung chỉ dùng bộ mở. Hạn chế còn lại được nêu trong READINESS.md và NEXT.md.
