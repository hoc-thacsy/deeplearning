# Task 1 V7 · Kiểm tra độ phức tạp và ca biên

**Giữ V6 đã đạt 0,9029.** [Bản thử V7](../results/NOP_BAI/02_THU_NGHIEM/Task1_V7/predictions.json) chưa nộp. Đã kiểm tra trên 328 mã bài, không đổi Task 2 hoặc 3. [Bảng điểm](../results/BANG_XEP_HANG_3_TASK.md) · [Báo cáo chạy](../results/runs/experiments/task1_v7/report.json).

## Tiêu chí

V6 có thể cho điểm hiệu năng khi chương trình biên dịch được nhưng không tạo được đầu ra, hoặc điểm ca biên chỉ vì bị hết thời gian. [Thử nghiệm](../src/experiments/task1_v7.py) chỉ xét bài một câu, không có phản hồi dùng được ở cả hai bộ bằng chứng GCC 11 và 15. Loại các bài có kết quả dao động trước đó. Giữ nguyên điểm nếu đã có đầu ra dù sai.

Chạy tiếp trong Bubblewrap với GCC 15.2, lặp hai lần trên cùng bộ thử gồm đầu vào nhỏ, trung bình và lớn. Mỗi bài phải có cùng loại kết quả ở từng ca trong cả hai lần. Chỉ trừ một điểm hiệu năng nếu tất cả các lần chạy thêm đều im lặng hoặc dừng bất thường và ba chiều nhập/xuất, logic, ca biên cùng bằng 0. Chỉ trừ một điểm ca biên khi tất cả ca thường và ca thử thêm đều hết thời gian.

## Kết quả

- 10 bài được kiểm tra, 55 ca mỗi lượt. Cả 10 bài lặp đúng loại kết quả. Có 58 lượt không in gì, 22 lượt dừng bất thường, 26 lượt hết thời gian và 4 lượt có đầu ra. Một bài có đầu ra ở ca bổ sung nên được giữ nguyên.
- V7 giảm 1 điểm ở 9 bài, gồm 7 điểm hiệu năng và 2 điểm ca biên. Không thay đổi 40 bài bị chặn bởi P1. Cả 32 mẫu có nhãn đều giữ nguyên. Không có mẫu để chứng minh quy tắc mới hợp với cách chấm của giảng viên.
- SHA-256 của V7 là `285def9c4f191e1fa1cc6f075e86d78613aa1e8aec942bde3d93d1e0ab635a7d`.

## Vì sao chưa nộp

Giả định QWK chuẩn với các điểm nguyên từ 0 đến 10, trọng số các bài bằng nhau và cùng 328 bài. Dùng [hàm tính cận](../src/tasks/task1_v4.py) với mốc V6 bằng 0,9029, kể cả sai số làm tròn. Với từng dự đoán đổi từ a sang b, hiệu giữa hai sai số bình phương là hàm bậc nhất của điểm thật nên có thể chặn trên bằng giá trị lớn hơn tại 0 và 10. Tương tự, chặn thay đổi mẫu số QWK theo hai đầu mút của trung bình điểm thật. Mẫu số mới luôn ít nhất bằng tổng bình phương độ lệch của dự đoán mới quanh trung bình của chúng.

Cận trên nhận được là 0,9150162 khi làm tròn lên, thấp hơn 0,9286. Cận này chỉ dùng để loại một hướng chưa đủ khả năng vượt hạng nhất. Nó không cho biết V7 sẽ tăng hay giảm điểm. Để tái lập, chạy `.venv/bin/python -m src.experiments.task1_v7` khi đã có cả hai bộ bằng chứng và bản đã nộp V6.
