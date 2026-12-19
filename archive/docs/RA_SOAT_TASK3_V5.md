# Task 3 giảm từ 0,4771 xuống 0,2835

**Cập nhật 14:35 ngày 18/12.** [V6 đã đạt 0,4802](../../results/NOP_BAI/README.md), vượt V4. Giữ V6. Phần dưới đây ghi lại đợt giảm điểm V4 → V5 trước đó.

| Bản Task 3 | Tệp | SHA-256 rút gọn | Điểm public |
|---|---|---|---:|
| V4 | `results/runs/v5/task3/predictions.json` | `0c832bd70ead` | 0,4771 |
| V5 | `results/runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V5_0.2835.json` | `ed65fa8d7737` | 0,2835 |

Mức giảm là 0,1936, tương đương 40,6%. Nếu điểm V4 lặp lại và các đối thủ giữ nguyên điểm trên ảnh, Task 3 vượt 0,3727 để lên hạng 3. Hạng trung bình của Trương Long khi đó là (2 + 3 + 3)/3 = 2,67. Người đang xếp thứ hai chuyển thành (3 + 2 + 4)/3 = 3,00. Hạng tổng dự kiến của Trương Long là 2.

## Đối chiếu trên 328 ID

| Mức | Chỉ đổi câu chữ | Chỉ đổi nhãn | Đổi cả hai | Giữ nguyên |
|---|---:|---:|---:|---:|
| Level 1 | 92 | 0 | 23 | 0 |
| Level 2 | 17 | 17 | 27 | 102 |
| Level 3 | 27 | 0 | 16 | 7 |
| Tổng | 136 | 17 | 66 | 109 |

**Thay đổi có phạm vi lớn nhất là câu chữ.** V5 viết lại 202 phản hồi, gồm toàn bộ 115 bài Level 1. Trong đó 70 bài giữ nhãn rỗng ở cả hai bản. Cả 70 cùng đổi từ “Bài làm của em đạt các ca đã thử. Em tiếp tục phát huy nhé!” (59 ký tự) sang “Tốt, bài làm của em đạt các ca đã kiểm tra.” (43 ký tự). V5 có tổng cộng 78 phản hồi dưới 50 ký tự, gồm 75 Level 1 và 3 Level 2, tất cả đều có tập nhãn rỗng. V4 có 0. Mốc 50 chỉ để mô tả độ dài. Tài liệu được cấp không quy định độ dài tối thiểu. Chưa thể khẳng định câu ngắn bị trừ điểm.

**V5 còn bỏ 103 lượt nhãn ở 83 bài.** Gồm 37 vòng lặp, 18 logic, 17 thuật toán, 14 hàm, 6 nhập/xuất, 6 hard-code, 3 style và 2 mảng/chuỗi. Có 6 bài chuyển sang tập nhãn rỗng. Ví dụ có trường hợp phản hồi vẫn nói lỗi chuyển đổi dữ liệu thành số nhưng V5 bỏ nhãn lỗi hàm. Không có nhãn thật của public để biết bao nhiêu lượt bị bỏ đúng hoặc sai.

**Giới hạn khi suy nguyên nhân.** Nếu điểm là trung bình đều trên 328 bài, mức giảm tương ứng khoảng 63,5 điểm cộng dồn. Giả sử toàn bộ chênh lệch chỉ đến từ 83 bài đổi nhãn thì mỗi bài đó phải mất trung bình 0,765 trên thang 0–1. Riêng 50 bài Level 3 dù cùng mất trọn điểm cũng chỉ làm trung bình giảm tối đa 0,1524. Nếu thử giả thuyết chỉ tính F1 tập nhãn trung bình từng bài, mức giảm tối đa có thể có với hai bộ dự đoán này là 0,16806. Đây là phép kiểm tra giả thuyết. Đề còn chấm lời phản hồi và mức độ tuân thủ. Không có công thức chi tiết hay điểm từng bài của máy chủ.

## Vì sao đánh giá trước chưa đủ

V5 thay cả tập nhãn lẫn lời phản hồi trong một lần. F1 nhãn và độ trùng từ trên 32 mẫu đều là chỉ số phụ. Bộ mẫu chỉ có 4 bài Level 1, trong khi public có 115. Quy tắc đã được thiết kế sau khi xem mẫu. Việc qua bộ lọc cục bộ không bảo đảm máy chủ đánh giá đúng mức hoặc chẩn đoán cao.

Hai tệp trên máy đều khớp SHA-256 đã ghi khi tạo, đủ và đúng thứ tự ID, hợp lệ về JSON và danh mục nhãn. Đã đối chiếu mức yêu cầu với tệp của lớp. Kiểm tra tự động không phát hiện lộ mã ở Level 1–2. Không có dữ liệu xác nhận hệ thống đổi cách chấm. Hai điểm dẫn đầu Task 3 trong hai ảnh vẫn là 0,5023 và 0,4878.

## Kiểm chứng tiếp theo

1. Lấy lại mốc bằng tệp V4 nguyên bản. Nếu cùng tệp cho kết quả khác đáng kể, kiểm tra lịch sử, trạng thái hoàn tất, số mẫu chấm thành công và hỏi giảng viên về thay đổi bộ chấm trước khi điều chỉnh mô hình.
2. Nếu V4 lặp lại mốc cũ, dùng V4 làm đối chứng. Khi có lượt dự phòng, chỉ thử một thay đổi có mục tiêu cụ thể, chẳng hạn rút gọn gợi ý lặp ở Level 3 nhưng giữ nguyên tất cả nhãn và toàn bộ Level 1–2. Không suy ra nhãn từng bài từ điểm tổng.

Chạy `py -3.12 -m archive.experiments.audit_task3_drop` để tạo [bảng kiểm tra](../../results/runs/task13/task3_drop.json). Chạy `py -3.10 -m unittest -q` để kiểm thử. Mã kiểm tra chỉ đọc tệp dự đoán và ghi thống kê cục bộ. Đã dùng OpenAI Codex để đối chiếu tệp, viết kiểm thử và lập báo cáo này.
