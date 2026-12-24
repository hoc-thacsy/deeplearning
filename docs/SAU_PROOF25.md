# Task 2 sau lượt 00:13 ngày 25/12/2026

[Năm lượt phản biện với Gemini Carbon](CARBON_25_12.md) và phép thử trên 328 bài cho thấy lấy giao nhãn giữa hai bản GCC chỉ có thể tăng tối đa khoảng 0,0060 Macro-F1 nếu giữ nguyên các bước sau V13.

[Ba lượt phản biện Gemini và kiểm tra 12 bài lọc trùng](PHAN_BIEN_GEMINI_SAU_PROOF25.md) xác nhận khuyến nghị giữ Order24.

**Nếu cổng còn hiển thị 0,3779 và còn lượt, nộp lại [Order24](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json).** Bản lưu có SHA-256 bắt đầu bằng `7bf34b4912fa`. Tên bản được suy ra từ trao đổi trước đây. Nếu lặp lại được 0,3820, kết quả sẽ hơn hạng 4 trong ảnh mới 0,0007. Cần 0,4156 để vượt hạng 3 theo điểm hiển thị.

| Bản | Macro-F1 public | Micro-F1 public | Hạng khi nộp |
|---|---:|---:|---:|
| Order24 · 22:24 ngày 24/12 | 0,3820 | 0,5008 | 4/15 |
| Proof25 · 00:13 ngày 25/12 | 0,3779 | 0,4985 | 5/15 |
| Chênh lệch | −0,0041 | −0,0023 | Giảm một bậc |

[Nhật ký nộp](../results/NOP_BAI/03_DA_NOP/2026-12-25_Proof25/manifest.json) tách điểm đã chấm khỏi kết quả tại máy. Chưa có ảnh bảng tổng sau Proof25. Lượt Task 3 đạt 0,5320 chưa xác định được tệp gốc, nên giữ nguyên trên cổng.

## Vì sao thay đổi hướng

Proof25 giữ mọi nhãn của Order24 và thêm bảy nhãn trên bảy bài. Hai chỉ số cùng giảm. Một phép thử có thể chỉ ra hành vi sai nhưng chưa cho biết giảng viên sẽ ghi lỗi vòng lặp, thuật toán hay logic. Điểm gộp không cho biết nhãn cụ thể nào sai. Vì vậy lần này xuất phát từ Order24, thử bỏ nhãn thừa và kiểm tra riêng ảnh hưởng của mô hình.

## Học khi nào có thể bỏ nhãn logic

Trong 32 bài có nhãn, đúng hai bài mà luật nền dự đoán cặp logic và thuật toán nhưng giảng viên chỉ ghi thuật toán. Một bài thuộc Armstrong, một bài thuộc danh sách. Nhóm đã xem các mẫu này khi chọn hướng, vì vậy kết quả là thăm dò. Luật nền phát triển từ các phiên bản cũ cũng từng dùng bộ mẫu.

[Phép thử Pair25](../src/experiments/precision25.py) học trên một dạng đề rồi đo trên dạng còn lại. Chỉ cân nhắc tập dự đoán có đúng hai nhãn, một nhãn là logic. Với từng nhãn còn lại, nhóm chỉ học quy tắc bỏ logic khi đã thấy cặp đó và mọi mẫu học của cặp đều chỉ có nhãn còn lại. Hai lượt học đều chọn nhãn thuật toán. Không thêm nhãn. Kiểm tra thêm bằng kết quả thực thi trước khi thay đổi.

| Macro-F1 trên cùng 32 bài | GCC 15 | GCC 11 |
|---|---:|---:|
| Luật nền V13 trên mẫu | 0,71340 | 0,77674 |
| Bỏ logic khi có bất kỳ nhãn khác | 0,64417 | 0,72069 |
| Bỏ logic khi có thuật toán, kể cả bộ ba | 0,71574 | 0,77908 |
| Pair25 có điều kiện | **0,72045** | **0,78379** |
| Mô hình kết hợp luật và đặc trưng thực thi | 0,60972 | 0,70578 |
| Thêm hai dự đoán Qwen vào mô hình kết hợp | 0,53750 | 0,57477 |

[Chi tiết từng dạng đề](../results/portable/next25/precision.json) cho thấy số dương giả giảm từ 10 xuống 8 trên GCC 15 và 9 xuống 7 trên GCC 11, số âm giả không đổi. Hai trình biên dịch có hai dự đoán nền khác nhau. Hai lượt cải thiện cùng hai bài, không phải bốn bằng chứng độc lập. Khi lấy mẫu lại 10.000 lần theo dạng đề với seed 25 và giữ cố định dự đoán, 1.231 lần không có chênh lệch. Khoảng phân vị 95% của mức tăng là 0 đến 0,01932. Đây không phải ước lượng xác suất tăng trên bảng.

### Giới hạn của bản mới

[Pair25](../results/NOP_BAI/02_THU_NGHIEM/Task2_Pair25/manifest.json) loại nhãn logic ở 8 trong 20 bài có cặp này. Tất cả 8 bài public thay đổi đều thuộc hai dạng vắng mặt trong 32 mẫu thật.

- Sáu bài ghép tên cho kết quả là hai tiền tố hợp lệ ở cả 536 ca nhưng nhiều lần chưa nhỏ nhất theo thứ tự từ điển. Sáu bài khác có đầu ra không hợp lệ nên giữ nguyên. [Bộ kiểm tra](../src/probes/prefix25.py) chạy C++11 trong Bubblewrap ở hai mức tối ưu và kiểm tra đủ 12 chương trình đối chứng do nhóm tạo.
- Hai bài đọc dữ liệu trận đánh qua kiểm tra P1 và có cùng một phần sau P1 báo kết quả sai ở hai phiên bản GCC. Đây chỉ là chỉ báo. Phần còn thiếu hoặc lỗi chạy ở phần khác vẫn có thể làm nhãn logic hợp lệ.

**Chưa nên nộp Pair25.** Giả sử Macro-F1 là trung bình đều 10 nhãn. Với p = 115 dự đoán logic và m = 8 dự đoán bị bỏ, mức tăng tốt nhất là `m / (10 × (2p − m))`, khoảng 0,00360. Mức giảm xấu nhất là `2m / (10 × (p + m))`, khoảng 0,01301. Dù thuận lợi nhất, điểm từ 0,3820 chỉ lên khoảng 0,3856. Khoảng cách với hạng ba lớn hơn nhiều.

## Các hướng mô hình đã thử

[Hai Qwen 4B cục bộ](../results/portable/next25/jury.json) nhận mô tả đề, source đã bỏ chú thích và kết quả chạy. Hai lượt đầu dùng mã số cho từng nhãn trên 32 mẫu và 328 bài public. Lượt sau dùng tên nhãn và câu lệnh rõ hơn trên 32 mẫu. Không đưa feedback, mức gợi ý, điểm rubric hoặc nhãn thật vào prompt. Nhiệt độ 0, seed 42. Điểm chỉ đo trên mẫu.

| Cấu hình | Qwen3.5-4B | Qwen3-4B |
|---|---:|---:|
| Trả mã nhãn | 0,13797 | 0,13974 |
| Trả tên nhãn với prompt mới | 0,29288 | 0,23040 |

[Thử kết hợp mô hình](../results/portable/next25/stack.json) dùng 258 chương trình mô phỏng thuộc bốn dạng khác để huấn luyện hồi quy logistic và Extra Trees 160 cây. Một hồi quy logistic dùng chung cho 10 nhãn học cách kết hợp xác suất, quyết định của luật, số nhãn và tùy cấu hình có hai dự đoán Qwen. Giữ toàn bộ nhãn cùng bài trong một lượt kiểm tra, tách theo dạng đề. Mọi biến thể có thêm mô hình đều giảm Macro-F1 so với luật nền. Không dùng chúng cho tệp Pair25.

## Bước tiếp theo có thể thay đổi thứ hạng

Cần kiểm tra nhãn hiếm trên ví dụ có nhãn được phép dùng, nhất là ghép tên, lọc trùng, cây và trận đánh. Trong Order24, 32/36 dự đoán lỗi mảng hoặc chuỗi nằm ở lọc trùng, nhưng bộ mẫu không có bài lọc trùng. Nhãn ca biên không có ví dụ dương trong 32 bài thật và 439 bài mô phỏng ban đầu. Ưu tiên xây dựng đối chứng phân biệt bỏ số 0, mất thứ tự, sai số lượng in ra và truy cập ngoài mảng. Đánh giá từng nhóm trên bài có nhãn độc lập trước khi gộp. Không gán tay nhãn cho public hoặc dò đáp án bằng lượt nộp.

## Tái lập

Chạy `python3 -S -m src.handoff` để kiểm tra tệp đã lưu. Không cần tải dữ liệu lớp hoặc huấn luyện lại để lấy bản khôi phục. Để chạy lại thí nghiệm cần [môi trường ngày 25/12](THU_NGHIEM_25_12.md) và bộ nhớ đệm GCC của các đợt trước. Hai lệnh Qwen cần mô hình GGUF và llama-server cục bộ. Khi chỉ cần dựng lại Pair25, có thể bỏ hai lệnh Qwen và lệnh stack25. Thí nghiệm mới không gọi API bên ngoài.

```bash
.venv/bin/python -m src.probes.prefix25
.venv/bin/python -m src.experiments.jury25 --binary "$LLAMA_SERVER"
.venv/bin/python -m src.experiments.jury25 --named-sample --binary "$LLAMA_SERVER"
.venv/bin/python -m src.experiments.precision25
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.experiments.stack25 --refresh
.venv/bin/python -m unittest -q tests.test_precision25
```

Khi chạy lại phần kết hợp và sinh tệp với cùng các phiếu Qwen đã lưu tại máy, tệp Pair25 cùng ba tệp báo cáo JSON trùng từng byte. SciPy cảnh báo bỏ qua tùy chọn in tiến độ `iprint`. Chưa kiểm tra độ lặp lại của suy luận GGUF trên GPU khác.
