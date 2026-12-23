# Rà soát bài đã nộp ngày 23/12/2026

**Mốc trước Hybrid.** Xem [kết quả mới và hướng thử](HYBRID_23_12.md) và [so sánh sáu tệp Claude](SO_SANH_CLAUDE.md). Phần sau phân tích ảnh trước hai lượt mới.

## 1. Vì sao từ hạng 1 xuống 4?

[Bảng tổng và chỉ số phụ](../results/BANG_XEP_HANG_3_TASK.md) cho thấy số người trên bảng tăng từ 9 lên 15. So với 10:44 ngày 20/12, điểm Task 1 và 2 giữ nguyên. Hạng của chúng đổi từ 2 và 1 thành 5 và 5. Task 3 V19 giảm từ 0,5282 của V18b xuống 0,5221. Ngay cả 0,5282 vẫn chỉ đứng thứ tư hôm nay. Hạng giảm chủ yếu vì các mốc cạnh tranh thay đổi.

| Task | Bài trên ảnh | SHA-256 đầu tệp | Bản tốt nhất đúng task | Đổi gì so với bản tốt nhất? |
|---|---|---|---|---|
| 1 | V15 · 0,9180 | `1a077c1536b8` | V15 · 0,9180 | Trùng 328 bài |
| 2 | V15 · 0,3695 | `78c05e4e3894` | V13 · 0,3718 | Thêm hai nhãn vòng lặp, Macro-F1 giảm 0,0023 và Micro-F1 giảm 0,0016 |
| 3 | V19 · 0,5221 | `9ae85e721106` | V18b · 0,5282 | Đổi sáu phản hồi P1 mức 2, giữ nguyên mọi tập nhãn |

Tên phiên bản dựa trên nhật ký và điểm trong ảnh. Mã băm xác nhận tệp cục bộ. [Lượt chọn nhầm tệp 0,3797](RA_SOAT_NOP_NHAM_TASK2.md) bị loại khỏi so sánh. Chỉ dùng thư mục `results/NOP_BAI/` của cấu trúc mới. Thư mục `NOP_BAI/` ở gốc máy cũ vẫn chứa các bản từ ngày 18/12.

## 2. Đích cần vượt

[Phép tính](../src/experiments/rank_23.py) giữ nguyên điểm của các nhóm khác và tính lại cả hạng của từng đối thủ bị vượt. Chỉ xét cải thiện từ ảnh đã cung cấp. Mỗi mốc cao hơn điểm đang hiển thị của đối thủ một đơn vị ở chữ số cuối. Thứ tự phá hòa chưa được công bố.

| Task 1 | Task 2 | Task 3 | Ba hạng | Trung bình | Hạng tổng theo kịch bản |
|---:|---:|---:|---|---:|---|
| 0,9180 | 0,3695 | 0,5221 | 5, 5, 4 | 4,67 | 4 hiện tại |
| 0,9180 | 0,3718 | 0,5282 | 5, 4, 4 | 4,33 | 4 |
| 0,9189 | 0,3718 | 0,5282 | 4, 4, 4 | 4,00 | 4 |
| 0,9315 | 0,3813 | 0,5679 | 3, 3, 3 | 3,00 | 3 hoặc 4 vì hòa tổng hạng 9 |
| 0,9345 | 0,3813 | 0,5679 | 2, 3, 3 | 2,67 | 3 |
| 0,9380 | 0,3813 | 0,5282 | 1, 3, 4 | 2,67 | 3 |
| 0,9345 | 0,3907 | 0,5893 | 2, 2, 2 | 2,00 | 1 |

Đây là các kịch bản, chưa phải dự báo điểm. Nếu chỉ cải thiện một task lên hạng nhất, tổng hạng tốt nhất của nhóm là 10. Nhóm thứ ba hiện có tổng 7 và chỉ mất tối đa một hạng. Vì vậy muốn vào top 3 cần cải thiện ít nhất hai task.

## 3. Vì sao chưa nên nộp các tệp thử sẵn có?

- **Task 1 V18** đổi một bài từ 10 xuống 9 vì ca biên. [Cận QWK](CAN_QWK.md) khoảng 0,92012, thấp hơn 0,9314 của hạng ba. Nếu điểm thật bài đó từ 6 trở lên, cận còn 0,918812, dưới ngưỡng làm tròn thành 0,9189. Chưa có điểm thật để biết điều kiện này có đúng.
- **Task 2 V16** bỏ hai trong 115 nhãn logic từ V13. Với Macro-F1 trung bình đều 10 nhãn, mức tăng tối đa khi bỏ m dự đoán khỏi p dự đoán của một nhãn là m / [10 × (2p − m)]. Tốt nhất là cả hai nhãn bỏ đều sai và các dự đoán còn lại hoàn hảo. Cộng cả biên làm tròn 0,00005 thì điểm dưới 0,37273. Hạng ba cần vượt 0,3812.
- **Task 2 V17 và V17b** được kiểm tra sau khi đọc đề đầy đủ. V17 gán thừa sáu nhãn mô phỏng ở nhánh biên dịch. V17b khắc phục nhưng giữ nguyên 328 bài public của V13. [Kết quả và cách chạy](DOI_CHIEU_DE_FULL.md).
- **Task 3 V20** đổi sáu phản hồi từ V18b. Nếu điểm là trung bình đều 328 điểm độc lập thuộc [0,1], cận trên là 0,52825 + 6/328 ≈ 0,54654. Ngay cả khi sáu bài đều đi từ 0 đến 1 vẫn dưới 0,5678. Cần thay đổi ít nhất 13 bài theo giả định lạc quan này. Công thức chi tiết của máy chấm chưa được cung cấp.

Cận bổ sung cho V18 giả sử QWK chuẩn, điểm từ 0 đến 10, MAE và QWK làm tròn gần nhất trên cùng 328 bài. Gọi x là điểm dự đoán cũ, y là điểm thật, μ là trung bình x. Mẫu số QWK trước khi đổi bằng tổng (x−μ)² cộng tổng (y−μ)². Dùng bất đẳng thức (y−μ)² ≥ (x−μ)² − 2|x−μ|·|y−x| và MAE để chặn dưới mẫu số. Đổi 10 xuống 9 làm sai số bình phương giảm 19−2y ở bài được đổi và mẫu số thay đổi 2·trung bình(y)−19. [Mã tính cận](../src/experiments/rank_23.py) không cần nhãn ẩn.

## 4. Những thử nghiệm đã chạy

### Task 2 · Chênh lệch giữa dữ liệu thật và mô phỏng

Tái tạo đúng 328 tập nhãn V13 ở cả hai bộ bằng chứng GCC 11 và 15. Dùng hồi quy logistic từ V16 với hai cách loại nhóm khi huấn luyện, theo chương trình gốc và theo dạng đề. Mỗi phép thử chỉ sửa một loại nhãn khi cả bốn đầu ra cùng vượt ngưỡng đề xuất và hai bộ luật đồng ý. Không dùng feedback, mức phản hồi hay tệp Task 3 làm đầu vào. Các mô hình dùng chung phần lớn dữ liệu nên không phải bốn phép thử độc lập.

| Thử nghiệm tách riêng | Macro-F1 thật GCC 11 / 15 | Macro-F1 mô phỏng GCC 11 / 15 | Số bài public sẽ đổi |
|---|---|---|---:|
| V13 | 0,77674 / 0,71340 | 0,65769 / 0,64170 | 0 |
| Thêm vòng lặp khi cả bốn điểm > 0,85 | 0,77544 / 0,71210 | 0,66060 / 0,64461 | 19 |
| Thêm lỗi hàm khi cả bốn điểm > 0,85 | 0,77674 / 0,71340 | 0,65855 / 0,64256 | 3 |
| Bỏ thuật toán khi cả bốn điểm < 0,30 | 0,74340 / 0,68007 | 0,69532 / 0,67933 | 12 |

V13 bỏ sót 61/84 nhãn vòng lặp và có 79 dương tính giả thuật toán trong 439 bài mô phỏng. Tuy nhiên, trên 32 mẫu thật, V13 đúng cả bốn nhãn thuật toán dương và không gán thừa nhãn này. Bỏ nhãn theo ngưỡng 0,30 loại đúng nhãn thừa ở 78 trong 79 lượt xóa mô phỏng nhưng làm mất cả hai nhãn bị xóa trên mẫu thật. Trong chín cấu hình quét, không có cấu hình tăng Macro-F1 trên mẫu thật. Không dùng mức tăng mô phỏng để quyết định nộp. Mẫu thật chỉ có hai dạng đề, từng được dùng phát triển luật.

### Task 3 · Kiểm tra nhóm chưa phát hiện lỗi

Chạy lại trong Bubblewrap 89 bài đơn public từ 9 điểm theo V15 và không gán nhãn lỗi ở V18b. Giữ nguyên hạt giống và bộ ca [paired_boundary](../src/probes/paired_boundary.py), dùng GCC 11 với -O0 và -O2. Trong 9.970 lượt chạy, 87 bài khớp tất cả ca theo bộ so sánh, hai bài trả kết quả đúng kèm lời nhắc nhập liệu ở cả hai cấu hình. Trong 78 phản hồi mức 1 thuộc nhóm này có 76 bài khớp hoàn toàn và hai bài có lời nhắc. Đây là phép kiểm tra hành vi, chưa chứng minh giảng viên đồng ý với văn bản. Không viết lại hàng loạt câu khen ở mức 1.

## 5. Thứ tự phát triển

1. **Task 2.** Khôi phục V13 nếu còn lượt. Nhắm vượt 0,3812. Để bổ sung lỗi vòng lặp, thử từng thay đổi cận trên bản tạm trong sandbox, đối chiếu ca thường, ca biên và đối chứng âm có cùng đầu ra sai do nguyên nhân khác. Chia theo chương trình gốc. Dừng nếu chỉ tăng trên mô phỏng hoặc làm giảm trên mẫu thật. Không tái dùng nhãn từ tệp Task 3.
2. **Task 1.** Giữ V15, ưu tiên giảm sai số tổng lớn. Trên mẫu, tám bài bị chặn P1 chiếm 127/144 đơn vị sai số bình phương. Đối soát quy ước biến đếm, chữ ký và trường lồng theo từng đề, giữ ràng buộc tiên quyết. Thử riêng ca biên vì tỷ lệ đúng 0,8049 thấp hơn 0,8780 của hạng đầu, chênh lệch ròng khoảng 24/328. Độ phức tạp đã ngang hạng đầu ở 0,8994. Không lặp mức trừ đồng loạt của V17. Đo QWK, MAE và tỷ lệ sai từ ba điểm trên nhóm chưa dùng chọn luật.
3. **Task 3.** Tách 124 bài nhiều câu mức 2 khỏi các bài đơn. Chấm mù theo từng tiêu chí trên mẫu có nhãn, đảo thứ tự và giữ nhãn cố định khi thử thay văn bản. Tách lỗi biên dịch, trường đọc sai, hàm chưa viết và hàm chưa đo được. Chỉ nêu triệu chứng được xác nhận. Không đưa lời giải ở mức 1–2. Tách đánh giá ngoại tuyến khỏi suy luận tự động.

## Tái lập

Chạy từ gốc kho. Lệnh đầu chỉ cần tệp kết quả. Các lệnh cuối cần [dữ liệu đã cấp](../data/README.md), Linux hoặc WSL, GCC, Bubblewrap trong PATH và môi trường Python theo [hướng dẫn](REPRODUCE.md).

```bash
python -m src.experiments.rank_23
python -m src.portable_results restore
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m src.experiments.label_audit_23
python -m src.experiments.rank_23 --boundaries
```

Lệnh restore chỉ phục hồi bộ nhớ đệm còn thiếu. Các lệnh phân tích in thống kê. Phiên bản public được giữ nguyên. [Đề bài](../data/debai.md) ghi giới hạn hai lượt/ngày/nhóm, kết quả chính thức dựa trên private. Không dùng lượt public để dò nhãn từng bài.
