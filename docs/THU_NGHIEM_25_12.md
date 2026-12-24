# Chọn lượt nộp ngày 25/12/2026

**Dừng Proof25.** [Kết quả Pair25 và mô hình kết hợp sau lượt nộp](SAU_PROOF25.md). Ảnh ngày 25/12 lúc 00:13 ghi Macro-F1 0,3779, Micro-F1 0,4985, hạng 5/15. Nếu còn lượt và chưa khôi phục, chọn Task 2 và nộp [Order24 · predictions.json](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json), mã băm bắt đầu bằng `7bf34b4912fa`. Không nộp manifest hoặc tệp ZIP. [Đề bài](../debaifull.md) ghi giới hạn hai lượt mỗi ngày mỗi nhóm.

[Proof25](../results/NOP_BAI/03_DA_NOP/2026-12-25_Proof25/manifest.json) giảm 0,0041 Macro-F1 và 0,0023 Micro-F1 so với mốc Order24. Cả bảy thay đổi gộp lại bất lợi. Không thể kết luận từng nhãn đúng hay sai từ hai điểm tổng hợp. Không dùng lại Focus24 chỉ vì bản đó có ít thay đổi hơn. Tên Order24 được suy ra từ trao đổi trước đây, ảnh không xác nhận mã băm.

| Task | Lượt gần nhất có thông tin | Hạng ba | Hạng nhất | Đề xuất |
|---|---:|---:|---:|---|
| 1 · QWK | Claude V6 · 0,9266 | 0,9423 | 0,9473 | Rà lại câu tiên quyết |
| 2 · Macro-F1 | Proof25 · 0,3779 | 0,4155 | 0,4384 | Khôi phục Order24 |
| 3 · Phản hồi | 23:58 ngày 24/12 · 0,5320 | 0,5739 | 0,5998 | Giữ lượt hiện tại, chưa xác nhận tên bản |

[Bảng tổng](../results/BANG_XEP_HANG_3_TASK.md) trước Proof25 ghi hạng 4/15. Chưa có ảnh tổng sau lượt này. Contrast chỉ còn là mốc so sánh Task 3. Không dùng bản 0,5305 thay cho 0,5320.

## Task 2 · Bằng chứng cho bảy nhãn mới

[Proof25](../results/NOP_BAI/02_THU_NGHIEM/Task2_Proof25/manifest.json) giữ nguyên 321 bài, mỗi bài còn lại thêm một nhãn, không xóa nhãn cũ. Năm thay đổi kế thừa từ Focus24. Hai thay đổi mới liên quan đến so sánh ký tự khi ghép tên.

| Nhãn | Số bài dự đoán trước → sau | Bằng chứng |
|---|---:|---|
| Vòng lặp | 20 → 23 | Ba chương trình sai 30, 41 và 71 trong 536 ca. Mỗi bài chỉ có một biến đổi vòng lặp trong tập thử giúp bản sao vượt đủ 536 ca ở cả hai chế độ biên dịch. |
| Hard-code | 11 → 13 | P2 gọi P1 với tên tệp CSV cố định, sau đó P1 mở tệp theo tham số. Đây là kiểm tra tĩnh, chưa chứng minh nhánh đó luôn chạy. |
| Thuật toán | 32 → 34 | Hai chương trình tiếp tục lấy ký tự khi bằng chữ đầu tên sau. Mỗi bài trùng hành vi này ở 150/150 ca và 386/386 ca mới, sai đáp án ở 291/386 ca mới. |

[Kiểm tra hành vi](../src/probes/behaviour25.py) thử 36 chương trình C++ tự tạo từ chín chương trình gốc. Bộ nhận diện phát hiện 9/9 lỗi thuật toán được cài vào. Trong 27 đối chứng đúng, sai biên hoặc thêm tiền tố đầu ra, không trường hợp nào bị gán lỗi thuật toán. Trên 149 bài public đã lọc, 91 bài qua các ca đã chạy, 49 bài thiếu bằng chứng, 5 bài chưa xác định, 1 bài sai ở biên và 3 bài khớp mẫu sai thuật toán. Một trong ba đã có nhãn.

[Bộ kiểm tra bổ sung](../src/probes/holdout25.py) phủ đủ 100 cặp độ dài 1–10, gồm hai tên chữ thường. Không trùng đầu vào của hai bộ trước. Ba chương trình mô phỏng cùng cho kết quả giống lỗi mục tiêu ở 150 ca đầu nhưng lệch 30, 31 và 31 lần ở 386 ca mới. Trên [bộ 588 ca trước](NGHIEN_CUU_24_12.md), một thay đổi phép so sánh trên bản sao khắc phục cả 186 lần sai của mỗi bài được chọn. Các đối chứng kiểm tra hành vi, chưa xác nhận cách giảng viên gán nhãn.

**Cận lý thuyết trước khi nộp so với Order24.** Với mốc đứng yên, cần thêm 0,0336 để vượt hạng ba và 0,0565 để vượt hạng nhất ở bốn chữ số. Nếu lấy trung bình đều 10 nhãn, một nhãn có p dự đoán cũ, m dự đoán thêm và x trong m dự đoán đúng thì mức tăng Macro-F1 do nhãn đó tối đa là `2x / (10 × (p + m + x))`. Cận này bỏ qua số dương đúng trước đó và dùng số dương thật nhỏ nhất có thể. Ngay cả khi sáu trong bảy nhãn mới đúng, tổng mức tăng tối đa chỉ khoảng 0,05546. Bảy nhãn đúng cũng chưa đảm bảo hạng nhất. [Cận tổng hợp](../results/portable/next25/summary.json) từ −0,01834 đến +0,06085 rất rộng, không dùng làm dự báo.

### Mô hình học đối chiếu có giúp ích không?

Theo [hai lượt trao đổi với Gemini 3.1 Pro Preview](../results/portable/next25/consultation.json), nhóm thử học đối chiếu trên biểu diễn Qwen2.5-Coder-0.5B cố định. Chỉ dùng 32 bài có nhãn và 439 biến thể tự tạo. Mỗi lượt loại cả dạng đề đang đánh giá khỏi tập học. Gộp hai lượt Armstrong và danh sách để đo trên 32 bài. Các cấu hình ngẫu nhiên dùng năm seed 7, 17, 27, 37 và 47. Lớp chiếu 64 chiều học 5 epoch với hai lần dropout 0,15 trên cùng đầu vào.

| [Phép thử](../results/portable/next25/contrast.json) | Macro-F1 mẫu | Micro-F1 mẫu |
|---|---:|---:|
| Đặc trưng thực thi và mã nguồn | **0,38582** | **0,48000** |
| Qwen cố định | 0,26741 | 0,36559 |
| Chiếu ngẫu nhiên | 0,26295 | 0,33867 |
| Học đối chiếu đúng cặp | 0,27929 | 0,36232 |
| Trộn sai cặp | 0,25448 | 0,34193 |
| Đối chiếu kết hợp đặc trưng thực thi | 0,34576 | 0,46628 |

Cách ghép đúng cặp có ích so với chiếu ngẫu nhiên nhưng chưa vượt đặc trưng thực thi. Vì vậy Proof25 dùng bằng chứng chạy chương trình. Mẫu 32 bài chỉ có hai dạng đề, thiếu hẳn dạng ghép tên. Cần thêm bài được phép dùng có nhãn thật ở các dạng còn thiếu trước khi đánh giá lại mô hình.

## Task 1 · Vì sao chưa nộp bản mới?

[Claude V4](../results/NOP_BAI/01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json) từng đạt 0,9283, cao hơn V6 0,0017. Bản này vẫn dưới hạng ba và có bốn dự đoán 2 điểm cần rà soát về điều kiện P1. Không cộng điểm P2–P4 dựa riêng vào cú pháp khi P1 sai.

- [Thử lại 88 bài lỗi biên dịch](../src/probes/diagnostics25.py), gồm 81 public và 7 mẫu. Thêm thư viện chuẩn giúp hai bài một câu biên dịch được. Trong 63 bài nhiều câu, thêm thư viện không cứu được bài nào. Sáu bài qua khi nới quy tắc bằng `-fpermissive`. Giữ chuẩn C++11 của đề.
- [Đo riêng số lượng, tên và thứ tự bản ghi](../results/portable/next25/reader.json) trên 7 bài mẫu và 32 bài public trượt kiểm tra đọc tệp. Thử tệp gốc, tên theo đề, bỏ tiêu đề và thay cách kết dòng. Không bài nào trả đủ tên đúng thứ tự ở cùng cách khởi tạo trên cả hai mức tối ưu. Biến thể thay đổi nội dung chỉ phục vụ chẩn đoán.
- Bốn trong bảy bài mẫu trên có tổng điểm 2, 6, 7 và 9 trong khi P1 tối đa 1 điểm. Chưa đủ căn cứ để kết luận giảng viên chấm sai. Cần đối chiếu cách gọi hàm, bộ dữ liệu khi chấm và cách quy đổi rubric. Mẫu còn có một bài Armstrong được 10 dù tệp gốc lỗi liên kết và mã nằm trong chú thích.
- Trên 32 mẫu, V4 có QWK 0,9285 và MAE 0,5625. Chỉ giữ điểm biên dịch khi bị chặn làm QWK xuống 0,8379 và MAE lên 0,8438. Biến thể trừ thêm một điểm logic ở các lỗi lặp lại ngoài ca biên cho cùng số đo, vì không thay thêm bài mẫu nào. Hai cách lần lượt thay 4 và 12 bài public. Không xuất chúng vào thư mục nộp.

## Task 3 · Chất lượng chẩn đoán và mức gợi ý

[Ground25](../results/NOP_BAI/02_THU_NGHIEM/Task3_Ground25/manifest.json) đổi 59/328 bài so với Contrast, gồm 47 bài chỉ đổi mô tả lỗi biên dịch và 12 bài có thay nhãn. Trong 73 bài mức 2 bị lỗi biên dịch, 70 bài có nhóm chẩn đoán được nhận diện nhất quán. Chỉ sử dụng mô tả cố định, không chép log hay mã sửa vào phản hồi. Bộ kiểm tra tự động không báo vi phạm ở 328 bài. Kiểm tra này có thể bỏ sót lời giải diễn đạt bằng văn bản.

Hai mô hình Qwen3.5-4B và Qwen3-4B chạy cục bộ, mỗi cặp được đảo thứ tự A/B. Mỗi nhóm thay đổi mức 2 lấy một đại diện. Khi [chấm theo lô](../results/portable/next25/blind.json), cả hai cùng ưu tiên ổn định câu mới ở 1/12 cặp. Khi [chấm từng cặp](../results/portable/next25/individual.json), con số này là 3/12, thuộc nhóm tên tệp cố định, tệp rỗng và cận vòng lặp. Cả hai ưu tiên bản cũ ở lỗi trả về thiếu giá trị. Một mô hình chọn đúng 5/6 đối chứng theo cả hai thứ tự và không nhận ra hai câu giống hệt nhau. Mô hình kia qua 6/6 và nhận ra cặp giống nhau. Chưa có căn cứ nộp Ground25. Lần sau cần tách hiệu quả sửa nhãn khỏi hiệu quả thay lời và đối chiếu với các ví dụ có phản hồi chuẩn cùng mức.

## Kiểm tra trên máy khác

Chạy `python3 -S -m src.handoff` từ gốc dự án để kiểm tra tệp có sẵn, mã băm và số dòng thay đổi. Không cần GPU, khóa Gemini hoặc dữ liệu lớp để dùng các tệp dự đoán đã lưu. Để lặp lại thí nghiệm cần [môi trường và bộ nhớ đệm ngày 24/12](NGHIEN_CUU_24_12.md), Linux, GCC, Bubblewrap, mô hình nền cục bộ và GPU cho bước học. Hai lệnh chấm mù cần hai GGUF trong `~/models` và đường dẫn `LLAMA_SERVER` tới llama-server.

```bash
.venv/bin/python -m src.probes.diagnostics25
.venv/bin/python -m src.probes.count25
.venv/bin/python -m src.probes.behaviour25
.venv/bin/python -m src.probes.holdout25
.venv/bin/python -m src.probes.loop25
.venv/bin/python -m src.experiments.next25
OPENBLAS_NUM_THREADS=1 .venv-train24/bin/python -m src.models.contrast25
.venv/bin/python -m src.experiments.blind25 --binary "$LLAMA_SERVER"
.venv/bin/python -m src.experiments.paired_review25 --binary "$LLAMA_SERVER"
.venv/bin/python -m unittest -q tests.test_next25
```

Các lệnh này không gửi bài lên cổng. Chạy lại ba bộ kiểm tra hành vi, ca bổ sung và vòng lặp trên cùng máy cho kết quả trùng từng byte. Codex viết mã và phân tích. Hai lượt phản biện Gemini chỉ nhận mô tả và thống kê tổng hợp. API báo 7.358 token, chưa có hóa đơn xác nhận chi phí. Nhóm loại các ca tên rỗng hoặc quá dài được đề xuất vì nằm ngoài ràng buộc đầu vào.
