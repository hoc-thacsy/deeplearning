# Task 1 V10 · kiểm tra lại P1 và P3

[Tệp V10](../results/NOP_BAI/02_THU_NGHIEM/Task1_V10/predictions.json) có 328 dòng. So với [V9](TASK1_V9.md), hai bài public tăng một điểm, lần lượt ở điểm ca biên và logic. Tổng cộng 23 bài khác V8. V10 chưa có điểm public. [Báo cáo](../results/runs/experiments/task1_v10/report.json) ghi lại mã băm và các phép đo.

Trên 32 mẫu, QWK tăng từ 0,8333 lên 0,8375 và MAE giảm từ 0,8438 xuống 0,8125. Chỉ một bài thay đổi. Cả bốn sai số từ ba điểm trở lên vẫn còn. Số bài khớp chính xác từng chiều giữ nguyên. Mẫu chưa bao phủ các đề cây và trận đánh.

[Cận chặt dùng MAE và QWK](CAN_QWK.md) cho kết quả tối đa 0,927936. Xem tiếp [V11](TASK1_V11.md).

## Phương pháp

Chỉ kiểm tra bài đã biên dịch, vượt P1 trong cả hai môi trường cũ và có thân hàm P3. Giữ nguyên các bài có kết quả chạy lại dao động. Chương trình thử kiểm tra cả mảng con theo đúng thứ tự, ngày tháng, năm và niên đại nếu có. Hai tệp CSV chứa 20 và 5 bản ghi được lấy theo hai thứ tự ngẫu nhiên cố định. Bộ gọi thử cho phép dùng gợi ý của GCC để điều chỉnh tên trường gần giống trong mã kiểm tra. Mã sinh viên được giữ nguyên.

Chỉ chạy P3 sau khi xác nhận đủ trường P1 ở cả hai kích thước với cùng cách khởi tạo. Sáu ca P3 cho mỗi đề kiểm tra đồng hạng tuổi, niên đại BC/AD, cùng năm hoặc khoảng năm bao gồm hai đầu. So sánh cả hai cấu hình `-O0` và `-O2` trong Bubblewrap. Trong 13 bài public đủ điều kiện kiểm tra lại, chín bài vượt P1 mới và năm bài vượt cả sáu ca P3.

Chỉ cộng điểm nếu cả bốn câu đều có thân hàm, điểm logic cũ tối đa hai, tổng cũ dưới chín và cả hai cấu hình đồng ý. Cộng một điểm ca biên nếu trước đó bằng không, còn lại cộng một điểm logic. Đây là giả thuyết về cách phân bổ điểm thành phần. Sáu ca thử chưa chứng minh toàn bộ lời giải đúng.

```bash
.venv/bin/python -m src.probes.task1_v10
.venv/bin/python -m src.experiments.task1_v10
.venv/bin/python -m unittest -q tests.test_task1_v10
```
