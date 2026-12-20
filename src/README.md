# Ghi chú tiếp tục công việc ngày 21/12/2026

Theo [bảng public lúc 10:44 ngày 20/12](../results/BANG_XEP_HANG_3_TASK.md), nhóm đứng **1/9**, trung bình hạng **1,33**. Đề xuất dành khoảng **80% thời gian cho Task 1**. Nếu các hạng khác giữ nguyên, lên đầu Task 1 sẽ đưa hạng trung bình về 1,00.

| Task | Phiên bản trên cổng | Việc tiếp theo |
|---|---|---|
| 1 | V15 · 0,9180 · hạng 2 | Giữ [V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) làm mốc. Mục tiêu QWK hiển thị ít nhất 0,9287 để vượt 0,9286. |
| 2 | V15 · 0,3695 · hạng 1 | Nếu có lượt riêng và được phép nộp lại, khôi phục [V13 · 0,3718](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json). |
| 3 | V18b · 0,5282 · hạng 1 | Giữ [V18b](../results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json). Bản này hơn V16a 0,0030 sau khi chỉ sửa 17 nhận xét P1. |

## Bắt đầu từ đâu trong mã nguồn

1. **Task 1** · Đọc [phân tích V16 và V17](../docs/TASK1_SAU_V16.md) rồi đối chiếu [luật V15](experiments/task1_v15.py) với [bộ thử P1](probes/task1_recheck.py). Ưu tiên 6 bài chưa gọi được hàm và 3 bài có kết quả phụ thuộc cấu hình. Kiểm tra chữ ký hàm, giá trị khởi tạo biến đếm, ngày tháng và trường lồng. P1 sai thì không tính điểm các câu phụ thuộc.
2. **Đánh giá từng thay đổi** · Tách [kiểm thử giới hạn](probes/task1_limits.py) khỏi [kiểm tra lặp lại](probes/task1_repeat.py). So với V15 trên các họ lời giải độc lập có nhãn. Ghi QWK, MAE, số bài lệch từ 3 điểm và tỷ lệ khớp sáu chiều. V16 và V17 đều giảm điểm. Chưa có tệp Task 1 V18 đủ bằng chứng để nộp.
3. **Task 2 và 3** · [Task 2 V15](experiments/task2_v15.py) thêm hai nhãn vòng lặp nhưng Macro-F1 giảm 0,0023. Hướng tiếp theo là kiểm tra nhãn hàm và thuật toán bị gán thừa. Chỉ dùng đầu vào Task 2. Loại [lượt nộp nhầm](../docs/RA_SOAT_NOP_NHAM_TASK2.md) khỏi so sánh. Với [Task 3](experiments/task3_v18.py), giữ nhãn cố định khi đánh giá lời văn và chấm mù các cặp nhận xét P1.

## Kiểm tra trước khi dùng lượt

Chạy từ thư mục gốc để xem đường dẫn, kiểm tra các tệp đã lưu và đối chiếu lần thử V17. Các lệnh này không gửi bài.

```powershell
python -X utf8 -m src.handoff
python -X utf8 -m src.experiments.task1_after_v16 --check
```

Kiểm tra hạn mức thực tế trên cổng. Nếu cả nhóm dùng chung hai lượt và Task 1 có bản thử đủ bằng chứng, dành một lượt thử và một lượt khôi phục V15. Nếu chưa có bản thử, ưu tiên khôi phục Task 2 V13. Người học tự nộp đúng tệp `predictions.json` của từng task.

[Kế hoạch chi tiết](../docs/KE_HOACH_TOP_1.md) · [Bàn giao máy khác](../docs/BAN_GIAO_PC.md) · [Bảng chọn tệp](../results/NOP_BAI/README.md)
