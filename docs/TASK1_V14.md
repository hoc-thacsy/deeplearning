# Task 1 sau khi nộp Task 3 V15b

**Giữ [Task 1 V11](../results/NOP_BAI/01_TOT_NHAT/Task1_V11_0.9146/predictions.json).** [V14](../results/NOP_BAI/02_THU_NGHIEM/Task1_V14/predictions.json) là đối chứng chưa nộp. Các giả định ở cuối trang cho phép loại tệp này khỏi mục tiêu 0,9286 mà không dùng lượt nộp.

## Khoảng cách trên bảng public

Theo [ảnh ngày 19/12 lúc 15:09](../results/BANG_XEP_HANG_3_TASK.md), Trương Long vẫn hạng 1/8 với trung bình 1,67. Task 3 V15b tăng 0,0084 lên 0,5198 và xếp thứ hai. Hai điểm đầu bằng nhau khi hiển thị. Ảnh không cho biết điểm trước làm tròn hoặc quy tắc phụ.

| Task 1 | V11 | Hạng nhất | Chênh lệch của V11 |
|---|---:|---:|---:|
| QWK tổng | 0,9146 | 0,9286 | −0,0140 |
| MAE tổng, thấp hơn tốt hơn | 0,8567 | 0,7744 | +0,0823 |
| Khớp độ phức tạp | 292 | 311 | −19 |
| Khớp ca biên | 266 | 277 | −11 |
| Khớp logic | 254 | 246 | +8 |

Ước tính số lượt khớp từ 328 bài. Mỗi tiêu chí biên dịch và nhập/xuất kém 3 lượt, chất lượng mã bằng nhau. Một bài có thể sai nhiều chiều hoặc có các sai lệch bù trừ nhau. Các tỷ lệ này không xác định cách làm của người khác, chiều sai trên từng bài hay phần đóng góp riêng vào QWK.

## Nên kiểm tra từ đâu?

Trên [32 bài có nhãn](KIEM_TOAN_DU_LIEU.md), V11 khớp 25 tổng điểm và chấm thấp cả 7 trường hợp còn lại. Trong 8 bài bị chặn ở câu đọc tệp P1, 5 bài có điểm tham chiếu cao hơn 1. Riêng nhóm bị chặn chiếm 127/144 sai số bình phương. Ba sai lệch 5, 6 và 8 điểm đóng góp 125 đơn vị. Đối chiếu LF/CRLF, cách khởi tạo biến đếm và hoán vị dòng chưa giải thích được mâu thuẫn. [Đề](../data/debai.md) yêu cầu tôn trọng câu tiên quyết.

**Ưu tiên 1.** Đối chiếu với mã gọi hàm, tệp CSV và quy tắc so sánh trường dữ liệu mà giảng viên cho phép dùng. Thử riêng từng khác biệt về tên tệp, số bản ghi, ngày và thời kỳ. Chỉ áp dụng thay đổi nếu xác nhận được hành vi của P1 và không mở điểm cho đối chứng đọc sai. Chưa có căn cứ suy rộng tỷ lệ lỗi P1 từ mẫu sang public.

**Ưu tiên 2.** Xác nhận chính sách cho điểm thuật toán đúng một phần và chi phí ở cận đề. Theo kết quả biên dịch GCC 11, trong 154 dự đoán V11 có độ phức tạp bằng 0, có 80 thuộc nhóm không biên dịch và 40 thuộc nhóm bị chặn P1. Trong 34 trường hợp còn lại, 15 thuộc đề loại trùng. Trong 64 bài loại trùng biên dịch được, 39 bài nhận dưới 2 điểm ca biên. Đây là phân bố dự đoán. Chưa có nhãn thật công khai cho loại trùng, ghép tên, cây và trận đánh. Nên kiểm chứng trên bài mẫu mới có điểm từng chiều trước khi sửa luật. Lần trừ đồng loạt cho 21 bài có dấu hiệu bậc hai ở V3 từng làm QWK giảm 0,0038.

## Thử nghiệm bổ sung

- [Bộ kiểm thử](../src/probes/round17.py) có hai seed, 96 ca ghép tên hoặc 108 ca loại trùng mỗi chương trình ở mỗi cấu hình. 63/71 bài public đủ kết quả giống nhau ở cả C++11 `-O0` và `-O2`. Hai cấu hình cùng sai hoặc cùng dừng bất thường vẫn có thể cho dấu hiệu giống nhau.
- [Bài nhiều câu](../src/probes/round17_multi.py) được kiểm tra lại ở P1 trước khi xét thứ tự và số phần tử ở P2. 11/20 bài được chọn vượt P1 và có kết quả nhất quán. Hai bài qua cả [12 ca P3 bổ sung](../src/probes/round17_p3.py) ở hai cấu hình. Giữ nguyên điểm ở mọi bài bị chặn trong một trong hai môi trường GCC 11 và 15.
- [V14](../src/experiments/task1_v14.py) kế thừa 9 thay đổi của V13 và thêm 11 trường hợp gồm 6 bài ghép tên, 4 bài loại trùng và 1 bài nhiều câu. So với V11, có 19 bài tăng một điểm và 1 bài giảm một điểm. Có trường hợp chỉ khớp một phần định dạng hoặc lỗi ở đầu vào lớn. Luật cộng điểm logic trong các trường hợp này chưa được xác thực. V14 và V11 cho cùng dự đoán trên 32 mẫu, QWK 0,8375 và MAE 0,8125.

### Chấm thử bốn chiều bằng Qwen2.5 7B

Giữ điểm biên dịch và chất lượng mã, thay các điểm nhập/xuất, logic, ca biên và độ phức tạp. Trên 17 bài mẫu đủ điều kiện, các chương trình biên dịch được và không bị chặn P1. Tập con này dễ hơn tập đầy đủ và đã dùng trong quá trình phát triển.

| Phương án trên cùng 17 bài | QWK | MAE | Lệch ít nhất 3 điểm |
|---|---:|---:|---:|
| V11 | 0,9940 | 0,0588 | 0 |
| Qwen đọc đề và mã | 0,2191 | 1,5882 | 2 |
| Qwen có thêm kết quả chạy | 0,1794 | 1,5882 | 3 |
| Trọng số 1/2 cho điểm nền, mỗi lượt Qwen 1/4, làm tròn từng chiều | 0,8816 | 0,7059 | 0 |

Hai lượt [chấm cục bộ](../results/runs/experiments/round17/model.json) trùng cả bốn chiều trên 9/17 mẫu và 63/110 bài public đã chọn. Không dùng điểm Qwen trực tiếp để thay V11. Trong V14, một số luật dùng mức đồng thuận làm điều kiện bổ sung cho bằng chứng chạy.

## Vì sao loại V14 khỏi mục tiêu?

Giả sử cùng 328 bài có trọng số bằng nhau, tổng điểm trong [0, 10], QWK chuẩn với khoảng cách theo điểm và hai chỉ số public được làm tròn gần nhất đến bốn chữ số. Mỗi thay đổi chỉ một điểm nên MAE có thể giảm tối đa 20/328, ít hơn khoảng cách 0,0823. Để đánh giá riêng QWK, dùng bất đẳng thức dưới đây.

Gọi p là tổng V11, z là tổng V14, y là tổng tham chiếu, n là số bài và E(x) = ΣᵢΣⱼ(xᵢ−yⱼ)²/n. Khi đó F(x,t) = E(x)(QWK(x)−t) = 2Σᵢ(xᵢ−trung bình x)yᵢ − tE(x).

Chọn q = 0,91465, a = 0,85675, t = 0,9284 và b = 0,156. Ta có F(p,q) ≤ 0 và Σ|yᵢ−pᵢ| ≤ na. Do đó

    F(z,t) ≤ F(z,t) − (t/q)F(p,q) + b(na − Σ|yᵢ−pᵢ|).

Các hạng tử yᵢ² triệt tiêu. Vế phải là tổng các hàm tuyến tính từng đoạn đạt cực đại tại 0, pᵢ hoặc 10. [Tính bằng phân số](../src/experiments/score_ceiling.py) cho cận trên −1598514479/2130718750, nhỏ hơn 0. Vì E(z) dương, QWK của đúng tệp V14 nhỏ hơn 0,9284. Kết luận này phụ thuộc giả định và không giới hạn những phương án khác. Điểm máy chủ của V14 chưa có.

## Kiểm chứng

[Thống kê đã lưu](../results/runs/experiments/task1_v14/report.json) · [Kiểm toán 15:09](../results/runs/experiments/course_audit/report_1509.json) · [Môi trường và dữ liệu](REPRODUCE.md)

Hai lệnh đầu chỉ cần Python và các tệp trong Git. Để dựng lại V14 từ kết quả chạy đã lưu, dùng hai lệnh cuối với dữ liệu lớp và môi trường của dự án. Không cần tải lại Qwen.

```bash
python -m src.verify_submissions --current
python -m src.experiments.score_ceiling Task1_V14
python -m src.portable_results restore
python -m src.experiments.task1_v14
```
