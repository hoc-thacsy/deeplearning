# Task 1 · V6: bảng chính sách câu tiên quyết

**Đã nộp lúc 16:28 ngày 23/12/2026: QWK 0,9266, MAE 0,7927. Kém V4 (0,9283), không dùng tiếp.** Khác V4 đúng 3 bài. SHA-256 bắt đầu bằng `81abf0c0d0eb`. Mức điểm cho cổng mở chưa được xác nhận ngoài đề mẫu.

## Nguyên tắc

Đề ghi: "Nếu P1 (đọc file) sai thì các câu P2-P4 không được chấm". Nhãn mẫu cho thấy "sai" nghĩa là P1 làm chương trình sập, không phải đọc ra dữ liệu lệch.

- **Cổng đóng:** mọi cách gọi P1 đều văng lỗi, treo hoặc thiếu hàm.
- **Cổng mở:** ít nhất một cách gọi P1 chạy xong, kể cả khi dữ liệu sai hoặc rỗng.

| Cổng P1 | Phần làm sau P1 | Điểm | Bài mẫu chứng minh |
|---|---|---:|---|
| Đóng | Chưa đủ P2-P4 | 1 | S105, S113, S114 |
| Đóng | Đủ P2-P4 | 2 | S106, S107 |
| Mở | 1 câu, P2 đúng | 6 | S108 |
| Mở | 2 câu, P2 đúng | ít nhất 7 | S101 (8), S110 (7) |
| Mở | Đủ 3 câu | ít nhất 8 | S102, S104, S112 (9), S115 (10) |
| Mở | P2 hỏng, đang 1 điểm | 2 | Không có, giữ mức của V4 |

Ranh giới đóng/mở tách đúng 9/9 bài mẫu hỏng P1: nhóm đóng 1-2 điểm, nhóm mở 6-9 điểm.

## Kết quả

| | V4 | V6 |
|---|---:|---:|
| QWK 15 bài mẫu nhiều câu | 0,897 | 0,995 |
| QWK 32 bài mẫu | 0,928 | 0,977 |
| QWK public ước tính, 5 lần hiệu chuẩn | 0,926 - 0,928 | 0,926 - 0,928, kém V4 ở 4/5 lần |

**Số trên mẫu không phải bằng chứng độc lập:** bảng được viết sau khi xem chính 15 bài này, có ô chỉ dựa vào một bài. Cả 15 bài cùng một đề.

Tái lập: `python claude/task1_v6.py`. Kiểm thử: `python -m unittest claude.test_task1_v6`.
