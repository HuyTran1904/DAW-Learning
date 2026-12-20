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
