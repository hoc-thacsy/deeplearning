# Kiểm thử lọc trùng và lựa chọn phản hồi ngày 23/12/2026

## Kết luận cho lượt nộp

Hai bản thử dưới đây chưa có điểm. Ưu tiên [khôi phục bản tốt nhất khi còn lượt](HYBRID_TIEP_THEO.md). Cả hai thử nghiệm được xây dựng trên bản tốt nhất tương ứng. Không ghép các thay đổi từ hai lượt giảm điểm.

| Nhiệm vụ | Bản nên giữ | Thử nghiệm cục bộ | Phạm vi |
|---|---|---|---|
| Task 2 | [Hybrid 0,3727](../results/NOP_BAI/01_TOT_NHAT/Task2_Hybrid_0.3727/predictions.json) | [Task2_contrast](../results/runs/experiments/contrast23/Task2_contrast/predictions.json) | Thêm đúng một nhãn thuật toán ở mỗi bài trong 2 bài, giữ 326 bài |
| Task 3 | [Hybrid 2 0,5305](../results/NOP_BAI/01_TOT_NHAT/Task3_Hybrid2_0.5305/predictions.json) | [Task3_contrast](../results/runs/experiments/contrast23/Task3_contrast/predictions.json) | Chỉ sửa 3 gợi ý mức 3, giữ cả 328 bộ nhãn |

Các ca kiểm thử chứng minh hành vi đầu ra. Chưa có bài lọc trùng trong 32 mẫu có nhãn thật để xác nhận giảng viên chọn nhãn nào. Nếu Task 3 lấy trung bình đều trên 328 bài, mỗi bài từ 0 đến 1 và chấm ổn định, mức tăng tối đa khi chỉ sửa 3 bài là 3/328 ≈ 0,00915. Công thức thật chưa được công bố chi tiết. Chưa kỳ vọng vượt hạng 3 bằng hai thay đổi nhỏ này.

## Task 2

Bảng sau dùng 32 mẫu với đặc trưng GCC 11. Qwen2.5-Coder 0,5B đã tinh chỉnh LoRA từ lần chạy V9, ngưỡng xác suất 0,5. Nhóm nạp lại xác suất đã kiểm tra mã băm trọng số. Không huấn luyện lại LoRA trong đợt này. Task 2 chỉ đọc tín hiệu từ đề, mã nguồn, kiểm thử và dự đoán của Task 2.

| Cách chọn nhãn | Macro-F1 | Micro-F1 | Thừa | Thiếu |
|---|---:|---:|---:|---:|
| Luật V13 trên mẫu | 0,77674 | 0,85057 | 9 | 4 |
| LoRA riêng | 0,32516 | 0,44660 | 39 | 18 |
| Hợp cả hai tập nhãn | 0,56255 | 0,62185 | 41 | 4 |
| Chỉ thêm nhãn 7–10 từ LoRA | 0,72104 | 0,78723 | 16 | 4 |

Nhóm loại cách gộp trên. Hai ca phát hiện sau đây cũng không được LoRA xác nhận. Nhãn ca biên không có ví dụ dương trong 32 mẫu lẫn 439 bài mô phỏng ban đầu. Sáu nhãn thuật toán mô phỏng đều ở bài Armstrong.

Nhóm tự tạo 36 chương trình C++11, mỗi dạng Armstrong, ghép tên và lọc trùng có 1 bản đúng, 4 lỗi biên, 4 lỗi chọn thuật toán và 3 lỗi khác. Cùng với 189 bài thật đủ điều kiện, nhóm chạy 40 ca mỗi chương trình ở GCC 11 với `-O0` và `-O2` trong Bubblewrap. Có 206/225 bài hoàn tất cả hai lượt với cùng chuỗi phân loại đầu ra. Các lượt lỗi, dừng sớm hay bất đồng đều bị loại.

Cây quyết định dùng độ sâu tối đa 3, tối thiểu 2 mẫu mỗi lá và seed 42. Đặc trưng gồm số ca sai, số ca có kiểu sai cấu trúc, số lần đổi kết quả giữa các ca liên tiếp và số kiểu kết quả. Mỗi lần giữ riêng toàn bộ một dạng đề, huấn luyện trên 24 đối chứng thuộc hai dạng khác. Dự đoán đúng 28/36, gồm Armstrong 8/12, ghép tên 10/12, lọc trùng 10/12. Các biến thể cùng dạng dùng chung mã nền. Đây là kiểm tra hành vi trên lỗi cài sẵn, không đo Macro-F1 thật. Cả 4 lỗi thuật toán Armstrong bị nhầm thành lỗi biên nên không dùng cây để gán trực tiếp.

### Đối chiếu thêm 96 ca

Trên 95 chương trình lọc trùng (12 đối chứng, 77 mô phỏng cũ, 6 bài public được chọn từ vòng đầu), nhóm chạy 48 cặp dãy số với phép đổi giá trị một-một, giữ nguyên vị trí lặp. Dãy dài từ 3 đến 67. Chỉ chấp nhận khi cả hai mức tối ưu cho đúng cùng một cách xử lý sai trên 96/96 ca, đồng thời phù hợp với 40 ca trước.

| Kết quả quan sát ở từng bài | Số bài public | Số ca khớp cách sai | Số ca đúng yêu cầu |
|---|---:|---:|---:|
| Chỉ loại phần tử trùng liền kề | 2 | 96/96 | 8/96 |
| Sắp xếp tăng dần sau khi lọc | 1 | 96/96 | 31/96 |

Trong bộ sinh cũ, hai biến thể cùng gốc `uniqB` cũng sắp xếp và có nhãn logic, thiếu nhãn thuật toán. Đây là mâu thuẫn giữa hai cách gán nhãn **do nhóm thiết kế**, không phải bằng chứng lỗi dữ liệu giảng viên. Nhóm giữ nguyên nhãn bài sắp xếp để tránh áp đặt quy ước mới. Cần thu thập nhãn độc lập cho hai kiểu sai, đặc biệt các bài đồng thời mắc lỗi mảng hoặc vòng lặp.

## Task 3

Nhóm dùng Qwen2.5-Coder 1,5B và Mistral 7B qua Ollama trên CPU, nhiệt độ 0, seed 42, 4 luồng, ngữ cảnh 1.536 token. Mã băm đầy đủ của hai mô hình có trong [mã thí nghiệm](../src/experiments/task3_style23.py). Mỗi mô hình so sánh cách viết cũ và gọn hơn, một lượt không kèm ví dụ và một lượt truy xuất theo mức và kiểu chẩn đoán. Khi đánh giá mẫu, loại chính bài đó khỏi kho truy xuất. Mỗi cặp được hỏi theo hai thứ tự. Các lời nhắc trùng nhau dùng lại kết quả, tổng cộng 16 lời nhắc riêng mỗi mô hình. Không dùng API trả phí.

Ở 2 bài mẫu lỗi chuyển chuỗi thành số, F1 trùng từ trung bình tăng từ 0,352 lên 0,500. Cả hai mô hình đều đổi lựa chọn khi đảo thứ tự ở cả 2 bài, có và không có truy xuất. Trong 69 bài public thuộc phạm vi thử, 65 bài dùng chung dạng lời khen. Mistral chọn ổn định câu mới ở 4 bài chuyển chuỗi khi không có ví dụ nhưng mất ổn định khi có ví dụ. Không áp dụng nhánh này. Trùng từ chưa đo được tính sư phạm.

Thay đổi duy nhất trong Task3_contrast đến từ kết quả thực thi. Ví dụ với dãy 3, 1, 3, 2, bài vẫn giữ cả hai số 3. Phản hồi mức 3 đề nghị theo dõi lần gặp số 3 thứ hai. Câu nhắc giới hạn mảng có sẵn được giữ nếu có. Không tiết lộ thuật toán hoàn chỉnh. Đã rà soát tự động định dạng và mức cho 328 bài. Cần chấm mù riêng các cặp mới trước khi mở rộng.

## Tái lập

Chạy từ gốc dự án khi đã có dữ liệu và bộ nhớ đệm trên máy này.

```bash
python -m src.experiments.replay_contrast23
```

Để dựng lại các ca C++ trên Linux hoặc WSL, chạy lần lượt `python -m src.probes.contrast23` và `python -m src.probes.uniq_contrast23`. Dùng môi trường GCC 11 và Bubblewrap như [hướng dẫn](REPRODUCE.md). Cần có kết quả GCC 11 và 15 trong thư mục hybrid23plus, bản xác suất V9 và các tệp nền đã lưu. Chạy `python -m src.experiments.replay_contrast23 --refresh-models` trên máy có Ollama, đúng hai phiên bản đã ghi để tạo lại phiếu chọn lời. Dùng `--probe` nếu chạy toàn bộ trên cùng máy Linux. Không cần mạng ngoài hay gửi bài. Thư mục kết quả chạy cục bộ nằm ngoài Git.

Tiền tố SHA-256 của Task 2 là `f9384a26fad3`, Task 3 là `d81f27a3fdb1`. Mỗi thư mục có tệp report.json. Bản Task 2 trung gian trước khi loại trường hợp sắp xếp đã được ghi KHONG_NOP.
