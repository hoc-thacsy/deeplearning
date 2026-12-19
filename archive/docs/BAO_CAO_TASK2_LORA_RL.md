# Dùng dữ liệu hiện có để huấn luyện và kiểm tra Task 2

Ngày 17/12/2026 · Chấm và phản hồi bài lập trình C++ · Thí nghiệm cục bộ

## 1. Kết luận để chọn bản nộp

**Có thể dùng 32 bài có nhãn để huấn luyện thử và đánh giá chéo.** [README của bộ mẫu](../../data/public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/README.md) mô tả đây là dữ liệu minh họa. [Đề bài](../../data/debai.md) không có điều khoản cấm huấn luyện thử bằng bộ mẫu trong phạm vi đồ án. Cần ghi đúng nguồn và giới hạn này khi báo cáo. Nếu ban tổ chức bổ sung quy định riêng thì áp dụng quy định đó. Không có bằng chứng để gọi 32 bài này là train chính thức.

**Giữ Task 2 v3 ở mốc public 0,3484.** Người dùng đã ghi nhận 0,3125 → 0,3292 → 0,3484. Lần này không nộp lên leaderboard. Trong các phương pháp học mới, hồi quy logistic có điểm cao nhất khi chia 4 phần (0,26731 Macro-F1). Khi phải dự đoán một dạng đề chưa thấy, chỉ học lớp phân loại trên Qwen đạt cao nhất (0,20158). RL trực tiếp cập nhật LoRA nhưng chưa tạo lợi thế bền vững. Các chỉ số này đo trên dữ liệu khác leaderboard.

| Nguồn | Số bài | Sử dụng trong lần chạy |
|---|---:|---|
| Mẫu có nhãn | 32 | Đánh giá chéo. Mỗi bài chỉ được chấm bằng mô hình học từ những bài khác |
| Mẫu đủ điều kiện xuất adapter | 31 | Huấn luyện lại bản LoRA + RL thử nghiệm sau khi loại một bài gần trùng với public |
| Public không có nhãn | 328 | Kiểm tra phân bố, giao nhau và định dạng. Không đưa vào hàm mất mát, phần thưởng hoặc chọn ngưỡng |
| Yêu cầu Task 3 | 700 ID | 328 ID khớp dữ liệu public. 372 ID dư không phải bài có nhãn |
| Chương trình tổng hợp | 6 cặp | Kiểm tra bộ chạy bằng bản đúng và biến thể lỗi. Không dùng để tính F1 với nhãn giảng viên |

Ba task cùng tham chiếu một bài nộp nên không nhân ba số mẫu. Không tự gán nhãn public, không dùng nhãn do chính v3 dự đoán để chứng minh v3 đúng. Không dùng `feedback`, mức phản hồi, điểm Task 1 hay tên lớp làm đặc trưng cho Task 2.

## 2. Chuẩn hóa và ngăn rò rỉ

[task2_protocol.py](../../src/experiments/task2_protocol.py) xử lý từng bản ghi theo quy trình sau.

1. Đọc UTF-8 có hoặc không BOM, kiểm tra số dòng, ID duy nhất, đường dẫn trong thư mục bài làm, loại đề, dấu vân tay của mã với cache cảnh báo và kiểm thử chi tiết. Không thay đổi mã dùng cho biên dịch.
2. Chuẩn hóa Unicode NFC và khoảng trắng hai đầu tên nhãn, giữ đúng thứ tự 10 nhãn của gói phát hành. Danh sách rỗng trở thành 10 số 0. Báo lỗi khi có nhãn lạ, nhãn lặp hoặc nhầm tập có nhãn và tập không nhãn.
3. Với bản dùng để so trùng, bỏ chú thích và dòng trắng. Dùng SHA-256 cho mã trùng và độ tương đồng Jaccard trên tập các chuỗi 5 token liên tiếp cho mã gần trùng. Gom nhóm trước khi chia tập. Đây là cách sàng lọc dựa trên văn bản, không dùng để quy kết hành vi sao chép.
4. Có 32 mã khác nhau trên mẫu và 324 mã sau chuẩn hóa trên public. Giữ đủ 328 ID public kể cả 2 tệp trống và 2 tệp chỉ có chú thích. Một bài mẫu chỉ có chú thích. Không có mã khác rỗng trùng hoàn toàn giữa hai tập.
5. Độ tương đồng lớn nhất giữa hai bài mẫu là 0,4840. Giữa mẫu và public là 0,88485. Sau khi khảo sát phân bố, chọn ngưỡng 0,85 để loại một nhóm gần trùng khi xuất adapter. Đây là quyết định thận trọng của nhóm. Đánh giá chéo vẫn dùng đủ 32 bài để so cùng tập với thí nghiệm trước. Điểm của 31 bài dùng huấn luyện cuối không được dùng làm kết quả đánh giá.
6. Không có `compile_log` hoặc `test_report` có nội dung trong Task 2 của cả hai tập. Dùng kết quả biên dịch, kiểm thử và cảnh báo do nhóm tạo cục bộ. Phần trích đặc trưng cố định được lưu lại trước khi học. Trung bình, độ lệch chuẩn, trọng số dương, lớp phân loại và adapter được ước lượng lại trên phần train của từng lượt.

**Giới hạn quan trọng.** Hai dạng có nhãn gồm 17 bài Armstrong và 15 bài danh sách tướng. Bốn dạng còn lại chiếm 239/328 bài public (72,9%). Trong thứ tự nhãn của đề, số bài mẫu dương lần lượt là 6, 2, 12, 6, 1, 5, 0, 4, 3, 2. Thiếu hoàn toàn ví dụ dương edge case. Không có cơ sở tốt để học 10 ngưỡng độc lập.

## 3. Đánh giá lại trên cùng điều kiện

- **Chia theo nhóm mã.** Chia 4 phần gồm 9, 8, 8 và 7 bài. Mỗi phần có cả hai dạng đề. Không để một nhóm mã xuất hiện ở cả hai phía trong một lượt.
- **Giữ riêng một dạng đề.** Học từ 15 bài danh sách, kiểm tra 17 bài Armstrong, rồi đổi chiều. Đây là phép thử chuyển dạng đề trên hai dạng có nhãn. Bốn dạng public còn lại chưa thể đo.
- **Chọn ngưỡng lồng nhau.** Với mỗi vòng ngoài, chia phần train thành 3 phần trong. Ghép các dự đoán ngoài phần huấn luyện ở vòng trong và tìm một ngưỡng chung trong 0,3 / 0,4 / 0,5 / 0,6 / 0,7. Tối đa Macro-F1, sau đó Micro-F1, rồi ưu tiên gần 0,5. Khóa ngưỡng trước khi chấm vòng ngoài. Đo riêng đối chứng ngưỡng 0,5.
- **Cách tính.** Mỗi bài có một dự đoán vòng ngoài cho mỗi phương pháp và seed. Ghép đủ 32 bài rồi tính F1 từng nhãn bằng 2TP/(2TP + FP + FN), quy ước mẫu số 0 cho điểm 0. Macro-F1 lấy trung bình 10 nhãn. Micro-F1 gộp các số đếm trước khi tính. Báo cáo JSON lưu thêm Macro-F1 trên nhãn có dương thật, exact match, số bài rỗng, precision, recall, TP, FP, FN. Ngay cả khi đoán hoàn hảo 32 bài, quy ước 10 nhãn này cho tối đa 0,9 do thiếu edge case. Chưa xác nhận ban tổ chức xử lý nhãn vắng giống như vậy.
- **Chống chọn kết quả đẹp giả tạo.** Giữ cố định các phần chia bằng seed 42. Lặp seed tối ưu 42, 43, 44. Dùng trung bình ba lần, không chọn lần có điểm cao nhất để báo cáo. Các seed dùng chung dữ liệu và phần chia nên độ lệch giữa chúng không phải khoảng tin cậy. Với đối chứng tất định, ba kết quả trùng nhau.
- **Giới hạn của so sánh.** Các đặc trưng và bộ thử từng được phát triển sau khi xem mẫu. Đánh giá chéo giảm nguy cơ dùng nhãn bài giữ lại trong khi khớp mô hình, nhưng không xóa ảnh hưởng của các quyết định thiết kế trước đây. Không có tập kiểm tra độc lập có nhãn trong thư mục.

## 4. Tích hợp RL trực tiếp vào LoRA

[train_task2_rl.py](../experiments/train_task2_rl.py) tái sử dụng Qwen2.5-Coder-0.5B revision `8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301`. Giới hạn 1.536 token, bài dài nhất 1.286 token, không cắt mã. LoRA ở phép chiếu cuối `layers.23.mlp.down_proj`, rank 8, alpha 16. Có 46.080 tham số adapter và 8.970 tham số phân loại. Máy có hai CPU Xeon E5-2680 v4 và RTX 2060 6 GiB. Thí nghiệm dùng CPU 2 luồng, FP32, PyTorch 2.10.0+cpu, Transformers 4.52.4. Không gọi API thương mại.

1. Đối chứng LoRA học 40 bước toàn tập bằng BCE có trọng số dương. Bản RL bắt đầu từ cùng khởi tạo và học 20 bước BCE. Cả hai dùng AdamW, tốc độ 0,002 và giới hạn chuẩn gradient bằng 1.
2. Trong 20 bước tiếp theo, mô hình lấy mẫu 32 ma trận nhãn nhị phân từ phân phối Bernoulli của từng đầu ra trên phần train. Phần thưởng là 85% Macro-F1 và 15% Micro-F1. Mỗi cột nhận phần đóng góp Macro-F1 của chính nó và phần Micro-F1 chung.
3. Dùng REINFORCE, trừ trung bình 31 mẫu còn lại làm mốc cho mỗi lần lấy mẫu. Hàm mất mát gồm 50% BCE và 50% phần policy gradient. Gradient cập nhật cả hai ma trận LoRA và lớp phân loại. UCB của thí nghiệm cũ chỉ chọn hành động ở ngoài LLM.
4. Đối chứng khác gồm chỉ học lớp phân loại, hồi quy logistic từ 64 tín hiệu cố định, và trung bình xác suất 50/50 giữa logistic với LoRA có hoặc không có RL. Đặc trưng gồm kết quả kiểm thử, dấu hiệu lỗi biên dịch, vòng lặp, hàm, sai định dạng, tràn số và từng phần P1–P4. Không dùng đầu ra quy tắc v3 để huấn luyện.
5. Xuất adapter thử nghiệm với seed 42 trên 31 bài. Khoảng cách chuẩn Frobenius giữa ma trận B của LoRA + RL và LoRA giám sát cùng seed là 0,14098. Nạp lại adapter, chạy xuyên mô hình trên một bài và so với đường tính dùng cache cho sai lệch logit tối đa 0,00001145. Kết quả xác nhận có cập nhật khác biệt và có thể nạp lại, không chứng minh tăng F1.

## 5. Kết quả thực nghiệm

Các cột dưới là trung bình ba seed, làm tròn 5 chữ số. Cột “khác đề” là phép giữ riêng toàn bộ một dạng đề.

| Phương pháp | Ngưỡng | Macro 4 phần | Micro 4 phần | Macro khác đề | Micro khác đề |
|---|---|---:|---:|---:|---:|
| Chỉ lớp phân loại trên Qwen | 0,5 | 0,19196 | 0,30108 | 0,20158 | 0,35616 |
| Chỉ lớp phân loại trên Qwen | Chọn trong train | 0,23759 | 0,37168 | 0,19952 | 0,34177 |
| LoRA | 0,5 | 0,17896 | 0,30184 | 0,18211 | 0,35119 |
| LoRA | Chọn trong train | 0,19620 | 0,32412 | 0,17512 | 0,33679 |
| LoRA + RL | 0,5 | 0,16635 | 0,30318 | 0,18506 | 0,34659 |
| LoRA + RL | Chọn trong train | 0,18135 | 0,31939 | 0,17450 | 0,32699 |
| Hồi quy logistic trên 64 tín hiệu | 0,5 | 0,23688 | 0,37975 | 0,07176 | 0,19718 |
| Hồi quy logistic trên 64 tín hiệu | Chọn trong train | 0,26731 | 0,41975 | 0,05976 | 0,17073 |
| Logistic + LoRA | 0,5 | 0,19805 | 0,34667 | 0,16107 | 0,30594 |
| Logistic + LoRA | Chọn trong train | 0,20738 | 0,35270 | 0,17561 | 0,36842 |
| Logistic + LoRA + RL | 0,5 | 0,18950 | 0,33313 | 0,14975 | 0,29052 |
| Logistic + LoRA + RL | Chọn trong train | 0,20762 | 0,36129 | 0,18001 | 0,36517 |

**Diễn giải kết quả**

- Với cùng ngưỡng 0,5, RL làm Macro-F1 giảm từ 0,17896 xuống 0,16635 khi chia 4 phần. Khi đổi đề, RL tăng từ 0,18211 lên 0,18506. Chênh lệch tăng 0,00295 nhỏ hơn độ lệch chuẩn 0,01408 giữa ba seed của LoRA + RL. RL chỉ thắng 1/3 seed trong mỗi phép so sánh trực tiếp này.
- Sau chọn ngưỡng, bộ kết hợp có RL đạt 0,20762 và 0,18001. Bộ kết hợp không RL đạt 0,20738 và 0,17561. Mức tăng nhỏ, chưa đủ căn cứ để đề xuất thay bản nộp.
- Hồi quy logistic có ngưỡng hiệu chỉnh dẫn đầu trong cùng dạng đề nhưng giảm từ 0,26731 còn 0,05976 khi đổi đề. Nếu ưu tiên trường hợp gặp đề lạ, mô hình chỉ học lớp phân loại với ngưỡng 0,5 đạt cao nhất trong bảng ở cột đó. Tuy nhiên mô hình này dự đoán lỗi vòng lặp cho cả 32/32 bài trong thử nghiệm khác đề, trong khi nhãn thật chỉ có 6 bài. Chưa chọn làm mô hình triển khai.
- Với LoRA + RL ngưỡng 0,5 ở phép chia 4 phần, F1 trung bình của nhãn biên dịch khoảng 0,923 và logic 0,413. Các nhãn nhập/xuất, vòng lặp, mảng/chuỗi, edge case, thuật toán và style đều có F1 bằng 0. Đó là điểm yếu đo được trên mẫu. Không suy ra sáu nhãn này chắc chắn sai tương tự trên public.

So sánh riêng bản v3 cho điểm phát triển 0,75221 Macro-F1 và 0,82222 Micro-F1 do các luật đã được thiết kế trên chính 32 bài này. Không xếp điểm đó vào bảng đánh giá chéo của mô hình học. Điểm public 0,3484 đến từ một tập khác. Chưa có score public cho các phương án trong bảng.


## 6. Các vấn đề đã thử xử lý ngoài mô hình học

| Vấn đề | Thay đổi và kiểm tra | Kết quả và quyết định |
|---|---|---|
| P1 sai làm mất thông tin các phần còn lại | Tách tín hiệu P2–P4 khỏi cờ chặn điểm. Tạo hai phiên bản P3 cho mỗi dạng danh sách tướng, cây, trận đánh trong khi P1 đều trống | Cả 3 cặp phân biệt được P3 đúng/sai. Vẫn giữ điều kiện tính điểm P1 cho Task 1 |
| Thiếu đề đại diện | Tự tạo cặp chương trình đúng và sai, chạy qua sandbox trên cả 6 dạng | Armstrong phát hiện 16/40 ca sai sau khi cố định số mũ, loại trùng 13/25 sau khi sắp xếp, ghép tên 18/36 sau khi đổi điều kiện so sánh. Ba chương trình đúng đạt toàn bộ 101 ca |
| Bài thiếu giá trị trả về | Dùng bằng chứng UBSan có dòng thuộc bài làm, xem riêng từng lần gọi P1–P4 | Đổi 2 bài public. Không tác động bài mẫu, nên chưa thể đo độ chính xác quy tắc mới |
| Edge case dựa quá nhiều vào tỉ lệ đạt | Phân loại ca biên theo số chữ số hoặc giới hạn, độ dài chuỗi, mảng đồng nhất và giá trị cực trị. Kiểm tra lỗi trên ca thường trước khi gán nhãn | Đổi 9 bài public. Không đổi bài mẫu và không có mẫu dương để xác nhận |
| Mở rộng lỗi vượt biên | Thử thêm nhãn mảng/chuỗi khi UBSan báo vượt biên có dòng mã, kể cả bài Armstrong | Đổi 1 bài public và thêm 1 nhãn sai trên mẫu. Macro-F1 mẫu giảm từ 0,75221 xuống 0,71888. Loại thay đổi này khỏi khuyến nghị nộp |
| Tràn số nhưng đầu ra vẫn đúng | Tách tín hiệu tràn số khỏi lỗi sai đầu ra | Giữ riêng tín hiệu cho mô hình. Không tự động gán lỗi logic cho cả 10 bài public có dự đoán rỗng và cảnh báo tràn số |
| Điểm mẫu khó so sánh với public | Cố định cách chia, chuẩn hóa metric, kiểm tra chéo bằng thư viện thứ hai | Phân biệt rõ ba loại điểm trong báo cáo. Chưa biết F1 từng nhãn public |

[Thử nghiệm quy tắc](../experiments/task2_candidate.py) tổng hợp ba thay đổi về giá trị trả về, ca biên và vượt biên. File thử có 328 ID, khác v3 ở 12 bài, Macro-F1 mẫu 0,71888 và Micro-F1 mẫu 0,81319. **Không đề xuất nộp file thử.** File này chỉ dùng quy tắc, tách biệt với adapter LoRA + RL. Chưa dùng mô hình học để sinh JSON public mới. Các phép thử tổng hợp chỉ xác nhận bộ kiểm thử nhận ra các lỗi chủ đích, không thay thế nhãn của giảng viên.

## 7. Lộ trình tiếp theo khi chỉ có dữ liệu hiện tại

Các mốc là ngân sách làm việc đề xuất, chưa phải kết quả thực nghiệm. Có thể thực hiện ngay các bước đầu mà không đợi bộ train mới.

| Thời gian | Việc cần làm | Đầu ra và tiêu chí đổi hướng |
|---|---|---|
| Đã hoàn thành | Kiểm tra 360 bài, chuẩn hóa nhãn, kiểm soát gần trùng, huấn luyện LoRA + RL, so đối chứng, chạy lại | Giữ v3. Ghi nhận nhãn hiếm và khả năng chuyển sang đề khác là hai giới hạn chính |
| 0–4 giờ | Mở rộng C++ tổng hợp cho ghép tên, loại trùng, cây và danh sách trận đánh. Mỗi dạng có nhiều lời giải độc lập, thêm biến thể đơn lỗi rồi đa lỗi | Lưu nguồn gốc mỗi lỗi, tách các biến thể cùng lời giải gốc vào cùng nhóm. Nếu ca đúng bị báo sai, sửa bộ thử trước khi tạo nhãn yếu |
| 4–8 giờ | Tách lỗi biên dịch do bài nộp và do giao diện bộ gọi. Đối chứng CSV 5/20 dòng, tên tệp, trường rỗng, ngày tháng, thứ tự, con trỏ và chữ ký. Gắn trạng thái chưa kiểm tra được | Đánh giá riêng nguyên nhân P1. Không suy lỗi nhập/xuất chỉ vì P1 sai. Dừng luật mới nếu tăng dương giả ở chương trình đúng |
| 8–12 giờ | Chạy prompting đa nhãn cục bộ, cùng đề và bộ thử. So sánh trả danh sách nhãn với 10 quyết định độc lập, có lựa chọn rỗng. Few-shot chỉ lấy từ train của từng fold | Đo F1 theo nhãn, lỗi JSON, thời gian. Giữ phương án đơn giản nếu LLM không tăng chất lượng khi bỏ từng thành phần |
| 12–20 giờ | Thử học trước bằng bài tự tạo, sau đó học bằng nhãn giảng viên trong từng fold. So với chỉ dùng nhãn thật. Giảm số bước hoặc dừng sớm theo vòng trong, thử LoRA ở nhiều lớp khi đủ bộ nhớ | Tách riêng kết quả trên bài tự tạo và bài thật. Nếu chỉ tăng điểm tổng hợp, bỏ nhánh dữ liệu yếu. Không dùng pseudo-label public làm đáp án |
| 20–28 giờ | So BCE và BCE + RL ở cùng ngân sách. Thử trọng số RL nhỏ hơn và phần thưởng có phạt gán quá nhiều nhãn. Chỉ chọn cấu hình bằng vòng trong | Nếu RL không ổn định theo seed và dạng đề, dùng phương án giám sát hoặc luật đã xác minh. Không tăng lượt RL chỉ để lấy seed cao nhất |
| 28–36 giờ | Đối chiếu Task 1 và Task 3 sau thay đổi. Kiểm tra P1, tổng rubric, mức phản hồi và nhất quán nhãn. Chạy riêng thay đổi nhãn và thay đổi câu chữ | Giữ Task 1 ở mốc 0,8892 nếu không có bằng chứng QWK tốt hơn. Mốc 0,4756 của Task 3 thuộc bản trước. Không gán mốc này cho bản v2 chưa biết điểm |
| 36–48 giờ | Đóng băng cấu hình trước lượt thử public, kiểm tra JSON bằng script chính thức nếu có, lưu hash và bản quay lại. Hoàn thành báo cáo, model card, slide và bảng đóng góp | Mỗi lượt kiểm chứng một giả thuyết. Kiểm tra quota 2 lượt/ngày/nhóm và quy định lấy lần nộp mới nhất. Không tự động gửi dự đoán |

**Nếu nhận được train chính thức**, chuyển ưu tiên sang tập có nhãn thật. Kiểm tra hợp lệ và trùng lặp trước khi kết hợp. Tách một tập xác nhận độc lập theo nhóm mã và dạng đề trước mọi lần chọn tham số. Giữ bộ 32 mẫu làm dữ liệu phát triển lịch sử. Chạy lại cùng đối chứng với v3 và mô hình học trên cùng tập mới. Ưu tiên thu thập định nghĩa nhãn, script chấm chính thức và ca dương cho nhãn hiếm. Không cần đáp án ẩn của public hoặc private.

**Tiêu chí đề xuất để thay bản chính.** Khi có tập xác nhận độc lập, ưu tiên tăng ít nhất 0,01 Macro-F1, Micro-F1 giảm không quá 0,01 và thắng ít nhất 2/3 seed so với đối chứng thích hợp. So lại độ nhạy khi bỏ từng nhóm mã, từng đề và từng nhãn hiếm. Đây là lựa chọn kỹ thuật của nhóm. Nếu vẫn chỉ có 32 mẫu, giữ thí nghiệm trong phạm vi thăm dò. Không tuyên bố đạt một mức leaderboard từ các số cục bộ.

## 8. Kiểm tra lại và tái lập

Trên máy đã có đủ dữ liệu, cache và mô hình, chạy từ thư mục gốc bằng PowerShell.

```powershell
.\archive\scripts\run_task2_joint.ps1
```

Nếu chỉ cần xác minh kết quả đã lưu, chạy `.\archive\scripts\run_task2_joint.ps1 -CheckOnly`. Trên thư mục sạch đã đặt dữ liệu lớp, chạy `.\archive\scripts\run_task2_joint.ps1 -Prepare` để tạo lại các mốc trước và tải mô hình gốc. Nếu cần đổi cổng Ollama, thêm `-Port 11435`. Bước chuẩn bị có thể tạo lại JSON cũ. Chỉ dùng trong thư mục làm việc riêng khi cần dựng lại từ đầu.

Môi trường đã dùng gồm Python 3.12 cho kiểm tra định dạng, Python 3.10 với torch 2.10.0+cpu, transformers 4.52.4, safetensors 0.5.2, scikit-learn 1.6.1 cho mô hình và kiểm tra độc lập. WSL Ubuntu 22.04 có g++, UBSan và Bubblewrap cho C++. Xem [chuẩn bị mốc v3](CAI_TIEN_TASK_2_3.md) và [thí nghiệm LoRA ban đầu](KE_HOACH_TASK2_FINETUNE.md). Với dữ liệu hoặc bộ thử mới, tạo cache mới, không dùng lại cache cũ theo tên ID.

| Kiểm tra đã chạy | Kết quả |
|---|---|
| Unit test Python | 39/39 đạt |
| C++ trong môi trường cách ly | 6/6 cặp đối chứng đạt |
| [Tính độc lập bằng scikit-learn](../experiments/verify_task2_joint.py) | 12 cấu hình × 3 seed × 2 cách chia, khớp 144 giá trị Macro/Micro-F1 trong sai số làm tròn |
| Chạy lại thí nghiệm trên cùng máy và cache | Hai lần cho cùng SHA-256 của báo cáo và adapter |
| JSON đang lưu của Task 1, Task 2 v3 và Task 3 v2 | Mỗi file 328 ID hợp lệ. Không đổi mã băm. Task 3 khớp 328 mức, không có cảnh báo lộ code từ bộ lọc Level 1–2 |
| Đánh giá ngữ nghĩa của Task 3 hoặc chất lượng nhãn public | Chưa có đáp án/chấm chính thức để xác nhận |

Tệp kết quả nằm dưới `results/runs/task2_joint/` trên máy chạy. [report.json](../../results/runs/task2_joint/report.json) lưu số liệu tổng hợp và cách chia. [audit.json](../../results/runs/task2_joint/audit.json) lưu thống kê dữ liệu. Các file `grouped_*.json` và `exam_*.json` lưu ngưỡng, dự đoán ngoài fold và chi tiết từng nhãn. [verified.json](../../results/runs/task2_joint/verified.json) lưu kết quả xác minh. [Adapter](../../results/runs/task2_joint/experimental/adapter.safetensors) dùng lớp Task2Adapter trong [finetune_task2.py](../../src/models/finetune_task2.py), không nạp trực tiếp vào Ollama.

SHA-256 báo cáo là `a0030b526d73c99ee200897f26c85f30dbc4372f107456b38be3fd8648c2d599`. SHA-256 adapter là `dcc6e2f45ec951679aa436dcf9659a7080c821b809c4f8d80a9bc2189e7fa789`. Các hash này dùng kiểm tra cùng môi trường và cùng dữ liệu. Khi chạy lại mã C++ từ đầu, timeout hoặc hành vi không xác định có thể làm kết quả thay đổi.

## 9. Phạm vi sử dụng và công cụ hỗ trợ

Đây là thử nghiệm phân loại lỗi trong đồ án. Không dùng trực tiếp để quyết định điểm chính thức của sinh viên. Giữ bài làm, ID, nhãn, đặc trưng, trọng số, log và dự đoán ngoài Git. Repo riêng tư chỉ chứa mã và thống kê tổng hợp. OpenAI Codex hỗ trợ kiểm tra dữ liệu, viết mã, chạy thí nghiệm, đối chiếu kết quả và soạn báo cáo. Nhóm cần xác nhận nội dung, đóng góp và khai báo công cụ khi nộp.
