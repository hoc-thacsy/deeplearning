# Chấm bài C++ và phản hồi tiếng Việt
> Một chương trình lọc trùng in thiếu phần tử đầu tiên. Hệ thống cần xác định bài được bao nhiêu điểm, mắc lỗi gì và nên gợi ý đến đâu.

## Câu hỏi nghiên cứu

Kiểm thử chương trình giúp mô hình ngôn ngữ phân biệt các lỗi có cùng biểu hiện đến mức nào? Nhóm so sánh lời nhắc trực tiếp, truy xuất ví dụ, tinh chỉnh mô hình mở bằng LoRA và phương pháp kết hợp kết quả chạy với chẩn đoán của mô hình.

Với bài lọc trùng, nhóm thử đổi riêng cận đầu của vòng lặp trên một bản sao tạm. Đầu ra đúng tăng từ 0 lên 70 trong 70 lượt chạy. Khi thêm nhãn vòng lặp cho bài thỏa quy tắc, Macro-F1 public tăng từ 0,3665 lên 0,3718. Một phép thử tương tự với chuỗi lại làm điểm giảm. Phát hiện lỗi thực thi và dự đoán cách giảng viên phân loại lỗi là hai bước cần đánh giá riêng.

## Các bản tham chiếu public ngày 23/12/2026

| Nhiệm vụ | Phiên bản | Chỉ số chính | So với mốc cũ |
|---|---|---|---|
| Chấm theo sáu tiêu chí | V15 | QWK 0,9180 | Giữ nguyên |
| Phân loại mười nhóm lỗi | Contrast | Macro-F1 0,3798 | +0,0071 so với Hybrid |
| Phản hồi theo mức | Contrast | Điểm 0,5305 | Bằng Hybrid 2 |

Trước Hybrid, nhóm đứng thứ 4/15, hạng trung bình 4,67. Task 2 V15 đạt 0,3695 và Task 3 V19 đạt 0,5221. Bảng dùng V15 làm mốc tái lập Task 1. Nhánh Claude V4 đạt 0,9283. Hai bản Contrast cùng hạng 4/15. Micro-F1 Task 2 là 0,5000. Chưa có hạng tổng mới.

Nhóm dùng public để chọn cấu hình và cần kiểm định độc lập trên private. Task 1 V18, Task 2 V16 và Task 3 V20 chưa có điểm public.

## Ba giới hạn của phép đo

Trong 32 mẫu phát triển, đầu vào phản hồi có sẵn nhãn cần dự đoán ở 32 bài. Bốn dạng đề chiếm 72,9% số bài public lại vắng mặt trên mẫu. Cả 124 bài nhiều câu trên public đều yêu cầu mức 2, nên khác biệt giữa các mức có thể phản ánh cả độ khó của đề.

Nhóm tách nhãn khỏi đầu vào suy luận, báo cáo riêng kết quả theo dạng đề và kiểm tra lại các trường hợp sai lớn. Các ví dụ minh họa được tạo riêng để bảo vệ bài làm của sinh viên.

---
# Dữ liệu và độ phủ theo dạng đề
> Trong 328 bài public, 239 bài thuộc bốn dạng đề chưa xuất hiện trong tập có nhãn. Đây là trở ngại chính khi ước lượng khả năng chuyển sang đề mới.

Mỗi bài nộp có một mã ẩn danh, mã đề và tệp C++ liên kết với ba bản ghi nhiệm vụ. Phép kiểm tra đầu vào yêu cầu các mã bài duy nhất, trùng nhau giữa ba nhiệm vụ và cùng trỏ đến một đề, một tệp. Cả 32 bài mẫu đều có tổng điểm bằng tổng sáu chiều. Tập public có đầu vào nhưng nhóm không có đáp án từng bài.

| Dạng đề | Mẫu | Public | Điều kiện cần kiểm tra |
|---|---:|---:|---|
| Số Armstrong | 17 | 58 | Số chữ số, lũy thừa, cấm dùng pow |
| Danh sách tướng | 15 | 31 | Đọc CSV và liên kết các nút |
| Ghép tên | 0 | 73 | Chọn tiền tố nhỏ nhất theo từ điển |
| Loại phần tử trùng | 0 | 73 | Giữ thứ tự xuất hiện đầu tiên |
| Cây tìm kiếm | 0 | 43 | So sánh ngày sinh và xóa nút |
| Danh sách trận đánh | 0 | 50 | Tách trường lồng và lọc danh sách |

!coverage

## Phân bố điểm và mã nguồn

Điểm mẫu trung bình là 5,34, trung vị 7. Có 12 bài từ 0 đến 2 điểm, chỉ hai bài từ 3 đến 6 và 18 bài từ 7 đến 10. Vì thiếu bài ở giữa thang điểm, sai sót khi cho điểm một phần dễ bị che khuất bởi số bài đúng ở hai đầu.

Trung vị độ dài mã là 56 dòng ở mẫu và 44 dòng ở public. Public có hai tệp trống và hai tệp chỉ còn chú thích sau khi làm sạch. Có một bản sao dư của mã không rỗng. Việc trùng nội dung tự nó không xác định được hành vi sao chép. Khi chia tập đánh giá, cần giữ các bản tương tự trong cùng nhóm.

---
# Ba phép kiểm tra chất lượng dữ liệu
> Cần phân biệt thông tin bị thiếu, thông tin có thể làm lộ đáp án và bản ghi nằm ngoài phạm vi của lần chấm.

## 1. Đáp án phân loại xuất hiện trong đầu vào phản hồi

Ghép theo mã bài rồi so sánh tập nhãn sau khi bỏ qua thứ tự. Trường taxonomy_error trong đầu vào Task 3 mẫu bằng đáp án Task 2 ở 32/32 bài. Trường này vắng mặt ở 328/328 bài public. Sao chép trường đó trên mẫu cho độ khớp toàn bộ nhãn 100% và Micro-F1 bằng 1,00 mà không cần đọc mã. Đây là phép kiểm tra rò rỉ trên mẫu.

Bộ tạo đặc trưng chỉ nhận đề, mã nguồn và các quan sát được phép. Task 3 nhận thêm mức phản hồi. Nhãn thật chỉ phục vụ huấn luyện hoặc đánh giá theo tập tương ứng. Nên đưa nhãn tham chiếu vào tệp riêng và kiểm tra tự động danh sách trường trước khi tạo lời nhắc.

## 2. Các khoảng ràng buộc mất dấu so sánh

Trong trường statement, ba khoảng của hai đề public bị mất dấu so sánh. Trường problems[].constraints vẫn ghi rõ các cận cho số Armstrong, độ dài dãy và giá trị phần tử. Nếu chỉ đọc statement, hệ thống có thể bỏ sót hai đầu mút. Hai đề có 58 và 73 bài, tổng cộng 131/328 bài (39,9%).

Đây là nguy cơ do cách đọc dữ liệu. Chưa có bằng chứng 131 bài bị chấm sai. Khi xuất đề, cần kiểm tra tính nhất quán giữa hai trường, lưu rõ cận và đối chiếu đề gốc nếu có mâu thuẫn.

## 3. Mức phản hồi phụ thuộc vào dạng đề

Trong 700 mã yêu cầu, 328 mã khớp mức của tập public, 372 mã nằm ngoài phạm vi. Nhóm chỉ tạo đầu ra cho 328 bài được cấp. Không có yêu cầu mức 4.

| Dạng bài public | Mức 1 | Mức 2 | Mức 3 | Tổng |
|---|---:|---:|---:|---:|
| Một câu | 115 | 39 | 50 | 204 |
| Nhiều câu | 0 | 124 | 0 | 124 |
| Tổng | 115 | 163 | 50 | 328 |

Bài nhiều câu chiếm 76,1% mức 2 và vắng hẳn ở hai mức kia. Để tách ảnh hưởng của mức trợ giúp, nên yêu cầu nhiều mức cho cùng một chương trình và chấm mù từng phản hồi.

---
# Macro-F1 nhạy với nhãn hiếm
> Trong 32 bài có 41 lượt gán nhãn. Hai loại lỗi có nhiều nhất một ví dụ dương, khiến điểm trung bình theo nhãn rất nhạy với từng trường hợp.

Bốn bài không có nhãn lỗi, 16 bài có một nhãn, 11 bài có hai nhãn và một bài có ba nhãn. Do một bài có thể mắc nhiều lỗi, tần suất dưới đây đếm theo nhãn. Không thể cộng các cột để suy ra số bài mắc lỗi.

!labels

## Thí nghiệm loại đúng một nhãn

F1 của mỗi nhãn bằng 2TP / (2TP + FP + FN). Macro-F1 lấy trung bình mười F1, còn Micro-F1 cộng số đếm trước khi tính tỷ số. Bộ đánh giá cục bộ gán F1 bằng 0 khi mẫu số bằng 0. Vì không có bài mang nhãn lỗi biên, dự đoán đúng toàn bộ nhãn mẫu vẫn chỉ đạt Macro-F1 là 0,90.

| Dự đoán đối chứng trên 32 bài | Macro-F1 | Micro-F1 |
|---|---:|---:|
| Đúng toàn bộ tập nhãn | 0,90000 | 1,00000 |
| Bỏ một lượt lỗi logic trong 12 lượt | 0,89565 | 0,98765 |
| Bỏ lượt lỗi mảng hoặc chuỗi duy nhất | 0,80000 | 0,98765 |

Bỏ một nhãn hiếm làm Macro-F1 giảm khoảng 23 lần nhiều hơn bỏ một nhãn logic, dù Micro-F1 giảm như nhau. Kết quả này mô tả quy ước cục bộ. Nhóm không có mã bộ chấm máy chủ để xác nhận cách họ xử lý nhãn vắng mặt.

## Cách báo cáo ít gây hiểu nhầm hơn

Giữ Macro-F1 theo đề, công bố thêm số ca dương, số gán thừa và bỏ sót theo lớp. Đối chiếu với Micro-F1 và Macro-F1 trên chín lớp có ca dương, xác định danh sách trước lúc chấm. Trên chín lớp này, đối chứng hoàn hảo đạt 1,00.

---
# Từ chương trình đến ba quyết định
> Hệ thống dùng kết quả chạy để kiểm tra giả thuyết của mô hình, sau đó tạo điểm, nhãn và nhận xét theo các quy tắc riêng.

!flow

## Thu thập bằng chứng

Không có nhật ký biên dịch hay báo cáo kiểm thử hữu dụng trong 360 bản ghi phân loại. Hệ thống tự biên dịch bản gốc theo C++11. Với bài một câu, chương trình đọc đầu vào chuẩn và hệ thống so kết quả với đáp án tính độc lập. Với bài nhiều câu, hệ thống kiểm cú pháp và dùng một chương trình riêng để gọi từng hàm.

Bubblewrap tách tiến trình, không cấp mạng và giới hạn thời gian CPU, bộ nhớ, kích thước đầu ra. Nếu không thể khởi tạo môi trường cách ly, quy trình dừng. Nhóm dùng UBSan để phát hiện một số hành vi không xác định như tràn số có dấu và thiếu giá trị trả về. Cảnh báo đơn lẻ chưa chứng minh chương trình sai trên mọi đầu vào.

## Câu tiên quyết và điểm thành phần

Bài nhiều câu bắt đầu bằng P1 đọc tệp. Bộ chấm so số bản ghi, tên và thứ tự. Nhóm kiểm tra thêm ngày tháng và danh sách lồng trong thí nghiệm riêng khi giao diện cho phép. Nếu P1 bị xác định sai, các câu phụ thuộc không được cộng điểm. Hệ thống có thể gọi riêng chúng với dữ liệu giả lập để chẩn đoán.

| Chiều rubric | Miền | Quan sát sử dụng |
|---|---:|---|
| Biên dịch, nhập xuất | 0–1 mỗi chiều | Kiểm tra cú pháp, định dạng và số lượng |
| Logic | 0–4 | Tính đúng trên các ca thông thường |
| Ca biên | 0–2 | Kích thước nhỏ, lớn, dữ liệu đặc biệt |
| Độ phức tạp, chất lượng | 0–1 mỗi chiều | Thời gian, lỗi tài nguyên và cấu trúc mã |

Cách ánh xạ kết quả các câu sang sáu chiều là quy tắc ước lượng. Với bài chia trọng số 1, 4, 2, 3, sai quyết định P1 có thể ảnh hưởng đến chín điểm còn lại.

---
# Lời nhắc và tinh chỉnh mô hình mở
> Hai hướng học bằng mô hình ngôn ngữ được đối chiếu với hệ thống kết hợp. Mỗi hướng tiếp cận dữ liệu thật theo cách khác nhau.

## Lời nhắc trực tiếp và truy xuất ví dụ

Mistral 7B [1] nhận đề, mã nguồn, kết quả kiểm thử và định nghĩa mười nhãn. Đầu ra là mười quyết định nhị phân theo lược đồ JSON. Mốc không có ví dụ dùng cùng thông tin đầu vào với mốc truy xuất, ngoại trừ hai ví dụ được thêm vào lời nhắc. Nhiệt độ bằng 0, seed 42.

Trong thí nghiệm truy xuất, 32 bài được chia bốn phần theo nhóm mã và đề. Khi dự đoán một phần, hệ thống chỉ lấy ví dụ từ ba phần còn lại. Hai bài gần nhất được chọn theo tổng độ lệch tuyệt đối giữa các đặc trưng kiểm thử. Qwen2.5-Coder 1.5B [2] ước lượng điểm và nguyên nhân chính. V15 còn dùng hai lượt đánh giá của Qwen2.5 7B, một lượt đọc đề và mã, một lượt có thêm bằng chứng chạy. Cả hai dùng seed 42, nhiệt độ 0.

## Tinh chỉnh bằng LoRA

Mô hình Qwen2.5-Coder 0.5B [2] đọc mã và mô tả kiểm thử, tối đa 768 token. Nhóm giữ cố định trọng số nền, gắn các ma trận hạng thấp theo LoRA [3] và một đầu phân loại mười nhãn. Hệ thống lấy trung bình trạng thái ẩn của các token thật, chiếu tuyến tính rồi dùng sigmoid cho từng nhãn.

| Thiết lập lịch sử | Cấu hình |
|---|---|
| Dữ liệu huấn luyện | 439 chương trình tổng hợp, 15 chương trình gốc |
| Bộ điều chỉnh | 24 lớp, hạng 8, alpha 16, dropout 0,05 |
| Tối ưu | AdamW, tốc độ 0,0002, khởi động 20 bước |
| Hàm mất mát | BCE có trọng số, hệ số lớp dương tối đa 8 |
| Lịch chạy | 3 vòng, lô 8, vi lô 2, seed 42, ngưỡng 0,5 |

Theo nhật ký huấn luyện, bộ điều chỉnh và đầu phân loại có 4.408.074 tham số được phép học. Lần chạy này chỉ dùng nhãn tổng hợp. Việc thiết kế lỗi tổng hợp có tham khảo mẫu thật, vì vậy phép đo vẫn chịu ảnh hưởng gián tiếp từ mẫu.

---
# Tách đóng góp của từng thành phần
> Trên 32 bài phát triển, truy xuất giúp Mistral bỏ sót ít lỗi hơn. Khi đã có luật kiểm thử, tín hiệu Qwen bổ sung thêm hai lượt nhãn đúng.

## So sánh mô hình trên cùng tập bài

| Cấu hình phân loại | Macro-F1 | Micro-F1 | Đúng trọn bộ |
|---|---:|---:|---:|
| Mistral 7B, không ví dụ | 0,07872 | 0,10345 | 4/32 |
| Mistral 7B, truy xuất hai ví dụ | 0,16410 | 0,34667 | 4/32 |
| Qwen 0.5B, LoRA tổng hợp | 0,32516 | 0,44660 | 3/32 |
| Luật V7, tắt tín hiệu Qwen | 0,73795 | 0,81395 | 21/32 |
| Luật V7, bật tín hiệu Qwen | 0,76340 | 0,84091 | 21/32 |

Khi thêm ví dụ, số lượt Mistral bỏ sót giảm từ 38 xuống 28, còn số lượt gán thừa tăng từ 14 lên 21. Khi bật lại Qwen trong V7 và giữ nguyên kết quả chạy, số lượt bỏ sót giảm từ 6 xuống 4, số lượt gán thừa vẫn là 10. Đây là hai so sánh có đối chứng theo từng cặp. So sánh giữa các họ mô hình chịu ảnh hưởng của dữ liệu và cách phát triển luật khác nhau.

## Ablation của mốc V11 trước khi thử V12 và V13

Từ cùng mốc V10, bật riêng từng quy tắc rồi bật cả hai. Các giá trị là Macro-F1 trên bộ bằng chứng GCC 11. Một quy tắc phân biệt lời nhắc nhập với đầu ra sai. Quy tắc còn lại kiểm tra điều kiện chọn người lớn tuổi nhất.

| Thành phần được bật | 32 mẫu thật | 439 bài tổng hợp |
|---|---:|---:|
| Không bật quy tắc mới | 0,76340 | 0,65067 |
| Chỉ phân biệt lời nhắc nhập | 0,77674 | 0,65067 |
| Chỉ kiểm tra điều kiện | 0,76340 | 0,65159 |
| Cả hai quy tắc | 0,77674 | 0,65159 |

Một bài thật và ba bài tổng hợp thay đổi so với V10. Mistral và V7 lấy từ nhật ký. Nhóm đã nạp lại LoRA và kiểm tra từng xác suất. Nhóm đã xem mẫu khi đặt luật. Trang 9 kiểm tra riêng hai thay đổi tiếp theo trên cùng mốc V11.

---
# Chấm điểm theo sáu tiêu chí
> V15 tăng QWK thêm 0,0034 và giảm MAE 0,0244 so với V11. Độ khớp của logic và ca biên lại giảm nhẹ.

QWK đo mức đồng thuận có điều chỉnh theo phân phối điểm, với mức phạt tăng theo bình phương sai lệch. MAE cho biết số điểm lệch tuyệt đối trung bình trên thang 10. Nhóm xem cả hai chỉ số và tỷ lệ khớp từng tiêu chí để nhận ra các đánh đổi.

| Bản public | QWK | MAE | Số bài đổi tổng so với hàng trên |
|---|---:|---:|---|
| V6 | 0,9029 | 0,9512 | Mốc so sánh |
| V8 | 0,9090 | 0,9055 | 21/328 |
| V11 | 0,9146 | 0,8567 | 25/328 |
| V15 | 0,9180 | 0,8323 | 20/328 |

## Kiểm thử có đối chứng

Với bài ghép tên, hệ thống duyệt các cặp tiền tố để tìm tên nhỏ nhất theo thứ tự từ điển. Với bài loại trùng, thêm một bản sao phía sau lần xuất hiện đầu tiên phải giữ nguyên kết quả. Bộ thử có số âm, số 0 và dãy dài 10.000 phần tử.

Trong 74 chương trình được chọn để kiểm tra sâu, 64 có đủ kết quả trùng giữa hai mức tối ưu của GCC. Nhóm đối chiếu dấu hiệu lỗi với hai lượt đánh giá của Qwen2.5 7B. V15 thay đổi một điểm ở 10 bài ghép tên và 10 bài loại trùng, gồm 15 bài tăng và 5 bài giảm. Cả 124 bài nhiều câu giữ nguyên.

!rubric

## Độ ổn định và đánh đổi

Khi đổi cặp seed, 17/20 quyết định lặp lại. Độ khớp độ phức tạp tăng từ 89,02% lên 89,94% so với V11. Hai lượt sau, V16 và V17, đạt QWK 0,9168 và 0,9123. Nhóm giữ V15 làm mốc.

Trong 110 bài đơn biên dịch được và đạt ít nhất 9 điểm theo V15, 92 bài khớp mọi ca thử mới ở cả hai mức tối ưu. Tỷ lệ tương ứng là 37/42 bài Armstrong, 31/34 bài ghép tên và 24/34 bài loại trùng. Hai bài loại trùng luôn bỏ số 0 ở 11 cặp thử nhưng cho kết quả đúng khi dịch cả dãy đi −1. V15 đã trừ một bài. V18 thử hạ điểm ca biên từ 2 xuống 1 cho bài kia. Chưa có nhãn thật để xác nhận mức trừ.

---
# Phân loại lỗi đa nhãn
> So với V13, V15 tăng 0,00566 Macro-F1 trên dữ liệu tổng hợp nhưng giảm 0,0023 trên public. Bốn ca cải thiện đều đến từ một chương trình gốc.

## Cùng một triệu chứng, nhiều nguyên nhân

Với bài loại trùng, đầu ra phải gồm số phần tử phân biệt và dãy giữ thứ tự xuất hiện đầu tiên. Hai ví dụ tự tạo dưới đây cho thấy vì sao độ dài đầu ra chưa đủ để chẩn đoán.

| Dãy đầu vào | Kỳ vọng | Quan sát | Giả thuyết cần kiểm tra |
|---|---|---|---|
| 31, 32, 31 | 2 31 32 | 2 31 32 | In đúng khi vắng số 0 |
| 0, 32, 0 | 2 0 32 | 1 32 | Kiểm tra số 0 ở vị trí khác |

V11 kiểm tra lời nhắc nhập và điều kiện trong hàm chọn người lớn tuổi nhất. Từ V11, hai nhánh độc lập chạy trên bản sao tạm ở hai mức tối ưu, giữ nguyên mọi nhãn cũ. Mỗi nhánh chỉ thêm một nhãn cho một bài public khác nhau.

V12 thay cận cuối trong vòng lặp đọc chuỗi. Ký tự NUL biến mất ở 64/64 ca, chỉ 48 ca cho đúng toàn bộ đầu ra. V13 đổi vị trí bắt đầu vòng lặp in từ 1 về 0 cho bài loại trùng. Cả 70 lượt trên 62 đầu vào khác nhau chuyển từ sai thành đúng. Mã gốc của sinh viên luôn được giữ nguyên.

## Thêm và lọc nhãn theo bằng chứng chạy

| Bản | Tổng hợp | Public | Thay đổi và mốc so sánh |
|---|---:|---:|---|
| V11 | 0,65159 | 0,3665 | Mốc so sánh |
| V12 | 0,65731 | 0,3659 | Thêm nhãn mảng/chuỗi |
| V13 | 0,65769 | 0,3718 | Thêm nhãn vòng lặp từ V11 |
| V14 | 0,65769 | 0,3706 | Dừng ở chữ số 0, từ V13 |
| V15 | 0,66335 | 0,3695 | Hai ca vòng lặp, từ V13 |
| V16 | 0,65841 | Chưa chấm | Lọc nhãn logic, từ V13 |
| V17 | 0,67408 | Chưa chấm | Kiểm tra biến và cận vòng lặp |
| V17b | 0,67700 | Trùng V13 | Chỉ xét lỗi biên dịch đầu tiên |

Cột tổng hợp dùng 439 bài mô phỏng trên GCC 11. Hybrid bỏ 2 nhãn thuật toán ở bài loại trùng, đạt 0,3727. Hybrid 2 bỏ thêm 10 nhãn, đạt 0,65909 trên mô phỏng nhưng chỉ 0,3676 trên public. Cả 6 nhãn thuật toán dương tính mô phỏng đều thuộc dạng Armstrong, vắng ở các dạng vừa sửa.

V17b sửa một nhãn mẫu, giữ nguyên public. Gộp mọi nhãn của LoRA vào V13 làm Macro-F1 mẫu giảm từ 0,77674 xuống 0,56255. Thay vào đó, nhóm dùng 36 chương trình đối chứng. Cây quyết định dự đoán đúng loại hành vi ở 28/36 khi loại cả dạng đề đang xét khỏi huấn luyện. Đây là phân loại hành vi mô phỏng, khác với nhãn giảng viên.

---
# Phản hồi đúng mức trợ giúp
> Khi chỉ đổi lời nhận xét, điểm có thể tăng hoặc giảm dù nhãn lỗi giữ nguyên. Nhóm kiểm tra cả mức trợ giúp lẫn bằng chứng cho từng chẩn đoán.

## Từ nhãn đến lời nhận xét

Hệ thống học một bộ hồi quy logistic cho từng nhãn với trọng số lớp cân bằng, C bằng 0,5 và trọng số bài thật gấp ba bài mô phỏng. Khi dự đoán public, hệ thống học từ 32 bài thật và 439 bài mô phỏng, lọc nhãn thiếu bằng chứng rồi chọn câu theo mức và kết quả chạy. Để đánh giá nội bộ, nhóm lần lượt giữ riêng từng dạng đề thật hoặc các biến thể cùng gốc. Luật đã được phát triển trên mẫu nên kết quả này còn thiên lệch.

| Mức và số bài public | Minh họa với chương trình chỉ loại phần tử trùng liền kề |
|---|---|
| Mức 1 · 115 bài | Có ca thử chưa đạt. Em kiểm tra lại bài nhé. |
| Mức 2 · 163 bài | Bước lọc trùng còn giữ hai giá trị giống nhau khi có phần tử khác xen giữa. |
| Mức 3 · 50 bài | Em thử hai dãy 7, 7, 6 và 7, 6, 7. Khi xét số 7 thứ hai, chương trình đã so sánh với những phần tử nào? |

## Đổi văn bản và giữ nguyên nhãn

| Bản | So với | Thay đổi trong phản hồi | Public | Chênh lệch |
|---|---|---|---:|---:|
| V15b | — | Mốc so sánh | 0,5198 | — |
| V16a | V15b | Bỏ 38 trích dẫn GCC | 0,5252 | +0,0054 |
| V18a | V16a | Sửa 49 nhận xét biên dịch | 0,5229 | −0,0023 |
| V18b | V16a | Sửa 17 nhận xét đọc tệp P1 | 0,5282 | +0,0030 |
| V19 | V18b | Sửa 6 nhận xét P1 ở mức 2 | 0,5221 | −0,0061 |
| V20 | V18b | Sửa 6 bài loại trùng ở mức 3 | Chưa chấm | — |

Hybrid đổi 19 lời mức 1 và đạt 0,5297. Hybrid 2 giữ nguyên lời, chỉ bỏ nhãn logic ở 12 bài khi Task 2 cùng nhận diện lỗi cụ thể còn lại. Điểm đạt 0,5305. F1 nhãn trung bình trên mẫu tăng từ 0,81458 lên 0,83542. Hai bộ rỗng được tính 1.

V20 xuất phát từ V18b. Trong 33 bài loại trùng mức 3, nhóm bỏ qua hai bài mang nhãn lỗi biên dịch. Với 31 bài còn lại, 12 ca chính và 24 ca bổ sung phải cùng cho một kiểu lỗi ở cả hai mức tối ưu. Mười chương trình đối chứng đều cho kết quả dự kiến. Không mẫu thật nào thuộc nhóm này và 85 bài mô phỏng không kích hoạt quy tắc. Cần chấm mù sáu cặp nhận xét để đánh giá ích lợi cho người học.

---
# Sai số tập trung ở câu đọc tệp
> Hệ thống chấm thấp hơn tham chiếu ở cả bảy bài sai tổng điểm. Ba sai lệch lớn nhất đều thuộc nhóm bài danh sách liên kết có câu tiên quyết.

| Đo trên bài thật đã gắn nhãn | Armstrong | Danh sách | Tất cả |
|---|---:|---:|---:|
| Số bài | 17 | 15 | 32 |
| QWK của tổng điểm | 0,9535 | 0,7139 | 0,8375 |
| MAE của tổng điểm | 0,2353 | 1,4667 | 0,8125 |
| Khớp tổng điểm | 16/17 | 9/15 | 25/32 |
| Nhãn thừa / thiếu ở Task 2 | 7 / 4 | 2 / 0 | 9 / 4 |
| Nhãn thừa / thiếu ở Task 3 | 11 / 3 | 3 / 0 | 14 / 3 |

## Khi một phép kiểm tra quyết định nhiều câu

Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài vượt qua bước đọc tệp P1 và 8 bài bị chặn ở cả GCC 11 lẫn GCC 15. Tất cả tám bài bị chặn nhận 1 điểm. Trong đó, năm bài có điểm tham chiếu cao hơn 1. Ba sai lệch lớn nhất là 5, 6 và 8 điểm. Chỉ ba bài này đóng góp 125 trong tổng số 144 đơn vị sai số bình phương. Cả tám bài bị chặn đóng góp 127 đơn vị (88,2%).

!errors

Để kiểm tra giả thuyết lỗi do khởi tạo, nhóm đối chiếu hai cách truyền biến đếm, bằng 0 hoặc bằng số dòng. Mỗi cách chạy trên tệp gốc, tệp đảo thứ tự và tệp rút gọn. Không bài nào trong tám bài chuyển từ sai sang đúng ở cả ba tệp nhờ truyền sẵn số dòng. Ba bài vẫn gặp lỗi chuyển chuỗi thành số. Một bài khớp số lượng, tên và thứ tự ở cả hai cách, nhưng phép thử hẹp này chưa xác nhận ngày tháng và các trường lồng. Nhóm giữ quy tắc P1 và đề xuất giảng viên duyệt lại các bất đồng.

## Đầu ra giống nhau có thể do lỗi khác nhau

Bốn lượt bỏ sót của Task 2 đều ở Armstrong, gồm hai lỗi vòng lặp, một lỗi hàm và một lỗi logic. Dùng sai số mũ và dừng vòng lặp sớm đều có thể in False với số 153. Để phân biệt, nên đối chiếu thêm số một chữ số, số có chữ số 0 ở giữa và số có bốn chữ số. Ở Task 3, nhãn logic chiếm 7/14 lượt gán thừa. Khi bằng chứng chỉ cho thấy sai đầu ra, lời gợi ý nên nêu triệu chứng và yêu cầu kiểm tra thêm trước khi kết luận sai thuật toán.

---
# Độ ổn định của kết luận
> Ba phép kiểm tra dưới đây thay đổi lần lượt tập dùng để đo, môi trường biên dịch và thứ tự trình bày văn bản. Mỗi phép kiểm tra chỉ trả lời một câu hỏi.

## Bài có mã gần giống nhau có làm điểm tăng?

Bỏ chú thích và tệp không còn mã, sau đó so tập các cụm năm token liên tiếp bằng hệ số Jaccard, tức tỷ lệ kích thước giao trên hợp. Không có bản trùng nguyên văn giữa hai tập sau bước lọc. Một trong 32 bài có độ giống từ 0,85 trở lên với bài public. Giá trị lớn nhất là 0,88485. Mã khung chung có thể giải thích một phần độ giống.

| Chỉ số, giữ nguyên dự đoán | Đủ 32 bài | Bỏ một bài gần trùng |
|---|---:|---:|
| QWK chấm điểm | 0,8375 | 0,8311 |
| Macro-F1 phân loại | 0,77674 | 0,76340 |
| F1 nhãn phản hồi theo bài | 0,81458 | 0,81935 |

Phép thử chỉ thay tập tính điểm. Muốn đo ảnh hưởng khi huấn luyện, cần tách nhóm mã tương tự trước khi học lại.

## Quyết định P1 có lặp lại trên môi trường khác?

Trong 61 bài biên dịch được, GCC 11 chặn 40 bài ở P1 và GCC 15 chặn 38. Một luật do Claude Code đề xuất tăng từ 1 lên 5 hoặc 7 nếu hàm đọc tệp trả kết quả. QWK mẫu tăng từ 0,8375 lên 0,9518 hoặc 0,9714 nhờ ba bài đã dùng để đặt luật. Trên public, 14/15 bài không khớp đầy đủ ở bất kỳ lượt thử nào. Bài còn lại qua P1 nhưng chưa làm P2–P4. Nhóm giữ V15.

## Có nên bỏ nhãn ở bài điểm cao?

Trong 20 bài được đề xuất bỏ nhãn dựa trên điểm logic, chỉ hai bài qua tất cả bộ thử. Bản kết hợp Task 2 chỉ thử bỏ nhãn thuật toán ở hai bài đó. Với Task 3, bỏ nhãn và khen bài mức 1 giúp F1 nhãn theo bài tăng từ 0,81458 lên 0,87708 trên mẫu. Tuy nhiên, 24/28 bài public thuộc nhóm này trượt ca biên. Nhóm thử giữ nhãn và đổi 19 lời gợi ý. Hybrid 2 của Task 3 chỉ đổi nhãn ở 9 bài mức 2 và 3 bài mức 3.

## Mô hình đọc phản hồi có nhất quán?

Qwen2.5 7B so sánh 70 cặp nhận xét khác nhau giữa V13 và V15b. Mỗi cặp được ẩn tên và trình bày theo cả hai thứ tự, với seed 42 và nhiệt độ 0. Kết luận nhất quán khi mô hình chọn cùng phiên bản hoặc cùng đánh giá hòa ở cả hai lượt.

| Tiêu chí | Chọn V15b | Chọn V13 | Hòa | Đổi kết luận |
|---|---:|---:|---:|---:|
| Chẩn đoán | 1 | 0 | 11 | 58 |
| Sư phạm | 10 | 6 | 2 | 52 |

Khi chấm riêng từng nhận xét trên thang 0–3, mô hình cho V15b điểm cao hơn ở 7 bài, bằng ở 60 và thấp hơn ở 3. Kết quả theo cặp phụ thuộc mạnh vào thứ tự. Nên có hai giảng viên chấm độc lập, ghi độ đồng thuận và chỉ ra chẩn đoán nào thiếu căn cứ.

---
# Chi phí và khả năng triển khai
> Chi phí phụ thuộc vào việc đã có kết quả chạy chương trình và mô hình hay chưa. Phải tách thời gian tạo bằng chứng, huấn luyện và tính lại quyết định.

## Hai môi trường đo

Thí nghiệm LLM ban đầu dùng hai Xeon E5-2680 v4, RAM 64 GiB, RTX 2060 6 GiB, Windows và WSL Ubuntu 22.04. Nhật ký ghi PyTorch 2.14.1+cu126, Transformers 4.52.4 và PEFT 0.21.3. Hai dòng đầu lấy từ nhật ký, dòng ba đo lại trên RTX 2060. Hai dòng cuối đo trên Linux, Core i5-14400, RAM 32 GB và Python 3.12.14.

| Công đoạn | Khối lượng | Thời gian | Phạm vi |
|---|---|---:|---|
| Mistral 7B | 64 lượt | 916,9 s | Hai cấu hình lời nhắc |
| Huấn luyện LoRA | 3 vòng | 393,7 s | Đỉnh cấp phát 2.372 MiB |
| Suy luận LoRA | 360 bài | 25,27 s | Sau khi nạp, đã có đặc trưng |
| Tái lập bộ 07:00 | 328 bài | 65,13 s | Có cache và phiên bản nền |
| Tạo Task 3 V20 | 31 bài + 10 đối chứng | 9,44 s | Trung vị ba lần, đã có V18b |

LoRA có 157 bước cập nhật, 8 bước bị bỏ qua khi điều chỉnh độ lớn gradient. Chi phí API thương mại cho các lần huấn luyện và suy luận cục bộ là 0 USD. Chưa đo điện năng, thời gian xây bộ thử cho đề mới, khấu hao, phí công cụ phát triển và thời gian kiểm duyệt. Bảng không đo độ trễ từ lúc nhận một bài mới.

## Tái lập và vận hành

Lệnh python -m src.replay_hybrid dựng Hybrid và Hybrid 2 của Task 3 cùng Task 2 Hybrid sau khi tính lại V15/V13/V18b. Riêng bước dựng ba bản nền dùng cache. Hai lần trên WSL Ubuntu 22.04 với GCC 11.4 mất 74,33 và 73,09 giây, khớp cả ba SHA-256. Chế độ debug của thư viện C++ xác nhận ba ca vượt giới hạn mà lần chạy thường chỉ báo dừng. Nạp lại LoRA gốc trên RTX 2060 cho 3.600 xác suất khớp nhật ký ở độ chính xác float32. Trọng số lưu ngoài Git.

Ba lần tạo V20 mất 9,44, 9,30 và 9,48 giây. Mỗi lần gồm biên dịch, chạy đối chứng và kiểm tra tệp với GCC 15.2, C++11, hai mức tối ưu và bộ phát hiện hành vi không xác định UBSan. Cả ba tệp đều có cùng mã băm. Phép đo chỉ tính bước cập nhật từ V18b.

## Điều kiện trước khi dùng để chấm thật

Chỉ chạy mã sinh viên trong môi trường cách ly dùng một lần, giới hạn tài nguyên và đóng mạng. Khi thiếu môi trường hoặc hết thời gian, ghi trạng thái chưa xác định. Giảng viên cần xem các bài bất đồng P1, lỗi môi trường và bài có đề thiếu cận. Cần lưu ca thử, phiên bản và lý do cho điểm để sinh viên có thể yêu cầu xem xét lại.

---
# Kết luận và phạm vi sử dụng
> Có thể dùng hệ thống để đề xuất điểm và soạn nhận xét nháp. Bằng chứng hiện tại chưa đủ để giao toàn bộ quyết định chấm điểm cho hệ thống.

## Kết luận từ ba nhiệm vụ

Ở bài chấm điểm, kiểm thử theo từng phần giúp phân biệt kết quả đúng một phần với sai hoàn toàn. Sai số vẫn tập trung ở quyết định đọc tệp. Ở phân loại, tín hiệu Qwen giúp giảm bỏ sót trong đối chứng V7, nhưng lớp hiếm làm kết quả mẫu dễ dao động. Ở phản hồi, số nhãn thừa giảm sau lọc, còn chất lượng diễn đạt cần đánh giá độc lập.

Số bài public có nhãn khác nhau giữa Task 2 và 3 giảm từ 66 xuống 64 rồi 52/328 sau Hybrid 2, rồi tăng lên 54/328 với Contrast. Trong 8 mẫu ban đầu có bất đồng, chỉ Task 2 khớp toàn bộ ở 5 bài, chỉ Task 3 khớp ở 1 bài và cả hai đều sai ở 2 bài. Ngay cả khi đồng thuận, cả hai vẫn sai ở 7/24 bài.

## Các quyết định và bước kiểm chứng tiếp theo

Hai bản trước Contrast đều hạng 5/15. Task 2 Hybrid 2 giảm 0,0051. Task 3 Hybrid 3 thêm nhãn và câu về tên tệp cố định ở 4 bài mức 2, giảm 0,0107 còn 0,5198. Điểm tổng không tách được ảnh hưởng từng thay đổi. Loại lượt nộp nhầm Task 2 đạt 0,3797.

Ở hai mẫu lỗi chuyển chuỗi sang số, Qwen và Mistral đều đổi lựa chọn khi đảo thứ tự hai nhận xét có ví dụ truy xuất. Nhóm giữ lời cũ. Sau 40 ca đầu và 96 ca bổ sung, Contrast thêm nhãn thuật toán ở 2 bài chỉ loại trùng liền kề. Macro-F1 tăng từ 0,3727 lên 0,3798. Đổi riêng 3 gợi ý mức 3 giữ nguyên điểm hiển thị 0,5305.

## Nguồn và phương pháp đối chiếu

[1] Jiang, A. Q. và cộng sự (2023). Mistral 7B. arXiv:2310.06825.

[2] Hui, B. và cộng sự (2024). Qwen2.5-Coder Technical Report. arXiv:2409.12186.

[3] Hu, E. J. và cộng sự (2021). LoRA: Low-Rank Adaptation of Large Language Models. arXiv:2106.09685.

[4] Mitchell, M. và cộng sự (2019). Model Cards for Model Reporting. arXiv:1810.03993.

Nguồn số liệu gồm dữ liệu lớp, nhật ký, kiểm toán course_audit, các bảng public ngày 20 và 23/12/2026 và các phép thử cục bộ. Thẻ mô hình trình bày phạm vi sử dụng theo [4]. Mã nguồn và dự đoán chỉ lưu trong kho học phần có kiểm soát truy cập.

## Công cụ AI đã sử dụng

Nhóm dùng OpenAI Codex để hỗ trợ lập trình, thiết kế kiểm thử, phân tích số liệu, viết báo cáo và slide. Quy trình ml-research-paper hỗ trợ rà soát bằng chứng. Claude Code hỗ trợ đề xuất luật, lập trình và phản biện thí nghiệm. Mistral và Qwen chạy cục bộ cho các thí nghiệm mô tả trong báo cáo.
