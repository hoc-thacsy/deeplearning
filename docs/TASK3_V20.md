# Task 3 V20 · Kiểm tra lại chẩn đoán cho bài loại trùng

**V20 chưa có điểm public.** [V18b · 0,5282](../results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json) vẫn là bản tốt nhất. [V19 · 0,5221](../results/NOP_BAI/03_DA_NOP/2026-12-20_Task3_V19/manifest.json) thấp hơn 0,0061. Nếu chỉ còn một lượt và đang ở V19, ưu tiên khôi phục V18b. Nếu có đủ lượt thử và khôi phục, có thể thử [V20](../results/NOP_BAI/02_THU_NGHIEM/Task3_V20/predictions.json) rồi nộp lại V18b nếu điểm dưới 0,5282 trên cùng bảng. Kiểm tra hạn mức thực tế trước khi nộp. Theo [đề bài](../data/debai.md), cổng tính lượt mới nhất.

## Vì sao chuyển sang Level 3

V19 thay sáu lời về P1 ở Level 2. Chênh lệch điểm tổng chưa cho biết lời nào bị trừ hay do tiêu chí nào. V20 bắt đầu lại từ V18b. Mọi nhãn, toàn bộ Level 1 và Level 2, cùng 44/50 phản hồi Level 3 giữ nguyên. Các thay đổi mới tập trung vào việc phân biệt các nguyên nhân có thể dẫn tới cùng một đầu ra sai.

Ví dụ, khi mảng đầu vào là 3, 2, 1, chương trình in ra ba số 3, 2, 1. Có thể chương trình in các giá trị mà thiếu số đếm, cũng có thể số đầu là số đếm đúng và chương trình bỏ mất giá trị đầu. Thay đầu vào bằng 7, 6, 7 thì chương trình in 2, 6. Lần này thấy rõ số đếm đúng, thiếu giá trị 7. V20 hướng người học kiểm tra chỉ số bắt đầu khi in.

| Hiện tượng quan sát | Số bài | Gợi ý cho người học |
|---|---:|---|
| Đếm đúng nhưng bỏ giá trị đầu | 1 | Kiểm tra vị trí bắt đầu duyệt khi in |
| Chỉ in phần tử đầu | 1 | Theo dõi độ dài mảng khi so sánh hai giá trị khác nhau |
| In dính độ dài đầu vào với giá trị đầu tiên, còn giá trị lặp | 1 | Kiểm tra bước loại trùng trước khi in và dấu tách |
| Loại được số trùng đứng cạnh nhau, còn trùng khi đứng cách nhau | 2 | So sánh các lượt duyệt trên 7, 7, 6 và 7, 6, 7 |
| Điều kiện ghi đè phần tử của mảng | 1 | Đối chiếu hai ô trước và sau khi đánh giá điều kiện |

Một trong hai bài chỉ loại được số trùng liền kề còn có lỗi vượt biên với mảng lớn. V20 giữ cảnh báo này. Các lời mới chỉ đưa ví dụ và gợi ý kiểm tra, không cung cấp mã sửa.

## Phạm vi kiểm chứng

- Trong 33 bài loại trùng Level 3, bỏ qua hai bài mang nhãn lỗi biên dịch. [Bộ thử](../src/probes/task3_v20.py) chạy 31 bài còn lại trong Bubblewrap với GCC 15.2.0, C++11 và UBSan. Chỉ nhận chẩn đoán nếu 12 ca đầu và 24 ca bổ sung cùng chỉ ra một kiểu đầu ra duy nhất ở cả hai cấu hình `-O0` và `-O2`. Các bài dừng bất thường hoặc có bằng chứng mâu thuẫn giữ nguyên. Trường hợp ghi đè dữ liệu còn cần khớp mẫu mã nguồn, cảnh báo GCC và bốn ca đổi vị trí số 0.
- 10 chương trình đối chứng tự tạo cho kết quả dự kiến, gồm hai trường hợp phải giữ nguyên nhận xét. Chạy riêng sáu bài được sửa ở `-O1` với ba dãy 7, 7, 6 và 7, 6, 7 và 3, 2, 1 cho cùng hiện tượng. Đây là kiểm tra tính nhất quán của đầu ra.
- 32 mẫu thật có nhãn không có bài loại trùng Level 3. Chạy sàng lọc 85 chương trình loại trùng mô phỏng cũng không gặp đúng năm kiểu được sửa. Chưa có cơ sở quy đổi kết quả kiểm tra kỹ thuật thành điểm Task 3. Để đánh giá tiếp, nên chấm mù sáu cặp V18b và V20 theo độ đúng chẩn đoán và mức hữu ích của gợi ý, đảo thứ tự trình bày.
- [Manifest](../results/NOP_BAI/02_THU_NGHIEM/Task3_V20/manifest.json) lưu thông số, số thay đổi và SHA-256. Đầu mã băm của V20 là `2c976ff7276e`, của V18b là `d59855d5380f`.

Kiểm tra tệp có sẵn trên máy khác bằng `python -m unittest -q tests.test_task3_v20`. Có dữ liệu lớp thì chạy thêm `python -m src.experiments.task3_v20`. Muốn tái lập từ mã nguồn, dùng môi trường Linux có GCC 15, Bubblewrap và các phụ thuộc dự án, rồi chạy `python -m src.experiments.task3_v20 --build`. Các lệnh này không gửi bài.
