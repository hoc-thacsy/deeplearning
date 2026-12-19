# Chạy ba task trên bộ public ngày 16/12/2026

> Tài liệu lịch sử. [Chọn tệp nộp theo điểm mới nhất](../../results/NOP_BAI/README.md).

## Kết quả được chọn

Ba file bên dưới có cùng 328 ID như bộ public. Mỗi task dùng một file riêng. Đây là phiên bản đầu tiên. Xem [bản thử mới và điểm các lần nộp trước](CAI_TIEN_TASK_2_3.md). Các đường dẫn trong `results/runs/` chỉ có trên máy chạy.

| Task | File | Kết quả kiểm tra |
|---|---|---|
| 1 | [Điểm và rubric](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task1_V1_0.8892.json) | 328 tổng hợp lệ. 39 bài không vượt điều kiện P1 đều có tổng tối đa 1. |
| 2 | [Nhãn lỗi](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V1_0.3125.json) | 328 danh sách hợp lệ, 89 danh sách rỗng. |
| 3 | [Nhãn và phản hồi](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V1_0.4756.json) | 115 bài Level 1, 163 bài Level 2 và 50 bài Level 3. Nhãn khớp Task 2 trên 328 bài. |

Đã đối chiếu các mức với `data/t3-feedback/task3_requested_levels.json`. Chỉ dùng 328 ID có đề và mã nguồn trong bộ public. Không tạo phản hồi cho 372 ID chỉ có mức yêu cầu. Bộ kiểm tra cục bộ không phát hiện dấu hiệu đưa mã sửa ở Level 1–2. Chưa có công cụ chấm ngữ nghĩa chính thức nên không thể xác nhận mọi nhận xét đều đúng mức hoặc đúng nguyên nhân.

## So sánh trên bộ minh họa

Dùng 32 bài có nhãn, chia bốn phần theo loại đề, gom mã giống nhau sau khi loại chú thích. Mỗi lượt huấn luyện chính sách trên ba phần và dự đoán phần còn lại. Tính chỉ số trên 32 dự đoán ghép lại. Điểm của chiến lược cố định được tính trên cùng 32 bài. Đã dùng bộ mẫu trong quá trình phát triển và chọn cấu hình, nên các số này chỉ có giá trị thăm dò. Không có dữ liệu train chính thức hoặc nhãn public trong thư mục.

| Chiến lược | QWK ↑ | MAE ↓ | Macro-F1 ↑ | Micro-F1 ↑ |
|---|---:|---:|---:|---:|
| Qwen trả điểm và một lỗi chính trực tiếp | 0,0309 | 3,3438 | 0,06865 | 0,28571 |
| Quy tắc cơ bản theo kiểm thử, lấy một lỗi chính | 0,6733 | 1,5625 | 0,24513 | 0,43478 |
| UCB riêng theo loại đề | 0,6649 | 1,7188 | 0,35421 | 0,52381 |
| UCB dùng chung hai loại đề | 0,6614 | 1,6250 | 0,36532 | 0,54118 |
| Quy tắc cố định số 1 | **0,6805** | **1,5000** | **0,36532** | **0,54118** |

**Quyết định.** Task 1 dùng quy tắc cố định số 1 vì QWK cao nhất trong các phương án đã thử. Điểm được tính từ biên dịch, kết quả kiểm thử, mức hoàn thành và ràng buộc của đề. Task 2 và 3 dùng chính sách UCB học chung. Chính sách này chọn cùng cách chẩn đoán và cách diễn đạt như quy tắc cố định số 1. Chưa có bằng chứng RL tốt hơn quy tắc cố định mạnh nhất. Bản UCB riêng theo loại đề được giữ ở `results/runs/rl/public/contextual_only/` để đối chiếu, có 48 tổng hoặc bộ điểm thành phần khác bản chính. Không ghép file dự đoán ngoài fold trong `oof_sample/` vào bài nộp.

## Cách làm và giới hạn

- `joint_llm.py` chạy Qwen2.5-Coder 1.5B trên máy cho 32 bài mẫu và 328 bài public. Mô hình nhận bản tóm tắt yêu cầu từng đề và mã đã bỏ chú thích. `review_failures.py` chạy thêm trên 152 bài public có kết quả cần chẩn đoán. Nhãn thật và mức phản hồi không được đưa vào mô hình chấm điểm hay phân loại lỗi.
- `probe_cpp.py` chạy g++ C++11 trong Bubblewrap trên WSL, tách mạng và giới hạn tài nguyên. Với bài nhiều câu, kiểm tra cú pháp trước rồi ghép bộ gọi hàm riêng. Có 247 bài public vượt bước kiểm tra biên dịch tương ứng. Tổng cộng 4.562 lượt thử stdin/stdout và 266 lần gọi thử cho bài nhiều câu. Đây là ca tự xây. Với bài đọc CSV, thử 20 dòng và 5 dòng. Với hàm nhận số dòng qua tham chiếu, thử cả giá trị ban đầu 0 và giá trị bằng số dòng. Trạng thái P1 dựa trên số lượng và tên đúng thứ tự, đánh giá thêm một số trường chi tiết. Việc thiếu trường, khác chuẩn biên dịch và hành vi không xác định của C++ có thể làm sai điểm.
- `evidence.py` hợp nhất bằng chứng thành các phương án chấm, nhãn lỗi và câu phản hồi tiếng Việt theo mức. Phản hồi dùng mẫu câu theo chẩn đoán. Level 1 chỉ báo tình trạng chung, Level 2 nêu vị trí hoặc hiện tượng và nguyên nhân có thể xác định, Level 3 thêm hướng kiểm tra. Các biểu thức kiểm tra cú pháp có thể bỏ sót lời giải bằng lời. Hai tệp rỗng và hai tệp chỉ có chú thích vẫn giữ ID.
- `run_bandit.py` dùng học tăng cường một bước theo thuật toán UCB. Mỗi lần thử chọn một hành động, lấy mẫu có hoàn lại từ phần huấn luyện rồi chỉ cập nhật phần thưởng trung bình của hành động đó. Hệ số khám phá 0,35, 180 lượt mỗi task cho từng nhóm, seed 42. So sánh chính sách riêng cho bài một câu và nhiều câu với chính sách dùng chung. Có 4 phương án chấm, 4 phương án chọn nhãn và 2 cách diễn đạt. File [report.json](../../results/runs/rl/public/report.json) lưu số lượt thử, phần thưởng, cấu hình và kết quả.
- Phần thưởng Task 1 kết hợp 70% QWK quy đổi về 0–1, 20% độ chính xác theo MAE và 10% tỷ lệ khớp từng chiều. Task 2 dùng 85% macro-F1 và 15% micro-F1. Với nhãn không có mẫu dương thật và không có dự đoán dương, quy ước F1 bằng 0. Task 3 dùng kiểm tra mức tự động và độ trùng từ với nhận xét giảng viên. Chỉ số trùng từ không thể đánh giá đầy đủ chẩn đoán. Khi chọn bản nộp, giữ Task 3 cùng phương án chẩn đoán với Task 2. Không dùng phản hồi giảng viên làm đầu vào hay phần thưởng Task 1–2.
- UCB học cách chọn hành động. Trọng số LLM giữ nguyên. Yêu cầu fine-tune mô hình open-weight của môn học vẫn cần thực hiện riêng.

## Chạy lại

Trên máy hiện tại, chạy từ thư mục dự án bằng PowerShell. Lệnh dưới dùng lại kết quả mô hình và kiểm thử đang lưu trên máy, huấn luyện lại bandit và ghi lại các file đầu ra trong `results/runs/rl/public/`.

```powershell
.\archive\scripts\run_rl.ps1 -FromCache
```

Để chạy các bước còn thiếu từ dữ liệu gốc, cần Python 3.12 trên Windows, WSL Ubuntu 22.04 với Python 3.10+, g++ 11.4, Bubblewrap và Ollama đang chạy trên máy với `qwen2.5-coder:1.5b`. Trên máy này có thể dùng Bubblewrap tại `results/runs/tools/usr/bin/bwrap`. Chạy `.\archive\scripts\run_rl.ps1` với cổng mặc định 11434 hoặc thêm `-Port 11435` khi dùng cổng riêng. Để đo mới hoàn toàn, dùng thư mục làm việc mới có cùng cấu trúc dữ liệu và chưa có thư mục `results/runs/rl/`. Không tái dùng cache khi thay đổi đề, mã, bộ kiểm thử hay mô hình. Khi biên dịch lại có thể phát sinh khác biệt do chương trình sinh viên có hành vi không xác định hoặc hết thời gian.

Máy chạy có RTX 2060 6 GiB, khoảng 64 GiB RAM, Ollama 0.6.5, nhiệt độ 0. Digest mô hình `d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668`. Không dùng API thương mại. Không nộp dữ liệu, nhật ký hoặc dự đoán lên Git.
