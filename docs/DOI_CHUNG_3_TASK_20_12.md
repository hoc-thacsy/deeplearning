# Chọn lượt nộp sau khi kiểm tra ba task

Ngày 20/12/2026 · Mốc đối chiếu là [bảng điểm lưu lúc 10:44](../results/BANG_XEP_HANG_3_TASK.md). Nhóm đứng thứ 1/9, trung bình 1,33. Sau mốc này, người nộp xác nhận [Task 3 V19 đạt 0,5221](../results/NOP_BAI/03_DA_NOP/2026-12-20_Task3_V19/manifest.json). Task 1 V18 và Task 2 V16 vẫn là thí nghiệm cục bộ. Các điểm trong cột khôi phục là kết quả public đã ghi nhận trước đó. Chưa có nhãn private.

| Task | Đang hiển thị ở mốc trên | Khôi phục | Bản thử | Quyết định |
|---|---|---|---|---|
| 1 · QWK | V15 · 0,9180 | [V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | [V18](../results/NOP_BAI/02_THU_NGHIEM/Task1_V18/predictions.json) | Giữ V15. Thay đổi quá nhỏ để vượt 0,9286. |
| 2 · Macro-F1 | V15 · 0,3695 | [V13 · 0,3718](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) | [V16](../results/NOP_BAI/02_THU_NGHIEM/Task2_V16/predictions.json) | Ưu tiên khôi phục V13 nếu vẫn đang ở V15. V16 cần thêm nhãn thật để đánh giá. |
| 3 · Phản hồi | V18b · 0,5282 | [V18b](../results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json) | [V19](../results/NOP_BAI/02_THU_NGHIEM/Task3_V19/predictions.json) | V19 giảm 0,0061. Khôi phục V18b khi có lượt. |

[Đề bài](../data/debai.md) ghi hai lượt mỗi ngày cho nhóm. Kiểm tra số lượt và phiên bản đang hiển thị trước khi chọn tệp. Nếu chỉ còn một lượt chung và Task 3 vẫn ở V19, ưu tiên khôi phục V18b. Sau đó mới khôi phục V13 cho Task 2 nếu cần. Task 2 và 3 đã đứng đầu lúc 10:44. Tăng điểm hai task này giúp tăng khoảng cách, chỉ Task 1 còn có thể cải thiện hạng trung bình ở mốc trên.

## Task 1 · Sai ở đầu vào, sai ở cách quy điểm

[Phép thử P1](../src/probes/reader_contract.py) tách 61 bài nhiều câu đã biên dịch trong 124 bài public. Trong 40 bài V15 chặn ở P1, 34 bài không khớp đủ trường ở bất kỳ lần chạy nào. Sáu bài còn lại gồm ba hàm gần đúng tên, hai khai báo thiếu định nghĩa và một hàm có kiểu tham số cùng kiểu trả về khác đề. Khi bộ thử gọi tên gần đúng, cả ba hàm đều dừng bất thường. Không cộng điểm P2–P4 cho nhóm này.

Trong 21 bài V15 cho qua P1, có 9 bài khớp đủ trường, 9 bài còn sai khác và 3 bài chỉ khớp khi truyền sẵn số dòng. Ba bài sau đều thuộc đề trận đánh. Nếu cùng hạ mỗi bài 1, 2 hoặc 3 điểm, cận trên QWK tương ứng xấp xỉ 0,92182, 0,92499 và 0,92757. Kết quả này chỉ áp dụng cho ba phương án đồng loạt vừa nêu. Cần bộ gọi chính thức để xác định hợp đồng của biến đếm và mức chấp nhận trường thiếu. Ép khớp mọi trường từng làm QWK mẫu giảm từ 0,8375 xuống 0,7156.

[Kiểm tra biên](../src/probes/paired_boundary.py) chạy lại 110 bài đơn đã biên dịch có V15 từ 9 điểm. Bảng đếm số chương trình khớp tất cả ca ở cả hai cấu hình tối ưu, sau khi chuẩn hóa khoảng trắng. Sai khác có thể đến từ định dạng, thời gian, kết quả hay lỗi chạy.

| Dạng | Đối chứng mỗi cấu hình | Khớp toàn bộ |
|---|---|---:|
| Armstrong | 31 số thỏa mãn trong miền đề, các số sát bên và biên trên, tổng 75 ca | 37/42 |
| Ghép tên | 60 ca, giữ chữ đầu họ và thay phần đuôi, duyệt mọi cặp tiền tố để lấy đáp án | 31/34 |
| Loại trùng | 20 ca, giữ vị trí lặp và đổi miền giá trị tới ±10⁹ | 24/34 |

Tiếp tục thử 11 cặp mảng trên từng bài loại trùng. Cặp đơn giản nhất là [0] và [−1]. Hai bài luôn bỏ đúng giá trị 0 và cho kết quả đúng khi dịch toàn bộ mảng đi −1. Một bài đã bị trừ điểm biên. V18 chỉ hạ edge_case từ 2 xuống 1 cho bài còn lại. Đây là giả thuyết về mức trừ. Không có bài loại trùng nào trong 32 mẫu thật. Với giả định cùng 328 bài, QWK trên thang 0–10, điểm hiển thị làm tròn bốn chữ số và MAE 0,8323, [cận trên](../src/experiments/score_ceiling.py) của V18 xấp xỉ 0,92012. [Kết quả chi tiết](../results/NOP_BAI/02_THU_NGHIEM/Task1_V18/manifest.json).

**Hướng tăng điểm tiếp theo.** Tám bài bị chặn P1 chiếm 127/144 đơn vị sai số bình phương trên 32 mẫu có nhãn. Ba bài được dự đoán 1 nhưng nhãn lần lượt là 6, 7 và 9, đóng góp 125 đơn vị. Cần xác minh điều kiện giảng viên coi P1 là đạt trước khi học mức điểm từng phần. Sau đó tách nhóm trường thiếu ở ngày tháng và danh sách lồng, kiểm tra theo từng họ lời giải, giữ nguyên ràng buộc tiên quyết. Với đề đơn, cần thêm bài có điểm thành phần cho ghép tên và loại trùng. Đánh giá riêng độ phức tạp và ca biên, hai chiều đang kém người dẫn đầu lần lượt 16 và 13 lượt khớp trên 328 bài. Chỉ số chính vẫn là QWK trên tổng điểm.

## Task 2 · Giảm nhãn logic gán thừa

[V16](../src/experiments/task2_v16.py) giữ V13 làm mốc. Với từng nhãn, hồi quy logistic cân bằng lớp dùng đặc trưng mã, cảnh báo và kết quả chạy. Mô hình dùng C = 0,5, seed 42 và trọng số mẫu thật gấp ba. Lần thứ nhất bỏ nhóm mẫu cùng đề hoặc cùng chương trình gốc mô phỏng khi kiểm tra, lần thứ hai bỏ toàn bộ dạng bài đang xét. Khi dự đoán public, lần thứ nhất dùng cả 471 mẫu có nhãn. Chạy cả hai cách trên hai bộ dữ liệu chạy thử GCC 11 và 15 đã lưu.

Chỉ bỏ nhãn logic khi hai bộ kết quả V13 đồng ý, cả bốn điểm mô hình cho logic dưới 0,15 và cùng một nhãn khác trên 0,85 ở cả bốn lần. Các ngưỡng mang tính thăm dò. Không dùng phản hồi hoặc mức yêu cầu của Task 3. Giữ nguyên các nhãn hiếm. Hai bài public thay đổi thuộc dạng loại trùng và cây.

| Tập | Macro-F1 V13 | Macro-F1 V16 | Micro-F1 V13 → V16 |
|---|---:|---:|---:|
| 32 mẫu thật · GCC 11 | 0,77674 | 0,77674 | 0,85057 → 0,85057 |
| 32 mẫu thật · GCC 15 | 0,71340 | 0,71340 | 0,82759 → 0,82759 |
| 439 mô phỏng · GCC 11 | 0,65769 | 0,65841 | 0,74948 → 0,75210 |
| 439 mô phỏng · GCC 15 | 0,64170 | 0,64239 | 0,73582 → 0,73831 |

Trong 13 lần bỏ nhãn trên tập mô phỏng, 10 lần loại đúng nhãn thừa và 3 lần mất nhãn đúng. Cả 32 bài thật đều không đổi. Việc chọn ngưỡng sau khi xem các kết quả này khiến độ tăng trên dữ liệu mô phỏng còn mang tính thăm dò. Bước tiếp theo là bổ sung các bài có đồng thời lỗi thuật toán và logic rồi đánh giá trên một tập chưa dùng chọn ngưỡng.

V13 dự đoán 115 nhãn logic. Nếu máy chấm lấy trung bình F1 của 10 nhãn trên cùng 328 bài, bỏ hai dự đoán làm giảm Macro-F1 nhiều nhất 2/585, xấp xỉ 0,00342. Với T nhãn logic thật, số lần đúng mất đi tối đa là min(2,T), còn mẫu số F1 giảm 2. Mức giảm bị chặn bởi 2 × min(2,T) / [10 × (115 + T)], lớn nhất khi T = 2. Đây là giới hạn rủi ro có điều kiện, không dự báo điểm. [Số liệu và độ nhạy](../results/NOP_BAI/02_THU_NGHIEM/Task2_V16/manifest.json).

## Task 3 · Nêu nguyên nhân cụ thể ở Level 2

[V19](../src/experiments/reader_trials.py) đổi 6/328 phản hồi, giữ toàn bộ nhãn và tất cả phản hồi Level 1, 3. Ba trường hợp viết lệch tên trước đây dễ bị hiểu thành chưa làm bài. V19 nói rõ đã có định nghĩa nhưng tên hàm không khớp giao diện. Hai trường hợp chỉ khai báo và một trường hợp dùng danh sách liên kết được giải thích riêng. Không đưa mã sửa, tên thay thế hay chỉ dẫn đổi dòng. Sáu chương trình đối chứng khi cố ý hoán vị tên hàm đều được phát hiện, khi gọi đúng tên thì khôi phục hành vi gốc.

**Kết quả sau nộp.** Điểm giảm từ 0,5282 xuống 0,5221 dù các kiểm tra tự động về mức phản hồi, nhãn và nguy cơ lộ lời giải đều đạt. Chênh lệch điểm tổng không cho biết phản hồi cụ thể nào bị trừ hay nguyên nhân. Tạm dừng mở rộng luật này. Chưa có phản hồi tham chiếu cho sáu bài này. Bước tiếp theo là so sánh mù sáu cặp cũ và mới theo độ chính xác, mức gợi ý và khả năng hiểu nguyên nhân. Giữ nguyên nhãn khi đánh giá tác động của văn bản. [Tổng hợp](../results/NOP_BAI/02_THU_NGHIEM/Task3_V19/manifest.json).

## Kiểm tra hoặc chạy lại trên máy khác

Tại thư mục gốc, chỉ cần Python 3.10 trở lên để kiểm tra ba tệp và bản phục hồi đã lưu.

~~~bash
python -m src.handoff
python -m unittest -q tests.test_reader_trials
~~~

Để tái lập thí nghiệm, cần [dữ liệu lớp](../data/README.md), cache đã giải nén theo [hướng dẫn bàn giao](BAN_GIAO_PC.md), môi trường Python của dự án và Linux hoặc WSL có Bubblewrap. Lần chạy này dùng GCC 15.2.0, C++11, -O0 và -O2, Python 3.12, NumPy 2.2.6, scikit-learn 1.6.1. Các tệp predictions.json đã có sẵn. Lệnh tạo thử nghiệm từ chối ghi đè kết quả khác nội dung.

~~~bash
python -m src.experiments.reader_trials
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m src.experiments.task2_v16
python -m src.verify_submissions --current
~~~
