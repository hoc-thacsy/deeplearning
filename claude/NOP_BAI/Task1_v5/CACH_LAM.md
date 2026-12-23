# Task 1 · V5

**Đã nộp lúc 14:44 ngày 23/12/2026: QWK 0,9276, MAE 0,7652. Kém V4 (0,9283), không dùng tiếp.**

Phần dưới là dự đoán trước khi nộp. Mô hình đoán 0,929 - 0,930, tức lạc quan khoảng 0,002. Cột logic giảm 5 lượt khớp, chủ yếu do luật nâng 3 thành 4. Hiệu chuẩn lại với điểm này cho thấy không luật nào trong ba luật chắc chắn hơn V4.

Nền: Claude V4 · QWK 0,9283. Đổi thêm 13/328 bài. SHA-256 bắt đầu bằng `c89425d19507`.

## Luật thêm vào

| Nhóm | Số bài | Điểm |
|---|---:|---|
| Đúng 60-80% ca thử, đề phải in kết quả đầy đủ, đang dưới 9 | 2 | 9 |
| Chạy được nhưng sai hết hoặc gần hết, đang 2 hoặc 3 | 11 | 2 thành 3; 3 thành 4 |

Đề Armstrong chỉ trả lời có hoặc không, nên đoán bừa cũng đúng nhiều ca. Vì vậy luật đầu không áp dụng cho đề này. Bài mẫu S208 đúng 61% và được 7.

## Bằng chứng

- Mô hình hiệu chuẩn, khi bị giấu điểm V4, đoán 0,9274 - 0,9280. Điểm thật là 0,9283.
- Các luật trên đều có lợi ở bốn phép đo: hai lần ước lượng (đủ điểm, và giấu V4), mỗi lần hai ngưỡng lọc.
- Đã thử và loại các luật không ổn định: nâng 9 thành 10, hạ nhóm đúng 10-40%, hạ bài văng lỗi, sửa nhóm không biên dịch.

## Kỳ vọng và rủi ro

- Ước tính khoảng 0,929 - 0,930. Khả năng vượt 0,9314 của hạng 3 khoảng 10-30% theo mô hình. **Rất khó đạt 0,9344.**
- Bài mẫu duy nhất thuộc nhóm "chạy được nhưng sai hết" là S216, được 7. Luật này không đụng tới bài đang 7.
- Luật chọn theo điểm public nên có thể kém hơn trên tập private.
- Nếu dưới 0,9283, nộp lại `Task1_v4`.

## Tái lập

`python claude/task1_v5.py`. Kiểm thử: `python -m unittest claude.test_task1_v5`. Hiệu chuẩn: `python claude/hieu_chuan2.py du 28 27` và `python claude/hieu_chuan2.py an_v4 28 27 V4C`, cần WSL và g++.
