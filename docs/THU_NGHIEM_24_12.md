# Kết quả huấn luyện và lựa chọn lượt nộp ngày 24/12/2026

**24/12 · [Deep Research và kết quả thử trên cả ba task](NGHIEN_CUU_24_12.md).** Giữ lượt nộp. Hai bộ trọng số LoRA đã được lưu riêng. Task 3 Evidence24 thay 8 phản hồi mức 2 và chưa có điểm public.

**Cập nhật lúc 22:24 ngày 24/12.** Order24 đạt Macro-F1 0,3820, Micro-F1 0,5008, hạng 4/15. Giữ bản này làm mốc khôi phục. [Phản biện Gemini và bản thử Focus24](GEMINI_24_12.md). Task 1 và Task 3 dùng [nhật ký Task 1](TASK1_CLAUDE_23_12.md) và [lượt Contrast](../results/NOP_BAI/03_DA_NOP/2026-12-23_Contrast/manifest.json) ngày 23/12. Chưa có ảnh bảng tổng sau các lượt này.

| Task | Lần gần nhất | Điểm cao nhất đã ghi nhận | Hạng ba | Mốc để vượt ở bốn chữ số |
|---|---|---|---:|---:|
| 1 · QWK | 16:28 · Claude V6 · 0,9266 | [Claude V4 · 0,9283](../results/NOP_BAI/01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json) | 0,9320 | 0,9321 |
| 2 · Macro-F1 | 22:24 · Order24 · 0,3820 | [Order24 · 0,3820](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json) | 0,4155 | 0,4156 |
| 3 · Điểm phản hồi | 16:37 · Contrast · 0,5305 | [Contrast · 0,5305](../results/NOP_BAI/01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json) | 0,5678 | 0,5679 |

Các mốc giả định điểm đối thủ giữ nguyên. Tăng một bậc ở Task 2 sẽ giảm hạng trung bình từ 4,00 xuống 3,67 nếu hai task khác đứng yên. Muốn xác định hạng tổng phải có thứ hạng mới của các đội khác. Bảng private mới quyết định kết quả chính thức.

## Task 2 · Vì sao thử Order24

[Order24](../results/NOP_BAI/02_THU_NGHIEM/Task2_Order24/manifest.json) giữ nguyên 325/328 bài. Ba bài đã có nhãn “Lỗi logic” được thêm “Lỗi thuật toán”, nâng số dự đoán nhãn này từ 29 lên 32. Không xoá nhãn nào. Bộ chọn tự động dùng kết quả thực thi và hồi quy logistic. Không sử dụng phản hồi của giảng viên hay mức gợi ý để suy luận Task 1 hoặc 2.

| Dạng bài | Bằng chứng qua 120 ca mới mỗi bài | Ví dụ phân biệt |
|---|---|---|
| Ghép tên, 2 bài | Cả hai khớp quy tắc bỏ qua ký tự giữa ở 120/120 ca. Mỗi bài có 64 đầu ra sai tiền tố. | Với `aca` và `b`, đầu ra `aab` đã bỏ chữ c. Kết quả đúng là `ab`. |
| Lọc trùng, 1 bài | 120/120 ca khớp quy tắc sắp xếp sau khi lọc. Có 75 ca sai thứ tự. | Với `3 1 3`, dãy sau lọc phải là `3 1`. Chương trình in `1 3`. |

Hai lần biên dịch GCC 15 với `-O0` và `-O2` cho kết quả ổn định trên 211/225 chương trình, gồm cả đối chứng. Với từng dạng đề, mô hình học từ 24 chương trình có lỗi cài sẵn hoặc đúng thuộc hai dạng còn lại. Khi kiểm tra chéo ba dạng, mô hình phân loại đúng 33/36 đối chứng, có 3 dương tính giả. Bước kiểm tra bổ sung với `-O1` và UBSan vượt 14/14 đối chứng. Các điểm phân loại 0,5495 và 0,6502 chỉ dùng để lọc ứng viên.

**Rủi ro chính là quy ước gán nhãn.** 32 bài thực có nhãn không có bài ghép tên hoặc lọc trùng. Hai biến thể mô phỏng cũ cùng gốc chỉ gán lỗi logic cho việc sắp xếp. Các ca chạy chứng minh hành vi sai, còn nhãn giảng viên có thể khác. Nếu tính trung bình đều trên 10 nhãn của cùng 328 bài thì mức giảm Macro-F1 tối đa khi thêm ba dự đoán vào nhãn này là 3 / (10 × (2 × 29 + 3)) ≈ 0,00492. Đây là cận rủi ro, không dự báo điểm.

## Thử nghiệm LoRA trên GPU

Huấn luyện Qwen2.5-Coder-0.5B, phiên bản `8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301`, trên RTX 5060 Ti. Cố định mô hình gốc, thêm LoRA hạng 8, alpha 16 vào phép chiếu cuối của MLP lớp cuối và học bộ phân loại 10 nhãn. Tổng cộng 55.050 tham số học, seed 42, AdamW 60 bước, tốc độ học 0,002. Mỗi chuỗi tối đa 640 token. Ngưỡng mỗi nhãn 0,5. Mẫu thật có trọng số gấp ba mẫu mô phỏng khi cùng xuất hiện trong tập học.

| Cách đánh giá trên 32 bài thật | Tuyến tính Macro / Micro | LoRA Macro / Micro |
|---|---:|---:|
| Học từ 439 bài mô phỏng | 0,36797 / 0,40000 | 0,38733 / 0,42478 |
| Loại toàn bộ dạng đề đang kiểm tra khỏi dữ liệu thật và mô phỏng dùng để học | 0,30382 / 0,36697 | 0,27754 / 0,37895 |

32 bài gồm 17 bài Armstrong và 15 bài danh sách. Các bài mô phỏng có chung một số mã gốc. Trong 471 bài dùng để học, nhãn lỗi thuật toán chỉ có 10 ví dụ dương. Nhãn ca biên không có ví dụ dương, nên mô hình không dự đoán nhãn này. Khi đổi dạng đề, Macro-F1 của LoRA thấp hơn bộ phân loại tuyến tính dù Micro-F1 nhỉnh hơn. **Không dùng điểm 0,38733 để so với 0,3798 trên cổng** vì hai tập đánh giá khác nhau. Order24 không dùng phiếu của LoRA. Bước tiếp theo nên bổ sung ví dụ có nhãn độc lập cho ghép tên, lọc trùng và ca biên rồi giữ riêng cả họ mã nguồn khi kiểm tra.

Lần đầu gộp các tập khi trích xuất đặc trưng, LoRA đạt 0,40680 trên mẫu. Khi chạy riêng 328 bài public, cách thêm token đệm thay đổi theo lô và làm đổi 25/3.280 quyết định nhãn. Bảng trên dùng lần chạy đã tách lô public, đánh số vị trí từ 0 cho token thật đầu tiên và huấn luyện lại. Thay đổi này chỉ áp dụng cho thí nghiệm Qwen.

Bản lưu cuối học trên 471 bài, không dùng nhãn 328 bài public. Hai lần chạy mới mất 13,01 và 12,77 giây, gồm trích xuất đặc trưng và kiểm tra nạp lại, chưa tính tải trọng số và chạy C++. Bộ nhớ GPU đỉnh do PyTorch ghi nhận là 1.477 MiB. Không gọi API trả phí. Hai lần cho cùng mã băm trọng số và cùng tệp xác suất. Nạp lại mô hình từ tệp đã lưu rồi chạy riêng 328 bài cho kết quả trùng khớp cả 3.280 xác suất trên máy này. [Báo cáo số liệu](../results/portable/diagnosis24/report.json) và [trọng số đã học](../results/portable/diagnosis24/adapter.safetensors) đi cùng mã nguồn. Trọng số này cần mô hình gốc và lớp Task2Adapter.

## Task 1 và Task 3

**Task 1.** Tái tạo khớp 328/328 bài Claude V4. Bản này cao hơn V6 0,0017 QWK. Với 17 bài đơn Armstrong có nhãn, hồi quy ExtraTrees 128 cây, kiểm tra lần lượt theo nhóm mã nguồn, đạt QWK 0,6262 trên GCC 15. Trộn đều với V4 đạt 0,8527. V4 đạt 0,9515, nhưng luật đã được phát triển dựa trên bộ mẫu nhỏ này. Chưa có lý do thay V4 bằng hồi quy.

[Gate24](../results/NOP_BAI/02_THU_NGHIEM/Task1_Gate24/manifest.json) kiểm tra rủi ro chấm điểm câu sau khi câu tiên quyết P1 sai. Trong 61 bài nhiều câu biên dịch được ở cả hai môi trường, 38 bài trượt phép kiểm tra P1 ở cả hai, 21 bài qua cả hai và 2 bài bất đồng. Phép thử chỉ kiểm tra một phần hợp đồng P1. V4 cộng một điểm I/O ở 4 trong 38 bài có triển khai câu sau. Gate24 bỏ điểm này và chỉ giữ điểm biên dịch. [Cận QWK](../src/experiments/score_ceiling.py) cho riêng bốn thay đổi là 0,92989 khi dùng thang 0–10, 328 bài và số liệu V4 làm tròn bốn chữ số. Chỉ dùng bản này để rà chính sách. Ưu tiên kiểm tra đầy đủ P1 và các ca biên trước khi thay bản đã chấm.

**Task 3.** [Brief24](../results/NOP_BAI/02_THU_NGHIEM/Task3_Brief24/manifest.json) chỉ rút gọn lời khen ở 76 bài mức 1 không có nhãn lỗi và vượt các kiểm thử. Giữ nguyên mọi nhãn và toàn bộ mức 2, 3. Chỉ có hai mẫu thật tương ứng, đều là Armstrong. Chưa có bằng chứng đủ mạnh để thay Contrast. Nên chấm mù từng cặp phản hồi theo độ đúng chẩn đoán, tính phù hợp với mức gợi ý và việc có tiết lộ lời giải hay không, đặc biệt ở P1 và lỗi biên dịch.

## Kiểm tra trên máy khác

Các tệp nộp đã được tạo sẵn. Từ thư mục gốc, chỉ cần Python 3.10 trở lên để kiểm tra mã băm, 328 ID mỗi task và phạm vi thay đổi.

```bash
python -m src.handoff
python -m unittest -q tests.test_trials24
```

Muốn chạy lại các thí nghiệm, cần dữ liệu lớp, 439 bài mô phỏng, bộ nhớ đệm GCC 11 và 15, kết quả mẫu Task 1 V15, GCC và Bubblewrap như [hướng dẫn tái lập](REPRODUCE.md). Trên máy hiện tại, chạy lần lượt từ gốc dự án.

```bash
.venv/bin/python -m src.probes.strategy24
.venv/bin/python -m src.probes.order24
.venv/bin/python -m src.experiments.order24
.venv/bin/python -m src.experiments.grade24
.venv/bin/python -m src.experiments.brief24
.venv-train24/bin/python -m src.models.diagnosis24
```

Lệnh cuối cần GPU CUDA và trọng số Qwen đúng phiên bản trong `results/runs/finetune/base/`. [Mã huấn luyện](../src/models/diagnosis24.py) kiểm tra SHA-256 của trọng số gốc, dùng tệp cục bộ và ghi vào `results/runs/experiments/diagnosis24/`. Phiên bản thư viện có trong báo cáo số liệu. Trọng số gốc, dữ liệu lớp và bộ nhớ đệm chạy thử không đi cùng Git.

Để chạy lại riêng phần dự đoán của mô hình đã học trên cùng tập public, dùng `.venv-train24/bin/python -m src.models.diagnosis24 --infer-only`. Cần bộ đề public, kết quả thực thi tương ứng, trọng số gốc và thư mục `results/portable/diagnosis24/`. Lệnh này không huấn luyện lại. Tệp `public_probabilities.json` dùng để phân tích xác suất, không dùng để nộp bài.
