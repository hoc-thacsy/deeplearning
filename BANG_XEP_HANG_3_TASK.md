# Bảng xếp hạng public ngày 18/12/2026

**Task 2 hạng 3/7 lúc 14:44.** Ảnh mới chỉ có Task 2. Nếu các hạng Task 1 và 3 giữ nguyên như ảnh 14:35 thì Trương Long vẫn hạng tổng 2/7 với trung bình 2,67. Điểm chính thức phụ thuộc bảng private.

| Bài | Hạng trên 7 | Điểm xếp hạng | Mốc ngay phía trên | Khoảng cách | Lúc nộp |
|---|---:|---:|---:|---:|---|
| Task 1 · QWK | 2 | 0,8935 | 0,9286 | 0,0351 | 14:35 ngày 18/12 |
| Task 2 · Macro-F1 | 3 | 0,3512 | 0,3605 | 0,0093 | 14:44 ngày 18/12 |
| Task 3 · Phản hồi | 3 | 0,4802 | 0,4878 | 0,0076 | 14:35 ngày 18/12 |

Các khoảng cách tính đến mức bằng điểm theo bốn chữ số hiển thị. Muốn vượt hạng cần cao hơn mốc đó. Không so trực tiếp mức khó giữa các task bằng khoảng cách điểm vì ba cách chấm khác nhau.

## Bảng tổng ước tính

| Hạng | Người nộp | Hạng Task 1 | Hạng Task 2 | Hạng Task 3 | Trung bình |
|---:|---|---:|---:|---:|---:|
| 1 | Nhóm 1 | 4 | 1 | 1 | 2,00 |
| **2** | **Trương Long** | **2** | **3** | **3** | **2,67** |
| 3 | Nhóm 3 | 3 | 2 | 4 | 3,00 |
| 4 | Nhóm 4 | 1 | 5 | — | 3,67 |
| 5 | Nhóm 5 | 6 | 4 | 2 | 4,00 |
| 6 | Nhóm 6 | 5 | — | — | 5,33 |
| 7 | Nhóm 7 | — | — | — | 6,00 |

Dấu — tương ứng N/A. Bảng tổng trong ảnh khớp với cách tính hạng của người chưa có điểm bằng số người đã có điểm cộng một. Ba task lần lượt có 6, 5 và 4 người có điểm.

## Task 1 · Chấm điểm

QWK càng cao càng tốt. MAE là sai số tuyệt đối trung bình của tổng điểm, càng thấp càng tốt. Sáu cột cuối là tỷ lệ dự đoán đúng từng thành phần.

| Hạng | Người nộp | QWK | MAE | Biên dịch | Nhập/xuất | Logic | Ca biên | Độ phức tạp | Chất lượng mã |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Nhóm 4 | 0,9286 | 0,7744 | 0,9177 | 0,8598 | 0,7500 | 0,8445 | 0,9482 | 0,9299 |
| **2** | **Trương Long** | **0,8935** | **> 1,00** | **0,9085** | **0,8445** | **0,7256** | **0,7957** | **0,8079** | **0,9329** |
| 3 | Nhóm 3 | 0,8924 | 1,1067 | 0,9146 | 0,8750 | 0,6829 | 0,7409 | 0,9177 | 0,9207 |
| 4 | Nhóm 1 | 0,8917 | 1,0427 | 0,9177 | 0,8506 | 0,7134 | 0,7470 | 0,8872 | 0,9024 |
| 5 | Nhóm 6 | 0,8330 | 1,4055 | 0,8628 | 0,8628 | 0,6982 | 0,7896 | 0,8354 | 0,7043 |
| 6 | Nhóm 5 | 0,8195 | 1,4756 | 0,9207 | 0,8689 | 0,6341 | 0,6494 | 0,8354 | 0,8232 |

Task 1 V3 giảm 0,0038 QWK và có MAE cao hơn so với V2. Tỷ lệ đúng về độ phức tạp giảm từ 0,8720 xuống 0,8079, tương đương giảm khoảng 21 lượt trên 328 bài. Các chiều khác giữ nguyên. Trở lại V2 từng đạt 0,8973 sẽ tăng khoảng cách với hạng 3 từ 0,0011 lên 0,0049 nếu điểm lặp lại, nhưng vẫn đứng thứ 2.

## Task 2 · Phân loại lỗi

| Hạng | Người nộp | Macro-F1 | Micro-F1 | Lúc nộp |
|---:|---|---:|---:|---|
| 1 | Nhóm 1 | 0,3630 | 0,5077 | 13:25 ngày 18/12 |
| 2 | Nhóm 3 | 0,3605 | 0,4409 | 13:19 ngày 18/12 |
| **3** | **Trương Long** | **0,3512** | **0,4822** | **14:44 ngày 18/12** |
| 4 | Nhóm 5 | 0,3481 | 0,4595 | 14:25 ngày 17/12 |
| 5 | Nhóm 4 | 0,3386 | 0,4674 | 14:11 ngày 18/12 |

Task 2 V7 đạt Macro-F1 0,3612 và Micro-F1 0,4852 lúc 14:34. So với V7, V8 giảm lần lượt 0,0100 và 0,0030. [Xem phân tích và tệp khôi phục V7](NOP_BAI/README.md).

## Task 3 · Phản hồi

| Hạng | Người nộp | Điểm | Lúc nộp |
|---:|---|---:|---|
| 1 | Nhóm 1 | 0,5023 | 12:25 ngày 18/12 |
| 2 | Nhóm 5 | 0,4878 | 16:24 ngày 17/12 |
| **3** | **Trương Long** | **0,4802** | **14:35 ngày 18/12** |
| 4 | Nhóm 3 | 0,3727 | 13:09 ngày 18/12 |

V6 tăng 0,1967 so với V5 và 0,0031 so với V4. Để lên hạng nhất riêng Task 3 cần vượt 0,5023, cách 0,0221.

## Kịch bản thay đổi hạng tổng

Giả sử các đối thủ giữ nguyên điểm và không phát sinh đồng điểm từng task. Hạng trung bình càng nhỏ càng tốt. Bảng chưa cho biết cách phá hòa.

| Kịch bản | Hạng Task 1 / 2 / 3 | Trung bình của Long | Trung bình của nhóm 1 | Hạng tổng của Long |
|---|---:|---:|---:|---|
| Nếu Task 1 và 3 giữ nguyên | 2 / 3 / 3 | 2,67 | 2,00 | 2 |
| Task 2 khôi phục V7 và đạt lại 0,3612 | 2 / 2 / 3 | 2,33 | 2,00 | 2 |
| **Task 2 vượt 0,3630** | **2 / 1 / 3** | **2,00** | **2,33** | **1** |
| V7 đạt lại 0,3612 và Task 3 vượt 0,4878, dưới 0,5023 | 2 / 2 / 2 | 2,00 | 2,00 | Bằng trung bình |
| Chỉ Task 3 vượt 0,5023 | 2 / 3 / 1 | 2,00 | 2,33 | 1 |

Vượt người đứng đầu ở Task 2 đồng thời đẩy hạng Task 2 của người đó từ 1 xuống 2. Mục tiêu hiển thị là 0,3631 trở lên. Khôi phục V7 giúp lấy lại hạng nhì Task 2 nếu điểm lặp lại và đối thủ giữ nguyên.
