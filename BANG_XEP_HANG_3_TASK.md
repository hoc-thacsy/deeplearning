# Bảng xếp hạng public ngày 18/12/2026

**Trương Long hiện hạng 2/7 public.** Hai nhóm đầu đều đạt 7/3, hiển thị 2,33. Lúc 17:08, Task 3 V6 đã lấy lại 0,0191 điểm. Cả ba hạng thành phần giữ nguyên. Đề bài chưa nêu cách phá hòa. Hạng chính thức phụ thuộc tập private.

| Task | Đang hiển thị | Trước đó | Chênh lệch | Hạng | Cao nhất từng đạt |
|---|---|---|---:|---:|---|
| 1 · QWK | V4 · 0,8991 | V4 · 0,8991 | 0 | 2 | V4 · 0,8991 |
| 2 · Macro-F1 | V9 · 0,3631 | V9 · 0,3631 | 0 | 1 | V9 · 0,3631 |
| 3 · Phản hồi | V6 · 0,4802 | V7 · 0,4611 | +0,0191 | 4 | V6 · 0,4802 |

## Bảng tổng theo ảnh

| Hạng | Người nộp | Hạng Task 1 | Hạng Task 2 | Hạng Task 3 | Trung bình |
|---:|---|---:|---:|---:|---:|
| 1 | Nhóm 4 | 1 | 5 | 1 | 2,33 |
| **2** | **Trương Long** | **2** | **1** | **4** | **2,33** |
| 3 | Nhóm 1 | 4 | 2 | 2 | 2,67 |
| 4 | Nhóm 3 | 3 | 3 | 5 | 3,67 |
| 5 | Nhóm 5 | 6 | 4 | 3 | 4,33 |
| 6 | Nhóm 6 | 5 | 6 | — | 5,67 |
| 7 | Nhóm 7 | — | — | — | 6,67 |

Dấu — tương ứng N/A. Nguồn là bốn ảnh tổng và chi tiết sau khi nộp lại V6. Mã nhóm được giữ nhất quán giữa các bảng.

## Task 1 · Chấm điểm

QWK càng cao càng tốt. MAE là sai số tuyệt đối trung bình của tổng điểm, càng thấp càng tốt. Sáu cột cuối là tỷ lệ dự đoán đúng từng thành phần.

| Hạng | Người nộp | QWK | MAE | Biên dịch | Nhập/xuất | Logic | Ca biên | Độ phức tạp | Chất lượng mã |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Nhóm 4 | 0,9286 | 0,7744 | 0,9177 | 0,8598 | 0,7500 | 0,8445 | 0,9482 | 0,9299 |
| **2** | **Trương Long** | **0,8991** | 0,9848 | 0,9085 | 0,8445 | 0,7287 | 0,7957 | 0,8750 | 0,9329 |
| 3 | Nhóm 3 | 0,8924 | 1,1067 | 0,9146 | 0,8750 | 0,6829 | 0,7409 | 0,9177 | 0,9207 |
| 4 | Nhóm 1 | 0,8917 | 1,0427 | 0,9177 | 0,8506 | 0,7134 | 0,7470 | 0,8872 | 0,9024 |
| 5 | Nhóm 6 | 0,8330 | 1,4055 | 0,8628 | 0,8628 | 0,6982 | 0,7896 | 0,8354 | 0,7043 |
| 6 | Nhóm 5 | 0,8195 | 1,4756 | 0,9207 | 0,8689 | 0,6341 | 0,6494 | 0,8354 | 0,8232 |

Task 1 V3 giảm 0,0038 QWK và có MAE cao hơn so với V2. Tỷ lệ đúng về độ phức tạp giảm từ 0,8720 xuống 0,8079, tương đương giảm khoảng 21 lượt trên 328 bài. Các chiều khác giữ nguyên. V4 tăng 0,0018 so với V2, hiện hơn hạng 3 là 0,0067 và kém hạng 1 là 0,0295. V4 nộp lúc 17:01, MAE giảm từ 0,9939 của V2 xuống 0,9848. Chênh lệch tỷ lệ đúng lớn nhất so với hạng 1 nằm ở độ phức tạp (0,0732) và ca biên (0,0488). Chênh lệch tổng hợp không xác định được bài nào sai.

## Task 2 · Phân loại lỗi

| Hạng | Người nộp | Macro-F1 | Micro-F1 | Lúc nộp |
|---:|---|---:|---:|---|
| **1** | **Trương Long** | **0,3631** | 0,4867 | 15:33 ngày 18/12 |
| 2 | Nhóm 1 | 0,3630 | 0,5077 | 13:25 ngày 18/12 |
| 3 | Nhóm 3 | 0,3605 | 0,4409 | 13:19 ngày 18/12 |
| 4 | Nhóm 5 | 0,3481 | 0,4595 | 14:25 ngày 17/12 |
| 5 | Nhóm 4 | 0,3425 | 0,4466 | 15:36 ngày 18/12 |
| 6 | Nhóm 6 | 0,2818 | 0,4188 | 16:09 ngày 18/12 |

Task 2 V7 đạt Macro-F1 0,3612 và Micro-F1 0,4852 lúc 14:34. So với V7, V8 giảm lần lượt 0,0100 và 0,0030. V9 đạt 0,3631, tăng 0,0019 so với V7 và 0,0119 so với V8. Micro-F1 của V9 tăng 0,0015 so với V7 và 0,0045 so với V8. [Đối chiếu V7, V8 và V9](NOP_BAI/README.md).

## Task 3 · Phản hồi

| Hạng | Người nộp | Điểm | Lúc nộp |
|---:|---|---:|---|
| 1 | Nhóm 4 | 0,5198 | 15:37 ngày 18/12 |
| 2 | Nhóm 1 | 0,5023 | 12:25 ngày 18/12 |
| 3 | Nhóm 5 | 0,4878 | 16:24 ngày 17/12 |
| **4** | **Trương Long** | **0,4802** | 17:08 ngày 18/12 |
| 5 | Nhóm 3 | 0,3727 | 13:09 ngày 18/12 |

## Vì sao lấy lại điểm vẫn đứng thứ hai?

V7 đạt 0,4611 và V6 đạt 0,4802. Cả hai đều nằm giữa 0,3727 và 0,4878, nên Task 3 vẫn đứng thứ tư. Không đủ dữ liệu để kết luận vì sao hai dòng đồng hạng trung bình đảo vị trí.

Nếu các điểm khác không đổi, vượt 0,4878 ở Task 3 sẽ giúp hạng trung bình về 2,00. Vượt 0,5023 sẽ đạt 1,67 và vượt 0,5198 sẽ đạt 1,33. Mốc 0,9000 tại Task 1 vẫn đứng hạng 2. [Kế hoạch trên máy mới](docs/KE_HOACH_TOP_1.md) · [Đối chiếu hai thử nghiệm mới](docs/THU_NGHIEM_13.md).
