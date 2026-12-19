# Thẻ mô hình hỗ trợ chấm C++11
> Phiên bản public ngày 19/12/2026. Dùng cho giảng viên duyệt điểm, phát hiện lỗi và soạn phản hồi tiếng Việt trong phạm vi sáu dạng đề của học phần.

## Thành phần và kết quả đã ghi nhận

| Đầu ra | Phương pháp | Mẫu đã xem | Public |
|---|---|---|---|
| Điểm V11 | Kiểm thử và luật sáu chiều, có P1 | QWK 0,8375 | QWK 0,9146 |
| Nhãn V11 | GCC, tín hiệu Qwen và luật | Macro-F1 0,77674 | Macro-F1 0,3665 |
| Phản hồi V15b | Hồi quy logistic, lọc nhãn, mẫu câu | F1 nhãn 0,81458 | Điểm 0,5198 |

Điểm public đo trên 328 bài. F1 nhãn từng bài ở mẫu không đo chất lượng văn bản. Chưa có điểm private. Đầu vào gồm đề, mã C++ và mức 1–3 cho Task 3. Hệ thống tự tạo kết quả chạy, loại nhãn tham chiếu và phản hồi đích khỏi đầu vào suy luận.

## Dữ liệu và cấu hình

Nhóm dùng 32 bài có nhãn thuộc hai dạng đề để phát triển luật. Bộ chọn nhãn phản hồi học trên 32 bài thật và 439 biến thể của 15 chương trình gốc. Qwen2.5-Coder 1.5B chạy cục bộ, mã băm bắt đầu bằng d7372fd82851, seed 42. Mistral 7B và Qwen2.5-Coder 0.5B tinh chỉnh LoRA là các thí nghiệm so sánh. Bản LoRA chỉ học từ dữ liệu tổng hợp.

## Giới hạn và rủi ro

Bốn dạng đề chiếm 239/328 bài public chưa có mẫu thật gắn nhãn. Trên mẫu, 5/8 bài bị chặn P1 có điểm tham chiếu cao hơn dự đoán. Lỗi biên vắng mặt trong tập mẫu. Task 3 gán thừa 14 lượt nhãn. Bộ lọc cú pháp có thể để lọt lời giải mức thấp. Chưa kiểm chứng mức 4, ngôn ngữ khác hay đề mới.

## Quy trình sử dụng có giám sát

Chạy mã trong môi trường cách ly có giới hạn tài nguyên và không có mạng. Dừng khi thiếu cách ly. Chuyển bài có lỗi môi trường, mâu thuẫn P1 hoặc đề thiếu điều kiện cho giảng viên. Lưu bằng chứng và cho phép phúc khảo. Không dùng điểm tự động làm quyết định cuối hay suy luận gian lận. Chỉ giữ dữ liệu trong phạm vi lớp.

Dùng python -m src.replay_1201 --current với dữ liệu lớp và cache để tính lại ba tệp. Lệnh này không huấn luyện lại mô hình. Mã băm, cấu hình và cách cài đặt nằm trong kho riêng của nhóm, ở manifest.json và docs/REPRODUCE.md.
