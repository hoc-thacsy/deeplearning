# Bảng xếp hạng public theo ảnh ngày 19/12/2026

**Trương Long hạng 1/9 public lúc 20:21**, trung bình (2 + 1 + 2) / 3 = 1,67. Nhóm tiếp theo có trung bình 2,00. Hạng chính thức phụ thuộc tập private.

[Ba tệp đang tính điểm](NOP_BAI/03_DA_NOP/2026-12-19_2021/manifest.json) · [Bản sao lúc 20:19](NOP_BAI/03_DA_NOP/2026-12-19_2019/manifest.json) · [Bản sao lúc 20:03](NOP_BAI/03_DA_NOP/2026-12-19_2003/manifest.json) · [Bản sao lúc 15:09](NOP_BAI/03_DA_NOP/2026-12-19_1509/manifest.json) · [Bản sao lúc 12:01](NOP_BAI/03_DA_NOP/2026-12-19_1201/manifest.json) · [Bản sao lúc 11:40](NOP_BAI/03_DA_NOP/2026-12-19_1140/manifest.json) · [Bản sao lúc 11:05](NOP_BAI/03_DA_NOP/2026-12-19/manifest.json). Điểm và hạng lấy từ ảnh người học gửi. Tên V13 cho lượt 20:21 dựa trên trình tự nộp và tệp đang mở trong IDE. Máy chủ không hiển thị mã băm.

| Task | Lúc 20:21 | Lúc 20:03 | Chênh lệch | Hạng mới | Điểm cao nhất bảng |
|---|---|---|---:|---:|---:|
| 1 · QWK | V15 · 0,9180 | V15 · 0,9180 | 0 | 2 | 0,9286 |
| 2 · Macro-F1 | V13 · 0,3718 | V11 · 0,3665 | +0,0053 | 1 | 0,3718 |
| 3 · Phản hồi | V15b · 0,5198 | V15b · 0,5198 | 0 | 2 | 0,5198 |

## Bảng tổng theo ảnh

| Hạng | Người nộp | Hạng Task 1 | Hạng Task 2 | Hạng Task 3 | Trung bình |
|---:|---|---:|---:|---:|---:|
| **1** | **Trương Long** | **2** | **1** | **2** | **1,67** |
| 2 | Nhóm 4 | 1 | 4 | 1 | 2,00 |
| 3 | Nhóm 1 | 4 | 2 | 3 | 3,00 |
| 4 | Nhóm 3 | 3 | 3 | 5 | 3,67 |
| 5 | Nhóm 5 | 5 | 5 | 4 | 4,67 |
| 6 | Nhóm 6 | 6 | 6 | 6 | 6,00 |
| 7 | Nhóm 7 | — | — | — | 7,00 |
| 7 | Nhóm 8 | — | — | — | 7,00 |
| 7 | Nhóm 9 | — | — | — | 7,00 |

Trong bảng tổng, dấu — tương ứng N/A. Mã nhóm được giữ nhất quán giữa các bảng.

## Task 1 · Chấm điểm

QWK càng cao càng tốt. MAE là sai số tuyệt đối trung bình của tổng điểm, càng thấp càng tốt. Sáu cột cuối là tỷ lệ dự đoán đúng từng thành phần.

| Hạng | Người nộp | QWK | MAE | Biên dịch | Nhập/xuất | Logic | Ca biên | Độ phức tạp | Chất lượng mã |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Nhóm 4 | 0,9286 | 0,7744 | 0,9177 | 0,8598 | 0,7500 | 0,8445 | 0,9482 | 0,9299 |
| **2** | **Trương Long** | **0,9180** | 0,8323 | 0,9085 | 0,8537 | 0,7652 | 0,8049 | 0,8994 | 0,9299 |
| 3 | Nhóm 3 | 0,8924 | 1,1067 | 0,9146 | 0,8750 | 0,6829 | 0,7409 | 0,9177 | 0,9207 |
| 4 | Nhóm 1 | 0,8917 | 1,0427 | 0,9177 | 0,8506 | 0,7134 | 0,7470 | 0,8872 | 0,9024 |
| 5 | Nhóm 5 | 0,8668 | 1,2652 | 0,9207 | 0,8567 | 0,6738 | 0,7012 | 0,8811 | 0,8262 |
| 6 | Nhóm 6 | 0,6690 | 2,1159 | 0,8994 | 0,7317 | 0,6402 | 0,7226 | 0,7043 | 0,4787 |

[V15](../docs/TASK1_V15.md) nộp 20:03, còn cách hạng nhất 0,0106 QWK. MAE giảm từ 0,8567 xuống 0,8323. Tổng sai số tuyệt đối ước tính giảm từ 281 xuống 273, còn cao hơn đầu bảng 19 điểm. Nhân tỷ lệ khớp với 328 và làm tròn cho số lượt gần đúng sau đây.

| Tiêu chí | V4 | V6 | V8 | V11 | V15 | Đầu bảng | V15 so với đầu bảng |
|---|---:|---:|---:|---:|---:|---:|---:|
| Biên dịch | 298 | 298 | 298 | 298 | 298 | 301 | −3 |
| Nhập/xuất | 277 | 279 | 280 | 279 | 280 | 282 | −2 |
| Logic | 239 | 240 | 247 | 254 | 251 | 246 | +5 |
| Ca biên | 261 | 262 | 265 | 266 | 264 | 277 | −13 |
| Độ phức tạp | 287 | 291 | 294 | 292 | 295 | 311 | −16 |
| Chất lượng mã | 306 | 305 | 305 | 305 | 305 | 305 | 0 |

Một bài có thể lệch nhiều chiều. Không thể cộng các chênh lệch thành số bài sai hoặc chuyển trực tiếp sang QWK. [Thử nghiệm V7](../docs/TASK1_V7.md).

Task 1 V3 giảm 0,0038 QWK và có MAE cao hơn so với V2. Tỷ lệ đúng về độ phức tạp giảm từ 0,8720 xuống 0,8079, tương đương giảm khoảng 21 lượt trên 328 bài. Các chiều khác giữ nguyên. V4 tăng 0,0018 so với V2, khi đó hơn hạng 3 là 0,0067 và kém hạng 1 là 0,0295. V4 nộp lúc 17:01, MAE giảm từ 0,9939 của V2 xuống 0,9848. Chênh lệch tỷ lệ đúng lớn nhất so với hạng 1 nằm ở độ phức tạp (0,0732) và ca biên (0,0488). Chênh lệch tổng hợp không xác định được bài nào sai.

## Task 2 · Phân loại lỗi

| Hạng | Người nộp | Macro-F1 | Micro-F1 | Lúc nộp |
|---:|---|---:|---:|---|
| **1** | **Trương Long** | **0,3718** | 0,4938 | 20:21 ngày 19/12 |
| 2 | Nhóm 1 | 0,3630 | 0,5077 | 13:25 ngày 18/12 |
| 3 | Nhóm 3 | 0,3605 | 0,4409 | 13:19 ngày 18/12 |
| 4 | Nhóm 4 | 0,3425 | 0,4466 | 15:36 ngày 18/12 |
| 5 | Nhóm 5 | 0,2748 | 0,4542 | 17:30 ngày 18/12 |
| 6 | Nhóm 6 | 0,1219 | 0,2154 | 19:08 ngày 19/12 |

[V12 và V13](../docs/TASK2_V12.md) đều xuất phát từ V11. V12 đạt 0,3659 / 0,4906 lúc 20:19. V13 tăng 0,0059 Macro-F1 và 0,0032 Micro-F1 so với V12. So với V11, V13 tăng 0,0053 Macro-F1 và 0,0024 Micro-F1. Khoảng cách với hạng 2 là 0,0088 Macro-F1.

Lúc 11:05, V11 đạt 0,3665 Macro-F1 và 0,4914 Micro-F1, hơn hạng hai 0,0035 Macro-F1. Bảng xếp theo Macro-F1. V9 nộp lúc 15:33 ngày 18/12 có Micro-F1 là 0,4867. Task 2 V7 đạt Macro-F1 0,3612 và Micro-F1 0,4852 lúc 14:34. So với V7, V8 giảm lần lượt 0,0100 và 0,0030. V9 đạt 0,3631, tăng 0,0019 so với V7 và 0,0119 so với V8. Micro-F1 của V9 tăng 0,0015 so với V7 và 0,0045 so với V8. [Đối chiếu V7, V8 và V9](NOP_BAI/README.md).

## Task 3 · Phản hồi

| Hạng | Người nộp | Điểm | Lúc nộp |
|---:|---|---:|---|
| 1 | Nhóm 4 | 0,5198 | 15:37 ngày 18/12 |
| **2** | **Trương Long** | **0,5198** | 15:09 ngày 19/12 |
| 3 | Nhóm 1 | 0,5023 | 12:25 ngày 18/12 |
| 4 | Nhóm 5 | 0,4878 | 16:24 ngày 17/12 |
| 5 | Nhóm 3 | 0,3727 | 13:09 ngày 18/12 |
| 6 | Nhóm 6 | 0,1341 | 21:48 ngày 18/12 |

Cả hai vị trí đầu cùng hiển thị 0,5198. Ảnh không cho biết có chênh lệch ở phần thập phân ẩn hay có quy tắc phụ khi bằng điểm.

## Mục tiêu tiếp theo

Giữ nguyên điểm của các đối thủ và Task 2. Mốc hiển thị nhắm đến cao hơn đối thủ 0,0001 để tránh phụ thuộc quy tắc phá hòa.

| Kịch bản | Mức tăng cần đạt | Hạng từng task | Trung bình | Trung bình Nhóm 4 |
|---|---:|---:|---:|---:|
| Chỉ Task 3 đạt 0,5199 | +0,0001 | 2 / 1 / 1 | 1,33 | 2,33 |
| Chỉ Task 1 đạt 0,9287 | +0,0107 | 1 / 1 / 2 | 1,33 | 2,33 |
| Cả hai đạt mục tiêu | Cả hai mức trên | 1 / 1 / 1 | 1,00 | 2,67 |

Khoảng cách với hạng sau ở Task 3 là 0,0175. Nếu mất một bậc ở bất kỳ task nào và các hạng của Nhóm 4 giữ nguyên thì hai bên cùng đạt 2,00. [Thí nghiệm và kế hoạch](../docs/KE_HOACH_TOP_1.md).
