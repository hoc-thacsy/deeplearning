# Kiểm tra câu tiên quyết và Macro-F1 ngày 19/12/2026

Phạm vi gồm [Task 1 V11](../results/NOP_BAI/03_DA_NOP/2026-12-19_1201/Task1_V11_0.9146/predictions.json) và [Task 2 V11](../results/NOP_BAI/03_DA_NOP/2026-12-19_1201/Task2_V11_0.3665/predictions.json). Cả hai khớp SHA-256 với bộ lưu lúc 15:09, mỗi tệp có 328 mã bài duy nhất. Kết quả dưới đây dùng để kiểm tra hai yêu cầu trong [đề bài](../data/debai.md). Giảng viên chưa công bố đáp án từng bài public hay chương trình chấm P1.

## Task 1 · Khi nào được tính P2–P4?

Ba đề nhiều câu đều ghi P1 là điều kiện tiên quyết của P2, P3, P4. Điểm tối đa theo thứ tự là 1, 4, 2, 3. Khi P1 sai, không tính chín điểm phụ thuộc. Áp trần 1 chỉ kiểm tra được điều kiện cần vì tệp nộp chỉ chứa sáu chiều rubric và tổng điểm.

| Dạng đề | Tổng | Không biên dịch, 0 điểm | P1 bị chặn, chỉ có 1 điểm biên dịch | Qua P1 theo V11 | Trong đó trên 1 điểm |
|---|---:|---:|---:|---:|---:|
| Danh sách liên kết | 31 | 16 | 14 | 1 | 1 |
| Cây tìm kiếm | 43 | 23 | 10 | 10 | 9 |
| Trận đánh | 50 | 24 | 16 | 10 | 10 |
| Tổng | 124 | 63 | 40 | 21 | 20 |

Trong 40 bài bị chặn, 38 bài bị chặn ở cả hai môi trường và 2 bài chỉ ở GCC 11. Không bài nào nhận điểm ngoài chiều biên dịch. Việc gọi riêng P2–P4 với dữ liệu giả lập để chẩn đoán không tự động cộng điểm cho bài bị chặn.

**Điểm yếu nằm ở quyết định P1.** [Hàm xác định trạng thái](../src/grading/evidence.py) lấy kết quả tốt hơn giữa hai cách khởi tạo biến đếm khi có thể. Điều kiện qua P1 chỉ yêu cầu đủ bản ghi và đúng tên theo thứ tự. Tỷ lệ khớp trường chi tiết được lưu nhưng không bắt buộc bằng 1. Nhánh chưa đo được P1 cũng có thể dùng điểm mô hình trong hàm chấm nền. Không thấy nhánh chưa đo được trên 124 bài này.

### Kiểm tra độc lập 20 bài có tổng trên 1

Chạy riêng P1 trong Bubblewrap, dùng C++11 với `-O0` và `-O2`. Dùng tệp CSV 20 dòng dữ liệu do lớp cung cấp và bản đổi CRLF sang LF. Với hàm nhận tham chiếu số lượng, thử cả 0 và 20. Đối chiếu số bản ghi, thứ tự và các trường mà cấu trúc trong đề yêu cầu, gồm cả ngày, thời kỳ, số lượng và từng phần tử danh sách lồng. Bỏ khoảng trắng hai đầu trường. Phép thử không yêu cầu đọc các cột CSV nằm ngoài cấu trúc.

| Kết quả | Số bài | Ý nghĩa |
|---|---:|---|
| Khớp đủ trường ở mọi cấu hình | 7 | Đã vượt các phép thử trên tệp được cấp |
| Không khớp đủ trường ở bất kỳ cấu hình nào với giao diện chuẩn | 8 | 3 bài cây sai ngày tháng, trong đó 1 bài còn sai danh sách. 5 bài trận đánh sai phần danh sách tướng hoặc không trả đủ dữ liệu |
| Sai tên trường so với cấu trúc đề | 2 | Chỉ thay tên trường trong chương trình kiểm tra theo gợi ý trình biên dịch. Khi đó 1 bài vẫn sai ngày và 1 bài khớp |
| Phụ thuộc số lượng ban đầu | 3 | Chỉ khớp khi được truyền sẵn 20. Đề không chỉ rõ giá trị khởi tạo |

Tám bài ở nhóm thứ hai nhận lần lượt 3, 4, 9 điểm ở đề cây và 7, 4, 2, 6, 2 điểm ở đề trận đánh. Nếu P1 phải khớp đủ trường thì các tổng này đều vượt trần 1. Ví dụ một bài cây có tên và thứ tự đúng nhưng lưu ngày vào trường năm. Một bài trận đánh trả danh sách quốc gia ở vị trí cần danh sách tướng. Đây là bất đồng với phép kiểm tra nội bộ. Chưa có căn cứ kết luận hệ thống chính thức đã đánh dấu từng bài ra sao.

Để kiểm tra chính sách trong lần phát triển tiếp theo, tách ba trạng thái P1 đạt, sai và chưa xác minh. Chỉ mở điểm phụ thuộc khi bằng chứng đạt đủ điều kiện. Tách lỗi giao diện khỏi lỗi dữ liệu. Cần đối chiếu quy ước khởi tạo biến đếm và tiêu chí so khớp từng trường của giảng viên. Không sửa tay dự đoán public. Không dùng các nhóm trên để gán nhãn cho tập test.

## Task 2 · Phân bố nhãn và cách tính Macro-F1

[Đề bài](../data/debai.md) cho phép tập nhãn rỗng và dùng Macro-F1 làm chỉ số chính. Không quy định tần suất tối thiểu cho mỗi nhãn. Mỗi lớp đóng góp 1/10 vào cách tính tại máy. Khi cả tham chiếu và dự đoán không có lớp đó, phép đo nội bộ dùng F1 bằng 0. Đã đối chiếu Macro-F1 và Micro-F1 bằng scikit-learn với đủ 10 cột.

| Nhãn | Số bài dự đoán public | Số bài có nhãn thật trên 32 mẫu | F1 trên mẫu |
|---|---:|---:|---:|
| Biên dịch | 79 | 6 | 1,0000 |
| Nhập/xuất | 20 | 2 | 0,8000 |
| Logic | 115 | 12 | 0,8462 |
| Vòng lặp | 19 | 6 | 0,7273 |
| Mảng/chuỗi | 36 | 1 | 1,0000 |
| Hàm | 42 | 5 | 0,7273 |
| Ca biên | 13 | 0 | Không đủ mẫu |
| Thuật toán | 29 | 4 | 1,0000 |
| Hard-code | 11 | 3 | 1,0000 |
| Style | 6 | 2 | 0,6667 |

V11 có 370 lượt nhãn trên 328 bài, trong đó 87 bài rỗng, 135 bài có 1 nhãn, 83 bài có 2 và 23 bài có 3. Macro-F1 public là 0,3665 và Micro-F1 là 0,4914 theo ảnh ngày 19/12. Chưa thể biết F1 của từng nhãn public từ hai điểm tổng.

Trên 32 mẫu đã dùng phát triển, Macro-F1 là 0,77674 và Micro-F1 là 0,85057. Nếu giữ nguyên dự đoán rồi bỏ mọi nhãn ngoài logic và biên dịch, Macro-F1 chỉ còn 0,18462. Phép so sánh này cho thấy các nhãn khác có đóng góp thực trên mẫu. Không suy rộng điểm mẫu sang public. Cả 32 mẫu và 439 chương trình tổng hợp đều không có nhãn dương ca biên, nên chưa đo được khả năng phát hiện lớp này.

### Kiểm tra thêm dữ liệu tổng hợp

Trong 6 chương trình gốc nhiều câu dùng sinh dữ liệu, 5 chương trình khớp đầy đủ. [Mẫu listB](../src/probes/synthetic_data_generator.py) gán năm và thời kỳ, bỏ trống ngày và tháng. Bài này từng qua phép kiểm tra cũ. Khi loại cả 40 bản ghi thuộc nhóm listB khỏi phép đo, Macro-F1 Task 2 trên dữ liệu tổng hợp thay đổi từ 0,65159 còn 0,64988, Micro-F1 từ 0,74600 còn 0,74211. Đây là phép đo độ nhạy, không thay dữ liệu lịch sử hoặc huấn luyện lại mô hình.

## Tái lập

[Chương trình kiểm tra](../src/experiments/audit_v11_policy.py) · [Thống kê](../results/runs/experiments/audit_v11_policy/report.json) · [Các kết quả chạy P1](../results/runs/experiments/audit_v11_policy/diagnostics.json)

Sau khi chuẩn bị [dữ liệu và môi trường](REPRODUCE.md), chạy từ thư mục gốc trên Linux. Chương trình kiểm tra mã băm đầu vào, dùng bằng chứng GCC 11 và GCC 15 đã lưu, chạy lại P1 với trình biên dịch trên máy và tái lập chỉ số Task 2 bằng dữ liệu nền GCC 11. Không xuất bài nộp mới.

```bash
python -m src.portable_results restore
python -m src.experiments.audit_v11_policy
python -m unittest -q tests.test_v11_policy
```
