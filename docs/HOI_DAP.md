# Hỏi đáp dự kiến trong 10 phút

## 1. Mô hình ngôn ngữ đóng vai trò gì?

Qwen2.5-Coder 1.5B đưa ra tín hiệu chẩn đoán bên cạnh kết quả chạy. Trong phép tắt và bật lại tín hiệu này của V7, số nhãn bỏ sót giảm từ 6 xuống 4. Cả hai cấu hình đều đúng toàn bộ nhãn ở 21/32 bài. Chưa có đối chứng ẩn cho riêng thành phần này ở các bản mới.

## 2. Tinh chỉnh mô hình nào và tại sao không chọn nó cho bản cuối?

Qwen2.5-Coder 0.5B với LoRA hạng 8 và đầu phân loại học trên 439 biến thể tổng hợp của 15 chương trình gốc. Theo nhật ký, Macro-F1 trên mẫu đạt 0,32516. Hệ thống kết hợp V7 đạt 0,76340 nhưng luật đã được phát triển trên mẫu. Không thể suy rộng kết quả này thành ưu thế chung của luật. Chưa có tệp trọng số LoRA ở bản sao hiện tại.

## 3. Phát hiện nào trong dữ liệu có thể kiểm chứng trực tiếp?

Ở 32/32 bài mẫu, trường nhãn đầu vào Task 3 khớp đáp án Task 2. Trên public trường này vắng mặt. Phép thử sao chép chỉ dùng để kiểm toán. Bộ dự đoán tự chẩn đoán nhãn từ đề và mã. Hai đề public cũng mất dấu so sánh ở ba khoảng số. 131 là số bài dùng hai đề này, chưa biết bao nhiêu bài thực sự bị ảnh hưởng khi chấm.

## 4. Vì sao dự đoán đúng hết vẫn chỉ đạt Macro-F1 bằng 0,9?

Theo bộ đo cục bộ, lớp ca biên không có mẫu dương và cũng không được dự đoán thì có F1 bằng 0. Chín lớp khác đạt 1. Điểm trung bình mười lớp bằng 0,9. Cần công bố số mẫu dương và cách xử lý mẫu số bằng 0. Chưa xác minh mã chấm của máy chủ.

## 5. Tại sao không cộng điểm các câu sau khi P1 sai?

Đề quy định P1 là điều kiện bắt buộc. Nhóm vẫn có thể kiểm thử các hàm sau độc lập để chẩn đoán. Tám bài mẫu bị chặn chiếm 127/144 tổng sai số bình phương. Thử hai giá trị khởi tạo biến đếm trên ba tệp không giúp bài nào chuyển từ sai sang đúng ở cả ba tệp. Cần thống nhất giao diện và kiểm tra thêm các trường bên trong.

## 6. Vì sao F1 nhãn phản hồi cao nhưng điểm public thấp?

F1 ở đây là trung bình theo bài trên 32 mẫu đã dùng phát triển. Điểm máy chủ đo 328 bài và còn xét mức trợ giúp cùng chất lượng chẩn đoán. Hai tập, đơn vị đo và mục tiêu khác nhau. V16a giữ nhãn V15b và bỏ 38 trích dẫn GCC, điểm public tăng 0,0054. Từ V16a, V18a giảm 0,0023 khi sửa 49 nhận xét biên dịch, còn V18b tăng 0,0030 khi chỉ sửa 17 nhận xét P1. Với V15b, đánh giá tự động đổi lựa chọn ở 58/70 cặp về chẩn đoán khi đảo thứ tự. Cần chấm mù độc lập.

## 7. Làm sao chứng minh hệ thống không chỉ ghi nhớ mẫu?

Hiện tại chưa thể chứng minh hoàn toàn. Bộ hồi quy được kiểm tra khi giữ riêng từng đề hoặc từng chương trình gốc. Tuy nhiên nhóm đã xem mẫu khi thiết kế luật. Bước tiếp theo là khóa cấu hình, gom bài tương tự rồi đánh giá trên đề chưa sử dụng.

## 8. Giải thích thời gian 65,13 giây và chi phí.

Đây là một lần tính lại ba tệp public từ phiên bản nền và bằng chứng đã lưu. Hai bước Task 2 mất 30,92 và 19,06 giây. Cả ba tệp khớp SHA-256 với mốc 07:00 ngày 20/12. Chưa gồm huấn luyện hoặc tạo toàn bộ bằng chứng từ đầu. Huấn luyện LoRA trước đây mất 393,7 giây. API dùng cho thí nghiệm cục bộ có chi phí 0 USD. Còn thiếu chi phí điện, công kiểm duyệt và chuẩn bị đề.

## 9. Có thể sử dụng ngay để cho điểm chính thức không?

Nên chạy thử song song với người chấm, tách môi trường thực thi, lưu chứng cứ và cho phép phúc khảo. Bất đồng P1, timeout, đề thiếu điều kiện hoặc dạng đề mới phải được giảng viên xem lại. Hạng public chưa xác định kết quả private.

## 10. Có thể trình diễn gì mà không tiết lộ bài sinh viên?

Dùng cặp dãy 31, 32, 31 và 0, 32, 0 ở slide 5. Hiển thị bộ số liệu [kiểm toán](KIEM_TOAN_DU_LIEU.md) và kết quả `python -m src.verify_submissions --current`. Khi trình chiếu, đóng các tệp chứa mã bài và dự đoán cá nhân.


## Câu hỏi dự phòng cho phần trao đổi

**Vì sao hai nhánh đều tăng điểm tổng hợp nhưng V12 lại giảm trên public?** V12 và V13 chỉ thêm một nhãn ở hai bài khác nhau so với V11. Dữ liệu tổng hợp quy ước nhãn theo phép tạo lỗi. Mỗi luật chỉ có bốn ca cải thiện từ một chương trình gốc. Khi bỏ gốc đó mức tăng biến mất. Một thay đổi giúp đầu ra đúng hơn chưa chứng minh được nhãn giảng viên chọn. V12 giảm 0,0006, V13 tăng 0,0053 so với V11.

**Vì sao giữ V13 làm mốc Task 2 khi bảng lúc 10:44 hiển thị V15?** V15 thêm hai nhãn vòng lặp, làm Macro-F1 giảm từ 0,3718 xuống 0,3695. Micro-F1 cũng giảm từ 0,4938 xuống 0,4922. Cổng tính lượt mới nhất. Nhóm đã loại lượt chọn nhầm tệp Task 3 khỏi so sánh vì cách tạo nhãn có dùng đầu vào riêng của Task 3.

**Có nên thay toàn bộ nhãn Task 3 bằng Task 2?** Hai nhánh bất đồng ở 68/328 bài public ở lượt 10:44, so với 66/328 khi dùng Task 2 V13. Trong tám bài mẫu bất đồng có nhãn, năm bài chỉ Task 2 đúng, một bài chỉ Task 3 đúng và hai bài đều sai. Đánh giá thêm độ khớp giữa câu phản hồi, nhãn và bằng chứng chạy trước khi đổi.

**Có thể kết luận mức 2 khó nhất không?** Cả 124 bài nhiều câu đều ở mức 2. Mức 1 và 3 chỉ có bài một câu. Cần chấm mù nhiều mức trên cùng bài để tách độ khó của đề khỏi độ khó của yêu cầu sư phạm.

## Câu hỏi bổ sung sau khi thử ba nhiệm vụ

**Vì sao chưa chuyển sang Task 1 V18?** V18 chỉ điều chỉnh điểm ca biên của một bài loại trùng. Trong 32 bài có nhãn, dạng này vắng mặt. Phần sai số lớn nhất của mẫu lại nằm ở câu đọc tệp P1. Nhóm ưu tiên làm rõ cách giảng viên khởi tạo biến đếm và đánh giá các trường bị thiếu.

**V16 lọc nhãn logic có tốt hơn V13 không?** Kết quả mô phỏng tăng nhẹ trên cả hai môi trường GCC nhưng mất ba nhãn đúng trong 13 lần xóa. Bộ lọc chưa tác động đến mẫu thật nào. Nhóm cần thử trên dữ liệu độc lập trước khi kết luận.

**Có thể quy mức giảm ở V19 cho việc đưa mã sửa không?** V19 đổi sáu lời mức 2 về P1, giữ nguyên nhãn. Điểm giảm từ 0,5282 xuống 0,5221. Điểm tổng chưa xác định được phản hồi hay tiêu chí gây giảm. Để kiểm tra, cần chấm riêng việc tuân thủ mức và độ chính xác của chẩn đoán.

**Vì sao V20 có mười đối chứng đạt mà vẫn chưa thể nói điểm tăng?** Đối chứng chỉ kiểm tra khả năng nhận diện hành vi chương trình. Không có bài loại trùng mức 3 trong mẫu thật. Cần chấm mù sáu cặp V18b và V20 để biết lời mới có giúp người học hơn hay không. [Chi tiết phép thử](TASK3_V20.md).
