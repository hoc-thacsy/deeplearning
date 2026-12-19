# Kịch bản thuyết trình 15 phút

Mở PowerPoint ở chế độ diễn giả để xem ghi chú. Dành 10 phút tiếp theo cho phần [hỏi đáp](HOI_DAP.md).

## 00:00 – 00:40  ·  1. Chấm bài C++ và phản hồi tiếng Việt

Một chương trình in thiếu một số. Lỗi nằm ở cách trình bày, hay chương trình làm mất một phần tử? Nhóm dùng các cặp đầu vào để phân biệt hai giả thuyết, rồi kiểm tra tác động lên điểm, nhãn và lời gợi ý. Các điểm bên dưới là số liệu public theo ảnh ngày 19/12, chưa có kết quả private.

## 00:40 – 01:40  ·  2. Bốn dạng đề chưa có mẫu gắn nhãn

Tập 32 bài thật chỉ có số Armstrong và danh sách tướng. Dữ liệu public mở rộng sang bốn dạng khác. Tỷ lệ 72,9% cho thấy một phép đo tốt trên mẫu có thể kém trên public. Điểm mẫu cũng lệch về hai đầu, chỉ có hai bài từ 3 đến 6 điểm. Chúng tôi kiểm tra khóa ghép giữa cả ba nhiệm vụ trước khi phân tích.

## 01:40 – 02:45  ·  3. Đầu vào mẫu có thể làm lộ đáp án

Nhóm ghép Task 2 với Task 3 theo mã bài và so sánh các tập nhãn, bỏ qua thứ tự. Sao chép trường taxonomy_error trên mẫu sẽ đạt Micro-F1 bằng 1, dù không đọc chương trình. Bộ suy luận chỉ lấy các trường hợp lệ và dự đoán lại nhãn. Phát hiện thứ hai là ba khoảng số bị mất dấu so sánh. Số bài dùng hai đề đó là 131, chưa biết bao nhiêu bài bị chấm sai.

## 02:45 – 03:55  ·  4. Cùng bỏ sót một nhãn, tác động khác 23 lần

Có 41 lượt nhãn trong 32 bài. Với cách tính F1 bằng 0 khi mẫu số bằng 0, nhãn ca biên vắng mặt khiến dự đoán đúng hết chỉ đạt Macro-F1 0,9. Giả lập xóa một lượt logic rồi lặp lại với lượt mảng duy nhất. Micro-F1 bằng nhau, nhưng mức giảm Macro-F1 là 0,00435 so với 0,10. Đây là phép đo theo mã cục bộ. Cần hỏi rõ quy ước máy chủ.

## 03:55 – 04:55  ·  5. Một ca chạy có thể phân biệt hai giả thuyết

Đây là ca tự tạo. Thay 31 bằng 0 nhưng giữ số giá trị phân biệt. Số đầu tiên vẫn đếm đúng số phần tử được in ra, nhưng số 0 đã mất. Có thể loại giả thuyết chỉ quên in số lượng. Lỗi thuộc dữ liệu hoặc logic, chưa biết chính xác nguyên nhân trong mã. Kiểm thử C++11 được chạy trong Bubblewrap, có giới hạn và không có mạng.

## 04:55 – 06:15  ·  6. Ba cách dùng mô hình ngôn ngữ

Hướng đầu dùng Mistral với cùng mẫu JSON, có hoặc không có hai ví dụ truy xuất. Chúng tôi chọn ví dụ ngoài phần dữ liệu đang đo. Hướng thứ hai đóng băng Qwen Coder 0.5B, gắn LoRA và đầu phân loại mười nhãn trên 439 bài tổng hợp. Hướng kết hợp dùng tín hiệu mô hình, các lần chạy độc lập và quy tắc từng đề. Khi câu đọc tệp sai, các câu phụ thuộc không được cộng điểm.

## 06:15 – 07:30  ·  7. Tín hiệu Qwen giúp giảm hai lượt bỏ sót

So theo cặp. Thêm ví dụ giúp Mistral tăng Macro-F1, đồng thời gây thêm nhãn thừa. Với luật V7, giữ bằng chứng chạy cố định, bật lại Qwen làm số bỏ sót giảm từ 6 xuống 4, số nhãn thừa vẫn là 10. Các kết quả này lấy từ nhật ký cũ. Ở V11, tách quy tắc nhập xuất và điều kiện. Quy tắc thứ nhất làm đổi một bài thật, quy tắc thứ hai chỉ cải thiện trên ba bài tổng hợp.

## 07:30 – 08:40  ·  8. Độ lệch điểm giảm qua ba lần chấm public

QWK phạt bình phương chênh lệch điểm và điều chỉnh theo phân phối kỳ vọng. Chúng tôi kiểm tra phần lời giải đã đúng bằng các cặp đầu vào có quan hệ biết trước. Ví dụ thêm bản sao sau lần xuất hiện đầu không được làm đổi kết quả loại trùng. V11 đổi 25 bài, trong đó 19 tăng và 6 giảm. Không có đáp án từng bài public nên nhóm đọc đồng thời QWK, MAE và từng chiều.

## 08:40 – 10:00  ·  9. Tám bài bị chặn chiếm 88,2% sai số bình phương

Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài qua P1 và 8 bài bị chặn. Hệ thống cho cả tám bài 1 điểm, năm bài có điểm tham chiếu cao hơn. Ba sai lệch lớn nhất là 5, 6 và 8. Thử khởi tạo biến đếm bằng 0 hoặc số dòng sẵn có trên ba tệp. Không bài nào chuyển từ sai sang đúng chỉ nhờ truyền sẵn số dòng. Ba bài vẫn gặp lỗi chuyển đổi số. Cần kiểm tra đầy đủ các trường của P1. Giảng viên cần xem lại những bất đồng này.

## 10:00 – 11:05  ·  10. Bốn lượt bỏ sót đều ở bài Armstrong

Tập mẫu có hai dạng đề. Danh sách chỉ bị thừa nhãn ở hai lượt. Riêng Armstrong có bảy lượt gán thừa và bốn lượt bỏ sót. Vòng lặp dừng sớm và số mũ sai có thể in cùng kết quả. Hướng kiểm tra là thay số chữ số và thêm số có chữ số 0 ở giữa. Trên public, Macro-F1 của V11 là 0,3665, đứng đầu theo ảnh nhưng thấp hơn rất nhiều so với mẫu đã dùng phát triển.

## 11:05 – 12:15  ·  11. Cùng một lỗi, ba mức trợ giúp

Quay lại dãy 0, 32, 0. Đây là ví dụ tự tạo. Mức 1 chỉ nêu dấu hiệu. Mức 2 chỉ ra vị trí và nguyên nhân nhưng không đưa mã sửa. Mức 3 giúp người học truy vết. Bộ chọn nhãn được đánh giá bằng cách giữ riêng theo đề thật hoặc theo chương trình gốc tổng hợp. F1 nhãn tăng, nhưng không có công thức quy đổi sang điểm phản hồi.

## 12:15 – 13:20  ·  12. Đảo thứ tự làm thay đổi phần lớn lựa chọn

Trong 70 cặp có sửa nhận xét, Qwen2.5 7B đánh giá mù ở hai thứ tự. Chỉ có 12 cặp nhất quán về chẩn đoán và 18 cặp nhất quán về sư phạm, tính cả hòa. Khi chấm riêng từng văn bản, V15b cao hơn ở 7 bài, bằng ở 60 và thấp hơn ở 3. Trên máy chủ, điểm tăng 0,0084. Muốn kiểm tra tính hữu ích, cần hai giảng viên duyệt độc lập theo mức và mã nguyên nhân.

## 13:20 – 14:15  ·  13. Tách chi phí huấn luyện và tái lập từ cache

Ba hàng đầu là nhật ký của máy RTX 2060 6 GiB. Hàng cuối là lần tính lại trên máy i5-14400, có sẵn kết quả trước và các phiên bản nền. Chi phí API cho huấn luyện và suy luận cục bộ bằng 0, còn điện, công xây ca thử và kiểm duyệt chưa đo. Không có adapter LoRA gốc trong kho để xác nhận lại phép đo lịch sử. Với bài mới, cần tính thêm chi phí tạo bằng chứng.

## 14:15 – 15:00  ·  14. Giảng viên giữ quyền quyết định điểm

Nhóm đề xuất sử dụng hệ thống như một công cụ hỗ trợ. Ba tệp đã khớp mã băm khi tính lại từ cache. Điểm private chưa được công bố. Trước khi triển khai, cần tách tập kiểm định, kiểm tra giao diện đọc tệp và tổ chức chấm mù phản hồi. Xin cảm ơn thầy cô và các bạn. Nhóm xin chuyển sang phần trao đổi 10 phút.
