> **KHÔNG NỘP.** Lượt 1 đạt 0,9218, dưới ngưỡng 0,935 đã đặt. Dùng `Task1_v3`.

# Task 1 · Bản mới · Lượt 2

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 1 V15 · QWK 0,9180. Đổi 10/328 bài. SHA-256 bắt đầu bằng `608970ce58c1`.

## Đã đổi gì và vì sao

- **P1 trả dữ liệu sai nhưng không văng lỗi, và P2 có làm thật (6 bài).** Điểm theo số câu P2-P4 đã làm: một câu 6, hai câu 7, ba câu 9.
  - Bằng chứng: 6 bài mẫu có P1 chạy thử không văng lỗi. Chỉ P2 được 6; P2 và P4 được 7; đủ ba câu được 9, 9, 9, 10. Ba trong sáu bài đã qua P1 theo V15, ba bài còn lại bị chặn.
  - Bài không viết P2, hoặc P2 không duyệt dữ liệu, giữ 1 điểm. Bản cũ nâng nhầm 9 bài loại này.
  - Bài văng lỗi ở P1 giữ nguyên. Trong 6 bài mẫu loại này, 5 bài được 1-2 điểm và S101 được 8, vốn đã được V15 chấm đúng.
- **Bài nằm trọn trong chú thích (2 bài).** Chấm phần mã bên trong như bài mẫu S214: 9 thành 10, 0 thành 2.
- **Đã qua P1 và làm đủ P2-P4 nhưng V15 cho dưới 8 (2 bài).** Nâng lên 8.

## Kỳ vọng, rủi ro và quyết định

| Số bài P1 đúng dự đoán | QWK ước tính |
|---:|---|
| 6/6 | 0,939 |
| 5/6 | 0,928 - 0,935 |
| 4/6 | 0,917 - 0,930 |
| 3/6 | 0,910 - 0,926 |
| 0/6 | 0,897 |

Phép tính coi bài đúng là được 6, 7 hoặc 9 điểm, bài sai là thật sự 1 điểm, các bài khác giữ nguyên. **Cần đúng ít nhất 5/6 bài mới có thể đạt 0,9344.** Đúng 5/6 cũng chỉ đạt ở một nửa số trường hợp.

Luật lệch với câu "P1 sai thì P2-P4 không được chấm" trong đề, nhưng ba bài mẫu bị chặn đều được giảng viên cho 6-9 điểm. Mức "chỉ P2" dựa trên đúng một bài mẫu.

Bảng chưa tính 2 bài nâng lên 8. Chỉ nộp khi lượt 1 đạt từ khoảng 0,935. Lợi thêm chỉ khoảng 0,001, còn thiệt hại khi sai lớn hơn lượt 1.

## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/task1_moi.py`. Kiểm thử: `python -m unittest claude.test_task1_moi`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
