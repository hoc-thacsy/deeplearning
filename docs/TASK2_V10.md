# Task 2 V10 · Kiểm tra lỗi so sánh khi ghép tên đăng nhập

Các bảng dưới đây dùng GCC 15.2. Xem [đối chiếu với GCC 11.4 và bộ tệp thử cuối](KE_HOACH_TOP_1.md).

**Ngày 19/12/2026, nên giữ V9 đã nộp.** Ảnh bảng xếp hạng cho thấy V9 đạt Macro-F1 0,3631 và Micro-F1 0,4867. Khoảng cách với hạng hai là 0,0001 Macro-F1. V10 chưa có điểm public.

## Đối chiếu bản đã nộp và bản chạy lại

| Nguồn | Đầu SHA-256 | Lượt nhãn | Nhập/xuất | Hard-code | Bài không gán nhãn |
|---|---|---:|---:|---:|---:|
| V9 đã nộp theo [báo cáo](BAO_CAO_VI.md) | `43c5af99c66d` | 372 | 22 | 11 | 85 |
| V9 dựng lại trên máy này | `929f1150202b` | 381 | 22 | 11 | 85 |

Dự đoán tính trực tiếp từ cache V9 khớp bản dựng lại trên cả 328 bài. Chênh lệch 9 lượt nhãn với báo cáo chưa cho biết có bao nhiêu bài khác nhau. Không còn tệp `predictions.json` đã nộp để đối chiếu từng bài. [V10 trên V9 dựng lại](../results/runs/experiments/task2_v10/rebuilt/predictions.json) chỉ dùng cho thử nghiệm cục bộ.

## Phép thử

V9 có thể gán đồng thời lỗi logic và lỗi thuật toán khi chương trình chọn tiền tố hợp lệ nhưng thừa ký tự. V10 kiểm tra xem sai lệch có xuất hiện đúng lúc ký tự tiếp theo của tên bằng ký tự đầu của họ hay không.

1. Chỉ xét bài ghép tên đã có cả hai nhãn, có thể kèm lỗi style. Đối chiếu đủ 36 ca cũ theo thứ tự với giả thuyết sai ở dấu bằng.
2. Tạo 9 nhóm, mỗi nhóm 3 đầu vào chỉ khác một ký tự, lần lượt nhỏ hơn, bằng và lớn hơn ký tự mốc. Đáp án được tính độc lập bằng cách duyệt mọi cặp tiền tố hợp lệ.
3. Chạy cả 63 ca trong Bubblewrap trên mã gốc và bản sao tạm thay đúng một phép so sánh. Mã gốc phải khớp giả thuyết ở mọi ca. Bản sao phải đúng 63/63. Nếu đạt, V10 giữ lỗi logic và gỡ riêng lỗi thuật toán. Mọi thay đổi chỉ tồn tại trong bản sao tạm.
4. Cả sáu chương trình đối chứng đều đạt kỳ vọng. Chỉ chương trình sai dấu bằng được gỡ nhãn. Một đối chứng có lỗi thứ hai qua được bước đối chiếu 36 ca cũ nhưng bị phát hiện ở 27 ca mới.

## Kết quả đo trên cùng môi trường

| Dữ liệu | Số bài đổi | Macro-F1 V9 → V10 | Micro-F1 V9 → V10 |
|---|---:|---:|---:|
| 32 mẫu có nhãn, dùng cache Qwen | 0 | 0,70340 → 0,70340 | 0,81818 → 0,81818 |
| 32 mẫu trên, tắt Qwen | 0 | 0,67795 → 0,67795 | 0,79070 → 0,79070 |
| 439 bài tổng hợp | 4 | 0,63439 → 0,63467 | 0,72614 → 0,72816 |
| 142 bài tổng hợp có tối đa một lỗi cài vào | 2 | 0,63591 → 0,63591 | 0,70707 → 0,71186 |
| 328 bài public, dùng V9 dựng lại | 2 | Chưa có nhãn | Chưa có nhãn |

Trên 439 bài tổng hợp, số báo sai lỗi thuật toán giảm từ 86 xuống 82, số nhận diện đúng giữ ở 3 và số bỏ sót giữ ở 3. Bốn bài được sửa đến từ hai chương trình gốc `nameA` và `nameC`. Khi loại lần lượt từng gốc, Macro-F1 tăng trong 14/15 lượt và giữ nguyên trong một lượt. Bộ 142 bài đơn giản không có mẫu dương nhãn thuật toán nên giảm báo sai cũng không tăng Macro-F1 của bộ này.

## Rủi ro và dữ liệu còn thiếu

Trong 32 bài mẫu thật không có đề ghép tên. Quy ước nhãn của bộ sinh tổng hợp xem sai dấu bằng là lỗi logic. Người chấm có thể gán đồng thời cả hai nhãn. Hai bài bị tác động trong số 73 bài ghép tên public có độ tương đồng Jaccard 0,7615 theo cụm 5 token. Bằng chứng về khả năng khái quát còn hạn chế.

Khi chỉ gỡ hai lượt của cùng một nhãn, Macro-F1 chỉ có thể tăng nếu **cả hai lượt đều gán thừa** và nhãn đó vẫn còn ít nhất một dự đoán đúng. Nếu gỡ nhầm chỉ một lượt đúng, F1 của nhãn giảm. Nên xin thêm mẫu ghép tên được giảng viên gán nhãn độc lập, nhất là trường hợp so sánh bằng và các bài chọn sai phương pháp.

## Chạy lại

Cần bộ dữ liệu được cấp, các cache kiểm thử, cảnh báo, kiểm tra chi tiết và bộ tổng hợp theo [hướng dẫn tái lập](REPRODUCE.md). Dùng Linux hoặc WSL có Bubblewrap và g++. Khi có đủ hai lượt cache Qwen cho tập mẫu, thí nghiệm tự báo thêm điểm dùng Qwen.

```bash
.venv/bin/python -m unittest -q tests.test_task2_v10
.venv/bin/python -m src.experiments.task2_v10
```

Xem `results/runs/experiments/task2_v10/metrics.json` để đối chiếu từng nhãn và từng lượt bỏ gốc. Khi chỉ có V9 dựng lại, dự đoán nằm riêng trong thư mục `task2_v10/rebuilt/`. Lệnh trên không gửi bài.
