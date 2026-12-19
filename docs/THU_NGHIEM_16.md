# Có nên đổi bài đang đứng đầu bảng tổng?

> Cập nhật 15:09. [V15b đã đạt 0,5198](../results/BANG_XEP_HANG_3_TASK.md), hạng 2. Các phân tích dưới đây ghi lại thời điểm trước khi nộp. Xem [kiểm tra tiếp theo](TASK1_V14.md).

Theo ảnh lúc 12:01 ngày 19/12/2026, Trương Long dẫn đầu public với hạng trung bình 1,67. Nhóm hạng nhì có trung bình 2,00 và đang dẫn cả Task 1 lẫn Task 3. Các kết quả mới dưới đây chưa được máy chủ chấm.

| Task | Bản đã nộp | Để bằng điểm hiển thị của nhóm thứ hai | Để cao hơn một đơn vị hiển thị | Quyết định |
|---|---:|---:|---:|---|
| 1 | V11 · 0,9146 | 0,9286 (+0,0140) | 0,9287 | Giữ V11 |
| 2 | V11 · 0,3665 | Đã hơn 0,3425 | Đang hạng 1 | Giữ V11 |
| 3 | V13 · 0,5114 | 0,5198 (+0,0084) | 0,5199 | Ưu tiên kiểm chứng V15b |

Nếu các điểm khác giữ nguyên và vượt hẳn người dẫn Task 3 thì hạng trung bình của hai nhóm sẽ lần lượt là 1,33 và 2,33. Chỉ tăng điểm trong cùng hạng sẽ không đổi hạng trung bình. Nếu mất một bậc ở Task 3, hai nhóm sẽ cùng có trung bình 2,00. Mốc hạng 3 của Task 3 là 0,5023, thấp hơn hiện tại 0,0091. Chưa biết cách xử lý đồng điểm sau làm tròn.

**Lựa chọn ít rủi ro nhất là giữ bộ đang dẫn.** Nếu muốn thử, chọn [Task 3 V15b](../results/NOP_BAI/02_THU_NGHIEM/Task3_V15b/predictions.json) khi còn ít nhất hai lượt khả dụng. Dành lượt tiếp theo cho [Task 3 V13](../results/NOP_BAI/03_DA_NOP/2026-12-19_1201/Task3_V13_0.5114/predictions.json) nếu điểm giảm. [Đề](../data/debai.md) tính lần nộp mới nhất, kể cả khi tệp lỗi, và nêu hạn mức hai lượt mỗi nhóm mỗi ngày. Ảnh không xác nhận số lượt còn lại. Bảng private quyết định hạng chính thức.

## Task 3 · Chẩn đoán lỗi trước khi viết phản hồi

So với V13, V15b đổi 73/328 bài. Có 58 bài chỉ đổi lời nhận xét, 12 bài đổi cả nhãn lẫn lời nhận xét và 3 bài chỉ đổi nhãn. Phân bố thay đổi theo ba mức là 12, 57 và 4. Kiểm tra cấu trúc, mức yêu cầu, mẫu câu tiết lộ lời giải và tính nhất quán nhãn đều qua trên 328 bài. Bộ kiểm tra bằng biểu thức chính quy không bảo đảm mọi câu đều phù hợp về ngữ nghĩa.

| Cấu hình trên 32 bài mẫu | F1 trung bình từng bài | Đúng cả bộ nhãn | Nhãn thừa | Nhãn thiếu |
|---|---:|---:|---:|---:|
| V13 đã nộp | 0,75417 | 15 | 19 | 3 |
| V14 | 0,76458 | 16 | 18 | 3 |
| V14 + chỉ xử lý lời nhắc nhập dữ liệu | 0,79583 | 17 | 17 | 3 |
| V14 + chỉ thu hẹp chẩn đoán P1 | 0,78333 | 17 | 15 | 3 |
| V15b với cả hai thay đổi | 0,81458 | 18 | 14 | 3 |
| V15b giả sử bỏ cả cảnh báo tràn số | 0,87708 | 20 | 12 | 3 |

F1 ở đây so nhãn tự chẩn đoán với nhãn Task 2 của cùng bài mẫu. Hai tập nhãn cùng rỗng được tính là 1. Đây là tập phát triển đã dùng để điều chỉnh quy tắc, gồm 17 bài Armstrong và 15 bài danh sách liên kết. Không có nhãn tham chiếu cho bốn dạng đề còn lại. Mức tăng trên tập này không quy đổi được sang điểm Task 3 của máy chủ.

- **Lời nhắc nhập dữ liệu.** Hai bài public và một bài mẫu chỉ in thêm lời nhắc ở mức 1. Hệ thống kiểm tra 40 ca, 48 lượt chạy theo cặp và một bộ kiểm tra riêng. Chỉ bỏ nhãn I/O khi xác nhận cùng một tiền tố cố định trước lệnh đọc và toàn bộ phần trả lời khớp sau khi bỏ tiền tố. Cách chấm định dạng nghiêm ngặt có thể vẫn xem đây là lỗi.
- **Đọc tệp.** [V15](../results/NOP_BAI/02_THU_NGHIEM/Task3_V15/predictions.json) ưu tiên lỗi mở tệp bằng tên cố định khi P1 sai ở cả hai môi trường và có nhận xét phụ cho các câu sau. Trong 439 chương trình tổng hợp, có 34 bài biên dịch được, bị chặn ở P1 và mở tệp bằng tên cố định. Trong đó 21 bài còn có nhãn logic. V15b chỉ thu hẹp nhãn nếu tên tệp trong dấu nháy trùng chính xác tên tham số. Điều này giữ lại chẩn đoán logic ở một bài public so với V15. Cả hai quy tắc mới về nhãn đều không có ví dụ phù hợp trong bộ tổng hợp. [Kết quả sàng lọc](../results/runs/experiments/round16/synthetic_screen.json) chỉ đo phạm vi áp dụng.
- **Tràn số.** Hai chương trình mẫu trả đúng giá trị sau chuẩn hóa ở cả hai cấu hình nhưng bộ kiểm tra hành vi không xác định vẫn báo tràn số. Bỏ cảnh báo làm đẹp điểm mẫu và không thay đổi bài public nào. V15b giữ cảnh báo.
- **Cặp ca thử.** Thay một ký tự để kiểm tra cách dừng tiền tố khi gặp hai ký tự bằng nhau, hoặc thay một giá trị dương lặp lại bằng số 0 ở đúng các vị trí đó. Mức 1 chỉ báo kết quả chung. Mức 2 nêu trường hợp sai. Mức 3 thêm gợi ý tự kiểm tra. Không gán nhãn thủ công cho tập test.

### Đánh giá văn bản cục bộ

Qwen2.5 7B qua Ollama 0.33.3, nhiệt độ 0, seed 42, trên 70 cặp có thay đổi văn bản. Chỉ ghi nhận thắng, thua hay hòa khi kết luận nhất quán sau khi đảo thứ tự. Ba cặp đối chứng đều đạt ở từng tiêu chí.

| Tiêu chí | V15b tốt hơn | V13 tốt hơn | Hòa | Đổi kết luận |
|---|---:|---:|---:|---:|
| [Chẩn đoán](../results/runs/experiments/round16/v15b/review/metrics.json) | 1 | 0 | 11 | 58 |
| [Sư phạm](../results/runs/experiments/round16/v15b/teaching/metrics.json) | 10 | 6 | 2 | 52 |

Khi [chấm riêng từng văn bản](../results/runs/experiments/round16/v15b/independent.json) theo thang 0–3, xáo trộn thứ tự, V15b có tổng 139/210 so với 135/210. Có 7 bài tăng, 60 giữ nguyên và 3 giảm. Riêng 58 bài giữ nguyên nhãn có 7 tăng, 50 giữ nguyên và 1 giảm. Hai cách đo dùng cùng một mô hình và chỉ có một phần bằng chứng thực thi. Tỷ lệ đổi ý cao khiến dự báo vượt 0,5198 thiếu tin cậy.

## Task 1 · Vì sao chưa nên nộp V13?

[V13](../results/NOP_BAI/02_THU_NGHIEM/Task1_V13/predictions.json) kế thừa bảy thay đổi của V12. Một bài ghép tên có ký tự NUL được cộng một điểm logic, vẫn trừ định dạng. Một bài loại trùng hoàn thành cả bốn thử nghiệm kích thước lớn được cộng một điểm hiệu năng, vẫn trừ ca biên. Tổng cộng tám bài tăng một điểm, một bài giảm một điểm. Giữ nguyên 124 bài nhiều câu. V11 và V13 cùng đạt QWK 0,8375 và MAE 0,8125 trên 32 bài mẫu.

**Cận trên có điều kiện.** Giả sử cùng 328 bài được chấm đều theo QWK chuẩn trên thang 0–10, QWK và MAE hiển thị được làm tròn gần nhất tới bốn chữ số. Gọi p và z là điểm cũ và mới, y là điểm thật, S là tổng bình phương độ lệch của p quanh trung bình. E là mẫu số QWK dùng tổng bình phương sai số kỳ vọng, q là QWK cũ. Với C là tổng tích độ lệch quanh trung bình của p và y, có qE = 2C. Bất đẳng thức Cauchy–Schwarz cho q²E² ≤ 4S(E−S). Thay cận dưới của q cho E ≥ 7944,30.

Gọi Δ là thay đổi của E, D là mức giảm tổng bình phương sai số. Để chạm ngưỡng t = 0,92855, cần D ≥ (t−q)E − (1−t)Δ. Giá trị Δ là hàm bậc nhất theo trung bình của y, bị chặn nhờ MAE 0,8567. Với chín thay đổi của V13, cần giảm ít nhất 107,15 trong khi tổng mức giảm thuận lợi nhất chỉ là 55, lấy cực đại từng hiệu (p−y)²−(z−y)² ở hai đầu thang. [Cận bổ sung](CAN_QWK.md) cho kết quả chặt hơn. Lấy cận nhỏ hơn của hai phương pháp và làm tròn lên cho QWK tối đa **0,92085**. Đây là giới hạn của đúng tệp V13 trong các giả định trên.

**Kiểm tra P1.** Trong tám bài mẫu và 36 bài public bị chặn ở cả hai môi trường, sau khi loại các lần chạy dao động, thử LF và CRLF, có hoặc không có dấu xuống dòng cuối tệp. Khi khớp tệp gốc mới xét đảo dòng và rút ngắn. Tám bài mẫu và 28 bài public không khớp đủ các trường. Bảy bài public chưa đo được bằng chương trình kiểm tra, một bài quá thời gian. Chưa có căn cứ mở điểm P2–P4. Trên mẫu, nhóm bị chặn chiếm 127/144 sai số bình phương ở V11. Bước tiếp theo có giá trị nhất là đối chiếu với bộ kiểm thử P1 chuẩn của lớp và các bài huấn luyện được phép dùng, nhất là bài cây, trận đánh, ghép tên và loại trùng.

## Kiểm chứng và tái lập

[Đo Task 1](../results/runs/experiments/task1_v13/report.json) · [Đo Task 3](../results/runs/experiments/task3_v15b/report.json) · [Đối chứng](../results/runs/experiments/round16/controls.json) · [Kiểm tra P1](../results/runs/experiments/round16/public_csv.json).

Có 175 bài public một câu đủ điều kiện, tương ứng 174 chương trình khác nhau. Hai cấu hình C++11 trong Bubblewrap, -O0 và -O2, cho kết quả cùng loại trên đủ 40 ca ở 153 chương trình, tương ứng 154 bài. Có 21 chương trình không ổn định hoặc chưa chạy đủ. Tiếp tục thử các trường hợp có lỗi hoặc thuộc đề Armstrong. Thu được 93 bộ kết quả public nhất quán trên 48 lượt thử ghép cặp. Trên mẫu, 10/11 chương trình đủ điều kiện cho kết quả nhất quán. Tất cả 16 đối chứng thực thi và 12 đối chứng phân tích cách mở tệp đã đạt. Đây là kiểm tra hành vi chương trình và bộ phát hiện lỗi.

Các tệp nộp và số liệu có sẵn trong Git riêng tư. Sau khi [chuẩn bị dữ liệu lớp](REPRODUCE.md), có thể chạy lại từ cache bằng các lệnh sau.

```bash
python -m src.verify_submissions --current
python -m src.portable_results restore
python -m src.probes.round16
python -m src.probes.round16_pairs
python -m src.probes.round16_csv
python -m src.probes.round16_controls
python -m src.experiments.task1_v13
python -m src.experiments.task3_v15
python -m src.experiments.score_ceiling Task1_V13
python -m unittest -q
```

Tùy chọn đo lại văn bản bằng Ollama cục bộ với đúng [mã băm mô hình](../results/runs/experiments/round16/v15b/review/environment.json), dùng `python -m src.experiments.review_round16 --v15b --port 11583`. Lệnh sinh dự đoán không cần chạy mô hình đánh giá.
