# Kiểm toán dữ liệu và sai số ba task

**Bộ V15 / V13 / V16a lúc 07:00 ngày 20/12/2026.** Phân tích dùng 32 bài mẫu đã có nhãn và 328 bài public chưa có nhãn. Mỗi tập có cùng danh sách mã bài, đề và tệp nguồn giữa ba task. Các phép đo có nhãn bên dưới dùng tập mẫu đã được xem trong quá trình phát triển. Chưa có đánh giá độc lập trên private.

[Kiểm tra bổ sung hai bản V11](KIEM_TRA_V11.md) gồm kiểm thử đủ trường CSV ở P1, đối chiếu Macro-F1 từng nhãn và đánh giá ảnh hưởng của chương trình tổng hợp listB.

## 1. Khác biệt giữa các tập

| Dạng đề | Mẫu | Public |
|---|---:|---:|
| Số Armstrong | 17 | 58 |
| Danh sách liên kết | 15 | 31 |
| Ghép tên đăng nhập | 0 | 73 |
| Loại phần tử trùng | 0 | 73 |
| Cây tìm kiếm | 0 | 43 |
| Dữ liệu trận chiến | 0 | 50 |
| **Tổng** | **32** | **328** |

**Độ phủ.** Bốn dạng vắng mặt trên mẫu chiếm 239/328 bài public, tương đương 72,87%. Cả 360 bài đều thiếu nội dung nhật ký biên dịch và báo cáo kiểm thử trong đầu vào Task 1 và 2. Trong 328 bài public có 2 tệp trống, 2 tệp chỉ chứa chú thích và 1 bản trùng dư khi so sánh nguyên văn các tệp không rỗng. Nên cấp thêm bộ mẫu phân tầng theo dạng đề, môn học, khoảng điểm và loại lỗi. Tách các bài trống và bài chỉ có chú thích thành nhóm báo cáo riêng.

**Rò rỉ nhãn.** Trên 32/32 mẫu, trường nhãn lỗi ở đầu vào Task 3 trùng tập nhãn đáp án Task 2. Trên public, 0/328 đầu vào Task 3 có trường này. Nếu vô tình sao chép trường đó, phép đo trùng bộ nhãn trên mẫu sẽ đạt 100% dù chưa đọc bài. Nên loại trường này khỏi dữ liệu suy luận ở cả hai tập và dùng danh sách trắng trường đầu vào cho từng task. Phép đối chiếu này chỉ phục vụ kiểm toán.

**Điều kiện số bị mất toán tử.** Hai trong sáu đề public có ba khoảng số mà cận dưới, tên biến và cận trên chỉ cách nhau bằng khoảng trắng. Cụ thể, đề Armstrong có một khoảng và đề loại trùng có hai khoảng. Phạm vi ảnh hưởng là 58 + 73 = 131 bài, tương đương 39,94%. Đề Armstrong mẫu ghi rõ hai dấu so sánh. Kết quả đếm cho biết số bài dùng đề bị lỗi hiển thị. Chưa thể suy ra số bài bị chấm sai. Nên công bố thêm các cận dưới dạng dữ liệu có cấu trúc, kèm thuộc tính có lấy hai đầu mút hay không và kiểm thử quá trình chuyển đổi công thức.

**Mức phản hồi.** Trong 700 yêu cầu mức có đủ 328 bài public, tất cả khớp trường mức trong đề. Có 372 yêu cầu ngoài tập này. Phân bố Level 1, 2, 3 trong public lần lượt là 115, 163, 50. Phần dư có 62, 213, 97 yêu cầu. Không có yêu cầu Level 4. Chỉ tạo đầu ra cho tập bài thực sự được cấp. Không đủ thông tin để coi phần dư là tập private.

### Phân bố mức trợ giúp theo đề

| Dạng bài public | Mức 1 | Mức 2 | Mức 3 | Tổng |
|---|---:|---:|---:|---:|
| Armstrong | 46 | 1 | 11 | 58 |
| Ghép tên | 41 | 26 | 6 | 73 |
| Lọc trùng | 28 | 12 | 33 | 73 |
| Danh sách tướng | 0 | 31 | 0 | 31 |
| Cây tìm kiếm | 0 | 43 | 0 | 43 |
| Danh sách trận đánh | 0 | 50 | 0 | 50 |
| **Tổng** | **115** | **163** | **50** | **328** |

Cả 124 bài nhiều câu đều ở mức 2. Chúng chiếm 124/163 = 76,1% số bài mức 2, trong khi mức 1 và 3 chỉ có bài một câu. Ở mức 3, bài lọc trùng chiếm 33/50. Vì cấu trúc đề thay đổi theo mức, so sánh trực tiếp điểm hoặc độ dài giữa các mức có thể trộn hai ảnh hưởng. Cần tạo bộ đối chứng ở nhiều mức cho cùng mã nguồn, giữ cùng chẩn đoán và tách hai tiêu chí đúng nguyên nhân và đúng mức. Không điền điểm 0 cho tổ hợp thiếu dữ liệu.

Trong 163 đầu ra mức 2 của V15b, 38 có trích dẫn GCC ở cuối theo mẫu của bộ sinh. Trong đó 35 bài nhiều câu gồm 14 bài trận đánh, 13 danh sách tướng và 8 cây. Ba bài một câu chia đều cho ba dạng còn lại. Vì vậy [V16a](../results/NOP_BAI/README.md#task-3-v16a) chủ yếu thử trên lỗi biên dịch của bài nhiều câu. V16a còn 0/163 trích dẫn theo mẫu này. Điểm public tăng từ 0,5198 lên 0,5252. Chưa có bằng chứng cho thấy cả 38 câu trích dẫn đều tiết lộ lời giải.

## 2. Độ nhạy của thước đo

Có 41 lượt nhãn trên 32 mẫu, trong đó 4 bài không có lỗi. Số lượt dương theo từng lớp được thống kê dưới đây.

| Lớp | Số lượt | Lớp | Số lượt |
|---|---:|---|---:|
| Logic | 12 | Thuật toán | 4 |
| Biên dịch | 6 | Hard-code | 3 |
| Vòng lặp | 6 | Nhập/xuất | 2 |
| Hàm | 5 | Style | 2 |
| Mảng/chuỗi | 1 | Ca biên | 0 |

Bộ đánh giá cục bộ chia tổng F1 cho đủ 10 lớp và đặt F1 bằng 0 khi mẫu số bằng 0. Dự đoán đúng toàn bộ mẫu vẫn chỉ đạt Macro-F1 0,90000 vì lớp ca biên vắng mặt. Bắt đầu từ dự đoán hoàn hảo và xóa đúng một lượt nhãn, ta có kết quả sau.

| Thay đổi giả lập trên mẫu | Macro-F1 | Micro-F1 |
|---|---:|---:|
| Giữ nguyên tất cả nhãn | 0,90000 | 1,00000 |
| Bỏ một lượt lỗi logic | 0,89565 | 0,98765 |
| Bỏ lượt lỗi mảng/chuỗi duy nhất | 0,80000 | 0,98765 |

Cùng một lượt bỏ sót, mức giảm Macro-F1 khác nhau khoảng 23 lần. Nên công bố quy ước xử lý lớp vắng mặt, số lượt dương của từng lớp, Micro-F1 và Macro-F1 trên lớp có mặt kèm điểm chính. Chưa có căn cứ xác nhận máy chủ dùng cùng quy ước.

**Kiểm tra trùng lặp giữa hai tập.** Sau khi bỏ chú thích và loại tệp không còn mã, không có bản trùng nguyên văn giữa hai tập. So sánh Jaccard trên tập các cụm 5 token liên tiếp cho thấy 1/32 bài mẫu vượt ngưỡng 0,85 với bài public, giá trị lớn nhất 0,88485. Khi loại mẫu này khỏi phép tính và giữ nguyên mọi dự đoán khác, QWK Task 1 giảm từ 0,8375 xuống 0,8311. Macro-F1 Task 2 giảm từ 0,77674 xuống 0,76340. F1 trung bình từng bài của phần nhãn Task 3 tăng từ 0,81458 lên 0,81935. Mã khung cùng đề có thể tạo độ giống cao. Nên chia tập theo nhóm bài tương tự rồi lặp lại huấn luyện và đánh giá trước khi kết luận về rò rỉ.

## 3. Sai số trên mẫu

Hai mốc mới có cùng dự đoán trên 32 bài mẫu so với V11 của từng task tương ứng. Các luật mới nhắm vào ghép tên và lọc trùng, hai dạng vắng trên mẫu. Vì thế điểm public thay đổi dù điểm mẫu giữ nguyên.

| Đầu ra | Thước đo | Toàn bộ 32 | Armstrong 17 | Danh sách 15 |
|---|---|---:|---:|---:|
| Task 1 V15 | QWK | 0,8375 | 0,9535 | 0,7139 |
| Task 1 V15 | MAE | 0,8125 | 0,2353 | 1,4667 |
| Task 1 V15 | Khớp tổng điểm | 25 | 16 | 9 |
| Task 2 V13 | Khớp bộ nhãn | 22 | 9 | 13 |
| Task 2 V13 | Lượt thừa / thiếu | 9 / 4 | 7 / 4 | 2 / 0 |
| Task 3 V16a | Khớp bộ nhãn | 18 | 6 | 12 |
| Task 3 V16a | Lượt thừa / thiếu | 14 / 3 | 11 / 3 | 3 / 0 |

**Task 1.** Cả 7 sai lệch đều theo hướng chấm thấp. Danh sách liên kết chiếm 22/26 điểm sai lệch tuyệt đối. Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài qua P1 và 8 bài bị bộ kiểm tra P1 chặn ở cả hai môi trường GCC 11 và 15. Tám bài bị chặn đều được V15 cho 1 điểm, trong khi 5 bài có điểm tham chiếu trên 1. Nhóm này tạo 21/26 sai lệch tuyệt đối và 127/144 sai lệch bình phương toàn mẫu. Chênh lệch phản ánh sự bất đồng giữa phép thử và điểm tham chiếu. Cần đối chiếu giao diện P1, số bản ghi, tham số khởi tạo và tiêu chí của giảng viên trước khi thay đổi cơ chế tiên quyết. Trên 124 bài public nhiều phần, trạng thái P1 khác nhau ở 2 bài giữa hai môi trường.

Trong 38 bài public cùng bị chặn ở hai môi trường, không bài nào có tổng trên 1. Đây là kiểm tra điều kiện cần. Trong 20 bài nhiều câu trên 1 điểm, [đối chứng kiểm tra đủ trường](../results/runs/experiments/task1_v15/report.json) cho 7 trường hợp khớp đủ, 8 trường hợp không khớp đủ, 3 phụ thuộc đầu vào và 2 khác giao diện chuẩn. Nếu hạ cả 8 + 2 về 1 điểm, chưa biết ảnh hưởng trên public. Áp cùng biến thể thận trọng hơn trên mẫu làm hai bài thay đổi, QWK từ 0,8375 xuống 0,7156 và MAE từ 0,8125 lên 1,2812. Cần xác nhận cách gọi và quy ước chấm P1, giữ nguyên cơ chế tiên quyết.

**Đối chứng P1.** Cùng một hàm được gọi với số lượng ban đầu bằng 0 hoặc số dòng có sẵn, lần lượt trên CSV gốc, đảo thứ tự và rút gọn. Chỉ kiểm tra số bản ghi, tên, thứ tự. Trong tám bài mẫu bị chặn, ba bài luôn lỗi chuyển đổi số, một luôn sai số lượng, một sai số lượng rồi dừng bất thường khi đổi giá trị khởi tạo, một luôn dừng bất thường, một không thu được tín hiệu đếm và một vượt qua cả hai cách ở phép kiểm tra hẹp. Không có trường hợp chỉ đúng khi truyền sẵn số dòng trên cả ba tệp. Không dùng phép kiểm tra hẹp này để cộng điểm P1.

Trên 38 bài public cùng bị chặn, có 10 bài cây không có tham số đếm. Trong 28 bài còn lại, bốn thiếu kết quả, hai không đo đủ, 22 thất bại ở cả hai cách trên ba tệp. Không xem các bài thiếu bằng chứng là thất bại. Số liệu nằm tại `blocked_csv` của hai tập trong báo cáo tổng hợp.

Không nên tự động quy mọi bài không biên dịch về 0 điểm. Trong 6 bài mẫu có điểm biên dịch bằng 0, có 3 bài được 1 điểm chất lượng mã. Một trong 5 bài tròn 10 vẫn có nhãn style. Hai trường hợp này cho thấy cần giữ riêng rubric và phân loại lỗi.

**Task 2.** V13 đạt Macro-F1 0,77674 và Micro-F1 0,85057. Cả 4 lượt nhãn thiếu nằm ở Armstrong, gồm 2 lỗi vòng lặp, 1 lỗi hàm và 1 lỗi logic. Nên thêm các chương trình đối chứng cùng cho kết quả sai nhưng khác nguyên nhân, chẳng hạn sai số mũ và sai điều kiện dừng.

**Task 3.** V16a có 7/14 lượt gán thừa thuộc lớp logic. Trên public, bộ nhãn Task 2 và 3 khác nhau ở 66/328 bài. Kiểm tra tĩnh về mức phản hồi và lộ lời giải không gắn cờ bài nào trên cả hai tập. Đây là phép sàng lọc cú pháp. Điểm F1 phần nhãn 0,81458 là trung bình từng bài, tính 1 cho hai tập nhãn cùng rỗng. Cần giảng viên đánh giá mù nội dung phản hồi để đo độ đúng chẩn đoán và mức trợ giúp. Không dùng F1 này thay cho điểm Task 3 trên bảng xếp hạng.

## 4. Bất đồng giữa hai bộ nhãn

So sánh tập nhãn sau khi bỏ qua thứ tự. [Báo cáo 15:09](../results/runs/experiments/course_audit/report_1509.json) đếm được 67 bài khác nhãn khi so Task 2 V11 với Task 3 V15b. **Số mới là 66/328 (20,1%)** khi dùng V13 và V16a. Hai nhánh tối ưu cho mục tiêu khác nhau. Không có nhãn thật từng bài public để quyết định nhánh nào đúng hơn ở các trường hợp này.

| Dạng | Bất đồng | Số bài | Tỷ lệ |
|---|---:|---:|---:|
| Armstrong | 8 | 58 | 13,8% |
| Ghép tên | 17 | 73 | 23,3% |
| Lọc trùng | 16 | 73 | 21,9% |
| Danh sách tướng | 9 | 31 | 29,0% |
| Cây tìm kiếm | 6 | 43 | 14,0% |
| Danh sách trận đánh | 10 | 50 | 20,0% |

V13 dự đoán 371 lượt nhãn, 87 bài rỗng. V16a dự đoán 368 lượt, 89 bài rỗng. Trong 66 bài bất đồng, 64 bài có nhãn ở cả hai nhánh và hai bài chỉ có nhãn ở Task 2. Các nhóm thường khác nhau là logic (16), hàm (14) và ca biên (13). Một bài có thể khác nhiều nhãn. Task 2 dự đoán 13 lượt ca biên, Task 3 không dự đoán lượt nào, còn tập mẫu không có ca dương. Cần tập kiểm tra ca biên có nhãn độc lập trước khi thay đổi bộ lọc hoặc chia sẻ nhãn.

Trên 32 mẫu, so bộ nhãn với đáp án Task 2 giúp đánh giá phần chẩn đoán. Trong tám bài bất đồng, chỉ Task 2 đúng trọn bộ ở năm bài, chỉ Task 3 đúng ở một bài và cả hai cùng sai ở hai bài. Trong 24 bài đồng thuận, hai nhánh cùng sai ở bảy bài. Có thể ưu tiên rà các bất đồng nhưng vẫn phải lấy mẫu ngẫu nhiên trong nhóm còn lại. Kết quả gợi ý không nên tự động chép nhãn giữa hai nhiệm vụ.

## 5. Tái lập và bảo mật

Cần [dữ liệu môn học](../data/README.md) và hai bộ cache đã lưu. Chương trình đọc ba tệp public từ manifest, đối chiếu SHA-256, kiểm tra tập mã bài, định dạng và dấu vết đầu vào. Với mẫu Task 2, chương trình dựng lại V11 bằng cache GCC 11, áp dụng luật V13 và so sánh hai chỉ số với báo cáo thí nghiệm. Phép thử bổ sung của bộ phân loại chạy trong Bubblewrap. Phần đo Task 3 chỉ dùng nhãn tham chiếu của Task 2 để đánh giá sau suy luận.

```bash
.venv/bin/python -m src.portable_results restore
.venv/bin/python -m unittest -q tests.test_course_audit
.venv/bin/python -m src.experiments.course_audit
```

[Tệp kết quả lúc 07:00 ngày 20/12](../results/runs/experiments/course_audit/report_20261220.json), chỉ chứa số liệu tổng hợp và nguồn phép đo. Chương trình từ chối ghi mã bài, văn bản tự do và các bản ghi dự đoán vào tệp này.
