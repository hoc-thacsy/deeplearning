# Chấm bài C++ bằng mô hình ngôn ngữ và kiểm thử
> Trương Long  /  Học phần Large Language Model  /  18.12.2026

Hệ thống hiện đứng thứ 2/7 trên bảng public ngày 18/12/2026. Hai nhóm đầu cùng đạt hạng trung bình 2,33. Task 2 V9 dẫn đầu với Macro-F1 0,3631, hơn điểm kế tiếp 0,0001. Hạng chính thức sẽ do tập private quyết định.

## Câu hỏi nghiên cứu
Khi chương trình chỉ in số 0, nó quên in số lượng phần tử hay đã vô tình bỏ mọi phần tử bằng 0? Đồ án khảo sát cách dùng kiểm thử để phân biệt các nguyên nhân mà một đầu ra đơn lẻ chưa giải thích được. Hệ thống nhận đề bài và mã C++11, kết hợp nhận định của LLM với kết quả chạy trong môi trường cách ly.

| Nhiệm vụ | Bản trên bảng tổng | Điểm public | Hạng |
|---|---|---|---:|
| Chấm sáu chiều rubric | V4 | QWK 0,8991 | 2 |
| Phân loại mười loại lỗi | V9 | Macro-F1 0,3631 | 1 |
| Phản hồi tiếng Việt | V6 | Điểm 0,4802 | 4 |

## Kết quả chính
Lúc 17:08, nộp lại Task 3 V6 giúp lấy lại 0,0191 điểm so với V7. Cả hai điểm đều dưới 0,4878 nên hạng trung bình vẫn là (2 + 1 + 4) / 3 = 2,33. Nhóm đầu đạt (1 + 5 + 1) / 3 = 2,33. Đề bài chưa nêu cách phá hòa. Nếu các điểm khác giữ nguyên, vượt 0,4878 ở Task 3 sẽ đưa hạng trung bình về 2,00.

Trên 32 bài mẫu, Mistral tăng Macro-F1 từ 0,07872 lên 0,16410 khi truy xuất ví dụ. Qwen 0.5B fine-tune bằng LoRA đạt 0,32516. Hệ thống kết hợp luật, Qwen 1.5B và kiểm thử đạt 0,76340. Việc dùng chính các mẫu này để phát triển luật khiến kết quả thiên lệch. Bốn trong sáu dạng đề public chưa có mẫu thật được gán nhãn.

---
# Dữ liệu mẫu chỉ bao phủ hai dạng đề
> 239 trong 328 bài public thuộc bốn dạng đề vắng hoàn toàn ở tập mẫu.

Mỗi mã bài liên kết ba bản ghi JSON với một tệp C++. Chương trình kiểm tra tính duy nhất của ID, đối chiếu đề và đường dẫn giữa ba task, sau đó kiểm tra tên nhãn và miền giá trị rubric. Tất cả 32 tổng điểm mẫu đều bằng tổng sáu chiều. Điểm trung bình là 5,34 và trung vị là 7. Có 12/32 bài đạt 0–2 điểm, 18/32 bài đạt 7–10 điểm, chỉ 2/32 bài ở khoảng 3–6.

| Dạng bài | Mẫu có nhãn | Public | Đặc trưng cần kiểm tra |
|---|---:|---:|---|
| Số Armstrong | 17 | 58 | Chữ số, lũy thừa |
| Danh sách tướng | 15 | 31 | Tệp CSV, con trỏ |
| Ghép tên | 0 | 73 | Tiền tố, thứ tự từ điển |
| Loại trùng | 0 | 73 | Đếm, bảo toàn thứ tự |
| Cây tìm kiếm | 0 | 43 | Thứ tự, thao tác xóa |
| Danh sách trận đánh | 0 | 50 | Dữ liệu lồng, lọc nút |

## Chất lượng đầu vào
Trung vị độ dài mã là 56 dòng trên mẫu và 44 dòng trên public. Có hai tệp public trống, hai tệp chỉ còn chú thích sau bước làm sạch và một bản sao dư của mã không rỗng. Không thấy mã không rỗng giống hệt giữa hai tập sau khi chuẩn hóa cách đọc văn bản. Trùng mã không đủ để kết luận sao chép.

## Dấu so sánh bị thiếu ở hai đề public
Tìm cận số, tên biến và cận số chỉ cách nhau bằng khoảng trắng trong công thức. Có ba khoảng bị thiếu dấu so sánh ở 2/6 đề public, ứng với 58 bài Armstrong và 73 bài loại trùng (131/328, tức 39,9%). Bản Armstrong mẫu ghi đủ 1 ≤ n ≤ 10⁹, bản public chỉ còn ba thành phần rời. Đây là số bài dùng đề bị lỗi, chưa đo được tác động lên điểm. Nên lưu cận và tính bao hàm trong trường riêng, kiểm tra công thức sau khi xuất JSON và đối chiếu đề gốc.

## Hệ quả cho thiết kế thử nghiệm
Cả 360 bản ghi Task 2 đều không có log biên dịch hay báo cáo test hữu dụng. Nhóm tự sinh bằng chứng trong môi trường cách ly. Với 72,9% bài public thuộc dạng chưa có nhãn mẫu, việc chia ngẫu nhiên 32 bài không thể đo đủ khả năng chuyển dạng đề. Cần bổ sung đánh giá giữ riêng từng đề và công bố độ phủ theo dạng.

---
# Ngăn rò rỉ nhãn giữa ba nhiệm vụ
> Tập mẫu chứa sẵn câu trả lời của Task 2 trong đầu vào Task 3 ở cả 32 bài.

## Nhãn xuất hiện trong đầu vào mẫu
Ghép bản ghi bằng ID rồi so tập nhãn sau khi loại ảnh hưởng của thứ tự. Trên mẫu, trường taxonomy_error trong input Task 3 trùng khớp toàn bộ output Task 2. Trên public, trường này không tồn tại. Một chương trình vô tình truyền nguyên đầu vào Task 3 vào mô hình dùng chung sẽ có thông tin đặc quyền khi đánh giá mẫu.

| Phép kiểm | Mẫu | Public |
|---|---:|---:|
| Có nhãn lỗi trong đầu vào Task 3 | 32/32 | 0/328 |
| Tập nhãn bằng đáp án Task 2 | 32/32 | Không có nhãn thật |
| Chỉ dùng tệp mức để ghép ID public | Không áp dụng | 328/328 khớp |

Nếu sao chép trường này trên mẫu, tỷ lệ đúng toàn tập nhãn sẽ là 100% và Micro-F1 là 1,00, dù chưa đọc một dòng C++. Đây là đối chứng để phát hiện rò rỉ. Không dùng trường này để tạo dự đoán.

## Cách khắc phục và kiểm tra
Tách bước tạo đặc trưng khỏi đánh giá. Task 1–2 chỉ dùng mã, đề, tín hiệu từ công cụ và LLM. Task 3 được cấp thêm mức yêu cầu sau khi chấm hai task đầu. Phản hồi thật chỉ dùng ở bước so sánh. Nên phát hành mẫu cùng lược đồ với public, đưa nhãn hướng dẫn vào tệp tham chiếu riêng và kiểm tra danh sách trường đầu vào bằng kiểm thử tự động.

Tệp mức chứa 700 ID. Có 328 ID khớp với public, 372 ID nằm ngoài tập đang xét. Không tự sinh dự đoán cho phần dư và không suy diễn chúng là tập riêng tư. Tất cả 328 mức đều khớp JSON Task 3.

---
# Một lỗi hiếm có thể làm đổi kết luận
> Với quy ước tính điểm cục bộ, dự đoán trùng toàn bộ nhãn mẫu chỉ đạt Macro-F1 0,90.

## Độ nhạy với tần suất nhãn
Trong 32 bài có 4 bài không nhãn, 16 bài một nhãn, 11 bài hai nhãn và một bài ba nhãn. Tổng cộng có 41 lượt nhãn. Không có ca dương cho edge case. Hàm đánh giá cục bộ chia tổng F1 cho 10 và gán 0 khi mẫu số bằng 0.

| Nhãn | Dương | Nhãn | Dương |
|---|---:|---|---:|
| Logic | 12 | Hàm | 5 |
| Biên dịch | 6 | Thuật toán | 4 |
| Vòng lặp | 6 | Hard-code | 3 |
| Nhập/xuất | 2 | Style | 2 |
| Mảng/chuỗi | 1 | Edge case | 0 |

Với mỗi nhãn, F1 bằng 2TP / (2TP + FP + FN). Bắt đầu từ dự đoán đúng toàn bộ, lần lượt bỏ một nhãn đúng. Bỏ một ca mảng/chuỗi làm Macro-F1 giảm từ 0,90000 xuống 0,80000. Bỏ một ca logic chỉ làm giảm xuống 0,89565. Cả hai đều có Micro-F1 0,98765. Mức phạt theo Macro-F1 chênh khoảng 23 lần.

## Đề xuất báo cáo song song
Giữ Macro-F1 theo đề để so sánh. Bổ sung số mẫu dương, Micro-F1, FP/FN và Macro-F1 trên các nhãn có mẫu dương, với danh sách nhãn cố định trước khi xem dự đoán. Tách các nhãn không có mẫu dương và công bố số lần gán thừa. Với cách tính trên chín nhãn có mẫu dương, đối chứng hoàn hảo đạt 1,00. Chưa có mã bộ chấm máy chủ để xác nhận họ xử lý trường hợp mẫu số bằng 0 thế nào.

---
# Từ mã nguồn đến bằng chứng chấm
> Một kết quả chạy sai chỉ xác nhận triệu chứng. Muốn gán nguyên nhân cần kiểm tra thêm.

## Tự động hóa và cách ly
Bước đầu giữ bản gốc để biên dịch bằng GCC theo C++11, đồng thời tạo bản bỏ chú thích cho mô hình. Bài một câu được liên kết và chạy qua stdin/stdout. Bài nhiều câu được kiểm cú pháp và ghép bộ gọi hàm riêng. Bubblewrap cô lập tiến trình, tắt mạng và áp giới hạn CPU, bộ nhớ cùng kích thước đầu ra. Chương trình không tự chuyển sang chạy mã sinh viên ngoài môi trường cách ly.

| Nguồn | Quan sát | Giới hạn |
|---|---|---|
| GCC và cảnh báo | Cú pháp, chữ ký, kiểu | Cảnh báo có thể vô hại |
| Chạy đối chứng | Giá trị, thứ tự, số lượng | Chỉ bao phủ ca đã chạy |
| UBSan | Chỉ số, tràn số, thiếu return | Có thể làm đổi hành vi |
| Qwen cục bộ | Rubric, nguyên nhân gợi ý | Có thể đoán sai ý định |

## Điều kiện tiên quyết
Với bài nhiều câu, P1 đọc tệp. Hệ thống so số lượng, tên, thứ tự và các trường chi tiết. Khi P1 bị xác định sai, điểm các câu phụ thuộc bị chặn và tổng tối đa là 1. Để tìm nguyên nhân, bộ kiểm tra vẫn có thể gọi riêng P2–P4 bằng dữ liệu giả lập. Kết quả đó chỉ hỗ trợ chẩn đoán. Khi P1 đạt, trọng số P1–P4 là 1, 4, 2, 3. Hàm thiếu nhận 0. Với hàm đã viết nhưng sai, V2 dùng mức điểm thành phần 65%, giảm xuống tối đa 15% khi lỗi chạy hoặc quá giờ. Tổng được làm tròn rồi ánh xạ sang sáu chiều theo bảng trong evidence.py. Đây là quy ước ước lượng của nhóm. Khi không gọi được giao diện, trạng thái chưa rõ phải được ghi riêng.

## Tái lập
Tệp trung gian có khóa theo nội dung hoặc phiên bản. Lệnh tái lập dự đoán tính lại ba đầu ra từ các quan sát, kiểm tra toàn bộ ID, tổng điểm và SHA-256. Không lấy tệp dự đoán đã chấm làm đầu vào của bộ sinh ba bản tốt nhất.

---
# Hướng thứ nhất • Prompting cục bộ
> Hai ví dụ gần nhất tăng độ phủ lỗi của Mistral, đồng thời làm tăng số nhãn gán thừa.

## Hai loại lời nhắc
Qwen2.5-Coder 1.5B nhận mô tả đề và mã đã làm sạch. Đầu ra JSON gồm sáu điểm và một nguyên nhân chính. Khi có dấu hiệu mơ hồ, lượt thứ hai nhận thêm tóm tắt quan sát và chọn một nguyên nhân trong danh sách phù hợp với dạng đề. Tín hiệu này được kết hợp với ca chạy trong cấu hình đang dùng.

Thí nghiệm riêng trên Mistral 7B đưa ra mười quyết định nhị phân. Lời nhắc gồm tối đa 1.800 ký tự đề, 3.500 ký tự mã, tóm tắt bằng chứng và định nghĩa nhãn. Đầu ra bị ràng buộc bằng lược đồ JSON, nhiệt độ 0 và seed 42.

| Trên 32 mẫu | Macro-F1 | Micro-F1 | FP | FN |
|---|---:|---:|---:|---:|
| Mistral zero-shot | 0,07872 | 0,10345 | 14 | 38 |
| Mistral + truy xuất | 0,16410 | 0,34667 | 21 | 28 |

## Giới hạn truy xuất
Chia bốn phần theo nhóm mã và dạng đề. Với từng bài, chỉ truy xuất từ ba phần còn lại. Chọn hai ví dụ gần nhất theo tổng khoảng cách tuyệt đối trên các đặc trưng bằng chứng. Chèn tóm tắt và nhãn ví dụ vào lời nhắc. Kiểm tra lại mã băm của 64 lời nhắc trước khi sử dụng kết quả lưu.

Số nhãn bỏ sót giảm 10 nhưng số nhãn thừa tăng 7. Cả hai phương pháp chỉ đoán đúng trọn tập nhãn ở 4/32 bài. Cần đánh giá cả độ chính xác theo bài lẫn theo nhãn trước khi sử dụng lời khuyên của LLM.

---
# Hướng thứ hai • Fine-tune Qwen bằng LoRA
> Học 4.408.074 tham số của bộ điều chỉnh và đầu phân loại trên GPU 6 GiB.

## Dữ liệu huấn luyện
Nhóm tạo 15 chương trình gốc cho sáu dạng đề, áp dụng biến đổi đơn và ghép đôi. Sau kiểm tra, giữ 439/461 chương trình gồm 15 bản gốc, 127 biến thể đơn và 297 biến thể ghép. Nhãn phản ánh mục tiêu của phép biến đổi. Có 55/297 ca ghép tạo quan sát giống ca đơn cùng gốc. Vì vậy không thể xem mọi nhãn ghép là bằng chứng độc lập.

## Kiến trúc và tối ưu
Qwen2.5-Coder 0.5B nhận tóm tắt kiểm thử và mã nguồn, cắt ở 768 token. Lấy trung bình trạng thái ẩn trên các token thật, chiếu tuyến tính thành mười logit rồi áp sigmoid. Huấn luyện LoRA trên các phép chiếu q, k, v, o, gate, up và down của 24 lớp. Cố định trọng số nền.

| Tham số | Giá trị |
|---|---|
| Hạng, alpha, dropout | 8 / 16 / 0,05 |
| BCE có trọng số | Hệ số lớp dương tối đa 8 |
| AdamW, tốc độ học | 0,0002 với 20 bước khởi động |
| Batch / microbatch | 8 / 2, tích lũy gradient |
| Số vòng, seed, ngưỡng | 3 / 42 / 0,5 |

V9 chỉ học trên 439 bài tổng hợp. Không dùng nhãn thật để cập nhật trọng số trong lần này. Bộ sinh và quy ước nhãn đã được thiết kế sau khi xem mẫu thật nên vẫn có ảnh hưởng gián tiếp. Lưu cả LoRA và đầu phân loại, khởi tạo lại mô hình rồi so xác suất trên 32 bài trước và sau nạp với dung sai 0,00001.

---
# So sánh và tách đóng góp từng thành phần
> Các mô hình được so trên cùng 32 bài. Cách tiếp cận nhãn khi phát triển khác nhau giữa các hàng.

| Cấu hình | Macro-F1 | Micro-F1 | Đúng tập |
|---|---:|---:|---:|
| Mistral zero-shot | 0,07872 | 0,10345 | 4 |
| Mistral truy xuất ngoài phần giữ lại | 0,16410 | 0,34667 | 4 |
| LoRA V9 chỉ học tổng hợp | 0,32516 | 0,44660 | 3 |
| Luật V7 tắt tín hiệu Qwen | 0,73795 | 0,81395 | 21 |
| Luật V7 có tín hiệu Qwen | 0,76340 | 0,84091 | 21 |

## Đóng góp của LLM
Tắt đầu ra của Qwen và quyết định xem xét lần hai, giữ nguyên bằng chứng GCC và ca thử. Số nhãn bỏ sót tăng từ 4 lên 6, số nhãn gán thừa giữ ở 10. Hai cấu hình đều đúng toàn bộ nhãn trên 21 bài. Trên public, dự đoán khác ở 15/328 bài. Chưa biết hướng thay đổi điểm của 15 bài đó khi thiếu đáp án.

## Khi mô hình và luật bất đồng
LoRA V9 gán thừa 39 và bỏ sót 18 lượt nhãn. Lấy hợp V7 và LoRA cho Macro-F1 0,56255 với 41 lượt thừa, 4 lượt sót. Lấy giao cho 0,42773 với 8 lượt thừa, 18 lượt sót. Cả hai đều kém V7. Do đó nhóm dùng LoRA như mô hình đối chứng có thể nạp lại, dùng V7 làm nền cho quy tắc kiểm thử V9. LoRA V9 là thí nghiệm huấn luyện riêng. Bản V9 nộp lên bảng xếp hạng không ghép đầu ra của LoRA.

## Giới hạn so sánh
Các luật được sửa sau khi đọc 32 mẫu. Đây là điểm phát triển nội bộ, có thiên lệch thuận lợi cho luật. Mistral truy xuất có ví dụ thật từ phần huấn luyện, LoRA V9 chỉ học nhãn tổng hợp. Việc so kết quả này giúp chọn cấu hình vận hành, chưa đủ để khẳng định mô hình nào tốt hơn trên đề mới. Cần thêm bộ kiểm định chưa dùng khi viết luật.

---
# Phân tích lỗi chấm điểm theo dạng đề
> Năm trong sáu sai số từ ba điểm trở lên của V2 nằm ở bài danh sách liên kết.

Task 1 dùng QWK trên tổng điểm 0–10, với trọng số phạt theo bình phương độ lệch. MAE đo sai số theo đơn vị điểm. Rubric có sáu chiều gồm biên dịch, nhập xuất, logic, ca biên, độ phức tạp và chất lượng mã, lần lượt tối đa 1, 1, 4, 2, 1 và 1.

| Mẫu | Số bài | QWK | MAE | Lệch ≥ 3 |
|---|---:|---:|---:|---:|
| Qwen trực tiếp, mọi đề | 32 | 0,0309 | 3,3438 | 16 |
| V2, mọi đề | 32 | 0,7678 | 1,1562 | 6 |
| V2, Armstrong | 17 | 0,8421 | 0,6471 | 1 |
| V2, danh sách tướng | 15 | 0,6555 | 1,7333 | 5 |

## Câu tiên quyết có rủi ro cao
Bộ thử chặn 7 bài mẫu tại P1, trong đó 4 bài có tổng tham chiếu trên 1. Khác biệt có thể do hợp đồng gọi hàm, định dạng CSV hoặc quy ước cho điểm từng phần. Chưa đủ bằng chứng để gọi đây là lỗi nhãn. Giữ cơ chế chặn theo đề và đề nghị phát hành bộ gọi hàm chuẩn cùng vài ca đối chứng có mô tả cách cho điểm.

## Một thay đổi làm giảm điểm public
V3 đo tăng trưởng số lần thực thi khối lệnh khi nhân đôi đầu vào. Với các kích thước 256, 512, 1024 và 2048, mọi tỷ số tăng từ 3,5 trở lên cho tín hiệu bậc hai, còn mọi tỷ số không quá 2,5 cho tín hiệu tuyến tính. Trường hợp chưa rõ giữ nguyên V2. Giảm điểm độ phức tạp ở 21 bài loại trùng khiến độ khớp chiều này giảm từ 0,8720 còn 0,8079. QWK giảm từ 0,8973 còn 0,8935. Đo đúng tốc độ tăng chi phí vẫn có thể dẫn đến chấm sai nếu rubric chấp nhận cách làm bậc hai ở giới hạn đề.

---
# Task 2 • Vì sao cần ca thử đối chứng?
> V8 gán thêm bốn nhãn. V9 quay về V7 và kiểm tra một giả thuyết khác trên đầu ra số.

| Bản | Thay đổi chính | Macro-F1 public |
|---|---|---:|
| V1 → V3 | Thêm cảnh báo và kiểm tra khi chạy | 0,3125 → 0,3484 |
| V5 | Trộn luật với hồi quy logistic | 0,3304 |
| V6 → V7 | Tách hàm bỏ trống và lỗi lúc chạy | 0,3523 → 0,3612 |
| V8 | Mở rộng nhận diện tên CSV cố định | 0,3512 |
| V9 | Kiểm tra phần tử 0 khi loại trùng | 0,3631 |

## Sai lệch trong phép thử V8
Mức tăng cục bộ đến từ năm chương trình tổng hợp có giới hạn đọc 20 dòng. Bốn thay đổi public đều đến từ quy tắc tên CSV, vốn không đổi dự đoán nào trên 32 mẫu hay 439 bài tổng hợp. Micro-F1 public giảm từ 0,4852 xuống 0,4822. Thêm nhãn dựa vào cú pháp đã tạo rủi ro mà phép đo gộp che khuất.

## V9 kiểm tra hai giả thuyết cạnh tranh
Một dãy chỉ chứa số 0 có thể làm đầu ra “0” bị hiểu là danh sách thiếu số lượng. Nếu chương trình bỏ qua số 0, nó cũng có thể đang in số lượng bằng 0. Tạo 18 dãy số dương rồi thay giá trị nhỏ nhất bằng 0, giữ nguyên số phần tử phân biệt. Chỉ bỏ nhãn nhập xuất khi cả 36 ca giữ cấu trúc đếm hợp lệ và có bằng chứng riêng về bỏ số 0.

Điều kiện áp dụng ban đầu là bài loại trùng đã có nhãn nhập/xuất, đúng hơn một nửa ca kiểm tra chi tiết, đồng thời gặp cả triệu chứng thiếu và sai số lượng. Chỉ chấp nhận các trạng thái đúng, thiếu số lượng, sai số lượng hoặc vượt biên. Nếu bộ thử mới bị lỗi chạy hoặc xuất hiện dạng sai khác, V9 giữ dự đoán cũ.

Trên hai bài thay đổi, số ca đúng hoàn toàn và ca bỏ số 0 lần lượt là 32 và 4, rồi 18 và 18. V9 giữ nguyên các nhãn còn lại. Trang 13 phân tích mức thay đổi điểm và độ tin cậy của bằng chứng.

---
# Task 3 • Kiểm soát mức trợ giúp
> Phản hồi cần nói rõ bằng chứng nào đã quan sát, tránh đưa lời giải ở mức thấp.

Hệ thống tự dự đoán nhãn bằng luật kết hợp hồi quy logistic một đối phần còn lại trên 86 đặc trưng. Chuẩn hóa trên dữ liệu huấn luyện gồm 32 bài mẫu và 439 chương trình tổng hợp, với trọng số bài thật gấp ba. Trộn đều xác suất và quyết định luật, lấy ngưỡng 0,4, loại nhãn edge case theo cấu hình đã ghi. Mẫu câu nhận chẩn đoán cùng mức được yêu cầu.

| Mức | Mẫu | Public | Mục tiêu |
|---|---:|---:|---|
| 1 | 4 | 115 | Gợi ý nhẹ, không lộ đáp án |
| 2 | 18 | 163 | Nêu triệu chứng và vị trí |
| 3 | 10 | 50 | Thêm gợi ý sửa có trọng tâm |

## So sánh các bản
V4 đạt 0,4771. V5 đổi 202 phản hồi và bỏ 103 lượt nhãn, điểm giảm xuống 0,2835. Do hai yếu tố thay cùng lúc, không thể quy toàn bộ mức giảm cho một nguyên nhân. V6 giữ nhãn V4, giữ nguyên 278 phản hồi Level 1–2 và chỉnh 32 phản hồi Level 3. Điểm đạt 0,4802.

## Ví dụ minh họa do nhóm tạo
Với lỗi làm mất số 0, ở Level 1 có thể gợi ý “Em thử thêm một trường hợp có giá trị đặc biệt”. Level 2 nêu “Khi dãy có số 0, số phần tử phân biệt bị thiếu”. Level 3 thêm “Em thử theo dõi trạng thái đánh dấu ở lần đầu gặp số 0”. Ví dụ này minh họa cách tăng mức cụ thể, không trích bài thật.

Bộ lọc kiểm tra cấu trúc và dấu hiệu lộ mã. Cần thêm hai người đánh giá độc lập trên mẫu phân tầng theo mức để đo tính đúng, tính sư phạm và mức đồng thuận.

---
# Số Armstrong có trong đề nào?
> Mã EX02 trong tập mẫu và Class03-Midterm-1 trong public cùng yêu cầu nhận biết số Armstrong.

## Vai trò của bài tập
Đề đồ án yêu cầu xây hệ thống chấm chương trình. Tệp exams.json trong từng bộ dữ liệu chứa đề lập trình mà sinh viên đã giải. Bài Armstrong có 17 bài nộp mẫu và 58 bài public. Cả hai phiên bản yêu cầu đọc một số nguyên, in True hoặc False và cấm dùng hàm pow.

## Định nghĩa và ví dụ
Với số nguyên dương n có d chữ số, nâng từng chữ số lên lũy thừa d rồi cộng lại. Nếu tổng bằng n thì n là số Armstrong. Số mũ thay đổi theo độ dài của n.

| Đầu vào | Phép tính | Kết quả |
|---|---|---|
| 153 | 1³ + 5³ + 3³ = 1 + 125 + 27 = 153 | True |
| 123 | 1³ + 2³ + 3³ = 1 + 8 + 27 = 36 | False |
| 1634 | 1⁴ + 6⁴ + 3⁴ + 4⁴ = 1634 | True |

## Từ phép tính đến chẩn đoán
Bộ thử cơ sở trong probe_cpp.py tạo 28 ca và tính đáp án độc lập bằng số học nguyên. Một chương trình luôn dùng số mũ 3 vẫn có thể đúng ở 153 và 123, nhưng sẽ tính 1 + 216 + 27 + 64 = 308 ở 1634. Ca bốn chữ số giúp phát hiện sai lệch đó. Hệ thống kiểm tra riêng cách in, kết quả số học và dấu hiệu gọi pow. Đây là ví dụ tự dựng để minh họa cơ chế kiểm tra.

## Sai ở đâu trên dữ liệu thật?
Trên 17 bài Armstrong mẫu, Task 1 V2 có MAE 0,6471. Task 2 đúng trọn tập nhãn ở 8/17 bài, gán thừa 8 và bỏ sót 4 lượt, trong đó có hai lỗi vòng lặp bị bỏ sót. Với đề danh sách, tỷ lệ đúng tập nhãn là 13/15. Một kết quả True hoặc False sai không đủ phân biệt lỗi đếm chữ số, điều kiện vòng lặp và phép tính lũy thừa. Cần thêm ca phân biệt từng giả thuyết trước khi khẳng định nguyên nhân.

---
# Từ hai thay đổi nhãn đến hạng 1 public
> V9 vượt V7 đúng 0,0019 Macro-F1 và vượt V8 đúng 0,0119 trên bảng public.

## Đối chiếu ba tệp theo mã bài
Mỗi tệp có 328 mã bài. Có 85 bài nhận tập nhãn rỗng ở cả ba bản. Tổng lượt nhãn là số lần hệ thống gán nhãn, một bài có thể có nhiều nhãn. Các con số dưới đây được tính từ tệp cục bộ và điểm public do người nộp cung cấp.

| Bản | Tổng lượt nhãn | Nhập/xuất | Hard-code | Macro-F1 | Micro-F1 |
|---|---:|---:|---:|---:|---:|
| V7 | 374 | 24 | 11 | 0,3612 | 0,4852 |
| V8 | 378 | 24 | 15 | 0,3512 | 0,4822 |
| V9 | 372 | 22 | 11 | 0,3631 | 0,4867 |

## Vì sao chọn V7 làm đối chứng?
So với V8, V9 thay đổi sáu bài, gồm bốn lần gỡ nhãn hard-code và hai lần gỡ nhãn nhập/xuất. So với V7 chỉ có hai lần gỡ nhãn nhập/xuất. Vì vậy, 0,0019 là mức tăng quan sát được khi tách riêng thay đổi V9. Micro-F1 tăng 0,0015 so với V7 và 0,0045 so với V8. Chưa có đáp án từng bài.

## Ví dụ về quyết định của V9
Với dãy [31, 32, 31], đầu ra đúng là “2 31 32”. Đổi mọi số 31 thành 0, đầu ra đúng trở thành “2 0 32”. Nếu chương trình in “1 32”, số lượng 1 khớp số phần tử đã in, nhưng giá trị 0 biến mất. Khi các ca đối chứng cùng xác nhận dạng sai này, V9 bỏ nhãn nhập/xuất và giữ nhãn về xử lý dữ liệu.

## Độ bền của cải tiến
Trên 439 bài tổng hợp, Macro-F1 tăng 0,64856 → 0,65039. Ba biến thể cải thiện đều cùng một gốc. Loại cả nhóm đó, hai bản cùng đạt 0,65058 trên 398 bài. Trên 32 mẫu thật, hai bản cùng đạt 0,76340 vì thiếu dạng loại trùng. Điểm public là bằng chứng mới trên tập phát triển. Chênh lệch nhỏ và việc thử nhiều phiên bản đòi hỏi kiểm tra độc lập trên private.

---
# Kết quả hai lần thử trên public
> Task 1 V4 đạt 0,8991, cao nhất trong các bản đã nộp. Task 3 V7 đạt 0,4611, thấp hơn V6 là 0,0191.

## Task 3 V7 • Chẩn đoán lỗi biên dịch ở Level 2
V6 đôi khi nhắc lại cùng số dòng trong thông báo GCC và câu giải thích. V7 giữ thông báo đã lọc, nêu số dòng một lần và thêm vị trí P1–P4 khi có thể xác định từ thân hàm. Bộ sinh giữ nguyên 328 tập nhãn, toàn bộ 115 phản hồi Level 1 và 50 phản hồi Level 3. Có 57/163 phản hồi Level 2 thay đổi, trong đó 25 phản hồi nêu thêm phần bài làm.

| Đo lường Level 2 | V6 | V7 |
|---|---:|---:|
| Số phản hồi public lặp số dòng | 60 | 3 |
| Số từ trung bình trên public | 40,23 | 36,89 |
| F1 tập từ trên 18 bài mẫu | 0,26005 | 0,26268 |

Khi đánh giá trên mẫu, mô hình nhãn học từ dạng đề còn lại và dữ liệu tổng hợp. Chỉ ba phản hồi mẫu thay đổi. F1 tập từ tăng 0,00263 nhưng điểm public giảm 0,0191. Chỉ số trùng từ này không đủ để chọn bản nộp. Có thể khoanh vùng thay đổi ở 57 phản hồi, chưa thể tách tác động của việc rút gọn câu và thêm vị trí. Lần sau cần đánh giá riêng từng yếu tố. Giữ V6 làm mốc.

## Task 1 V4 • Kiểm tra riêng các hàm sau P1
Trong 45 hàm public cần thử, bộ gọi cũ chưa đo được tám hàm. Chỉ đổi cách gọi trường trong bộ thử theo tên gần đúng do GCC gợi ý, giữ nguyên mã sinh viên. Bảy hàm chạy được thêm. Hai hàm qua cả năm ca, làm tổng điểm dự đoán đổi từ 3 lên 6 và từ 3 lên 5. Những bài bị chặn P1 giữ nguyên. Trên 32 mẫu, V4 và V2 cùng đạt QWK 0,7678.

So với V2 đạt 0,8973, V4 tăng 0,0018. So với V3 đạt 0,8935, mức tăng là 0,0056, bao gồm cả việc bỏ quy tắc trừ điểm độ phức tạp của V3. V4 vẫn đứng thứ hai, cách 0,9286 là 0,0295. MAE giảm từ 0,9939 ở V2 xuống 0,9848. Hai khoảng cách tỷ lệ đúng lớn nhất so với hạng đầu là độ phức tạp (0,0732) và ca biên (0,0488). Chưa có nhãn từng bài.

---
# Chi phí, tái lập và giới hạn sử dụng
> Bảng public lúc 17:08 ghi nhận ba bản có điểm cao nhất từng task của nhóm là V4, V9 và V6.

## Môi trường và chi phí
Hai CPU Xeon E5-2680 v4, RAM khoảng 64 GiB, RTX 2060 6 GiB, Windows và WSL Ubuntu 22.04. PyTorch 2.14.1+cu126, Transformers 4.52.4, PEFT 0.21.3. Ollama phục vụ suy luận nội bộ. Tổng thời gian 64 lượt Mistral lưu trong bộ nhớ đệm là 916,9 giây. Chi phí API thương mại cho huấn luyện và suy luận là 0 USD. Chưa tính điện, khấu hao và phí công cụ hỗ trợ phát triển.

Lần đầu đạt 0,29899 Macro-F1 với cảnh báo về lịch tốc độ học. Sau khi sửa lịch và bật thuật toán xác định, lần chạy chính đạt 0,32516. Huấn luyện mất 393,7 giây, đỉnh bộ nhớ cấp phát 2.372 MiB. Có 157 bước cập nhật, 8 bước bị bộ điều chỉnh độ lớn gradient bỏ qua. Lần nạp lại và tính xác suất đã được kiểm tra. Pha xử lý 360 bài sau nạp mất 19,33 giây, chưa gồm biên dịch và tạo bằng chứng ban đầu.

## Tái lập và phạm vi sử dụng
Từ thư mục dự án chạy .\src\scripts\run_project.ps1 -BestPublic. Khi có dữ liệu và bộ nhớ đệm đã kiểm tra, ba đầu ra khớp từng byte với các bản tốt nhất. Chưa có tập private để kiểm tra trọn quy trình trên dữ liệu cuối. Tên mô hình, mã băm và lệnh cài đặt nằm trong docs/REPRODUCE.md. Dữ liệu lớp, checkpoint và dự đoán chỉ lưu cục bộ.

Nên dùng hệ thống để hỗ trợ giảng viên rà soát. Một lỗi chạy tại P1 có thể kéo sai điểm nhiều câu. Thiếu mẫu cho bốn dạng đề và độ nhạy với nhãn hiếm giới hạn độ tin cậy. Khi triển khai thật cần cơ chế phúc khảo, nhật ký giải thích và phân quyền truy cập. Quá trình suy luận thi không có bước sửa từng bài bằng tay.

## Nguồn và công cụ hỗ trợ
Nguồn gồm đề bài và dữ liệu lớp, bảng điểm người nộp cung cấp, mã nguồn cùng kết quả từ eda_v9.py, compare_v9.py, finetune_v9.py và task2_v9.py. Nhóm dùng OpenAI Codex để rà soát mã, xây bộ thử, thực hiện thí nghiệm, phân tích và soạn tài liệu. Claude đã hỗ trợ thí nghiệm và phản biện ở các vòng trước theo nhật ký dự án.
