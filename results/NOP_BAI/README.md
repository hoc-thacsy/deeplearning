# Tệp đang được chấm và tệp dự phòng

**25/12 lúc 00:13 · [Proof25 giảm còn 0,3779, hạng 5/15](../../docs/THU_NGHIEM_25_12.md).** Nếu chưa khôi phục và còn lượt, nộp lại [Task 2 Order24 · 0,3820](01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Không nộp lại Proof25. Giữ Task 3 ở 0,5320, chưa xác định tệp. Kiểm tra bằng `python3 -S -m src.handoff`.

## Lịch sử đến ngày 24/12

**24/12/2026 lúc 22:24 · Task 2 hạng 4/15.** Giữ [Order24 · 0,3820](01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Chỉ thử [Focus24](02_THU_NGHIEM/Task2_Focus24/predictions.json) nếu còn lượt khôi phục. [Trang hỏi Gemini, phản biện và kiểm chứng](../../docs/GEMINI_24_12.md) · [Huấn luyện LoRA và ba task](../../docs/THU_NGHIEM_24_12.md).

**Cập nhật 16:28 ngày 23/12/2026** · Task 1 đang hiển thị Claude V6 · 0,9266. Bản tốt nhất vẫn là [Claude V4 · 0,9283](01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json), thay cho V15 nêu ở dưới. [Các lượt Task 1](../../docs/TASK1_CLAUDE_23_12.md).

**Lượt mới nhất ngày 23/12 lúc 16:36 và 16:37** · [Task 2 Contrast 0,3798](01_TOT_NHAT/Task2_Contrast_0.3798/predictions.json) và [Task 3 Contrast 0,5305](01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json), cùng hạng 4/15. Task 3 đồng điểm với Hybrid 2. [Nhật ký](03_DA_NOP/2026-12-23_Contrast/manifest.json) · [Kế hoạch](../../docs/DOI_CHUNG_LOC_TRUNG.md). Kiểm tra bằng `python -m src.contrast_archive`.

## Lịch sử trước Hybrid

**Bảng trước V19 ngày 20/12/2026 lúc 10:44** · Hạng tổng 1/9 public, hạng trung bình 1,33. [Bảng điểm](../BANG_XEP_HANG_3_TASK.md) · [Kế hoạch 21/12](../../docs/KE_HOACH_TOP_1.md) · [Bàn giao](../../docs/BAN_GIAO_PC.md).

| Task | Tệp tại mốc 10:44 trước V19 | Bản có điểm cao nhất từng task | SHA-256 bản tốt nhất |
|---|---|---|---|
| 1 | [V15 · 0,9180](03_DA_NOP/2026-12-20_1044/Task1_V15_0.9180/predictions.json) | [V15 · 0,9180](01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | `1a077c1536b8` |
| 2 | [V15 · 0,3695](03_DA_NOP/2026-12-20_1044/Task2_V15_0.3695/predictions.json) | [V13 · 0,3718](01_TOT_NHAT/Task2_V13_0.3718/predictions.json) | `e1bb446a533e` |
| 3 | [V18b · 0,5282](03_DA_NOP/2026-12-20_1044/Task3_V18b_0.5282/predictions.json) | [V18b · 0,5282](01_TOT_NHAT/Task3_V18b_0.5282/predictions.json) | `d59855d5380f` |

**Task 2** · [V15](../../docs/TASK2_V15.md) có đầu SHA-256 `78c05e4e3894`. So với V13, Macro-F1 giảm 0,0023 và Micro-F1 giảm 0,0016. V13 là mốc trước Hybrid. [Lượt nhầm 0,3797](../../docs/RA_SOAT_NOP_NHAM_TASK2.md) đã được thay thế và bị loại khỏi so sánh.

**Task 3** · Bản tốt nhất trước Hybrid là [V18b](../../docs/TASK3_V18.md). Điểm tăng 0,0053 so với V18a và 0,0030 so với V16a. Không ghép lại 49 sửa đổi của V18a. [V19 đã chấm](03_DA_NOP/2026-12-20_Task3_V19/Task3_V19_0.5221/predictions.json) được lưu riêng.

**Thử nghiệm chưa có điểm public** · [Task 1 V18](02_THU_NGHIEM/Task1_V18/predictions.json), [Task 2 V16](02_THU_NGHIEM/Task2_V16/predictions.json), [Task 3 V20](02_THU_NGHIEM/Task3_V20/predictions.json). Xem [phép thử ba nhiệm vụ](../../docs/DOI_CHUNG_3_TASK_20_12.md) và [sáu phản hồi mới ở V20](../../docs/TASK3_V20.md).

Chạy `python -m src.handoff` để xem đường dẫn từng tệp. [Bộ lúc 10:44](03_DA_NOP/2026-12-20_1044/manifest.json) lưu thời gian hai lượt mới và để trống giờ nộp lại Task 1 vì ảnh không có thông tin này. [Bộ dự phòng](01_TOT_NHAT/manifest.json) và [ZIP](01_TOT_NHAT/V15_V13_V18b.zip) ghép các mốc cao nhất trong các lượt đúng tệp. Chỉ tải lên `predictions.json` của task đã chọn. Lệnh kiểm tra không gửi bài.

## Task 3 V16a · Mốc 07:00

V16a được đối chiếu theo trình tự bàn giao và tệp mở khi nhận ảnh 07:00. Ảnh không có tên tệp hay SHA-256. Từ V15b lên V16a, điểm tăng 0,0054 và hạng từ 2 lên 1. V16a bỏ 38 trích dẫn GCC ở cuối phản hồi mức 2, giữ nguyên chẩn đoán và nhãn. [Mã tạo tệp](../../src/experiments/task3_v16a.py) · [Bản lưu 07:00](03_DA_NOP/2026-12-20_0700/manifest.json).

## Bộ đã chấm ngày 19/12/2026

**[Hạng 1/9 public ngày 19/12 lúc 20:21](../BANG_XEP_HANG_3_TASK.md)**. Trung bình 1,67. Cả ba tệp có sẵn sau khi clone kho riêng tư. Mỗi task dùng đúng một `predictions.json`.

| Tệp đang tính điểm | Điểm public | So với 20:03 | Hạng | Đầu SHA-256 |
|---|---:|---:|---:|---|
| [Task 1 V15](01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | 0,9180 | Giữ nguyên | 2 | `1a077c1536b8` |
| [Task 2 V13](01_TOT_NHAT/Task2_V13_0.3718/predictions.json) | 0,3718 | +0,0053 | 1 | `e1bb446a533e` |
| [Task 3 V15b](01_TOT_NHAT/Task3_V15b_0.5198/predictions.json) | 0,5198 | Giữ nguyên | 2 | `f2855ec37a9a` |

[ZIP cả ba tệp](01_TOT_NHAT/V15_V13_V15b.zip) · [Điểm, giờ nộp và SHA-256](03_DA_NOP/2026-12-19_2021/manifest.json) · [Bản sao 20:21](03_DA_NOP/2026-12-19_2021/) · [Bản sao 20:19](03_DA_NOP/2026-12-19_2019/) · [Bản sao 20:03](03_DA_NOP/2026-12-19_2003/) · [Bản sao 15:09](03_DA_NOP/2026-12-19_1509/) · [Bản sao 12:01](03_DA_NOP/2026-12-19_1201/) · [Bản sao 11:40](03_DA_NOP/2026-12-19_1140/) · [Bản sao 11:05](03_DA_NOP/2026-12-19/). Các mã băm kiểm tra tệp trên máy. Ảnh người học gửi xác nhận điểm và thứ hạng.

Chạy `python -m src.verify_submissions --current` để kiểm tra trên máy mới. Chỉ cần Python 3.10 trở lên. Khi có dữ liệu lớp, lệnh kiểm tra thêm định dạng và các mức yêu cầu. Xem [cách lấy lại kết quả thí nghiệm](../../docs/REPRODUCE.md).

## Lịch sử lúc 15:09

[Task 1 V14](02_THU_NGHIEM/Task1_V14/predictions.json) chỉ dùng để nghiên cứu. [Phân tích sai số và cận QWK](../../docs/TASK1_V14.md) cho thấy tệp này chưa đủ để bắt kịp 0,9286 theo giả định chấm trên toàn bộ 328 bài. Tại mốc này nhóm giữ V11.

[Task 3 V15b](02_THU_NGHIEM/Task3_V15b/predictions.json) đã được nộp. Hai vị trí đầu cùng hiển thị 0,5198. Chưa rõ quy tắc phân hạng khi điểm hiển thị bằng nhau. [Thử nghiệm trước lần nộp](../../docs/THU_NGHIEM_16.md).

## Lịch sử 12:01 ngày 19/12

[Bộ V11/V11/V13](03_DA_NOP/2026-12-19_1201/) đạt lần lượt 0,9146, 0,3665 và 0,5114. So với 11:40, Task 1 tăng 0,0056 và Task 3 tăng 0,0015. Các đối chứng chưa nộp gồm [Task 3 V14](../../docs/TASK3_V14.md), [V15](02_THU_NGHIEM/Task3_V15/predictions.json), [Task 1 V12](../../docs/TASK1_V12.md) và [Task 1 V13](02_THU_NGHIEM/Task1_V13/predictions.json).

## Lịch sử 11:40 ngày 19/12

[Bộ V8, V11, V12](03_DA_NOP/2026-12-19_1140/) đạt 0,9090 / 0,3665 / 0,5099. Hạng tổng 1/8. Bản sao này giữ nguyên ba dự đoán và ZIP đã xác minh.

## Lịch sử 11:05 ngày 19/12

| Tệp đã nộp | Điểm public | Thay đổi | Hạng | SHA-256 rút gọn |
|---|---:|---:|---:|---|
| [Task 1 V6](03_DA_NOP/2026-12-19/Task1_V6_0.9029/predictions.json) | 0,9029 | +0,0038 | 2 | `a7a72546be34` |
| [Task 2 V11](03_DA_NOP/2026-12-19/Task2_V11_0.3665/predictions.json) | 0,3665 | +0,0034 | 1 | `672d3fa415c7` |
| [Task 3 V9b](03_DA_NOP/2026-12-19/Task3_V9b_0.4634/predictions.json) | 0,4634 | −0,0168 | 4 | `ea9b5959106e` |

[Đối chiếu V8 và V12](../../docs/CAI_TIEN_V8_V12.md). Bản Task 3 V6 đạt 0,4802 ngày 18/12 đã mất tệp gốc. Các tệp tạo lại từ mã cũ khác mã băm.

## Task 2 · Lịch sử và quyết định

| Bản | Macro-F1 public | Phương pháp và kết quả |
|---|---:|---|
| V1 | 0,3125 | UCB và luật giới hạn tối đa hai nhãn. Có thể bỏ sót lỗi cùng xuất hiện. |
| V2 | 0,3292 | Bỏ giới hạn, thêm cảnh báo GCC và kiểm tra mã. Tăng 0,0167. |
| V3 | 0,3484 | Thêm ca chạy và chẩn đoán UBSan, tách lỗi trình bày khỏi tính sai. Tăng 0,0192. |
| V4 | Chưa xác nhận | Bỏ 30 lượt nhãn hàm và toàn bộ 13 lượt nhãn biên so với V3. Mẫu thiếu nhãn biên nên chưa đủ căn cứ chọn. |
| V5 | 0,3304 | Trộn luật và hồi quy logistic học cả dữ liệu tổng hợp. Mô hình thêm 103 nhãn trên 83 bài sau bước luật. Giảm 0,0180 so với V3. Có nguy cơ gán thừa. |
| V6 | 0,3523 | Từ V3, phân biệt phần bỏ trống với lỗi hàm đã viết sau khi vượt P1. Đổi 10 bài, tăng 0,0039 so với V3. Micro-F1 0,4746. |
| V7 | 0,3612 | Từ V6, bỏ nhãn hàm ở 11 ca GCC báo thiếu giá trị khi biên dịch. Thêm nhãn hàm ở 3 ca chuyển đổi dữ liệu và 2 ca thiếu giá trị trả về khi chạy. Tăng 0,0089. Micro-F1 0,4852. |
| V8 | 0,3512 | Thêm 4 nhãn hard-code. Macro-F1 giảm 0,0100 và Micro-F1 giảm 0,0030 xuống 0,4822. Đã lưu kho. |
| V9 | 0,3631 | Bỏ hai nhãn nhập/xuất so với V7, tăng 0,0019. So với V8 còn gỡ bốn nhãn hard-code, tăng tổng cộng 0,0119. 32 mẫu không đổi. Trên 439 bài tổng hợp, Macro-F1 tăng 0,64856 → 0,65039. Ba ca cải thiện cùng một gốc. Bỏ nhóm đó, cả hai bản đạt 0,65058 trên 398 bài. Micro-F1 public đạt 0,4867, tăng 0,0015 so với V7. |
| V11 | 0,3665 | [Phân biệt lời nhắc và lỗi điều kiện](../../docs/TASK2_V11.md). Tăng 0,0034 so với V9. |
| V12 | 0,3659 | Giảm 0,0006 so với V11. |
| **V13** | **0,3718** | [Kiểm tra vòng lặp](../../docs/TASK2_V12.md). Tăng 0,0053 so với V11. |

Các thống kê bên dưới tóm tắt đợt cũ. Một số tệp trong thư mục improvements của máy cũ chỉ còn tên và số liệu trích dẫn.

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

**Kết luận sau V8.** Giữ V7 làm đối chứng. Đo riêng từng quy tắc, kiểm tra xem quy tắc đổi bài public có tác động lên mẫu có nhãn hay không. Tách lỗi biên dịch, lỗi lúc chạy và hàm phụ không được gọi. Dùng đường dẫn cố định như tín hiệu chẩn đoán cho đến khi kiểm chứng được với nhãn mẫu. Nhánh nhập/xuất thử riêng trước đây cũng chưa thay đổi bài mẫu thật nào nên chưa đề xuất nộp.

Kiểm tra đổi tên và đảo thứ tự tệp (`task2_v8_readers.json`) · So sánh từng nhánh (`task2_v8.json`) · Đối chứng tên tệp (`task2_v8_filenames.json`)

### Đối chiếu V6 và V7

| Kiểm tra cục bộ | Macro-F1 V6 → V7 | Micro-F1 V6 → V7 |
|---|---:|---:|
| 32 bài mẫu đã dùng xây luật | 0,75734 → 0,76340 | 0,83146 → 0,84091 |
| 439 bài tổng hợp từ 15 chương trình gốc | 0,59453 → 0,64856 | 0,70622 → 0,73823 |
| 142 bài thuộc tập trên có tối đa một biến đổi | 0,59538 → 0,65161 | 0,68750 → 0,71622 |

Mức tăng trên mẫu chỉ đến từ sửa một lần gán thừa. Khi lần lượt loại tất cả biến thể của từng chương trình gốc, Macro-F1 vẫn tăng ở 15/15 lần, từ +0,04728 đến +0,06506. Đây là phép kiểm tra độ nhạy trên dữ liệu tổng hợp. Luật đã được xem xét trên các tập này nên chưa có ước lượng độc lập cho public. Nhánh chuyển đổi có thêm 7 dương tính giả trên tập tổng hợp khi thử riêng.

[Đối chiếu V1–V6](../../archive/docs/DOI_CHIEU_TASK2.md) · Số liệu từng nhãn và từng thay đổi V7 (`task2_v7.json`)

## Task 1 · Độ phức tạp và câu tiên quyết

| Bản | QWK public | Phương pháp và kết quả |
|---|---:|---|
| V1 | 0,8892 | Chấm theo luật và ca chạy. So đầu ra chặt có thể bỏ qua kết quả đúng một phần. |
| V2 | 0,8973 | Chạy bổ sung, tách lỗi trình bày và lỗi tính toán. Đổi 4 bài, tăng 0,0081. MAE public 0,9939. |
| V3 | 0,8935 | Đo số lần thực thi khi tăng gấp đôi số phần tử phân biệt từ 256 đến 2.048. Giảm 0,0038 so với V2. |
| V4 | 0,8991 | Kiểm tra độc lập sau P1, thay đổi hai tổng điểm so với V2, tăng 0,0018. |
| V6 | 0,9029 | [Đối chiếu ca biên và hiệu năng](../../docs/TASK1_V6.md). Tăng 0,0038 so với V4. |
| **V8** | **0,9090** | [Kiểm tra logic và ca biên bổ sung](../../docs/CAI_TIEN_V8_V12.md). MAE 0,9055. |

Độ chính xác chiều complexity giảm 0,8720 → 0,8079, tương đương khoảng 21 lượt đúng trên 328 bài. Các chiều khác giữ nguyên. Không áp dụng lại quy tắc trừ điểm hàng loạt theo độ tăng số phép toán.

Đã chạy thêm 8.013 lượt ở hai cấu hình biên dịch trên 189 bài. Với 63 bài loại trùng, 27 bài có số lượt thực thi tăng ít nhất 3,5 lần mỗi lần nhân đôi, 9 bài tăng tối đa 2,5 lần, 27 bài chưa đủ bằng chứng. Hai chương trình đối chứng dùng bảng băm và quét lặp được phân biệt đúng. V3 giảm 1 điểm ở 21 bài, trong đó 18 bài từ 10 xuống 9. Giảng viên có thể chấp nhận cách quét bậc hai với n tối đa 10.000. Cần thêm mẫu loại trùng đã chấm để quyết định. Cả hai bản đạt QWK 0,7678 và MAE 1,1562 trên 32 bài mẫu vì tập này không có đề loại trùng.

**Kiểm tra P1.** Ba bài mẫu chênh 5–8 điểm khi P1 bị chặn. Thử CSV gốc và tên tệp thay thế xác nhận đúng số lượng, tên và thứ tự ở 27/27 bài đối chứng, chưa xác nhận được 7 bài mẫu và 30 bài public bị chặn có hàm để kiểm tra. Giữ điều kiện tiên quyết. Hướng tiếp theo là kiểm tra quy ước truyền số bản ghi và định dạng từng trường theo đề, sau đó đo lại trên mẫu có nhãn.

[Đối chiếu V1–V2](../../archive/docs/DOI_CHIEU_TASK1_TASK3.md) · Thống kê V3 (`task1_v3.json`) · Kiểm tra P1 (`p1_files.json`)

## Task 3 · Thay từng yếu tố

| Bản | Điểm public | Phương pháp và kết quả |
|---|---:|---|
| V1 | 0,4756 | Phản hồi theo luật và UCB. |
| V2 | Chưa xác nhận | Bổ sung chẩn đoán cụ thể từ ca chạy. |
| V3 | Chưa xác nhận | Điều chỉnh lời nhận xét theo mức gợi ý và luật nhãn. |
| V4 | 0,4771 | Phân biệt bằng chứng P1 và lỗi ở từng phần, kết hợp nhãn với phản hồi có kiểm tra. Cao hơn V1 0,0015. |
| V5 | 0,2835 | Bỏ 103 lượt nhãn trên 83 bài và sửa 202 phản hồi, gồm toàn bộ 115 Level 1. Giảm 0,1936. Cả nhãn và câu chữ đều đổi nên chưa tách được nguyên nhân. |
| V6 | 0,4802 | Giữ nhãn V4 và 278 phản hồi Level 1–2. Rút gọn 32/50 phản hồi Level 3. Tăng 0,0031 so với V4 và 0,1967 so với V5. |
| V7 | 0,4611 | Giữ nguyên nhãn, sửa 57 phản hồi Level 2, giảm 0,0191. Đã lưu kho. |
| V9b | 0,4634 | [Gợi ý dựa trên dấu vết](../../docs/TASK3_V9.md). Giảm 0,0168 so với V6. |
| **V12** | **0,5099** | [Đối chiếu chẩn đoán với kết quả chạy](../../docs/CAI_TIEN_V8_V12.md), tăng 0,0465. |

V6 giảm số phản hồi Level 3 có nhiều câu “Em thử” từ 32 xuống 0. Độ dài trung bình giảm từ 71,76 xuống 57,02 từ. Trên 10 mẫu Level 3 dùng cùng luật nhãn, độ trùng từ tăng từ 0,14392 lên 0,14824. Chỉ số này chỉ mô tả văn bản. Chưa có bằng chứng về ngưỡng độ dài hoặc công thức chấm thực tế.

V7 tăng F1 tập từ từ 0,26005 lên 0,26268 trên 18 bài mẫu Level 2 nhưng giảm điểm public. Chỉ ba phản hồi mẫu thay đổi. Lần sau cần tách riêng việc thêm tên phần và rút gọn câu. Chưa có bằng chứng cho biết yếu tố nào làm giảm điểm.

[Rà soát mức giảm V5](../../archive/docs/RA_SOAT_TASK3_V5.md) · Số liệu V6 (`task3_v6.json`)

## Tra cứu và tái lập

Để tái lập bộ cũ V4/V9/V6 trên máy có cache gốc, chạy `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -BestPublic`. Xem [cài đặt](../../docs/REPRODUCE.md) và [phân tích V9](../../docs/BAO_CAO_VI.md). Các lệnh bên dưới dành cho lịch sử trên máy có kho lưu trữ.

Danh mục 36 tệp gốc thuộc đợt cũ và không có trong bản sao này. Lệnh verify_submissions.py mặc định kiểm tra V4/V9/V6. Thêm `--current` để kiểm tra V15/V13/V15b.

Chạy từ thư mục gốc dự án với dữ liệu và bộ nhớ đệm đang có. Tệp dự đoán và danh mục chỉ lưu cục bộ. Lệnh đầu xác minh các tệp theo danh mục, tạo lại bản sao tốt nhất nếu thiếu.

```powershell
py -3.12 -m src.submission_archive
py -3.12 -m src.grading.task2_v7
py -3.12 -m archive.experiments.task1_v3
py -3.12 -m src.tasks.task3_v6
py -3.12 -m archive.experiments.task2_v8
py -3.12 -m src.verify_submissions
py -3.10 -m unittest -q
```

Nếu cần tạo lại kết quả chạy C++ bổ sung, chạy trong WSL có Bubblewrap trước bước Task 1.

```powershell
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u -m archive.experiments.probe_task1_v3
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u -m archive.experiments.check_p1_files
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/python3 -u -m archive.experiments.check_task2_v8
```

### Nhật ký nộp

Ghi mã bằng `Get-FileHash -Algorithm SHA256 -LiteralPath <đường-dẫn>`. Khi có điểm tốt hơn, giữ lại mốc cũ và đặt tên bản tốt mới kèm phiên bản và điểm. Dùng tên phiên bản mới nếu thay đổi thuật toán.

| Ngày giờ | Task và bản | Đầu SHA-256 | Nội dung thay đổi | Trạng thái | Điểm chính và phụ | Giữ hoặc quay lại |
|---|---|---|---|---|---|---|
| 18/12 14:34 | Task 2 V7 | `a9e64cef96f9` | Nhãn hàm | Đã chấm | 0,3612 / 0,4852 | Giữ |
| 18/12 14:44 | Task 2 V8 | `f42b8cddbf0e` | Nhãn hard-code | Đã chấm | 0,3512 / 0,4822 | Quay lại V7 |
| 18/12 15:33 | Task 2 V9 | `43c5af99c66d` | Kiểm thử nhập/xuất so với V7 | Hạng 1 | 0,3631 / 0,4867 | Giữ V9 |
| 18/12 17:01 | Task 1 V4 | `0599058723da` | Bộ gọi hàm sau P1 so với V2 | Hạng 2 | 0,8991 / MAE 0,9848 | Giữ V4 |
| 18/12 · chưa rõ giờ | Task 3 V7 | `b454487a884a` | Chẩn đoán Level 2 | Hạng 4 | 0,4611 | Đã quay lại V6 |
| 18/12 17:08 | Task 3 V6 | `1910aca66d2a` | Nộp lại nguyên bản V6 | Hạng 4 | 0,4802 | Giữ V6 |
| 19/12 11:05 | Task 1 V6 | `a7a72546be34` | Ca biên và hiệu năng | Hạng 2 | 0,9029 / MAE 0,9512 | Giữ V6 |
| 19/12 11:05 | Task 2 V11 | `672d3fa415c7` | Lời nhắc và điều kiện | Hạng 1 | 0,3665 / 0,4914 | Giữ V11 |
| 19/12 11:05 | Task 3 V9b | `ea9b5959106e` | Bổ sung chi tiết kiểm chứng được | Hạng 4 | 0,4634 | Lưu V9b làm mốc |
| 19/12 11:40 | Task 1 V8 | `75464324e104` | Kiểm chứng logic, độ phức tạp và ca biên | Hạng 2 | 0,9090 / MAE 0,9055 | Giữ V8 |
| 19/12 11:40 | Task 3 V12 | `bf531176d2f1` | Phản hồi có bằng chứng và lọc nhãn phụ | Hạng 2 | 0,5099 | Giữ V12 |
| 19/12 12:01 | Task 1 V11 | `75464324e104` | Hiệu chỉnh rubric | Hạng 2 | 0,9146 / MAE 0,8567 | Lưu V11 |
| 19/12 12:01 | Task 3 V13 | `bf531176d2f1` | Phản hồi | Hạng 2 | 0,5114 | Lưu V13 |
| 19/12 15:09 | Task 3 V15b | `f2855ec37a9a` | Phản hồi | Hạng 2 | 0,5198 | Giữ V15b |
| 19/12 20:03 | Task 1 V15 | `1a077c1536b8` | Kiểm tra cận và lỗi C++ | Hạng 2 | 0,9180 / MAE 0,8323 | Giữ V15 |
| 19/12 20:19 | Task 2 V12 | `2c0a28cbc85d` | Mảng/chuỗi | Hạng 1 | 0,3659 / 0,4906 | Lưu V12 |
| 19/12 20:21 | Task 2 V13 | `e1bb446a533e` | Vòng lặp | Hạng 1 | 0,3718 / 0,4938 | Giữ V13 |
| 20/12 07:00 | Task 3 V16a | `bebef59a37c9` | Bỏ trích dẫn GCC | Hạng 1 | 0,5252 | Lưu mốc |
| 20/12 09:00 | Task 2 V14 | Theo ảnh | Vòng lặp Armstrong | Hạng 1 | 0,3706 / 0,4930 | Đã quay lại V13 |
| 20/12 trước 10:42 | Task 3 V18a | `ac38bd8827bf` | 49 lời mức 2 | Hạng 1 | 0,5229 | Đã thay bằng V18b |
| 20/12 10:42 | Task 3 V18b | `d59855d5380f` | 17 lời P1 | Hạng 1 | 0,5282 | Giữ V18b |
| 20/12 10:44 | Task 2 V15 | `78c05e4e3894` | Thêm hai nhãn lặp | Hạng 1 | 0,3695 / 0,4922 | Dự phòng V13 |
