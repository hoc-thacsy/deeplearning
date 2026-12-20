# Rà soát trước khi nộp · 20/12/2026

> **Lịch sử trước khi có dữ liệu.** Xem [kết quả lúc 10:44](../results/BANG_XEP_HANG_3_TASK.md) và [hướng đi ngày 21/12](KE_HOACH_TOP_1.md). Kịch bản dưới đây đã thực hiện. Task 1 V16 và Task 2 V14 cùng giảm 0,0012. Đã khôi phục V15/V13. Hiện đã có dữ liệu mẫu và public, đã chạy lại trong Docker. Dùng [bản cập nhật Task 1](TASK1_SAU_V16.md) để quyết định lượt tiếp theo.

Phạm vi: phân tích các tệp đã lưu trên máy sau khi clone, không nộp bài. Điểm và hạng dưới đây là mốc đã ghi lúc 07:00, không phải kết quả kiểm tra trực tiếp cổng chấm. Theo thông tin người dùng cung cấp, Task 1 và Task 2 còn 4 lượt, Task 3 còn 3 lượt; chưa xác nhận trực tiếp trên cổng.

## Task 1: P1 và điểm thành phần

- Đối chiếu V15 với V16: 10/328 đầu ra thay đổi, gồm 7 lần ở chiều logic, 2 ở ca biên và 1 ở hiệu năng. V16 giữ nguyên 124 bài nhiều câu, nên không kiểm chứng hay sửa quyết định P1.
- Theo [kiểm tra P1 đã lưu](KIEM_TRA_V11.md), trong 20 bài nhiều câu có tổng trên 1, chỉ 7 bài khớp mọi trường trong các cấu hình thử. Có 8 bài không khớp đủ trường với giao diện chuẩn; 2 bài khác giao diện; 3 bài phụ thuộc giá trị khởi tạo số lượng. Các nhóm là kết quả phép kiểm nội bộ, không phải nhãn của giảng viên.
- Áp dụng P1 nghiêm ngặt cho bộ mẫu từng làm QWK giảm từ 0,8375 xuống 0,7156. Chưa đủ cơ sở thay luật chặn đồng loạt. Cần dữ liệu gốc, bộ gọi hàm của giảng viên nếu có, và sandbox Linux để thử tệp rút gọn, đổi thứ tự, trường lồng cùng quy ước biến đếm. Phải tách đúng/sai/chưa xác minh.
- [Báo cáo vòng 20](THU_NGHIEM_20.md) ghi 9/10 thay đổi V16 lặp lại khi đổi seed; đây là độ ổn định, không phải độ chính xác. QWK mẫu không đổi và V16 chưa có điểm public. Chạy được mảng lớn không tự chứng minh độ phức tạp tiệm cận.

## Task 2: kiểm tra cách viết vòng lặp

Kiểm tra độc lập hàm `variant` trong `src/probes/digit_loop.py` bằng các đoạn mã tự viết, chỉ xét bộ nhận dạng cú pháp, không chạy hay chấm chương trình C++:

| Điều kiện hoặc cấu trúc | Được nhận diện |
|---|---|
| `while (x%10>0)` | Có |
| `while (x % 10 != 0)` | Có |
| `while (x%10)` | Không |
| `for (; x%10 != 0; x/=10)` | Không |
| `while ((x%10) != 0)` | Không |
| `while (0 != x%10)` | Không |
| `while (x%10 > 0 && x > 0)` | Không |
| `while (x > 0)` hoặc câu điều kiện trong chú thích | Không |

Các cách không nhận diện được là giới hạn độ bao phủ, không chứng minh mọi đoạn đó đều gây lỗi hay cần được gắn nhãn. V14 chỉ thêm một nhãn trên public; chỉ số không đổi trên mẫu và dữ liệu tổng hợp đã lưu. Chưa có kiểm thử chạy trên nhiều chương trình gốc độc lập trong phiên này: máy thiếu C++ compiler và Bubblewrap. Không mở rộng luật để nộp khi chưa có đối chứng thực thi và kiểm tra dương tính giả.

## Task 3: tách lời văn và nhãn

So V17 với V16a trên 328 dự đoán: 8 bài chỉ thay lời văn và giữ nguyên nhãn; 5 bài thay cả nhãn và lời văn. Tám bài đầu thuộc nhánh P1 Level 2 theo báo cáo vòng 20. Chạy hai bộ lọc tĩnh có sẵn trên tám lời văn mới không phát hiện cờ; điều này không chứng minh đúng ngữ nghĩa hay chất lượng sư phạm. Nhóm 5 bài còn lại không phải đối chứng chỉ thay nhãn và cần xây dựng đối chứng phù hợp trước khi kết luận nguyên nhân.

## Kịch bản cũ đã thực hiện

1. Task 1: nếu muốn thử cải thiện, nộp [V16](../results/NOP_BAI/02_THU_NGHIEM/Task1_V16/predictions.json); so điểm với kết quả hiện tại trên cổng. Nếu giảm, khôi phục [V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json). Mốc ghi trong kho là 0,9180.
2. Task 2: có thể thử [V14](../results/NOP_BAI/02_THU_NGHIEM/Task2_V14/predictions.json); nếu giảm, khôi phục [V13](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json). Mốc ghi trong kho là 0,3718. Cận giảm trong báo cáo vòng 20 phụ thuộc giả định metric, số nhãn và điểm cũ; không bảo đảm điểm tăng hay giữ hạng.
3. Task 3: giữ [V16a](../results/NOP_BAI/01_TOT_NHAT/Task3_V16a_0.5252/predictions.json); không khuyến nghị thử V17 trước khi có đánh giá tách biệt. Mốc ghi trong kho là 0,5252.

Mỗi task nộp đúng một tệp `predictions.json`, không nộp ZIP. Sau mỗi lượt cần xem kết quả thực tế trước khi quyết định; đề quy định bài nộp mới nhất được tính và bài lỗi vẫn có thể tốn lượt. Nếu mốc trên cổng khác mốc lưu trong kho, dùng lịch sử thực tế để quyết định và giữ đúng tệp của bản cần khôi phục.

## Kiểm tra đã chạy trên máy này

`python -m src.verify_submissions --current`, `python -m src.experiments.round20` và `python -m unittest -q tests.test_round20 tests.test_v11_policy tests.test_task1_v15` đều thành công; 16 kiểm thử qua. Kiểm tra bản lưu và ID không thay thế việc kiểm tra dữ liệu nguồn, chất lượng dự đoán hay trạng thái trên cổng. Dữ liệu mẫu/public, mức phản hồi, trình biên dịch C++ và Bubblewrap chưa có trên máy.
