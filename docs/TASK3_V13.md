# Task 3 V13 · 19/12/2026

[V12](../results/NOP_BAI/02_THU_NGHIEM/Task3_V12/predictions.json) đạt **0,5099**, hạng 2 theo bảng người dùng cung cấp. Mốc hạng nhất là 0,5198. [V13](../results/NOP_BAI/02_THU_NGHIEM/Task3_V13/predictions.json) chưa nộp.

## Thay đổi

Trên 32 mẫu, giảng viên thường nêu vị trí lỗi biên dịch, điều kiện tiên quyết khi P1 sai và tình huống cụ thể làm hàm trả sai. Những nhận xét này giúp thiết kế luật. Bộ sinh không sử dụng phản hồi đích khi dự đoán.

[Bộ sinh](../src/experiments/task3_v13.py) đọc trực tiếp V12. Có 61/328 bài thay đổi, trong đó 31 bài đổi nhãn, 38 bài đổi văn bản và 8 bài thuộc cả hai nhóm. Giữ nguyên 8 bài từng dao động khi chạy.

| Mức | Bài thay đổi | Có sửa văn bản |
|---|---:|---:|
| Level 1 | 11 | 0 |
| Level 2 | 38 | 35 |
| Level 3 | 12 | 3 |

- 28 bài lọc nhãn phụ khi hai cấu hình GCC đồng thuận. Giữ triệu chứng có bằng chứng trực tiếp như truy cập vượt giới hạn, thiếu đầu ra và hàm không trả giá trị.
- 16 bài bổ sung vị trí dòng và cột của lỗi biên dịch. Loại gợi ý thay tên từ GCC. Ba văn bản Level 3 sửa vẫn có gợi ý.
- 6 bài làm rõ hàm đọc tệp còn thiếu hoặc kết thúc mà không trả giá trị. Giữ điều kiện tiên quyết P1.
- 11 bài bổ sung chẩn đoán khi hai bộ kiểm tra hàm độc lập khớp từng ca. Ví dụ, hàm tạo danh sách chạy đúng ở ca một bản ghi nhưng sai ở cả bốn ca nhiều bản ghi.

Bỏ 32 lượt gán nhãn gồm 14 vòng lặp, 6 thuật toán, 5 gán cứng, 3 mảng hoặc chuỗi, 3 hàm và 1 style. Không bỏ nhãn cuối cùng. Đã kiểm tra định dạng, mức, độ bao phủ nhãn và mã sửa. Kiểm tra tự động có thể bỏ sót lỗi ngữ nghĩa.

## Kết quả đo

| Phép đo | V12 | V13 |
|---|---:|---:|
| F1 nhãn trung bình từng bài trên 32 mẫu | 0,70104 | **0,75417** |
| F1 trên đề Armstrong | 0,61176 | 0,64314 |
| F1 trên đề danh sách | 0,80222 | 0,88000 |
| Bộ nhãn trùng hoàn toàn trên 32 mẫu | 10 | 15 |
| Nhãn thừa / thiếu trên 32 mẫu | 25 / 3 | 19 / 3 |
| F1 trên 439 bài tổng hợp | 0,77399 | **0,78846** |
| Bộ nhãn trùng hoàn toàn trên 439 bài | 188 | 200 |
| Nhãn thừa / thiếu trên 439 bài | 227 / 147 | 183 / 151 |

F1 tính 1 khi cả hai tập rỗng. Mẫu thật dùng dự đoán V12 đã giữ riêng từng dạng đề và áp dụng đủ điều kiện xuất V13. Có 6 bài tăng và 26 bài bằng điểm nhãn. Tập tổng hợp giữ riêng lần lượt từng gốc trong 15 gốc, đo bộ chọn nhãn trước điều kiện xuất văn bản. Có 7 gốc tăng, 8 gốc giữ nguyên. Xét từng bài, 38 tăng, **4 giảm**, 397 bằng điểm. Bỏ sót thêm hai lỗi vòng lặp, một lỗi hàm và một lỗi nhập/xuất.

Đã xem mẫu và kết quả tổng hợp để phát triển luật nên kết quả có thể lạc quan. F1 nhãn chưa đo chất lượng nhận xét và chưa thể quy đổi sang điểm public.

## So sánh nhận xét trên máy

[Đánh giá mù](../src/experiments/review_round14.py) dùng Qwen2.5 7B cục bộ, seed 42, nhiệt độ 0, cả hai thứ tự A/B và B/A. Với 38 cặp văn bản thay đổi, tiêu chí chẩn đoán chọn V13 ở 12 cặp và V12 ở 1 cặp. Có 25 cặp đổi kết luận khi đảo thứ tự. Tiêu chí sư phạm chọn V13 ở 11 cặp và V12 ở 1 cặp, 26 cặp không nhất quán. Cả hai lượt đều qua 3 đối chứng. Đợt đánh giá sư phạm đầu bị gián đoạn do CUDA hết thời gian. Kết quả trên lấy từ lần chạy lại trọn vẹn.

Không tính 23 bài chỉ đổi nhãn. Độ nhạy theo thứ tự cao, hai tiêu chí dùng cùng mô hình và cùng quan sát. Chưa có bằng chứng độc lập về mức tăng điểm văn bản. Bản xuất được giữ nguyên trước và sau đánh giá. Lệnh tùy chọn là `python -m src.experiments.review_round14 --port 11583` khi có Ollama cục bộ với đúng mô hình.

## Tái lập

Dùng các cache GCC 11, GCC 15, bộ thử hàm bổ sung và dữ liệu [V12](CAI_TIEN_V8_V12.md).

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.experiments.task3_v13
.venv/bin/python -m unittest discover -s tests -p test_task3_v13.py
```

Đã chạy hai lần cùng mã băm V13 và qua 11 kiểm thử. Xem [báo cáo](../results/runs/experiments/task3_v13/report.json) và [danh sách thay đổi](../results/runs/experiments/task3_v13/public_changes.json). SHA-256 V13 là `bf531176d2f1df462735a29f0881b83ced002a4758ea1c5ad20d5b6c11569291`.
