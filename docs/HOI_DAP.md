# Hỏi đáp dự kiến trong 10 phút

## 1. Mô hình ngôn ngữ đóng vai trò gì?

Qwen2.5-Coder 1.5B đưa ra tín hiệu chẩn đoán bên cạnh kết quả chạy. Trong phép tắt và bật lại tín hiệu này của V7, số nhãn bỏ sót giảm từ 6 xuống 4. Cả hai cấu hình đều đúng toàn bộ nhãn ở 21/32 bài. Chưa có đối chứng ẩn cho riêng thành phần này ở V11.

## 2. Tinh chỉnh mô hình nào và tại sao không chọn nó cho bản cuối?

Qwen2.5-Coder 0.5B với LoRA hạng 8 và đầu phân loại học trên 439 biến thể tổng hợp của 15 chương trình gốc. Theo nhật ký, Macro-F1 trên mẫu đạt 0,32516. Hệ thống kết hợp V7 đạt 0,76340 nhưng luật đã được phát triển trên mẫu. Không thể suy rộng kết quả này thành ưu thế chung của luật. Chưa có tệp trọng số LoRA ở bản sao hiện tại.

## 3. Phát hiện nào trong dữ liệu có thể kiểm chứng trực tiếp?

Ở 32/32 bài mẫu, trường nhãn đầu vào Task 3 khớp đáp án Task 2. Trên public trường này vắng mặt. Phép thử sao chép chỉ dùng để kiểm toán. Bộ dự đoán tự chẩn đoán nhãn từ đề và mã. Hai đề public cũng mất dấu so sánh ở ba khoảng số. 131 là số bài dùng hai đề này, chưa biết bao nhiêu bài thực sự bị ảnh hưởng khi chấm.

## 4. Vì sao dự đoán đúng hết vẫn chỉ đạt Macro-F1 bằng 0,9?

Theo bộ đo cục bộ, lớp ca biên không có mẫu dương và cũng không được dự đoán thì có F1 bằng 0. Chín lớp khác đạt 1. Điểm trung bình mười lớp bằng 0,9. Cần công bố số mẫu dương và cách xử lý mẫu số bằng 0. Chưa xác minh mã chấm của máy chủ.

## 5. Tại sao không cộng điểm các câu sau khi P1 sai?

Đề quy định P1 là điều kiện bắt buộc. Nhóm vẫn có thể kiểm thử các hàm sau độc lập để chẩn đoán. Tám bài mẫu bị chặn chiếm 127/144 tổng sai số bình phương. Thử hai giá trị khởi tạo biến đếm trên ba tệp không giúp bài nào chuyển từ sai sang đúng ở cả ba tệp. Cần thống nhất giao diện và kiểm tra thêm các trường bên trong.

## 6. Vì sao F1 nhãn phản hồi cao nhưng điểm public thấp?

F1 ở đây là trung bình theo bài trên 32 mẫu đã dùng phát triển. Điểm máy chủ đo 328 bài và còn xét mức trợ giúp cùng chất lượng chẩn đoán. Hai tập, đơn vị đo và mục tiêu khác nhau. Với V15b, đánh giá tự động đổi lựa chọn ở 58/70 cặp về chẩn đoán khi đảo thứ tự. Cần chấm mù độc lập.

## 7. Làm sao chứng minh hệ thống không chỉ ghi nhớ mẫu?

Hiện tại chưa thể chứng minh hoàn toàn. Bộ hồi quy được kiểm tra khi giữ riêng từng đề hoặc từng chương trình gốc. Tuy nhiên nhóm đã xem mẫu khi thiết kế luật. Bước tiếp theo là khóa cấu hình, gom bài tương tự rồi đánh giá trên đề chưa sử dụng.

## 8. Giải thích thời gian 45,95 giây và chi phí.

Đây là một lần tính lại ba tệp public từ phiên bản nền và bằng chứng đã lưu. Phép đo gồm thử bổ sung của Task 2. Chưa gồm huấn luyện hoặc tạo toàn bộ bằng chứng từ đầu. Huấn luyện LoRA trước đây mất 393,7 giây. API dùng cho thí nghiệm cục bộ có chi phí 0 USD. Còn thiếu chi phí điện, công kiểm duyệt và chuẩn bị đề.

## 9. Có thể sử dụng ngay để cho điểm chính thức không?

Nên chạy thử song song với người chấm, tách môi trường thực thi, lưu chứng cứ và cho phép phúc khảo. Bất đồng P1, timeout, đề thiếu điều kiện hoặc dạng đề mới phải được giảng viên xem lại. Hạng public chưa xác định kết quả private.

## 10. Có thể trình diễn gì mà không tiết lộ bài sinh viên?

Dùng cặp dãy 31, 32, 31 và 0, 32, 0 ở slide 5. Hiển thị bộ số liệu [kiểm toán](KIEM_TOAN_DU_LIEU.md) và kết quả `python -m src.verify_submissions --current`. Khi trình chiếu, đóng các tệp chứa mã bài và dự đoán cá nhân.
