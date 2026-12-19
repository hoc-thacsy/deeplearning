# Thử nghiệm Task 2 ngày 17/12/2026

> Tài liệu lịch sử. [Chọn tệp nộp theo điểm mới nhất](../../results/NOP_BAI/README.md).

[File thử nghiệm](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V2_0.3292.json) có 328 ID public. Bản này thay đổi tập nhãn của 58 bài so với [bản đầu](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V1_0.3125.json). Task 1 và 3 giữ nguyên. Khi đánh giá Task 2, không dùng trường phản hồi, mức phản hồi hoặc điểm dự đoán từ Task 1.

## Kết quả trên 32 bài minh họa

| Cấu hình | Macro-F1 | Micro-F1 |
|---|---:|---:|
| Tệp đánh giá ngoài fold của bản đầu | 0,36532 | 0,54118 |
| Giữ tất cả nhãn có bằng chứng trong hàm chẩn đoán cũ | 0,37370 | 0,55172 |
| Thêm quy tắc đọc mã và tín hiệu kiểm thử | 0,59397 | 0,72340 |
| Thêm cảnh báo biên dịch GCC | 0,70786 | 0,74747 |

Bản mới dùng nhận định LLM và kết quả kiểm thử đã lưu. Các thay đổi gồm bỏ giới hạn hai nhãn, phân biệt sai định dạng đầu ra với lỗi đọc CSV, kiểm tra khoảng trắng trong chuỗi in và phân biệt đường dẫn cố định trong hàm đọc với tên tệp chỉ dùng trong hàm kiểm thử. Các cảnh báo được đối chiếu với mã và thông tin chạy thử. Quy tắc về style và số biến không dùng là giả thuyết cần kiểm chứng. Lần thử này không huấn luyện lại LLM hay chính sách RL.

**Giới hạn.** Nhóm đã xem nhãn của 32 bài để thiết kế quy tắc nên đây là kết quả trên dữ liệu phát triển. Chỉ một bài có nhãn lỗi mảng/chuỗi, hai bài có nhãn style, không có bài nào có nhãn edge case. Riêng việc nhận đúng một bài mảng/chuỗi đã làm tăng 0,10 macro-F1 trên bộ mẫu. Không thể suy ra mức tăng trên leaderboard. Chi tiết từng nhãn có trong [metrics.json](../../results/runs/task2_v2/metrics.json).

## Chạy lại

Cần dữ liệu lớp và cache kiểm thử, dự đoán LLM, kết quả bản cũ trên máy. Từ PowerShell tại thư mục dự án, chạy các lệnh dưới đây. Bước đầu dùng WSL và Bubblewrap để thu thập cảnh báo, có thể bỏ qua nếu cache còn nguyên.

```powershell
$env:PYTHONUTF8 = "1"
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u -m src.probes.task2_warnings
py -3.12 -m unittest -q
py -3.12 -m src.grading.task2_v2
py -3.12 -m src.quickcheck check --task 2 --file results/runs/task2_v2/task2/predictions.json --data data/public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release
```

Theo điểm người dùng cung cấp, Task 2 v2 đạt 0,3292. Xem [bản thử tiếp theo](CAI_TIEN_TASK_2_3.md) để đối chiếu.
