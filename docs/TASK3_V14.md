# Task 3 V14 · 19/12/2026

[V13 đã nộp](../results/NOP_BAI/02_THU_NGHIEM/Task3_V13/predictions.json) đạt **0,5114**, đứng thứ hai theo bảng người dùng cung cấp. Cần tăng hơn 0,0084 để vượt 0,5198. [V14](../results/NOP_BAI/02_THU_NGHIEM/Task3_V14/predictions.json) là ứng viên thử nghiệm chưa nộp. Nếu chỉ xét điểm đã được xác nhận thì giữ V13. Các phép đo dưới đây chưa cho phép dự báo V14 vượt hạng nhất.

## Thay đổi trên 328 bài

So sánh trực tiếp với mã băm V13. Có 55 bài thay đổi, 47 thay đổi văn bản và 12 thay đổi bộ nhãn, trong đó có 4 bài đổi cả hai. Đã giữ nguyên tám bài từng dao động khi chạy lại. Không dùng văn bản phản hồi đích để sinh dự đoán.

| Mức | Tổng bài | Đổi văn bản | Chỉ đổi nhãn |
|---|---:|---:|---:|
| Level 1 | 115 | 0 | 1 |
| Level 2 | 163 | 46 | 7 |
| Level 3 | 50 | 1 | 0 |

- **29 lỗi biên dịch.** So khớp loại lỗi, dòng và cột giữa dữ liệu đã lưu và lần chạy GCC xuất JSON trong Bubblewrap. Nêu rõ kiểu trả về ở 9 bài, tên kiểu ở 7 bài, hai kiểu dữ liệu không tương thích ở 5 bài, tên cấu trúc ở 4 bài và loại đối số của lời gọi hàm ở 4 bài. Không đưa mã sửa hoặc nội dung gợi ý sửa của GCC.
- **16 bài đọc CSV.** 10 bài có cùng hiện tượng khi kiểm tra số lượng và tên bản ghi trên tệp gốc, tệp đảo thứ tự và tệp rút gọn. Nêu khác biệt giữa khởi tạo số lượng bằng không và truyền sẵn số dòng. Đây là kiểm tra tên, số lượng và thứ tự, chưa xác nhận toàn bộ trường dữ liệu. 4 bài có thao tác mở tên tệp cố định. 2 bài bỏ nhãn gán cứng khi chỉ tìm thấy khai báo hàm hoặc việc cấp phát mảng theo tham số đầu vào.
- **8 bài ghép tên.** Bỏ nhãn thuật toán thứ hai, giữ nhãn logic và văn bản V13. Hai cache có chuỗi quan sát trùng nhau, gồm cả kết quả đúng và trường hợp ghép hai tiền tố hợp lệ nhưng chưa nhỏ nhất. Bộ ca bổ sung chạy có và không có tối ưu hóa cũng xác nhận cùng kiểu lỗi. Giả thuyết là một hiện tượng như vậy thường chỉ nhận một nhãn. Cần kiểm chứng với nhãn giảng viên cho dạng ghép tên.
- **2 bài loại trùng.** Bỏ nhãn thuật toán duy nhất khi tất cả các bộ ca cũ và 20 ca mới với UBSan đều đạt. Dữ liệu mới có số âm, số không, giá trị ở giới hạn, các thứ tự đảo và kích thước khác nhau. Nhận xét chỉ xác nhận những ca đã thử. Ở Level 3, gợi ý yêu cầu giải thích tính bảo toàn thứ tự, không cung cấp cách cài đặt.

## Đối chứng

| Phép đo nhãn | V13 | V14 |
|---|---:|---:|
| F1 trung bình từng bài trên 32 mẫu | 0,75417 | **0,76458** |
| Số bộ nhãn khớp hoàn toàn | 15 | 16 |
| Nhãn thừa / thiếu | 19 / 3 | 18 / 3 |
| F1 trung bình từng bài trên 439 bài tổng hợp | 0,78846 | **0,79377** |
| Số bộ nhãn khớp hoàn toàn | 200 | 207 |
| Nhãn thừa / thiếu | 183 / 151 | 176 / 151 |

Mẫu thật dùng dự đoán V13 đã giữ riêng từng đề. F1 cho bài danh sách tăng từ 0,88000 lên 0,90222, Armstrong giữ 0,64314. Lợi thế đến từ đúng một bài danh sách, 31 bài còn lại bằng điểm nhãn. Có bốn mẫu thay đổi văn bản. Khi hai tập nhãn cùng rỗng, F1 của bài bằng 1.

Trên dữ liệu tổng hợp, giữ riêng từng nhóm chương trình gốc trong 15 nhóm để tính lại mốc V13. So sánh bộ chọn nhãn trước kiểm tra xuất, không có đủ bộ ca bổ sung cho phần tổng hợp nên không áp dụng nhánh xóa nhãn duy nhất. Cả bảy cải thiện nằm ở ba nhóm ghép tên. 432 bài còn lại bằng điểm nhãn. Các nhóm ghép tên có nhãn theo quy ước của bộ sinh tổng hợp. Không có bài ghép tên thật đã chấm trong 32 mẫu. Đã xem mẫu và kết quả tổng hợp trong quá trình phát triển luật. F1 nhãn không đánh giá chất lượng sư phạm của 47 văn bản mới.

[Kiểm tra bổ sung](../src/experiments/task3_v14_probes.py) chạy 12 ca đối chứng trong Bubblewrap. Ba nhóm kiểm tra lần lượt gồm thao tác đọc file với hai cách khởi tạo số lượng, in thiếu số phần tử phân biệt và lệnh trả về thiếu giá trị. Mỗi nhóm có hai chương trình đúng và hai chương trình cài lỗi. Cả 12 ca cho kết quả dự kiến. Bộ kiểm tra định dạng, yêu cầu mức, độ bao phủ nhãn và mã sửa đều qua. Đánh giá tự động bằng quy tắc có thể bỏ sót lỗi diễn đạt.

## Tái lập

Dùng môi trường Python của dự án, GCC 15, Bubblewrap, các cache GCC 11 và 15, bộ kiểm tra bổ sung và các bản đối chứng trong [hướng dẫn V13](TASK3_V13.md). Không có bước tải lên.

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.experiments.task3_v14
.venv/bin/python -m unittest discover -s tests -p 'test_task3*.py'
```

Đã chạy lại cùng mã băm và qua 50 kiểm thử Task 3, bao gồm 10 kiểm thử mới. Xem [báo cáo](../results/runs/experiments/task3_v14/report.json) và tệp `results/runs/experiments/task3_v14/public_changes.json` sau khi chạy `python -m src.portable_results restore`.

| Tệp | SHA-256 |
|---|---|
| V13 | `bf531176d2f1df462735a29f0881b83ced002a4758ea1c5ad20d5b6c11569291` |
| V14 | `73eecd2163422794dcd1e4cc54bbcfe52d65aeaba2eb11309a0f29cb654ba7cd` |

## Kiểm tra mù trên 47 cặp nhận xét đã đổi

Ngày 19/12, dùng Qwen2.5 7B cục bộ, nhiệt độ 0, seed 42, đưa từng cặp theo cả hai thứ tự. Mỗi tiêu chí có 100 lượt gọi, gồm 94 lượt so sánh và 6 lượt kiểm tra trên ba cặp đối chứng. Cả ba cặp đối chứng đều qua. So sánh đúng hai mã băm của V13 và V14. Loại tám bài chỉ đổi nhãn.

| Tiêu chí | Chọn V14 | Chọn V13 | Hòa | Đổi kết luận khi đảo thứ tự |
|---|---:|---:|---:|---:|
| [Chẩn đoán](../results/runs/experiments/round15/review/metrics.json) | 11 | 1 | 2 | 33 |
| [Sư phạm](../results/runs/experiments/round15/teaching/metrics.json) | 10 | 4 | 0 | 33 |

Khoảng 70,2% cặp ở mỗi tiêu chí thiếu nhất quán. Chỉ 5/47 cặp nghiêng về V14 ở cả hai tiêu chí và cả hai thứ tự. Ở tiêu chí chẩn đoán, 22/47 cặp luôn chọn vị trí thứ hai. Cả hai tiêu chí dùng cùng mô hình. Không thể coi số lần nghiêng về V14 là mức tăng trên máy chủ. Dùng `python -m src.experiments.review_round14 --v14 --port 11583` khi đã có Ollama chạy cục bộ với đúng trọng số. Kết quả so sánh đã lưu, không cần gọi lại để xem số liệu.
