# Task 2 V11 · Phân biệt lời nhắc nhập và lỗi điều kiện

**Ngày 19/12/2026.** V11 đã đạt **0,3665 Macro-F1**, hạng 1 và hơn hạng 2 là 0,0035. Tăng 0,0034 so với V9. Micro-F1 đạt 0,4914, tăng 0,0047. Chưa có tệp V9 gốc để đối chiếu từng bài.

## Tệp dự đoán

| Bản | Đường dẫn tính từ `results/runs/experiments/` | Đầu SHA-256 | Lượt nhãn |
|---|---|---|---:|
| Mốc V10 | `stability/task2/predictions.json` | `1607ed4d6a3a` | 372 |
| V11 | `task2_v11/predictions.json` | `672d3fa415c7` | 370 |

Tệp V11 có đủ 328 mã bài, 325 bài giữ nguyên. Hai bài ghép tên và loại trùng được gỡ nhãn nhập/xuất. Một bài danh sách liên kết đổi nhãn thuật toán sang logic và giữ nhãn style. Cả ba thay đổi đều có cùng tập nhãn cũ và mới ở hai bộ cache. Tệp nộp cũ và mốc V10 được giữ nguyên.

## Quy tắc và đối chứng

Đã khảo sát lỗi của bộ mẫu và dữ liệu tổng hợp trước khi chốt hai quy tắc. Mỗi quy tắc được đánh giá riêng và khi kết hợp. Thí nghiệm chỉ đọc trường dữ liệu của Task 2, không dùng phản hồi hoặc gán nhãn theo mã bài.

- **Lời nhắc nhập.** Bài chỉ bị gán lỗi nhập/xuất, mọi ca trước đó đều có phần chữ thừa. Mã phải chứa đúng một lời nhắc dạng `Input …: ` trước thao tác đọc. Chạy lại từng ca trong Bubblewrap, chỉ bỏ chính xác lời nhắc đó ở đầu rồi so sánh toàn bộ kết quả theo từng token. Bộ thử có 46 ca Armstrong, 63 ca ghép tên và 61 lượt loại trùng, trong đó 58 đầu vào loại trùng khác nhau. Đối chứng ở ba gốc tổng hợp xác nhận nếu có thêm chữ trong kết quả thì giữ nhãn.
- **Điều kiện chọn người lớn tuổi nhất.** Bài danh sách phải đúng đầy đủ P1 trên bốn lượt, đúng P2 và P4, chỉ P3 sai kết quả. V11 thử đổi đúng một dấu so sánh hoặc bỏ dấu chấm phẩy sau điều kiện trong bản sao tạm. Thử năm vị trí của người lớn tuổi nhất trên hai phân bố tuổi. Mã gốc phải sai ít nhất 5/10 lần và bản chỉnh phải đúng 10/10. Hai chương trình gốc được cài thêm lỗi dấu chấm phẩy, mỗi gốc có một bản kèm lỗi thứ hai để kiểm tra việc từ chối thay đổi.

Cả 10 đối chứng đều qua. Mỗi nhánh phải tăng Macro-F1 ở bộ kiểm tra liên quan, không giảm Macro-F1 hay Micro-F1 ở ba bộ có nhãn và không làm mất bộ nhãn đúng hoàn toàn. Khi hai bộ cache bất đồng về thay đổi, giữ V10. Mã băm của quy trình, điểm theo lớp, kết quả từng nhánh và lượt bỏ từng gốc nằm trong `task2_v11/report.json`.

## Kết quả đo cục bộ

| Cache | Bộ đánh giá | Số bài đổi | Macro-F1 V10 → V11 | Micro-F1 V10 → V11 |
|---|---|---:|---:|---:|
| GCC 11 | 32 mẫu có nhãn | 1 | 0,76340 → 0,77674 | 0,84091 → 0,85057 |
| GCC 11 | 439 bài tổng hợp | 3 | 0,65067 → 0,65159 | 0,74182 → 0,74600 |
| GCC 11 | 142 bài có tối đa một biến đổi | 2 | 0,65557 → 0,65794 | 0,72355 → 0,73720 |
| GCC 15 | 32 mẫu có nhãn | 1 | 0,70340 → 0,71340 | 0,81818 → 0,82759 |
| GCC 15 | 439 bài tổng hợp | 3 | 0,63467 → 0,63560 | 0,72816 → 0,73232 |
| GCC 15 | 142 bài có tối đa một biến đổi | 2 | 0,63591 → 0,63827 | 0,71186 → 0,72542 |

Ở cache GCC 11, nhánh lời nhắc giảm báo sai nhập/xuất từ 2 xuống 1 trong 32 mẫu. Nhánh điều kiện sửa đúng 3 bài đến từ hai gốc `listA` và `listB`, giảm 3 lượt báo sai lỗi thuật toán và 3 lượt bỏ sót lỗi logic trên 439 bài. Lần lượt bỏ từng gốc trong 15 gốc tổng hợp, Macro-F1 và Micro-F1 đều tăng ở 15/15 lượt trên cả hai cache. Bỏ đồng thời hai gốc bị tác động sẽ không còn cải thiện trên bộ tổng hợp.

**Giới hạn.** Lợi ích trên mẫu thật đến từ một bài Armstrong. Không có nhãn thật về lời nhắc ở hai dạng đề public bị đổi. Đối chứng kiểm tra hành vi chương trình. Giảng viên có thể vẫn tính lời nhắc là lỗi nhập/xuất hoặc xem việc chọn sai người là lỗi thuật toán. Các mẫu đã được xem khi thiết kế quy tắc nên chưa có bằng chứng từ tập độc lập về khả năng tăng điểm public. Ảnh tổng xác nhận điểm V11 tăng. Chưa biết mức đóng góp của từng quy tắc.

## Tái lập

Cần hai bộ cache đã tạo ở `results/runs/experiments/gcc11/` và `results/runs/`, cùng tệp V10 đúng SHA-256. Phiên bản biên dịch các ca bổ sung được ghi riêng ở trường `compiler` của từng bộ cache. Lượt chạy đầu dùng GCC 15.2.0 cho các ca bổ sung ở cả hai bộ cache. Đã chạy lại các ca bổ sung với GCC 11.4.0 cho bộ GCC 11 và GCC 15.2.0 cho bộ GCC 15. Điểm mẫu và mã băm tệp V11 giữ nguyên.

```bash
.venv/bin/python -m unittest -q tests.test_task2_v11
.venv/bin/python -m src.experiments.task2_v11
```

Khi có cây thư mục Ubuntu chứa GCC 11 và thư viện đi kèm, truyền `--gcc11-usr /duong/dan/ubuntu/usr` hoặc đặt biến môi trường `TASK2_GCC11_USR` để chạy lại ca bổ sung của bộ GCC 11 trên đúng trình biên dịch. Thư mục này được gắn chỉ đọc vào Bubblewrap. Các lệnh không gửi bài.
