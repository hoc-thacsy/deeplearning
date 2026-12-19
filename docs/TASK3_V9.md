# Task 3 V9b và V9 · Gợi ý dựa trên ca thử

## V9b được đóng gói ngày 19/12/2026

[V9b](../results/NOP_BAI/03_DA_NOP/2026-12-19/Task3_V9b_0.4634/predictions.json) đã đạt **0,4634**, hạng 4, giảm 0,0168 so với V6. [Phân tích và thử V10](TASK3_V10.md). [Bộ lọc](../src/experiments/task3_v9b.py) giữ các thay đổi có thêm chi tiết kiểm chứng được và trả 13 câu chỉ thay cách diễn đạt về V8. So với V8, bản này sửa 2 câu Level 2 và 21 câu Level 3. Giữ toàn bộ 115 câu Level 1 và 328 bộ nhãn. So với V6 dựng lại bằng GCC 11, tổng cộng có 46 phản hồi khác. Không có V6 gốc để đối chiếu.

15 câu bổ sung chỉ số và kích thước mảng, 3 câu chỉ rõ phép tính tràn số, 3 câu nêu hướng sai của số đếm, 1 câu phát hiện in thiếu phần tử và 1 câu nêu hàm bị cấm. Đã đọc lại cả 23 phản hồi. [Kiểm tra cài lỗi](../results/runs/experiments/task3_v9b/report.json) vẫn đạt 16/16 thuộc tính và không báo sai trên 6 gốc sạch. SHA-256 của V9b là `ea9b5959106e5d3f22f8154b0db2671068ae5fcdae8d5826a01a4a2873a99ec1`.

### Đánh giá mù theo hai thứ tự

Dùng [Qwen2.5 7B cục bộ](../src/experiments/feedback_pairs.py) với seed 42, nhiệt độ 0. Ẩn tên phiên bản, mã bài và điểm. Một lựa chọn chỉ được tính khi mô hình chọn cùng nội dung sau khi đảo vị trí A và B. Cả hai lượt thí nghiệm đều qua 3/3 cặp kiểm tra.

| Cách hỏi và nhóm phản hồi | Số cặp | Chọn bản mới | Chọn V8 | Bất nhất |
|---|---:|---:|---:|---:|
| Có dấu vết chạy, V9 thêm chi tiết | 23 | 15 | 2 | 6 |
| Có dấu vết chạy, V9 chỉ diễn đạt lại | 13 | 1 | 8 | 4 |
| Ẩn dấu vết, ưu tiên sư phạm, V9b | 23 | 1 | 5 | 17 |

Đã chọn quy tắc lọc V9b sau khi xem [lượt đầu](../results/runs/experiments/rank_study/runs/pairs-v1/both-orders/attempt-0001/metrics.json). Không dùng điểm từng bài để chọn câu. [Lượt sau](../results/runs/experiments/rank_study/runs/pairs-v9b/both-orders/attempt-0001/metrics.json) dùng cùng mô hình và 23 cặp đã xem, cho kết quả phụ thuộc thứ tự. Chưa đủ cơ sở kết luận chất lượng sư phạm tốt hơn. Một số câu mới tập trung vào một lỗi đo được và bỏ mô tả lỗi phụ. Cần kiểm tra độ bao phủ khi có thêm phản hồi của giảng viên.

Để tạo lại V9b, chạy lệnh tạo V9 ở cuối trang rồi chạy `.venv/bin/python -m src.experiments.task3_v9b`. Các bảng bên dưới mô tả V9 trước khi lọc.

## Bản ban đầu V9

Ngày 19/12/2026. [Tệp dự đoán](../results/runs/experiments/task3_v9/predictions.json) có 328 bài. **Chưa nộp V9 và chưa có điểm public.** Mốc 0,4802 trong ảnh thuộc lượt nộp V6 trước đây.

## V9 đổi gì

Đối chứng là [bản ổn định](../results/runs/experiments/stability/task3/predictions.json), gồm V6 dựng bằng GCC 11 với 23 chỉnh sửa V8 giống nhau ở cả hai môi trường. V9 giữ trọn 23 chỉnh sửa đó và thay thêm 36 văn bản. Tổng cộng có 59 văn bản khác V6 dựng lại. Không có tệp đã nộp để so sánh trực tiếp với lượt đạt 0,4802.

| Mức phản hồi | Số bài | Số thay đổi |
|---|---:|---:|
| Level 1 | 115 | 0 |
| Level 2 | 163 | 2 |
| Level 3 | 50 | 34 |

- 22 bài loại trùng, 9 bài Armstrong và 5 bài ghép tên được sửa. Giữ nguyên 328 bộ nhãn. Giữ nguyên các chẩn đoán lỗi biên dịch.
- 23 bài được bổ sung chi tiết kiểm chứng được. Bốn lần truy cập dùng chỉ số âm, 11 lần vượt cận trên, ba phép nhân gây tràn số, ba số đếm lớn hơn số giá trị phân biệt, một dãy in thiếu phần tử và một lời gọi hàm lũy thừa bị đề cấm.
- Trong nhóm lỗi chỉ số, năm bài có bằng chứng riêng về đầu ra ở ca khác. Bốn bài thiếu số lượng ở đầu, một bài không in gì. Chỉ báo lỗi đầu ra sau khi chạy lại được ca tương ứng.
- 13 bài còn lại giữ loại lỗi đã quan sát, diễn đạt sát ca thử hơn và hướng dẫn một bước kiểm tra. Trên 36 bài đã sửa, số câu mẫu chung của `LABEL_SENTENCE` giảm từ 53 xuống 0. Cả 34 bài Level 3 được chỉnh đều đã có một gợi ý trước khi sửa và vẫn giữ một gợi ý sau khi sửa. Số câu mẫu là phép đếm mô tả.

Ví dụ, khi chương trình dùng chỉ số âm, phản hồi nêu dòng truy cập, chỉ số và kích thước mảng rồi gợi ý tìm lượt mà chỉ số nhận giá trị âm. Với lỗi tràn số, sinh viên được gợi ý theo dõi hai toán hạng ở từng lượt lặp. Hai thay đổi Level 2 chỉ nêu bằng chứng về truy cập mảng, không đưa gợi ý sửa.

## Xác minh

[Bộ sinh](../src/experiments/task3_v9.py) kiểm tra mã băm bản đối chứng, mức yêu cầu và dấu vết của mã nguồn trong hai cache. Bộ sinh bỏ qua 8 bài có kết quả dao động trong [lần kiểm tra trước](KE_HOACH_TOP_1.md). Có 35 thay đổi dựa trên cùng một loại lỗi, cùng đầu vào và cùng vị trí nếu có, do cả GCC 11 và GCC 15 ghi nhận. Chương trình chạy lại các ca này với UBSan trong Bubblewrap. Các chi tiết như chỉ số cụ thể, kích thước và phép toán do lần chạy mới cung cấp. Một thay đổi tĩnh dựa vào lệnh cấm dùng `pow` trong đề, vị trí gọi hàm và việc vượt qua các ca chức năng ở cả hai môi trường.

Đã chạy trọn quy trình hai lần, thu được cùng tệp dự đoán. Đã kiểm tra định dạng, nhãn, mức, số xuất hiện trong phản hồi, dấu hiệu mã nguồn và lời giải. Các kiểm tra tự động đều qua. Sau khi chỉnh, gợi ý Level 3 vẫn cần được đánh giá về tính hữu ích đối với người học.

| Tệp | SHA-256 |
|---|---|
| Đối chứng | `a447b98f01231f5a8812bfe6599a16fe8b80a9c177594fc3ac2478d77c428e2a` |
| V9 | `263278cb3cc0f56ab86686755227c0c92ad15e927e1872a177319a2eb7dc9553` |

## Đối chứng cài lỗi

Sáu chương trình gốc được lấy từ các mẫu C++ tổng hợp, hai gốc cho mỗi dạng bài. Mỗi biến thể được biên dịch và chạy với ca đầu tiên cố định. Hai bộ sinh dùng chung nhãn của lỗi cài và cùng ca thử. Với Level 3, V8 dùng nguyên bộ sinh V6. Đo xem phản hồi có nêu đúng thuộc tính đã cài theo từ khóa xác định trước.

| Thuộc tính cần nêu | Số biến thể | V6/V8 nêu đúng | V9 nêu đúng |
|---|---:|---:|---:|
| Chỉ số âm hoặc chỉ số cụ thể vượt sức chứa | 4 | 0 | 4 |
| Số đếm lớn hơn hoặc nhỏ hơn thực tế | 4 | 0 | 4 |
| Phép nhân gây tràn số | 2 | 0 | 2 |
| Gọi hàm bị cấm | 2 | 0 | 2 |
| Thiếu đầu ra hoặc tiền tố không hợp lệ | 4 | 4 | 4 |
| Tổng | 16 | 4 | 16 |

Sáu gốc sạch có nhãn rỗng và qua ca kiểm tra. Cả sáu đều giữ nguyên phản hồi. Các ca cài lỗi dùng để kiểm tra khả năng nêu chi tiết, có chủ đích chọn những tính chất V9 xử lý. Kết quả 4/16 lên 16/16 không đo độ chính xác tổng thể, độ chính xác nhãn hoặc mức tăng điểm trên bảng xếp hạng.

## Chạy lại

Cần hai thư mục cache đã tạo theo [hướng dẫn](KE_HOACH_TOP_1.md), Bubblewrap và GCC trên Linux. Chạy tại thư mục gốc dự án.

```bash
.venv/bin/python -m unittest discover -s tests -p test_task3_v9.py
.venv/bin/python -m src.experiments.task3_v9
```

Xem [báo cáo](../results/runs/experiments/task3_v9/report.json) và [dấu vết của 36 chỉnh sửa](../results/runs/experiments/task3_v9/traces.json). Chỉ số ca thử bắt đầu từ 0 theo thứ tự `cases` rồi `extra_cases`. Tệp dấu vết không lưu mã sinh viên hoặc đầu ra thô.
