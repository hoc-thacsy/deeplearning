> **KHÔNG NỘP.** Bản này nâng điểm cả 9 bài chưa làm P2 đúng nghĩa. Dùng `Task1_moi_luot2` thay thế. Thư mục được giữ vì mã so sánh của Codex đang đọc nó.

# Task 1 · Lượt 2

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 1 V15 · QWK 0,9180. Đổi 17/328 bài. SHA-256 bắt đầu bằng `ed97f0f16ff7`.

## Đã đổi gì và vì sao

- **P1 sai nhưng không văng lỗi (15 bài).** Hàm đọc tệp chạy xong rồi trả về dữ liệu sai. V15 chặn cứng ở 1 điểm. Bản này cho 7 điểm.
  - Bài mẫu: 3/3 bài kiểu này được 6, 7 và 9. Sáu bài P1 văng lỗi khi chạy thử được giữ nguyên, trong đó năm bài chỉ được 1-2 điểm và một bài (S101) được 8.
  - Public: từ V4 sang V6, một bài kiểu này bị hạ từ 6 xuống 1. Đó là bài duy nhất đổi cột chất lượng mã, và số lượt khớp cột này giảm từ 306 xuống 305.
- **Bài nằm trọn trong chú thích (2 bài).** Chấm phần mã bên trong như bài mẫu S214: 9 thành 10, 0 thành 2.

## Kỳ vọng, rủi ro và quyết định

Chỉ nộp khi lượt 1 có `exact_code_quality` từ 0,963 trở lên. Mức 7 chỉ hơn mức 5 khi khoảng 83% số bài P1 được chấm cao. Nếu chỉ 50% đúng, QWK ước tính là 0,918. Nếu không bài nào đúng, khoảng 0,870.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
