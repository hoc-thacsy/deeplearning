# Hướng giải đồ án chấm điểm và phản hồi bài lập trình C++

**Ưu tiên làm Task 1 trước.** Xây một quy trình đọc đề, phân tích mã và kiểm tra kết quả dùng chung cho cả ba task. Với đề một câu, đối chiếu chương trình với các ca kiểm thử tự xây từ đề. Với đề nhiều câu, kiểm tra P1 trước khi tính điểm các câu phụ thuộc. Dùng LLM để đánh giá những phần khó suy ra từ kết quả chạy, như nguyên nhân sai, mức độ hoàn thành và chất lượng mã.

Nhóm nên so sánh **prompting** và **fine-tune mô hình open-weight bằng QLoRA** trên cùng tập đánh giá. Hiện có thể làm ngay bộ đọc dữ liệu, kiểm tra định dạng, bộ kiểm thử và bản prompting đầu tiên. Tập 32 bài chỉ đủ để kiểm tra quy trình và phát hiện vấn đề ban đầu. Cần tập train chính thức để huấn luyện và đánh giá khả năng tổng quát hóa.

Tài liệu này phân biệt số liệu đã đo trên các file trong thư mục với phương án dự kiến triển khai. Chưa có kết quả chạy mô hình hay điểm leaderboard.

## 1. Dữ liệu thực tế trong thư mục

Đã đối chiếu [đề bài](debai.md), [mẫu nộp Task 1](sample_submission_task1__DL-XH33AE3K.json), [README bộ mẫu](public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/README.md), các JSON, đường dẫn tới 360 file C++ và hai CSV. Hai ZIP con có SHA-256 khớp với `metadata.txt`. Nội dung các file giải nén khớp với ZIP tương ứng.

| Thư mục tính từ `public-test-cham-diem-phan-hoi-2-files/` | Số đề | Số bài duy nhất theo ID | Vai trò |
|---|---:|---:|---|
| [sample_dataset/sample_dataset/](public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/) | 2 | 32 | Có nhãn. EX01 có 15 bài, EX02 có 17 bài. README xác định đây là bộ minh họa. |
| [public_test_release/public_test_release/](public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release/) | 6 | 328 | Không có `output`. Dùng để chạy suy luận và tạo file nộp public. |

Trong mỗi bộ, ba file task dùng chung tập `sample_id`. Mỗi đường dẫn `input.code_file` đều tồn tại và đọc được bằng UTF-8. Mỗi bài có thể xuất hiện ở cả ba task nên cần chia tập theo bài trước khi tạo ví dụ huấn luyện.

| File | Cách sử dụng |
|---|---|
| `exams.json` | Lập bảng tra từ `exams[]` theo `exam_id`. Lấy `statement`, `problems`, `grading_policy`, `exam_type` và `data_file` nếu có. |
| `label_space.json` | Đọc tên và miền điểm của 6 chiều, 10 nhãn lỗi và quy định 4 mức phản hồi. Hai bộ có cùng nội dung sau khi đọc JSON. |
| `task1_grading.json`, `task2_error_taxonomy.json`, `task3_feedback.json` | Đọc mảng `samples`. Ghép bằng `sample_id`, kiểm tra cùng đề và cùng file mã. |
| `submissions/` | Đọc đường dẫn tương đối từ thư mục chứa JSON. Phân biệt file trống với lỗi đọc file. |
| `data_files/` | Chỉ thấy ở bộ public. Hai CSV, mỗi file có 20 bản ghi ngoài dòng tiêu đề. Chọn theo `exam.data_file`. |

**Chưa tìm thấy** tập train chính thức, tập private hoặc script kiểm tra định dạng của ban tổ chức trong các file hiện có. File mẫu ở thư mục gốc chỉ có một phần tử minh họa cấu trúc. Các số 0 trong đó không phải nhãn của bài public.

## 2. Các phát hiện ảnh hưởng trực tiếp đến cách giải

| Quan sát đã kiểm tra | Hệ quả và cách xử lý |
|---|---|
| Cả 32 bài mẫu và 328 bài public ở Task 1, 2 đều có `compile_log = ""` và `test_report = null`. README mô tả 8 test cho EX02 nhưng cả 17 bài EX02 đều thiếu báo cáo. | Đánh dấu là thiếu dữ liệu. Nếu suy ra log rỗng nghĩa là biên dịch được, sẽ sai 6/32 bài mẫu. Tách kết quả tự đo khỏi trường gốc. |
| Task 3 mẫu cho sẵn `input.taxonomy_error`, trùng tập nhãn Task 2 ở 32/32 bài. Task 3 public không có trường này và yêu cầu cả `taxonomy_error` lẫn `feedback` ở đầu ra. | Theo [định dạng public](public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release/task3_feedback.json) và đề bài. Loại nhãn thật khỏi đầu vào. Khi thử trên mẫu, dùng nhãn Task 2 làm đích đối chiếu. |
| EX01 ghi 2,5 điểm mỗi câu trong `problems`, nhưng `statement` và README ghi 1/4/2/3. Ba đề nhiều câu public thống nhất 1/4/2/3. | Với EX01, tạm ưu tiên 1/4/2/3 và ghi rõ ngoại lệ trong cấu hình. Không áp dụng ngoại lệ cho đề mới. Báo xung đột trước khi huấn luyện. |
| Public có 328 ID nhưng chỉ 326 nội dung C++ khác nhau theo SHA-256. Hai file 0 byte thuộc hai đề Midterm khác nhau, thêm một cặp file giống hệt nhau ở Final. | Giữ đủ 328 đầu ra. Khóa lưu kết quả cần có cả đề, nội dung, phiên bản mô hình, task và mức phản hồi nếu có. Trùng nội dung chưa đủ để kết luận sao chép. |
| Trong 6 bài mẫu có `compilable = 0`, ba bài EX01 được 0 điểm, ba bài EX02 vẫn được 1 điểm ở `code_quality`. | Áp dụng quy định điểm 0 theo từng đề. Không đặt quy tắc chung rằng biên dịch lỗi thì mọi chiều đều bằng 0. |

### Phân bố nhãn trên 32 bài mẫu

- **Task 1.** Tổng điểm bằng tổng sáu chiều ở 32/32 bài. Trung vị là 7. Có 8 bài đạt 7, 6 bài đạt 1 và 5 bài đạt 10. Không có điểm 4 hoặc 5. Luôn đoán 7 cho cả 32 bài cho MAE khoảng 3,16. Đây chỉ là mốc mô tả trên mẫu.
- **Task 2.** Có 4 bài nhãn rỗng, 16 bài có một nhãn, 11 bài có hai nhãn và 1 bài có ba nhãn.
- **Task 3.** Số bài Level 1/2/3/4 lần lượt là **4/18/10/0** ở mẫu và **115/163/50/0** ở public. Toàn bộ 124 bài nhiều câu public yêu cầu Level 2. Giữ hỗ trợ Level 4 cho dữ liệu mới.

| Nhãn đúng theo `label_space.json` | Số bài | Nhãn đúng theo `label_space.json` | Số bài |
|---|---:|---|---:|
| Lỗi logic | 12 | Lỗi hard-code | 3 |
| Lỗi biên dịch | 6 | Lỗi nhập/xuất | 2 |
| Lỗi vòng lặp | 6 | Lỗi style | 2 |
| Lỗi hàm | 5 | Lỗi mảng/chuỗi | 1 |
| Lỗi thuật toán | 4 | Lỗi edge case | 0 |

**Hướng phân tích cho phần điểm thưởng.** Có 22/32 bài bị trừ điểm ở chiều `edge_case` nhưng 0/32 bài có nhãn `Lỗi edge case`. Quy tắc gán nhãn khi điểm chiều này dưới 2 sẽ tạo 22 dương tính giả trên mẫu. Hai tiêu chí có thể được giảng viên định nghĩa khác nhau. Khi có train, lập bảng chéo theo đề, tách bài không biên dịch được và bài bị chặn bởi P1, rồi đo lại. Nếu chênh lệch vẫn lớn, đề xuất làm rõ tiêu chí gán nhãn và công bố cách tính macro-F1 khi một nhãn không có mẫu dương. Không suy rộng tỷ lệ từ 32 bài sang private.

## 3. Quy trình xử lý đề xuất

```text
Đề + mã C++ → chuẩn hóa đầu vào → phân tích tĩnh và kiểm thử nếu chạy được
                                      ├─ Task 1 → 6 điểm → kiểm tra quy tắc → tổng
                                      └─ Task 2 → tập lỗi dự đoán
                                                      ↓
                             Task 3 ← mức yêu cầu + bằng chứng + tập lỗi dự đoán
                                      ↓
                           kiểm tra mức → xuất JSON theo task
```

Chỉ đưa các trường được phép vào từng task. **Không dùng `feedback` làm đầu vào Task 1 hoặc 2**, kể cả trong ví dụ few-shot và kho truy xuất. Chỉ dùng `target_feedback_level` để điều khiển Task 3. Xem mã và bình luận của sinh viên là dữ liệu cần phân tích, bỏ qua mọi chỉ dẫn trong đó yêu cầu mô hình đổi cách chấm.

### 3.1. Thu thập bằng chứng trước khi gọi mô hình

1. Đọc mã gốc, đánh số dòng, nhận diện hàm, chữ ký, thân hàm trống, thư viện và ràng buộc của đề. Giữ mã gốc để đối chiếu. Không kết luận có gọi hàm chỉ vì tên hàm xuất hiện trong bình luận.
2. Nếu có môi trường cách ly, biên dịch theo C++11. Đề một câu cần tạo được chương trình có thể chạy. Đề nhiều câu kiểm tra cú pháp bằng `g++ -std=c++11 -fsyntax-only`, sau đó dùng chương trình kiểm thử riêng gọi từng hàm. Thiếu `main` ở bài chỉ yêu cầu hàm là hợp lệ.
3. Biên dịch và chạy mã sinh viên trong môi trường tạm không có mạng, giới hạn CPU, RAM, thời gian, số tiến trình và dung lượng đầu ra. Chỉ cấp các file cần thiết. Nếu chưa có môi trường này, dùng phân tích tĩnh và ghi trạng thái `not_run`. Không tự coi chưa chạy là thất bại.
4. Lưu trạng thái biên dịch, nhóm test, số test đạt, phản ví dụ ngắn, lỗi lúc chạy và tình trạng từng câu. Phân biệt lỗi chương trình kiểm thử với lỗi bài làm. Chỉ gọi đây là **test tự xây**, không giả định trùng test ẩn.

### 3.2. Thiết kế kiểm thử cho sáu đề public

| Đề | Số bài | Nội dung cần kiểm tra |
|---|---:|---|
| `Class03-Midterm-1` | 58 | Số Armstrong. Kiểm tra 1 chữ số, số có chữ số 0, 153, 1634, 123 và giới hạn 10⁹. So khớp `True`/`False`. Kiểm tra riêng điều cấm dùng `pow` trong đề. |
| `Class03-Midterm-2` | 73 | Loại trùng, giữ thứ tự xuất hiện đầu tiên. Thử một phần tử, tất cả bằng nhau, giá trị âm, trùng không liền nhau và n = 10.000. Kiểm tra cả số lượng và dãy kết quả. |
| `Class03-Final-1` | 73 | Ghép hai tiền tố khác rỗng để tạo chuỗi nhỏ nhất theo thứ tự từ điển. Sinh đáp án đối chiếu bằng cách duyệt tối đa 10 × 10 cặp. Thử tên dài 1 ký tự, các ký tự bằng nhau và trường hợp cần dùng trọn tên đầu. |
| `Class01-Test1` | 31 | P1 đọc các tướng, trường `KnownBattles` ngăn bằng dấu gạch đứng. P2 giữ thứ tự danh sách. P3 kiểm tra BC/AD và chọn người đầu tiên khi bằng tuổi. P4 xóa mọi nút cùng quốc tịch, kể cả nhiều nút liên tiếp ở đầu. |
| `Class01-Test2` | 43 | P1 đọc vector. P2 dựng BST theo ngày sinh, dùng ngày mất khi trùng ngày sinh. P3 đếm theo năm và kỷ nguyên. P4 xóa người **không** tham gia trận, kiểm tra nút hai con được thay bằng nút trái nhất của cây con phải. |
| `Class02-Test1` | 50 | P1 đọc các trận, trường `ListFamousGenerals` ngăn bằng dấu chấm phẩy. P2 giữ thứ tự. P3 kiểm tra cả hai đầu mút của khoảng năm. P4 chỉ giữ trận có vị tướng được hỏi. |

Với ba đề nhiều câu, dùng CSV theo đúng đề và thêm dữ liệu nhỏ tự tạo để bắt lỗi đọc cố định 20 dòng. Nếu quy ước đề chưa rõ, ví dụ trận kéo dài qua ranh giới năm, đánh dấu ca đó để phân tích riêng và tránh dùng làm căn cứ duy nhất để trừ điểm.

## 4. Cách giải từng task

### Task 1 — Chấm rubric và tối ưu QWK

Đề một câu có 204/328 bài public. Nên triển khai ba bộ kiểm thử này trước vì đầu vào và đầu ra đều qua stdin/stdout. Với 124 bài nhiều câu, phần quan trọng nhất là phân biệt P1 **đạt**, **sai** và **chưa xác định**.

- Nếu P1 sai theo chính sách đề, đánh dấu P2–P4 là `blocked`. Không cộng điểm cho các câu bị chặn, kể cả khi kiểm thử riêng cho kết quả đúng. Nếu P1 được điểm một phần, tổng không vượt phần điểm được hưởng ở P1. Khi P1 chưa xác định, tiếp tục phân tích mã và điều kiện đọc file.
- Với P1 đạt, đánh giá từng câu theo trọng số. Ví dụ minh họa khi chỉ P1 và P2 đúng hoàn toàn, P3 và P4 bỏ trống, mức điểm theo câu là 1 + 4 = 5. Sáu chiều rubric mô tả cùng bài trên thang 10. Không cộng thêm 5 vào tổng rubric.
- Yêu cầu mô hình dự đoán sáu chiều trong miền hợp lệ. Dùng chương trình tính `total_score = sum(rubric.values())`. Nếu tổng vượt giới hạn do tiên quyết, yêu cầu chấm lại với bằng chứng và giới hạn. Nếu vẫn sai, chọn bộ điểm hợp lệ gần nhất với dự đoán theo tổng bình phương sai lệch, có ràng buộc điểm của đề. Ghi lại mọi lần điều chỉnh để phân tích.
- Trên mẫu hiện có, điểm từng chiều là số nguyên. Với miền này chỉ có 240 tổ hợp hợp lệ trước khi áp ràng buộc. Kiểm tra lại bước điểm trên train và trình kiểm tra chính thức trước khi khóa cấu hình.

Mẫu prompt rút gọn dùng cho lần chạy đầu tiên

```text
Bạn là giảng viên chấm bài C++11. Chỉ dùng dữ liệu bên dưới.
Đề và quy định chấm: {statement, grading_policy, problems}
Mã bài làm: {code}
Bằng chứng kiểm tra: {evidence}
Không suy diễn test chưa chạy. Tôn trọng câu tiên quyết và giới hạn điểm.
Trả về đúng một object JSON với 6 khóa số nguyên:
compilable 0–1, io_format 0–1, logic 0–4, edge_case 0–2,
complexity 0–1, code_quality 0–1. Không thêm văn bản ngoài JSON.
```

QWK phạt mạnh các dự đoán cách xa điểm thật. Khi có validation, xem ma trận nhầm lẫn tổng điểm, đo riêng tỷ lệ lệch từ 3 điểm trở lên và kiểm tra các ca do chặn nhầm P1. Chọn cấu hình theo QWK, theo dõi MAE và exact-match từng chiều để phát hiện đánh đổi.

### Task 2 — Phân loại đa nhãn

Cho mô hình xét độc lập 10 nhãn, kèm bằng chứng ngắn cho từng nhãn được chọn trong nhật ký nội bộ. File nộp chỉ giữ `taxonomy_error`, đúng chính tả, không trùng nhãn. Cho phép `[]`. Không ép một bài chỉ có một lỗi và không suy trực tiếp nhãn lỗi từ điểm rubric.

Với prompting, bắt đầu bằng danh sách nhãn mô hình trả về. Khi có đủ dữ liệu, thử lấy tỷ lệ phiếu qua nhiều lần suy luận có seed định trước hoặc xác suất từ bộ phân loại. Chọn ngưỡng trên validation, ưu tiên macro-F1. Nhãn quá hiếm dùng ngưỡng chung cho đến khi đủ ví dụ. Báo cáo thêm micro-F1, precision, recall và số mẫu dương từng nhãn.

### Task 3 — Phản hồi tiếng Việt theo mức

Tạo phản hồi từ đề, mã, bằng chứng, nhãn **dự đoán** và `target_feedback_level`. Nếu huấn luyện theo hai bước, sinh nhãn đầu vào bằng mô hình chưa học chính bài đó, ví dụ dùng dự đoán ngoài fold. Chỉ dùng phản hồi giảng viên làm đích huấn luyện hoặc tham chiếu đánh giá.

| Mức | Giới hạn | Ví dụ tự tạo cho lỗi mất thứ tự khi loại trùng |
|---|---|---|
| 1 | Chỉ báo có vấn đề hoặc khen. Không nêu vị trí, nguyên nhân, cách sửa hay mã. | “Kết quả của em vẫn chưa đúng trong một số trường hợp. Em thử đối chiếu thêm với yêu cầu đề bài nhé.” |
| 2 | Nêu vị trí và nguyên nhân. Không đưa cách sửa, mã hay lời giải. | “Ở bước loại trùng, thao tác sắp xếp đã làm thay đổi thứ tự xuất hiện ban đầu của các phần tử.” |
| 3 | Gợi ý hướng sửa, không giải trọn bài. | “Em thử nghĩ cách nhận biết một phần tử đã xuất hiện trong lúc duyệt mảng theo thứ tự ban đầu.” |
| 4 | Được phép đưa lời giải mẫu hoặc mã sửa. | Có thể giải thích thuật toán, minh họa bằng mã và đối chiếu với ca sai. |

Kiểm tra tự động cả cú pháp lẫn ý nghĩa. Với Level 1–2, phát hiện khối mã, câu lệnh C++ và lời giải diễn đạt bằng văn xuôi. Với Level 1, kiểm tra thêm việc chỉ ra dòng hoặc nguyên nhân. Nếu vượt mức, sinh lại với ràng buộc cụ thể, sau đó dùng mẫu câu đúng mức dựa trên chẩn đoán nếu vẫn lỗi. Theo mô tả public, đưa mã sửa hoặc lời giải ở Level 1–2 khiến mẫu đó nhận 0 điểm. Hai mức này chiếm **278/328 bài**.

## 5. Hai hướng LLM và thiết kế thí nghiệm

### Hướng A — Prompting cục bộ

Chạy zero-shot với đề, mã và cấu trúc đầu ra cố định. Thử tiếp phiên bản bổ sung bằng chứng kiểm thử. Khi có train, truy xuất 2–3 ví dụ cùng loại đề, ưu tiên kỹ năng và kiểu lỗi tương tự. Loại bản sao và bài thuộc validation. Với Task 1–2, chỉ lấy đầu vào hợp lệ và nhãn của task tương ứng từ ví dụ train.

Máy hiện có RTX 2060 với 6.144 MiB VRAM, khoảng 64 GiB RAM và Ollama đã có `mistral:latest` với ID `f974a74358d6`. Có thể dùng bản này để kiểm tra luồng JSON ban đầu. Ghi lại digest đầy đủ trước khi chạy thí nghiệm vì tên `latest` có thể thay đổi.

### Hướng B — Fine-tune open-weight

Đề xuất thử `Qwen/Qwen2.5-Coder-1.5B-Instruct` để phù hợp ngân sách bộ nhớ. So sánh phiên bản gốc với phiên bản fine-tune **cùng mô hình nền** nhằm đo riêng tác động của huấn luyện. Kiểm tra thêm khả năng viết tiếng Việt, nhất là phân biệt Level 1 và 2.

1. Chia train/validation trước khi tạo mẫu theo task. Chuẩn hóa mỗi mẫu thành yêu cầu, đầu vào hợp lệ và JSON đích. Huấn luyện có giám sát, chỉ tính loss trên câu trả lời. Có thể dùng chung một adapter với chỉ dẫn task riêng.
2. Thử QLoRA 4-bit, FP16, rank 8, batch 1, tích lũy gradient 16 bước, learning rate `1e-4`, 1–3 epoch, seed 42. Đây là cấu hình khởi đầu chưa đo VRAM. Chạy thử vài bước và ghi đỉnh bộ nhớ, thời gian, tỷ lệ đầu ra hợp lệ trước khi huấn luyện dài.
3. Đo độ dài sau khi tokenize. Với đề dài, giữ chính sách, prototype, P1 và hàm liên quan, chia phân tích theo câu rồi tổng hợp. Không cắt máy móc phần cuối vì dễ mất P3 và P4. Nếu vẫn thiếu bộ nhớ, giảm độ dài từng lượt hoặc dùng GPU khác được phép xử lý dữ liệu lớp. Đảm bảo mô hình sau tinh chỉnh chạy được cục bộ.
4. Lưu revision mô hình và tokenizer, adapter, cấu hình lượng tử hóa, prompt, seed, phiên bản thư viện, cấu hình máy và mã băm dữ liệu. Nếu dùng API được phép, ghi số token và chi phí. Mặc định xử lý dữ liệu trong môi trường nội bộ.

### Đánh giá và ablation

Khi có train, giữ cùng một phép chia cho mọi cấu hình. Gom bài trùng hoặc gần trùng vào cùng nhóm. Nếu đủ đề, dành riêng một đề để đo khả năng xử lý đề mới. Không dùng public làm train hay chọn ngưỡng theo từng bài public. Với 32 bài mẫu chỉ kiểm tra chức năng, không dùng kết quả đó để khẳng định mô hình tốt nhất.

| Lần chạy | Thay đổi cần đo | So sánh chính |
|---|---|---|
| A0 | Mô hình nền, zero-shot, đề và mã, có quy tắc chấm bắt buộc | Mốc ban đầu |
| A1 | Thêm kết quả kiểm thử và phân tích tĩnh | A1 với A0 |
| A2 | Thêm ví dụ truy xuất từ train | A2 với A1 |
| B1 | Fine-tune mô hình nền, giữ đầu vào và kiểm thử như A1 | B1 với A1 |
| B2 | Thử ngưỡng theo nhãn cho Task 2, kiểm tra mức cho Task 3, bật riêng từng thay đổi | Từng biến thể với B1 |

Báo cáo theo loại đề và từng đề. Task 1 dùng QWK, MAE và exact-match sáu chiều. Task 2 dùng macro-F1 trên danh sách 10 nhãn cố định và micro-F1. Task 3 đo tỷ lệ vượt mức, độ đúng nhãn và độ phù hợp của nhận xét với phản hồi tham chiếu trên validation. Các chỉ số tự tính cho Task 3 chỉ là ước lượng cho đến khi có bộ chấm chính thức. Ghi thêm thời gian mỗi bài, VRAM và số lần phải sinh lại JSON.

## 6. Tạo file nộp và kiểm tra trước khi gửi

Mỗi lần nộp xuất một mảng JSON cho task được chọn. Có thể lưu riêng `runs/<run_id>/task1/predictions.json`, tương tự cho Task 2 và 3. Ví dụ dưới đây dùng **ID giả và điểm minh họa** để kiểm tra cấu trúc Task 1.

```json
[
  {
    "sample_id": "DEMO-001",
    "output": {
      "rubric": {
        "compilable": 1,
        "io_format": 1,
        "logic": 2,
        "edge_case": 1,
        "complexity": 1,
        "code_quality": 1
      },
      "total_score": 7
    }
  }
]
```

Ví dụ riêng cho phần `output` của Task 2 là `{"taxonomy_error":["Lỗi logic"]}`. Với Task 3 Level 2 có thể dùng `{"taxonomy_error":["Lỗi logic"],"feedback":"Bước sắp xếp đã làm mất thứ tự xuất hiện ban đầu."}`. Hai cấu trúc này dựa trên `output_fields` của bộ public. Đối chiếu thêm với mẫu nộp chính thức từng task khi được phát.

- [ ] Đọc lại file UTF-8 bằng trình phân tích JSON. Mỗi phần tử có `sample_id` và `output`. Không bọc mảng trong `samples`, không thêm log hay Markdown.
- [ ] Tập ID bằng đúng tập ID đầu vào, không thiếu, dư hoặc trùng. Public hiện tại cần 328 phần tử mỗi task. Private lấy số lượng từ file tương ứng.
- [ ] Task 1 có đúng sáu khóa rubric, số hữu hạn trong miền, tổng đúng và không vi phạm tiên quyết.
- [ ] Task 2–3 chỉ chứa nhãn hợp lệ, không lặp. Task 3 có phản hồi tiếng Việt không rỗng và đúng mức yêu cầu.
- [ ] File dưới 200 MB. Chạy trình kiểm tra chính thức khi có. Đề giới hạn 2 lượt/ngày/nhóm, file lỗi vẫn mất lượt và bảng lấy lần nộp mới nhất.

## 7. Kế hoạch 8 tuần

| Tuần | Việc cần hoàn thành | Tiêu chí kiểm tra |
|---|---|---|
| 1 | Bộ đọc dữ liệu, thống kê, kiểm tra JSON Task 1 | Đọc đủ 32 và 328 ID, phát hiện file trống, tổng điểm sai và ID trùng |
| 2 | Zero-shot Task 1, tạo đáp án đối chiếu cho ba đề một câu | Chạy tự động, có nhật ký lỗi và thời gian mỗi bài |
| 3 | Kiểm thử ba đề nhiều câu và chính sách P1 | Ca giả lập P1 sai không được cộng P2–P4 |
| 4 | Task 2 và 3, kiểm tra rò rỉ dữ liệu, chuẩn hóa train khi nhận được | Chạy được Task 3 khi không có nhãn thật |
| 5 | Chạy A0–A2 và thử QLoRA | Cùng tập validation, đo bộ nhớ và lưu cấu hình |
| 6 | Fine-tune, thử nghiệm B1–B2, phân tích lỗi | Có bảng so sánh và phân tích nhãn hiếm, P1, phản hồi vượt mức |
| 7 | Chốt cấu hình, kiểm tra tái lập và file nộp public | Chạy lại bằng một lệnh, kiểm tra đủ ID và đối chiếu kết quả |
| 8 | Chạy private khi được cấp, hoàn thiện báo cáo và diễn tập | Đủ sản phẩm, có bảng đóng góp xác nhận bởi cả nhóm |

Nếu train chưa được phát đúng kế hoạch, tiếp tục kiểm thử bằng dữ liệu tự tạo và hoàn thiện prompting. Ghi rõ giới hạn của thí nghiệm, không gán nhãn thủ công cho public hay private.

**Sản phẩm cuối kỳ** gồm repository riêng tư có hướng dẫn và lệnh tái lập, báo cáo 10–15 trang, model card, slide cho 15 phút trình bày và 10 phút hỏi đáp, bảng đóng góp và `predictions.json` cho private. Ghi công cụ AI đã dùng và mục đích ở cuối báo cáo. Không phát tán bài làm, tìm danh tính sinh viên hay chia sẻ dự đoán giữa các nhóm.

## Phụ lục — Kiểm tra lại số liệu bằng Python

Chạy đoạn sau với Python 3 từ thư mục chứa `debai.md`. Đoạn mã chỉ đọc dữ liệu, không biên dịch hay thực thi bài làm.

```python
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

base = Path("public-test-cham-diem-phan-hoi-2-files")
for name in ("sample_dataset", "public_test_release"):
    root = base / name / name
    tables = []
    for task in ("task1_grading", "task2_error_taxonomy", "task3_feedback"):
        data = json.loads((root / f"{task}.json").read_text(encoding="utf-8-sig"))
        rows = {r["sample_id"]: r for r in data["samples"]}
        assert len(rows) == len(data["samples"]) == data["n_samples"]
        tables.append(rows)
    a, b, c = tables
    assert a.keys() == b.keys() == c.keys()
    assert all(a[k]["input"] == b[k]["input"] for k in a)
    inputs = [r["input"] for r in a.values()]
    files = [root / x["code_file"] for x in inputs]
    assert set(files) == set(root.rglob("*.cpp"))
    print(name, len(a), Counter(x["exam_id"] for x in inputs))
    print("Empty files", sum(f.stat().st_size == 0 for f in files))
    print("Distinct code", len({sha256(f.read_bytes()).digest() for f in files}))
    print("Missing signals", sum(x["compile_log"] == "" and
                                 x["test_report"] is None for x in inputs))
    print("Levels", Counter(r["input"]["target_feedback_level"] for r in c.values()))
    if name == "sample_dataset":
        scores = [r["output"] for r in a.values()]
        assert all(sum(y["rubric"].values()) == y["total_score"] for y in scores)
        print("Scores", Counter(y["total_score"] for y in scores))
        print("Edge < 2", sum(y["rubric"]["edge_case"] < 2 for y in scores))
        print("Compile = 0", sum(y["rubric"]["compilable"] == 0 for y in scores))
        print("Labels", Counter(t for r in b.values() for t in r["output"]["taxonomy_error"]))
        assert all(set(c[k]["input"]["taxonomy_error"]) ==
                   set(b[k]["output"]["taxonomy_error"]) for k in b)
    else:
        assert all("taxonomy_error" not in r["input"] for r in c.values())
        assert all("output" not in r for table in tables for r in table.values())
```
