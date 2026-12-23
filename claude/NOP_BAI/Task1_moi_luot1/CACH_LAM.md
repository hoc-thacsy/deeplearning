# Task 1 · Bản mới · Lượt 1

**Đã nộp ngày 23/12/2026: QWK 0,9218** (người nộp báo), tăng 0,0038 so với V15. Bản tiếp theo là `Task1_v3`.

Nền: Task 1 V15 · QWK 0,9180. Đổi 8/328 bài. SHA-256 bắt đầu bằng `3902cf4de2f5`.

## Đã đổi gì và vì sao

- **P1 trả dữ liệu sai nhưng không văng lỗi, và P2 có làm thật (6 bài).** Điểm theo số câu P2-P4 đã làm: một câu 4, hai câu 6, ba câu 8.
  - Bằng chứng: 6 bài mẫu có P1 chạy thử không văng lỗi. Chỉ P2 được 6; P2 và P4 được 7; đủ ba câu được 9, 9, 9, 10. Ba trong sáu bài đã qua P1 theo V15, ba bài còn lại bị chặn.
  - Bài không viết P2, hoặc P2 không duyệt dữ liệu, giữ 1 điểm. Bản cũ nâng nhầm 9 bài loại này.
  - Bài văng lỗi ở P1 giữ nguyên. Trong 6 bài mẫu loại này, 5 bài được 1-2 điểm và S101 được 8, vốn đã được V15 chấm đúng.
- **Bài nằm trọn trong chú thích (2 bài).** Chấm phần mã bên trong như bài mẫu S214: 9 thành 10, 0 thành 2.

## Kỳ vọng, rủi ro và quyết định

| Số bài P1 đúng dự đoán | QWK ước tính |
|---:|---|
| 6/6 | 0,938 |
| 5/6 | 0,928 - 0,935 |
| 4/6 | 0,918 - 0,933 |
| 3/6 | 0,913 - 0,930 |
| 0/6 | 0,905 |

Phép tính coi bài đúng là được 6, 7 hoặc 9 điểm, bài sai là thật sự 1 điểm, các bài khác giữ nguyên. **Cần đúng ít nhất 5/6 bài mới có thể đạt 0,9344.** Đúng 5/6 cũng chỉ đạt ở một nửa số trường hợp.

Luật lệch với câu "P1 sai thì P2-P4 không được chấm" trong đề, nhưng ba bài mẫu bị chặn đều được giảng viên cho 6-9 điểm. Mức "chỉ P2" dựa trên đúng một bài mẫu.

Mức điểm lùi 1-2 điểm so với bài mẫu để giảm thiệt hại khi sai. Nếu kết quả dưới 0,9180, nộp lại V15.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/task1_moi.py`. Kiểm thử: `python -m unittest claude.test_task1_moi`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
