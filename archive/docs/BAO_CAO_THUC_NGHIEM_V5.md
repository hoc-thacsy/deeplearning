# Báo cáo thực nghiệm v5: Task 2 v5 và Task 3 v4

> Tài liệu lịch sử. [Chọn tệp nộp theo điểm mới nhất](../../results/NOP_BAI/README.md).

> **Cập nhật 18/12/2026.** Người nộp đã xác nhận Task 2 V5 đạt 0,3304 public, thấp hơn V3 0,0180. Các ghi chú về tình trạng nộp bên dưới phản ánh ngày chạy 17/12. Xem [kết quả đối chiếu mới](DOI_CHIEU_TASK2.md).

Ngày chạy: 17/12/2026. Kết quả đầy đủ nằm trong `results/runs/v5/eval.json`, file này không đưa lên Git. Lệnh tái lập: `powershell -ExecutionPolicy Bypass -File .\archive\scripts\run_v5.ps1`, thêm các tham số `-Synthetic -Llm -FineTune -Task3Judge` nếu muốn chạy lại từ đầu.

> **Đọc bảng cho đúng.** Mỗi số liệu thuộc đúng một trong các loại sau, không được so sánh lẫn lộn:
> - **dev:** chấm trên chính 32 bài đã dùng để viết luật. Số này lạc quan, không chứng minh khả năng tổng quát.
> - **oof:** ngoài fold, 4 fold theo nhóm, dùng đúng chỉ số fold Codex đã dùng.
> - **loeo:** giữ riêng một đề (EX01 hoặc EX02).
> - **syn→real:** chỉ học từ dữ liệu tổng hợp, chấm trên 32 bài thật, không dùng nhãn thật nào. Đây là thước đo sạch nhất cho mô hình học.
> - **rules→syn:** chấm luật trên chương trình tổng hợp mà luật chưa từng thấy. Đây là thước đo sạch duy nhất cho luật.
> - **syn:** giữ riêng theo lời giải gốc trong dữ liệu tổng hợp.
> - **public:** chỉ là các điểm leaderboard người dùng đã xác nhận. Task 2 v4/v5 và Task 3 v3/v4 **chưa nộp** nên không có điểm.

## 1. Bộ sinh dữ liệu C++ tổng hợp ([synthetic_data_generator.py](../../src/probes/synthetic_data_generator.py))

**Lời giải gốc.** Gồm 15 lời giải đúng do nhóm tự viết, mỗi dạng đề public có 2–3 bài: arm 3, uniq 3, name 3, list 2, tree 2 (một bài dùng duyệt Morris để đa dạng thuật toán), battle 2. Mỗi lời giải được kiểm bằng chính probe chấm trước khi sinh biến thể, và đều đạt.

**Đột biến có chủ đích.** Mỗi đột biến là một cặp (tìm, thay) chỉ được khớp đúng một lần. Nhãn của biến thể được xác định ngay khi tạo đột biến. Các quy ước gán nhãn lấy từ lời giảng viên trên mẫu:

| Đột biến | Nhãn |
|---|---|
| Lặp vô hạn | Logic + Vòng lặp |
| Lỗi `stoi` | Hàm |
| Tên hoặc kích thước tệp viết cứng | Hard-code |
| Câu chưa làm (rỗng thân hàm) | Logic |
| Giả định `n` có sẵn | Logic |
| Sai định dạng | Nhập/xuất |
| Biến không dùng | Style |
| Dùng `pow` thư viện | Thuật toán |

Mỗi lời giải gốc được thử ghép tối đa 30 cặp đột biến để tạo bài đa nhãn.

**Chạy trong sandbox.** Bubblewrap trên WSL, dùng đúng `probe_cpp`, `detail_probes` (UBSan) và `task2_warnings` như với bài sinh viên.

**Kiểm chứng.** Bộ sinh so sánh kết quả probe, kiểm tra chi tiết và cảnh báo với lời giải gốc. Biến thể chỉ mang nhãn style phải có ít nhất 3 cảnh báo biến không dùng. Mã nguồn trùng SHA-256 bị loại. Khi đọc lại, pipeline kiểm tra mã băm từng tệp và chỉ dùng các mục trong `dataset.json`.

**Kết quả.** Bộ sinh giữ 439/461 chương trình, gồm 15 lời giải gốc, 127 biến thể đơn và 297 biến thể ghép. Trong 55/297 biến thể ghép, toàn bộ kết quả quan sát trùng với một biến thể đơn cùng gốc dù có thêm nhãn. Những nhãn này dựa vào cách tạo đột biến và chưa có bằng chứng riêng từ probe. Xem `mutation_audit` trong `eval.json`.

Khi thử bỏ 55 biến thể này và giữ nguyên α = 0,5 cùng t = 0,4, Macro-F1 của hệ kết hợp giảm từ 0,6728 xuống 0,6596 theo nhóm và tăng từ 0,6568 lên 0,6619 khi giữ riêng một đề. Hai phép thử cho kết quả trái chiều nên file dự đoán vẫn dùng 439 chương trình.

**Số mẫu dương theo nhãn:**

| Biên dịch | Nhập/xuất | Logic | Vòng lặp | Mảng/chuỗi | Hàm | Edge | Thuật toán | Hard-code | Style |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 17 | 73 | 276 | 84 | 48 | 78 | 0 | 6 | 70 | 89 |

**Chia dữ liệu.** Luôn chia theo lời giải gốc, nhóm là `seed`, để tránh hai biến thể của cùng một chương trình rơi vào cả train lẫn test.

**Hạn chế.** Edge case không có mẫu dương nào và thuật toán chỉ có 6, nên mô hình học gần như không học được hai nhãn này. Mã do nhóm viết nên phong cách đồng đều hơn bài sinh viên.

## 2. Task 2 v5 ([task2_v5.py](../../src/grading/task2_v5.py))

**Vector bằng chứng.** 86 đặc trưng. Không có cột mã đề hay ID bài. Các đặc trưng như hằng số và cấu trúc hàm vẫn có thể gián tiếp nhận diện dạng đề. Các nhóm chính gồm
- loại lỗi biên dịch;
- tỉ lệ ca thử sai, quá thời gian hoặc crash;
- nhóm kiểm tra chi tiết của UBSan và probe;
- trạng thái P1 (số bản ghi, tên, trường, phụ thuộc tham số, giới hạn kích thước);
- loại lỗi ở P2–P4, câu chưa làm;
- đặc trưng tĩnh dựng bằng regex;
- số cảnh báo GCC.

**Mô hình.** Hồi quy logistic một-đối-phần-còn-lại, `class_weight=balanced`, C = 0,5. Mỗi bài thật có trọng số 3. StandardScaler chỉ được khớp trên tập train.

**Kết hợp với luật.** Dự đoán nhãn khi `α·p + (1−α)·r ≥ t`. Luật v5 giữ edge case và gán Logic cho phần chưa làm sau khi P1 đạt. Tìm kiếm trên các nhóm lời giải gốc tổng hợp chọn α = 0,5 và t = 0,4. Với cấu hình này, mọi nhãn do luật đưa ra đều được giữ. LR chỉ bổ sung nhãn khi p ≥ 0,8. Đây là lý do cần theo dõi số dự đoán dương sai.

Trong thí nghiệm chọn tham số lồng trên 32 bài, tất cả các fold chọn α = 0,5 và t = 0,5 theo quy tắc phá hòa. Kết quả trùng với luật trên tập này. File public dùng LR học từ 439 chương trình tổng hợp và 32 bài thật, với ngưỡng 0,4.

**Từ chối dự đoán.** Đầu ra là danh sách nhãn, không có lựa chọn "không biết". Trong thực tế, bài trống, chỉ có chú thích, hoặc không biên dịch được thì chỉ gán các nhãn có bằng chứng trực tiếp. Bài không có tín hiệu nào được để rỗng (79/328).

**Prompting 10 quyết định độc lập** ([llm_multilabel.py](../../src/models/llm_multilabel.py)):
- Mistral 7B qua Ollama, temperature 0, seed 42, đầu ra theo schema JSON 10 trường.
- Đầu vào gồm đề bài, mã đã bỏ chú thích và bản tóm tắt bằng chứng.
- Hai biến thể gồm zero-shot và RAG lấy hai ví dụ gần nhất từ các fold huấn luyện. Đã đối chiếu mã băm của cả 64 prompt với cache.
- Mỗi lần gọi có trung vị 12,2 giây, dùng 4.970 MiB VRAM.

**LoRA trên GPU** ([finetune_v5.py](../../src/models/finetune_v5.py)), chạy trong venv riêng `.venv-gpu` để không động tới môi trường cũ:
- Qwen2.5-Coder-0.5B, revision `8123ea2e…`, có kiểm SHA-256 trọng số.
- LoRA r = 8 trên **mọi** phép chiếu q/k/v/o/gate/up/down của 24 lớp, đầu phân loại 10 nhãn.
- fp16, gradient checkpointing, 3 epoch, độ dài 768.
- Hàm mất mát: BCE có trọng số, hoặc ASL.
- Năm tệp cache ghi nhận 12 lượt huấn luyện trên RTX 2060 6 GiB, gồm 7 lượt BCE và 5 lượt ASL. Tổng thời gian huấn luyện khoảng 66 phút, đỉnh VRAM 2.330 MiB.

### 2.1. Bảng tổng hợp (32 bài mẫu, Macro-F1 tính trên 10 nhãn, `zero_division=0`)

| Phương pháp | Loại số liệu | Macro-F1 | Micro-F1 | Exact | Hamming | FP | FN |
|---|---|---:|---:|---:|---:|---:|---:|
| v1 (UCB, oof) | dev | 0,3653 | 0,5412 | 8 | 0,122 | 21 | 18 |
| v2 | dev | 0,7079 | 0,7475 | 12 | 0,078 | 21 | 4 |
| v3 | dev | 0,7522 | 0,8222 | 19 | 0,050 | 12 | 4 |
| v4 (bỏ edge + quy tắc Lỗi hàm) | dev | 0,7634 | 0,8409 | 21 | 0,044 | 10 | 4 |
| v4 chỉ quy tắc Lỗi hàm (`v3_func_rule`) | dev | 0,7634 | 0,8409 | 21 | 0,044 | 10 | 4 |
| Phần luật v5 (giữ edge, câu chưa làm → Logic) | dev | 0,7634 | 0,8409 | 21 | 0,044 | 10 | 4 |
| LR chỉ học từ bài thật | oof | 0,2093 | 0,4359 | 7 | 0,138 | 20 | 24 |
| LR học từ tổng hợp + thật | oof | 0,4807 | 0,5652 | 10 | 0,125 | 25 | 15 |
| LR chỉ học từ bài thật | loeo | 0,0677 | 0,1867 | 2 | 0,191 | 27 | 34 |
| LR học từ tổng hợp + thật | loeo | 0,5215 | 0,5741 | 5 | 0,144 | 36 | 10 |
| Luật + LR, chọn α, t lồng trên 32 bài | oof/loeo | 0,7634 | 0,8409 | 21 | 0,044 | 10 | 4 |
| **LR chỉ học từ tổng hợp** | **syn→real** | **0,5042** | 0,5825 | 6 | 0,134 | 32 | 11 |
| Luật v5 + LR chỉ học tổng hợp | syn→real, luật dev | 0,6631 | 0,7170 | 9 | 0,094 | 27 | 3 |
| **Cấu hình public, luật v5 + LR tổng hợp và thật** | oof, luật dev | **0,6728** | 0,7475 | 15 | 0,078 | 21 | 4 |
| **Cấu hình public, luật v5 + LR tổng hợp và thật** | loeo, luật dev | **0,6568** | 0,7103 | 8 | 0,097 | 28 | 3 |
| Prompting Mistral 7B, zero-shot | không học | 0,0787 | 0,1035 | 4 | 0,163 | 14 | 38 |
| Prompting Mistral 7B, RAG theo fold | oof | 0,1641 | 0,3467 | 4 | 0,153 | 21 | 28 |
| Luật OR LLM-RAG | dev | 0,6754 | 0,7170 | 13 | 0,094 | 27 | 3 |
| Luật AND LLM-RAG | dev | 0,4533 | 0,6286 | 12 | 0,081 | 7 | 19 |
| LoRA mọi lớp, BCE, chỉ học từ tổng hợp | syn→real | 0,3084 | 0,4340 | 1 | 0,188 | 42 | 18 |
| LoRA mọi lớp, BCE, tổng hợp + thật | oof | 0,2860 | 0,3956 | 6 | 0,172 | 32 | 23 |
| LoRA mọi lớp, BCE | loeo | 0,3498 | 0,4815 | 3 | 0,175 | 41 | 15 |
| LoRA mọi lớp, ASL, chỉ học từ tổng hợp | syn→real | 0,2607 | 0,3553 | 0 | 0,306 | 84 | 14 |
| LoRA mọi lớp, ASL | oof | 0,3093 | 0,4118 | 1 | 0,250 | 67 | 13 |
| Luật + LoRA BCE | oof (phần luật là dev) | 0,7169 | 0,7957 | 18 | 0,059 | 15 | 4 |
| Codex: LoRA một lớp / LoRA+RL / logistic 64 tín hiệu | oof, cùng fold | 0,179 / 0,166 / 0,267 | | | | | |
| Codex: tốt nhất khi giữ riêng một đề | loeo | 0,20 | | | | | |
| **Luật v5 không dùng LLM, chấm trên tổng hợp** | **rules→syn** | **0,5947** | 0,7067 | 161/439 | 0,093 | 163 | 247 |
| LR chỉ học từ tổng hợp | syn, giữ riêng theo lời giải gốc | 0,6149 | 0,7661 | 217/439 | 0,085 | 243 | 130 |
| LR chỉ học từ bài thật, chấm trên tổng hợp | real→syn | 0,4201 | 0,4462 | 48/439 | 0,159 | 241 | 459 |

Điểm leaderboard đã xác nhận: Task 2 v1 0,3125, v2 0,3292, v3 0,3484. v4 và v5 chưa nộp.

### 2.2. F1 theo từng nhãn

Thứ tự cột: Biên dịch, Nhập/xuất, Logic, Vòng lặp, Mảng/chuỗi, Hàm, Edge, Thuật toán, Hard-code, Style.

| Phương pháp | BD | IO | Logic | Lặp | Mảng | Hàm | Edge | TT | HC | Style |
|---|---|---|---|---|---|---|---|---|---|---|
| v3 (dev) | 1,00 | 0,67 | 0,85 | 0,73 | 1,00 | 0,62 | 0,00 | 1,00 | 1,00 | 0,67 |
| v4 (dev) | 1,00 | 0,67 | 0,85 | 0,73 | 1,00 | 0,73 | 0,00 | 1,00 | 1,00 | 0,67 |
| LR tổng hợp (syn→real) | 0,77 | 0,40 | 0,61 | 0,59 | 0,67 | 0,43 | 0,00 | 0,33 | 0,75 | 0,50 |
| Luật v5 + LR chỉ học tổng hợp | 1,00 | 0,67 | 0,65 | 0,67 | 0,67 | 0,57 | 0,00 | 0,89 | 0,86 | 0,67 |
| LoRA BCE (oof) | 1,00 | 0,33 | 0,33 | 0,00 | 0,00 | 0,53 | 0,00 | 0,00 | 0,67 | 0,00 |
| Mistral RAG (oof) | 0,67 | 0,00 | 0,67 | 0,00 | 0,00 | 0,31 | 0,00 | 0,00 | 0,00 | 0,00 |
| Luật v5 (rules→syn) | 1,00 | 0,87 | 0,74 | 0,37 | 0,80 | 0,14 | 0,00 | 0,06 | 0,96 | 1,00 |
| LR tổng hợp (syn, giữ riêng theo lời giải gốc) | 1,00 | 0,82 | 0,88 | 0,59 | 0,44 | 0,54 | 0,00 | 0,00 | 0,87 | 1,00 |

Trên tổng hợp, Macro-F1 chỉ tính các nhãn có mặt, theo từng dạng đề:

| Dạng đề | n | Luật v5 | LR học từ bài thật | LR tổng hợp (giữ riêng theo lời giải gốc) |
|---|---:|---:|---:|---:|
| arm | 99 | 0,658 | 0,465 | 0,680 |
| battle | 62 | 0,702 | 0,276 | 0,708 |
| list | 82 | 0,655 | 0,513 | 0,771 |
| name | 64 | 0,545 | 0,285 | 0,713 |
| tree | 47 | 0,469 | 0,343 | 0,692 |
| uniq | 85 | 0,626 | 0,405 | 0,646 |

### 2.3. Diễn giải

1. **Điểm luật phụ thuộc tập đánh giá.** Luật v5 đạt 0,7634 trên 32 bài dùng để xây dựng luật. Trên dữ liệu tổng hợp khi tắt tín hiệu LLM, điểm là 0,5947. Hai phép đo khác cả dữ liệu và tín hiệu đầu vào. Bốn dạng đề chưa có nhãn mẫu chiếm 239/328 bài public. Đây là rủi ro khi suy rộng, chưa đủ để xác định nguyên nhân điểm leaderboard thấp.
2. **Dữ liệu tổng hợp mang lại cải thiện lớn và có thể kiểm chứng.** Khi giữ riêng một đề, LR học từ bài thật chỉ đạt 0,068. Thêm dữ liệu tổng hợp thì đạt 0,522. Chỉ học từ tổng hợp mà không thấy nhãn thật nào vẫn đạt 0,504 trên bài thật. Theo chiều ngược lại, LR học từ 32 bài thật chỉ đạt 0,42 trên dữ liệu tổng hợp. Ở mọi dạng đề, LR tổng hợp đều tốt hơn luật trên phần dữ liệu tổng hợp giữ riêng.
3. **File public vẫn là phương án thử nghiệm.** Khi giữ nguyên cấu hình nộp và chỉ huấn luyện LR trên phần train của từng fold, Macro-F1 đạt 0,6728 theo nhóm và 0,6568 khi giữ riêng một đề. Luật dùng chung đã được thiết kế trên 32 bài. Vì thế cả hai số này đều có nguy cơ lạc quan. Mức 0,6631 thuộc thí nghiệm LR chỉ học tổng hợp. Chưa có bằng chứng V5 vượt 0,3484 trên leaderboard.
4. **LoRA trên mọi lớp vẫn thua logistic.** LoRA đạt 0,29–0,35, còn LR đạt 0,48–0,52, dù LoRA đã tốt hơn LoRA một lớp của Codex (0,18). Với khoảng 460 ví dụ, mô hình 0.5B đọc mã thô không vượt được đặc trưng bằng chứng có cấu trúc. ASL tăng recall (FN 13) nhưng làm FP tăng gấp đôi.
5. **Prompting 7B không dùng được làm bộ phân loại chính.** Zero-shot đạt 0,08, RAG đạt 0,16. Ghép OR với luật làm giảm điểm (FP tăng). Ghép AND làm mất recall.
6. **RL.** Không chạy RL mới. Lý do và thực nghiệm của Codex nằm trong [phần phản biện](PHAN_BIEN_CODEX_VA_CLAUDE.md#2-phản-biện-các-phương-pháp-của-codex). Ngưỡng và α được chọn bằng tìm kiếm lưới trên dữ liệu tổng hợp, không dùng Bayesian Optimization: lưới chỉ có 5 × 5 điểm, chạy hết cả lưới chỉ mất vài giây, và BO trên 32 bài chỉ làm thiên lệch nặng hơn.

### 2.4. File public (`results/runs/v5/task2/predictions.json`)

| Nhãn | v3 (đã nộp, 0,3484) | v4 | v5 | Tỉ lệ trên mẫu |
|---|---:|---:|---:|---:|
| Biên dịch | 79 | 79 | 79 | 19% |
| Nhập/xuất | 24 | 24 | 30 | 6% |
| Logic | 109 | 109 | 132 | 38% |
| Vòng lặp | 21 | 21 | 58 | 19% |
| Mảng/chuỗi | 33 | 33 | 35 | 3% |
| Hàm | 57 | 27 | 41 | 16% |
| Edge case | 13 | 0 | 13 | 0% |
| Thuật toán | 32 | 32 | 49 | 13% |
| Hard-code | 11 | 11 | 17 | 9% |
| Style | 6 | 6 | 9 | 6% |

v5 khác v3 ở 107/328 bài và khác v4 ở 93 bài. 79 bài để rỗng. Tần suất nhãn của v5 gần với mẫu hơn ở các nhãn vòng lặp và logic, nhưng đây **chỉ là thống kê mô tả**.

## 3. Task 3 v4 ([task3_v4.py](../../src/grading/task3_v4.py), [feedback_audit.py](../../src/grading/feedback_audit.py))

**Thay đổi chính:**
- Nhãn lấy từ v5 nhưng bỏ edge case.
- Câu nhận xét P1 được phân tầng theo bằng chứng (mục 1.2 của phần phản biện).
- Khi P1 sai, vẫn nêu riêng lỗi độc lập của P2–P4 với ghi chú "không tính điểm".
- Bỏ "did you mean" và kiểu C++ ra khỏi phần trích thông báo GCC.
- Mỗi nhãn đều được nhắc ít nhất một lần ở Level ≥ 2.
- Bộ kiểm tra 8 lớp; nếu một văn bản bị chặn thì thay bằng văn bản tối thiểu an toàn.

**Kết quả kiểm tra trên toàn bộ public (328 bài):**

| Phiên bản | Bài có vi phạm nghiêm trọng | Nhãn chưa được nhắc (L2/L3) | Bắt đầu bằng "P1 đúng" | Nhãn rỗng nhưng có "chưa làm" | Phải dùng văn bản tối thiểu |
|---|---:|---:|---:|---:|---:|
| v1 (đã nộp, 0,4756) | 115 (Level 1 có chỉ dẫn sửa) | 52 / 9 | 0 | 0 | — |
| v2 | 0 | 65 / 39 | 0 | 0 | — |
| v3 (`758de89`) | 14 | 20 / 6 | 22 | 2 | — |
| **v4 sau kiểm tra** | **0** | **0 / 0** | 8 | **0** | **0** |

So với `92e1e07`, 8 phản hồi thay đổi, toàn bộ nhãn giữ nguyên. Trước đây một bài được khen P1 đúng dù có ca dừng bất thường. Giờ đây nhận xét xét cả tệp nhỏ, các lần thay giá trị ban đầu và lỗi khi chạy. Với P2–P4, lỗi khi chạy được ưu tiên kể cả khi kết quả in ra khớp. Kiểm tra tự động chỉ phát hiện các mẫu đã lập trình, chưa đo được điểm chẩn đoán của giảng viên.

**So sánh template với LLM viết lại có kiểm soát** ([task3_compare.py](../experiments/task3_compare.py)): xem mục 3.1. Mistral chỉ viết lại câu chữ từ đúng các sự kiện của template v4. Bản viết lại chỉ được dùng khi qua cả 8 lớp kiểm tra, không thì quay về template. Mistral cũng làm giám khảo (LLM-judge) để tham khảo. Vì giám khảo và người viết lại là cùng một mô hình, kết quả có thể thiên vị bản LLM viết. Điểm giám khảo không bao giờ được dùng làm căn cứ duy nhất.

### 3.1. Kết quả so sánh (32 bài mẫu, nhãn v5 dev)

Bảng này lưu kết quả gốc ở `92e1e07` từ `results/runs/v5/task3_compare_summary.json`. Cả bốn phương án dùng chung phần luật v5 bỏ edge. Sau khi chỉnh mẫu phản hồi, lượt kiểm tra này chưa gọi lại giám khảo Mistral.

| Văn bản | Điểm chẩn đoán do giám khảo chấm (0–10) | Giám khảo báo vi phạm | Vi phạm nghiêm trọng (kiểm tra 8 lớp) | Nhãn không được nhắc | Phải quay về template | Số từ trung bình |
|---|---:|---:|---:|---:|---:|---:|
| Template v3 | 6,94 | 7 | 1 | 7 | — | 42,6 |
| **Template v4** | **7,22** | 10 | **0** | **0** | — | 51,8 |
| LLM viết lại, có kiểm soát | 7,13 | 10 | 0 | 13 | 6/32 | 40,9 |
| LLM viết lại, không kiểm soát | 7,00 | 9 | 6 | 15 | — | 40,4 |

**Nhận xét:**
- Viết lại không kiểm soát thì Mistral tự thêm chỉ dẫn sửa ở Level 2 trong 6/32 bài, ví dụ "Hãy kiểm tra lại tên và đường dẫn của tệp hoặc thay đổi cách khai báo…". Theo metric Task 3, những bài này bị **0 điểm**. LLM cũng làm rơi các nhãn đã có trong 13–15 bài.
- Giám khảo LLM báo 10 vi phạm ở template v4. Theo lần rà soát ban đầu, cả 10 phản hồi đều không chứa code hay cách sửa. Cần đối chiếu với giảng viên trước khi xem đây là kết quả chấm chính thức.
- Điểm chẩn đoán của template v4 cao nhất, dù giám khảo có thể thiên vị văn bản do chính nó viết.

**Quyết định:** nộp template v4, không dùng LLM để viết lại.

## 4. Chi phí và khả năng tái lập

| Bước | Thời gian | Bộ nhớ | Ghi chú |
|---|---|---|---|
| Sinh dữ liệu tổng hợp (WSL, 7 tiến trình) | 3 phút 12 giây | — | Seed 42. Tập giữ lại có mã băm SHA cố định nếu thời gian chạy probe ổn định |
| `evaluate_v5.py` | 23–33 giây | Python đỉnh 71 MB | Dùng cache |
| `task2_v5.py` (Task 2 + Task 3 public) | 6,0 giây | — | Dùng cache probe |
| Prompting Mistral 7B, 64 lượt gọi | trung vị 12,2 giây/lượt | VRAM 4.970 MiB | temperature 0, seed 42 |
| LoRA, mỗi lượt | khoảng 5,5 phút | VRAM đỉnh 2.330 MiB | 12 lượt, tổng cộng khoảng 66 phút |

**Phần cứng:** RTX 2060 6 GiB, 2 × Xeon E5-2680 v4, 64 GB RAM.

**Phần mềm:**
- `py -3.10`: scikit-learn 1.6.1.
- `.venv-gpu`: torch 2.14.1+cu126, peft 0.21.3, transformers 4.52.4.

**Tái lập từ cache trên Windows.** Cần dữ liệu của môn, các cache của `.\archive\scripts\run_refined.ps1`, `.\archive\scripts\run_v4.ps1`, kết quả `results/runs/task2_joint/report.json` và dự đoán OOF của v1. Lần kiểm tra này dùng lại dữ liệu tổng hợp, cache LLM và LoRA. Không huấn luyện lại GPU. Mã băm SHA-256 của hai file dự đoán sau khi sửa như sau.
- Task 2: `b5931b8b3d2ee3a4ca258e3e429cb637843a6f30207c3266a4633a658c1cae13`
- Task 3 `0c832bd70ead98128f9ad4bb21cb451ce1aff2efaf693c8d2a03153d3ee131b2`

Python 3.10 chạy thành công 71/71 kiểm thử, gồm 22 kiểm thử riêng của `test_v5`. Python 3.12 bỏ qua 7 do thiếu thư viện. Hai file đều qua `quickcheck.py` với 328 bài. Hai lần chạy từ cache cho mã băm trùng khớp và cùng 37 kết quả đánh giá Task 2. Toàn bộ 34 kết quả trước đây được tái lập, có điều chỉnh tên dòng luật v5 trên tập tổng hợp.

## 5. Phát hiện về dữ liệu và metric (ứng viên điểm thưởng)

1. **Edge case gần như không được giảng viên dùng làm nhãn.** 22/32 bài bị trừ điểm `edge_case`, nhưng 0/32 bài có nhãn này. Hai metric dùng hai khái niệm khác nhau.
2. **Quy ước cho nhãn vắng ảnh hưởng tới Macro-F1.** Với 10 nhãn cố định và một nhãn vắng, dự đoán hoàn hảo trên mẫu đạt 0,9 nếu dùng `zero_division=0` và 1,0 nếu dùng `zero_division=1`. So sánh v4 với v3 không thể xác định riêng quy ước này vì hai bản còn khác luật gán nhãn Hàm.
3. **`compilable` khác với khả năng tạo chương trình chạy được trên máy.** Có trường hợp bài chỉ chứa chú thích được chấm `compilable = 1` và chỉ có nhãn style.
4. **Đầu vào Task 3 khác nhau giữa mẫu và public.** Ở mẫu, đầu vào có `taxonomy_error`. Ở public, trường này được thay bằng `test_report`. Nếu đánh giá Task 3 trên mẫu bằng nhãn thật thì là rò rỉ.
5. **Không có yêu cầu Level 4 trong 700 ID** (177 / 376 / 147 cho Level 1/2/3).
6. **Phân bố nhãn rất lệch và đề mẫu không phủ được public.** Số mẫu dương trên 32 bài là [6, 2, 12, 6, 1, 5, 0, 4, 3, 2]. 239/328 bài public thuộc 4 dạng đề không có mẫu nào.

## 6. Các phương án fine-tune đã cân nhắc (mục 6 của debai2)

| Phương án | Trạng thái | Lý do hoặc kết quả |
|---|---|---|
| LoRA nhiều lớp | Đã chạy | Áp dụng cho mọi phép chiếu của 24 lớp. Đạt 0,29–0,35, tốt hơn LoRA một lớp (0,18) nhưng vẫn thua LR (0,48–0,52) |
| Gradient checkpointing và gradient accumulation | Đã dùng | Lô hiệu dụng 8 gồm micro-batch 2 × 4 bước. VRAM 2,3 GB |
| Weighted BCE và Asymmetric Loss | Đã so sánh | ASL tăng recall nhưng FP tăng gấp đôi. Ngoài fold, Macro-F1 tương đương nhau (0,31 so với 0,29) |
| Focal Loss | Không chạy riêng | ASL với γ⁻ > 0 và γ⁺ = 0 là dạng tổng quát của focal cho multi-label. Thêm một biến thể chỉ làm tăng số lần thử trên 32 bài |
| Early stopping | Không dùng | Không có tập xác nhận độc lập. Tách thêm từ 24 bài train sẽ chỉ còn khoảng 6 bài. Cố định 3 epoch trước khi chạy |
| QLoRA 4-bit | Không chạy | Model 0.5B ở fp16 đã vừa 2,3 GB. QLoRA chỉ có ích với model ≥ 1,5B, đưa vào lộ trình |
| RL (REINFORCE) | Không chạy lại | Kết quả của Codex trên cùng fold: LoRA 0,179 giảm còn 0,166 khi thêm RL. Lý do ở phần phản biện |
| Contextual bandit và Bayesian Optimization | Không dùng | Đây là **tối ưu tham số**, không phải RL. Lưới α × t chỉ có 25 điểm và được chọn trên dữ liệu tổng hợp |

**Yêu cầu fine-tune mô hình open-weight của môn học.** LoRA trên Qwen2.5-Coder-0.5B đã được huấn luyện và đánh giá đầy đủ theo 3 giao thức. Tuy vậy, file nộp v5 dùng LR, vì LoRA kém hơn trên mọi giao thức sạch. Nếu môn học bắt buộc file nộp phải đi qua mô hình đã fine-tune, phương án thay thế là luật + LoRA BCE với α và t chọn trên dữ liệu tổng hợp. Phương án này đạt 0,717 ngoài fold, nhưng phần luật trong đó vẫn là điểm dev. Nhóm cần hỏi lại giảng viên.

## 7. Trả lời các câu hỏi phản biện ở mục 11

- **Nếu là giảng viên, sẽ trừ điểm ở đâu?**
  - Luật được viết và chấm trên cùng 32 bài.
  - Quy ước gán nhãn dữ liệu tổng hợp do nhóm tự đặt.
  - Không có tập kiểm tra độc lập có nhãn.
  - Fine-tune chưa đóng góp vào file nộp.
  - Đặc trưng tĩnh vẫn dựng bằng regex.
  - Chưa có báo cáo 10–15 trang và model card hoàn chỉnh.
- **Nếu đối thủ có mô hình mạnh hơn, lợi thế của nhóm là gì?** Bằng chứng thực thi trong sandbox: biên dịch, ca thử, UBSan, probe theo từng câu. Thêm vào đó là bộ sinh dữ liệu có nhãn được kiểm chứng bằng chạy thật. Một model mạnh nhưng chỉ đọc mã vẫn không thấy được lặp vô hạn hay sai trường dữ liệu. Ngay cả Mistral 7B nhận đủ bằng chứng mà không học cũng chỉ đạt 0,16.
- **Hệ thống có học đặc trưng lỗi thật, hay học thuộc 32 bài?**
  - Luật có học thuộc một phần: 0,76 trên 32 bài, nhưng 0,59 trên chương trình mới.
  - LR chỉ học từ bài thật thì học thuộc theo đề: 0,07 khi giữ riêng một đề.
  - LR học từ tổng hợp không thấy nhãn thật nào vẫn đạt 0,50, tức là có học được một phần đặc trưng lỗi.
- **Nếu private có dạng đề mới, hệ thống có chạy được không?** Quy trình hiện ánh xạ mã đề qua `KINDS` và cần cache theo đề. Mã đề lạ chưa có phương án dự phòng tự động. Cần bổ sung ánh xạ, bộ kiểm thử và kiểm tra lại đặc trưng trước khi suy luận.
- **Bỏ LLM thì kết quả thay đổi bao nhiêu?** V5 vẫn dùng tín hiệu LLM qua các luật cũ trong `refined.infer`. Khi tính lại luật với vector mô hình bằng 0 và bỏ tín hiệu review, 15/328 bộ nhãn từ luật thay đổi và 7/328 bộ nhãn cuối thay đổi. Trên mẫu, khi LR chỉ học tổng hợp, Macro-F1 giảm từ 0,6631 xuống 0,6521. Hai kết quả này có trong `public_without_cached_llm` và `syn->real:fusion without cached LLM`. Thử nghiệm Mistral RAG ở mục 2.1 là phép đo riêng.
- **Bỏ RL thì kết quả thay đổi bao nhiêu?** v5 không dùng RL. Trên cùng fold, bỏ RL làm LoRA tăng từ 0,166 lên 0,179 (số liệu của Codex). UCB ở v1 là chọn chiến lược, đã bị v2 thay thế.
- **Thành phần nào đóng góp nhiều nhất?**
  - LR vẫn sử dụng bằng chứng thực thi. Điểm 0,5042 đo LR học tổng hợp khi bỏ phần luật kết hợp. Chưa đo riêng tác động của việc bỏ bằng chứng thực thi.
  - Thứ hai là dữ liệu tổng hợp. Khi giữ riêng một đề, điểm tăng từ 0,07 lên 0,52.
  - Fine-tune và RL không đóng góp vào file nộp.
- **Nên đầu tư tiếp hướng nào, bỏ hướng nào?** Đầu tư vào mở rộng lời giải gốc và đột biến, AST thật, và thêm harness. Bỏ RL trên Macro-F1, prompting làm bộ phân loại chính, và chọn siêu tham số trên 32 bài.
- **Có bằng chứng v5 tốt hơn v3 và v4 không?** **Chưa có bằng chứng trực tiếp.**
  - Mốc 0,7634 của v4 là điểm phát triển. Mốc 0,6728 của v5 dùng LR ngoài fold nhưng vẫn có luật xây dựng từ 32 bài. Cả hai chưa thay thế được phép đo trên tập độc lập.
  - Bằng chứng gián tiếp: thành phần học của v5 tốt hơn luật trên chương trình mới, ở mọi dạng đề (mục 2.2).
  - Chỉ lượt nộp public mới trả lời được. Nếu v5 thấp hơn 0,3484 thì giữ v3.

## 8. Những gì chưa làm và lý do

- **Chưa nộp leaderboard**, theo quy định. Xem thứ tự đề xuất trong [lộ trình](LO_TRINH_HOAN_THIEN_DO_AN.md).
- **Chưa chạy prompting Qwen2.5-Coder-1.5B và chưa chạy prompting trên 328 bài public.** Mistral 7B đã cho thấy prompting kém hơn hẳn (0,08–0,16), nên không đáng chạy thêm khoảng 1,5 giờ.
- **Không chạy RL mới, không dùng Bayesian Optimization.** Lý do ở mục 2.3.
- **Không dùng public làm dữ liệu huấn luyện hay phần thưởng.** Không gán nhãn tay cho public.
- **Chưa có AST thật** (tree-sitter hoặc clang). Các đặc trưng tĩnh vẫn dựng bằng regex.
