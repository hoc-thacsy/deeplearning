# Kịch bản thuyết trình 15 phút

Mở PowerPoint ở chế độ diễn giả để xem ghi chú. Dành 10 phút tiếp theo cho phần [hỏi đáp](HOI_DAP.md).

## 00:00 – 00:40  ·  1. Chấm bài C++ và phản hồi tiếng Việt

Một chương trình in thiếu một số. Lỗi nằm ở cách trình bày hay chương trình đã làm mất một phần tử? Nhóm dùng các cặp đầu vào để phân biệt hai giả thuyết. Ngày 23/12, hai bản Contrast cùng hạng 4/15 từng task. Task 2 đạt 0,3798, Micro-F1 0,5000. Task 3 đạt 0,5305. Task 1 dùng mốc V15. Nhánh Claude V4 đạt 0,9283. Chưa có ảnh tổng mới. Đây là điểm public. Chưa có điểm private.

## 00:40 – 01:40  ·  2. Bốn dạng đề chưa có mẫu gắn nhãn

Tập 32 bài thật chỉ có số Armstrong và danh sách tướng. Dữ liệu public mở rộng sang bốn dạng khác. Tỷ lệ 72,9% cho thấy một phép đo tốt trên mẫu có thể kém trên public. Điểm mẫu cũng lệch về hai đầu, chỉ có hai bài từ 3 đến 6 điểm. Chúng tôi kiểm tra khóa ghép giữa cả ba nhiệm vụ trước khi phân tích.

## 01:40 – 02:45  ·  3. Ba vấn đề có thể làm lệch đánh giá

Thứ nhất, nếu chép nhãn ở đầu vào Task 3 mẫu thì Micro-F1 của Task 2 đạt 1 mà chưa cần đọc mã. Trường này vắng ở cả 328 bài public. Nhóm loại nó khỏi suy luận. Thứ hai, phần mô tả hai đề mất dấu so sánh ở ba khoảng giá trị. Trường ràng buộc vẫn ghi đủ cận. Có 131 bài dùng hai đề đó, chưa biết bao nhiêu bài bị chấm sai. Thứ ba, nhìn vào biểu đồ bên phải. Cả 124 bài nhiều câu đều yêu cầu mức 2, chiếm 76,1% mức này. Để so sánh công bằng, cần chấm nhiều mức trên cùng một chương trình.

## 02:45 – 03:55  ·  4. Macro-F1 nhạy với lỗi hiếm trong 32 bài mẫu

Có 41 lượt nhãn trong 32 bài. Với cách tính F1 bằng 0 khi mẫu số bằng 0, nhãn ca biên vắng mặt khiến dự đoán đúng hết chỉ đạt Macro-F1 0,9. Giả lập xóa một lượt logic rồi lặp lại với lượt mảng duy nhất. Micro-F1 bằng nhau, nhưng mức giảm Macro-F1 là 0,00435 so với 0,10. Đây là phép đo theo mã cục bộ. Cần hỏi rõ quy ước máy chủ.

## 03:55 – 04:55  ·  5. Một ca chạy có thể phân biệt hai giả thuyết

Đây là ca tự tạo. Thay 31 bằng 0 nhưng giữ số giá trị phân biệt. Số đầu tiên vẫn đếm đúng số phần tử được in ra, nhưng số 0 đã mất. Có thể loại giả thuyết chỉ quên in số lượng. Lỗi thuộc dữ liệu hoặc logic, chưa biết chính xác nguyên nhân trong mã. Kiểm thử C++11 được chạy trong Bubblewrap, có giới hạn và không có mạng.

## 04:55 – 06:15  ·  6. Ba cách dùng mô hình ngôn ngữ

Hướng đầu dùng Mistral với cùng mẫu JSON, có hoặc không có hai ví dụ truy xuất. Chúng tôi chọn ví dụ ngoài phần dữ liệu đang đo. Hướng thứ hai đóng băng Qwen2.5-Coder 0.5B, gắn LoRA và đầu phân loại mười nhãn trên 439 bài tổng hợp. Hướng kết hợp dùng tín hiệu mô hình, các lần chạy độc lập và quy tắc từng đề. Khi câu đọc tệp sai, các câu phụ thuộc không được cộng điểm.

## 06:15 – 07:30  ·  7. Tín hiệu Qwen giúp giảm hai lượt bỏ sót

So theo cặp. Thêm ví dụ giúp Mistral tăng Macro-F1, đồng thời gây thêm nhãn thừa. Với luật V7, giữ bằng chứng chạy cố định, bật lại Qwen làm số bỏ sót giảm từ 6 xuống 4, số nhãn thừa vẫn là 10. Các kết quả này lấy từ nhật ký cũ. Ở V11, tách quy tắc nhập xuất và điều kiện. Quy tắc thứ nhất làm đổi một bài thật, quy tắc thứ hai chỉ cải thiện trên ba bài tổng hợp.

## 07:30 – 08:40  ·  8. V15 giảm sai số tổng trên 328 bài public

QWK phạt bình phương chênh lệch điểm và điều chỉnh theo phân phối kỳ vọng. Chúng tôi kiểm tra phần lời giải đã đúng bằng các cặp đầu vào có quan hệ biết trước. Ví dụ thêm bản sao sau lần xuất hiện đầu không được làm đổi kết quả loại trùng. V15 thay đổi đúng một điểm trên 20 bài, gồm 10 bài ghép tên và 10 bài loại trùng. Có 15 bài tăng và 5 bài giảm. Đổi cặp seed, 17 quyết định lặp lại. Độ khớp logic và ca biên đều giảm nhẹ. Độ phức tạp tăng từ 89,02% lên 89,94%. V16 và V17 đều giảm. Khi thử lại 110 bài đơn được V15 chấm từ 9 điểm, 92 bài khớp toàn bộ. V18 chỉ hạ điểm ca biên ở một bài bỏ số 0. Chưa có điểm public cho V18.

## 08:40 – 10:00  ·  9. Tám bài bị chặn chiếm 88,2% sai số bình phương

Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài qua P1 và 8 bài bị chặn. Hệ thống cho cả tám bài 1 điểm, năm bài có điểm tham chiếu cao hơn. Ba sai lệch lớn nhất là 5, 6 và 8. Thử khởi tạo biến đếm bằng 0 hoặc số dòng sẵn có trên ba tệp. Không bài nào chuyển từ sai sang đúng chỉ nhờ truyền sẵn số dòng. Ba bài vẫn gặp lỗi chuyển đổi số. Trên public, trong 21 bài qua P1, chỉ chín bài khớp đủ trường ở mọi cấu hình. Ba bài khác chỉ khớp khi truyền sẵn số dòng. Giảng viên cần xác nhận cách gọi hàm trước khi nhóm đổi luật.

## 10:00 – 11:05  ·  10. Thêm hai nhãn vòng lặp làm giảm điểm public

V12 và V13 xuất phát từ V11. Chỉ V13 tăng điểm, nhờ thêm một nhãn vòng lặp ở bài lọc trùng. Từ V13, nhóm thử riêng V14 với số Armstrong và V15 với hai lỗi vòng lặp. Hai lỗi ở V15 có bằng chứng chạy chương trình. Trên dữ liệu tổng hợp, Macro-F1 tăng 0,00566 nhờ bốn biến thể cùng gốc. Trên public, Macro-F1 giảm 0,0023 và Micro-F1 giảm 0,0016. Điểm 0,3797 từ lượt nộp nhầm tệp Task 3 đã được loại khỏi thí nghiệm. Hybrid bỏ hai nhãn thuật toán sau khi kiểm tra dãy lớn, đạt 0,3727. Hybrid 2 đạt 0,3676 và hạng 5/15. Sáu nhãn thuật toán dương tính mô phỏng đều ở bài Armstrong. Trong 36 đối chứng, cây nhận đúng 28 loại hành vi. Contrast thêm hai nhãn thuật toán ở bài chỉ loại trùng liền kề, đạt 0,3798. V16 xóa nhầm ba nhãn logic trong 13 lần lọc trên bài mô phỏng. V17b chỉ tin lỗi đầu tiên được hai bản GCC xác nhận hoặc một thay đổi cận sửa được cả 32 ca thử. Cách này sửa một nhãn mẫu và giữ nguyên toàn bộ dự đoán public của V13.

## 11:05 – 12:15  ·  11. Cùng một lỗi, ba mức trợ giúp

Hai dãy có cùng hai giá trị phân biệt nhưng vị trí lặp khác nhau. Đây là ví dụ minh họa tự tạo. Ở mức 1, chỉ cần nhắc người học kiểm tra lại. Mức 2 mô tả điều kiện làm lộ lỗi. Mức 3 đưa cách đối chiếu hai dãy để người học tự tìm ra nguyên nhân. V20 dùng kiểu đối chiếu này cho hai bài chỉ loại được số trùng liền kề. Bốn bài khác có dấu hiệu khác, ví dụ đếm đúng nhưng bỏ phần tử đầu. Cả sáu nhận xét thay đổi đều ở mức 3. Nhóm giữ nguyên mọi nhãn và không đưa mã sửa.

## 12:15 – 13:20  ·  12. Đổi lời nhận xét có thể làm điểm giảm

Hybrid 2 giữ nguyên lời và bỏ 12 nhãn logic. Điểm tăng 0,0008. Hybrid 3 đổi cả nhãn và lời về tên tệp cố định ở bốn bài. Điểm giảm 0,0107 còn 0,5198. Chưa xác định được phần nào làm giảm điểm. Khi có ví dụ truy xuất, Qwen và Mistral đều đổi lựa chọn khi đảo thứ tự trên hai mẫu chuyển chuỗi sang số. Contrast sửa ba lời mức 3 và đạt 0,5305, bằng Hybrid 2. V18a và V18b được thử riêng từ V16a. Ở V18b, nhóm sửa 17 lời về câu đọc tệp và đạt 0,5282. Khi cụ thể hóa thêm sáu lời ở V19, điểm giảm 0,0061. Người nộp xác nhận điểm tổng. Chưa biết câu nào bị trừ. V20 quay lại V18b và thử trên 31 chương trình loại trùng. Cả mười đối chứng đúng kỳ vọng, nhưng thiếu mẫu thật cho dạng này. Trong một đánh giá trước, khi đảo thứ tự hai phiên bản, Qwen đổi đánh giá sư phạm ở 52 trong 70 cặp. Vì vậy cần hai người chấm độc lập và đảo thứ tự trình bày.

## 13:20 – 14:15  ·  13. Tách chi phí huấn luyện và tái lập từ cache

Hai hàng đầu lấy từ nhật ký, hàng ba đo lại trên RTX 2060 6 GiB. Hai hàng cuối đo trên i5-14400. Tái lập bộ lúc 7 giờ cần kết quả có sẵn. Bộ tốt nhất V15, V13 và V18b đã được tính lại hai lần từ bản nền và cache trên WSL, mất 74,33 và 73,09 giây. Cả hai lần khớp cả ba mã băm. Riêng V20 được tạo từ V18b với 31 bài và 10 chương trình đối chứng. Ba lần chạy cho cùng mã băm, trung vị 9,44 giây. Chi phí API cho huấn luyện và suy luận cục bộ bằng 0, còn điện, công xây ca thử và kiểm duyệt chưa đo. Nạp lại LoRA gốc cho cả 3.600 xác suất khớp nhật ký ở độ chính xác float32. Với bài mới, cần tính thêm chi phí tạo bằng chứng.

## 14:15 – 15:00  ·  14. Giảng viên giữ quyền quyết định điểm

Nhóm đề xuất dùng kết quả để hỗ trợ giảng viên. Hai nhánh chẩn đoán khác nhau ở 68 trong 328 bài lúc 10 giờ 44 ngày 20/12. Sau Hybrid còn 64 bài. Sau Hybrid 2 còn 52 bài. Với Contrast là 54 bài. Nên duyệt các bất đồng và kiểm tra ngẫu nhiên cả những bài đồng thuận. Task 1 V16 và V17 đều giảm so với V15. Thử nghiệm tiếp theo cần kiểm tra giao diện đọc tệp và các trường dữ liệu lồng nhau. Nhóm chưa có điểm private. Xin cảm ơn thầy cô và các bạn. Nhóm xin chuyển sang phần trao đổi 10 phút.
