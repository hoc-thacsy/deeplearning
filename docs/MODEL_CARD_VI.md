# Thẻ mô hình hỗ trợ chấm C++11
> Bảng public lúc 10:44 ngày 20/12/2026. Hệ thống hỗ trợ giảng viên duyệt điểm, phân loại lỗi và soạn nhận xét cho sáu dạng đề của học phần.

## Thành phần và kết quả

| Đầu ra | Phương pháp | 32 mẫu | 328 bài public |
|---|---|---|---|
| Điểm V15 | GCC, luật sáu chiều, kiểm tra P1, Qwen | QWK 0,8375 | QWK 0,9180 |
| Nhãn V15 | GCC, Qwen, đối chứng vòng lặp | Macro-F1 0,77674 | Macro-F1 0,3695 |
| Gợi ý V18b | Hồi quy logistic, mẫu câu, chẩn đoán P1 | F1 nhãn theo bài 0,81458 | Điểm 0,5282 |

Task 1 có MAE 0,8323. Task 2 có Micro-F1 0,4922. V13 từng đạt 0,3718 Macro-F1 và 0,4938 Micro-F1. Task 3 V18b chỉ sửa 17 nhận xét P1 so với V16a. Nhóm đã dùng public để chọn phiên bản. Chưa có kết quả private.

## Đầu vào, dữ liệu và cấu hình

Hệ thống nhận đề và mã C++11, thêm mức 1–3 cho phản hồi. Loại nhãn có sẵn và văn bản đáp án khỏi đầu vào suy luận. Kiểm thử cách ly bằng Bubblewrap hoặc Docker. Khi P1 bị xác định sai, các câu phụ thuộc không được tính điểm.

Nhóm phát triển luật trên 32 bài có nhãn. Bộ chọn nhãn phản hồi học từ 32 bài này và 439 biến thể của 15 chương trình gốc. Qwen2.5-Coder 1.5B và Qwen2.5 7B chạy cục bộ, seed 42, nhiệt độ 0. Mistral 7B và Qwen2.5-Coder 0.5B tinh chỉnh LoRA trên dữ liệu tổng hợp là các đối chứng. Kho thiếu bộ trọng số LoRA lịch sử.

## Rủi ro và điều kiện sử dụng

Bốn dạng đề chiếm 239/328 bài public vắng trên mẫu. Có 5/8 bài mẫu bị chặn P1 có điểm tham chiếu cao hơn 1. Hai nhánh chẩn đoán khác nhau ở 68/328 bài public. Cả 124 bài nhiều câu chỉ yêu cầu mức 2. Chưa kiểm chứng mức 4, đề mới hay ngôn ngữ khác.

Giảng viên cần duyệt bất đồng P1, đề thiếu cận, lỗi môi trường và dấu hiệu lộ lời giải mức 1–2. Dừng chạy khi thiếu cách ly. Lưu bằng chứng trong phạm vi lớp và cho phép phúc khảo. Không tự động quyết định điểm cuối hay suy đoán gian lận.

Chạy python -m src.handoff để kiểm tra các tệp đã lưu. Xem cách tái lập từng giai đoạn và giới hạn của dữ liệu trong docs/REPRODUCE.md.
