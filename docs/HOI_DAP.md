# Hỏi đáp dự kiến • 10 phút

Phần trình bày chính có 12 slide, tổng 900 giây. Ghi chú trong mỗi slide nêu thời lượng và nội dung gợi ý. Dành khoảng hai phút cho mỗi chủ đề dưới đây.

## 1. LLM đóng góp gì khi luật đạt điểm cao hơn?

Khi giữ nguyên bằng chứng thực thi và tắt tín hiệu Qwen, Macro-F1 giảm từ 0,76340 còn 0,73795 trên 32 mẫu. Có 15 bài public đổi dự đoán. Chưa có điểm public của nhánh tắt LLM. Qwen giúp đề xuất nguyên nhân, còn bộ kiểm thử xác nhận triệu chứng quan sát được.

## 2. Vì sao fine-tune mà không chọn LoRA làm bộ chấm cuối?

LoRA cập nhật 4.408.074 tham số và đã được lưu, nạp lại, kiểm tra xác suất. Macro-F1 đạt 0,32516 trên bài thật khi chỉ học tổng hợp. Ghép nhãn theo phép hợp làm số lượt gán thừa tăng lên 41, phép giao làm số lượt bỏ sót tăng lên 18. Kết quả này chưa hỗ trợ thay V7.

## 3. Hai phát hiện về dữ liệu và chỉ số có chắc là lỗi hệ thống chấm?

Có thể kiểm chứng rằng nhãn trong đầu vào Task 3 mẫu trùng đáp án Task 2 ở 32/32 bài và biến mất ở public. Đây là nguy cơ rò rỉ nếu dùng sai trường. Trần 0,90 chỉ đúng với mẫu và quy ước tính cục bộ chia cho 10, không đủ thông tin kết luận máy chủ dùng cùng quy ước. Đề xuất chuẩn hóa lược đồ và công bố cách xử lý nhãn không có mẫu dương.

## 4. Vì sao chưa chọn V9 sau khi thấy điểm tăng?

Chỉ ba biến thể từ cùng một chương trình gốc cải thiện. Khi bỏ cả nhóm, điểm bằng nhau trên 398 bài. Các bài mẫu thật không có đề loại trùng. Cần thêm ca thật có nhãn thuộc dạng đề này để kết luận. V9 được lưu riêng để tránh nhầm với V7.

## 5. Có thể dùng hệ thống chấm chính thức ngay không?

Bốn trong bảy bài mẫu bị bộ thử chặn P1 có điểm tham chiếu trên 1. Một lỗi tích hợp có thể làm mất nhiều điểm. Hệ thống nên hỗ trợ chẩn đoán, cung cấp bằng chứng cùng quyền phúc khảo. Tập private chưa phát hành. Không dùng điểm public để suy ra chất lượng trên sinh viên khác.
