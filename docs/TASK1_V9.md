# Task 1 V9 · kiểm tra ca biên và điểm thành phần

[V9 thử nghiệm](../results/NOP_BAI/02_THU_NGHIEM/Task1_V9/predictions.json) có 328 dòng, SHA-256 bắt đầu bằng `339830ae3a90`. Mốc [V8 đã nộp](../results/NOP_BAI/02_THU_NGHIEM/Task1_V8/predictions.json) đạt QWK 0,9090 và MAE 0,9055 theo bảng người dùng cung cấp. Giữ lại V8 để đối chiếu. Chưa có điểm public của V9.

## Kết quả kiểm tra

| Trên 32 mẫu | V8 | V9 |
|---|---:|---:|
| QWK | 0,8314 | 0,8333 |
| MAE | 0,8750 | 0,8438 |
| Khớp điểm ca biên | 26 | 27 |
| Lệch từ ba điểm | 4 | 4 |

Chỉ một bài mẫu đổi điểm. Ba sai số lớn ở bài danh sách liên kết nằm trong nhóm bị chặn P1. Sai số lớn còn lại thuộc bài Armstrong nằm trong chú thích. V9 giữ điều kiện P1 và điểm của bài nằm trong chú thích. Tập mẫu đã dùng khi phát triển và không có bài tạo tên đăng nhập hay loại trùng.

Trên public, V9 đổi 22 bài. Có 15 bài tăng một điểm, năm bài giảm một điểm, một bài tăng hai điểm và một bài giảm hai điểm. Số lượt đổi theo chiều là 16 logic, bốn ca biên, bốn độ phức tạp và một I/O. Một bài có thể đổi nhiều chiều. Cả 40 bài bị chặn P1 và tám bài chạy lại thiếu ổn định đều giữ nguyên.

## Chọn bằng chứng

V6 → V8 tăng ròng bảy lượt khớp logic trên 328 bài, tính từ 0,7317 và 0,7530. Mức tăng tổng hợp gợi ý kiểm tra riêng logic và xử lý giới hạn nhưng không xác định được điểm thật từng bài.

[Bộ kiểm tra mới](../src/probes/task1_v9.py) chạy mã trong Bubblewrap với GCC 15 ở `-O0` và `-O2`. Có 82 chương trình, gồm ba bài mẫu và 79 bài public. Trong nhóm public, 74 bài cho kết quả đo được và giống nhau ở cả hai chế độ. Ba trường hợp không biên dịch được bộ gọi hàm và hai trường hợp khác kết quả bị loại. Mỗi luật phải cho cùng quyết định trên bằng chứng trước đó từ GCC 11 và GCC 15.

- Với bài loại trùng và tạo tên, chạy thêm 16 ca thường và tám ca biên tách khỏi các bộ kiểm tra gốc, V8 và bộ xác nhận V8. Nếu đúng 44/44 ca thường qua ba bộ, ít nhất 12/20 ca biên, tối thiểu 4/8 ca biên mới và đạt từ 60% bộ gốc, có thể cộng một điểm logic. Rủi ro lớn nhất là vẫn cộng điểm logic khi chương trình lỗi ở kích thước lớn.
- Kiểm tra riêng tên gần tối ưu và đầu ra có byte NUL. Giảm điểm logic khi các tiền tố liên tục không hợp lệ. Với bài loại trùng, kiểm tra thêm trường hợp không qua ca thường nào, sai cả phần lớn ca biên, hoặc dừng do truy cập ngoài mảng. Các ngưỡng chi tiết nằm trong [hàm rule](../src/experiments/task1_v9.py).
- Có thể cộng điểm ca biên cho bài đúng cả tám ca biên mới và ít nhất 19/20 ca biên gộp. Với bài loại trùng, cộng điểm hiệu năng khi đúng cả hai ca 10.000 phần tử mới, không lỗi thực thi trên hai bộ và thỏa các điều kiện kiểm tra bổ sung. Điều này chỉ đo khả năng hoàn thành ở giới hạn đề.
- Với đề nhiều câu, chỉ xét sau khi P1 qua cả tệp đầy đủ và tệp ngắn, đủ các trường đã kiểm tra. Kiểm tra P2 trên năm cấu trúc và đối chiếu thêm ba cấu trúc 20 bản ghi khi chấm ca biên. Với danh sách đảo ngược đủ các phần tử ở cả bốn ca nhiều phần tử và đúng ca một phần tử, xét riêng hiệu năng. Không cộng vượt tổng trọng số các câu đã thử làm.

## Cận điểm

Nếu hệ thống dùng QWK chuẩn, thang 0–10, cùng 328 bài, trọng số đều và điểm V8 làm tròn bốn chữ số, [cận trên QWK](../src/tasks/task1_v4.py) là **0,941398** khi làm tròn lên. Khi kết hợp thêm MAE của V8, [cận chặt hơn](CAN_QWK.md) sau hai bước là **0,926715**, thấp hơn 0,9286. Không dùng lượt nộp cho V9. Tổng thay đổi tuyệt đối là 24 điểm. Kể cả nếu cả 24 điểm đều đi đúng hướng, MAE vẫn từ 0,83227 trở lên, cao hơn 0,7744 của người dẫn đầu.

## Tái lập

Cần bộ dữ liệu lớp, hai cache GCC, các tệp [V8 và bộ kiểm tra trước](CAI_TIEN_V8_V12.md). Xem [kết quả từng luật](../results/runs/experiments/task1_v9/report.json). Lệnh chỉ xuất tệp cục bộ.

```bash
.venv/bin/python -m src.probes.task1_v9
.venv/bin/python -m src.experiments.task1_v9
.venv/bin/python -m unittest -q tests.test_task1_v9 tests.test_task1_v6 tests.test_task1_v5 tests.test_trials13
```
