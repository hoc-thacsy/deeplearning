# Task 2 · Lượt 2

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 2 V13 · Macro-F1 0,3718. Đổi 27/328 bài. SHA-256 bắt đầu bằng `60ddc56ae498`.

## Đã đổi gì và vì sao

- Mọi thay đổi của lượt 1 (20 bài).
- **Bỏ nhãn hàm khi P1 sai mà không văng lỗi (7 bài).** Bài mẫu: 0/3 bài kiểu này có nhãn hàm, còn 2/6 bài P1 văng lỗi có nhãn này. V3 và V6 có nhiều nhãn hàm hơn V13 (21 và 11 bài) và điểm thấp hơn, nhưng các bản đó còn khác ở nhãn khác.

## Kỳ vọng, rủi ro và quyết định

Chỉ nộp nếu lượt 1 tăng. Nếu lượt 1 giảm, dùng lượt này để nộp lại V13.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
