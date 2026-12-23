# Task 1 · Các lượt Claude đã nộp ngày 23/12/2026

**Bản Task 1 tốt nhất hiện nay là [Claude V4 · 0,9283](../results/NOP_BAI/01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json), không còn là V15.** Hạng 4/15. "Claude V4" khác `Task1_V4` cũ (0,8991).

| Giờ | Bản | QWK | MAE | Biên dịch | I/O | Logic | Ca biên | Phức tạp | Chất lượng | Đổi so với V15 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20/12 | V15 (Codex) | 0,9180 | 0,8323 | 0,9085 | 0,8537 | 0,7652 | 0,8049 | 0,8994 | 0,9299 | 0 |
| 23/12 14:26 | Claude lượt 1 | 0,9218 | 0,8354 | 0,9085 | 0,8537 | 0,7561 | 0,8018 | 0,9024 | 0,9207 | 8 |
| 23/12 14:38 | **Claude V4** | **0,9283** | 0,7866 | 0,9116 | 0,8567 | 0,7866 | 0,8049 | 0,9085 | 0,9360 | 20 |
| 23/12 14:44 | Claude V5 | 0,9276 | 0,7652 | 0,9116 | 0,8598 | 0,7713 | 0,8079 | 0,9207 | 0,9360 | 33 |
| 23/12 16:28 | Claude V6 | 0,9266 | 0,7927 | 0,9116 | 0,8598 | 0,7896 | 0,8018 | 0,9085 | 0,9360 | 23 |

Nguồn: ảnh bảng xếp hạng do người nộp gửi. SHA-256 và giờ nộp trong [manifest](../results/NOP_BAI/03_DA_NOP/2026-12-23_Task1_Claude/manifest.json).

**V5 và V6 đều kém V4.** V6 đang là bản hiển thị trên bảng. Muốn quay lại 0,9283 thì nộp lại Claude V4.

**Chưa từng nộp:** `Task1_luot1`, `Task1_luot2`, `Task1_moi_luot2`, `Task1_v3`. Không dùng các tệp này.

## Luật của Claude V4

Mã: `claude/task1_v4.py`. Chi tiết: `claude/NOP_BAI/Task1_v4/CACH_LAM.md`.

- P1 không văng lỗi và làm đủ P2-P4: ít nhất 8. Hai bài bị V15 chặn ở 1 điểm thuộc nhóm này. Cột chất lượng mã tăng từ 305 lên 307 lượt khớp, đúng bằng hai bài đó, nên chặn cứng P1 là quá nghiêm với chúng.
- P1 sai và mới làm một hoặc hai câu: 2. Lượt 1 cho 4-6 và mất điểm.
- Bài một câu đúng trên 2/3 ca thử: ít nhất 9. Đúng hết: 10.

## Lưu ý khi làm tiếp

- Lấy Claude V4 làm nền cho Task 1. Các nhãn Task 2 và 3 không đổi theo.
- Hạng 1, 2, 3 đang có 0,9379, 0,9344, 0,9320 (ảnh sau 16:28). Hai nhóm đầu khớp 288 bài ở cột ca biên, Claude V4 khớp 264.
- Luật chỉnh theo điểm public có nguy cơ khớp quá mức với tập private.

## Thử LLM chấm trực tiếp (chưa dùng cho tệp nộp nào)

Mã: `claude/qwen_cham.py`, kiểm định: `claude/qwen_kiem_dinh.py`. Chấm 32 bài mẫu, nhiệt độ 0, seed 42.

| Cách chấm | QWK mẫu | Xếp đúng thứ tự ở nhóm P1 hỏng (9 bài) |
|---|---:|---:|
| Luật Claude V4 | 0,928 | 88% |
| Mistral 7B | 0,663 | 78% |
| Qwen2.5-Coder 1.5B | 0,645 | 56% |
| Mistral 7B, kèm 5 bài mẫu đã chấm | 0,541 | 69% |
| Qwen2.5-Coder 1.5B, kèm 5 bài mẫu đã chấm | 0,628 | 66% |

Cả hai mô hình kém luật nên chưa chấm tập public. Luật được chỉnh khi đã biết nhãn mẫu, nên số của V4 lạc quan.

## Thử Claude thương mại trên bài mẫu, có ghi chi phí (23/12/2026)

Mã: `claude/api_cham.py`, gọi qua Claude CLI 2.1.357. **Chỉ 32 bài mẫu, không gửi bài public nào.** Đã gửi: đề, mã bỏ chú thích, kết quả chạy; bản few-shot gửi thêm điểm của các bài mẫu khác. Không gửi mã bài, phản hồi hay tên tệp.

| Mô hình | Cách | Số bài | QWK | V4 trên cùng các bài | Token vào | Token ra | USD | Ước tính 328 bài, USD |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `claude-sonnet-5-6` | zero-shot | 32 | 0,627 | 0,928 | 75.136 | 19.436 | 0,39 | 4 |
| `claude-opus-5-6` | zero-shot | 32 | 0,618 | 0,928 | 74.997 | 12.373 | 0,65 | 7 |
| `claude-sonnet-5-6` | few-shot | 32 | 0,731 | 0,928 | 899.645 | 19.231 | 3,68 | 38 |
| `claude-opus-5-6` | few-shot | 19 | 0,802 | 0,926 | 534.416 | 5.182 | 4,25 | 73 |

**Tổng chi phí: 8,97 USD**, quy đổi theo giá API do CLI báo. Thực tế trừ vào hạn mức gói Max. Hai lượt few-shot vượt trần đặt trước 3 USD vì các lượt gọi song song: Opus dừng ở 19 bài, Sonnet vẫn xong 32 bài.

- Không cách nào vượt luật V4, nên không dùng để tạo tệp nộp.
- Few-shot không cho mô hình thấy điểm của chính bài đang chấm, nhưng ví dụ có cùng đề. Phần lớn đề public không có ví dụ, nên kết quả thật có thể thấp hơn.
- Luật V4 được chỉnh khi đã biết nhãn mẫu nên số của V4 lạc quan.
- Claude không cho cố định seed, nên chạy lại có thể lệch.
- Trước khi dùng API cho tập public hoặc private cần hỏi giảng viên về việc gửi mã sinh viên và dùng API lúc suy luận.

## Dò lỗi biên dịch và ca biên (không tạo tệp nộp)

- **Biên dịch:** 81 bài public không biên dịch hoặc không liên kết được. Thêm `#include` và `-fpermissive` chỉ cứu thêm 9 bài, hầu hết dở dang hoặc là bài nhiều câu. Mẫu S109 chỉ cần `-fpermissive` là qua nhưng nhãn vẫn 0. Không lập luật mới.
- **Mẫu S214** được 10 vì cả bài nằm trong chú thích, không phải do khác trình biên dịch. V4 đã có luật cho dạng này.
- **Ca biên:** S104 và S112 có logic 3 nhưng ca biên 2. Trên public, 27 bài đang có logic 4, ca biên 1; mô hình ước tính 62-76% nên là 2. Nâng tổng 9 thành 10 cho các bài này đổi QWK trong khoảng -0,0002 đến +0,0000 (nhóm 27 bài), nên không áp dụng.
- **15 luật cấp nhóm** thử bằng `claude/thu_luat_23_12.py` trên bốn lần hiệu chuẩn. Tốt nhất là hạ 1 điểm nhóm đúng 10-40% ca thử: +0,0001 đến +0,0008, nhỏ hơn mức lạc quan 0,002 - 0,003 của mô hình.
- **Kết luận:** giữ Claude V4 · 0,9283. Muốn tăng nữa phải phân biệt được các bài trong cùng nhóm.

## Nguyên tắc câu tiên quyết P1 (V6, đã nộp: 0,9266, kém V4)

Nhãn mẫu cho thấy P2-P4 chỉ bị bỏ khi P1 văng lỗi, treo hoặc thiếu ở **mọi** cách gọi. Nếu P1 chạy xong ở ít nhất một cách gọi, dù dữ liệu sai, các câu sau vẫn được chấm. Ranh giới này tách đúng 9/9 bài mẫu hỏng P1. Bảng điểm: `claude/NOP_BAI/Task1_v6/CACH_LAM.md`, mã: hàm `gate` trong `claude/task1_v6.py`.

V6 chỉ khác V4 ba bài public và giảm 0,0017 QWK, tổng lệch tăng 2. Mức "ít nhất 7-8 khi cổng mở" vì vậy chưa được xác nhận ngoài đề mẫu. Giữ V4 cho cả public lẫn luật mặc định. Đã loại luật "cổng mở, P2 hỏng thì 3 điểm" vì các lần hiệu chuẩn mâu thuẫn và không có bài mẫu.
