# Đối chiếu Task 2 ngày 18/12/2026

> **V7 đã vượt V6 và đạt 0,3612.** [Xem kết quả mới nhất và V8](../../results/NOP_BAI/README.md). Tài liệu này ghi lại V1–V6.

Các bản cũ đã chuyển sang `results/runs/KHO_KHONG_NOP`. Bảng dưới lưu lại kết quả từng lần.

Theo [đề bài](../../data/debai.md), bảng lấy lần nộp mới nhất và nhóm có 2 lượt mỗi ngày. Giữ lượt quay lại V6 khi thử bản mới.

## Ảnh hưởng đến thứ hạng

Ảnh của Trương Long ghi Task 1 hạng 3 (0,8892), Task 2 hạng 5 (0,3304), Task 3 hạng 3 (0,4771), trung bình 3,67 và hạng tổng 4. Nếu V3 vẫn đạt 0,3484 và các điểm khác giữ nguyên, Task 2 sẽ vượt 0,3381 và 0,3481 để lên hạng 3. Khi đó hạng trung bình là 3,00 và hạng tổng dự kiến là 3. Khoảng cách với 0,3481 chỉ là 0,0003.

Để vào top 2 từng task trên bảng trong ảnh, cần vượt 0,8924 ở Task 1, 0,3605 ở Task 2 hoặc 0,4878 ở Task 3. So với V3, mốc thứ hai của Task 2 còn cách 0,0121. Các ngưỡng có thể thay đổi khi người khác nộp. Kết quả chính thức dùng bảng private.

## Đối chiếu tệp và điểm

Đã chạy lại từng phương pháp từ cache và so tập nhãn theo từng ID, không phụ thuộc thứ tự dòng hoặc thứ tự nhãn. Cả V1–V5 đều khớp tệp trên máy ở 328/328 bài. Mọi tệp đều qua kiểm tra cấu trúc, ID và danh mục nhãn của dự án. Không có tệp tải xuống từ lịch sử nộp để so từng byte với máy chủ.

| Bản | Điểm public | Tổng lượt gán nhãn | Bài không gán nhãn | Số bài khác V3 | Đầu SHA-256 trên máy |
|---|---:|---:|---:|---:|---|
| [V1](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V1_0.3125.json) | 0,3125 | 333 | 89 | 86 | `8eb1c52de0a1` |
| [V2](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V2_0.3292.json) | 0,3292 | 365 | 88 | 46 | `bb0c299528cf` |
| [V3](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V3_0.3484.json) | 0,3484 | 385 | 85 | 0 | `9042ee45dcc2` |
| [V4](../../results/runs/KHO_KHONG_NOP/CHUA_CO_DIEM/Task2_V4.json) | Chưa xác nhận | 342 | 87 | 43 | `08d17c60e71f` |
| [V5](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V5_0.3304.json) | 0,3304 | 463 | 79 | 107 | `b5931b8b3d2e` |
| [V6](../../results/runs/v6/task2/predictions.json) | **0,3523** | 380 | 85 | 10 | `831c0b2525dc` |

Điểm V1–V3 lấy từ [lịch sử đã ghi](BAO_CAO_TASK2_LORA_RL.md). Người nộp xác nhận 0,3304 trong ảnh là V5. Tệp của các phiên bản đều tên `predictions.json`, nên cần kiểm tra thư mục hoặc mã SHA-256 khi chọn bài.

## Vì sao điểm có thể chênh lệch

- **V1 → V2 tăng 0,0167.** V1 giới hạn hai nhãn. V2 bỏ giới hạn, thêm phân tích mã và cảnh báo GCC. V2 đổi 58 bài, thêm 51 và bỏ 19 lượt nhãn. Trong đó có 17 lượt mới về hàm và 14 lượt bỏ về nhập/xuất.
- **V2 → V3 tăng 0,0192.** Thêm ca kiểm thử và chẩn đoán lỗi khi chạy. Có 46 bài thay đổi, thêm 34 và bỏ 14 lượt nhãn. Ví dụ, V3 phân biệt in thiếu số lượng phần tử với tính sai kết quả.
- **V3 → V4 chỉ bỏ nhãn.** V4 bỏ 30 lượt lỗi hàm và cả 13 lượt edge case. Có 2 bài từ có nhãn thành rỗng. Mẫu có 0/32 bài mang nhãn edge case. Điều đó không chứng minh 328 bài public cũng vắng nhãn này. V4 chưa có điểm xác nhận để kết luận hai thay đổi này có lợi hay hại.
- **V3 → V5 giảm 0,0180.** V5 thay đổi 107 bài, thêm 106 và bỏ 28 lượt nhãn. Riêng vòng lặp tăng 21 → 58, logic 109 → 132 và thuật toán 32 → 49. Trong 37 lượt vòng lặp thêm, 5 bài không biên dịch được, 1 bài không phát hiện `for/while` và không bài nào có tín hiệu quá thời gian trong cache. Vòng lặp vẫn có thể sai mà chương trình kết thúc bình thường.

Ở [V5](../../src/grading/task2_v5.py), gọi p là xác suất từ hồi quy logistic và r là quyết định theo luật (0 hoặc 1). Hệ thống gán nhãn khi `0,5 × p + 0,5 × r ≥ 0,4`. Nếu r = 1, nhãn luôn được giữ. Nếu r = 0, chỉ cần p ≥ 0,8 để thêm nhãn. So với V3, **phần luật V5** bỏ 30 lượt lỗi hàm và thêm 5 lượt logic. Sau đó **phần mô hình V5** thêm 103 lượt trên 83 bài, không bỏ lượt nào. Hai bước có thể tác động lên cùng bài.

Macro-F1 tính trung bình F1 của 10 nhãn. Gán thừa có thể làm giảm độ chính xác của từng nhãn và kéo điểm chung xuống. Chỉ có điểm tổng public, nên chưa thể quy mức giảm 0,0180 cho một nhóm nhãn cụ thể. Bốn dạng đề chưa có mẫu gán nhãn chiếm 239/328 bài public (72,9%).

## Thử nghiệm trên máy

| Cấu hình trên 32 bài | Macro-F1 | Micro-F1 | Gán thừa | Bỏ sót |
|---|---:|---:|---:|---:|
| V1 dùng dự đoán ngoài phần huấn luyện đã lưu | 0,36532 | 0,54118 | 21 | 18 |
| V2 | 0,70786 | 0,74747 | 21 | 4 |
| V3 | 0,75221 | 0,82222 | 12 | 4 |
| V4 | 0,76340 | 0,84091 | 10 | 4 |
| V5 chỉ dùng luật | 0,76340 | 0,84091 | 10 | 4 |
| V5 huấn luyện lại phần hồi quy theo 4 nhóm | 0,67281 | 0,74747 | 21 | 4 |
| V5 huấn luyện lại phần hồi quy khi giữ riêng từng đề | 0,65678 | 0,71028 | 28 | 3 |
| V6 | 0,75734 | 0,83146 | 11 | 4 |

Các luật đã được xây dựng sau khi xem 32 bài. Hai phép chia V5 chỉ tách dữ liệu huấn luyện của phần hồi quy. Vì vậy, ngay cả các số ngoài phần huấn luyện cũng có thể lạc quan. Phép tính cục bộ dùng 10 nhãn cố định và F1 bằng 0 khi mẫu số bằng 0.

**V6 thử một cách xử lý câu bỏ trống.** Với bài nhiều câu biên dịch được, vượt P1 và có đủ chẩn đoán, nếu thiếu phần cài đặt ở P2–P4 thì gán lỗi logic. Chỉ bỏ lỗi hàm khi thiếu bằng chứng độc lập về lỗi hàm. V6 giữ nguyên quyết định edge case và các bài bị chặn ở P1 của V3. Trên public, 6 bài cây và 4 bài danh sách trận đánh thay đổi, bỏ 10 lượt lỗi hàm và thêm 5 lượt logic. Trên 32 bài, chỉ một lượt gán thừa được sửa, số bài khớp hoàn toàn tăng từ 19 lên 20.

| Tập tổng hợp, tắt tín hiệu LLM | Macro-F1 V3 | V4 | V6 |
|---|---:|---:|---:|
| 439 chương trình | 0,58217 | 0,58485 | 0,59453 |
| 142 chương trình gốc hoặc chỉ có một biến đổi | 0,57678 | 0,58306 | 0,59538 |

Bộ sinh tổng hợp đã quy ước hàm bỏ trống là lỗi logic. Kết quả này kiểm tra tính nhất quán với quy ước đó. V6 đã vượt V3 trên public 0,0039. Cần thêm bài có nhãn giảng viên thuộc bốn dạng đề còn thiếu để đánh giá độc lập, nhất là cây và danh sách trận đánh.

## Tái lập

Chạy ở thư mục dự án với cache của các bản cũ, dữ liệu lớp, Python 3.10, NumPy và scikit-learn. Lệnh đầu dựng lại V1–V5, kiểm tra tệp, tạo V6 và [bảng so sánh JSON](../../results/runs/v6/comparison.json). Riêng `py -3.12 -m src.grading.task2_v6` chỉ cần thư viện chuẩn và cache V3 để tạo V6.

```powershell
$env:PYTHONUTF8 = "1"
py -3.10 -m archive.experiments.compare_task2_versions
py -3.10 -m unittest -q
Get-FileHash -Algorithm SHA256 results/runs/v6/task2/predictions.json
```

Đã dùng OpenAI Codex để rà soát mã, lập bảng so sánh, viết và kiểm thử V6, soạn ghi chú này. Dữ liệu lớp và tệp dự đoán nằm ngoài Git.
