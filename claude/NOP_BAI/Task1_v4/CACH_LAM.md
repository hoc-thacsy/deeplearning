# Task 1 · V4

**Đã nộp lúc 14:38 ngày 23/12/2026: QWK 0,9283, MAE 0,7866, hạng 4/15.** Bản tiếp theo là `Task1_v5`.

Nền: Task 1 V15 · QWK 0,9180. Đổi 20/328 bài. SHA-256 bắt đầu bằng `3b0e95474453`.

## Điều rút ra từ lượt 0,9218

| Chỉ số | V15 | Lượt 0,9218 | Số lượt khớp |
|---|---:|---:|---|
| MAE | 0,8323 | 0,8354 | |
| Logic | 0,7652 | 0,7561 | 251 còn 248 |
| Ca biên | 0,8049 | 0,8018 | 264 còn 263 |
| Độ phức tạp | 0,8994 | 0,9024 | 295 lên 296 |
| Chất lượng mã | 0,9299 | 0,9207 | 305 còn 302 |

Lượt đó đổi cột chất lượng mã ở 7 bài và số khớp giảm 3, nên chỉ 2 bài đúng và 5 bài sai. Kết hợp với mức tăng QWK, khả năng cao nhất là bài làm đủ P2-P4 được nâng đúng, còn bài mới làm một hoặc hai câu bị nâng sai. Đây là suy luận, không phải nhãn thật.

## Luật

| Nhóm | Số bài | Điểm mới |
|---|---:|---|
| P1 không văng lỗi, làm đủ P2-P4, V15 cho dưới 8 | 4 | 8 |
| P1 sai, mới làm một hoặc hai câu trong P2-P4 | 4 | 2 |
| Đúng trên 2/3 ca thử, V15 cho dưới 9 | 10 | 9 |
| Đúng hết, V15 cho dưới 10 | 1 | 10 |
| Bài hoàn chỉnh nằm trong chú thích | 1 | 9 thành 10 |

So với V3, bỏ luật "chạy được nhưng sai hết" và luật chú thích dở dang.

## Kỳ vọng và rủi ro

- Mô hình ước tính 0,925 - 0,932, trung bình 0,927 - 0,929. Nó từng lạc quan 0,002 - 0,003, nên kỳ vọng khoảng 0,925. **Khó đạt 0,9344.**
- Hai bài mẫu làm một hoặc hai câu (S108 được 6, S110 được 7) trái với mức 2 điểm ở đây. Mức này theo chỉ số public, không theo mẫu.
- Luật được chọn trên chính các chỉ số public nên có thể kém hơn trên tập private.
- Nếu dưới 0,9218, nộp lại `Task1_moi_luot1`.

## Tái lập

- Tạo tệp nộp: `python claude/task1_v4.py`. Kiểm thử: `python -m unittest claude.test_task1_v4`.
- Hiệu chuẩn: `python claude/hieu_chuan.py 60 32`, giới hạn theo thời gian nên số có thể lệch nhẹ.
- Luật áp dụng tự động, không theo mã bài, không gọi LLM mới. Bản nền của Codex có dùng Qwen chạy cục bộ.
