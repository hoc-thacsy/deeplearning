# Task 2 · Ba lượt phản biện sau Proof25

**Nếu vẫn ở 0,3779 và còn một lượt, ưu tiên [Order24 · predictions.json](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json).** Điểm cũ 0,3820 cao hơn mốc hạng 4 trong ảnh 0,0007. Tên bản cũ được đối chiếu theo lịch sử, chưa có mã băm từ cổng. Chưa có kết quả khôi phục. Không dùng lượt cuối cho Pair25.

[Trao đổi với Gemini 3.1 Pro Preview](../results/portable/next25/gemini_after_proof25.json) gồm ba lượt ngày 25/12. Codex gửi mô tả, số liệu tổng hợp và ví dụ tự tạo. Không gửi bài sinh viên, mã định danh hay tệp dự đoán. Tổng API ghi nhận 11.995 token. Chưa có hóa đơn xác nhận chi phí.

## Lượt 1 · Có nên ưu tiên một nhãn duy nhất?

Gemini ban đầu khuyên nộp Pair25 và thử giữ một trong ba nhãn theo thứ tự thuật toán, mảng, logic. Các nhãn khác giữ nguyên. Codex thử trên 32 mẫu thật với luật nền V13. [Kết quả](../results/portable/next25/critique.json) cho thấy giảm Macro-F1 ở cả hai phiên bản GCC.

| Bằng chứng trên cùng 32 mẫu | Luật nền | Ép thứ tự ưu tiên | Số nhãn đúng bị bỏ sót trước → sau |
|---|---:|---:|---:|
| GCC 11 | 0,77674 | 0,77394 | 4 → 6 |
| GCC 15 | 0,71340 | 0,70498 | 5 → 8 |

Bốn bài có lỗi thuật toán, 12 bài có lỗi logic và một bài có cả hai. Với giả định độc lập, kỳ vọng là 1,5 bài. PMI −0,585 bit và kiểm định Fisher một phía p = 0,515 chưa cho thấy bằng chứng rõ về liên hệ âm. Một bài khác có cả lỗi mảng và logic. Đây là phân tích thăm dò trên bộ đã dùng phát triển luật. [Pair25](SAU_PROOF25.md) chỉ xét trường hợp hẹp hơn và có cận tăng public khoảng 0,0036, cận giảm khoảng 0,0130 từ Order24 khi lấy trung bình đều 10 nhãn.

## Lượt 2 · Kích thước đầu vào có giải thích được lỗi mảng?

Gemini rút khuyến nghị nộp Pair25 và đề xuất so sánh n = 100 với n = 10.000. Trong 73 bài lọc trùng, 32 có nhãn mảng do Order24 dự đoán. Có 20 bài trong số đó có cờ vượt biên ở cả hai bộ bằng chứng GCC. Jaccard bằng 20/32 = 0,625 với nhãn mảng, bằng 0/26 với nhãn ca biên. Luật cũ đã dùng cờ này, nên không thể coi độ trùng khớp là độ chính xác so với giảng viên.

[Phép thử trên 12 bài còn lại](../src/probes/capacity25.py) chạy 16 đầu vào mỗi bài ở cả -O0 và -O2. Bốn kích thước là 100, 1.000, 1.001 và 10.000. Mỗi kích thước có bốn dãy gồm nhiều phần tử lặp, giá trị mới cuối dãy, số 0 duy nhất cuối dãy và các phần tử phân biệt giảm dần.

| Nhóm theo thứ tự kiểm tra | Số bài |
|---|---:|
| Đầu ra hoặc trạng thái chạy khác giữa hai mức tối ưu | 4 |
| Hai mức nhất quán nhưng có lần chạy lỗi | 3 |
| Chạy xong và sai ngay ở n = 100 | 2 |
| Đúng cả 16 ca trong hai chế độ | 3 |

Hai lần chạy cho cùng số lượng theo nhóm, một số kết quả từng ca dao động. Không có bài ổn định chạy xong mọi ca, đúng toàn bộ ở n = 100 rồi sai ở n = 10.000. Hai chương trình tự viết dùng bộ đệm 1.000 ô hoặc giới hạn nhầm số lần lặp cho cùng đầu ra ở mọi ca. Mảng 8 ô cũng có thể sai ngay từ n = 100. Không thể suy ra nguyên nhân chỉ bằng kích thước.

## Lượt 3 · Kiểm tra trực tiếp trong mã

Gemini đồng ý giữ Order24 và chưa loại nhãn mảng. Codex kiểm tra [cú pháp C++](../src/probes/index25.py) bằng Tree-sitter trên 12 bài. [Kết quả](../results/portable/next25/index25.json) có 5 bài khai báo mảng bằng số thập phân trực tiếp, chỉ 1 bài có giá trị dưới 10.000. Tám bài có kích thước bằng tên hoặc biểu thức, các nhóm có thể giao nhau. Không thấy cận trên dạng so sánh trực tiếp biến với số thập phân trong vòng lặp. Phép rà này chưa giải hằng số, bí danh, luồng dữ liệu qua hàm hay vai trò mảng. Một mảng nhỏ có thể chỉ chứa dữ liệu phụ.

Bước tiếp theo có giá trị nhất là đối chiếu các bài cùng dạng có nhãn độc lập được phép dùng. Trong lúc chưa có, có thể theo dõi biến chỉ số từ lúc đọc n tới lần ghi và phát hiện khi cùng một nhãn có nhiều nguyên nhân. Không nên đổi dự đoán trên cơ sở một cảnh báo hoặc việc thiếu cảnh báo.

## Chạy lại

Từ gốc dự án, dùng [môi trường và bộ nhớ đệm GCC](THU_NGHIEM_25_12.md). Phép rà cú pháp tùy chọn chỉ cần hai gói bổ sung trong thư mục tạm. Các lệnh sau không gọi API và không nộp bài.

```bash
.venv/bin/python -m src.experiments.critique25
syntax_dir="$(mktemp -d)"
.venv/bin/python -m pip install --target "$syntax_dir" --only-binary=:all: tree-sitter==0.25.2 tree-sitter-cpp==0.23.4
PYTHONPATH="$syntax_dir:." .venv/bin/python -m src.probes.index25
.venv/bin/python -m unittest -q tests.test_critique25
```
