# Cập nhật sau lượt Task 2 ngày 25/12/2026 lúc 00:13

**Proof25 đạt 0,3779 Macro-F1 và 0,4985 Micro-F1, hạng 5/15.** So với Order24, giảm lần lượt 0,0041 và 0,0023. Nếu còn lượt và chưa khôi phục, chọn [Order24](NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). [Nhật ký](NOP_BAI/03_DA_NOP/2026-12-25_Proof25/manifest.json) lưu riêng kết quả thực tế và đường dẫn khôi phục. Chưa có xác nhận đã khôi phục.

| Task | Điểm mới nhất | Hạng | Điểm hạng 3 | Điểm hạng 1 |
|---|---:|---:|---:|---:|
| 1 · Claude V6 | 0,9266 | 4 | 0,9423 | 0,9473 |
| 2 · Proof25 | 0,3779 | 5 | 0,4155 | 0,4384 |
| 3 · Chưa xác nhận phiên bản | 0,5320 | 4 | 0,5739 | 0,5998 |

Ảnh tổng **trước Proof25** ghi hạng 4/15 với ba hạng 4 và trung bình 4,00. Sau Proof25 chỉ có ảnh Task 2. Nếu các hạng khác giữ nguyên, trung bình là 4,33. Task 2 cần vượt 0,3813 để lấy lại hạng 4. Task 3 lúc 23:58 ngày 24/12 tăng 0,0015 so với Contrast. Không gắn điểm đó cho Evidence24 hay bất kỳ tệp nào khi chưa có xác nhận.

# Task 2 ngày 24/12/2026 lúc 22:24

[Order24](NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json) đạt **0,3820 Macro-F1 và 0,5008 Micro-F1**, hạng **4/15**. Tăng 0,0022 và 0,0008 so với Contrast. Ba vị trí đầu theo Macro-F1 là 0,4384, 0,4160 và 0,4155. Cần 0,4156 để vượt điểm hạng ba đang hiển thị. [Ảnh được ghi lại trong nhật ký dưới dạng số liệu](NOP_BAI/03_DA_NOP/2026-12-24_Order24/manifest.json) · [Phản biện và hướng xử lý](../docs/GEMINI_24_12.md). Chưa có ảnh bảng tổng mới.

# Bảng xếp hạng public ngày 23/12/2026

**Cập nhật 16:28 · Task 1** đạt 0,9283 với bản Claude V4 lúc 14:38, hạng 4/15. Lượt lúc 14:26 đạt 0,9218. Lượt 14:44 (Claude V5) đạt 0,9276, kém V4. Lượt 16:28 (Claude V6) đạt 0,9266, kém V4 và đang là bản hiển thị trên bảng. Các lượt này thay cho V15 · 0,9180 ở các đoạn dưới. [Chỉ số và tệp đã nộp](../docs/TASK1_CLAUDE_23_12.md).

**Hai bản [Contrast](../docs/DOI_CHUNG_LOC_TRUNG.md) đã nộp ngày 23/12/2026**. Cả hai lên hạng 4/15. Chưa xác nhận lại hạng tổng.

| Giờ | Bản | Điểm chính | Micro-F1 | So với lượt trước | So với tốt nhất trước đó | Điểm hạng 3 |
|---|---|---:|---:|---:|---:|---:|
| 16:36 | Task 2 Contrast | 0,3798 | 0,5000 | +0,0122 | +0,0071 | 0,3812 |
| 16:37 | Task 3 Contrast | 0,5305 | — | +0,0107 | 0,0000 | 0,5678 |

Lịch sử lúc 15:24 ngày 23/12/2026, Task 2 Hybrid 2 hạng 5/15, Macro-F1 0,3676 và Micro-F1 0,4968. Task 3 Hybrid 3 hạng 5/15 với 0,5198.

## Trước Hybrid

Nguồn gồm ảnh tổng và ba ảnh chi tiết. Nhóm đứng **4/15**, tổng hạng 14 và trung bình 4,67. Ba dòng đầu có tổng hạng 5, 6 và 7. [Phân tích và đối chứng](../docs/RA_SOAT_23_12.md).

| Vị trí tổng | Task 1 · QWK | Task 2 · Macro-F1 | Task 3 | Hạng từng task | Trung bình |
|---|---:|---:|---:|---|---:|
| 1 | 0,9344 | 0,4040 | 0,5892 | 2, 1, 2 | 1,67 |
| 2 | 0,9314 | 0,3906 | 0,5998 | 3, 2, 1 | 2,00 |
| 3 | 0,9379 | 0,3812 | 0,5678 | 1, 3, 3 | 2,33 |
| 4 · Trương Long | 0,9180 | 0,3695 | 0,5221 | 5, 5, 4 | 4,67 |

Task 1 V15 nộp lúc 09:37 ngày 20/12, MAE 0,8323. Tỷ lệ đúng theo thứ tự biên dịch, nhập/xuất, logic, ca biên, độ phức tạp và chất lượng mã lần lượt là 0,9085, 0,8537, 0,7652, 0,8049, 0,8994 và 0,9299. Hạng 4 đạt QWK 0,9188.

Task 2 V15 lúc 10:44 đạt Micro-F1 0,4922. Hạng 4 đạt Macro-F1 0,3711 và Micro-F1 0,5058. Task 3 V19 lúc 12:45 đạt 0,5221. [V18b](NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json) cao hơn 0,0061. Hai lượt đều ngày 20/12.

# Lịch sử ngày 20/12/2026

## Cập nhật lúc 10:44 · Trương Long hạng 1/9

| Task | Phiên bản và điểm đang hiển thị | Hạng | Đối thủ gần nhất | Chênh lệch | Mốc tốt nhất từng task |
|---|---|---:|---:|---:|---|
| 1 · QWK | V15 · 0,9180 | 2 | 0,9286 | −0,0106 | V15 · 0,9180 |
| 2 · Macro-F1 | V15 · 0,3695 | 1 | 0,3630 | +0,0065 | V13 · 0,3718 |
| 3 · Điểm | V18b · 0,5282 | 1 | 0,5198 | +0,0084 | V18b · 0,5282 |

Hạng trung bình (2 + 1 + 1) / 3 = 1,33. Ba hạng trung bình tiếp theo là 2,67, 3,00 và 4,00. Thứ hạng chính thức phụ thuộc tập private.

- **10:42** · [Task 3 V18b](../docs/TASK3_V18.md) tăng 0,0053 so với V18a và 0,0030 so với V16a. Giữ nguyên nhãn trên 328 bài so với V16a.
- **10:44** · [Task 2 V15](../docs/TASK2_V15.md) đạt Micro-F1 0,4922. So với V13, Macro-F1 giảm 0,0023 và Micro-F1 giảm 0,0016. Hạng nhì có Micro-F1 0,5077, nhưng chỉ số xếp hạng là Macro-F1.
- Người nộp xác nhận phiên bản. Ảnh cung cấp điểm, hạng và hai giờ nộp mới. Mã băm lấy từ tệp trên máy. [Bản lưu thực tế](NOP_BAI/03_DA_NOP/2026-12-20_1044/manifest.json) · [Bộ tốt nhất từng task](NOP_BAI/01_TOT_NHAT/manifest.json) · [Kế hoạch ngày mai](../docs/KE_HOACH_TOP_1.md).

## Lịch sử trước 10:42

**Ảnh sau khi nộp [Task 3 V18a](../docs/TASK3_V18.md)** ghi hạng tổng 1/9, trung bình 1,33, hạng nhì 2,67. Task 1 đã trở về 0,9180 (hạng 2) sau V17 đạt 0,9123. Task 2 hiển thị 0,3797 (hạng 1) sau [lượt nộp nhầm Task 3 V18a](../docs/RA_SOAT_NOP_NHAM_TASK2.md). Tạm loại lượt này khỏi đánh giá Task 2 và giữ mốc V13 là 0,3718. Task 3 đạt 0,5229 (hạng 1), thấp hơn V16a 0,0023 và hơn hạng nhì 0,0031. Các bảng ở dưới là lịch sử các mốc trước.

**Cập nhật sau 09:00.** Theo người nộp và ảnh, Task 1 V16 đạt QWK 0,9168, MAE 0,8323. Tỷ lệ khớp biên dịch, I/O, logic và ca biên lần lượt là 0,9085, 0,8537, 0,7530 và 0,8049. Hai cột cuối bị cắt. Task 2 V14 đạt Macro-F1 0,3706 và Micro-F1 0,4930. Ảnh sau khi nộp lại xác nhận ba điểm chính 0,9180 / 0,3718 / 0,5252 và hạng 2 / 1 / 1. Các bảng chi tiết dưới đây giữ mốc 07:00. [Đánh giá Task 1 V17](../docs/TASK1_SAU_V16.md).

**Trương Long hạng 1/9 public lúc 07:00**, trung bình (2 + 1 + 1) / 3 = 1,33. Nhóm tiếp theo có trung bình 2,33. Hạng chính thức phụ thuộc tập private.

[Bộ lúc 07:00](NOP_BAI/03_DA_NOP/2026-12-20_0700/manifest.json) · [Bản sao lúc 20:21](NOP_BAI/03_DA_NOP/2026-12-19_2021/manifest.json) · [Bản sao lúc 20:19](NOP_BAI/03_DA_NOP/2026-12-19_2019/manifest.json) · [Bản sao lúc 20:03](NOP_BAI/03_DA_NOP/2026-12-19_2003/manifest.json) · [Bản sao lúc 15:09](NOP_BAI/03_DA_NOP/2026-12-19_1509/manifest.json) · [Bản sao lúc 12:01](NOP_BAI/03_DA_NOP/2026-12-19_1201/manifest.json) · [Bản sao lúc 11:40](NOP_BAI/03_DA_NOP/2026-12-19_1140/manifest.json) · [Bản sao lúc 11:05](NOP_BAI/03_DA_NOP/2026-12-19/manifest.json). Điểm và hạng lấy từ ảnh người học gửi. Tên V16a cho lượt 07:00 và V13 cho lượt 20:21 dựa trên trình tự nộp và tệp đang mở trong IDE. Máy chủ không hiển thị mã băm.

| Task | 07:00 ngày 20/12 | 20:21 ngày 19/12 | Chênh lệch | Hạng mới | Điểm cao nhất bảng |
|---|---|---|---:|---:|---:|
| 1 · QWK | V15 · 0,9180 | V15 · 0,9180 | 0 | 2 | 0,9286 |
| 2 · Macro-F1 | V13 · 0,3718 | V13 · 0,3718 | 0 | 1 | 0,3718 |
| 3 · Phản hồi | V16a · 0,5252 | V15b · 0,5198 | +0,0054 | 1 | 0,5252 |

## Bảng tổng theo ảnh

| Hạng | Người nộp | Hạng Task 1 | Hạng Task 2 | Hạng Task 3 | Trung bình |
|---:|---|---:|---:|---:|---:|
| **1** | **Trương Long** | **2** | **1** | **1** | **1,33** |
| 2 | Nhóm 4 | 1 | 4 | 2 | 2,33 |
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
| 6 | Nhóm 6 | 0,8610 | 1,1250 | 0,9055 | 0,8689 | 0,6860 | 0,8049 | 0,8567 | 0,9207 |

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
| 6 | Nhóm 6 | 0,1658 | 0,2615 | 23:06 ngày 19/12 |

[V12 và V13](../docs/TASK2_V12.md) đều xuất phát từ V11. V12 đạt 0,3659 / 0,4906 lúc 20:19. V13 tăng 0,0059 Macro-F1 và 0,0032 Micro-F1 so với V12. So với V11, V13 tăng 0,0053 Macro-F1 và 0,0024 Micro-F1. Khoảng cách với hạng 2 là 0,0088 Macro-F1.

Lúc 11:05, V11 đạt 0,3665 Macro-F1 và 0,4914 Micro-F1, hơn hạng hai 0,0035 Macro-F1. Bảng xếp theo Macro-F1. V9 nộp lúc 15:33 ngày 18/12 có Micro-F1 là 0,4867. Task 2 V7 đạt Macro-F1 0,3612 và Micro-F1 0,4852 lúc 14:34. So với V7, V8 giảm lần lượt 0,0100 và 0,0030. V9 đạt 0,3631, tăng 0,0019 so với V7 và 0,0119 so với V8. Micro-F1 của V9 tăng 0,0015 so với V7 và 0,0045 so với V8. [Đối chiếu V7, V8 và V9](NOP_BAI/README.md).

## Task 3 · Phản hồi

| Hạng | Người nộp | Điểm | Lúc nộp |
|---:|---|---:|---|
| **1** | **Trương Long** | **0,5252** | 07:00 ngày 20/12 |
| 2 | Nhóm 4 | 0,5198 | 15:37 ngày 18/12 |
| 3 | Nhóm 1 | 0,5023 | 12:25 ngày 18/12 |
| 4 | Nhóm 5 | 0,4878 | 16:24 ngày 17/12 |
| 5 | Nhóm 3 | 0,3727 | 13:09 ngày 18/12 |
| 6 | Nhóm 6 | 0,1341 | 21:48 ngày 18/12 |

Lúc 15:09 ngày 19/12, V15b đạt 0,5198 và đứng thứ hai. Lần mới dẫn 0,0054 điểm. V16a thay 38 nhận xét mức 2, giữ nguyên toàn bộ nhãn.

## Mục tiêu tiếp theo

Nếu các đối thủ giữ nguyên điểm, Task 1 cần lên 0,9287 để dẫn đầu theo số hiển thị. Khi đó hạng trung bình của nhóm là 1,00 và của Nhóm 4 là 2,67. Giữ ưu thế ở Task 2 (+0,0088) và Task 3 (+0,0054). [Thí nghiệm và giới hạn](../docs/THU_NGHIEM_20.md).
