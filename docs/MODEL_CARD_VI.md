# Thẻ mô hình hỗ trợ chấm C++11
> Hệ thống đề xuất điểm, phân loại lỗi và soạn nhận xét tiếng Việt cho sáu dạng bài của học phần. Giảng viên duyệt kết quả và quyết định điểm cuối.

## Bộ tham chiếu tái lập từ dữ liệu và kết quả đã lưu

| Đầu ra | Phương pháp | 32 mẫu | 328 bài public |
|---|---|---|---|
| Điểm V15 | GCC, luật sáu chiều, kiểm tra P1, Qwen | QWK 0,8375 | QWK 0,9180 |
| Nhãn Contrast | Hybrid và kiểm thử lọc trùng | V13 đạt 0,77674 | Macro-F1 0,3798 |
| Gợi ý Contrast | Sửa 3 lời mức 3 từ Hybrid 2 | F1 nhãn 0,83542 | Điểm 0,5305 |

Task 1 Claude V4 đạt 0,9283 ngoài bộ này. Mốc cũ là Task 2 V13 (0,3718), Task 3 V18b (0,5282) và Hybrid (0,5297). Trước Hybrid, V19 đạt 0,5221. V20 chưa có điểm public. Chưa có điểm private.

## Đầu vào, dữ liệu và cấu hình

Hệ thống nhận đề và mã C++11, thêm mức 1–3 cho phản hồi. Loại nhãn có sẵn và văn bản đáp án khỏi đầu vào suy luận. Kiểm thử cách ly bằng Bubblewrap hoặc Docker. Nếu câu tiên quyết P1 không đạt, các câu phụ thuộc nhận 0 điểm.

Nhóm phát triển luật trên 32 bài có nhãn. Bộ chọn nhãn phản hồi học từ 32 bài này và 439 biến thể của 15 chương trình gốc. Qwen2.5-Coder 1.5B và Qwen2.5 7B chạy cục bộ, seed 42, nhiệt độ 0. Mistral 7B và Qwen2.5-Coder 0.5B tinh chỉnh LoRA trên dữ liệu tổng hợp là các đối chứng. Nạp lại LoRA trên RTX 2060 cho 3.600 xác suất khớp nhật ký. Trọng số lưu ngoài Git.

## Rủi ro và điều kiện sử dụng

Bốn dạng đề chiếm 239/328 bài public vắng trên mẫu. Có 5/8 bài mẫu bị chặn P1 có điểm tham chiếu cao hơn 1. Task 2 và 3 bất đồng ở 54/328 bài public. Loại Task 2 Hybrid 2 (0,3676) và Task 3 Hybrid 3 (0,5198), cùng hạng 5/15. Contrast cùng hạng 4/15 ở hai task. Mẫu thiếu bài lọc trùng. Chưa kiểm chứng mức 4 hay đề mới.

Giảng viên cần duyệt bất đồng P1, đề có cận chưa rõ, lỗi môi trường và dấu hiệu lộ lời giải mức 1–2. Dừng chạy khi thiếu cách ly. Lưu bằng chứng trong phạm vi lớp và cho phép phúc khảo. Không tự động quyết định điểm cuối hay suy đoán gian lận.

Dùng python -m src.replay_hybrid để tái lập bộ public từ bản nền và cache. Dùng python -m src.handoff để xác minh tệp. Xem phạm vi và giới hạn tại docs/REPRODUCE.md.
