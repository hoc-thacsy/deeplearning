# Hai lượt giảm điểm ngày 23/12/2026

**Dừng dùng Task 2 Hybrid 2 và Task 3 Hybrid 3.** Hai ảnh của người nộp cho thấy cả hai đang hạng 5/15. Bảng dưới ghi các tệp nên khôi phục khi còn lượt. Chưa có xác nhận nộp lại.

| Lượt nộp | Điểm trên ảnh | Chênh lệch | Tệp khôi phục | Điểm hạng 4 |
|---|---:|---:|---|---:|
| 15:23 · Task 2 Hybrid 2 | 0,3676 | −0,0051 | [Task 2 Hybrid · 0,3727](../results/NOP_BAI/01_TOT_NHAT/Task2_Hybrid_0.3727/predictions.json) | 0,3711 |
| 15:24 · Task 3 Hybrid 3 | 0,5198 | −0,0107 | [Task 3 Hybrid 2 · 0,5305](../results/NOP_BAI/01_TOT_NHAT/Task3_Hybrid2_0.5305/predictions.json) | 0,5236 |

Nếu tái lập được điểm cũ và các đội giữ nguyên điểm, cả hai task lên hạng 4. Nếu chỉ còn một lượt, ưu tiên Task 3 vì khoảng cách với hạng 4 sau khôi phục là 0,0069, lớn hơn 0,0016 ở Task 2. Mỗi lần tăng một hạng đều làm hạng trung bình giảm 1/3. Đề ghi giới hạn hai lượt mỗi ngày cho nhóm. Hai ảnh cùng ngày, cần xem số lượt còn trên cổng. Khi đã khôi phục, muốn vượt hạng 3 vẫn cần 0,3813 ở Task 2 hoặc 0,5679 ở Task 3 theo điểm hiển thị hiện tại.

[Nhật ký hai lượt](../results/NOP_BAI/03_DA_NOP/2026-12-23_GIAM_DIEM/manifest.json) ghi SHA-256, điểm, giờ, hạng và tệp khôi phục. Hai tệp trong thư mục thí nghiệm đã đổi đuôi thành `predictions.KHONG_NOP.json`.

[Thí nghiệm sau hai lượt giảm điểm](DOI_CHUNG_LOC_TRUNG.md) tách thay đổi nhãn và lời nhận xét. Cả hai bản thử mới chưa được chấm.

## Vì sao loại hai bản

**Task 2.** Từ V13 qua Hybrid đến Hybrid 2, cả ba tệp chỉ khác ở nhãn thuật toán. Tổng số nhãn dự đoán là 371 → 369 → 359. Số nhãn thuật toán là 29 → 27 → 17. Macro-F1 lần lượt 0,3718 → 0,3727 → 0,3676. Micro-F1 từ 0,4938 ở V13 đến 0,4968 ở Hybrid 2. Thiếu Micro-F1 của Hybrid, nên không kết luận chỉ số phụ tăng so với lượt ngay trước.

Giả sử cùng 328 bài, nhãn tham chiếu cố định, F1 chuẩn và làm tròn bốn chữ số. F1 của từng lớp bằng 2 lần số dự đoán dương đúng chia cho tổng số dương dự đoán và dương tham chiếu. Macro-F1 lấy trung bình 10 lớp. Chín lớp không đổi nên mức giảm 0,0051 tương ứng F1 thuật toán giảm khoảng 0,051. Micro-F1 dùng cùng công thức trên tất cả cặp bài và nhãn. Khi xét các số đếm nguyên phù hợp với sai số làm tròn ±0,00005, chỉ có trường hợp **2 nhãn đúng và 8 nhãn thừa trong 10 nhãn vừa bỏ** phù hợp cả hai chuỗi điểm. Đây là ước lượng có điều kiện. Không xác định được bài nào và không dùng điểm public để gán nhãn.

**Task 3.** Hybrid 2 đã tăng từ 0,5297 lên 0,5305 nhờ chỉ đổi nhãn logic ở 12 bài. Hybrid 3 thay cả nhãn và lời ở 4 bài mức 2 thuộc đề trận đánh bị lỗi biên dịch, rồi giảm còn 0,5198. Số bất đồng với Task 2 Hybrid từ 52 xuống 49 trong khi điểm giảm. Đồng thuận và kiểm tra bằng biểu thức chính quy chưa đo được mức phù hợp với giảng viên. Không có điểm thành phần để quy lỗi cho nhãn, văn bản hay độ ổn định của bộ chấm.

**Thay đổi quy trình.** Điểm tăng trên 32 mẫu của hai thử nghiệm đến từ cùng một lỗi vòng lặp không kích hoạt trên public. Lần tới, kiểm tra riêng từng luật trên mẫu đúng dạng đề có cả ca dương và âm, tách theo chương trình gốc. Với Task 3, giữ riêng hai phép thử chỉ đổi nhãn và chỉ đổi lời khi đánh giá cục bộ. So sánh cùng bản nền trên cùng đầu vào, đánh giá mù theo mức trước khi chọn bản. Giữ mốc cũ nếu không có dữ liệu kiểm chứng cho nhóm thực sự bị sửa.

## Task 2 · Tách lỗi tính toán và lỗi chọn thuật toán

Đầu vào gồm mã, kết quả kiểm thử và đặc trưng chẩn đoán. Không đọc phản hồi hay mức gợi ý. Bộ kiểm tra đầu ra thô có 183/190 chương trình cho cùng thống kê ở hai mức tối ưu. Kết quả này chỉ dùng rà soát. Có bảy trường hợp khác nhau nên không quy mọi sai lệch văn bản thành lỗi I/O.

Extra Trees dùng 160 cây, tối thiểu 2 mẫu mỗi lá, seed 42, trọng số bài thật gấp 3 lần bài mô phỏng. Với mỗi bộ đặc trưng GCC 11 và 15, nhóm đánh giá theo 5 phần tách nhóm gốc và 6 phần tách dạng đề. Khi dự đoán public, một mô hình học toàn bộ 471 hàng có nhãn, mô hình kia loại dạng đề đang dự đoán. Không dùng nhãn public. Nếu chỉ dựa vào bốn xác suất dưới 0,20, hệ thống bỏ cả bốn nhãn thuật toán đúng trên mẫu thật và bỏ 24 nhãn public. Nhóm loại phương án này.

Bản thử chỉ xem xét bộ nhãn đúng bằng logic và thuật toán, có cả bốn xác suất thấp, kèm một trong hai điều kiện sau.

- Bài ghép tên có 100 cặp đầu vào, cùng thống kê ở hai mức tối ưu, không có lượt chạy lỗi. Số kết quả ghép không hợp lệ vượt số kết quả hợp lệ nhưng chưa tối ưu, và nhóm thứ hai phải có ít nhất một ca. Năm bài public thỏa điều kiện.
- Bài nhiều phần qua P1, thiếu phần và có phần sai ở cả hai bộ đặc trưng. Năm bài public thỏa điều kiện. Thiếu phần vẫn có thể đi kèm lỗi thuật toán ở phần khác.

| Đối chứng | Macro-F1 mẫu GCC 11 | Macro-F1 mô phỏng GCC 11 | Macro-F1 mô phỏng GCC 15 |
|---|---:|---:|---:|
| Nền | 0,77674 | 0,65769 | 0,64170 |
| Chỉ lọc theo xác suất | 0,67674 | 0,65087 | 0,63488 |
| Chỉ ghép tên | 0,77674 | 0,65810 | 0,64211 |
| Chỉ bài thiếu phần | 0,77674 | 0,65857 | 0,64257 |
| Gộp và kiểm tra điều kiện vòng lặp | 0,78734 | 0,65909 | 0,64310 |

**Giới hạn quan trọng.** 15 nhãn bỏ trên mô phỏng đến từ 8 nhóm gốc. Cả 15 đều thừa theo nhãn sinh tự động, nhưng cả 6 ví dụ dương tính thuật toán trong 439 bài đều thuộc dạng Armstrong. Bốn ví dụ dương tính thật chỉ thuộc Armstrong và danh sách. Không thể dùng số 15/15 để ước lượng độ chính xác trên ghép tên, cây hay trận đánh. Cải thiện mẫu đến từ phát hiện biến chưa khai báo trong điều kiện vòng lặp bằng lỗi đầu tiên của cả hai GCC. Phát hiện này không kích hoạt trên public. Số dự đoán thuật toán public từ 27 còn 17.

## Task 3 · Bổ sung chẩn đoán mức 2

Dùng dự đoán Task 2 Hybrid đã chấm làm tín hiệu thứ hai, độc lập với ứng viên Task 2 Hybrid 2. Trong 7 bài thiếu nhãn hard-code so với Task 2, chỉ bổ sung khi đã có lỗi biên dịch, có thân hàm P1 nhận chuỗi và có lời gọi mở tệp CSV cố định trong thân hàm. Bộ dò che chú thích và chuỗi trước khi định vị hàm, kiểm tra cặp ngoặc, sau đó đọc đối số tại vị trí đã xác nhận. Bỏ qua trường hợp không xác định được phạm vi, kể cả khi thấy tên tệp. Nhận xét chỉ mô tả mã nguồn. Bài chưa biên dịch được nên chưa kết luận kết quả chạy.

Cả 328 bài qua kiểm tra định dạng và bộ rà soát tự động về mức, đoạn mã, gợi ý sửa và nhãn. 324 bài giữ nguyên. Số bất đồng với Task 2 Hybrid còn 49/328. Trên 32 mẫu dùng văn bản V16a, F1 nhãn trung bình theo bài từ 0,83542 lên 0,84583 và số bộ nhãn khớp từ 20 lên 21 ở cả hai GCC. Chênh lệch do một lỗi vòng lặp như Task 2. Bốn sửa đổi public chưa được xác nhận bởi mẫu. F1 nhãn nội bộ chỉ đo một phần yêu cầu. Cần thêm dữ liệu có nhãn cùng dạng đề và đánh giá mù lời nhận xét trước khi mở rộng luật.

## Tái lập

Chuẩn bị [dữ liệu và môi trường](REPRODUCE.md), bao gồm các kết quả GCC 11 và 15, chương trình mô phỏng và Bubblewrap. Chạy từ thư mục dự án trên Linux hoặc WSL. Phần học thử dùng Python 3.10, scikit-learn 1.6.1 và NumPy 2.2.6.

```bash
python -m src.replay_hybrid --check
python -m src.experiments.hybrid_regression
python -m src.experiments.task2_hybrid2 --refresh
python -m src.experiments.task3_hybrid3
```

Nếu đã có dữ liệu trung gian ở `results/runs/experiments/hybrid23plus`, bỏ `--refresh`. Mỗi bản đã loại có `report.json` cạnh tệp dự đoán. Tiền tố SHA-256 lần lượt là `22d2048f9799` và `b3f408a636b9`. Thư mục chạy thử không theo dõi trong Git. Tệp đã chấm được giữ riêng. Các lệnh không gửi bài.
