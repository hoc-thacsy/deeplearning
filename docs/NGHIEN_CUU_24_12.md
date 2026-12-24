# Kiểm chứng đề xuất của Gemini trên ba task · 24/12/2026

**Khuyến nghị giữ lượt nộp.** Loại một họ chương trình mô phỏng giúp LoRA trên 32 bài có nhãn. Phép thử bằng hồi quy logistic không cho thấy lợi ích tương tự. Việc thay hàng trăm dự đoán trên public vì kết quả này có rủi ro cao.

| Task | Mốc public trong [nhật ký](../results/BANG_XEP_HANG_3_TASK.md) | Đối chiếu mới | Quyết định |
|---|---|---|---|
| 1 · QWK | Claude V6 đạt 0,9266. [V4](../results/NOP_BAI/01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json) tốt nhất với 0,9283 | Siết P1 làm QWK mẫu giảm còn 0,7424 | Loại cách chấm này |
| 2 · Macro-F1 | [Order24](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json) đạt 0,3820 | So sánh 6 cấu hình LoRA, kiểm tra ảnh hưởng của kích thước tập học và thử kết hợp mô hình | Giữ Order24 |
| 3 · Phản hồi | [Contrast](../results/NOP_BAI/01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json) đạt 0,5305 | [Evidence24](../results/NOP_BAI/02_THU_NGHIEM/Task3_Evidence24/predictions.json) chỉ đổi 8 câu trả lời mức 2 | Giữ Contrast làm mốc. Bản thử chưa có điểm |

Các mốc Task 1 và 3 lấy từ ngày 23/12. Task 2 hạng 4/15 theo ảnh 22:24 ngày 24/12. Tên Order24 suy ra từ trao đổi và tệp đang mở, ảnh không xác nhận mã băm. Muốn vượt hạng ba 0,4155 ở bốn chữ số cần tăng 0,0336 nếu bảng đứng yên. Chưa có điểm mới sau đợt thử này.

## 1. Hướng nghiên cứu và phản biện

[Gemini Deep Research và phản biện Pro](../results/portable/research24/research.json) nhận mô tả và thống kê tổng hợp. Không gửi bài sinh viên, ID, tệp nộp hoặc phản hồi của giảng viên. API ghi nhận 287.171 token và 23 lượt tìm kiếm cho `deep-research-preview-04-2026`, thêm 3.128 token cho `gemini-3.1-pro-preview`. Chưa có hóa đơn để xác nhận số tiền. Các lần huấn luyện và đánh giá bên dưới chạy cục bộ.

Ba điểm cần hiệu chỉnh khi đọc câu trả lời của Gemini.

- [Thống kê nhãn ban đầu](../results/portable/diagnosis24/debate_checks.json) cho thấy **6 mẫu mô phỏng dương về thuật toán cùng một mã gốc** và 4 mẫu thật. Nhãn ca biên có 0 mẫu dương trong cả hai nguồn. Bài ghép tên vắng trong 32 bài có nhãn nhưng có 73/328 bài public.
- Biến thể cùng gốc là rủi ro khi chia tập. Chưa có bằng chứng rằng phép đánh giá cũ đã bị rò rỉ. Mỗi lần thử mới loại toàn bộ dạng đề đang đo khỏi cả hai nguồn học.
- Một điều kiện so sánh gây sai đầu ra có thể được giảng viên xếp vào nhiều loại lỗi. Kết quả chạy kiểm chứng được hành vi. Cách gán nhãn ẩn vẫn chưa biết.

Các nguồn đã đối chiếu và phạm vi áp dụng

| Nguồn | Áp dụng trong thí nghiệm | Giới hạn |
|---|---|---|
| [Durand và cộng sự, CVPR 2019, mục 3.1](https://openaccess.thecvf.com/content_CVPR_2019/papers/Durand_Learning_a_Deep_ConvNet_for_Multi-Label_Classification_With_Partial_Labels_CVPR_2019_paper.pdf#page=3) | Bỏ qua nhãn chưa biết và chuẩn hóa theo số nhãn quan sát được | Nghiên cứu phân loại ảnh. Mặt nạ cho C++ do nhóm thiết kế |
| [Ridnik và cộng sự, mục 2](https://arxiv.org/pdf/2009.14119#page=3) | Thử hàm mất mát bất đối xứng để giảm đóng góp từ nhãn âm dễ đoán | Cần đo lại trực tiếp trên dữ liệu bài lập trình |
| [Allamanis, 2019, phần tóm tắt](https://www.miltos.allamanis.com/publicationfiles/allamanis2019adverse/allamanis2019adverse.pdf) | Kiểm soát mẫu trùng và họ mã gốc trong học từ mã nguồn | Biến thể có chung gốc có thể khác nhau về hành vi |
| [Clegg, 2021, tóm tắt luận án](https://etheses.whiterose.ac.uk/id/eprint/30513/) | Dùng phép biến đổi chương trình có chủ đích để kiểm tra độ nhạy bộ thử | Lỗi cài vào chỉ là đối chứng |

## 2. Task 2 · Khi nào học từ chương trình mô phỏng có ích?

[Dữ liệu và giao thức](../results/portable/research24/protocol.md) gồm 32 bài thật thuộc Armstrong và danh sách, 439 bài mô phỏng từ 15 chương trình gốc. Lần lượt giữ riêng mỗi dạng đề. Ghép dự đoán của hai lượt rồi tính Macro-F1 trên đủ 10 nhãn, quy ước mẫu số bằng 0 cho F1 bằng 0. Năm seed dùng lại cùng 32 bài đã từng được xem trong quá trình phát triển. Điểm chỉ dùng để so sánh trong cùng phép thử.

Qwen2.5-Coder-0.5B dùng LoRA hạng 8, alpha 16 tại phép chiếu đầu ra MLP cuối và đầu phân loại 10 nhãn. Độ dài tối đa 640 token. AdamW học 60 bước với tốc độ 0,002. Bài thật nhân trọng số 3. Ngưỡng 0,5, tắt nhãn chưa từng có mẫu dương trong tập học. Seed 7, 17, 27, 37, 47. [Thông số GPU](../results/portable/research24/environment.json) ghi nhận RTX 5060 Ti, 1.406,3 MiB đỉnh cấp phát PyTorch, 14,04 giây cho lượt so sánh chính khi đã có đặc trưng lưu sẵn. Chi phí chạy C++, trích xuất lần đầu và các phép thử tiếp theo được tách khỏi thời gian này.

| [Cấu hình](../results/portable/research24/partial24.json) | Macro-F1 trung bình | Micro-F1 trung bình | Số dương giả ca biên trung bình |
|---|---:|---:|---:|
| Học trên bộ gốc | 0,314930 | 0,375390 | 0 |
| Loại 40 biến thể listB | **0,328702** | 0,385882 | 0 |
| Thay 40 biến thể bằng bản đọc đủ ngày tháng | 0,307420 | 0,367522 | 0 |
| Bản sửa + 45 biến thể mới, coi nhãn thiếu là âm | 0,311658 | 0,367580 | 0 |
| Như trên, che nhãn chưa biết | 0,314376 | **0,404108** | 0 |
| Che nhãn và dùng ASL, gamma dương 1, âm 4, dịch 0,05 | 0,293226 | 0,380666 | 1,6 |

Với 45 biến thể mới, chỉ giữ nhãn dương chủ đích khi che nhãn. Ở các mô phỏng khác, khi biên dịch thất bại hoặc P1 chặn việc quan sát phần sau, bỏ qua các nhãn âm từ logic tới thuật toán. Không thể đánh giá khả năng tìm đúng ca biên trên mẫu thiếu hoàn toàn nhãn dương.

**Phản biện của Pro về kích thước tập học.** Loại listB tăng 0,013772 Macro-F1 và thắng 4/5 seed. Khi giữ listB và loại ngẫu nhiên 40 bài mô phỏng khác, trung bình đạt 0,312668. Chỉ loại 40 bài thuộc listA đạt 0,316304. Mỗi đối chứng dùng 10 lần rút mẫu, mỗi lần 5 seed. [Kết quả từng lần](../results/portable/research24/size24.json) cho thấy chưa thể giải thích mức tăng chỉ bằng số bài bị bớt. Chỉ lượt kiểm tra Armstrong chịu tác động vì lượt kiểm tra danh sách đã loại cả listA và listB. Việc sửa ngày tháng chưa đem lại lợi ích tương tự. Chưa thể kết luận lỗi đọc ngày là nguyên nhân duy nhất.

**[Kiểm tra bổ sung](../results/portable/research24/transfer24.json).** Che nhãn thuật toán duy nhất của ba biến thể ghép tên có so sánh bằng khiến chúng không còn nhãn học được. Bỏ ba dòng đó làm Macro-F1 giảm từ 0,314376 xuống 0,291284. Hồi quy logistic trên 86 đặc trưng đạt 0,38582 cho cả ba cấu hình gốc, sửa và loại listB. Trung bình xác suất của hồi quy và 5 seed LoRA cho 0,36128. Nếu chỉ đổi luật V5 khi cả 6 dự đoán đồng thuận, 22 quyết định thay đổi và Macro-F1 giảm từ 0,70340 xuống 0,51943. Luật V5 đã được phát triển trên bộ mẫu, nên điểm của luật có thể lạc quan. Đây cũng không phải điểm Order24.

**[Chạy thử hai bộ trọng số trên public](../results/portable/research24/inference.json).** Với seed 7, bản che nhãn đổi 224/328 bài so với Order24, thêm 212 và bỏ 192 nhãn. Bản bỏ listB đổi 242 bài, thêm 260 và bỏ 174 nhãn. Không có đáp án để suy ra số thay đổi đúng. Giữ lại trọng số cho phân tích, không đưa hai đầu ra này vào thư mục nộp.

### Đối chứng theo hành vi

Chín mã gốc tự viết thuộc ghép tên, loại trùng và Armstrong. Mỗi mã có một bản đúng, hai lỗi thuật toán, hai lỗi chỉ tại biên và một lỗi định dạng. Huấn luyện cây quyết định trên 36 bản, kiểm tra 18 bản ở dạng đề còn lại rồi đổi lượt. Bộ thử thực thi thu được đủ dữ liệu cho 54 đối chứng, 149/178 bài public được sàng lọc và 4/12 bài mẫu được sàng lọc. Chỉ 54 đối chứng có nhãn hành vi cài trước.

| [Phân loại 4 hành vi](../results/portable/research24/checks.json) | Số đúng | Macro-F1 |
|---|---:|---:|
| Tỷ lệ sai, độ dài đầu ra, thiếu đầu ra | 45/54 | 0,856593 |
| Bổ sung đặc trưng ca biên | 42/54 | 0,787546 |
| Đặc trưng mở rộng, tráo nhãn tập học | 33/54 | 0,532895 |

Cả hai cấu hình thật đều nhầm 6/6 lỗi thuật toán ghép tên thành lỗi biên. Tỷ lệ sai phụ thuộc bộ ca thử, còn chữ bằng nhau dễ xuất hiện trong nhóm tên ngắn. Các đặc trưng tổng hợp không ghi rõ phép so sánh nào bị sai. Điểm 4 lớp này không thể dùng làm điểm cho 10 nhãn của Task 2.

Trên hai chương trình public khác nhau, điều kiện dừng vẫn lấy ký tự bằng chữ đầu tên sau. Ví dụ tự tạo với hai tên *aa* và *a*, kết quả là *aaa* trong khi tên ghép nhỏ nhất là *aa*. Mỗi chương trình sai 186/588 ca, trong đó 180/468 ca ngắn. Thay một phép so sánh trong bản sao tạm làm cả hai qua 588/588 ca ở cả hai mức tối ưu. [Chương trình kiểm tra](../src/probes/ties24.py) cũng xác nhận ba đối chứng. Vì cây phân loại trượt cả nhóm, không thêm nhãn thuật toán vào Task 2. Bản [Focus24](../results/NOP_BAI/02_THU_NGHIEM/Task2_Focus24/manifest.json) từ lần trước vẫn là thử nghiệm riêng, chưa có điểm. Không tạo bản sao trùng.

## 3. Task 1 · Kiểm tra câu tiên quyết P1

Chạy riêng hàm đọc trên 61 bài public, 12 bài mẫu và 6 đối chứng, với -O0 và -O2. Thử tệp gốc, đổi tên, chuyển kết dòng, đảo thứ tự, lấy tập con và bỏ kết dòng cuối. Với hàm nhận số lượng, thử khởi tạo bằng 0 và số dòng. Ghép kết quả hai chế độ ở **cùng cách khởi tạo**, chỉ dùng tệp gốc để quyết định.

Trong 61 bài public có 12 bài khớp các trường đo được, 10 bài chỉ xác minh được tên và thứ tự, 32 bài không qua kiểm tra tên, 1 bài thiếu ổn định và 6 bài không đủ bằng chứng. Với nhóm chỉ khớp tên, thí nghiệm giữ điểm biên dịch và định dạng. Với nhóm sai hoặc thiếu ổn định, chỉ giữ điểm biên dịch. Nhóm chưa biết và nhóm qua kiểm tra giữ dự đoán V4. Khi P1 bị chặn, thay kết quả P2–P4 không làm đổi điểm.

| Trên 32 bài mẫu | QWK | MAE | Số bài lệch từ 3 điểm |
|---|---:|---:|---:|
| Claude V4 | 0,9285 | 0,5625 | 3 |
| Claude V6 | 0,9772 | 0,2188 | 1 |
| Reader24 | 0,7424 | 1,2188 | 6 |

Reader24 đổi 12 dự đoán public so với V4. Đã có bài mẫu được giảng viên cho điểm cao dù không qua phép thử P1 trước đây. Cần xác nhận giao diện hàm, trường bắt buộc và quy ước khởi tạo trước khi quy điểm. V4 và V6 vẫn có [rủi ro phụ thuộc vào P2–P4](PHAN_BIEN_3_TASK_24_12.md) khi phép thử P1 thất bại. Không dùng Reader24 để nộp.

**Lỗi dữ liệu do nhóm tạo.** Mẫu listB cũ đọc năm và kỷ nguyên, bỏ sót ngày và tháng sinh, mất. Bài gốc qua phép kiểm tra tên nhưng trượt đối chiếu trường. [Bản sửa trong thí nghiệm](../src/probes/reader24.py) qua 24/24 phép thử. Đã tạo lại dữ liệu cho 40 biến thể và giữ nguyên bộ gốc làm đối chứng. Phát hiện này thuộc bộ mô phỏng nội bộ, chưa chứng minh lỗi trong dữ liệu của giảng viên.

## 4. Task 3 · Lời phản hồi mức 2

Trong 28 bài mức 2 có nhãn khác nhau giữa Order24 và Contrast, có 8 bài trận đánh, 7 bài ghép tên, 7 bài danh sách, 4 bài cây và 2 bài loại trùng. Không tự đồng bộ hai tập nhãn. [Evidence24](../results/NOP_BAI/02_THU_NGHIEM/Task3_Evidence24/manifest.json) thay lời nhận xét ở 8 bài, gồm 4 bài trong nhóm bất đồng và 4 bài khác. Giữ nguyên cả 328 tập nhãn và mọi lời nhận xét mức 1, 3.

- Năm bài ghép tên có dấu vết lặp lại ở hai bộ thử. Hai bài chỉ lấy chữ đầu, hai bài lấy thêm ký tự bằng nhau và một bài nối nguyên hai tên.
- Một tệp trống. Bỏ khẳng định có mã dư thừa. Nhãn về trình bày vẫn cần xem xét riêng.
- Hai bài P1. Một bài thay đổi theo chế độ biên dịch, một bài khớp cả 24 phép đối chiếu mới. Không suy đoán hàm khác sai khi thiếu phép thử.

Bộ kiểm tra tự động không báo vi phạm trên 328 phản hồi. Điều này chưa bảo đảm giảng viên đồng ý với nguyên nhân hoặc mức gợi ý. Nếu điểm là trung bình đều của 328 giá trị trong khoảng 0 đến 1 thì sửa 8 bài chỉ có thể tăng tối đa 8/328 ≈ 0,02439. Công thức chi tiết chưa công bố nên đây chỉ là cận có điều kiện, thấp hơn khoảng cách 0,0373 với mốc hạng ba.

### Chấm mù câu chữ

Tám thay đổi tạo thành sáu cặp câu khác nhau. Trộn với ba cặp đối chứng tự viết, giấu tên phiên bản, đảo A/B rồi chấm lại. Hai model cục bộ dùng bản Q4_K_M, seed 42, nhiệt độ 0. Cả hai chọn đúng 3/3 đối chứng ở cả hai chiều.

| [Kết quả đã đổi về cùng thứ tự](../results/portable/research24/blind24.json) | Chọn bản mới cả hai lần | Chọn bản cũ cả hai lần | Đổi lựa chọn |
|---|---:|---:|---:|
| Qwen3.5-4B | 2 | 2 | 2 |
| Qwen3-4B | 2 | 0 | 4 |

**Không cặp nào được cả hai model chọn bản mới ở cả hai chiều.** Mỗi nhóm câu chỉ có một bản mô tả bằng chứng, mỗi chiều chỉ chạy một lần. Chấm mù giúp nhận diện bất đồng, không thay được phản hồi chuẩn của giảng viên. Lượt chạy CPU đầu dừng vì một model trả đối tượng JSON có khóa số. Sau khi hỗ trợ cả hai định dạng, đã chạy lại đầy đủ trên GPU. Bảng dùng duy nhất lượt chạy hoàn chỉnh. [Mã tạo các cặp](../src/experiments/blind24.py) quy ước first là câu cũ, second là câu mới, riêng đối chứng thì first là câu đúng.

## 5. Bàn giao và bước tiếp theo

- **Task 2 trước.** Ưu tiên xin thêm ví dụ huấn luyện được phép sử dụng có nhãn ca biên, thuật toán và các dạng đề chưa có trong 32 mẫu. Khi có dữ liệu, giữ riêng cả họ bài mới để đối chiếu trực tiếp với luật. Trong thời gian chờ, bổ sung chương trình gốc độc lập, tách trường hợp bằng nhau khỏi ca biên độ dài và thêm đối chứng đúng có cùng cấu trúc vòng lặp.
- **Task 1.** Xác nhận hợp đồng hàm P1 trên các ví dụ được cung cấp. Ghi riêng trường hợp bộ thử thiếu khả năng quan sát, vi phạm giao diện và kết quả chương trình thực sự sai. Chỉ khóa điểm câu sau khi đã xác nhận P1 sai.
- **Task 3.** Tiếp tục tách thử nghiệm sửa nhãn khỏi thay câu chữ. Kiểm tra các nhãn thiếu bằng chứng, đặc biệt lỗi trình bày ở tệp rỗng. So sánh với phản hồi mẫu có cùng mức gợi ý khi có dữ liệu phù hợp.

Từ gốc dự án, `python3 -S -m src.handoff` kiểm tra các tệp lưu sẵn, gồm mã băm của [bản che nhãn](../results/portable/research24/partial24.safetensors), [bản loại listB](../results/portable/research24/exclude_listB.safetensors) và tệp nộp. Không cần khóa Gemini hoặc huấn luyện để đọc kết quả. Hai lần chạy trên cùng máy cho số liệu và trọng số LoRA trùng từng byte. Trọng số lưu là bộ điều chỉnh và đầu phân loại. Để suy luận cần mô hình nền đúng [phiên bản](../results/portable/research24/partial24.json), dữ liệu public và bộ nhớ đệm thực thi.

Sau khi chuẩn bị [môi trường và dữ liệu](THU_NGHIEM_24_12.md#kiểm-tra-trên-máy-khác), có thể dùng riêng lệnh sau mà không huấn luyện lại. Kết quả xác suất trong `results/runs/experiments/research24/partial/` chỉ dùng phân tích.

```bash
.venv-train24/bin/python -m src.models.partial24 --infer-only
```

Để tái lập cả thí nghiệm trên máy đã có bộ nhớ đệm của đợt trước, chạy các lệnh dưới đây từ gốc. Các phép thử C++ cần Linux, GCC và Bubblewrap. Bước chấm mù cần hai tệp GGUF trong thư mục models của người dùng và biến LLAMA_SERVER trỏ đến llama-server hỗ trợ chế độ offline. Chạy lại sẽ ghi kết quả phân tích mới tại máy, nên so sánh trước khi thay bản lưu. Không lệnh nào gọi Gemini hay nộp bài.

```bash
.venv/bin/python -m src.probes.strategy24
.venv/bin/python -m src.probes.reader24
.venv/bin/python -m src.probes.paired24
.venv/bin/python -m src.probes.training24
.venv/bin/python -m src.probes.ties24
.venv/bin/python -m src.experiments.research24
.venv-train24/bin/python -m src.models.partial24
.venv-train24/bin/python -m src.models.size24
OPENBLAS_NUM_THREADS=1 .venv-train24/bin/python -m src.models.transfer24
.venv/bin/python -m src.experiments.blind24 --binary "$LLAMA_SERVER"
.venv/bin/python -m unittest -q tests.test_research24
```

Hai lệnh huấn luyện ghi tệp mới vào các thư mục partial và size trong `results/runs/experiments/research24/`. Hai phép thử tiếp theo đối chiếu với mốc đã lưu trong `results/portable/research24/`. Môi trường huấn luyện có cảnh báo SciPy bỏ qua tùy chọn in tiến độ iprint của bộ giải logistic. Mốc logistic trùng với phép thử trước.
