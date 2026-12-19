# Chấm bài C++ và phản hồi tiếng Việt
> Kết hợp mô hình ngôn ngữ với kiểm thử chương trình để chấm điểm, nhận diện lỗi và đưa ra gợi ý phù hợp với người học.

## Câu hỏi nghiên cứu

Một chương trình in thiếu một số khi liệt kê các phần tử phân biệt. Chỉ nhìn độ dài đầu ra, ta chưa biết chương trình quên in số lượng hay đã bỏ qua phần tử có giá trị 0. Khi đã có kết quả kiểm thử, việc bổ sung mô hình ngôn ngữ giúp giảm bỏ sót lỗi đến mức nào?

Đồ án so sánh ba hướng cho bài C++11 gồm dùng lời nhắc, tinh chỉnh mô hình mở bằng LoRA và kết hợp mô hình với kết quả chạy cách ly. Ba đầu ra dùng chung bằng chứng nhưng có tiêu chí riêng. Nhóm lưu các phiên bản dự đoán kèm kết quả kiểm tra để so sánh trên cùng tập bài.

| Nhiệm vụ | Phiên bản | Chỉ số chính | Hạng public |
|---|---|---|---|
| Chấm theo sáu tiêu chí | V11 | QWK 0,9146 | 2/8 |
| Phân loại mười nhóm lỗi | V11 | Macro-F1 0,3665 | 1/8 |
| Phản hồi theo mức | V15b | Điểm 0,5198 | 2/8 |

## Kết quả và giới hạn

Trên 328 bài public, ba thứ hạng cho trung bình 1,67, đứng đầu trong tám tài khoản. Điểm chính thức do tập private quyết định. Trên 32 bài mẫu có nhãn, hệ thống chấm đúng tổng điểm của 25 bài. Riêng tám bài bị chặn ở câu đọc tệp chiếm 21 trong 26 điểm sai số tuyệt đối.

Phát hiện quan trọng nhất về dữ liệu là cả 32 đầu vào phản hồi mẫu chứa sẵn bộ nhãn cần dự đoán ở nhiệm vụ phân loại. Nếu dùng chung nguyên bản ghi, phép đo trên mẫu có thể hoàn hảo ngay cả khi hệ thống chưa đọc chương trình. Đồ án tách trường này khỏi đầu vào suy luận. Các phép đo trên mẫu phục vụ phát triển và được báo cáo riêng với điểm máy chủ.

## Phạm vi đánh giá

Nhóm phân tích dữ liệu ở trang 2–4, trình bày phương pháp và đối chứng ở trang 5–7, rồi xem xét kết quả và sai số ở trang 8–12. Hai trang cuối thảo luận chi phí, điều kiện triển khai và giới hạn. Mọi ví dụ minh họa đều được tạo riêng để tránh công bố bài làm của sinh viên.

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

Trong hai đề public, ba khoảng giá trị chỉ còn các số và tên biến cách nhau bằng khoảng trắng. Đề Armstrong mẫu ghi đủ cận từ 1 đến 10⁹. Cách biểu diễn public làm mất thông tin về việc có lấy hai đầu mút hay không. Có 58 bài Armstrong và 73 bài loại trùng dùng hai đề này, tức 131/328 bài, tương đương 39,9%.

Đây là số bài có nguy cơ bị diễn giải sai. Chưa có cơ sở nói cả 131 bài bị chấm sai. Nên lưu riêng cận dưới, cận trên và hai cờ bao hàm. Khi xuất đề, cần kiểm tra lại công thức và so với đề gốc trước khi sinh ca biên.

## 3. Tệp yêu cầu mức rộng hơn tập public

| Kiểm tra trên 700 mã | Số lượng | Quyết định |
|---|---:|---|
| Khớp mã và mức của public | 328 | Tạo đúng một đầu ra mỗi mã |
| Ngoài tập public đang xét | 372 | Giữ ngoài lần suy luận này |
| Mức mâu thuẫn giữa hai tệp | 0 | Nếu có, dừng để kiểm tra |

Phần dư không đủ để suy ra danh tính của tập private. Ghép theo mã thay vì vị trí dòng giúp tránh gán nhầm mức và sinh thừa dự đoán.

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

Bubblewrap tách tiến trình, không cấp mạng và giới hạn thời gian CPU, bộ nhớ, kích thước đầu ra. Nếu không thể khởi tạo môi trường cách ly, quy trình dừng. Bộ kiểm tra hành vi không xác định UBSan giúp phát hiện truy cập vượt biên, tràn số và đường chạy thiếu giá trị trả về. Cảnh báo đơn lẻ chưa chứng minh chương trình sai trên mọi đầu vào.

## Câu tiên quyết và điểm thành phần

Bài nhiều câu bắt đầu bằng P1 đọc tệp. Bộ chấm so số bản ghi, tên và thứ tự, rồi kiểm tra sâu hơn các trường ngày tháng và danh sách lồng khi giao diện cho phép. Nếu P1 bị xác định sai, các câu phụ thuộc không được cộng điểm. Hệ thống có thể gọi riêng chúng với dữ liệu giả lập để chẩn đoán.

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

Trong thí nghiệm truy xuất, 32 bài được chia bốn phần theo nhóm mã và đề. Khi dự đoán một phần, hệ thống chỉ lấy ví dụ từ ba phần còn lại. Hai bài gần nhất được chọn theo tổng độ lệch tuyệt đối giữa các đặc trưng kiểm thử. Trong cấu hình kết hợp, Qwen2.5-Coder 1.5B [2] ước lượng điểm và nguyên nhân chính, rồi xem xét lại trường hợp mơ hồ dựa trên quan sát.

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

## Thí nghiệm loại bỏ thành phần của Task 2 V11

Từ cùng mốc V10, bật riêng từng quy tắc rồi bật cả hai. Các giá trị là Macro-F1 trên bộ bằng chứng GCC 11. Một quy tắc phân biệt lời nhắc nhập với đầu ra sai. Quy tắc còn lại kiểm tra điều kiện chọn người lớn tuổi nhất.

| Thành phần được bật | 32 mẫu thật | 439 bài tổng hợp |
|---|---:|---:|
| Không bật quy tắc mới | 0,76340 | 0,65067 |
| Chỉ phân biệt lời nhắc nhập | 0,77674 | 0,65067 |
| Chỉ kiểm tra điều kiện | 0,76340 | 0,65159 |
| Cả hai quy tắc | 0,77674 | 0,65159 |

Một bài thật và ba bài tổng hợp thay đổi so với V10. Nhóm đã xem mẫu khi đặt luật. Các hàng V7 và LoRA lấy từ nhật ký thí nghiệm trước. Các hàng V10 và V11 được đối chiếu với báo cáo chạy hiện có. Chưa thể suy ra thứ tự các phương pháp trên đề chưa từng gặp.

---
# Chấm điểm theo sáu tiêu chí
> QWK public tăng từ 0,9029 lên 0,9146 qua hai lần cập nhật. Độ chính xác theo từng tiêu chí thay đổi theo các hướng khác nhau.

QWK phạt sai lệch theo bình phương khoảng cách và hiệu chỉnh theo mức bất đồng kỳ vọng từ hai phân phối điểm. MAE cho biết độ lệch tuyệt đối trung bình theo đơn vị điểm. Hai chỉ số cùng được tính trên tổng 0–10. Tỷ lệ khớp từng chiều giúp nhận diện nơi cần kiểm tra nhưng không cộng trực tiếp thành QWK.

Theo nhật ký trên cùng 32 mẫu, Qwen chấm trực tiếp đạt QWK 0,0309, MAE 3,3438. Bản kết hợp V2 đạt 0,7678 và 1,1562. V11 hiện đạt 0,8375 và 0,8125. Nhiều thành phần thay đổi đồng thời nên chưa thể gán toàn bộ mức tăng cho một kỹ thuật.

| Task 1 trên public | QWK | MAE | Số bài đổi so với mốc trước |
|---|---:|---:|---:|
| V6, 11:05 | 0,9029 | 0,9512 | Mốc so sánh |
| V8, 11:40 | 0,9090 | 0,9055 | 21/328 |
| V11, 12:01 | 0,9146 | 0,8567 | 25/328 |

## Kiểm tra bằng cặp đầu vào có cùng đáp án

Với bài loại trùng, thêm bản sao sau lần xuất hiện đầu tiên phải giữ nguyên danh sách kết quả. Với bài ghép tên, chỉ thay hậu tố của từ thứ hai không làm đổi tiền tố tối ưu. Bộ thử dùng 12 cặp cho mỗi chương trình được chọn và một bộ xác nhận độc lập. Một bài in đúng số lượng và tập giá trị nhưng sai thứ tự chỉ được ghi nhận phần logic đã làm được.

!rubric

## Đọc kết quả thận trọng

So với V8, V11 khớp thêm khoảng bảy lượt logic nhưng mất khoảng hai lượt độ phức tạp. Ở thí nghiệm V3 trước đó, trừ điểm 21 bài loại trùng có dấu hiệu chi phí bậc hai khiến QWK giảm từ 0,8973 xuống 0,8935. Giới hạn đầu vào và quy ước chấm quan trọng khi diễn giải độ phức tạp. V11 vẫn giữ nguyên các bài bị chặn P1. Trong 25 bài đổi tổng điểm, 19 bài tăng và 6 bài giảm. Bảng điểm gộp chưa cho biết bài nào được sửa đúng.

Trên 17 bài mẫu biên dịch được và đủ điều kiện kiểm tra, V11 có MAE 0,0588. Giữ điểm biên dịch và chất lượng mã, giao bốn chiều còn lại cho Qwen2.5 7B làm MAE tăng lên 1,5882 cả khi có và khi thiếu kết quả chạy. Tập con này loại các bài bị chặn P1 nên không đại diện cho cả lớp.

---
# Phân loại lỗi đa nhãn
> Một định dạng khác đáp án có thể do lời nhắc nhập, do thuật toán làm mất phần tử, hoặc do cả hai cùng xuất hiện.

## Đối chứng bằng hai dãy số

Xét ví dụ tự tạo dưới đây. Chương trình đếm và liệt kê các giá trị khác nhau theo thứ tự gặp đầu tiên. Thay số nhỏ nhất bằng 0, giữ nguyên số phần tử phân biệt. Mục tiêu là xác định khi nào lỗi dữ liệu bị gán nhầm thành lỗi trình bày.

| Ca thử | Đầu vào sau số lượng | Kết quả đúng | Kết quả giả định |
|---|---|---|---|
| Cơ sở | 31 32 31 | 2 31 32 | 2 31 32 |
| Thay 31 bằng 0 | 0 32 0 | 2 0 32 | 1 32 |

Đầu ra thứ hai vẫn có cấu trúc đếm hợp lệ. Phần tử 0 bị mất. V9 dùng 18 cặp như vậy để phân biệt hai nguyên nhân. V11 kiểm tra thêm lời nhắc xuất hiện trước khi đọc dữ liệu. Chỉ khi bỏ đúng lời nhắc và toàn bộ kết quả còn lại khớp, hệ thống mới xem xét gỡ nhãn nhập xuất.

## Kiểm tra giả thuyết ở bài danh sách

Khi đọc dữ liệu, tạo danh sách và xóa nút đều đúng nhưng hàm chọn người lớn tuổi nhất sai, hệ thống thử một thay đổi điều kiện trên bản sao tạm. Mã gốc phải sai ít nhất 5/10 ca và bản sao phải đúng 10/10. Mười chương trình đối chứng kiểm tra cả những trường hợp có thêm lỗi khác. Kết quả này phục vụ chẩn đoán, không chỉnh mã nộp của sinh viên.

| Task 2 | Macro-F1 | Micro-F1 | Phạm vi |
|---|---:|---:|---|
| V11, mẫu | 0,77674 | 0,85057 | 32 bài đã dùng phát triển |
| V9, public | 0,3631 | 0,4867 | Lịch sử bảng điểm |
| V11, public | 0,3665 | 0,4914 | 328 bài, hạng 1/8 |

V11 dự đoán 370 lượt nhãn, trong đó có 115 lượt logic và 79 lượt biên dịch. Có 87 bài nhận tập nhãn rỗng. Đây là phân bố đầu ra của mô hình. Chưa có phân bố nhãn thật để xác định tỷ lệ lỗi public.

---
# Phản hồi đúng mức trợ giúp
> Với cùng một lỗi, sinh viên có thể cần nhận ra triệu chứng, xác định nguyên nhân hoặc được gợi ý một cách tự kiểm tra.

## Từ nhãn đến lời nhận xét

Task 3 tự dự đoán nhãn. Bộ chọn dùng hồi quy logistic riêng cho từng nhãn với trọng số lớp cân bằng, C bằng 0,5 và trọng số mẫu thật gấp ba mẫu tổng hợp. Khi dự đoán public, hệ thống dùng 32 bài thật và 439 bài tổng hợp. Quy tắc bổ sung lọc nhãn thiếu bằng chứng. Bộ sinh chọn câu tiếng Việt từ loại lỗi, mức yêu cầu và quan sát khi chạy.

Khi đánh giá nội bộ, nhóm lần lượt giữ riêng một dạng đề thật hoặc tất cả biến thể của một chương trình gốc tổng hợp. Các luật đã được điều chỉnh dựa trên mẫu nên việc tách này chỉ ngăn mô hình hồi quy học trực tiếp trên chính bài đang đánh giá.

| Mức và số bài public | Minh họa tự tạo với dãy chứa số 0 |
|---|---|
| Mức 1 · 115 bài | Có trường hợp số lượng giá trị phân biệt in ra chưa đúng. |
| Mức 2 · 163 bài | Ở bước lọc phần tử trùng, giá trị 0 đầu tiên đã bị xem như một phần tử lặp. |
| Mức 3 · 50 bài | Hãy theo dõi trạng thái đánh dấu sau mỗi bước với dãy 0, 32, 0. Kiểm tra xem giá trị chưa gặp và giá trị 0 có bị biểu diễn giống nhau hay không. |

## Tách điểm nhãn khỏi chất lượng văn bản

So với V13, V15b thay 70 nhận xét và 15 bộ nhãn, trong đó 12 bài đổi cả hai. Khi chương trình in thêm lời nhắc trước lúc đọc, hệ thống kiểm tra tiền tố có cố định và phần trả lời có khớp qua nhiều ca thử hay không. Với lỗi đọc tệp, hệ thống chỉ thu hẹp chẩn đoán khi phát hiện tên tham số được đặt trong dấu nháy và được dùng như tên tệp cố định.

| Phép đo | V13 | V15b |
|---|---:|---:|
| F1 nhãn trung bình từng bài trên 32 mẫu | 0,75417 | 0,81458 |
| Bộ nhãn khớp hoàn toàn trên 32 mẫu | 15/32 | 18/32 |
| Lượt gán thừa / bỏ sót trên mẫu | 19 / 3 | 14 / 3 |
| Điểm Task 3 do máy chủ trả về | 0,5114 | 0,5198 |

F1 từng bài bằng 1 khi cả hai tập nhãn đều rỗng. Điểm public tăng 0,0084. Vì lời nhận xét và nhãn cùng thay đổi, chưa thể tách đóng góp từng phần. Bộ lọc tĩnh không gắn cờ câu nào trong 328 bài nhưng có thể bỏ sót câu tiết lộ cách giải bằng lời.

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

Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài vượt qua bước đọc tệp P1 và 8 bài bị chặn ở cả GCC 11 lẫn GCC 15. Tất cả tám bài bị chặn nhận 1 điểm. Trong đó, năm bài có điểm tham chiếu cao hơn 1. Ba sai lệch lớn nhất lần lượt là 5, 6 và 8 điểm. Bình phương khoảng cách khiến ba trường hợp này ảnh hưởng mạnh đến QWK.

!errors

Để kiểm tra giả thuyết lỗi do khởi tạo, nhóm đối chiếu hai cách truyền biến đếm, bằng 0 hoặc bằng số dòng. Mỗi cách chạy trên tệp gốc, tệp đảo thứ tự và tệp rút gọn. Không bài nào trong tám bài chuyển từ sai sang đúng ở cả ba tệp nhờ truyền sẵn số dòng. Ba bài vẫn gặp lỗi chuyển chuỗi thành số. Một bài khớp số lượng, tên và thứ tự ở cả hai cách, nhưng phép thử hẹp này chưa xác nhận ngày tháng và các trường lồng. Nhóm giữ quy tắc P1 và đề xuất giảng viên duyệt lại các bất đồng.

## Đầu ra giống nhau có thể do lỗi khác nhau

Bốn lượt bỏ sót của Task 2 đều ở Armstrong, gồm hai lỗi vòng lặp, một lỗi hàm và một lỗi logic. Dùng sai số mũ và dừng vòng lặp sớm đều có thể in False với số 153. Để phân biệt, nên đối chiếu thêm số một chữ số, số có chữ số 0 ở giữa và số có bốn chữ số. Với Task 3, riêng nhãn logic chiếm 7/14 lượt gán thừa trên mẫu.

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

Đây là thử độ nhạy khi tính điểm. Để đo ảnh hưởng ở khâu huấn luyện, cần chia nhóm mã tương tự trước khi học lại. Dữ liệu hiện có chưa đủ để kết luận xảy ra sao chép hay rò rỉ giữa hai tập.

## Quyết định P1 có lặp lại trên môi trường khác?

Trong 124 bài public nhiều câu, 63 bài không biên dịch ở cả hai môi trường. Với 61 bài còn lại, số bài bị chặn thay đổi từ 40 ở GCC 11 sang 38 ở GCC 15. Hai bài đổi trạng thái. Vì thư viện và điều kiện chạy cũng có thể khác, cần lưu phiên bản môi trường và chuyển các trường hợp bất đồng cho người chấm kiểm tra.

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

Thí nghiệm LLM ban đầu dùng hai Xeon E5-2680 v4, RAM 64 GiB, RTX 2060 6 GiB, Windows và WSL Ubuntu 22.04. Nhật ký ghi PyTorch 2.14.1+cu126, Transformers 4.52.4 và PEFT 0.21.3. Ba dòng đầu của bảng lấy từ nhật ký này. Dòng cuối đo lại trên Linux, Core i5-14400, RAM 32 GiB và Python 3.12.14.

| Công đoạn | Khối lượng | Thời gian | Phạm vi |
|---|---|---:|---|
| Mistral 7B | 64 lượt | 916,9 s | Hai cấu hình lời nhắc |
| Huấn luyện LoRA | 3 vòng | 393,7 s | Đỉnh cấp phát 2.372 MiB |
| Suy luận LoRA | 360 bài | 19,33 s | Sau khi nạp, đã có đặc trưng |
| Tái lập ba tệp | 328 bài | 45,95 s | Có cache và các phiên bản nền |

LoRA có 157 bước cập nhật, 8 bước bị bỏ qua khi điều chỉnh độ lớn gradient. Chi phí API thương mại cho các lần huấn luyện và suy luận cục bộ là 0 USD. Chưa đo điện năng, thời gian xây bộ thử cho đề mới, khấu hao, phí công cụ phát triển và thời gian kiểm duyệt. Bảng không đo độ trễ từ lúc nhận một bài mới.

## Tái lập và vận hành

Lệnh python -m src.replay_1201 --current chạy trong thư mục tạm với dữ liệu lớp, các phiên bản nền và bằng chứng đã lưu. Ba tệp kết quả trùng SHA-256 với bộ lưu lúc 15:09. Bước phân loại mất 31,57 giây, chủ yếu do chạy lại các phép thử bổ sung. Kho hiện tại không có bộ điều chỉnh LoRA đã huấn luyện và toàn bộ nhật ký thô của thí nghiệm cũ. Muốn kiểm chứng độc lập giai đoạn này phải huấn luyện lại.

## Điều kiện trước khi dùng để chấm thật

Chỉ chạy mã sinh viên trong môi trường cách ly dùng một lần, giới hạn tài nguyên và đóng mạng. Khi thiếu môi trường hoặc hết thời gian, ghi trạng thái chưa xác định. Giảng viên cần xem các bài bất đồng P1, lỗi môi trường và bài có đề thiếu cận. Cần lưu ca thử, phiên bản và lý do cho điểm để sinh viên có thể yêu cầu xem xét lại.

---
# Kết luận và phạm vi sử dụng
> Có thể dùng hệ thống để đề xuất điểm và soạn nhận xét nháp. Bằng chứng hiện tại chưa đủ để giao toàn bộ quyết định chấm điểm cho hệ thống.

## Kết luận từ ba nhiệm vụ

Ở bài chấm điểm, kiểm thử theo từng phần giúp phân biệt kết quả đúng một phần với sai hoàn toàn. Sai số vẫn tập trung ở quyết định đọc tệp. Ở phân loại, tín hiệu Qwen giúp giảm bỏ sót trong đối chứng V7, nhưng lớp hiếm làm kết quả mẫu dễ dao động. Ở phản hồi, số nhãn thừa giảm sau lọc, còn chất lượng diễn đạt cần đánh giá độc lập.

Có 3/6 bài mẫu không đạt điểm biên dịch nhưng vẫn được điểm chất lượng mã. Một trong năm bài tròn 10 có nhãn phong cách. Trong 328 bài public, hai bộ nhãn của Task 2 và 3 khác nhau ở 65 bài. Trước khi triển khai, cần kiểm tra lý do cho các chênh lệch này và giữ riêng tiêu chí cho điểm, chẩn đoán và trợ giúp.

## Hướng kiểm chứng tiếp theo

Ưu tiên một tập giữ riêng có đủ sáu dạng đề, có nhiều bài điểm trung bình và lỗi hiếm. Khóa quy tắc trước khi đo, tách theo đề và nhóm mã tương tự. Với P1, cố định giao diện và dùng chương trình đối chứng đúng, sai độc lập. Với phản hồi, đo riêng tỷ lệ tiết lộ lời giải, độ đúng nguyên nhân và mức hữu ích theo từng mức trợ giúp. Dừng dùng tự động khi gặp dạng đề chưa kiểm chứng.

## Nguồn và phương pháp đối chiếu

[1] Jiang, A. Q. và cộng sự (2023). Mistral 7B. arXiv:2310.06825.

[2] Hui, B. và cộng sự (2024). Qwen2.5-Coder Technical Report. arXiv:2409.12186.

[3] Hu, E. J. và cộng sự (2021). LoRA: Low-Rank Adaptation of Large Language Models. arXiv:2106.09685.

[4] Mitchell, M. và cộng sự (2019). Model Cards for Model Reporting. arXiv:1810.03993.

Số liệu lấy từ đề và dữ liệu lớp, nhật ký thí nghiệm, kiểm toán course_audit và bảng public ngày 19/12/2026. Thẻ mô hình riêng trình bày phạm vi sử dụng theo [4]. Mã nguồn và dự đoán chỉ lưu trong kho học phần có kiểm soát truy cập.

## Công cụ AI đã sử dụng

Nhóm dùng OpenAI Codex để hỗ trợ lập trình, thiết kế kiểm thử, phân tích số liệu, viết báo cáo và slide. Quy trình ml-research-paper hỗ trợ rà soát bằng chứng. Claude CLI hỗ trợ thí nghiệm và phản biện ở các vòng trước. Mistral và Qwen chạy cục bộ cho các thí nghiệm mô tả trong báo cáo.
