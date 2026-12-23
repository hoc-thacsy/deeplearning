# Task 3 · Lượt 1

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 3 V18b · 0,5282. Đổi 28/328 bài. SHA-256 bắt đầu bằng `63a23792b461`.

## Đã đổi gì và vì sao

- **Bài một câu, Level 1, làm khá tốt (28 bài).** Điều kiện là Task 1 cho từ 8 điểm, hoặc đúng từ 60% ca thử. Bỏ nhãn lỗi và chuyển sang lời khen.
  - Bài mẫu: cả 4 bài Level 1 được 10 điểm và được khen, 3/4 không có nhãn. Mọi bài một câu ở Level 2, 3 đều có nhãn lỗi.
  - Mức phản hồi là đầu vào hợp lệ của Task 3.
- **Mọi phản hồi dài từ 50 ký tự.** V5 rút 70 lời khen từ 59 xuống 43 ký tự và điểm giảm từ 0,4771 xuống 0,2835. V5 còn đổi nhãn 83 bài, nên câu ngắn chỉ là một giả thuyết. Ngưỡng 50 là biện pháp phòng ngừa.

## Kỳ vọng, rủi ro và quyết định

Mỗi bài chiếm 1/328, tức khoảng 0,003. 28 bài đổi được tối đa khoảng 0,085, và chỉ khi mọi bài đang bị 0 điểm rồi được trọn điểm. Mức tăng thật chưa ước tính được vì không biết điểm từng bài, và bài đổi sai sẽ mất điểm. Hạng 1 đang có 0,5998, cao hơn V18b 0,0716. Bằng chứng Level 1 chỉ có 4 bài mẫu.

Rủi ro: một số bài thật ra còn sai vài ca thử. Lời khen vì vậy chỉ nói bài đạt yêu cầu chính.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
