# Hỏi đáp dự kiến • 10 phút

[Hướng dẫn trình bày theo tiêu chí chấm](CACH_TRINH_BAY_VI.md). Phần trình bày chính có 12 slide, tổng 900 giây. Ghi chú trong mỗi slide nêu thời lượng và nội dung gợi ý. Dành khoảng hai phút cho mỗi chủ đề dưới đây.

## 1. LLM đóng góp gì khi luật đạt điểm cao hơn?

Khi giữ nguyên bằng chứng thực thi và tắt tín hiệu Qwen, Macro-F1 giảm từ 0,76340 còn 0,73795 trên 32 mẫu. Có 15 bài public đổi dự đoán. Chưa có điểm public của nhánh tắt LLM. Qwen giúp đề xuất nguyên nhân, còn bộ kiểm thử xác nhận triệu chứng quan sát được.

## 2. Vì sao fine-tune mà không chọn LoRA làm bộ chấm cuối?

LoRA cập nhật 4.408.074 tham số và đã được lưu, nạp lại, kiểm tra xác suất. Macro-F1 đạt 0,32516 trên bài thật khi chỉ học tổng hợp. Ghép nhãn theo phép hợp làm số lượt gán thừa tăng lên 41, phép giao làm số lượt bỏ sót tăng lên 18. Kết quả này chưa hỗ trợ thay V7.

## 3. Hai phát hiện về dữ liệu và chỉ số có chắc là lỗi hệ thống chấm?

Có thể kiểm chứng rằng nhãn trong đầu vào Task 3 mẫu trùng đáp án Task 2 ở 32/32 bài và biến mất ở public. Đây là nguy cơ rò rỉ nếu dùng sai trường. Trần 0,90 chỉ đúng với mẫu và quy ước tính cục bộ chia cho 10, không đủ thông tin kết luận máy chủ dùng cùng quy ước. Đề xuất chuẩn hóa lược đồ và công bố cách xử lý nhãn không có mẫu dương.

## 4. Vì sao V9 giúp lên hạng 1 và bằng chứng có đủ mạnh chưa?

V9 hơn V7 0,0019 Macro-F1 khi bỏ đúng hai nhãn nhập/xuất trên 328 bài. V9 cao hơn V8 0,0119 vì còn gỡ bốn nhãn hard-code. Mức 0,3631 vừa vượt mốc 0,3630, đưa trung bình ba hạng về 2,00 khi Task 3 còn đứng thứ ba. Hiện Task 3 đứng thứ tư, trung bình 2,33 bằng nhóm đầu. Task 1 V4 đạt 0,8991. Nộp lại Task 3 V6 giúp tăng từ 0,4611 lên 0,4802. Hạng thành phần vẫn giữ nguyên vì còn dưới 0,4878. Bảng public là tập phát triển. Ba ca tổng hợp cải thiện cùng một gốc nên cần đánh giá riêng trên private.

**Nếu giảng viên hỏi về Armstrong.** EX02 và Class03-Midterm-1 yêu cầu kiểm tra số có bằng tổng lũy thừa của các chữ số với số mũ là số chữ số hay không. 153 bằng 1³ + 5³ + 3³. Ca 1634 kiểm tra xem chương trình có thay đổi số mũ thành 4. Cải tiến V9 thuộc bài loại trùng, xem trang 12–13 của báo cáo.

## 5. Có thể dùng hệ thống chấm chính thức ngay không?

Bốn trong bảy bài mẫu bị bộ thử chặn P1 có điểm tham chiếu trên 1. Một lỗi tích hợp có thể làm mất nhiều điểm. Hệ thống nên hỗ trợ chẩn đoán, cung cấp bằng chứng cùng quyền phúc khảo. Tập private chưa phát hành. Không dùng điểm public để suy ra chất lượng trên sinh viên khác.
