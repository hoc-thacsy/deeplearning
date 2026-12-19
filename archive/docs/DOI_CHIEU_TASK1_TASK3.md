# Kiểm tra Task 1 và Task 3 ngày 18/12/2026

> **Kết quả sau khi nộp.** Task 3 V5 đạt 0,2835. [Xem rà soát và tệp khôi phục V4](RA_SOAT_TASK3_V5.md). Task 1 và Task 2 trên ảnh mới đạt 0,8973 và 0,3523. Các khuyến nghị bên dưới thuộc thời điểm trước lần nộp này.

| Task | Mốc trước | Điểm | Mốc hạng 2 trên ảnh cũ | Kết quả sau nộp |
|---|---|---:|---:|---|
| 1 | [V1](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task1_V1_0.8892.json) | 0,8892 | 0,8924 | [V2](../../results/runs/task13/task1/predictions.json) đạt 0,8973 |
| 3 | [V4](../../results/runs/v5/task3/predictions.json) | 0,4771 | 0,4878 | V5 giảm còn 0,2835 |

Task 1 V2 chỉ đổi 4 bài. Task 3 V5 đổi nhãn ở 83 bài và nội dung ở 202 bài. [Xem hướng thử tiếp và tệp khôi phục](../../results/NOP_BAI/README.md).

## Task 1

Tái tạo đúng sáu chiều của bản cũ trên 328 bài. Chạy thêm 239 lượt kiểm tra bài trong Bubblewrap trên WSL cho cả mẫu và public. Chẩn đoán tách đầu ra có giá trị đúng nhưng thừa chữ hoặc thiếu số lượng khỏi kết quả tính sai. Chỉ lưu loại kết quả. Không đưa mức phản hồi hoặc nhận xét giảng viên vào hàm tính điểm.

| Phép đo trên mẫu | QWK | MAE | Số bài lệch ít nhất 3 điểm |
|---|---:|---:|---:|
| V1, 32 bài | 0,6805 | 1,5000 | 8 |
| V2 khi tắt điểm cho phần bị chú thích, 32 bài | 0,7159 | 1,2500 | 6 |
| V2, 32 bài | 0,7678 | 1,1562 | 6 |
| V1, loại bài bị chú thích, 31 bài | 0,7787 | 1,2258 | 7 |
| V2, loại bài bị chú thích, 31 bài | 0,8169 | 0,9677 | 5 |

QWK được kiểm tra lại bằng scikit-learn với đầy đủ thang điểm 0–10. Toàn bộ mức tăng trên mẫu đến từ đề Armstrong. Cả 4 bài public thay đổi lại thuộc hai dạng khác, ghép tên và loại trùng. Do đó chưa biết mức tăng có chuyển sang public hay không.

| Bằng chứng trên public | Điểm cũ → mới |
|---|---:|
| Ghép tên, 15/36 đầu ra còn nhận diện được kết quả sau khi bỏ phần trình bày thừa | 3 → 5 |
| Loại trùng, 23/25 ca có đủ dãy giá trị sau khi tách phần trình bày, thường thiếu số lượng | 3 → 7 |
| Loại trùng, một ca bổ sung sai cả ở bản thông thường và bản kiểm tra lỗi khi chạy | 10 → 9 |
| Ghép tên, toàn bộ mã ở trong chú thích. Bản sao bỏ dấu chú thích đầu dòng chạy đúng 36/36 ca | 0 → 5 |

**Rủi ro lớn nhất là cách tính điểm cho mã bị chú thích.** Một bài mẫu tương tự được giảng viên cho 10 dù tệp gốc không chạy được. V2 thử cho điểm logic và chất lượng mã theo bản sao chẩn đoán, vẫn để điểm biên dịch và I/O của bài gốc bằng 0. Tệp gốc không bị sửa. Đây là giả thuyết từ một mẫu. Điểm cho phần trình bày cũng là ước lượng, vì tách đúng dãy số không chứng minh toàn bộ thuật toán đúng.

Với đề nhiều câu, 39 bài public không đạt P1 vẫn có tổng tối đa 1. Thử lại 30 bài có phần cài đặt, dùng dữ liệu gốc, tệp bỏ xuống dòng cuối và tên tệp thay thế. Không bài nào vừa trả đủ số bản ghi vừa khớp toàn bộ tên theo thứ tự và kết thúc bình thường. Có ba bài mẫu bị chấm thấp hơn giảng viên 5–8 điểm khi P1 thất bại. Vẫn giữ điều kiện tiên quyết theo đề. QWK trên 15 bài mẫu nhiều câu giữ ở 0,6555.

## Task 3

Người nộp xác nhận 0,4771 là Task 3 V4 trong thư mục V5 của dự án. Tái tạo khớp 328 lời nhận xét V4 từ nhãn đã lưu. V5 giữ phần luật của V4, bỏ bước tự thêm nhãn bằng hồi quy logistic. Số lượt gán nhãn giảm từ 450 xuống 347. Chưa biết trong 103 lượt bỏ đi có bao nhiêu nhãn đúng trên public.

| Đánh giá nhãn trên 32 bài | F1 trung bình từng bài | Khớp toàn bộ nhãn | Gán thừa | Bỏ sót |
|---|---:|---:|---:|---:|
| V4, phần hồi quy chia 4 nhóm | 0,77813 | 15 | 21 | 4 |
| V4, phần hồi quy giữ riêng từng đề | 0,67500 | 8 | 28 | 3 |
| V5, luật đã phát triển trên mẫu | 0,85729 | 21 | 10 | 4 |

F1 từng bài ở đây quy ước hai tập rỗng khớp nhau đạt 1. Luật của cả hai bản đã được thiết kế trên 32 bài. Những số này đo phần nhãn, không tính được điểm chính thức của phản hồi tiếng Việt.

Giữ nguyên mức yêu cầu của cả 328 bài, gồm 115 Level 1, 163 Level 2 và 50 Level 3. V5 làm rõ tình huống P1 chạy khác khi truyền sẵn số dòng, mô tả lỗi in thiếu số lượng, tập trung vào một hướng kiểm tra ở Level 3. Số bài Level 3 lặp cụm “Em thử” từ hai lần giảm 32 → 0, độ dài trung bình giảm 71,76 → 47,44 từ. Trên 32 mẫu khi giữ cùng nhãn, độ trùng từ với nhận xét giảng viên tăng 0,20828 → 0,22427. Đây là chỉ số phụ, dễ bị ảnh hưởng bởi câu chữ và thông báo GCC. Hệ thống phê duyệt tự động chặn lệnh khởi động Ollama nên chưa có đánh giá mới bằng mô hình chấm độc lập.

Kiểm tra cấu trúc và mức phản hồi tự động không phát hiện vi phạm ở hai bản V4 và V5. Bộ lọc có thể bỏ sót lỗi ngữ nghĩa. Cần điểm public để xác nhận chất lượng.

## Tái lập

Với dữ liệu lớp và cache của các thử nghiệm trước, chạy từ thư mục gốc. Bỏ qua lệnh WSL nếu đã có đủ cache mới. Cần Python 3.10, NumPy, scikit-learn để so sánh các phiên bản. Chỉ tạo hai tệp dự đoán từ cache thì dùng `py -3.12 -m src.grading.improve_task13`.

```powershell
$env:PYTHONUTF8 = "1"
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u -m src.probes.probe_task13
py -3.10 -m archive.experiments.evaluate_task13
py -3.10 -m unittest -q
```

[Bảng kết quả và SHA-256](../../results/runs/task13/report.json) nằm ngoài Git cùng các dự đoán và cache. Hai tệp thử đều mang tên `predictions.json`. Đầu mã SHA-256 của Task 1 V2 là `94fb00e60196`, của Task 3 V5 là `ed65fa8d7737`.

Đã dùng OpenAI Codex để rà soát chương trình, bổ sung ca thử, viết mã đánh giá, kiểm thử và soạn ghi chú.
