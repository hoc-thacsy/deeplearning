# Task 2 sau mốc 0,3484 và kế hoạch fine-tune

> Tài liệu lịch sử. [Chọn tệp nộp theo điểm mới nhất](../../results/NOP_BAI/README.md).

Ngày 17/12/2026. Mục tiêu trước mắt là giữ bản nộp tốt nhất đã biết, tìm nguyên nhân lỗi trên dữ liệu có nhãn và hoàn thành thí nghiệm LLM theo [mục 4 của đề](../../data/debai.md). Mốc điểm do người dùng cung cấp. Báo cáo này phân biệt kết quả chạy với kế hoạch tiếp theo.

## 1. Quyết định hiện tại

- Giữ [Task 2 v3](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V3_0.3484.json) ở 0,3484. Hai bản trước đạt 0,3125 và 0,3292. Mức tăng cuối là 0,0192 điểm, tương đương 5,83% so với v2. Macro-F1 không phải tỉ lệ bài đúng. Không có nhãn public hay điểm từng nhãn để quy mức tăng cho một thay đổi riêng lẻ.
- Giữ Task 1 ở 0,8892. Task 3 có mốc 0,4756. Điểm của [Task 3 v2](../../results/runs/KHO_KHONG_NOP/CHUA_CO_DIEM/Task3_V2.json) chưa được xác nhận. Đánh giá Task 3 riêng.
- Các bản đã nộp dùng Qwen qua prompting, kiểm thử và quy tắc. Bandit UCB trước đó học chọn chiến lược. Trọng số LLM được giữ nguyên trong giai đoạn này. Vì ưu tiên tạo file nộp nhanh, thí nghiệm fine-tune bắt buộc đã bị trì hoãn. Mục 4 không yêu cầu fine-tune riêng từng task. Đã chọn Task 2 để thử LoRA cục bộ vì có nhãn đánh giá rõ ràng.
- Thí nghiệm LoRA dùng 32 bài minh họa. Giữ adapter ngoài bản nộp. Chưa có lý do để thay v3 hoặc chi thêm lượt nộp chỉ vì đã huấn luyện.

## 2. Vì sao điểm mẫu cao mà điểm public thấp

### 2.1. Dữ liệu và phép đo

[README bộ mẫu](../../data/public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/README.md) giới thiệu 32 bài để minh họa định dạng. Thư mục hiện tại không chứa tập train chính thức. Có 17 bài Armstrong và 15 bài danh sách liên kết. Trong 328 bài public, **239 bài, tức 72,9%, thuộc bốn dạng chưa có mẫu gán nhãn**. Không thấy bài có mã khác rỗng trùng hoàn toàn giữa hai tập sau khi bỏ chú thích và dòng trống.

Các trường `compile_log` và `test_report` đều trống hoặc không có dữ liệu trên cả 32 và 328 bản ghi Task 2. Bộ thử C++ do nhóm xây dựng chỉ mô phỏng một phần quy trình của giảng viên. Không dùng phản hồi hay mức phản hồi để suy luận Task 2.

Macro-F1 cục bộ lấy trung bình F1 của 10 nhãn. Mỗi nhãn có F1 bằng 2TP/(2TP+FP+FN), quy ước bằng 0 nếu mẫu số bằng 0. Cần đối chiếu quy ước nhãn vắng với script chính thức khi có. Trên mẫu, ngay cả dự đoán giống hệt nhãn thật cũng chỉ đạt 0,9 theo quy ước này vì không có lỗi edge case. Bản v3 trên mẫu có 37 lượt gán đúng, 12 lượt gán thừa và 4 lượt bỏ sót. Chỉ 19/32 bài đúng trọn bộ nhãn. Tổng 49 lượt dự đoán so với 41 lượt gán của giảng viên.

Bộ quy tắc v3 được phát triển sau khi xem bộ mẫu. Điểm 0,75221 là điểm phát triển, có rủi ro quá khớp. Khi cố định dự đoán rồi lần lượt bỏ từng bài khỏi phép tính, Macro-F1 nằm trong khoảng 0,65093–0,76939. Đây là kiểm tra độ nhạy, không phải khoảng tin cậy hoặc đánh giá huấn luyện chéo. Chỉ một bài có lỗi mảng/chuỗi, nên riêng bài đó quyết định tới 0,10 điểm Macro-F1. Không ngoại suy mức tăng trên mẫu sang public.

### 2.2. Mười nhãn có vai trò ngang nhau

| Nhãn | Số dương thật trên mẫu | TP / FP / FN của v3 trên mẫu | Dự đoán public v3 | Thêm / bỏ so với v2 trên public |
|---|---:|---:|---:|---:|
| Biên dịch | 6 | 6 / 0 / 0 | 79 | 0 / 2 |
| Nhập/xuất | 2 | 2 / 2 / 0 | 24 | 10 / 0 |
| Logic | 12 | 11 / 3 / 1 | 109 | 2 / 4 |
| Vòng lặp | 6 | 4 / 1 / 2 | 21 | 0 / 4 |
| Mảng/chuỗi | 1 | 1 / 0 / 0 | 33 | 4 / 0 |
| Hàm | 5 | 4 / 4 / 1 | 57 | 1 / 0 |
| Edge case | 0 | 0 / 0 / 0 | 13 | 3 / 0 |
| Thuật toán | 4 | 4 / 0 / 0 | 32 | 14 / 4 |
| Hard-code | 3 | 3 / 0 / 0 | 11 | 0 / 0 |
| Style | 2 | 2 / 2 / 0 | 6 | 0 / 0 |

Một nhãn tăng 0,2 F1 chỉ đóng góp 0,02 Macro-F1 khi chia đều 10 nhãn. V3 thay tập nhãn ở 46/328 bài, tổng 34 lượt thêm và 14 lượt bỏ. Hai nhãn hard-code và style giữ nguyên toàn bộ nên không thể tạo mức tăng giữa hai phiên bản. Tần suất dự đoán thấp chưa chứng minh bỏ sót. Không tăng nhãn bằng hạn ngạch.

### 2.3. Những điểm cần kiểm chứng theo dạng đề

| Dạng | Bài public | Mẫu có nhãn | Lỗi ở bước biên dịch cục bộ | P1 bị chặn | Dự đoán rỗng | Bài thay đổi v2 → v3 |
|---|---:|---:|---:|---:|---:|---:|
| Armstrong | 58 | 17 | 4 | — | 35 | 5 |
| Danh sách tướng | 31 | 15 | 16 | 13 | 0 | 3 |
| Ghép tên | 73 | 0 | 5 | — | 31 | 18 |
| Loại trùng | 73 | 0 | 9 | — | 19 | 15 |
| Cây tìm kiếm | 43 | 0 | 23 | 10 | 0 | 1 |
| Danh sách trận đánh | 50 | 0 | 24 | 16 | 0 | 4 |

- **Đề nhiều câu.** Có 63/124 bài không qua kiểm tra biên dịch và 39 bài khác vướng P1. V3 chỉ đổi 8/124 bài dạng này. Trong [evidence.py](../../src/grading/evidence.py), một số nhánh trả kết quả sớm. Trong [task2_v2.py](../../src/grading/task2_v2.py), khi P1 bị chặn, nhãn nhập/xuất bị loại. Kết quả là 0/39 bài P1 bị chặn có nhãn này. Điều kiện tiên quyết của Task 1 có thể đang che mất lỗi độc lập ở Task 2. Cần phân biệt lỗi đọc tệp, tách trường, cấu trúc và xuất kết quả. Không mặc định mọi lỗi CSV đều là nhập/xuất.
- **Bài không biên dịch.** Trong 81 bài không qua bước biên dịch có 57 bài chỉ nhận nhãn biên dịch. Cần kiểm tra lỗi khai báo, chữ ký, kiểu trả về và lỗi ngoài phần không biên dịch. Trên mẫu có 1/32 trường hợp nhãn biên dịch khác kết quả kiểm tra tự động. Không áp kết quả GCC như nhãn thật cho mọi đề.
- **Bài có nhãn rỗng.** 85/328 bài được dự đoán rỗng, đều là bài một câu. Trong số này 10 bài có tín hiệu tràn số và 1 bài có tín hiệu vượt biên khi chạy bổ sung. Trên mẫu cũng có 2 bài tràn số được dự đoán rỗng. Cần kiểm tra tính hợp lệ của ca thử và ảnh hưởng tới đầu ra trước khi đổi quy tắc.
- **Ngưỡng thủ công.** [refined.py](../../src/grading/refined.py) dùng tỉ lệ đạt 80% để gợi ý lỗi biên và số lần ghép tên chưa tối ưu để dự đoán thuật toán. Ca hiếm có thể xuất phát từ logic phổ biến, còn ca biên có thể xuất hiện nhiều lần trong bộ thử. Cần gắn loại ca trước khi kiểm thử và đối chiếu bằng cặp ca chỉ khác một điều kiện.

### 2.4. Thử bỏ từng thành phần

| Cấu hình | Macro-F1 mẫu | Micro-F1 mẫu | Số bài public đổi nhãn so với v3 |
|---|---:|---:|---:|
| V3 đầy đủ | 0,75221 | 0,82222 | 0 |
| Bỏ kết quả Qwen lượt đầu, giữ lượt rà soát | 0,75221 | 0,82222 | 0 |
| Bỏ cả hai tín hiệu Qwen khi quyết định nhãn | 0,72795 | 0,79545 | 15 |
| Bỏ cảnh báo GCC, vẫn giữ kết quả biên dịch | 0,63479 | 0,79070 | 4 |
| Quay về v2, bỏ toàn bộ bước tinh chỉnh v3 | 0,70786 | 0,74747 | 46 |

Lượt Qwen đầu tiên chọn một lỗi chính, trong đó 212/328 lần chọn logic. [Task 2 v3](../../src/grading/refined.py) hầu như dựa vào kiểm thử và luật. Lượt rà soát được chạy trên 152 bài, nhưng khi bỏ cả hai tín hiệu LLM chỉ 15 bài đổi nhãn. Đó là mức tác động lên quyết định cuối, không đo độ chính xác public. Cảnh báo GCC làm thay đổi 6/32 bài mẫu nhưng chỉ 4/328 bài public. Hiệu quả mẫu có thể bị chi phối bởi một số ví dụ hiếm.

Các phép thử trên giữ nguyên cache và chỉ thay tín hiệu ở bước quyết định. Không cộng cơ học chênh lệch giữa các hàng vì các luật tương tác với nhau. Xem [báo cáo kiểm tra](../../results/runs/task2_audit/report.json), [thống kê từng nhãn](../../results/runs/refined/report.json) và [mã tái lập](../experiments/audit_task2.py).


## 3. Thí nghiệm fine-tune đã chạy

### 3.1. Phạm vi và cách kiểm chứng

[Script fine-tune](../../src/models/finetune_task2.py) tải trọng số từ thư mục cục bộ sau khi kiểm SHA-256. Dùng `Qwen/Qwen2.5-Coder-0.5B` bản `8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301`. Máy có hai CPU Xeon E5-2680 v4, RAM khoảng 64 GiB và RTX 2060 6 GiB. Chạy trên CPU, 10 luồng, FP32 vì PyTorch cài sẵn là 2.10.0+cpu. Dùng Python 3.10, Transformers 4.52.4, safetensors 0.5.2. Chỉ tải các tệp mô hình công khai. Không gửi mã hay nhãn lên dịch vụ bên ngoài. Chi phí API thương mại bằng 0.

- Đầu vào gồm tóm tắt đề, mã bỏ chú thích, trạng thái biên dịch và kết quả kiểm thử tự động. Mục tiêu là vector 10 nhãn từ Task 2 mẫu. Không dùng ID làm đặc trưng, không dùng điểm Task 1, phản hồi hay mức Task 3. Không dùng dữ liệu public để huấn luyện.
- Giữ cố định mô hình nền, cập nhật LoRA ở `layers.23.mlp.down_proj` và lớp phân loại 10 đầu ra. Rank 8, alpha 16, 46.080 tham số LoRA, 8.970 tham số phân loại. Lấy trung bình 12 token cuối sau RMSNorm. Dùng BCE có trọng số dương tính từ phần huấn luyện, giới hạn tối đa 8. AdamW, tốc độ học 0,002, 40 bước toàn tập, seed 42, ngưỡng sigmoid 0,5. Bản đối chứng chỉ học lớp phân loại.
- Lưu đầu vào của phép chiếu cuối và trạng thái trước bước chuẩn hóa cuối. Với phần nền cố định, cộng cập nhật hạng thấp vào trạng thái này cho phép huấn luyện trực tiếp adapter. Đã lưu và nạp lại adapter, chạy xuyên mô hình với cập nhật ngay tại phép chiếu và so với cách dùng cache trên một bài. Sai khác logit lớn nhất khoảng 0,00000095. Bản 384 chạy lại cho cùng mã băm adapter.
- Đánh giá chéo theo 4 phần, giữ cân bằng dạng đề, gom mã trùng sau chuẩn hóa. Thử thêm hai lượt, mỗi lượt giữ lại toàn bộ một đề. Mỗi bài được dự đoán đúng một lần trong mỗi phép đánh giá. Chuẩn hóa đặc trưng và tính trọng số bằng phần train của từng lượt. Adapter lưu cuối cùng được huấn luyện lại trên 32 bài, tách khỏi việc tính các chỉ số bên dưới.

### 3.2. Kết quả

| Phương án | Bài bị cắt mã | Macro-F1 4 phần | Micro-F1 4 phần | Macro-F1 giữ nguyên một đề ngoài train | Micro-F1 giữ nguyên một đề ngoài train |
|---|---:|---:|---:|---:|---:|
| Chỉ lớp phân loại, 384 token | 14 | 0,22671 | 0,38710 | 0,20872 | 0,34286 |
| LoRA và lớp phân loại, 384 | 14 | 0,18945 | 0,35616 | 0,12857 | 0,25581 |
| Chỉ lớp phân loại, 1.536 | 0 | 0,19196 | 0,30108 | 0,20158 | 0,35616 |
| LoRA và lớp phân loại, 1.536 | 0 | 0,15897 | 0,27500 | 0,18381 | 0,36364 |

Tăng độ dài đã giải quyết việc cắt mã, nhưng không cải thiện nhất quán Macro-F1. Loss khi huấn luyện lại bản 384 trên cả 32 bài giảm từ 1,1262 xuống 0,0278. Trong phép giữ lại một đề, mô hình này dự đoán lỗi vòng lặp cho 29/32 bài dù chỉ có 6 bài mang nhãn đó. Đây là dấu hiệu khái quát hóa kém. Không thể tách riêng tác động của ít dữ liệu, cân bằng nhãn, chỉ chỉnh lớp cuối và ngưỡng cố định qua hai thí nghiệm này. Điểm chéo của mô hình học và điểm phát triển của v3 có giao thức khác nhau. Muốn so trực tiếp cần một tập chưa dùng để xây quy tắc hay chọn tham số.

Kết quả nằm trong [báo cáo 384](../../results/runs/finetune/report.json) và [báo cáo 1.536](../../results/runs/finetune/length_1536/report.json). Adapter mỗi cấu hình nằm cạnh báo cáo với tên `adapter.safetensors`. Đây là định dạng riêng của lớp Task2Adapter trong script. Không nạp trực tiếp vào Ollama. Thí nghiệm mới chứng minh quy trình tinh chỉnh và chạy cục bộ, chưa xác nhận hiệu quả trên tập chính thức.

## 4. Kế hoạch ưu tiên trong 24–48 giờ làm việc

Đây là ngân sách thời gian đề xuất từ lúc triển khai tiếp. Các mốc phụ thuộc dữ liệu chính thức và tốc độ máy. Không chờ đủ dữ liệu mới bắt đầu kiểm thử.

| Thời gian dự kiến | Công việc và người phụ trách đề xuất | Đầu ra và điều kiện quyết định |
|---|---|---|
| Đã thực hiện | Kiểm tra dữ liệu, thử bỏ từng thành phần, fine-tune hai độ dài | Có hai báo cáo LoRA, so sánh đối chứng, không thay file nộp |
| 0–2 giờ | Nhóm dữ liệu xác minh tập train, công cụ chấm, định nghĩa từng nhãn | Ghi phiên bản, số bài, số dương từng nhãn, mã trùng, gia đình đề. Nếu chưa có train, chuyển sang ca tổng hợp và đối chứng |
| 2–6 giờ | Nhóm kiểm thử tách điều kiện tính điểm P1 khỏi phát hiện lỗi độc lập, kiểm tra chữ ký và CSV | Có kiểm thử đúng/sai theo từng tín hiệu, giữ nguyên Task 1. Nếu lỗi xuất phát từ bộ gọi hàm, sửa bộ gọi trước |
| 2–8 giờ | Nhóm LLM xây prompting đa nhãn trên Qwen cục bộ | So sánh một lỗi chính, mười quyết định nhị phân và một lượt trả danh sách nhãn. Loại cấu hình không hợp lệ hoặc phụ thuộc ví dụ cùng bài |
| 6–12 giờ | Nhóm đánh giá xây dự đoán ngoài fold và đối chứng tuyến tính | Bảng F1, precision, recall, số dương theo nhãn, theo dạng đề. Chỉ dùng ngưỡng học từ phần train |
| 8–24 giờ | Nhóm mô hình chạy LoRA nếu có đủ train, đối chiếu nhiều seed và thời gian | So sánh lớp phân loại, LoRA, luật v3 và phối hợp. Nếu LoRA thua, vẫn báo cáo và giữ phương án tốt hơn |
| 24–36 giờ | Kiểm định trên tập giữ riêng, thử bỏ từng thành phần, kiểm tra lỗi mức Task 3 | Chọn cấu hình trước khi nhìn leaderboard. Tránh thay đồng thời cách gán nhãn và cách viết phản hồi trong cùng phép đo |
| 36–48 giờ | Kiểm tra tái lập, nộp có kiểm soát, cập nhật báo cáo | Lưu mã commit, hash, seed, từng lần nộp, điểm, bản quay lại và quyết định tiếp tục hoặc bỏ |

### 4.1. Dữ liệu cần bổ sung theo ưu tiên

1. Quan trọng nhất là **train chính thức có nhãn Task 2** cùng `exams.json`, `label_space.json`, `task2_error_taxonomy.json`, `submissions/` và `data_files/` nếu có. Nếu giảng viên chưa phát, ghi trạng thái đó vào báo cáo. Không cần nhãn ẩn public/private.
2. Script tính điểm Task 2 và kiểm tra JSON bản chính thức, quy định xử lý nhãn không xuất hiện, bảng hướng dẫn gán 10 nhãn nếu có. Nếu leaderboard cung cấp thêm micro-F1 hoặc thống kê theo nhãn, lưu kèm từng lần nộp. Không suy ngược nhãn từng bài từ điểm tổng.
3. Dữ liệu train Task 1 và Task 3 phục vụ các thí nghiệm riêng. Nếu có compile log và test report mới, thống kê theo đề và tỉ lệ thiếu. Luôn có nhánh xử lý không có log.
4. Trước khi train, tách nhóm trùng theo hash mã chuẩn hóa, đo độ tương đồng gần trùng, kiểm tra giao với public bằng mã không rỗng. Tách tập kiểm tra độc lập trước khi hiệu chỉnh. Dùng các fold theo nhóm mã và một kiểm tra giữ nguyên dạng đề ngoài train. Không dùng trường phản hồi để tạo nhãn bổ sung cho Task 2.

### 4.2. Hướng xử lý nếu chưa có train

Tạo chương trình C++ nhỏ do nhóm tự viết, gồm bài đúng và bản biến đổi với lỗi đã biết. Mỗi dạng ít nhất một bản đúng, một bản sai rõ ràng và một trường hợp dễ nhầm. Sau đó tăng dần số biến thể, tách theo chương trình gốc giữa train và kiểm tra. Dữ liệu tổng hợp giúp kiểm tra cơ chế phát hiện lỗi. Phải báo cáo riêng, không đánh đồng với cách gán nhãn của giảng viên.

| Nhóm lỗi cần phân biệt | Thử nghiệm đối chứng | Khi nào đổi hướng |
|---|---|---|
| Biên dịch và hàm | Chữ ký sai, thiếu trả về, lỗi cú pháp độc lập, khai báo đúng nhưng chưa triển khai, đề nhiều câu không cần hàm chính | Nếu bộ gọi tự gây lỗi, đánh dấu chưa kiểm chứng. Không tự gán thêm lỗi hàm |
| Nhập/xuất và logic | Đúng giá trị nhưng sai định dạng, thiếu dòng đếm, sai số lượng, in thừa, không đọc đúng tệp | Nếu chỉ sai cách trình bày, không suy thêm lỗi logic. Kiểm tra riêng chính sách khoảng trắng |
| Vòng lặp và thuật toán | Sai bước cập nhật, lệch một lần lặp, duyệt sai thứ tự, ca lớn chậm nhưng vẫn kết thúc | Nếu chỉ có timeout, đo lại với cỡ dữ liệu tăng dần và giới hạn tài nguyên ổn định |
| Mảng/chuỗi và edge case | Mảng một phần tử, nhiều bản sao cách xa, âm/dương, giới hạn kích thước, hai tiền tố bằng nhau | Tách lỗi giới hạn vùng nhớ khỏi việc chỉ sai ca biên. So cặp ca thường và biên tương ứng |
| Hard-code và style | Đổi tên tệp, số bản ghi, hằng số hợp lệ của đề, biến thừa, nhánh giống nhau | Nếu gây nhiều dương giả, dùng cảnh báo như đặc trưng phụ. Không coi mọi hằng số hoặc biến thừa là lỗi |
| CSV, danh sách, cây | Tệp rút gọn, thứ tự tên, năm và thời kỳ, danh sách con, xóa đầu/cuối, cây có nút hai con | Đánh giá độc lập từng hàm bằng dữ liệu giả lập khi gọi được. P1 sai vẫn chặn điểm P2–P4 trong Task 1 |

Mã sinh viên chỉ chạy trong môi trường cách ly. Không sửa từng bài, không gán nhãn tay cho test, không dùng dự đoán v3 làm nhãn thật để tự đánh giá. Giữ nguyên 32 mẫu làm bộ phát triển lịch sử. Khi thiếu train, chỉ kết luận về cơ chế kiểm thử và độ ổn định, tránh tuyên bố tăng điểm chính thức.


### 4.3. Thí nghiệm sau khi có dữ liệu train

**Bước 1. Cố định giao thức.** Dành riêng một phần có đủ đại diện theo đề để xác nhận một lần sau cùng. Nếu quá ít mẫu, ưu tiên dự đoán ngoài fold và công bố số dương của từng fold. Chia nhóm theo mã nguồn trước, cân bằng các nhãn trong khả năng cho phép. Các lần thử đều dùng cùng danh sách ID và cùng bộ thử. Với logic sai, vòng lặp và thuật toán, ghi rõ có thể đồng thời tồn tại nhiều nhãn.

**Bước 2. Xây đối chứng rẻ.** Dùng các đặc trưng biên dịch, tỉ lệ từng hiện tượng khi chạy, dấu hiệu hàm thiếu và kiểm tra biên. So sánh bộ luật v3, hồi quy logistic riêng cho mỗi nhãn và prompting Qwen đa nhãn. Tách riêng nhóm đặc trưng mã tĩnh, log, ca chạy và dự đoán LLM. Không đưa tên file, ID, lớp, mức phản hồi hay nhãn thật của task khác vào đầu vào.

**Bước 3. Thử prompting.** Chạy zero-shot, sau đó few-shot chỉ lấy ví dụ từ fold train. Dùng cùng định nghĩa nhãn, yêu cầu trả JSON gồm 10 quyết định và cho phép toàn bộ bằng 0. Đo tỉ lệ JSON hợp lệ, độ ổn định giữa các lần chạy và độ chính xác theo nhãn. Bộ kiểm tra cuối chuyển thành đúng tên nhãn theo label space. Không dùng độ tự tin tự khai làm xác suất đã hiệu chuẩn.

**Bước 4. Fine-tune tiếp.** Mở rộng bộ đọc dữ liệu cho cấu trúc train thật và đề mới, tạo mô tả tự động từ đề, cách ly đề giữ ngoài train. Bắt đầu từ Qwen2.5-Coder 0.5B, đối chiếu LoRA một lớp, LoRA các phép chiếu attention ở vài lớp cuối và chỉ lớp phân loại. Dùng môi trường GPU riêng nếu cài được PyTorch CUDA và kiểm tra bộ nhớ thành công. Chạy thử một batch và một bước lùi trước khi chạy dài. Đề xuất ban đầu cho nhiều lớp là rank 8, alpha 16, dropout 0,05, batch 1, tích lũy 8, tốc độ học adapter 0,0001, đầu phân loại 0,001, 1–3 epoch. Giữ checkpoint theo Macro-F1 validation. Nếu hết bộ nhớ, giảm lượng token, dùng đoạn theo từng hàm hoặc quay lại cách lưu đặc trưng lớp cuối trên CPU. Chỉ thử 1.5B sau khi có đối chứng 0.5B.

**Bước 5. Kiểm soát quá khớp.** So sánh BCE thường và BCE có trọng số giới hạn. Chạy seed 42, 43, 44 cho ứng viên cuối, ghi trung bình và độ lệch. Chọn ngưỡng chung bằng dự đoán ngoài fold trong tập train. Ngưỡng riêng từng nhãn chỉ thử khi có đủ cả dương và âm ở các fold. Khi nhãn vắng, giữ ngưỡng chung và ghi rõ không ước lượng được hiệu quả. Không dùng chính tập kiểm tra cuối để tối ưu ngưỡng hoặc chọn seed.

**Bước 6. Hợp nhất và thử bỏ thành phần.** Ưu tiên xác suất ngoài fold, dự đoán của luật và mức chắc chắn của kiểm thử làm đầu vào cho mô hình kết hợp đơn giản. Bắt đầu bằng trọng số chung. Chỉ dùng trọng số riêng từng nhãn nếu có cải thiện ổn định. Thử lần lượt bỏ bộ thử, cảnh báo, LLM, LoRA, hiệu chỉnh ngưỡng và dữ liệu tổng hợp. So sánh UCB với quy tắc cố định trên cùng dữ liệu. Chưa ưu tiên tăng số vòng RL vì các hành động hiện có bị giới hạn bởi cùng hệ thống chẩn đoán.

### 4.4. Tiêu chí ra quyết định và nộp bài

- Báo cáo Macro-F1 chính, Micro-F1 phụ, precision/recall/F1 và số dương từng nhãn, tỉ lệ khớp trọn bộ nhãn, số bài rỗng, thời gian và bộ nhớ. Ghi riêng kết quả theo đề, bài biên dịch được và bài P1 thất bại. Lấy mẫu lại theo nhóm mã để đo độ nhạy của chênh lệch khi có đủ dữ liệu.
- Mốc đề xuất để chọn thử bản mới khi đã có tập xác nhận độc lập là tăng tối thiểu 0,01 Macro-F1 so với v3 trên cùng tập, Micro-F1 không giảm quá 0,01, chiều tăng lặp lại ở ít nhất 2/3 seed. Đây là tiêu chí làm việc của nhóm, không thuộc quy định môn học. Nếu chỉ tăng vì một ví dụ hiếm, giữ v3 và kiểm tra thêm. Nếu chưa có tập độc lập, mỗi lần nộp thử chỉ kiểm tra một giả thuyết có bằng chứng kỹ thuật.
- Trước khi nộp, chạy kiểm thử, xác nhận đúng task, đúng tập ID, không trùng, không nhãn lạ, chỉ có trường yêu cầu. Lưu riêng file tốt nhất và bản ứng viên. Không ghi đè v3. Đối chiếu script ban tổ chức khi có. Đề ghi 2 lượt/ngày/nhóm, bài mới nhất được tính, sai định dạng vẫn mất lượt. Kiểm tra số lượt thực tế và giữ khả năng quay lại v3. Nếu thử bản mới thấp hơn 0,3484, ghi lại cấu hình, cân nhắc nộp lại v3 và dừng thay đổi cùng giả thuyết.
- Với Task 3, dùng hai đối chứng tách biệt khi đủ dữ liệu. Giữ nhãn và thay cách diễn đạt, sau đó giữ cách diễn đạt và thay nguồn nhãn. Kiểm tra riêng mức phản hồi và độ đúng chẩn đoán. Không dùng điểm trùng từ làm kết luận chất lượng. Khi triển khai private, lấy ID và mức theo gói mới, không cố định số 328 hay tự bổ sung ID từ file 700 yêu cầu.

## 5. Cách chạy lại trên máy

Thư mục dữ liệu và các kết quả trung gian được giữ ngoài Git. Dùng [hướng dẫn tạo các mốc cũ](CAI_TIEN_TASK_2_3.md) trong thư mục sạch nếu chưa có cache. Kiểm toán cần đủ các bản v1–v3. Fine-tune chỉ cần dữ liệu mẫu và cache kiểm thử C++ của mẫu trong `results/runs/rl/tests/`. Không dùng lại cache cũ nếu mã hoặc đề đã thay đổi.

```powershell
py -3.12 -m unittest -q
py -3.12 -m archive.experiments.audit_task2
.\src\scripts\run_task2_pilot.ps1 -Length 384
.\src\scripts\run_task2_pilot.ps1 -Length 1536
```

Lần đầu script tải khoảng 1 GB mô hình từ revision đã khóa. Khi đã đủ tệp thì dùng mô hình cục bộ. Thêm `-Refresh` để tính lại đặc trưng cố định. Hai cấu hình lưu riêng. Lệnh huấn luyện tạo lại báo cáo và adapter trong thư mục thí nghiệm tương ứng, không đụng đến JSON đã nộp. Trên máy mới cần Python 3.10 và các phiên bản thư viện tại mục 3.1. Script sử dụng PyTorch trực tiếp để cài LoRA.

## 6. Hồ sơ cần hoàn thiện để báo cáo môn học

1. **Mã và tái lập.** Ghi phiên bản dữ liệu, hash, seed, phần cứng, chi phí, tham số, điều kiện dừng và lệnh chạy. Trước khi nhận test riêng, thay ánh xạ ID đề cố định bằng bộ đọc đề mới có kiểm tra giao diện và báo rõ trường hợp chưa hỗ trợ.
2. **Báo cáo 10–15 trang.** Mô tả dữ liệu, mất cân bằng, độ nhạy Macro-F1, prompting, LoRA, so sánh công bằng, ablation, lỗi theo đề, chi phí và giới hạn. Phân biệt kết quả mẫu, đánh giá ngoài fold và leaderboard. Ghi công cụ AI đã dùng và công việc thực hiện. Không khẳng định lỗi metric của ban tổ chức nếu mới xác minh quy ước cục bộ.
3. **Model card.** Ghi nguồn trọng số, dữ liệu huấn luyện, phạm vi sử dụng, mã bị cắt, giới hạn khi đổi đề và rủi ro chấm sai. Ghi rõ adapter có tham gia phiên bản cuối hay chỉ là đối chứng.
4. **Trình bày và bàn giao.** Chuẩn bị slide 15 phút, hỏi đáp 10 phút, bảng đóng góp có xác nhận, kết quả private theo đúng định dạng. Chỉ lưu mã và tài liệu tổng hợp trong repo riêng tư. Giữ bài làm, đặc trưng, checkpoint, dự đoán và log trên máy được phép.
