# Task 1 V6 · QWK public 0,9029, hạng 2

[Dự đoán V6](../results/runs/experiments/task1_v6/predictions.json) có 328 dòng, thay đổi 10 bài so với [V5 nền GCC 11](../results/runs/experiments/stability/task1/predictions.json). Bảy bài tăng một điểm và ba bài giảm một điểm. Không thay đổi bài nào trong 40 bài bị chặn P1 hoặc tám bài chạy lại cho kết quả dao động.

## So sánh cùng 32 bài mẫu

| Nhóm | QWK V5 | QWK V6 | MAE V5 | MAE V6 | Lệch từ ba điểm |
|---|---:|---:|---:|---:|---:|
| Toàn bộ, nền GCC 11 | 0,7803 | 0,8050 | 1,0938 | 0,9688 | 5 → 4 |
| 17 bài Armstrong | 0,8532 | 0,8968 | 0,5294 | 0,3529 | 1 → 1 |
| 15 bài danh sách liên kết | 0,6729 | 0,6863 | 1,7333 | 1,6667 | 4 → 3 |
| Toàn bộ, đổi nền sang GCC 15 | 0,7760 | 0,8009 | 1,1562 | 1,0312 | 5 → 4 |

V6 thay đổi bốn bài mẫu. Khi bỏ lần lượt từng bài khỏi phép tính với các luật đã cố định, chênh lệch QWK thấp nhất vẫn dương 0,0107. Các mẫu này đã được dùng để phân tích lỗi. Phép tính chỉ đo ảnh hưởng của từng bài. V6 tăng 0,0038 QWK public so với V4, MAE giảm từ 0,9848 xuống 0,9512. [Chi tiết theo rubric](../results/BANG_XEP_HANG_3_TASK.md). Chưa thể tách phần cải thiện của từng luật.

## Bằng chứng cho từng luật

Chỉ áp dụng khi hai môi trường cùng cho một bộ điểm V5 và cùng đề xuất thay đổi. Mỗi bài thay đổi tối đa một chiều, một điểm. [Báo cáo](../results/runs/experiments/task1_v6/report.json) chứa kết quả áp dụng riêng từng luật.

| Luật | Mẫu thay đổi | Public thay đổi | QWK mẫu nếu chỉ dùng luật này |
|---|---:|---:|---:|
| Phân biệt lời nhắc nhập liệu với sai định dạng đáp án | 2 | 2 | 0,7853 |
| Kiểm tra hai biên trên bản tạm bỏ chú thích | 1 | 1 | 0,7944 |
| Kiểm tra P1 đủ trường và P2 đủ năm ca gồm cấu trúc một phần tử | 1 | 1 | 0,7862 |
| Ghi nhận hiệu năng nếu qua cả ba ca 10.000 phần tử trên bản thường và bản có kiểm tra lỗi | 0 | 3 | 0,7803 |
| Trừ điểm hiệu năng khi cả hai trình biên dịch đều hết thời gian trên mọi ca thường, lần thử lại và có xác nhận của bản kiểm tra lỗi | 0 | 3 | 0,7803 |

Luật lời nhắc chạy lại mã nguyên bản trong Bubblewrap. Mọi ca phải có cùng lời nhắc và phần đáp án đúng cấu trúc. Điểm logic giữ nguyên. Luật bỏ chú thích giữ nguyên điểm biên dịch và I/O của tệp gốc. Hai luật hiệu năng chưa có bài mẫu tương ứng. Chạy đạt ở giới hạn đề chỉ là bằng chứng thực nghiệm về hiệu năng.

## Chạy lại

Cần cả hai bộ bằng chứng, V5 và các tệp kiểm tra độ ổn định trong [hướng dẫn thử nghiệm](KE_HOACH_TOP_1.md). Mã nguồn chỉ đọc dữ liệu Task 1 và kết quả kiểm thử. Tệp mới nằm trong `results/runs/experiments/task1_v6/`.

```bash
.venv/bin/python -m src.experiments.task1_v6
.venv/bin/python -m unittest -q tests.test_task1_v6 tests.test_task1_v5 tests.test_trials13
```
