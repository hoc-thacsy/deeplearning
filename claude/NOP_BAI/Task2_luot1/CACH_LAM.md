# Task 2 · Lượt 1

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 2 V13 · Macro-F1 0,3718. Đổi 20/328 bài. SHA-256 bắt đầu bằng `007563f0e5ed`.

## Đã đổi gì và vì sao

- **Bài một câu được 4/4 điểm logic (20 bài).** Chỉ giữ nhãn nhập/xuất khi điểm nhập/xuất bằng 0, nhãn style và nhãn edge case. Bỏ các nhãn lỗi còn lại.
  - Bài mẫu: cả 5 bài một câu có logic 4 đều không có nhãn logic, hàm, vòng lặp, mảng hay thuật toán.
  - Public: V8 đổi logic 10 bài (7 bài từ 3 lên 4), số lượt khớp logic tăng ròng 7. V11 đổi 19 bài (7 bài từ 3 lên 4), cũng tăng ròng 7. Điều này ủng hộ các điểm logic 4 nhưng không xác nhận từng bài.
  - V9 bỏ nhãn nhập/xuất ở 2 bài thuộc nhóm này và Macro-F1 tăng 0,0019.
- Điểm logic lấy từ Task 1 V15 do hệ thống tự dự đoán. Không dùng mức phản hồi hay feedback.

## Kỳ vọng, rủi ro và quyết định

Mức tăng chưa ước tính được vì không có nhãn public. Nếu giảng viên có gắn nhãn cho các bài này, nhãn mảng/chuỗi chịu ảnh hưởng nhiều nhất. Hạng 1 đang có 0,4040, nên không có cơ sở để hứa lượt này đủ lên hạng 1. Nếu điểm thấp hơn 0,3718, nộp lại V13.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
