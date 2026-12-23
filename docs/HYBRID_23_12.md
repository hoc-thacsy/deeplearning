# Hai lượt Hybrid ngày 23/12/2026

> Mốc lịch sử. Task 3 Hybrid 2 sau đó đạt 0,5305, tăng 0,0008. [Hai lượt giảm điểm và tệp khôi phục](HYBRID_TIEP_THEO.md).

Người nộp xác nhận hai điểm public. Chưa có ảnh thứ hạng mới hoặc Micro-F1 mới. Mã băm xác minh tệp cục bộ trùng bản đã đề xuất. Giữ nguyên hai bản này khi so sánh đợt sau. [Nhật ký](../results/NOP_BAI/03_DA_NOP/2026-12-23_Hybrid/manifest.json) ghi hạng chưa biết.

| Tệp đã chấm | Điểm | So với tốt nhất cũ | So với ảnh trước Hybrid | Mốc vượt hạng 3 của task |
|---|---:|---:|---:|---:|
| [Task 1 V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | 0,9180 | Giữ nguyên | Giữ nguyên | 0,9315 (+0,0135) |
| [Task 2 Hybrid](../results/NOP_BAI/01_TOT_NHAT/Task2_Hybrid_0.3727/predictions.json) | 0,3727 | +0,0009 so với V13 | +0,0032 so với V15 | 0,3813 (+0,0086) |
| [Task 3 Hybrid](../results/NOP_BAI/01_TOT_NHAT/Task3_Hybrid_0.5297/predictions.json) | 0,5297 | +0,0015 so với V18b | +0,0076 so với V19 | 0,5679 (+0,0382) |

Các mốc dùng bốn chữ số thập phân trên [ảnh ngày 23/12](../results/BANG_XEP_HANG_3_TASK.md). Nếu các đối thủ giữ điểm, thứ hạng là 5, 4, 4. Trung bình từ 4,67 xuống 4,33, vẫn đứng 4/15. Không biết quy tắc phá hòa.

## Vì sao tăng ít?

- Task 2 chỉ bỏ hai nhãn thuật toán trong 29 dự đoán của một lớp. Với Macro-F1 chia đều 10 nhãn, mức tăng tối đa cho thao tác này là 2 / (10 × 56), khoảng 0,00357. Ngay cả trường hợp thuận lợi nhất cũng không đủ vượt 0,3812.
- Task 3 chỉ đổi 19 lời mức 1 và giữ nguyên mọi nhãn. Không thể suy ra bài nào được cộng hoặc trừ điểm từ chênh lệch tổng 0,0015. Cần tách thử nghiệm nhãn khỏi thử nghiệm văn bản.
- [Mã tính hạng](../src/experiments/rank_23.py) có xét các đối thủ bị đẩy xuống. Nếu đạt 0,9315 / 0,3813 / 0,5679 thì ba task đều đứng thứ ba, nhưng vẫn hòa tổng hạng với một đối thủ. Một kịch bản vào top 3 không hòa là 0,9345 / 0,3813 / 0,5679. Đây là kịch bản theo ảnh, không phải dự báo.

## Thử lại chẩn đoán Task 3

Hai bản Hybrid khác bộ nhãn ở 64/328 bài. Chỉ đưa dự đoán Task 2 vào bước Task 3. Không đọc phản hồi để chấm Task 1 hoặc 2. Thử giữ nguyên lời và không chấp nhận tập nhãn rỗng mới. Kiểm tra mức và dấu hiệu tiết lộ lời giải. Với 32 bài mẫu, dùng nhãn tham chiếu Task 2 sau suy luận để tính F1 nhãn trung bình theo bài, quy ước hai tập rỗng được 1. Bản mẫu dùng văn bản V16a và nhãn Task 3 cố định, thay đổi bộ bằng chứng của nhánh Task 2. Không có đề loại trùng trong mẫu nên bộ lọc Hybrid của Task 2 không kích hoạt.

| Cách kết hợp | F1 GCC 11 | F1 GCC 15 | Số bài mẫu giảm ở GCC 11 / 15 | Số bài public đổi |
|---|---:|---:|---:|---:|
| Giữ nhãn gốc | 0,81458 | 0,81458 | 0 / 0 | 0 |
| Chỉ bỏ logic khi phần còn lại khớp Task 2 | 0,83542 | 0,83542 | 0 / 0 | 12 |
| Bỏ một nhãn bất kỳ để khớp Task 2 | 0,83646 | 0,82708 | 1 / 2 | 25 |
| Chọn tập con không rỗng từ Task 2 | 0,83646 | 0,82708 | 1 / 2 | 28 |
| Thay cả bộ nếu qua kiểm tra văn bản | 0,83646 | 0,81667 | 1 / 3 | 52 |

**Hybrid 2 sau đó đạt 0,5305.** Nhóm chọn phương án chỉ bỏ logic vì cả hai bộ bằng chứng đều cải thiện trên hai bài mẫu và không làm giảm bài nào. Khớp chính xác tăng từ 18 lên 20/32. Bản này thay 9 bài mức 2 và 3 bài mức 3. Mã SHA-256 bắt đầu bằng `9cdec3f67e79`. Lợi ích chỉ đo trên mẫu đã xem, chưa có đánh giá sư phạm độc lập. Nếu máy chủ lấy trung bình đều của 328 điểm độc lập trong [0,1], cận trên sau khi đổi 12 bài là 0,52975 + 12/328 ≈ 0,56634, vẫn dưới hạng ba. Chưa xác nhận công thức này.

## Thứ tự phát triển

1. Task 1 cần vượt 0,9188 để lên hạng 4 riêng. Kiểm tra lỗi đọc trường lồng, hiệu ứng khởi tạo số dòng và ca biên có đối chứng. Chỉ xét điểm câu phụ thuộc khi P1 được xác nhận đạt. Không cộng đồng loạt 4–6 điểm.
2. Task 2 cần thay đổi có ích ở nhiều nhóm lỗi. Đánh giá nhãn hiếm theo từng dạng đề và giữ riêng các chương trình gốc khi chia tập mô phỏng. Chưa có bằng chứng để nộp bản xóa hàng loạt nhãn ở các bài được dự đoán logic 4.
3. Task 3 cần tăng chất lượng chẩn đoán và giữ câu chữ nhất quán với nhãn. Không dùng 0,83542 làm ước tính điểm chấm Task 3. Cần kiểm tra riêng các phát biểu sai về nguyên nhân và mức tiết lộ trên dữ liệu phát triển.

## Tái lập

Sau khi chuẩn bị dữ liệu lớp và [môi trường](REPRODUCE.md), chạy từ gốc dự án.

```bash
python -m src.replay_hybrid --check
python -m src.replay_hybrid
python -m src.experiments.task3_hybrid2
```

Lệnh đầu chỉ xác minh tệp. Lệnh thứ hai dựng bộ đã chấm từ các bản nền, cache và kiểm thử trong WSL/Linux, không cần thư mục Claude. Lệnh cuối sinh [báo cáo cục bộ](../results/runs/experiments/task3_hybrid2/report.json) và bản thử trong `results/runs/experiments/task3_hybrid2/`. Không tự nộp bài.
