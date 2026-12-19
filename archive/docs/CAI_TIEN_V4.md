# Task 2 v4 và Task 3 v3 ngày 17/12/2026

> Tài liệu lịch sử. [Chọn tệp nộp theo điểm mới nhất](../../results/NOP_BAI/README.md).

## 1. Tình trạng trước lượt này

Đối chiếu [đề bài](../../data/debai.md) với các báo cáo của Codex:

| Hạng mục | Đã có | Mốc public |
|---|---|---|
| Task 1 | Quy tắc từ kiểm thử C++ trong sandbox, tôn trọng điều kiện P1 | 0,8892 |
| Task 2 | v1 → v2 → v3: Qwen 1.5B cục bộ, kiểm thử C++, cảnh báo GCC, UBSan, quy tắc | 0,3125 → 0,3292 → **0,3484** |
| Task 3 | v1 dùng nhãn Task 2 v1. v2 dùng nhãn v3, chưa có điểm | 0,4756 (v1) |
| Yêu cầu mục 4 | Prompting Qwen, LoRA + REINFORCE trên Qwen2.5-Coder-0.5B, có đánh giá chéo theo nhóm | — |
| Còn thiếu | Báo cáo 10–15 trang, model card, slide, bảng đóng góp, chạy private | — |

Khoảng cách lớn nhất là 0,75 Macro-F1 trên 32 bài mẫu so với 0,35 trên public. Bốn trong sáu dạng đề public (72,9%) không có mẫu gán nhãn. Vì vậy lượt này không thêm quy tắc riêng cho dạng đề. Thay vào đó, lượt này sửa **cách ánh xạ bằng chứng sang nhãn** khi lời nhận xét của giảng viên trên mẫu cho thấy quy tắc cũ đi ngược thói quen gán nhãn.

## 2. Task 2 v4: hai thay đổi có bằng chứng

Trường `feedback` chỉ được đọc để phân tích thiết kế, giống cách đọc tài liệu mô tả nhãn. Nó không đi vào mô hình hay quy tắc lúc suy luận. Quy tắc mới chỉ dùng mã nguồn, kết quả biên dịch và kiểm thử.

**(a) Bỏ hẳn nhãn "Lỗi edge case".** Không có bài nào trong 32 bài mẫu mang nhãn này, dù 22 bài bị trừ điểm `edge_case`. Có 16 bài biên dịch được vẫn bị trừ điểm mà không mang nhãn. Đây là nhãn gần suy biến như đề đã cảnh báo. Nếu public cũng không có nhãn này, 13 lượt dự đoán của v3 không thể đúng. Khi đó, với quy ước F1 = 0 cho nhãn vắng thì không đổi điểm. Còn nếu script chấm chỉ lấy trung bình trên các nhãn xuất hiện hoặc dùng `zero_division=1` thì v4 được lợi.

**(b) Trong đề nhiều câu, câu chưa làm không phải "Lỗi hàm".** Mẫu cho thấy rõ điều này:

| Bài mẫu | Nhận xét giảng viên (rút gọn) | Nhãn thật | v3 |
|---|---|---|---|
| S101 | "P3 không làm", P4 crash | logic | logic + **hàm** |
| S109 | `return-statement with no value` | biên dịch | biên dịch + **hàm** |
| S108, S110, S112 | "P3, P4 không làm" | hard-code / logic | không gán hàm |
| S113, S114 | "lỗi stoi/stof khi convert" | **hàm** | hàm |

V4 chỉ giữ "Lỗi hàm" ở đề nhiều câu khi có bằng chứng trực tiếp: chuyển chuỗi sang số thất bại, hàm đã viết chạy tới cuối mà không trả giá trị (UBSan), lời gọi hoặc chữ ký không khớp lúc biên dịch, hoặc bộ thử không gọi được giao diện P1. Câu P1 còn trống thì giữ nguyên như v3 vì mẫu không có bằng chứng.

| Đo trên 32 bài mẫu | Macro-F1 (10 nhãn) | Micro-F1 | Macro trên nhãn có mặt | F1 trung bình từng bài | Đúng trọn bộ |
|---|---:|---:|---:|---:|---:|
| v3 | 0,75221 | 0,82222 | 0,83581 | 0,83646 | 19/32 |
| v3 + (a) | 0,75221 | 0,82222 | 0,83581 | 0,83646 | 19/32 |
| v3 + (b) | 0,76340 | 0,84091 | 0,84824 | 0,85729 | 21/32 |
| **v4 = (a) + (b)** | **0,76340** | **0,84091** | **0,84824** | **0,85729** | **21/32** |

Trên public, v4 đổi nhãn 43/328 bài: 13 bài bỏ edge case và 30 bài bỏ "Lỗi hàm" (57 → 27 lượt). Ở đề nhiều câu, tỉ lệ "Lỗi hàm" giảm từ 42% xuống mức gần với 13% của mẫu EX01. **Giới hạn:** (b) được rút ra từ chính bộ mẫu. Số đo mẫu chỉ cho thấy quy tắc nhất quán với lời giảng viên, không phải đánh giá độc lập. Quy tắc không có tham số học. Điểm public chỉ biết được khi nộp.

## 3. Task 3 v3: phản hồi theo cách giảng viên viết

Theo `task3_feedback.json`, mỗi bài Level 1–2 có lộ mã sửa bị 0 điểm. Các bài còn lại được chấm "độ chính xác chẩn đoán", đối chiếu với **nhãn đúng và nhận xét của giảng viên**. V3 dùng nhãn Task 2 v4 và thay đổi cách viết như sau:

- **Đề nhiều câu (124 bài, đều Level 2):** viết trạng thái từng câu như giảng viên, ví dụ "P1 đúng. P2 đúng. Ở P3, … P4 chưa làm." Khi P1 sai, thêm câu "P1 là câu tiên quyết nên P2–P4 không được chấm" giống mẫu S108, S110, S112. Có 61 bài có trạng thái từng câu.
- **Lỗi biên dịch Level 2–3:** trích thông báo GCC kèm số dòng như S109, S111, rồi giải thích bằng tiếng Việt. Bộ lọc thay `;`, `{`, `}` bằng chữ và bỏ tiền tố `std::`. Có 68/78 bài có trích dẫn. Các bài còn lại không có thông báo phù hợp nên giữ cách diễn đạt cũ.
- **Đề một câu:** ngoài quan sát chính kèm ca thử, có thêm tối đa 2 câu cho những nhãn dự đoán chưa được nhắc tới. Nhờ vậy phản hồi khớp với tập nhãn.
- **Level 1** giữ nguyên. Không nêu vị trí, nguyên nhân hay mã.

Kết quả là 175/328 phản hồi thay đổi. Bộ lọc của dự án và `quickcheck.py` không phát hiện lộ mã ở Level 1–2 (0/328). Nhãn Task 2 và Task 3 khớp trên 328 bài. Xem bảng đặt phản hồi cạnh nhận xét giảng viên trên 32 bài mẫu trong `results/runs/v4/report.json`, khóa `sample_feedback`.

## 4. Thứ tự nộp đề xuất

Đề cho 2 lượt mỗi ngày. Mỗi lượt chỉ kiểm chứng một thay đổi.

| Lượt | File | So với | Nếu kém hơn |
|---|---|---|---|
| 1 | `results/runs/v4/task2/predictions.json` | Task 2 v3 0,3484 | Nộp `results/runs/v4/task2_ablation/v3_func_rule/` để tách tác động của (a) |
| 2 | `results/runs/v4/task3/predictions.json` | Task 3 v1 0,4756 | Nộp lại `results/runs/refined/task3/` (v2) để biết riêng tác động của nhãn |

File quay lại vẫn là `results/runs/refined/task2/predictions.json` (v3). Kiểm tra trên máy cho SHA-256 của Task 2 v4 là `08d17c60…2170` và Task 3 v3 là `d182e19a…c0b9`.

## 5. Các hướng tiếp theo, vẫn bám đề

1. **Prompting có công cụ (mục 4, hướng prompting).** Đưa kết quả biên dịch, ca thử sai và trạng thái P1–P4 vào prompt. Yêu cầu LLM cục bộ đưa ra 10 quyết định độc lập. Few-shot chỉ lấy từ phần train của từng fold. Máy có `mistral:latest` 7B, có thể tải thêm `qwen2.5-coder:7b` (vừa RTX 2060 6 GiB với Q4). So với v4 trên 32 bài, đo trên cùng các fold như [báo cáo LoRA](BAO_CAO_TASK2_LORA_RL.md).
2. **Fine-tune có bằng chứng (mục 4, hướng fine-tune).** Dùng 64 tín hiệu cố định cộng đặc trưng mới của v4 (có/không bằng chứng hàm) làm đầu vào cho logistic hoặc LoRA. Giữ đánh giá chéo theo nhóm. Khi có tập train chính thức, chạy lại toàn bộ.
3. **Task 3 bằng LLM có kiểm soát.** Cho LLM viết lại câu chữ từ bằng chứng của v3, sau đó lọc mức bằng `leakage()`. Nếu không đạt, quay về mẫu câu. Đo bằng LLM-judge cục bộ so với 32 nhận xét giảng viên và ghi rõ đây là phép đo đại diện.
4. **Điểm thưởng dữ liệu/metric.** Có ba bằng chứng định lượng: nhãn edge case suy biến (0/32 có nhãn, 22/32 bị trừ điểm), tỉ lệ `compiles_locally = false` nhưng `compilable = 1`, và Macro-F1 trên 10 nhãn bị chặn ở 0,9 khi có nhãn vắng. Đề xuất khắc phục là báo cáo Macro-F1 trên nhãn có mặt và công bố quy ước `zero_division`.

## 6. Chạy lại

```powershell
.\archive\scripts\run_v4.ps1 -FromCache   # dùng cache của .\archive\scripts\run_refined.ps1, chạy unit test, sinh và kiểm tra hai file
.\archive\scripts\run_v4.ps1              # chạy lại cả pipeline v3 trước (cần WSL, Bubblewrap, Ollama)
```

Mã mới nằm trong [v4.py](../../src/grading/v4.py), kiểm thử trong [test_v4.py](../../tests/test_v4.py). Có 49/49 unit test đạt. Trước khi ghi file mới, `v4.py` dựng lại v3 và yêu cầu khớp từng bài với file v3 đã nộp. Dữ liệu, dự đoán và log vẫn nằm ngoài Git.

Công cụ hỗ trợ: Claude Code (Claude Opus 5.5) hỗ trợ phân tích, viết mã và báo cáo lượt này. Nhóm cần tự xác nhận nội dung.
