# Task 1 V17 · Kết quả public 0,9123

**Người học xác nhận đã nộp lại [V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) sau [V17](../results/NOP_BAI/02_THU_NGHIEM/Task1_V17/predictions.json).** Giữ V15 với mốc public đã biết 0,9180. Chưa có ảnh sau lần khôi phục cuối. Ảnh V17 ghi 0,9123, giảm 0,0057, hạng 2 Task 1 và hạng 1/9 tổng.

## Vì sao cách sửa này không hiệu quả

V17 hạ 26 điểm trên 8 bài. Phép thử đã xác minh lỗi chương trình nhưng chưa xác minh mức giảng viên trừ cho từng lỗi. Việc từ 10 xuống 3 chỉ vì hành vi khác nhau giữa các bản GCC là lựa chọn rủi ro nhất. Một chương trình có thể thiếu giá trị trả về nhưng vẫn in đáp án đúng trên môi trường chấm. Mẫu có nhãn không thay đổi khi chạy các luật mới nên không đo được tác động trước khi nộp.

Với giả định tính QWK bên dưới, [phép tính từ điểm hai phiên bản](../src/experiments/task1_after_v16.py) cho thấy tổng sai số bình phương tăng **46–82**. Hai thay đổi 10 → 9 chỉ có thể làm tăng nhiều nhất 2 vì điểm tham chiếu tối đa là 10. Do đó **sáu thay đổi liên quan đến treo và thiếu giá trị trả về làm tăng ít nhất 44** khi xét chung. Không đủ thông tin để phân bổ mức tăng cho từng nhóm nhỏ hay từng bài.

Gọi $L$ là mức tăng sai số bình phương. Theo công thức QWK, $L=(q_{15}-q_{17})E_{15}+(1-q_{17})\Delta E$. MAE cũ giới hạn trung bình điểm tham chiếu, còn $y^2\le10y$ cho cận trên của $E_{15}$. Tính cả sai số làm tròn hai QWK cho $45{,}61<L<82{,}17$. Tổng bình phương các thay đổi bằng 112 nên $L$ chẵn nếu điểm nguyên. Kể cả cho phép điểm lẻ và nhân cả tám thay đổi với cùng một hệ số từ 0 đến 1, mức tăng QWK so với V15 cũng dưới 0,001. Cận này chỉ áp dụng cho phép co đồng đều, không áp dụng cho việc chọn tập con hay làm tròn từng bài.

## Hướng tiếp theo

1. Giữ V15 làm mốc. Tách phát hiện lỗi và dự đoán số điểm được giữ lại. Ưu tiên mẫu giảng viên đã chấm có đầu ra đúng nhưng lỗi UBSan, có treo một phần và có treo toàn bộ. Tách theo đề và họ lời giải khi kiểm định. Bốn dạng thiếu nhãn hiện chiếm 239/328 bài public.
2. Cố định P1 theo đề. Đối chiếu bộ gọi chính thức nếu có, nhất là biến đếm đầu vào, ngày tháng và danh sách lồng. Không dùng kết quả P2 độc lập để cấp điểm khi P1 sai.
3. Kiểm tra từng nhóm luật riêng trên mẫu có phát sinh thay đổi. Ghi QWK, MAE, số lỗi từ 3 điểm và tỷ lệ khớp từng chiều. Khi nhiều bản GCC mâu thuẫn, giữ dự đoán cũ đến khi có dữ liệu chấm cùng kiểu lỗi. Không dành thêm lượt cho biến thể chỉ chỉnh độ mạnh của tám thay đổi.

## Bài học từ các lần nộp

| Phiên bản | QWK public | MAE | Thay đổi QWK so với dòng trên |
|---|---:|---:|---:|
| V6 | 0,9029 | 0,9512 | |
| V8 | 0,9090 | 0,9055 | +0,0061 |
| V11 | 0,9146 | 0,8567 | +0,0056 |
| V15 | 0,9180 | 0,8323 | +0,0034 |
| V16 | 0,9168 | 0,8323 | −0,0012 |
| Khôi phục V15 | 0,9180 | | +0,0012 |
| V17 | 0,9123 | | −0,0057 |

Nguồn gồm [bảng điểm](../results/BANG_XEP_HANG_3_TASK.md), [lịch sử V15](TASK1_V15.md) và ảnh người nộp gửi. Ảnh khôi phục chỉ hiển thị điểm chính. [V16](THU_NGHIEM_20.md) đổi 10 tổng điểm đúng một đơn vị, gồm 7 điểm logic, 2 ca biên và 1 độ phức tạp. Với 328 bài trọng số bằng nhau và điểm nguyên, MAE của hai lượt đều ứng với 273 điểm sai tuyệt đối. Vì mỗi thay đổi làm sai số tuyệt đối tăng hoặc giảm đúng 1, có 5 lần tốt lên và 5 lần xấu đi. Tỷ lệ khớp logic giảm từ 251 xuống 247 trên 328 bài. Không thể xác định 5 bài nào tốt lên từ các số tổng hợp.

V15 đã hơn người dẫn đầu 5 bài khớp logic, còn kém 16 bài về độ phức tạp và 13 bài về ca biên. QWK tính trên tổng điểm và phạt bình phương độ lệch. Sửa vài lỗi một điểm chưa chắc làm tăng hạng. Vì thế V17 tìm trường hợp được cộng nhiều điểm dù thực thi không cho kết quả ổn định.

## Những gì đã kiểm tra

Hai thư mục lớp có đủ 32 mẫu và 328 bài public. Bản sao trong `data/public-test-cham-diem-phan-hoi-2-files/` khớp dấu vết đầu vào của GCC 11 và 15 đã lưu, SHA-256 bắt đầu bằng `d828de26beb7`. Hai thư mục người dùng chép ở gốc vẫn nguyên vẹn. Không tìm thấy bộ gọi hàm chính thức của giảng viên. Mã C++ chạy trong Bubblewrap bên trong Docker không có mạng, GCC 14.2.0, C++11, `-O0` và `-O2`. Chỉ dùng đề, mã bài, kết quả chạy và V15 làm mốc. Không dùng phản hồi, nhãn Task 2/3 hay gán điểm theo mã bài.

- **P1.** Trong 124 bài nhiều câu, 63 bài không biên dịch theo kiểm tra cũ, 40 bị chặn ở P1 và 21 qua P1. [Phép thử mới](../src/probes/task1_recheck.py) tách số lượng, thứ tự tên và toàn bộ trường. Dùng tệp gốc, tên theo đề, xuống dòng LF, đảo thứ tự, 5 bản ghi rải đều và bỏ xuống dòng cuối. Với mảng, thử cả biến đếm đầu vào bằng 0 và bằng số dòng dữ liệu. Trong 40 bài bị chặn, 6 không gọi được qua giao diện kiểm thử và 34 còn lại có 720 lượt chạy, không lượt nào đúng đủ trường. Một bài luôn trả đúng tên nhưng giữ con trỏ tới biến đã hết vòng đời. Cả 5 bài chạy đúng P2 riêng lẻ vẫn bị chặn. Trong 21 bài qua P1, 9 bài đúng đủ ở mọi cấu hình, 3 bài đúng ở một số cấu hình, 9 bài chưa khớp đủ. Sáu chương trình đối chứng cho kết quả mong đợi, gồm một bản thiếu ngày/tháng.
- **Không siết đồng loạt P1.** Trên 32 mẫu có nhãn, 8 bài bị chặn đóng góp 127/144 tổng sai số bình phương của V15. Tuy nhiên [luật bắt buộc đủ trường trước đây](TASK1_V15.md) đã làm QWK mẫu giảm từ 0,8375 xuống 0,7156. V17 giữ nguyên mọi quyết định P1. Nếu P1 sai, P2–P4 không được tính.
- **P2 dựng cây.** [Bộ thử](../src/probes/task1_tree.py) dùng thứ tự duyệt có ký hiệu cho nhánh trống để kiểm tra cả hình dạng cây. Trong 10 bài cây qua P1, gọi được 9 bài. Có 4 bài qua ca thông thường ở cả hai cấu hình, chỉ 1 bài qua từng ca so sánh ngày, trùng ngày sinh hoặc khác kỷ nguyên. Không bài nào đúng cả 6 ca. Hai cây đối chứng đúng đủ. Trượt ca khó riêng lẻ chưa đủ để bỏ 4 điểm P2.
- **Bài đơn.** [Bộ thử giới hạn](../src/probes/task1_limits.py) chạy 5.104 lượt trên 186 bài public biên dịch được, thêm 312 lượt trên 13 mẫu và 246 lượt trên 9 chương trình đối chứng. Các mảng 10.000 phần tử gồm dãy tăng, giảm, xen kẽ dấu, phần tử mới ở cuối và toàn trùng. [Lượt lặp](../src/probes/task1_repeat.py) kiểm tra thêm đầu vào khác và UBSan. Lỗi truy cập bộ nhớ ở kích thước lớn chưa đủ kết luận về độ phức tạp thuật toán. Nhánh trừ điểm hiệu năng cho 4 bài thường xuyên dừng bất thường chỉ có cận trên 0,9226 và đã bị loại.

## V17 thay đổi 8/328 tổng điểm

| Nhóm | Số bài | Tổng cũ → mới | Căn cứ và rủi ro |
|---|---:|---|---|
| Treo lặp lại | 3 | 6 → 2, 4 → 2, 5 → 2 | GCC 11 và 15 chỉ ghi nhận treo hoặc lỗi chạy. GCC 14 không cho đáp án đúng và tái hiện quá thời gian ở lượt sau. Giữ điểm biên dịch và chất lượng mã. |
| Armstrong thiếu giá trị trả về | 2 | 10 → 3, 7 → 3 | Hai kho UBSan báo thiếu `return`. GCC 14 và 15 không hoàn tất bình thường trong các ca chính. GCC 11 có bài đúng 28/28. Đây là rủi ro lớn nhất nếu môi trường chấm giống GCC 11. |
| Dựng cây thiếu giá trị trả về | 1 | 9 → 5 | P1 qua, P2 lỗi ở cả 6 ca mới và UBSan xác nhận. Bỏ 4 điểm P2 theo giả thuyết chấm nghiêm, dùng lại phân bổ rubric của hệ thống. Kiểm tra trước đây cho 5/5 trên GCC 11 và 0/5 trên GCC 15. |
| Loại trùng có số 0 | 2 | 10 → 9 | Giảm một điểm ca biên. [Kiểm chứng sau khi chọn](../src/probes/task1_zero.py) trên 64 bài mảng cho thấy hai bài này đúng khi kết thúc bằng 1 nhưng sai khi đổi thành 0 ở 3/5 và 4/5 cặp. Kết quả lặp ở hai mức tối ưu. Cả 3 bản đối chứng đều đúng. |

V17 xuất phát từ V15. Chỉ một thay đổi trùng với V16. Bản thử rộng hơn có 9 thay đổi bị loại vì có một bài thiếu `return` vẫn trả kết quả đúng trên một số ca mới. Cả V15 và V17 cùng đạt QWK 0,8375, MAE 0,8125, 4 bài lệch từ 3 điểm trên mẫu. Không có thay đổi nào trên mẫu nên chưa thể ước lượng xác suất lên hạng từ đó. Mẫu chỉ có danh sách liên kết và Armstrong, thiếu bốn dạng chiếm 239/328 bài public.

## Phân tích khả năng vượt điểm đầu bảng trước khi nộp

Giả định máy chủ tính QWK chuẩn trên tổng điểm nguyên 0–10 của đúng 328 bài, trọng số bằng nhau, làm tròn gần nhất tới bốn chữ số. Điểm QWK và MAE của V15 phải thuộc đúng tệp đã lưu. Ảnh không xác nhận mã băm máy chủ. Các cận chỉ áp dụng cho lần chấm public hợp lệ.

| Thử nghiệm | Số bài sửa | Mức giảm sai số bình phương tối thiểu cần có để hiện 0,9287 | Mức giảm nếu mọi tổng mới đều đúng |
|---|---:|---:|---:|
| Chỉ xử lý treo | 3 | 95 | 29 |
| Chỉ sửa ca biên | 2 | 99 | 2 |
| Treo và ca biên | 5 | 96 | 31 |
| V17 | 8 | 97 | 112 |

Với ba bài treo, [cận trên](../src/experiments/score_ceiling.py) là 0,92536. Với 5 bài treo và ca biên, kể cả khi cả 5 bài có điểm tham chiếu ít nhất 1, mức giảm tối đa chỉ là 81. V17 có thể đủ về mặt toán học, nhưng kết quả phụ thuộc nhiều vào giả thuyết thiếu `return`. Nếu bài đổi từ 10 xuống 3 thực ra được 5 và bảy tổng mới còn lại đúng hết, mức giảm chỉ còn 84, dưới mức 97 cần thiết. Các ví dụ này chỉ minh họa độ nhạy của QWK.

Gọi $p$ là tổng cũ, $y$ là điểm tham chiếu, $E$ là mẫu số QWK sau khi quy về tổng sai số bình phương và $m$ là trung bình dự đoán cũ. Từ $qE=2\sum(p-m)y$, tổng sai số tuyệt đối 273 và $q\le 0{,}91805$, suy ra $E>9200$. Trung bình tham chiếu cách $m$ không quá $273/328$, nên với V17, $\Delta E\le 19{,}147$. Để chạm 0,92865, mức giảm sai số bình phương phải ít nhất $0{,}0106 E-0{,}07135\Delta E$, làm tròn lên được 97. [Chứng nhận bằng phân số](../src/experiments/task1_after_v16.py) dùng [bất đẳng thức của V15](../src/experiments/task1_v15_bounds.py) cho cận dưới QWK V17 lớn hơn **0,89280**, sát điểm hạng 3 trong ảnh là 0,8924. Cận này không đảm bảo giữ hạng nếu bảng thay đổi, dữ liệu chấm khác hoặc tệp bị từ chối.

## Kiểm tra tệp và tái lập

SHA-256 của V17 là `1d55f91b1ee1d734a87185e71c9080d5345a7cca2d7b267be1a76056c2f79858`. Kiểm tra tệp trên Windows bằng lệnh sau.

```powershell
python -X utf8 -m src.experiments.task1_after_v16 --check
```

Để chạy lại cần dữ liệu lớp và kho kết quả đã khôi phục. Chạy năm phép thử trong môi trường Linux cách ly có Python 3.12, GCC 14.2, Bubblewrap và util-linux. Mỗi phép thử ghi JSON ra stdout. Bước tổng hợp cuối dùng Python có NumPy để nạp mô-đun kiểm toán. Các lệnh dưới đây dành cho shell Linux với thư mục kết quả ghi được. Trong phiên Windows này Docker gắn dữ liệu, mã và kết quả chỉ đọc, PowerShell nhận stdout và lưu trên máy. Không chạy trực tiếp mã bài sinh viên trên Windows.

```bash
python -m src.portable_results restore
python -m src.probes.task1_recheck > results/runs/task1_recheck.json
python -m src.probes.task1_tree > results/runs/task1_tree.json
python -m src.probes.task1_limits > results/runs/task1_limits.json
python -m src.probes.task1_repeat > results/runs/task1_repeat.json
python -m src.probes.task1_zero > results/runs/task1_zero.json
python -m src.experiments.task1_after_v16
```

Báo cáo và các nhánh đối chứng nằm trong `results/runs/experiments/task1_after_v16/`. Thời gian chạy và hành vi không xác định có thể khác theo máy. Chương trình kiểm tra mã băm bản tái lập trước khi ghi báo cáo. Tệp V17 trong thư mục nộp được giữ riêng.
