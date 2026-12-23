# Quyết định trước thuê · chưa thuê

Ngân sách được phép 0 đồng, đã chi 0 đồng. Báo cáo máy đọc được trong GPU-READINESS.json. Đã được phép sử dụng GPU trở lại. Chỉ chạy từng tác vụ riêng, không nạp lại 8B trong đợt này. Xem DISPLAY.md.

Điều kiện | Trạng thái | Bằng chứng và giới hạn
---|---|---
PIPELINE_VERIFIED | PASS | CPU LoRA 12 bước, dừng ở bước 6, tiếp tục ở tiến trình mới, nạp lại và rollback trên fixture
LOCAL_QLORA_VERIFIED | PASS | QLoRA NF4 trên RTX 5060 với cùng fixture nhỏ, chưa có số đo cho model thương mại hoặc lô chính thức
DATA_READY | BLOCKED | 374 đề xuất cách ly, chưa có grant, người duyệt và ba tập độc lập
RENTAL_PACKAGE_READY | BLOCKED | Thiếu quyền chuyển dữ liệu, cấu hình đã khóa và kiểm chứng Linux
MODEL_ACCEPTED | NOT_RUN | Chưa có adapter và đánh giá độc lập

Dùng Python 3.11 trong .venv cho CLI. Mỗi lần tạo thư mục riêng trong runs5. Mã 2 là thiếu điều kiện, 1 là lỗi. Với readiness, mã 0 chỉ xác nhận tạo được báo cáo. Xem từng điều kiện và decision trong JSON. ML chạy tách trong .ml5 và đã qua pip check.

## Kịch bản riêng 100.000 đồng

Điền prices.json riêng cho 3090 và 4090, mỗi máy 24 GB. Đơn giá USD/giờ, VND/USD, ba khoản phí VND, năm khoảng thời gian tính bằng phút, nguồn và ngày. Không có báo giá đã xác minh. Chạy `.venv/Scripts/python -m tools.train5 readiness` để cập nhật báo cáo cục bộ. Không gọi nhà cung cấp.

Tổng dự toán bằng 1,2 lần tổng phí và chi phí giờ máy cho mọi giai đoạn. Thời gian train tối đa trừ cả chi phí cố định và thời gian ngoài train trước khi làm tròn xuống. Chưa có token hợp lệ nên chưa thể tính bước tối ưu. Không dùng tốc độ 5060 ước lượng cho máy khác. Nếu sau này được cấp ngân sách, phải có giới hạn cứng cả tiền lẫn giờ, dừng đúng hạn, kiểm checksum và nạp thử checkpoint trước khi hủy máy, kiểm cả phí đĩa sau hủy. Chưa có quyền thuê.

## Diễn tập tại máy sau khi được phép dùng GPU

- Môi trường Python 3.11 riêng, requirements-win311.txt lấy từ pip freeze sau khi cài. PyTorch 2.8.0+cu128, Transformers 4.55.4, PEFT 0.17.1, bitsandbytes 0.48.2. [Gói PyTorch](https://pytorch.org/get-started/previous-versions/), [lượng tử hóa với PEFT](https://huggingface.co/docs/peft/developer_guides/quantization) và [hỗ trợ Windows](https://huggingface.co/docs/bitsandbytes/installation).
- Mô hình Qwen2 hai lớp khởi tạo ngẫu nhiên, tokenizer và template kiểm thử riêng. Không dùng trọng số Qwen trong Ollama, dữ liệu người dùng hoặc văn bản từ kho cách ly. Fixture có bốn chuỗi train và hai chuỗi đối chứng. Cấm triển khai. Chỉ tính loss trên token phản hồi và kết thúc. Seed 5001, LoRA rank 4, alpha 8, microbatch 1, tích lũy 2, 12 bước. CUDA kiểm trọng số NF4 và lưu bộ tối ưu, lịch học, trạng thái RNG và bước trong checkpoint.
- Lần cpu-cbw9v36n FAIL do thứ tự hai khóa metadata trong safetensors làm đổi checksum. Sau khi chuẩn hóa, cpu-at98lxyb PASS với loss bước đầu và cuối 3,544 và 3,180. cuda-8d_gmley PASS với 3,529 và 3,185. Cả hai dùng tiến trình mới tại bước 6, khớp chuỗi loss và checksum adapter với đường chạy liên tục, nạp riêng adapter và tắt adapter để đối chiếu bản nền. PyTorch ghi đỉnh cấp phát tensor CUDA 68.297.216 byte ở lượt liên tục. Đây chỉ là phép thử rất nhỏ. Không dùng để suy ra dung lượng cần cho 4B hoặc 8B.
- Báo cáo tạo bằng môi trường ứng dụng, chỉ xác minh bản ghi cùng phiên bản và checksum. Từng lệnh huấn luyện dùng môi trường .ml5 và thư mục runs5/rehearsals mới, không gọi dịch vụ bên ngoài. Không chạy hai lượt cùng lúc. Lượt CUDA cần cờ DAW_GPU_REHEARSAL=1 trong riêng tiến trình đó và Ollama trống. Không dùng cờ toàn hệ thống.

```powershell
.ml5/venv/Scripts/python.exe -m tools.rehearsal5 --device cpu
.ml5/venv/Scripts/python.exe -m tools.rehearsal5 --device cuda
.venv/Scripts/python -m tools.train5 readiness --cpu-proof runs5/rehearsals/cpu-at98lxyb --cuda-proof runs5/rehearsals/cuda-8d_gmley
```

Các thư mục bằng chứng ở máy cục bộ, không đưa checkpoint vào Git. Khi chạy lại phải dùng tên thư mục mới. Nếu thiếu đường dẫn bằng chứng, readiness giữ NOT_RUN. Chưa có dữ liệu đủ quyền cho pilot. Chưa chạy trên Linux. Không dùng loss của fixture để suy luận chất lượng giảng dạy.

## Vận hành 5.7

Mô hình nền [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) Apache-2.0, revision 7ae557604adf67be50417f59c2c2f167def9a775. Dùng safetensors và [template hội thoại](https://huggingface.co/docs/transformers/chat_templating) của chính checkpoint. Chỉ chạy `python -m tools.base57` khi cần tải lần đầu. Đối chiếu SHA-256 của trọng số và mã Git blob của các tệp nhỏ sau tải và trước khi mở. Tách biệt Ollama. Không hỗ trợ ghép vào bản 4B, 8B hoặc phát hành.

Các lệnh dưới đây dùng tiền tố `.venv/Scripts/python -m tools.train5`. Các mã chạy là tên thư mục con của runs5.

Lệnh | Công dụng và bằng chứng
---|---
doctor --profile rtx5060 | doctor-8w9g2469, nhân ma trận trên CUDA 12.8, 51 °C, còn 5680 MiB sau phép đo. Chỉ bật DAW_GPU_REHEARSAL cho tiến trình riêng. Không mở Edge cùng lúc.
prepare, audit, export | Thêm `--folder <review>`, xem DATA.md. Thiếu quyền chặn trước khi xuất.
dry-run | dry-run-7ra8vyn8, 2 hội thoại đối chứng, 119 token, 29 nhãn gồm kết thúc. Không cắt, không ghép chuỗi. Quá giới hạn sẽ dừng.
baseline | baseline-4qxkhiet, CPU float32 trên Qwen thật. Loss đối chứng intent 3,5191 và teaching 4,4320. Không huấn luyện hoặc chấm chất lượng dạy.
smoke | Chạy diễn tập riêng như trên. Không trỏ vào lô thật.
fit | Chỉ sau khi đủ quyền. Dùng `--folder runs5/<export>/local --task teaching --profile cpu --limit 1`. Tách intent, teaching và review. Tạo tệp STOP trong thư mục lượt chạy để dừng ở ranh giới bước.
resume, evaluate, compare, verify, rollback | Cùng folder, task và profile với fit. Bổ sung `--source runs5/<run>/step-1/checkpoint`. Kiểm revision, dữ liệu, quyền, optimizer, RNG và checksum. Lịch học tuyến tính tính theo số bước. So loss gốc và adapter trên dev theo nhóm, tắt adapter và kiểm lại. Chưa có adapter sản phẩm. Cả sáu lệnh từ fit đến rollback chặn với mã 2 khi truyền thư mục duyệt.
package, verify | package-r3y9mrgr và verify-54rfimcr. Dùng `verify --source "runs5/<package>/rehearsal bundle"`. Không chứa trọng số, dữ liệu cá nhân hoặc ví dụ thật. Chỉ có mã diễn tập, lock Windows, kế hoạch Linux và manifest. Bản sao sạch trong clean offline PC 20261223-151224 chạy CPU ngoài mạng qua cả bốn bước với môi trường ML đã chuẩn bị. Không xác nhận cài Linux.
readiness | readiness-_4z0ffli đối chiếu hai lượt diễn tập. Chưa thuê.

Để khôi phục, giữ bản nền cố định, dùng checkpoint hoàn chỉnh đã kiểm với đúng task, tham chiếu duyệt còn hiệu lực và thư mục chạy mới. Không dùng thư mục tạm hoặc sao chép checkpoint qua profile. Thu hồi bằng quyết định revoke trong DATA.md, ngừng sử dụng mọi bản dẫn xuất, cô lập các lần chạy liên quan, kiểm kho lưu và trở về bản nền. Không tự đưa adapter vào ứng dụng. Ngoài giới hạn bước, cần đọc worker.log và report.json khi hết VRAM, thiếu đĩa hoặc dừng bất thường.
