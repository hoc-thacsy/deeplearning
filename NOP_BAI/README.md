# Chọn tệp nộp và theo dõi thí nghiệm

**18/12/2026 · 14:44 · Task 2 tụt xuống hạng 3/7.** Ưu tiên [khôi phục Task 2 V7](01_TOT_NHAT/Task2_V7_0.3612/predictions.json) khi có lượt. [Bảng tổng ước tính](../BANG_XEP_HANG_3_TASK.md) vẫn ở hạng 2 nếu Task 1 và 3 giữ nguyên.

| Task | Hiện tại | Hạng | Tệp tốt nhất đã có điểm public |
|---|---:|---:|---|
| 2 · Macro-F1 | V8 · 0,3512 | 3 | [V7 · 0,3612](01_TOT_NHAT/Task2_V7_0.3612/predictions.json) |
| 1 · QWK | V3 · 0,8935 | 2 | [V2 · 0,8973](01_TOT_NHAT/Task1_V2_0.8973/predictions.json) |
| 3 · phản hồi | V6 · 0,4802 | 3 | [V6 · 0,4802](01_TOT_NHAT/Task3_V6_0.4802/predictions.json) |

Ảnh lúc 14:44 chỉ cập nhật Task 2. Điểm Task 1 và 3 lấy từ ảnh trước. Mã SHA-256 dùng để đối chiếu các tệp cục bộ. Ảnh không hiển thị mã của tệp trên máy chủ.

## Lượt nộp tiếp theo

V7 đạt 0,3612 lúc 14:34, cao hơn mốc hạng 2 hiện tại 0,0007. Giữ nguyên Task 1 và 3 khi khôi phục Task 2. Kiểm tra lượt còn lại theo [đề bài](../debai.md). Chưa có bản mới được khuyến nghị thay V7.

**[Task 2 V9](02_THU_NGHIEM/Task2_V9/predictions.json) chỉ là thí nghiệm.** V9 xuất phát từ V7. Bản này bỏ nhãn nhập/xuất ở hai bài loại trùng khi 36 ca đối chứng cho thấy cấu trúc đếm hợp lệ và có hiện tượng mất số 0. Chưa có điểm public.

Chạy lệnh dưới đây từ thư mục gốc để xác minh tệp. Công cụ phân biệt ba bản tốt nhất đã ghi điểm với V9 có trạng thái `TRIAL`. Đầu SHA-256 của V7 là `a9e64cef96f9`, còn V9 là `43c5af99c66d`.

```powershell
py -3.12 verify_submissions.py --task 2 --file NOP_BAI/01_TOT_NHAT/Task2_V7_0.3612/predictions.json
```

## Task 2 · Lịch sử và quyết định

| Bản | Macro-F1 public | Phương pháp và kết quả |
|---|---:|---|
| V1 | 0,3125 | UCB và luật giới hạn tối đa hai nhãn. Có thể bỏ sót lỗi cùng xuất hiện. |
| V2 | 0,3292 | Bỏ giới hạn, thêm cảnh báo GCC và kiểm tra mã. Tăng 0,0167. |
| V3 | 0,3484 | Thêm ca chạy và chẩn đoán UBSan, tách lỗi trình bày khỏi tính sai. Tăng 0,0192. |
| V4 | Chưa xác nhận | Bỏ 30 lượt nhãn hàm và toàn bộ 13 lượt nhãn biên so với V3. Mẫu thiếu nhãn biên nên chưa đủ căn cứ chọn. |
| V5 | 0,3304 | Trộn luật và hồi quy logistic học cả dữ liệu tổng hợp. Mô hình thêm 103 nhãn trên 83 bài sau bước luật. Giảm 0,0180 so với V3. Có nguy cơ gán thừa. |
| V6 | 0,3523 | Từ V3, phân biệt phần bỏ trống với lỗi hàm đã viết sau khi vượt P1. Đổi 10 bài, tăng 0,0039 so với V3. Micro-F1 0,4746. |
| **V7** | **0,3612** | Từ V6, bỏ nhãn hàm ở 11 ca GCC báo thiếu giá trị khi biên dịch. Thêm nhãn hàm ở 3 ca chuyển đổi dữ liệu và 2 ca thiếu giá trị trả về khi chạy. Tăng 0,0089. Micro-F1 0,4852. |
| V8 | 0,3512 | Thêm 4 nhãn hard-code. Macro-F1 giảm 0,0100 và Micro-F1 giảm 0,0030 xuống 0,4822. Đã lưu kho. |
| V9 | Chưa nộp | 32 mẫu không đổi. Trên 439 bài tổng hợp, Macro-F1 tăng 0,64856 → 0,65039. Ba ca cải thiện cùng một gốc. Bỏ nhóm đó, cả hai bản đạt 0,65058 trên 398 bài. Giữ V7. |

### Vì sao V8 giảm?

**Đã kiểm tra theo ID và tái tạo cả hai tệp từ cache.** Cùng 328 bài, tổng nhãn từ 374 lên 378. Nhãn hard-code từ 11 lên 15. Chín loại nhãn khác giữ nguyên trên từng bài, kể cả 114 lượt nhãn logic. Không có nhãn nào bị bỏ.

| Quy tắc riêng so với V7 | Bài đổi trên 32 mẫu | Bài đổi trên 439 bài tổng hợp | Bài đổi trên 328 bài public |
|---|---:|---:|---:|
| Tên CSV cố định | 0 | 0 | **4** |
| Giới hạn đọc 20 dòng | 0 | **5** | 0 |

**Lỗi quyết định.** V8 tự động thêm nhãn khi tìm thấy chuỗi tên tệp ở ngoài hàm main. Mã có thể nằm trong hàm phụ không được gọi hoặc thuộc câu khác. Trong bốn bài đổi, hai bài không biên dịch được, một bài dừng bất thường khi đọc và một bài trả đúng số lượng, tên theo thứ tự trên cả hai kích thước tệp nhưng sai một số trường. Bằng chứng này chưa xác nhận việc bỏ qua tham số tên tệp là nguyên nhân gây lỗi.

**Kiểm tra bằng điểm tổng.** Giả sử cùng tập chấm, Micro-F1 chuẩn không trọng số và đúng hai tệp trên. Gọi D là tổng số nhãn dự đoán và nhãn chuẩn ở V7. Khi thêm 4 nhãn, trong đó k nhãn đúng, Micro-F1 thay đổi một lượng (2k − 4 × F1 cũ)/(D + 4). Với F1 cũ 0,4852, chỉ cần một nhãn đúng là chỉ số đã tăng. Mức giảm xuống 0,4822 suy ra k = 0 ngay cả khi xét làm tròn. Nếu Macro-F1 là trung bình đều của 10 nhãn thì F1 riêng hard-code giảm xấp xỉ 0,1000. Đây là phân tích tổng hợp theo các giả định trên, không có nhãn chi tiết từ máy chủ.

**Vì sao kiểm thử cũ chưa đủ?** Macro-F1 trên 32 mẫu giữ 0,76340. Mức tăng 0,64856 → 0,65226 trên tập tổng hợp đến hoàn toàn từ nhánh 20 dòng. Bộ 20 ca C++11 tự tạo kiểm tra khả năng phát hiện cú pháp dùng tên cố định. Kết quả 20/20 chưa đo mức trùng khớp với cách gán nhãn của giảng viên.

**Kiểm tra bổ sung trong Bubblewrap.** Với hai bài biên dịch được, đã thử P1 lần lượt bằng tệp gốc, tệp đổi tên giữ nguyên nội dung, rồi tệp đổi tên có thứ tự bản ghi đảo ngược. Một bài khớp số lượng và thứ tự tên ở cả ba lần. Bài còn lại không xác nhận được ở cả ba lần. Phép thử này chỉ kiểm tra cách P1 đọc số lượng và tên, chưa kiểm tra mọi trường hay cách P2 gọi lại P1.

**Lần sau.** Giữ V7 làm đối chứng. Đo riêng từng quy tắc, kiểm tra xem quy tắc đổi bài public có tác động lên mẫu có nhãn hay không. Tách lỗi biên dịch, lỗi lúc chạy và hàm phụ không được gọi. Dùng đường dẫn cố định như tín hiệu chẩn đoán cho đến khi kiểm chứng được với nhãn mẫu. Nhánh nhập/xuất thử riêng trước đây cũng chưa thay đổi bài mẫu thật nào nên chưa đề xuất nộp.

[Kiểm tra đổi tên và đảo thứ tự tệp](../runs/improvements/task2_v8_readers.json) · [So sánh từng nhánh](../runs/improvements/task2_v8.json) · [Đối chứng tên tệp](../runs/improvements/task2_v8_filenames.json)

### Đối chiếu V6 và V7

| Kiểm tra cục bộ | Macro-F1 V6 → V7 | Micro-F1 V6 → V7 |
|---|---:|---:|
| 32 bài mẫu đã dùng xây luật | 0,75734 → 0,76340 | 0,83146 → 0,84091 |
| 439 bài tổng hợp từ 15 chương trình gốc | 0,59453 → 0,64856 | 0,70622 → 0,73823 |
| 142 bài thuộc tập trên có tối đa một biến đổi | 0,59538 → 0,65161 | 0,68750 → 0,71622 |

Mức tăng trên mẫu chỉ đến từ sửa một lần gán thừa. Khi lần lượt loại tất cả biến thể của từng chương trình gốc, Macro-F1 vẫn tăng ở 15/15 lần, từ +0,04728 đến +0,06506. Đây là phép kiểm tra độ nhạy trên dữ liệu tổng hợp. Luật đã được xem xét trên các tập này nên chưa có ước lượng độc lập cho public. Nhánh chuyển đổi có thêm 7 dương tính giả trên tập tổng hợp khi thử riêng.

[Đối chiếu V1–V6](../DOI_CHIEU_TASK2.md) · [Số liệu từng nhãn và từng thay đổi V7](../runs/improvements/task2_v7.json)

## Task 1 · Độ phức tạp và câu tiên quyết

| Bản | QWK public | Phương pháp và kết quả |
|---|---:|---|
| V1 | 0,8892 | Chấm theo luật và ca chạy. So đầu ra chặt có thể bỏ qua kết quả đúng một phần. |
| **V2** | **0,8973** | Chạy bổ sung, tách lỗi trình bày và lỗi tính toán. Đổi 4 bài, tăng 0,0081. MAE public 0,9939. |
| V3 | 0,8935 | Đo số lần thực thi khi tăng gấp đôi số phần tử phân biệt từ 256 đến 2.048. Giảm 0,0038 so với V2. |

Độ chính xác chiều complexity giảm 0,8720 → 0,8079, tương đương khoảng 21 lượt đúng trên 328 bài. Các chiều khác giữ nguyên. Không áp dụng lại quy tắc trừ điểm hàng loạt theo độ tăng số phép toán.

Đã chạy thêm 8.013 lượt ở hai cấu hình biên dịch trên 189 bài. Với 63 bài loại trùng, 27 bài có số lượt thực thi tăng ít nhất 3,5 lần mỗi lần nhân đôi, 9 bài tăng tối đa 2,5 lần, 27 bài chưa đủ bằng chứng. Hai chương trình đối chứng dùng bảng băm và quét lặp được phân biệt đúng. V3 giảm 1 điểm ở 21 bài, trong đó 18 bài từ 10 xuống 9. Giảng viên có thể chấp nhận cách quét bậc hai với n tối đa 10.000. Cần thêm mẫu loại trùng đã chấm để quyết định. Cả hai bản đạt QWK 0,7678 và MAE 1,1562 trên 32 bài mẫu vì tập này không có đề loại trùng.

**Kiểm tra P1.** Ba bài mẫu chênh 5–8 điểm khi P1 bị chặn. Thử CSV gốc và tên tệp thay thế xác nhận đúng số lượng, tên và thứ tự ở 27/27 bài đối chứng, chưa xác nhận được 7 bài mẫu và 30 bài public bị chặn có hàm để kiểm tra. Giữ điều kiện tiên quyết. Hướng tiếp theo là kiểm tra quy ước truyền số bản ghi và định dạng từng trường theo đề, sau đó đo lại trên mẫu có nhãn.

[Đối chiếu V1–V2](../DOI_CHIEU_TASK1_TASK3.md) · [Thống kê V3](../runs/improvements/task1_v3.json) · [Kiểm tra P1](../runs/improvements/p1_files.json)

## Task 3 · Thay từng yếu tố

| Bản | Điểm public | Phương pháp và kết quả |
|---|---:|---|
| V1 | 0,4756 | Phản hồi theo luật và UCB. |
| V2 | Chưa xác nhận | Bổ sung chẩn đoán cụ thể từ ca chạy. |
| V3 | Chưa xác nhận | Điều chỉnh lời nhận xét theo mức gợi ý và luật nhãn. |
| V4 | 0,4771 | Phân biệt bằng chứng P1 và lỗi ở từng phần, kết hợp nhãn với phản hồi có kiểm tra. Cao hơn V1 0,0015. |
| V5 | 0,2835 | Bỏ 103 lượt nhãn trên 83 bài và sửa 202 phản hồi, gồm toàn bộ 115 Level 1. Giảm 0,1936. Cả nhãn và câu chữ đều đổi nên chưa tách được nguyên nhân. |
| **V6** | **0,4802** | Giữ nhãn V4 và 278 phản hồi Level 1–2. Rút gọn 32/50 phản hồi Level 3. Tăng 0,0031 so với V4 và 0,1967 so với V5. |

V6 giảm số phản hồi Level 3 có nhiều câu “Em thử” từ 32 xuống 0. Độ dài trung bình giảm từ 71,76 xuống 57,02 từ. Trên 10 mẫu Level 3 dùng cùng luật nhãn, độ trùng từ tăng từ 0,14392 lên 0,14824. Chỉ số này chỉ mô tả văn bản. Chưa có bằng chứng về ngưỡng độ dài hoặc công thức chấm thực tế.

Sau V6, thử riêng một bản Level 2 chỉ nêu vị trí và biểu hiện có chứng cứ, giữ nguyên Level 1 và 3 của V6. Nếu cần đánh giá thay đổi nhãn, chỉ áp dụng ở bài mà phản hồi vẫn đúng với nhãn mới, giữ nguyên câu chữ và kiểm tra lại mức gợi ý. Tránh đổi đồng thời cả ba mức như V5.

[Rà soát mức giảm V5](../RA_SOAT_TASK3_V5.md) · [Số liệu V6](../runs/improvements/task3_v6.json)

## Tra cứu và tái lập

Để tái lập ba bản tốt nhất và dựng V9, chạy `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -V9`. Xem [cài đặt](../docs/REPRODUCE.md) và [phân tích V9](../docs/BAO_CAO_VI.md). Các lệnh bên dưới dành cho lịch sử trên máy có kho lưu trữ.

[Danh mục 36 tệp gốc và SHA-256](../runs/KHO_KHONG_NOP/danh_muc.csv) lưu đường dẫn và điểm. Kho `runs/KHO_KHONG_NOP` chứa 11 bản có điểm thấp hơn, 8 bản chưa xác nhận điểm, 3 bản trùng, 9 mẫu và 2 nháp. Hai bản đối chứng cũ ở `runs/v6/task2` và `runs/v5/task3` còn được giữ cho các script so sánh. Các bản vừa nộp đã rời thư mục thử nghiệm. Khi chọn tệp hãy mở lại theo liên kết ở đầu trang.

Chạy từ thư mục gốc dự án với dữ liệu và bộ nhớ đệm đang có. Tệp dự đoán và danh mục chỉ lưu cục bộ. Lệnh đầu xác minh các tệp theo danh mục, tạo lại bản sao tốt nhất nếu thiếu.

```powershell
py -3.12 submission_archive.py
py -3.12 task2_v7.py
py -3.12 task1_v3.py
py -3.12 task3_v6.py
py -3.12 task2_v8.py
py -3.12 verify_submissions.py
py -3.10 -m unittest -q
```

Nếu cần tạo lại kết quả chạy C++ bổ sung, chạy trong WSL có Bubblewrap trước bước Task 1.

```powershell
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u probe_task1_v3.py
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u check_p1_files.py
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u check_task2_v8.py
```

### Nhật ký lần nộp tiếp theo

Ghi mã bằng `Get-FileHash -Algorithm SHA256 -LiteralPath <đường-dẫn>`. Khi có điểm tốt hơn, giữ lại mốc cũ và đặt tên bản tốt mới kèm phiên bản và điểm. Dùng tên phiên bản mới nếu thay đổi thuật toán.

| Ngày giờ | Task và bản | Đầu SHA-256 | Thay đổi duy nhất | Trạng thái | Điểm chính và phụ | Giữ hoặc quay lại |
|---|---|---|---|---|---|---|
| 18/12 14:34 | Task 2 V7 | `a9e64cef96f9` | Nhãn hàm | Đã chấm | 0,3612 / 0,4852 | Giữ |
| 18/12 14:44 | Task 2 V8 | `f42b8cddbf0e` | Nhãn hard-code | Đã chấm | 0,3512 / 0,4822 | Quay lại V7 |
