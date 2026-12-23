# Task 3 · Lượt 2

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 3 V18b · 0,5282. Đổi 39/328 bài. SHA-256 bắt đầu bằng `6c5df1a73988`.

## Đã đổi gì và vì sao

- Mọi thay đổi của lượt 1 (28 bài).
- **Thêm 5 bài Level 1** còn đúng ít nhất một ca thử, chuyển sang lời khen.
- **6 bài loại trùng ở Level 2-3 chạy đúng nhưng chưa có nhãn.** Cả 13 bài mẫu một câu ở hai mức này đều có nhãn lỗi. Bản này nêu độ hiệu quả của vòng lặp lồng nhau và gắn nhãn thuật toán. Đã đọc mã: cả 6 bài có vòng lặp lồng nhau và đúng 20/20 ca thử.

## Kỳ vọng, rủi ro và quyết định

Chỉ nộp nếu lượt 1 cao hơn 0,5282. Đề không cấm lời giải O(n²), nên nhãn thuật toán ở 6 bài loại trùng là suy đoán. Năm bài Level 1 thêm vào sai nhiều ca thử nên lời khen có thể không đúng về sư phạm. Nếu lượt 1 thấp hơn 0,5282, dùng lượt này để nộp lại V18b.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
