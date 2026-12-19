# Task 1 V15 · Quyết định cho lượt cuối ngày 19/12/2026

**V15 chưa nộp.** [Tải V15](../results/NOP_BAI/02_THU_NGHIEM/Task1_V15/predictions.json) nếu chấp nhận rủi ro giảm điểm để thử lên hạng nhất Task 1. [V11](../results/NOP_BAI/01_TOT_NHAT/Task1_V11_0.9146/predictions.json) vẫn là bản đã xác nhận đạt 0,9146. [Bảng điểm](../results/BANG_XEP_HANG_3_TASK.md) xếp nhóm hạng 1/8 tổng, hạng 2 ở Task 1. [Đề bài](../data/debai.md) tính bài mới nhất, kể cả khi lỗi. Khi chỉ còn một lượt, không thể dự phòng nộp lại ngay.

**Khả năng lên đầu còn thấp.** Để hiện 0,9287, cần tăng 0,0141 so với điểm hiển thị. V15 chỉ có thể đạt mục tiêu nếu 20 bài thay đổi đang sai rất nhiều theo đúng hướng sửa. Chưa có dữ liệu nhãn chứng minh điều này. Nếu muốn bảo toàn 0,9146, nên giữ V11. Nếu chỉ quan tâm thứ hạng và chấp nhận các giả định dưới đây, V15 là phương án để thử. Khi hạng 1 Task 1 đổi chủ và hai task kia đứng yên, trung bình hạng của nhóm sẽ từ 1,67 xuống 1,33.

## Đã thay đổi gì?

V15 bắt đầu từ V11. Hệ thống chỉ dùng mã, đề, kết quả chạy và hai lần chấm tự động bằng Qwen2.5 7B đã lưu ở [vòng 17](TASK1_V14.md). Dữ liệu phản hồi, mức yêu cầu và nhãn bên Task 2/3 không tham gia suy luận. Không sửa điểm bằng tay. Các số liệu bảng xếp hạng dùng để đánh giá rủi ro và chọn phương án sau khi chạy các luật.

| Nhóm | Kiểm tra | Thay đổi so với V11 |
|---|---|---:|
| Tạo tên đăng nhập | Duyệt mọi cặp tiền tố hợp lệ để tìm chuỗi nhỏ nhất. Tách trường hợp mất chữ đầu, nối toàn bộ, ký tự NUL và lời nhắc thừa. | 10/73 |
| Loại trùng | Tách đúng số lượng, thứ tự xuất hiện, thừa một phần tử và thiếu phần tử đầu. Thử số âm, 0, giới hạn và mảng 10.000 phần tử. | 10/73 |
| Armstrong | Giữ nguyên | 0/58 |
| Ba đề nhiều câu | Giữ nguyên tiêu chí P1 của V11 | 0/124 |

Có 15 bài tăng 1 và 5 bài giảm 1. Mỗi bài đổi một chiều, gồm 12 logic, 3 định dạng, 3 độ phức tạp và 2 ca biên. Trong 74 chương trình được chọn, 64 có đủ kết quả giống nhau giữa C++11 `-O0` và `-O2`. Hai bộ lần lượt có 64 ca ghép tên hoặc 78 ca loại trùng mỗi cấu hình, dùng các cặp seed 191234/201234 và 231291/241291. Bộ thứ hai chỉ chạy trên 20 bài sau khi đã chốt dự đoán, dùng cùng cấu trúc ca nên có thể lặp đầu vào.

**17/20 thay đổi lặp lại với cặp seed sau.** Hai bài ghép tên đúng 47/64 thay vì đạt ngưỡng 48. Một bài loại trùng biểu hiện thiếu phần tử đầu 55 lần, dưới ngưỡng 56. Chỉ số này đo độ ổn định của luật. Không thể kết luận 17 bài được chấm đúng hơn. Các tín hiệu yếu nhất là điểm cho kết quả đúng một phần và khả năng hoàn thành mảng lớn dù giá trị sai. Hoàn thành các ca thử cũng chưa chứng minh độ phức tạp tiệm cận.

## Đối chứng câu tiên quyết

| Phương án | QWK trên 32 mẫu | MAE | Số lỗi từ 3 điểm | Số tổng public thay đổi |
|---|---:|---:|---:|---:|
| V11 | 0,8375 | 0,8125 | 4 | 0 |
| V11 với P1 kiểm tra đủ trường, đúng giao diện | 0,7156 | 1,2812 | 6 | 10 |
| V15 | 0,8375 | 0,8125 | 4 | 20 |

Bộ mẫu chỉ có 17 bài Armstrong và 15 bài danh sách liên kết. Hai dạng V15 chỉnh đều vắng mặt. Hai mẫu có điểm thật 8 và 9 bị hạ xuống 1 khi áp dụng cách chặn nghiêm ngặt. [Kiểm tra CSV](KIEM_TRA_V11.md) cho thấy kiểm tra tên, thứ tự và số lượng có thể bỏ sót lỗi ngày và danh sách lồng. V15 giữ trần 1 cho cả 40 bài V11 chặn và 0 cho 63 bài nhiều câu không biên dịch. Trong 20 bài nhiều câu đang trên 1, có 8 bài không khớp đủ trường, 2 bài khác giao diện và 3 bài phụ thuộc số lượng ban đầu. Cần chương trình gọi hàm và quy tắc so khớp của giảng viên để xác nhận trường hợp nào bị coi là sai P1. Không dùng kết quả chạy riêng P2–P4 để mở lại điểm khi P1 bị chặn.

## Cận QWK và điều kiện để vượt 0,9286

Giả định cả ba tệp lưu đúng bản đã nộp, cùng 328 bài trọng số bằng nhau, điểm tham chiếu nguyên từ 0 đến 10, QWK chuẩn trên tổng điểm và làm tròn gần nhất đến bốn chữ số. Ảnh chỉ xác nhận điểm, không xác nhận SHA-256. Các cận dưới đây áp dụng cho lần chấm public thành công với các giả định này. Điểm private và biến động của người khác nằm ngoài phép tính.

| Bản đã chấm | QWK | MAE | Tổng sai số tuyệt đối |
|---|---:|---:|---:|
| V6 | 0,9029 | 0,9512 | 312 |
| V8 | 0,9090 | 0,9055 | 297 |
| V11 | 0,9146 | 0,8567 | 281 |

- [V14](TASK1_V14.md) có cận trên dưới 0,9284. Với V15, **0,89255 < QWK < 0,93065**. Đây là giới hạn toán học. Chưa biết điểm thực tế hay xác suất đạt từng mức. Cận dưới vượt hạng 3 trong ảnh (0,8924) rất ít.
- Đặt p là tổng V11, z là tổng V15, y là tổng tham chiếu. Gọi W = Σ(z−p)(y−p). Dấu dương ứng với sửa đúng hướng. Để QWK đạt 0,92865, cần W ≥ 79 trong khi giới hạn do thang điểm là 89. Tức là chênh lệch trung bình theo hướng sửa phải ít nhất 79/20 = 3,95 điểm. Mức giảm tổng sai số bình phương khi ấy là 2W−20 ≥ 138. Đây là điều kiện cần. Ngay cả khi sửa đúng hướng cả 20 bài nhưng mỗi bài ban đầu lệch đúng một điểm thì chỉ giảm được 20.
- Mỗi tổng thay đổi một điểm nên MAE thấp nhất có thể là 261/328 ≈ 0,7957. Xếp hạng Task 1 dùng QWK.

### Cách kiểm chứng

Với véc-tơ dự đoán x, gọi E(x) = ΣᵢΣⱼ(xᵢ−yⱼ)²/n và F(x,t) = E(x)(QWK(x)−t) = 2Σᵢ(xᵢ−trung bình x)yᵢ − tE(x). Với mỗi lần chấm trước, F(x,q thấp) và −F(x,q cao) không âm khi lấy q thấp/cao là điểm hiển thị trừ/cộng 0,00005. Tổng sai số tuyệt đối nguyên xác định được từ MAE làm tròn.

Để chứng minh cận trên, cộng vào F(z,t) các bội không âm của hai biểu thức trên và bội bất kỳ của đẳng thức sai số tuyệt đối viết về 0. Cận dưới làm tương tự với −F(z,t). Gom theo bộ bốn tổng điểm dự đoán, lấy giá trị lớn nhất từng hạng tử trên 11 mức nguyên rồi cộng theo tần suất. Nếu kết quả âm thì cận được chứng minh. Để kiểm tra điều kiện cần, thêm 1,77114 × (78−W) dưới giả thiết W ≤ 78. Kết quả vẫn âm ở t = 0,92865. [Mã kiểm tra bằng phân số](../src/experiments/task1_v15_bounds.py) lưu các hệ số và kiểm tra cả ba dấu. Không cần nhãn public từng bài.

## Tải và kiểm tra

Mở [predictions.json](../results/NOP_BAI/02_THU_NGHIEM/Task1_V15/predictions.json) trong GitHub riêng và chọn **Download raw file**. Tệp có 328 mã bài và 91.626 byte. SHA-256 là `1a077c1536b8f5f3478c2e7f7cad7465c1741b642d907ff861742074f86f5759`. Từ thư mục dự án sau khi đồng bộ, chỉ cần Python 3.10 trở lên để kiểm tra.

```bash
python -m src.experiments.task1_v15_bounds
python -m src.verify_submissions --current
```

[Tổng hợp thí nghiệm](../results/runs/experiments/task1_v15/report.json) · [Ca kiểm thử](../src/probes/task1_v15.py) · [Luật chấm](../src/experiments/task1_v15.py). Để tái lập từ cache, cần [dữ liệu lớp](../data/README.md) và [môi trường](REPRODUCE.md). Chạy `python -m src.portable_results restore` rồi `python -m src.experiments.task1_v15`. Hai lệnh này không nộp bài.
