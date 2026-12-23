# Bài nộp của Claude trên nền bài Codex · 23/12/2026

Mỗi thư mục trong `NOP_BAI/` có `predictions.json` để nộp và `CACH_LAM.md` giải thích cách làm.

| Task | Lượt 1 | Lượt 2 | Bản khôi phục nếu giảm |
|---|---|---|---|
| 1 | `Task1_v4` · 0,9283, tốt nhất | `Task1_v5` · 0,9276, kém hơn | `Task1_v4` · 0,9283 |
| 2 | `Task2_luot1` | `Task2_luot2` | V13 · 0,3718 |
| 3 | `Task3_luot1` | `Task3_luot2` | V18b · 0,5282 |

Nộp lượt 1 trước, xem điểm rồi mới quyết định lượt 2. Bản khôi phục nằm trong `results/NOP_BAI/01_TOT_NHAT/`.

`Task1_luot1`, `Task1_luot2` , `Task1_moi_luot2` và `Task1_v3`: không nộp.

Tạo lại: `python claude/build.py`, `python claude/task1_moi.py`, `python claude/task1_v3.py`, `python claude/task1_v4.py`, `python claude/task1_v5.py`, rồi `python claude/make_docs.py`. Kiểm thử: `python -m unittest claude.test_build claude.test_task1_moi claude.test_task1_v3 claude.test_task1_v4 claude.test_task1_v5`.
Hai phép thử `compile_probe.py` và `struct_probe.py` chỉ biên dịch trong WSL, không chạy mã sinh viên.

`Task1_v6`: bảng chính sách câu tiên quyết, đã nộp 0,9266, kém V4. Tạo bằng `python claude/task1_v6.py`.
