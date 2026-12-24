# Đối chứng tự soạn trên PC

contrast79 ade79a. Khóa 60 đầu vào và tiêu chí trước khi chạy. A tắt, B Qwen 0,5B, C Qwen 4B, D timeout kiểm soát. Mỗi dòng 20 ca. Đúng nghĩa là bảo toàn vòng và phát đúng, trả nguồn đầu dự kiến hoặc hỏi lại, hoặc chọn đúng vùng và số đo. Không tự chấm chất lượng giảng dạy. Tách kết quả được dùng khỏi số câu trả lời thay đổi.

| Nhánh | Đủ điều kiện | Gọi | Hoàn tất | Qua schema | Áp dụng | Lùi ngoại tuyến | Đúng | Thay đổi so với A | p50/p95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|

| A-intent | 16 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 66.7/104.0 |

| A-review | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 6.31/8.39 |

| A-teaching | 16 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 44.94/80.32 |

| B-intent | 16 | 16 | 16 | 16 | 8 | 8 | 20 | 0 | 769.88/1293.97 |

| B-review | 20 | 20 | 20 | 20 | 20 | 0 | 20 | 16 | 1494.34/2135.05 |

| B-teaching | 16 | 16 | 16 | 16 | 16 | 0 | 20 | 16 | 1913.12/2223.97 |

| C-intent | 16 | 16 | 16 | 15 | 14 | 2 | 20 | 0 | 2459.3/7742.07 |

| C-review | 20 | 20 | 20 | 20 | 20 | 0 | 20 | 8 | 5578.06/8515.93 |

| C-teaching | 16 | 16 | 16 | 16 | 16 | 0 | 20 | 16 | 5357.29/6518.68 |

| D-intent | 16 | 0 | 0 | 0 | 0 | 16 | 20 | 0 | 69.89/93.37 |

| D-review | 20 | 0 | 0 | 0 | 0 | 20 | 20 | 0 | 4.82/9.82 |

| D-teaching | 16 | 0 | 0 | 0 | 0 | 16 | 20 | 0 | 36.27/45.23 |

Mỗi nhánh 60/60, sửa đúng thêm 0, làm sai thêm 0. Hai model 104 lượt suy luận, 94 áp dụng. B có 8 đề xuất bị từ chối vì khác ý định. C có 1 đề xuất khác ý và 1 phản hồi không xác minh được ở giới hạn 48 token. D kiểm 52 lần không kết nối, không tính là model thật. Không khẳng định ưu thế. Chi tiết nguội khi thời gian tải từ 1 giây và ấm dưới ngưỡng đó nằm trong comparison.json.

blind.csv gồm 240 lượt tráo thứ tự, giữ blind-key.json riêng. learner-review.csv có 12 ô chờ đồng ý, chưa có học viên. Cần giáo viên độc lập kiểm căn cứ và lời giải, học viên tự sửa rồi thực hiện lại buổi sau. Thắng, hòa, thua và hiệu quả học đều chưa đo.
