# Task 3 V10 · Kiểm tra nhãn lỗi phụ

**Chưa nộp.** [Tệp thử V10](../results/NOP_BAI/02_THU_NGHIEM/Task3_V10/predictions.json) · [Tệp V9b đã đạt 0,4634](../results/NOP_BAI/03_DA_NOP/2026-12-19/Task3_V9b_0.4634/predictions.json) · [Báo cáo thay đổi](../results/runs/experiments/task3_v10/report.json).

## Căn cứ và giới hạn

Task 3 V9b giảm 0,0168 so với điểm V6 cũ. Bản V6 gốc đã mất. V9b khác V6 dựng lại bằng GCC 11 ở 46 phản hồi. Hai môi trường dựng V6 còn cho 37 bộ nhãn khác nhau, nên không thể quy mức giảm cho riêng 46 câu. Kiểm tra chi tiết trên lỗi cài sẵn chưa dự báo được điểm chấm.

Đối chiếu bản đã nộp Task 2 V11 và Task 3 V9b, 97/328 bài có bộ nhãn khác nhau. Task 3 có thêm 38 lượt nhãn vòng lặp và 20 lượt thuật toán. Mỗi task tối ưu một tiêu chí khác nhau. Không thể coi dự đoán của Task 2 là đáp án chuẩn.

## Thí nghiệm tách theo đề và theo chương trình gốc

[Chương trình đánh giá](../src/experiments/task3_label_study.py) dùng seed 42. Với mỗi mẫu thật, mô hình học trên đề thật còn lại và toàn bộ dữ liệu tổng hợp. Với mẫu tổng hợp, mô hình học trên 32 bài thật và các biến thể của 14 gốc còn lại. Mỗi bài chỉ được tính một lần. Hai cache GCC 11 và 15 giúp kiểm tra sự thống nhất trước khi sửa nhãn. Chỉ số bên dưới là trung bình F1 bộ nhãn theo từng bài, quy ước hai bộ rỗng được 1. Chỉ số này bỏ qua chất lượng câu và mức độ hướng dẫn.

| Biến thể | 32 bài thật | 439 bài tổng hợp |
|---|---:|---:|
| Cách kết hợp nhãn của V9b | 0,67500 | 0,76875 |
| Gỡ mọi nhãn phụ do mô hình thêm khi đã có nhãn theo luật | 0,76875 | 0,70478 |
| Tăng ngưỡng từ 0,80 lên 0,95 với tất cả các nhãn phụ | 0,69688 | 0,75996 |
| Chỉ gỡ nhãn phụ vòng lặp và thuật toán | 0,69063 | 0,77355 |
| V10 chỉ tăng ngưỡng hai nhãn này lên 0,95 | 0,69063 | 0,77399 |

Đã chọn hai loại lỗi sau khi xem các kết quả đầu. Luật cũng được phát triển trên cùng mẫu nên kết quả có thể lạc quan. V10 giảm hai lượt báo sai trên hai bài thật. Trên các biến thể tổng hợp, số lượt báo sai giảm từ 253 xuống 227, số lượt bỏ sót tăng từ 138 lên 147. Trong 15 gốc có 6 gốc tăng F1, 4 giảm và 5 giữ nguyên. [Tất cả loại lỗi](../results/runs/experiments/task3_v10/evaluation/all/scores.json) · [Hai loại lỗi](../results/runs/experiments/task3_v10/evaluation/focused/scores.json).

## Tệp thử và quyết định

[Bộ sinh](../src/experiments/task3_v10.py) tái lập đúng 328 bộ nhãn V9b trước khi lọc. Chỉ gỡ khi hai môi trường đồng ý về bộ nhãn trước và sau, còn nhãn chính do luật xác nhận, không có dấu hiệu kết quả dao động và Task 2 V11 không xác nhận nhãn định gỡ. Với Level 2 và 3, chỉ gỡ câu mẫu tương ứng khi các chẩn đoán còn lại vẫn qua kiểm tra. Không thay theo mã bài. Các bộ lọc cuối trên văn bản và Task 2 chỉ áp dụng khi xuất public.

- Có 20 đề xuất ban đầu, giữ lại 15 bài. Loại 12 lượt nhãn vòng lặp và 4 lượt thuật toán. Không chuyển bài có lỗi sang sạch.
- Có 7 bài Level 1 chỉ đổi nhãn, 7 bài Level 2 và 1 bài Level 3 đổi cả nhãn và câu. Giữ nguyên 115 văn bản Level 1. Kiểm tra tự động đủ 328 mã, không cảnh báo lộ mã ở Level 1–2.
- Nếu máy chủ tính trung bình đều 328 bài và 313 bài giữ nguyên điểm, mỗi bài đổi cần tăng trung bình 0,5357 để đạt 0,4879 và 0,8528 để đạt 0,5024. Chưa biết công thức máy chủ. Chưa nên tiêu lượt chỉ để kỳ vọng đổi hạng từ bản này.

SHA-256 của V10 là `0266ef407ae8f54e91a8b4319481d567f5a7e60ff79bead4d6d27b3f19ed9963`. Có thể chạy lại với hai cache và bản sao ngày 19/12. Môi trường hiện tại cảnh báo SciPy bỏ qua tùy chọn in tiến trình `iprint`. Hai lượt tạo cho cùng tệp và số liệu.

```bash
.venv/bin/python -m src.verify_submissions --current
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.experiments.task3_label_study
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.experiments.task3_v10
.venv/bin/python -m unittest -q
```
