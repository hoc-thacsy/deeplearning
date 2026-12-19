# Task 1 V8 và Task 3 V12 · Thử nghiệm ngày 19/12/2026

**Cập nhật sau khi nộp lúc 11:40.** [Task 1 V8](../results/NOP_BAI/03_DA_NOP/2026-12-19_1140/Task1_V8_0.9090/predictions.json) đạt 0,9090 (+0,0061) và [Task 3 V12](../results/NOP_BAI/03_DA_NOP/2026-12-19_1140/Task3_V12_0.5099/predictions.json) đạt 0,5099 (+0,0465). Task 2 V11 giữ 0,3665. Tổng hạng chuyển từ 2/8 lên 1/8. [Bảng public](../results/BANG_XEP_HANG_3_TASK.md) · [Bản sao ba tệp](../results/NOP_BAI/03_DA_NOP/2026-12-19_1140/V8_V11_V12.zip). Các phân tích bên dưới ghi nhận thí nghiệm trước lần nộp này.

| Tệp | Thay đổi so với bản đã nộp | Đầu SHA-256 |
|---|---|---|
| [Task 1 V8](../results/NOP_BAI/02_THU_NGHIEM/Task1_V8/predictions.json) | 21/328 bài so với V6 | `c913034213ad` |
| [Task 3 V12](../results/NOP_BAI/02_THU_NGHIEM/Task3_V12/predictions.json) | 84/328 bài so với V9b | `7f3c24e7ef2f` |
| [ZIP lưu hai bản](../results/NOP_BAI/02_THU_NGHIEM/V8_V12.zip) | Hai thư mục riêng, mỗi thư mục chứa một `predictions.json` | `fb47c1ea0a87` |

Chọn đúng tệp JSON của từng task khi nộp. Đề giới hạn 2 lượt/ngày/nhóm. Giữ sẵn [V9b đã đạt 0,4634](../results/NOP_BAI/03_DA_NOP/2026-12-19/Task3_V9b_0.4634/predictions.json) nếu cần nộp lại. Lần chấm tiếp theo có thể khác. Không còn tệp gốc đạt 0,4802.

## Task 3 · Độ chính xác của chẩn đoán

[Chương trình](../src/experiments/task3_v11.py) dùng tùy chọn `--v12`. So sánh nhãn bằng F1 trung bình từng bài, hai tập rỗng được tính 1. Dùng 32 bài có nhãn, giữ riêng lần lượt một trong hai đề để kiểm tra mô hình và dùng các bài còn lại để huấn luyện cùng dữ liệu tổng hợp. Trên 439 bài tổng hợp, lần lượt giữ riêng từng nhóm trong 15 nhóm theo chương trình gốc. Nhóm này chỉ đo bộ chọn nhãn trước các kiểm tra xuất tệp. Mốc trên 32 bài dùng cách chọn nhãn của V9b và bộ tạo văn bản V6. Tập public so sánh trực tiếp với tệp V9b đã nộp.

| Phép đo nội bộ | Mốc | V11 | V12 |
|---|---:|---:|---:|
| F1 nhãn trên 32 mẫu | 0,67500 | 0,69167 | **0,70104** |
| Số bộ nhãn khớp hoàn toàn | 8 | 12 | 10 |
| Nhãn thừa / nhãn thiếu | 28 / 3 | 24 / 5 | 25 / 3 |
| F1 nhãn trên 439 bài tổng hợp | 0,76875 | 0,76419 | **0,77399** |
| Nhãn thừa / nhãn thiếu trên bài tổng hợp | 253 / 138 | 243 / 152 | 227 / 147 |

V11 bỏ quá nhiều nhãn khi P1 lỗi chuyển đổi số. V12 giữ các nhãn ở nhánh này, chỉ sửa mô tả khi cả ba biến thể CSV xác nhận cùng lỗi. V12 tăng F1 ở cả hai đề thật nhưng chỉ đổi nhãn trên 3 bài mẫu. Trên dữ liệu tổng hợp, có 6 nhóm tăng, 4 giảm và 5 giữ nguyên. Các luật đã được phát triển sau khi xem mẫu. Không thể quy đổi các chỉ số trên thành điểm phản hồi của giảng viên.

V12 thay 77 nhận xét và 37 bộ nhãn, có phần giao nhau. Trong 84 bài thay đổi có 13 bài mức 1, 68 bài mức 2 và 3 bài mức 3.

- 57 bài có thông báo biên dịch cụ thể hơn khi xác nhận được dòng và cột. Loại gợi ý sửa do trình biên dịch sinh ra.
- 12 bài giảm nhãn phụ liên quan đến vòng lặp hoặc thuật toán khi hai cấu hình đồng ý. 6 bài mức 1 vượt qua cả bộ ca bổ sung nên bỏ chẩn đoán thuật toán thiếu căn cứ.
- 5 bài không in kết quả được mô tả theo hiện tượng quan sát. 3 bài có lỗi chuyển đổi số khi đọc CSV. 1 bài có số tên đọc đúng thay đổi giữa hai môi trường, nên chỉ mô tả sự khác biệt, giữ nguyên nhãn và điều kiện P1.
- Tổng cộng bỏ 41 lượt gán nhãn và không thêm nhãn nào. Nguy cơ chính là bỏ sót lỗi thật. Trình kiểm tra nội bộ không phát hiện đoạn mã sửa ở mức 1–2, nhưng kiểm tra bằng mẫu ký tự vẫn có thể bỏ sót vi phạm.

### Kiểm tra lời nhận xét

[Qwen2.5 7B](../results/runs/experiments/round13/review/environment.json) chạy cục bộ, seed 42, nhiệt độ 0, Ollama 0.33.3. [So sánh](../src/experiments/review_round13.py) 71 cặp đổi văn bản ở mức 2 và 3 theo cả hai thứ tự, không đưa tên phiên bản, mã bài hoặc mã nguồn vào yêu cầu đánh giá. Mô hình thấy tóm tắt đề và quan sát kiểm thử. Nó ưu tiên V12 nhất quán 37 cặp, ưu tiên V9b 8 cặp và đổi kết luận 26 cặp. Cả 3 đối chứng đều đạt. Không sửa từng dự đoán theo phiếu. Độ nhạy với thứ tự và việc bộ chấm cùng nhìn thấy bằng chứng dùng để sinh phản hồi hạn chế giá trị của phép so sánh này.

[Báo cáo V11](../results/runs/experiments/task3_v11/report.json) · [Báo cáo V12](../results/runs/experiments/task3_v12/report.json) · [Phiếu so sánh](../results/runs/experiments/round13/review/metrics.json)

## Task 1 · Chấm rubric

[Luật V8](../src/experiments/task1_v8.py) dùng đề, mã nguồn và kết quả thực thi. Không dùng mức phản hồi, nội dung phản hồi hoặc dự đoán Task 3. Giữ nguyên cả 40 bài public bị chặn P1 ở ít nhất một trong hai môi trường.

| Kết quả trên 32 mẫu đã dùng để phát triển | V6 | V8 |
|---|---:|---:|
| QWK | 0,8050 | **0,8314** |
| MAE | 0,9688 | **0,8750** |
| Số bài lệch từ 3 điểm | 4 | 4 |
| Số bài khớp độ phức tạp | 27 | 29 |

Chỉ hai bài mẫu thay đổi. Khi áp dụng riêng, quy tắc chấm phần làm được trong bài bị chú thích cho QWK 0,8275 và quy tắc P2 cho 0,8089. Bài bị chú thích vẫn nhận 0 điểm biên dịch. Tính điểm cho phần làm được là một giả định, chỉ có một mẫu để đối chiếu.

Trên 328 bài public, 10 bài được cộng một điểm logic sau khi vượt qua bộ ca thông thường và bộ ca kiểm tra bổ sung tách biệt, 1 bài được cộng một điểm độ phức tạp sau khi kiểm tra P2, 1 bài bị chú thích được cộng 3 điểm và 9 bài bị trừ một điểm do không có kết quả theo [quy tắc V7](TASK1_V7.md). Chưa có mẫu thật đổi điểm để xác nhận riêng nhánh cộng logic. Bốn dạng đề public chưa có bài mẫu gắn nhãn.

Theo [công thức cận trên](../src/tasks/task1_v4.py), nếu hệ thống dùng QWK chuẩn trên cùng 328 bài với trọng số bằng nhau, thang 0–10 và điểm V6 làm tròn bốn chữ số, QWK V8 cao nhất dưới **0,9272**, thấp hơn 0,9286. Đây là cận toán học, không phải dự báo. Kết quả V8 thực tế nằm dưới cận này. Cần thêm bài đã chấm thuộc bốn dạng đề còn thiếu để đánh giá các lỗi làm lệch nhiều điểm. [Báo cáo V8](../results/runs/experiments/task1_v8/report.json).

## Tái lập trên máy hiện tại

Dùng môi trường Python đã cài thư viện dự án, Bubblewrap và bộ dữ liệu của lớp. Các lệnh dưới đây dùng [bản sao đã nộp](../results/NOP_BAI/README.md), cache GCC 11 và GCC 15, kết quả V6, kiểm tra V7 và dữ liệu tổng hợp đã tạo theo [hướng dẫn](REPRODUCE.md). Git có bản nén kết quả. Dùng `python -m src.portable_results restore` để lấy lại cache. Chạy tại thư mục gốc.

```bash
export OPENBLAS_NUM_THREADS=1
python -m src.verify_submissions --current
python -m src.probes.round13
python -m src.probes.round13_multi
python -m src.probes.round13_holdout
python -m src.experiments.task1_v8
python -m src.experiments.task3_v11
python -m src.experiments.task3_v11 --v12
python -m src.experiments.package_round13
python -m unittest -q
```

Bộ ca mới dùng GCC 15.2 với và không có `-O2` trên 218 mã nguồn một câu khác nhau. Bộ kiểm tra bổ sung thực hiện 1.933 lượt trên 121 chương trình, gồm các thứ tự đầu vào khác nhau cho P2. Các ca mới kiểm tra hành vi của chính những chương trình này. Chúng không tạo thêm bài có điểm thật. Chạy lại từ cache cho cùng mã băm ở cả hai tệp và ZIP. Có cảnh báo SciPy bỏ qua tùy chọn ghi log `iprint` do phiên bản scikit-learn đang dùng. Đã kiểm tra đủ 328 mã bài mỗi task, khớp mức yêu cầu và 199 kiểm thử đạt.

Nếu đã chạy Ollama cục bộ với `qwen2.5:7b`, lệnh `python -m src.experiments.review_round13 --port 11583` thực hiện lại phép so sánh văn bản. Có thể thay cổng theo máy. Phép đo này không thay đổi các tệp nộp. OpenAI Codex hỗ trợ viết mã, thiết kế thử nghiệm, kiểm tra và tổng hợp số liệu. Qwen chạy tại máy để đối chiếu phản hồi.
