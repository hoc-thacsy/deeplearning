# Ba thử nghiệm ngày 20/12/2026

**Kết quả cuối buổi sáng.** Đã khôi phục Task 1 V15 · 0,9180 sau khi V16 và V17 đều giảm. [Task 2 V15](TASK2_V15.md) đạt 0,3695 và [Task 3 V18b](TASK3_V18.md) đạt 0,5282. Xem [kế hoạch 21/12](KE_HOACH_TOP_1.md). Phần dưới lưu lại giả thuyết và mốc so sánh lúc 07:00.

**Mục tiêu là cải thiện điểm và giữ hạng 1/9 public.** Theo ảnh 07:00, trung bình hạng là 1,33. Task 1 còn cách đầu bảng 0,0106 QWK. Task 2 dẫn 0,0088 Macro-F1. Task 3 vừa tăng 0,0054 và dẫn 0,0054. Phiên bản Task 3 được suy ra từ tệp V16a đang mở và lịch bàn giao. Ảnh chỉ xác nhận điểm, hạng và giờ.

| Task | Mốc khôi phục | Thử nghiệm | Đổi trên 328 bài | Chỉ số trên 32 mẫu trước → sau |
|---|---|---|---:|---|
| 1 | [V15 · 0,9180](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | [V16](../results/NOP_BAI/02_THU_NGHIEM/Task1_V16/predictions.json) | 10 | QWK 0,8375 → 0,8375 |
| 2 | [V13 · 0,3718](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) | [V14](../results/NOP_BAI/02_THU_NGHIEM/Task2_V14/predictions.json) | 1 | Macro-F1 0,77674 → 0,77674 |
| 3 | [V16a · 0,5252](../results/NOP_BAI/01_TOT_NHAT/Task3_V16a_0.5252/predictions.json) | [V17](../results/NOP_BAI/02_THU_NGHIEM/Task3_V17/predictions.json) | 13 | F1 nhãn theo bài 0,81458 → 0,81458 |

**Chưa đo được mức tăng trên 32 mẫu**. Có 239/328 bài public thuộc bốn dạng vắng trong mẫu. Mẫu đã được dùng để phát triển luật. F1 nhãn Task 3 không đánh giá chất lượng nhận xét. Chi tiết trong [kiểm toán](KIEM_TOAN_DU_LIEU.md).

## Task 1 · Điểm từng phần và ca biên

Hai bộ ca thử dùng seed 201201 và 201203. Với Armstrong, tính tổng lũy thừa bằng số nguyên, gồm cả số chứa chữ số 0. Với ghép tên, liệt kê mọi cặp tiền tố khác rỗng và lấy chuỗi nhỏ nhất. Với mảng, giữ lần xuất hiện đầu, kiểm tra cả số lượng, thứ tự, giá trị âm, số 0, hai cận và độ dài 10.000. Chạy C++11 trong Bubblewrap ở -O0 và -O2. Không chạy mã sinh viên trực tiếp trên máy chủ.

Có 178 dòng public đủ điều kiện chạy, ứng với 177 chương trình phân biệt theo dạng đề và nội dung. Có 168 dòng của 167 chương trình trả đủ kết quả nhất quán. 10 chương trình còn lại giữ dự đoán V15. Luật yêu cầu thống nhất giữa hai bộ ca và hai nguồn bằng chứng GCC 11/15, có tham khảo hai lượt chấm Qwen2.5 7B đã lưu. Nếu không đủ dữ liệu thì giữ nguyên. 124 bài nhiều câu hoàn toàn không đổi. Không dùng phản hồi hoặc nhãn thật để quyết định điểm.

| Phép thay đổi | Số bài | Dấu hiệu |
|---|---:|---|
| Logic tăng một | 7 | Ghép đúng một phần tiền tố, giữ được giá trị mảng dù sai định dạng, hoặc đúng một số trường hợp |
| Ca biên tăng một | 1 | Đáp án xuất hiện sau lời nhắc ở nhiều ca thử, vẫn trừ điểm định dạng |
| Ca biên giảm một | 1 | Qua nhóm thường và mảng lớn nhưng sai ca biên ở cả hai bộ |
| Hiệu năng tăng một | 1 | Xử lý hết các mảng lớn mà không dừng bất thường, vẫn sai đầu ra |

Đổi tham số thử với seed 271211 và 281223 sau khi chốt V16, **9/10 quyết định lặp lại**. Một số ca cố định vẫn trùng nên đây là phép đo độ ổn định. Trên mẫu, MAE vẫn 0,8125, có bốn bài lệch ít nhất ba điểm. Cả 10 thay đổi nằm ở hai dạng đề vắng trên mẫu.

Giả sử cùng 328 bài có trọng số bằng nhau, điểm nguyên 0–10, QWK cách đều và làm tròn bốn chữ số. Từ QWK và MAE V15, phép kiểm [bất đẳng thức](../src/experiments/task1_v15_bounds.py) trên tổng theo nhóm điểm trước và sau cho khoảng bao 0,90935 < QWK V16 < 0,93034. Đây là cận toán học, không biểu thị xác suất hay dự báo. Cận dưới cao hơn 0,8924 của hạng 3 theo ảnh. Cận trên chưa loại được mốc 0,9287, song chưa có bằng chứng để kỳ vọng đạt mốc này. Tiếp theo cần đối chứng độc lập cho hàm đọc tệp và nhãn chấm của từng chiều, nhất là hiệu năng và ca biên.

## Task 2 · Dừng vòng lặp ở chữ số 0

Một vòng lặp xử lý số có thể dừng ngay khi chữ số cuối bằng 0 dù phần còn lại vẫn khác 0. Ví dụ khi phân tích 407 từ phải sang trái, sau chữ số 7 còn 40. Nếu chỉ nhìn chữ số hàng đơn vị, vòng lặp có thể bỏ qua chữ số 4. Đây là giả thuyết có thể kiểm tra bằng một phép thay đổi giới hạn trên bản sao tạm.

Chỉ bỏ phép lấy dư cho 10 ở điều kiện dừng, giữ nguyên thân vòng lặp. Hai mức tối ưu phải cho cùng danh sách ca chuyển từ sai sang đúng, chỉ trên số chứa 0, ít nhất ba ca, và bản sửa phải đúng toàn bộ. Trong hai ứng viên, chỉ một bài thỏa. Ở mỗi mức tối ưu, số ca đúng tăng từ 48/55 lên 55/55. Bốn đối chứng tự tạo đều cho kết quả mong đợi, gồm hai cách viết lỗi, một bản đúng và một bản còn lỗi khác. Chúng cùng một khung chương trình nên chưa đại diện cho mọi cách giải.

| Biến thể | Macro-F1 mẫu | Macro-F1 tổng hợp, 439 bài, cache GCC 11 | Thay đổi trên public |
|---|---:|---:|---|
| V13 | 0,77674 | 0,65769 | Mốc đã chấm |
| Thử bổ sung nhãn vòng lặp ở cận chuỗi | 0,77674 | 0,66335 | 1 bài, không đưa vào V14 |
| V14, dừng ở chữ số 0 | 0,77674 | 0,65769 | 1 bài, chỉ thêm lỗi vòng lặp |

Quy tắc cận chuỗi có bốn ca tổng hợp dương tính cùng nguồn. V12 từng thêm nhãn mảng/chuỗi cho trường hợp này và mất 0,0006. Lần đó không đo trực tiếp nhãn vòng lặp. V14 tách hẳn câu hỏi này ra. Chưa có ca phù hợp với điều kiện mới trên 32 mẫu và 439 biến thể. Tín hiệu trực tiếp của V14 là kiểm thử thực thi, chưa xác nhận cách giảng viên gán nhãn.

Với Macro-F1 trung bình đều 10 lớp trên 328 bài, một nhãn vòng lặp thêm vào 20 dự đoán dương tính có mức giảm tối đa 1/(10 × 41) ≈ 0,00244. Nếu nhãn thêm là dương tính giả, mức giảm lớn nhất xảy ra khi 20 dự đoán cũ đều đúng và đã đủ mọi dương tính thật. Kể cả sai số làm tròn 0,00005 của mốc 0,3718, cận dưới vượt 0,3693, cao hơn 0,3630 hiện tại. Cận này chỉ áp dụng theo giả định trên và không bảo đảm tăng điểm. [Công thức](../src/experiments/task2_v12.py).

## Task 3 · Tập trung vào bằng chứng quan sát được

Từ V15b đến V16a, chỉ bỏ 38 trích dẫn GCC ở mức 2 và giữ toàn bộ nhãn. Điểm tăng từ 0,5198 lên 0,5252. Không có chấm điểm từng câu để biết chính xác lý do. V17 thử hai thay đổi sau.

- 8 bài mức 2 đã bị chặn P1 trong cả hai nguồn kiểm thử và chỉ dự đoán lỗi logic. Giữ lý do P1 và quy định không chấm P2–P4. Bỏ nhận xét kiểm tra riêng câu phụ để tránh làm loãng nguyên nhân.
- 5 bài kết thúc bình thường nhưng luôn để trống đầu ra ở cả phép đo cũ lẫn mới. Giữ nhãn nhập/xuất, bỏ nhãn logic thiếu bằng chứng. Ở mức 3 có thêm gợi ý theo dõi luồng thực thi. Không in gì vẫn có thể do lỗi logic bên trong.

Tổng cộng chỉ đổi 11 phản hồi mức 2 và hai mức 3. Mức 1 giữ nguyên. Hai bộ lọc tĩnh không gắn cờ trong 328 bài. Chỉ một lời nhận xét mẫu thay đổi, bộ nhãn khớp hoàn toàn vẫn là 18/32. Chưa có cận rủi ro cho cách tính điểm Task 3. **Nên giữ V16a** đến khi có đối chứng riêng về thay lời văn và thay nhãn, hoặc có đủ lượt phục hồi.

## Chọn lượt và tái lập

[Task 1 V17](TASK1_SAU_V16.md) đạt 0,9123 và đã được thay bằng V15. Bản dự phòng nên dùng cho Task 2 và 3 là V13 và V18b. [Chọn tệp](../results/NOP_BAI/README.md).

[Nhật ký máy](../results/runs/experiments/round20/report.json) · [Mã sinh ba tệp](../src/experiments/round20.py) · [Bộ ca thử](../src/probes/robust20.py) · [Đối chứng vòng lặp](../src/probes/digit_loop.py) · [Tái lập bộ đã chấm](../results/REPLAY_20261220.md).

Trên máy mới, chạy hai lệnh đầu để xem đường dẫn và kiểm tra tệp. Chỉ khi muốn tái lập thí nghiệm mới cần dữ liệu lớp, môi trường Python đã cài thư viện và hai lệnh cuối. Dùng Linux với Bubblewrap và GCC 15 khi chạy lại mã C++. Cache đã lưu các quan sát, không chứa mã nguồn sinh viên.

```bash
python -m src.handoff
python -m src.experiments.round20
python -m src.portable_results restore
python -m src.experiments.round20 --build
```
