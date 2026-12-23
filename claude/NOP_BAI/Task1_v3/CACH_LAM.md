> **KHÔNG NỘP.** Đã có `Task1_v4`, chỉnh theo đủ chỉ số của lượt 0,9218.

# Task 1 · V3

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 1 V15 · QWK 0,9180. Đổi 30/328 bài. SHA-256 bắt đầu bằng `13f3696e5089`.

## Cách làm

1. **Chia bài theo kết quả chạy thử**, ví dụ đúng hết, đúng trên 60%, chạy được nhưng sai hết, P1 văng lỗi. Không chia theo mã bài.
2. **Ước lượng mức điểm giảng viên thường cho từng nhóm** bằng `hieu_chuan.py`. Dữ liệu gồm 32 bài mẫu và chỉ số tổng hợp (QWK, MAE, tỷ lệ khớp) của 9 lần nộp cũ.
3. **Kiểm định.** Giấu điểm ba lần nộp rồi dự đoán lại:

| Bản bị giấu | Điểm thật | Dự đoán | Khoảng 80% |
|---|---:|---:|---|
| V16 | 0,9168 | 0,9183 | 0,9169 - 0,9197 |
| V17 | 0,9123 | 0,9154 | 0,9091 - 0,9209 |
| Task1_moi_luot1 | 0,9218 | 0,9236 | 0,9166 - 0,9301 |

Dự đoán lạc quan khoảng 0,002 - 0,003. V16 nằm ngay dưới khoảng.

## Luật đã áp dụng

| Nhóm | Số bài | Điểm mới |
|---|---:|---|
| Đúng trên 2/3 ca thử, V15 cho dưới 9 | 10 | 9 |
| Đúng hết, V15 cho dưới 10 | 1 | 10 |
| Chạy được nhưng sai hết, V15 cho 2 hoặc 3 | 11 | 2 thành 3; 3 thành 5 |
| P1 sai, không văng lỗi, P2 có làm thật | 6 | 3, 4 hoặc 7 theo số câu đã làm |
| Bài nằm trọn trong chú thích | 2 | 9 thành 10; 0 thành 2 |

Ngưỡng là 2/3 vì bài mẫu S208 đúng 61% ca thử nhưng chỉ được 7.

## Kỳ vọng và rủi ro

- Ước tính 0,924 - 0,929 với đủ dữ liệu. Trừ phần lạc quan, kỳ vọng khoảng 0,925. **Khả năng đạt 0,9344 rất thấp.**
- Mức điểm nhóm được chỉnh bằng điểm public nên có nguy cơ khớp quá mức. Xếp hạng chính thức dùng tập private.
- Nhóm "chạy được nhưng sai hết" có độ bất định lớn nhất và không có bài mẫu tương ứng.
- Nếu dưới 0,9218, nộp lại `Task1_moi_luot1`.

## Tái lập

- Tạo tệp nộp: `python claude/task1_v3.py`. Luật là cố định, không cần chạy lại hiệu chuẩn.
- Kiểm thử: `python -m unittest claude.test_task1_v3`.
- Hiệu chuẩn: `python claude/hieu_chuan.py 58 28`. Kiểm định: `python claude/hieu_chuan.py 58 8 V16,V17,MOI1`. Hai lệnh này giới hạn theo thời gian nên số có thể lệch nhẹ giữa các máy.
- Không gọi LLM mới. Bản nền của Codex có dùng Qwen chạy cục bộ. Cần ghi cả hai công cụ trong báo cáo.
