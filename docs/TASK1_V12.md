# Task 1 V12 · phân biệt lỗi chọn tiền tố và lỗi in mảng

**Giữ V11 làm mốc nộp.** Với QWK 0,9146 và MAE 0,8567 của V11, [cận trên có điều kiện](CAN_QWK.md) của [V12](../results/NOP_BAI/02_THU_NGHIEM/Task1_V12/predictions.json) là **0,919725** khi làm tròn lên. Nếu giữ nguyên 328 bài có trọng số bằng nhau, QWK chuẩn trên thang 0–10 và làm tròn hai số liệu gốc tới bốn chữ số thập phân, bản thử này không thể vượt 0,9286. Điểm public V12 chưa biết.

## Kiểm chứng

Trong 55 bài public đủ điều kiện, 49 bài có cùng phân loại kết quả cho cả 64 ca khi chạy C++11 ở `-O0` và `-O2` trong Bubblewrap. Đây là hai bộ 32 ca, mỗi bộ chia bốn nhóm tám ca. Với tên đăng nhập, bốn nhóm kiểm tra việc dùng trọn tên, dừng trước ký tự lớn hơn, gặp ký tự bằng nhau và gặp lại ký tự nhỏ hơn sau khi đã phải dừng. Với mảng, bốn nhóm kiểm tra phần tử khác nhau, lặp liên tiếp, lặp cách quãng và số âm kèm số 0.

Tám bài thể hiện cùng dạng lỗi trên cả hai bộ. Cả tám cũng cho kết quả trùng nhau giữa hai cấu hình ở 40 ca bổ sung. Đề tên đăng nhập dùng độ dài từ 1 đến 10 và bảng chữ cái đầy đủ. Đề mảng dùng kích thước từ 1 đến 999. Các phép kiểm tra trước ở GCC 11 và GCC 15 phải cùng cho phép điều chỉnh. Các bài từng bị lỗi thực thi hoặc quá thời gian giữ nguyên.

| Quan sát | Số bài | Điểm logic | Kết quả 40 ca bổ sung |
|---|---:|---:|---|
| Kéo dài tiền tố khi ký tự bằng nhau | 3 | 2 → 3 | Đúng 31, 37 và 37 ca |
| Lấy cả ký tự sau điểm dừng | 2 | 2 → 3 | Mỗi bài đúng 24 ca |
| Ghép nguyên cả hai tên | 1 | 2 → 1 | Cả 40 ca đều ghép nguyên tên |
| Đếm đúng, bỏ phần tử đầu khi in | 1 | 2 → 3 | Cả 40 ca cùng lỗi |
| In thừa phần tử cuối | 1 | Giữ 2 | Cùng lỗi, từng bị lỗi thực thi ở bộ cũ |

Hai quy tắc cộng điểm cho tên đăng nhập yêu cầu đúng trên một nửa số ca ở cả bộ kiểm tra ban đầu và bộ bổ sung. Quy tắc trừ điểm yêu cầu đúng tối đa một phần tư số ca ban đầu. Bảy bài chỉ đổi điểm logic. Mọi bài nhiều câu giữ nguyên dự đoán V11 và điều kiện P1. Không dùng phản hồi hay mức lỗi.

Trên 32 mẫu thật, sáu bài Armstrong qua bộ kiểm tra mới mà không phát sinh điều chỉnh. Cả 32 dự đoán giữ nguyên. QWK 0,8375, MAE 0,8125, bốn bài lệch ít nhất ba điểm. Mẫu chỉ có Armstrong và danh sách liên kết, chưa có hai đề đã đổi điểm. **Các ca chạy xác nhận hành vi của chương trình. Việc chuyển hành vi đó thành điểm logic vẫn là giả thuyết.**

## Tái lập

Cần bộ dữ liệu, tệp V11 đã chấm, kết quả kiểm tra hai phiên bản GCC và bộ nhớ đệm các bước V6–V11. [Báo cáo](../results/runs/experiments/task1_v12/report.json) ghi mã băm và kết quả so sánh.

```bash
.venv/bin/python -m src.probes.task1_v12
.venv/bin/python -m src.probes.task1_v12_validation
.venv/bin/python -m src.experiments.task1_v12
.venv/bin/python -m unittest -q tests.test_task1_v12
```
