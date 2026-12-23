# Đối chiếu sáu đề xuất của Claude ngày 23/12/2026

**Cập nhật sau khi nộp** · Hai bản kết hợp đạt [0,3727 và 0,5297](HYBRID_23_12.md). V15/V13/V18b là bộ nền cho thí nghiệm. Claude dùng chính ba bản này rồi điều chỉnh bằng luật, không gọi mô hình mới. C1 và C2 lần lượt là `luot1` và `luot2` của từng task. Mỗi lượt xuất phát từ cùng bản nền. Đã đối chiếu mã băm, cấu trúc và tái tạo từng đầu ra từ luật trong `claude/build.py`. Cả sáu tệp gồm đúng 328 mã. Chưa có điểm public của sáu tệp Claude riêng.

## Kết quả trên 32 bài phát triển

| Chỉ số | Bản nền | C1 | C2 | Số bài đổi mỗi lượt |
|---|---:|---:|---:|---:|
| Task 1 · QWK | 0,8375 | 0,9518 | 0,9714 | 3 |
| Task 1 · MAE | 0,8125 | 0,4375 | 0,3125 | 3 |
| Task 2 · Macro-F1, GCC 11 | 0,77674 | 0,77674 | 0,77674 | 0 |
| Task 2 · Macro-F1, GCC 15 | 0,71340 | 0,71340 | 0,71340 | 0 |
| Task 3 · F1 nhãn theo bài | 0,81458 | 0,87708 | 0,87708 | 2 |

Mẫu này đã tham gia thiết kế luật. F1 Task 3 chỉ đo tập nhãn tự chẩn đoán, dùng nhãn tham chiếu Task 2 để đánh giá sau suy luận và tính hai tập rỗng là 1. Mốc mẫu lấy nhãn V16a vì V18b chỉ sửa văn bản mức 2. Phép đo không đánh giá phản hồi tiếng Việt hay dự báo điểm tổng của máy chủ.

## Kiểm chứng trên các bài public có thay đổi

### Task 1 · Giữ V15

Mỗi bản Claude đổi 17 bài. Hai bài chỉ có chú thích được tính là biên dịch được dù cả hai bộ kiểm tra mã gốc đều báo không biên dịch. Với 15 bài nhiều câu, điều kiện của Claude là tổng điểm cũ bằng 1 và kết quả kiểm tra P1 có kiểu danh sách. Điều kiện này không chứng minh hàm đọc đúng dữ liệu hay các câu phụ thuộc đã hoàn thành.

Trên ba bài mẫu được chọn, điểm thật là 6, 7 và 9. C1 tăng đồng loạt từ 1 lên 5, C2 tăng lên 7. Trên public, phép thử P1 dùng tệp gốc, đổi tên, đổi xuống dòng, đảo thứ tự, lấy tập con và bỏ xuống dòng cuối. Hai mức tối ưu được kiểm tra cùng các cách khởi tạo số dòng phù hợp. Có 14/15 bài không khớp đủ trường ở bất kỳ lượt nào, trong đó 8 bài gặp lỗi thực thi ít nhất một lượt. Một bài cây đọc đúng cả 12 lượt nhưng thiếu P2–P4. P1 của đề đó tối đa 1 điểm. Không có cơ sở cộng cố định 4 hoặc 6 điểm. Muốn gỡ chặn, cần xác nhận P1 và đo lại riêng các câu sau theo trọng số.

### Task 2 · Thử lọc nhãn có đối chứng

C1 bỏ 27 nhãn trên 20 bài có điểm logic dự đoán bằng 4. Có 12 nhãn logic, 8 mảng/chuỗi, 3 thuật toán, 2 hàm và 2 vòng lặp. C2 còn bỏ 7 nhãn hàm ở nhóm P1. Trên mẫu, cả hai luật không kích hoạt. Không thể suy ra bộ lọc đúng từ việc điểm mẫu giữ nguyên.

| Nhóm cần kiểm tra | Qua bộ GCC 11 | Qua bộ GCC 15 | Qua ca biên mới ở cả hai mức tối ưu | Qua cả ba và kiểm tra chi tiết |
|---|---:|---:|---:|---:|
| 20 bài Task 2 C1 | 6 | 5 | 6 | 2 |
| 28 bài Task 3 C1 được khen | 5 | 4 | 4 | 1 |
| 33 bài Task 3 C2 được khen | 5 | 4 | 4 | 1 |

Trượt một ca là bằng chứng chương trình có vấn đề ở ca đó, chưa đủ để kết luận nhãn cụ thể nào đúng. Bản kết hợp chỉ thử bỏ nhãn thuật toán khi bài loại trùng đạt 10 điểm dự đoán, chỉ có nhãn này và qua toàn bộ kiểm tra. Hai bài đạt điều kiện đều qua thêm dãy tăng, dãy giảm và dãy toàn số không với 10.000 phần tử ở cả hai mức tối ưu. Vòng lặp lồng nhau vẫn có thể bị trừ về hiệu năng.

V13 có 29 dự đoán nhãn thuật toán. Nếu Macro-F1 là trung bình đều mười nhãn, bỏ hai nhãn có thể tăng tối đa 2 / (10 × (2 × 29 − 2)) ≈ 0,00357. Trường hợp tốt nhất là bỏ đúng hai nhãn thừa và 27 nhãn còn lại khớp toàn bộ nhãn thật. Kể cả sai số làm tròn, cận điểm dưới 0,37543, chưa tới 0,3812 của hạng ba ngày 23/12. Điểm có thể giảm.

### Task 3 · Giữ nhãn, thay lời gợi ý có căn cứ

C1 thay 28 lời mức 1 bằng cùng một câu khen, xóa 42 nhãn. C2 khen 33 bài, xóa 50 nhãn và thêm nhãn thuật toán ở sáu bài mức 2–3. Cả hai xóa đúng hai nhãn logic thừa trên mẫu. Trên public, ba bài được khen không qua ca nào trong bộ thử thường của GCC 15. Sáu bài được thêm nhãn thuật toán đều qua bộ thử bổ sung 10.000 phần tử. Một bài trong nhóm này lại được đề xuất bỏ nhãn thuật toán ở Task 2 C1.

Bản kết hợp dùng nhóm mức 1 của C1 để tìm các bài có cả ca đúng lẫn ca chưa đạt ở hai mức tối ưu. Không đổi lời khi hết thời gian hoặc bằng chứng về lỗi thực thi bất nhất. Giữ nguyên 328 tập nhãn của V18b, đổi 19 phản hồi thành câu hỏi ngắn về tên ghép, số Armstrong, kết quả loại trùng hoặc khả năng chạy đến cuối. Cả 328 phản hồi qua kiểm tra tự động về mức và lộ lời giải. Chưa có đánh giá sư phạm độc lập. Cần đánh giá mù các cặp lời trên dữ liệu phát triển, không gán nhãn cho test.

## Tệp cục bộ và cách tái lập

| Bản kết hợp đã chấm | Thay đổi | Đầu SHA-256 |
|---|---|---|
| [Task 2 kết hợp](../results/NOP_BAI/01_TOT_NHAT/Task2_Hybrid_0.3727/predictions.json) | Bỏ 2 nhãn so với V13 | `569788b682c0` |
| [Task 3 kết hợp](../results/NOP_BAI/01_TOT_NHAT/Task3_Hybrid_0.5297/predictions.json) | Đổi 19 lời so với V18b | `f2a14cd2fd4f` |

Cần [môi trường WSL/Linux](REPRODUCE.md), dữ liệu lớp và thư mục `claude/` trên máy có đủ sáu JSON cùng mã nguồn đã đối chiếu. Chạy từ gốc dự án.

```bash
python -m src.portable_results restore
python -m src.experiments.compare_claude
```

[Mã so sánh](../src/experiments/compare_claude.py) chạy mã C++ trong Bubblewrap với GCC 11.4 ở -O0 và -O2. GCC 15 là bộ bằng chứng lưu trước. Tùy chọn `--reuse-checks` dùng lại phép thử hiện có trên cùng dữ liệu. [Báo cáo JSON](../results/runs/experiments/compare_claude/report.json) và hai tệp thử nằm ngoài Git. Không ghi đè bản đã chấm hoặc tệp của Claude. Chạy lại toàn bộ đã tái tạo cùng hai tệp dự đoán. Không tự động nộp bài.
