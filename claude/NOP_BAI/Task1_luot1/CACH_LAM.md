> **KHÔNG NỘP.** Bản này nâng điểm cả 9 bài chưa làm P2 đúng nghĩa. Dùng `Task1_moi_luot1` thay thế. Thư mục được giữ vì mã so sánh của Codex đang đọc nó.

# Task 1 · Lượt 1

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 1 V15 · QWK 0,9180. Đổi 17/328 bài. SHA-256 bắt đầu bằng `d218160db781`.

## Đã đổi gì và vì sao

- **P1 sai nhưng không văng lỗi (15 bài).** Hàm đọc tệp chạy xong rồi trả về dữ liệu sai. V15 chặn cứng ở 1 điểm. Bản này cho 5 điểm.
  - Bài mẫu: 3/3 bài kiểu này được 6, 7 và 9. Sáu bài P1 văng lỗi khi chạy thử được giữ nguyên, trong đó năm bài chỉ được 1-2 điểm và một bài (S101) được 8.
  - Public: từ V4 sang V6, một bài kiểu này bị hạ từ 6 xuống 1. Đó là bài duy nhất đổi cột chất lượng mã, và số lượt khớp cột này giảm từ 306 xuống 305.
- **Bài nằm trọn trong chú thích (2 bài).** Chấm phần mã bên trong như bài mẫu S214: 9 thành 10, 0 thành 2.

## Kỳ vọng, rủi ro và quyết định

QWK ước tính theo tỷ lệ bài P1 thật sự được khoảng 7 điểm: 25% là 0,913; 50% là 0,929; 75% là 0,945; 100% là 0,961. Nếu không bài nào đúng, điểm có thể xuống khoảng 0,897. Hạng 1 đang có 0,9379.

Luật này lệch với câu "P1 sai thì các câu sau không được chấm" trong đề. Bằng chứng chỉ gồm 4 bài.

**Sau khi có điểm, xem `exact_code_quality`** (V15 là 0,9299). Từ 0,963 trở lên thì nộp lượt 2. Thấp hơn nhưng QWK vẫn tăng thì giữ lượt 1. QWK giảm thì nộp lại V15.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
