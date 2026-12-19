# Task 1 V5 · kiểm tra lại ngày 19/12/2026

Các bảng dưới đây dùng GCC 15.2. Xem [đối chiếu với GCC 11.4 và bộ tệp thử cuối](KE_HOACH_TOP_1.md).

**Giữ V4 đã chấm 0,8991.** V5 là thử nghiệm ngoại tuyến. Chỉ hai bài thay đổi trong 32 mẫu đã dùng để thiết kế luật. Bộ public thiếu nhãn nên chưa biết V5 có cải thiện thứ hạng hay không.

| Tập mẫu | QWK V4 chạy lại | QWK V5 | MAE V4 chạy lại | MAE V5 | Số bài lệch ít nhất 3 điểm |
|---|---:|---:|---:|---:|---:|
| Cả 32 bài | 0,7660 | 0,7760 | 1,2188 | 1,1562 | 6 → 5 |
| 15 bài danh sách liên kết | 0,6577 | 0,6729 | 1,8000 | 1,7333 | 5 → 4 |
| 17 bài Armstrong | 0,8357 | 0,8438 | 0,7059 | 0,6471 | 1 → 1 |

Số bài khớp đúng sáu chiều của V5 lần lượt là 31, 24, 26, 26, 26, 29 theo thứ tự trong `label_space.json`. Chỉ chiều độ phức tạp tăng một bài. Ba trong năm lỗi lớn còn lại nằm ở nhóm P1 bị chặn. Bản ghi cũ của V4 trên mẫu là 0,7678 [theo báo cáo trước](THU_NGHIEM_13.md). Bảng dùng cùng bộ kết quả chạy mới của cả hai phiên bản.

## Điều gì đã thay đổi

- Giữ nguyên điều kiện P1. Trong 38 bài public bị chặn, 29 bài có thân hàm để thử lại với các biến thể CSV và tham số khởi tạo. Không có bài nào xác nhận đủ 20 tên đúng thứ tự. Trong 8 bài mẫu bị chặn, một bài đọc đủ tên nhưng lỗi khi truy cập trường con. Bài ấy vẫn bị chặn.
- Khi P1 đạt và P4 bị dừng bất thường ở ca xóa đầu, cộng một điểm logic nếu vẫn giữ đúng cấu trúc khi không cần xóa và vượt ít nhất hai trong ba ca xóa giữa, cuối hoặc liên tiếp. Đổi một bài mẫu và không đổi bài public.
- Thử cách hiểu điều cấm dùng `pow` áp dụng cho hàm thư viện. Nhận diện hàm tự viết với hai đối số nguyên, loại trường hợp có dấu hiệu dùng thư viện. Đổi một bài mẫu và một bài public. Diễn giải này cần giảng viên xác nhận.
- Với bài loại trùng chưa có điểm logic, chạy thêm 12 ca trong Bubblewrap. Cấp hai điểm logic nếu ít nhất bốn trong mười ca nhiều phần tử xác nhận có xử lý loại trùng, dù sai thứ tự, số lượng hoặc lệch một phần tử ở đầu hay cuối. Hai ca còn lại kiểm tra mảng một phần tử và toàn phần tử giống nhau. Chỉ in số lượng không đủ điều kiện. Đổi bốn bài public.
- Kiểm tra tương thích bằng bản sao tạm trong sandbox cho ba kiểu lỗi GCC gồm `void main`, thiếu khai báo `strlen` hoặc `pow`. Một bài public cho kết quả đúng giá trị nhưng khác cách trình bày trên 40 ca sau khi thêm tiêu đề toán học. Cộng hai điểm logic, giữ nguyên điểm biên dịch và I/O của bản gốc. Đây là giả thuyết về điểm thành phần. Bộ mẫu chưa kiểm chứng được hai luật cuối.

## Kiểm chứng và giới hạn

Lệnh sau dùng môi trường Linux có Bubblewrap và bộ kết quả `rl/tests`, `refined/probes`, `task13/probes`, `v10/functions` cùng các đối chứng V4 trong `results/runs/`. Xem [hướng dẫn tái lập](REPRODUCE.md).

```bash
.venv/bin/python -m src.experiments.task1_v5
.venv/bin/python -m unittest -q tests.test_task1_v5 tests.test_trials13
```

Đã đối chiếu 360/360 điểm với cache Qwen. Cả 328 dòng public đều qua kiểm tra định dạng. Các tệp [báo cáo](../results/runs/experiments/task1_v5/report.json), [chi tiết](../results/runs/experiments/task1_v5/public/audit.json) và [dự đoán](../results/runs/experiments/task1_v5/public/predictions.json) được sinh cục bộ. Không có thao tác gửi bài.

V4 chạy lại có SHA-256 bắt đầu bằng `d3d7ee28fcf1`, trùng từng byte với kết quả chạy lại độc lập. V4 lịch sử bắt đầu bằng `0599058723da`. Chưa xác định nguyên nhân khác biệt. V5 bắt đầu bằng `afe46585389d` và đổi sáu tổng điểm so với V4 chạy lại. Nếu chính V4 chạy lại đạt 0,8991 với QWK chuẩn trên đúng 328 bài, [cận trên](../src/tasks/task1_v4.py) của V5 sẽ là 0,92677, dưới mốc 0,9286 ở ảnh. Giả định điểm xuất phát này chưa được xác minh.

Để so với bài đã nộp, cần đúng tệp `results/NOP_BAI/01_TOT_NHAT/Task1_V4_0.8991/predictions.json`. Khi tệp có SHA-256 khớp xuất hiện, lệnh trên tự sinh `public/from_scored_v4.json` trong thư mục thí nghiệm. Chỉ các thay đổi mà cả sáu điểm V4 gốc trùng với V4 chạy lại mới được chuyển sang tệp này.
