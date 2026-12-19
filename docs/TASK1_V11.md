# Task 1 V11 · Kiểm tra từng phần của kết quả

[Tệp V11](../results/NOP_BAI/02_THU_NGHIEM/Task1_V11/predictions.json) chưa nộp. [Bản V8](../results/NOP_BAI/01_TOT_NHAT/Task1_V8_0.9090/predictions.json) đang đạt 0,9090, hạng 2. Mốc cần vượt là 0,9286. Các bản dùng cùng 328 mã bài.

| Phiên bản | QWK trên 32 mẫu | MAE trên 32 mẫu | Số bài public thay đổi so với V8 | Cận trên QWK có điều kiện, làm tròn lên |
|---|---:|---:|---:|---:|
| V8 | 0,8314 | 0,8750 | 0 | Điểm public 0,9090 |
| [V9](TASK1_V9.md) | 0,8333 | 0,8438 | 22 | 0,926715 |
| [V10](TASK1_V10.md) | 0,8375 | 0,8125 | 23 | 0,927936 |
| V11 | 0,8375 | 0,8125 | 25 | 0,929227 |

**Mức trần 0,929227 chỉ hơn điểm người dẫn đầu khoảng 0,00063.** Phép tính [dùng QWK và MAE đã công bố](CAN_QWK.md) cho phép các thay đổi diễn ra theo hướng thuận lợi nhất. Chưa có bằng chứng cho thấy V11 đạt gần mức này. Nên dùng V11 để đo hiệu quả khi còn lượt sau Task 3 và có thể quay lại V8.

## Kiểm tra bổ sung

[Bộ thử](../src/probes/task1_components.py) chạy trong Bubblewrap, không dùng phản hồi hay mức yêu cầu của Task 3. Từng chương trình nhận 12 cặp đầu vào có cùng đáp án, đối chiếu ở hai chế độ tối ưu hóa. Có 60/71 chương trình trả kết quả đủ và ổn định. Mười chương trình vượt qua bước sàng lọc được kiểm tra thêm 24 đầu vào ngẫu nhiên với seed khác. Cả mười đều có kết quả ổn định ở lượt này.

- Ghép tên đăng nhập. Thay phần sau ký tự đầu của từ thứ hai. Tên nhỏ nhất vẫn như cũ vì thêm hậu tố vào một tiền tố hợp lệ luôn làm chuỗi lớn hơn trong thứ tự từ điển. Chỉ cộng một điểm logic khi đúng 24/24 ca ghép cặp, đúng ít nhất 20/24 ca xác nhận, các lần sai trong lượt xác nhận vẫn tạo tiền tố hợp lệ và hai bộ cũ đúng ít nhất 32/48.
- Loại phần tử trùng. Lặp lại giá trị đã xuất hiện và bảo toàn thứ tự gặp lần đầu. Chỉ cộng một điểm logic khi số lượng và tập giá trị luôn đúng trên cả bốn bộ ca, lỗi còn lại chỉ thuộc thứ tự. Vẫn giữ phần trừ do in sai thứ tự.

[Luật V11](../src/experiments/task1_v11.py) chỉ áp dụng cho bài đang có 2/4 điểm logic. So với V10, hai bài public được cộng một điểm. Hai dạng đề này vắng hoàn toàn trên 32 bài có nhãn. Toàn bộ cải thiện đo được trên mẫu đến từ V9 và V10, mỗi bản chỉ đổi một mẫu. Cả bốn mẫu lệch ít nhất ba điểm vẫn còn. Không sửa bài bị chặn P1 hay có dấu hiệu kết quả thực thi dao động.

So với V8, có 17 bài tăng một điểm, hai bài tăng hai điểm, năm bài giảm một điểm và một bài giảm hai điểm. Chênh lệch tuyệt đối cộng lại là 28 điểm. Dù tất cả thay đổi đều đúng hướng, MAE vẫn từ khoảng 0,8201 trở lên. Cần thêm các bài đã chấm được phép sử dụng, đặc biệt cho bốn dạng đề còn thiếu.

## Tái lập

Đã có tệp kết quả trong Git. Để chạy lại từ cache cần thêm dữ liệu do lớp cấp và thư viện dự án. [Hướng dẫn chuyển máy](REPRODUCE.md).

```bash
python -m src.portable_results restore
python -m src.probes.task1_v9
python -m src.experiments.task1_v9
python -m src.probes.task1_v10
python -m src.experiments.task1_v10
python -m src.probes.task1_components
python -m src.experiments.task1_v11
python -m src.experiments.score_ceiling Task1_V11
python -m src.experiments.task3_v13
python -m src.experiments.package_round14
```
