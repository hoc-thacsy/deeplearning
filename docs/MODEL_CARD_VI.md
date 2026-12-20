# Thẻ mô hình hỗ trợ chấm C++11
> Bộ V15 / V13 / V16a, ngày 20/12/2026 lúc 07:00. Giảng viên có thể dùng kết quả để duyệt điểm, rà lỗi và soạn nhận xét cho sáu dạng đề của học phần.

## Thành phần và kết quả

| Đầu ra | Phương pháp | 32 mẫu | 328 bài public |
|---|---|---|---|
| Điểm V15 | GCC, luật sáu chiều, kiểm tra P1, Qwen | QWK 0,8375 | QWK 0,9180 |
| Nhãn V13 | GCC, Qwen, đối chứng vòng lặp | Macro-F1 0,77674 | Macro-F1 0,3718 |
| Gợi ý V16a | Hồi quy logistic, mẫu câu, lọc trích dẫn GCC | F1 nhãn theo bài 0,81458 | Điểm 0,5252 |

V15 có MAE public 0,8323. V13 có Micro-F1 public 0,4938. V16a bỏ 38 trích dẫn GCC ở mức 2. F1 nhãn chỉ đo phần chẩn đoán. Nhóm đã dùng dữ liệu mẫu và điểm public để chọn phiên bản. Chưa có kết quả private độc lập.

## Đầu vào, dữ liệu và cấu hình

Hệ thống nhận đề và mã C++11, thêm mức 1–3 cho phản hồi. Loại nhãn có sẵn và văn bản đáp án khỏi đầu vào suy luận. Kiểm thử tự động trong Bubblewrap. Khi P1 bị xác định sai, các câu phụ thuộc không được tính điểm.

Nhóm phát triển luật trên 32 bài có nhãn. Bộ chọn nhãn phản hồi học từ 32 bài này và 439 biến thể của 15 chương trình gốc. Qwen2.5-Coder 1.5B và Qwen2.5 7B chạy cục bộ, seed 42, nhiệt độ 0. Mistral 7B và Qwen2.5-Coder 0.5B tinh chỉnh LoRA trên dữ liệu tổng hợp là các đối chứng. Kho thiếu bộ trọng số LoRA lịch sử.

## Rủi ro và điều kiện sử dụng

Bốn dạng đề chiếm 239/328 bài public vắng trên mẫu. Có 5/8 bài mẫu bị chặn P1 có điểm tham chiếu cao hơn 1. Hai nhánh chẩn đoán khác nhau ở 66/328 bài public. Cả 124 bài nhiều câu chỉ yêu cầu mức 2. Chưa kiểm chứng mức 4, đề mới hay ngôn ngữ khác.

Giảng viên cần duyệt bất đồng P1, đề thiếu cận, lỗi môi trường và dấu hiệu lộ lời giải mức 1–2. Dừng chạy khi thiếu cách ly. Lưu bằng chứng trong phạm vi lớp và cho phép phúc khảo. Không tự động quyết định điểm cuối hay suy đoán gian lận.

Lệnh python -m src.replay_1201 --current kiểm tra lại ba tệp bằng dữ liệu lớp và cache. Cấu hình, mã băm và giới hạn tái lập có trong docs/REPRODUCE.md và manifest.json.
