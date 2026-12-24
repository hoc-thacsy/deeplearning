# Codex và Gemini kiểm tra ba task · 24/12/2026

**24/12 · [Deep Research và kết quả thử trên cả ba task](NGHIEN_CUU_24_12.md).** Giữ lượt nộp. Hai bộ trọng số LoRA đã được lưu riêng. Task 3 Evidence24 thay 8 phản hồi mức 2 và chưa có điểm public.

**Ưu tiên sửa phép thử P1 và bổ sung dữ liệu học cho Task 2. Giữ lượt nộp.** Gemini Pro đã rút lại đề xuất dùng điểm cố định cho P2–P4 sau khi nhận kết quả kiểm tra. Mạng hai đầu ra do Pro gợi ý cho Task 2 thua mạng dùng chung đầu ra ở cả 5 seed trong thí nghiệm chuyển dạng đề. Chưa có bản mới nào được chấm trên cổng trong đợt này.

| Task | Kết quả gần nhất trong kho | Tốt nhất đã ghi nhận | Hạng ba gần nhất | Cần tăng từ bản đang hiển thị để vượt |
|---|---|---|---:|---:|
| 1 · QWK | Claude V6 · 0,9266 | Claude V4 · 0,9283 | 0,9320 | +0,0055 |
| 2 · Macro-F1 | Order24 · 0,3820 | 0,3820 | 0,4155 | +0,0336 |
| 3 · Phản hồi | Contrast · 0,5305 | 0,5305 | 0,5678 | +0,0374 |

Các mốc lấy từ [lịch sử nộp](../results/BANG_XEP_HANG_3_TASK.md) ngày 23/12 cho Task 1, 3 và ảnh lúc 22:24 ngày 24/12 cho Task 2. Bảng tính đến bốn chữ số với giả định các mốc đứng yên. Tên Order24 suy ra từ trao đổi và tệp đang mở. Chưa có ảnh tổng mới. Theo [đề](../debaifull.md), mỗi nhóm có hai lượt mỗi ngày và điểm chính thức dùng tập riêng tư.

## Có nên gọi Deep Research?

Nên dành một lượt nghiên cứu tài liệu cho câu hỏi hẹp về nhãn hiếm nếu cần thêm bằng chứng trước khi thiết kế bộ mô phỏng tiếp theo. Chưa nên gọi thêm model chỉ để dự đoán điểm bảng xếp hạng. Trong đợt này, Codex hỏi hai model Flash Lite, đưa phản biện và số liệu cho từng model đọc chéo, sau đó hỏi Gemini 3.1 Pro Preview hai lượt. Deep Research được chạy ở đợt kế tiếp. Theo [tài liệu Google](https://ai.google.dev/gemini-api/docs/deep-research), tác vụ này chạy nền qua Interactions API. [Chi phí](https://ai.google.dev/gemini-api/docs/pricing#pricing-for-agents) phụ thuộc lượng sử dụng và công cụ.

**Câu hỏi nghiên cứu đề xuất**

> Tìm các nghiên cứu gốc có mã nguồn mở về phân loại lỗi C++ đa nhãn khi có ít mẫu thật và nhiều biến thể mô phỏng chung mã gốc. So sánh học đa nhiệm, học từ phép biến đổi chương trình và phương pháp từ chối dự đoán khi thiếu bằng chứng. Ưu tiên thí nghiệm loại toàn bộ họ bài hoặc mã gốc khỏi tập học. Với 32 bài có nhãn thuộc hai dạng đề, 439 biến thể từ 15 mã gốc, một nhãn có 0 mẫu dương và một nhãn chỉ có 1 họ mô phỏng dương, đề xuất một thiết kế trên một GPU 16 GB. Với từng bài báo, nêu nguồn, cách chia tập, hạn chế khi chuyển miền, đối chứng âm và điều kiện bác bỏ. Không suy ra nhãn test hoặc hứa hẹn điểm.

Không gửi bài sinh viên, mã định danh, tệp dự đoán hay phản hồi của giảng viên ra ngoài. Chỉ gửi số liệu tổng hợp, câu mô tả và tình huống giả lập. Không gán nhãn thủ công cho test. Nếu cần thêm ví dụ có nhãn, chỉ sử dụng bài tự viết hoặc dữ liệu học được cấp phép.

## Task 1 · Điểm phụ thuộc vào câu sau đến mức nào?

| Cùng 32 bài có nhãn | QWK | MAE | Số bài lệch ít nhất 3 điểm |
|---|---:|---:|---:|
| Claude V4 | 0,9285 | 0,5625 | 3 |
| Claude V6 | 0,9772 | 0,2188 | 1 |
| Gate24 | 0,8379 | 0,8438 | 4 |

V6 tăng QWK trên mẫu phát triển nhưng giảm 0,0017 trên public so với V4. Trong 8 bài mẫu trượt phép thử P1 ở cả hai môi trường, 3 bài được chấm 6, 7 và 9. Chưa thể đồng nhất việc trượt phép thử với việc vi phạm điều kiện tiên quyết trong đề.

Trong 61 bài nhiều câu biên dịch được ở hai môi trường, 38 bài trượt phép thử số bản ghi và tên ở cả hai, 2 bài bất đồng và 21 bài đạt ở cả hai. Với 21 bài đạt, 10 bài vẫn chưa khớp hết các trường được đo ở cả hai môi trường. Đây là hai phép kiểm tra khác nhau. Phép đo trường chỉ bao phủ các thuộc tính có trong [chương trình kiểm thử](../src/probes/probe_cpp.py), có thể gặp trường hợp chỉ đo được tên.

Codex giữ nguyên điểm nền V15 và bản ghi chạy, chỉ che đặc trưng số hàm P2–P4 đã làm trên 38 bài trượt. **4 bài V4 và 5 bài V6 đổi từ 2 xuống 1.** Điều này xác nhận sự phụ thuộc trong luật dự đoán. Chưa biết cách chấm ẩn. Cần xác minh riêng quy ước khởi tạo số dòng, dữ liệu tệp gốc và trường bắt buộc. Khi P1 đã xác nhận sai, điểm phải bất biến theo P2–P4.

**Quyết định.** Không nộp điểm hằng số để thử bảng. Chỉ bỏ một điểm trên bốn bài của [Gate24](../results/NOP_BAI/02_THU_NGHIEM/Task1_Gate24/manifest.json) có cận QWK 0,92989 theo [các giả định tính cận](../docs/CAN_QWK.md), thấp hơn 0,9320. Dùng V4 làm mốc đã chấm. Rà lại chính sách trước khi chọn bản cuối.

## Task 2 · So sánh bằng cùng một cách chia tập

Một phản biện đề xuất bỏ GCC. Codex chạy hồi quy logistic cân bằng lớp, cùng ngưỡng 0,5, lần lượt dùng 12 đặc trưng tĩnh và toàn bộ 86 đặc trưng gồm cả cảnh báo, biên dịch và dấu vết chạy. Chênh lệch đo tác động của cả nhóm đặc trưng. Không thể quy riêng cho GCC.

| Macro-F1 trên 10 nhãn | 12 đặc trưng | Đầy đủ | Luật V5 tham khảo |
|---|---:|---:|---:|
| 439 bài mô phỏng, luân phiên giữ riêng từng mã gốc | 0,32927 | 0,62373 | 0,57869 |
| Học trên mô phỏng và đo trên 32 bài thật | 0,23207 | 0,49335 | 0,70340 |
| Loại cả dạng đề kiểm tra khỏi hai nguồn học, đo trên 32 bài thật | 0,23727 | 0,38582 | 0,70340 |

Luật từng được phát triển trên bộ mẫu. Hai dòng cuối của cột luật dùng cùng dự đoán. Các con số này không phải điểm Order24. Nhãn có mẫu số F1 bằng 0 được tính 0 trong phép đo nội bộ.

### Kiểm chứng đề xuất học đa nhiệm của Gemini Pro

Mạng nhận 86 đặc trưng, có một lớp ẩn 24 nút ReLU và đầu ra 10 nhãn. Bản hai đầu ra dùng chung lớp ẩn, một đầu ra học từ bài thật, đầu kia học từ mô phỏng. Hàm mất mát phụ có trọng số 0,5. Đối chứng âm tráo toàn bộ vector nhãn mô phỏng giữa các bài, giữ số lượng và quan hệ đồng xuất hiện của nhãn. Dùng AdamW, tốc độ học 0,01, suy giảm trọng số 0,01, 80 bước trên CPU. Năm seed là 7, 17, 27, 37, 47.

Mỗi lượt giữ riêng toàn bộ Armstrong hoặc danh sách khỏi cả hai nguồn học. Chuẩn hóa theo phần bài thật dùng để học. Cả bốn biến thể đều tắt dự đoán nhãn chưa có mẫu dương thật trong lượt học đó. Quy tắc này có thể làm giảm khả năng nhận biết nhãn hiếm. Đối chiếu trực tiếp các dòng trong bảng này với nhau.

| Cấu hình | Macro-F1 trung bình | Micro-F1 trung bình |
|---|---:|---:|
| Chỉ học bài thật | 0,10415 | 0,21488 |
| Chung đầu ra cho hai nguồn | **0,24663** | **0,49205** |
| Hai đầu ra riêng | 0,12897 | 0,27797 |
| Hai đầu ra, tráo nhãn phụ | 0,12165 | 0,26760 |

Bản hai đầu ra chỉ hơn đối chứng tráo nhãn 0,00732 Macro-F1 trung bình và thắng đối chứng ở 2/5 seed. Năm seed vẫn dùng cùng 32 bài. Kết quả chưa đủ để đổi mô hình đang nộp. [Chi tiết từng lần chạy](../results/portable/diagnosis24/dual24.json).

### Dữ liệu cần sửa trước khi huấn luyện tiếp

- Trong 439 bài mô phỏng, cả 6 ví dụ dương về lỗi thuật toán đều từ một chương trình Armstrong. Bộ 32 bài thật có 4 ca dương. Nên tự viết nhiều bản lọc trùng độc lập, ghép mỗi bản giữ thứ tự xuất hiện với bản sắp xếp rồi loại trùng. Dùng cả dãy vốn tăng và dãy đảo thứ tự để phân biệt hành vi. Hiện đã có [đối chứng theo thứ tự](../src/probes/order24.py).
- Lỗi ca biên có **0/439 và 0/32** mẫu dương. Bộ sinh hiện tại khai báo nhãn nhưng không tạo phép biến đổi có nhãn đó. Không thể đo độ bao phủ lỗi thật. Một mô hình luôn im lặng cũng có tỷ lệ dương giả bằng 0 trên tập này. Cần tách nhãn mô tả hành vi của chương trình tự viết khỏi cách giảng viên phân loại.
- Đề ghép tên bắt buộc ghép tiền tố không rỗng theo đúng thứ tự. Phép lấy chuỗi nhỏ hơn giữa hai cách ghép nguyên tên do Pro đề xuất sai **440/468** ca trên bảng chữ cái abc với độ dài tên thứ nhất 1–3 và tên thứ hai 1–2. Ví dụ, với a và ab, đáp án là aa, còn phép ghép đó trả về aab. Dùng [liệt kê mọi cặp tiền tố](../src/experiments/review24.py) làm chuẩn cho bộ thử nhỏ.

### Focus24 có đủ để lên hạng ba?

Nếu chấm đều 10 nhãn trên cùng 328 bài, gọi p là số dự đoán dương cũ, m là số thêm, k là số thêm đúng. Cận tăng Macro-F1 cho một nhãn là 2k / [10 × (p + m + k)]. [Mã kiểm tra](../src/experiments/debate24.py) duyệt mọi số lượng dương thật và dự đoán đúng cũ khả thi riêng cho từng nhãn. Các cận này rất lạc quan.

| Số nhãn lặp đúng trong 3 | Số nhãn hard-code đúng trong 2 | Cận tăng Macro-F1 |
|---:|---:|---:|
| 3 | 0 | +0,02308 |
| 2 | 1 | +0,03029 |
| 1 | 2 | +0,03500 |
| 3 | 2 | +0,04974 |

Ngay cả khi cả ba nhãn lặp đúng, hai nhãn CSV cùng sai thì không thể bù khoảng cách 0,0335. Cận giảm gộp là 0,01531. **Giữ [Order24](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json)**. Chỉ cân nhắc [Focus24](../results/NOP_BAI/02_THU_NGHIEM/Task2_Focus24/predictions.json) nếu muốn thử có rủi ro và còn lượt nộp lại Order24.

## Task 3 · Kiểm tra chéo nhãn và lời phản hồi

Order24 và Contrast khác tập nhãn trên **55/328 bài**, gồm 17 mức 1, 28 mức 2 và 10 mức 3. Đây là danh sách cần rà bằng quy tắc tự động, chưa biết bên nào đúng. Ưu tiên kiểm tra 28 bài mức 2, nơi thông báo nguyên nhân phải nhất quán với dấu vết chạy. Cố định nhãn khi thử đổi câu chữ, sau đó cố định câu chữ khi thử thay nhãn trong các trường hợp nội dung không mâu thuẫn. Tuyệt đối không dùng phản hồi hay mức yêu cầu làm đầu vào Task 1 và 2.

Hai model chấm mù 6 cặp giả lập theo hai chiều. Sau khi đổi kết quả về cùng thứ tự, Gemini 2.5 Flash Lite giữ nguyên 4/6 và đúng 3/4 đối chứng ở cả hai chiều. Gemini 3.1 Flash Lite giữ nguyên 5/6 và đúng 4/4 đối chứng. Với hai cách khen mức 1, model đầu chọn câu ngắn cả hai lần, model sau từ hòa chuyển sang chọn câu cũ. Mỗi chiều chỉ chạy một lần nên chưa tách được biến thiên ngẫu nhiên khỏi ảnh hưởng vị trí. **Giữ Contrast.** Chưa đủ căn cứ thay 76 câu bằng Brief24.

## Đọc lại và tái lập

Mở [trang cục bộ](http://127.0.0.1:8765/) bằng lệnh python3 -m src.gemini_lab rồi bấm **Xem đối thoại Codex và Gemini Pro · 3 task**. Trang hiển thị sáu phản hồi chính và câu hỏi của Codex. [Bản ghi đầy đủ](../results/portable/diagnosis24/debate.json) còn có bốn lần chấm mù và một câu trả lời bị ngắt, đã loại khỏi kết luận. API ghi nhận 29.896 token cho 11 phản hồi của đợt này. Không có hóa đơn để xác nhận chi phí. [Số liệu kiểm chứng](../results/portable/diagnosis24/debate_checks.json) được lưu riêng.

Trên máy đã có dữ liệu và bộ nhớ đệm theo [hướng dẫn](THU_NGHIEM_24_12.md), chạy các lệnh sau tại gốc dự án. Không cần gọi lại API.

~~~bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.experiments.debate24
.venv-train24/bin/python -m src.experiments.dual24
.venv/bin/python -m unittest -q tests.test_debate24 tests.test_gemini_lab
~~~

Khi viết báo cáo môn học, khai báo Codex hỗ trợ thiết kế, lập trình, kiểm chứng và soạn thảo. Gemini hỗ trợ phản biện phương pháp và chấm mù tình huống giả lập. Các đánh giá của model được lưu để đối chiếu, không dùng làm nhãn giảng viên.
