# Hướng giải đồ án chấm điểm và phản hồi bài lập trình C++

**Ưu tiên làm Task 1 trước.** Xây một quy trình đọc đề, phân tích mã và kiểm tra kết quả dùng chung cho cả ba task. Với đề một câu, đối chiếu chương trình với các ca kiểm thử tự xây từ đề. Với đề nhiều câu, kiểm tra P1 trước khi tính điểm các câu phụ thuộc. Dùng LLM để đánh giá những phần khó suy ra từ kết quả chạy, như nguyên nhân sai, mức độ hoàn thành và chất lượng mã.

Nhóm nên so sánh **prompting** và **fine-tune mô hình open-weight bằng QLoRA** trên cùng tập đánh giá. Hiện có thể làm ngay bộ đọc dữ liệu, kiểm tra định dạng, bộ kiểm thử và bản prompting đầu tiên. Tập 32 bài chỉ đủ để kiểm tra quy trình và phát hiện vấn đề ban đầu. Cần tập train chính thức để huấn luyện và đánh giá khả năng tổng quát hóa.

**Bắt đầu ở [mục 7](#7-chạy-nhanh-kiểm-thử-từng-bước-và-quyết-định-đổi-hướng)** để chạy thử ngay. [Mục 8](#8-kết-quả-chạy-thử-cục-bộ) ghi kết quả quan sát trên bộ mẫu. Chưa có điểm leaderboard hoặc kết quả fine-tune.

## 1. Dữ liệu thực tế trong thư mục

Đã đối chiếu [đề bài](../../data/debai.md), mẫu nộp Task 1 và Task 3, README bộ mẫu, các JSON, đường dẫn tới 360 file C++ và hai CSV. Trong `data/public-test-cham-diem-phan-hoi-2-files/`, hai ZIP con có SHA-256 khớp với `metadata.txt` trong cùng thư mục. Gói `data/t3-feedback/` có bảng mã băm riêng tại `data/t3-feedback/metadata.txt`, xem mục 1.1.

| Thư mục tính từ `data/public-test-cham-diem-phan-hoi-2-files/` | Số đề | Số bài duy nhất theo ID | Vai trò |
|---|---:|---:|---|
| `sample_dataset/sample_dataset/` | 2 | 32 | Có nhãn. EX01 có 15 bài, EX02 có 17 bài. README xác định đây là bộ minh họa. |
| `public_test_release/public_test_release/` | 6 | 328 | Không có `output`. Dùng để chạy suy luận và tạo file nộp public. |

Trong mỗi bộ, ba file task dùng chung tập `sample_id`. Mỗi đường dẫn `input.code_file` đều tồn tại và đọc được bằng UTF-8. Mỗi bài có thể xuất hiện ở cả ba task nên cần chia tập theo bài trước khi tạo ví dụ huấn luyện.

| File | Cách sử dụng |
|---|---|
| `exams.json` | Lập bảng tra từ `exams[]` theo `exam_id`. Lấy `statement`, `problems`, `grading_policy`, `exam_type` và `data_file` nếu có. |
| `label_space.json` | Đọc tên và miền điểm của 6 chiều, 10 nhãn lỗi và quy định 4 mức phản hồi. Hai bộ có cùng nội dung sau khi đọc JSON. |
| `task1_grading.json`, `task2_error_taxonomy.json`, `task3_feedback.json` | Đọc mảng `samples`. Ghép bằng `sample_id`, kiểm tra cùng đề và cùng file mã. |
| `submissions/` | Đọc đường dẫn tương đối từ thư mục chứa JSON. Phân biệt file trống với lỗi đọc file. |
| `data_files/` | Chỉ thấy ở bộ public. Hai CSV, mỗi file có 20 bản ghi ngoài dòng tiêu đề. Chọn theo `exam.data_file`. |

**Chưa tìm thấy** tập train chính thức, tập private hoặc script kiểm tra định dạng của ban tổ chức trong các file hiện có. File mẫu trong `data/` chỉ có một phần tử minh họa cấu trúc. Các số 0 trong đó không phải nhãn của bài public.

### 1.1. Gói bổ sung `data/t3-feedback/`

**Có 700 yêu cầu phản hồi, trong đó 328 yêu cầu có bài làm trong bộ public hiện tại.** File `task3_requested_levels.json` là một mảng gồm 700 `sample_id` khác nhau thuộc 13 mã đề. Mỗi phần tử chỉ có `sample_id` và số nguyên `requested_level`. File này không chứa mã C++, điểm, nhãn lỗi hay nhận xét của giảng viên.

| Phạm vi | Số mã đề | Level 1 | Level 2 | Level 3 | Level 4 | Tổng ID |
|---|---:|---:|---:|---:|---:|---:|
| Có trong public | 6 | 115 | 163 | 50 | 0 | 328 |
| Chỉ có trong bảng yêu cầu | 7 | 62 | 213 | 97 | 0 | 372 |
| Toàn bộ bảng yêu cầu | 13 | 177 | 376 | 147 | 0 | 700 |

Đối chiếu theo `sample_id`, cả **328/328** mức số đều khớp với `input.target_feedback_level` trong `task3_feedback.json` public. Ví dụ, số `2` tương ứng `Level 2 - Chẩn đoán` trong `label_space.json`. Bảng này không chứa 32 ID của bộ mẫu.

**Cách xác định phạm vi nộp.** Khi chạy trên public hiện có, tạo đầu ra cho 328 ID trong file task. Không tự tạo nhận xét cho 372 ID còn lại. Chưa có căn cứ xác nhận đó là tập private. Nếu hệ thống nộp yêu cầu đủ 700 ID, cần có thêm đề và mã nguồn cho 372 ID trước khi tạo file hoàn chỉnh. Khi nhận bộ mới, ghép lại bằng ID và xác định số bài theo bộ đầu vào đó.

**Kiểm tra nguồn dữ liệu.** Hai JSON trên máy khớp từng byte với file trong `public-test-cham-diem-phan-hoi-2-files (1).zip`, nhưng SHA-256 của cả hai khác giá trị ghi trong `metadata.txt` trong `data/t3-feedback/`. Với mẫu nộp, định dạng lại JSON bằng UTF-8, thụt 2 khoảng trắng và thêm ký tự xuống dòng cuối file cho mã băm khớp. Với bảng 700 mức, nguyên nhân vẫn chưa rõ. Giữ nguyên bản tải về và đối chiếu lại khi có bản phát hành mới. Việc khớp 328 ID chỉ xác nhận phần giao với public.

## 2. Các phát hiện ảnh hưởng trực tiếp đến cách giải

| Quan sát đã kiểm tra | Hệ quả và cách xử lý |
|---|---|
| Cả 32 bài mẫu và 328 bài public ở Task 1, 2 đều có `compile_log = ""` và `test_report = null`. README mô tả 8 test cho EX02 nhưng cả 17 bài EX02 đều thiếu báo cáo. | Đánh dấu là thiếu dữ liệu. Nếu suy ra log rỗng nghĩa là biên dịch được, sẽ sai 6/32 bài mẫu. Tách kết quả tự đo khỏi trường gốc. |
| Task 3 mẫu cho sẵn `input.taxonomy_error`, trùng tập nhãn Task 2 ở 32/32 bài. Task 3 public không có trường này và yêu cầu cả `taxonomy_error` lẫn `feedback` ở đầu ra. | Theo định dạng `task3_feedback.json` của public và đề bài. Loại nhãn thật khỏi đầu vào. Khi thử trên mẫu, dùng nhãn Task 2 làm đích đối chiếu. |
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

**Ưu tiên kiểm thử theo mức.** Level 1–2 chiếm 553/700 yêu cầu (79%). Trong 372 ID bổ sung, Level 3 chiếm 97/372 (26,1%), cao hơn 50/328 (15,2%) ở public. Sau khi kiểm tra việc giữ kín lời giải ở hai mức đầu, cần thử riêng Level 3 để tránh phản hồi chỉ dừng ở chẩn đoán. Không dùng mức yêu cầu để suy ra sinh viên làm đúng hay sai.

**Phép thử kiểm soát mức.** Trên một bài tự tạo có lỗi đã biết, giữ nguyên đề, mã và kết quả chẩn đoán. Lần lượt yêu cầu Level 1, 2 và 3. Kiểm tra nhãn không đổi, Level 1 không chỉ vị trí, Level 2 thêm nguyên nhân, Level 3 thêm hướng sửa. Nếu nhãn thay đổi theo mức, tách bước chẩn đoán ra trước khi sinh lời nhận xét. Nếu Level 2 vẫn tiết lộ cách sửa, kiểm tra cả câu hướng dẫn bằng lời dù không có mã C++.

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

Mỗi lần nộp xuất một mảng JSON cho task được chọn. Có thể lưu riêng `results/runs/<run_id>/task1/predictions.json`, tương tự cho Task 2 và 3. Ví dụ dưới đây dùng **ID giả và điểm minh họa** để kiểm tra cấu trúc Task 1.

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

Ví dụ riêng cho phần `output` của Task 2 là `{"taxonomy_error":["Lỗi logic"]}`, theo `output_fields` của public.

**Task 3.** Đã đối chiếu với `data/t3-feedback/sample_submission_task3.json`. File mẫu chỉ có một phần tử minh họa định dạng. Không coi nhãn và câu gợi ý trong mẫu là đáp án chuẩn. Mức yêu cầu chỉ dùng lúc sinh phản hồi. Không gửi `requested_level` hoặc `target_feedback_level` trong file nộp. Ví dụ Level 2 dưới đây dùng ID tự tạo.

```json
[
  {
    "sample_id": "DEMO-002",
    "output": {
      "taxonomy_error": ["Lỗi logic"],
      "feedback": "Ở bước loại trùng, thao tác sắp xếp đã làm mất thứ tự xuất hiện ban đầu."
    }
  }
]
```

- [ ] Đọc lại file UTF-8 bằng trình phân tích JSON. Mỗi phần tử có `sample_id` và `output`. Không bọc mảng trong `samples`, không thêm log hay Markdown.
- [ ] Tập ID bằng đúng tập ID đầu vào, không thiếu, dư hoặc trùng. Public hiện tại cần 328 phần tử mỗi task. Private lấy số lượng từ file tương ứng.
- [ ] Task 1 có đúng sáu khóa rubric, số hữu hạn trong miền, tổng đúng và không vi phạm tiên quyết.
- [ ] Task 2–3 chỉ chứa nhãn hợp lệ, không lặp. Task 3 có phản hồi tiếng Việt không rỗng và đúng mức yêu cầu.
- [ ] File dưới 200 MB. Chạy trình kiểm tra chính thức khi có. Đề giới hạn 2 lượt/ngày/nhóm, file lỗi vẫn mất lượt và bảng lấy lần nộp mới nhất.

## 7. Chạy nhanh, kiểm thử từng bước và quyết định đổi hướng

**Mục tiêu của lượt đầu là tìm lỗi sớm.** Dừng ngay khi một bước sai. Chỉ mở rộng từ 2 lên 8 rồi 32 bài sau khi đã xác định đầu ra hợp lệ. Thời gian bên dưới là ước lượng cho máy đã có Python, Ollama và mô hình. Việc nhận train, fine-tune và chấm private phụ thuộc dữ liệu và tài nguyên thực tế.

### Bước 1 — Kiểm tra đầu vào và bộ đo (khoảng 1 phút)

Trong PowerShell, đứng tại thư mục gốc dự án. Nếu vừa clone, giải nén bộ dữ liệu được cấp riêng theo cấu trúc mục 1. Các file dữ liệu và thư mục `results/runs/` được loại khỏi Git.

```powershell
$env:PYTHONUTF8 = "1"
$public = ".\data\public-test-cham-diem-phan-hoi-2-files\public_test_release\public_test_release"
py -3.12 -m unittest -v
py -3.12 -m src.quickcheck audit
py -3.12 -m src.quickcheck audit --data $public
```

**Qua bước này khi** các kiểm thử đạt, mẫu có 32 ID và 0 file trống, public có 328 ID và 2 file trống. Nếu sai đường dẫn, chọn thư mục chứa trực tiếp `exams.json` và ba file task. Nếu sai ID hoặc thiếu file, kiểm tra lại bản giải nén trước khi chạy mô hình.

Nếu đã giải nén gói Task 3 trong `data/`, chạy thêm hai lệnh kiểm tra sau.

```powershell
$levels = ".\data\t3-feedback\task3_requested_levels.json"
py -3.12 -m src.quickcheck audit --data $public --levels $levels
Get-FileHash -Algorithm SHA256 -Path .\data\t3-feedback\*.json | Format-List Path,Hash
```

Kỳ vọng `requested = 700`, `matched = 328`, `extra = 372`. Lệnh `audit` kiểm tra nội dung theo ID. Lệnh `Get-FileHash` dùng để đối chiếu riêng với `metadata.txt` như mục 1.1. Tùy chọn `--levels` cũng dùng được với `run --task 3` và `check --task 3` trên public. Công cụ dừng nếu ID bị trùng, thiếu mức cho bài đang xét, mức ngoài miền hoặc hai nguồn mâu thuẫn. Các ID dư chỉ được đếm. Không dùng bảng này với 32 bài mẫu.

### Bước 2 — Chạy một bài mỗi đề (khoảng 1–3 phút)

Dùng Ollama cục bộ. Nếu dịch vụ chưa chạy, mở PowerShell thứ hai và chạy `ollama serve`. Cổng mặc định là 11434. Lệnh `run` chỉ gửi yêu cầu tới 127.0.0.1 và dùng `mistral:latest` có sẵn trên máy. Dùng `--port 11435` nếu chọn cổng khác tương ứng. Không gửi dữ liệu lớp lên dịch vụ bên ngoài.

```powershell
ollama list
$run = "results/runs/" + (Get-Date -Format "yyyyMMdd-HHmmss")
py -3.12 -m src.quickcheck run --task 1 --per-exam 1 --file "$run/smoke1.json"
py -3.12 -m src.quickcheck check --task 1 --per-exam 1 --file "$run/smoke1.json"
```

Kỳ vọng hai lần đều in `Valid rows 2 subset only`. Thử bỏ `--per-exam 1` khi chạy lại **check**. Công cụ phải từ chối file thiếu ID với thông báo `Wrong row count`. Đây là ca kiểm thử âm, không gửi file này lên bảng xếp hạng. Nếu lỗi kết nối, kiểm tra cổng. Nếu thiếu mô hình, chuẩn bị đúng bản local. Nếu báo `context limit`, rút gọn đề và chia theo hàm, giữ P1 và quy tắc chấm. Không bỏ bài dài khỏi tập đánh giá.

### Bước 3 — So sánh hai cách hỏi Task 1 trên cùng 8 bài (khoảng 2–5 phút)

```powershell
py -3.12 -m src.quickcheck run --task 1 --variant base --per-exam 4 --file "$run/base8.json"
py -3.12 -m src.quickcheck run --task 1 --variant checklist --per-exam 4 --file "$run/list8.json"
```

`base` là A0. `checklist` thêm lời nhắc kiểm tra theo loại đề. Biến thể này chưa chạy C++ và chưa phải A1 ở mục 5. Hai lệnh lấy bốn ID đầu mỗi đề theo thứ tự file, dùng seed 42 và nhiệt độ 0. Giữ nguyên dữ liệu, digest, máy và tham số khi so sánh. Chạy lại với tên file mới để tránh ghi đè. Dùng `check` với cùng `--per-exam` để đọc kết quả cũ mà không gọi lại mô hình.

So QWK trước, rồi MAE, số bài có sai số từ 3 điểm và số lần đúng từng chiều. `qwk = None` nghĩa là mẫu không đủ biến thiên để tính chỉ số đó. Nếu tổng đúng nhưng thành phần sai, kiểm tra từng chiều. Nếu chỉ một loại đề cải thiện, thử tách prompt cho hai loại. Không chọn cấu hình cuối dựa trên 8 bài.

### Bước 4 — Kiểm tra Task 2 và 3 trước khi tăng số lượng

```powershell
py -3.12 -m src.quickcheck run --task 2 --per-exam 1 --file "$run/smoke2.json"
py -3.12 -m src.quickcheck run --task 3 --per-exam 1 --file "$run/smoke3.json"
```

Task 2 kiểm tra danh sách rỗng, trùng, sai tên nhãn và macro/micro-F1. Quy ước cục bộ cho F1 là 0 nếu cả nhãn thật và dự đoán không có phần tử dương. Vì vậy macro-F1 trên hai bài có thể thấp ngay cả khi khớp hoàn toàn. Task 3 trong công cụ này tự đoán lỗi và sinh phản hồi trong **cùng một lần gọi**, chưa dùng chuỗi hai bước ở mục 4. Ở Level 1, chương trình thay văn bản tự do bằng một trong hai câu mẫu tùy việc có dự đoán lỗi hay không. Ở Level 2, chương trình giữ tên hàm dưới dạng văn bản thường. F1 ở đây chỉ đo nhãn. Cảnh báo mã ở Level 1–2 dùng biểu thức chính quy, có thể bỏ sót lời giải bằng văn xuôi.

Trên **bộ mẫu có nhãn**, đọc đối chiếu một số phản hồi với định nghĩa từng mức. Thử phản hồi giả định có câu lệnh C++ ở Level 2, gợi ý sửa ở Level 2 và nêu nguyên nhân ở Level 1. Cả ba phải bị từ chối khi hoàn thiện bộ kiểm tra mức. Trên public và private, toàn bộ xử lý phải tự động.

### Bước 5 — Mở rộng khi đã có lý do

Chạy 32 bài mẫu với biến thể được giữ lại. Ví dụ dùng `checklist` theo kết quả mục 8. Đổi về `base` nếu biến thể mới không cải thiện trên tập lớn hơn. Có thể ước lượng thời gian bằng số giây mỗi bài sau khi máy đã nạp mô hình nhân với số bài còn lại, tính riêng từng loại đề.

```powershell
py -3.12 -m src.quickcheck run --task 1 --variant checklist --file "$run/checklist32.json"
py -3.12 -m src.quickcheck check --task 1 --file "$run/checklist32.json"
```

Không có `--per-exam` nghĩa là chạy hết tập được chọn. Với tập train chính thức, tách validation trước, giữ cố định danh sách ID và dùng cùng bộ đo trên cả hai mô hình. Lưu mỗi thí nghiệm một dòng gồm phiên bản, thay đổi duy nhất, tập đánh giá, metric chính, lỗi lớn, thời gian và quyết định. Chỉ dùng 32 bài mẫu để nhận diện lỗi và ước lượng chi phí.

| Tín hiệu quan sát | Thay đổi tiếp theo | Điều kiện giữ hoặc quay lại |
|---|---|---|
| Lỗi JSON, thiếu bài, sai tổng hoặc rò nhãn | Sửa đầu vào, giới hạn cấu trúc đầu ra, chạy lại kiểm thử âm | Phải qua 100% kiểm tra cấu trúc trước khi so chất lượng |
| Task 1 sai lớn chủ yếu ở đề nhiều câu | Thử tách kiểm tra P1 thành bước riêng. Dùng ca tự tạo P1 sai/P2 đúng, P1 đúng/P2 trống, P1 chưa rõ | Giữ nếu đúng tiên quyết, QWK tăng và lỗi lớn giảm trên validation. Khi chưa rõ P1, không tự chặn |
| Task 1 sai chủ yếu ở đề một câu | Thêm kiểm thử cách ly theo mục 3.2 cho nhóm sai nhiều nhất | So với A0 trên cùng ID. Nếu QWK ngang nhau, ưu tiên MAE thấp rồi thời gian ngắn hơn |
| Task 2 micro-F1 khá nhưng macro-F1 thấp | Xem số mẫu dương và recall từng nhãn. Thử ví dụ train cho nhãn hiếm, sau đó mới thử chỉnh ngưỡng | Giữ nếu macro-F1 trên validation tăng qua các lần chia tập. Bỏ thay đổi nếu chỉ cải thiện trên ví dụ đã dùng để chỉnh |
| Task 3 vượt mức hoặc sai tiếng Việt | Tách chẩn đoán và diễn đạt, dùng mẫu câu theo mức, kiểm tra rồi sinh lại | Loại cấu hình làm lộ lời giải Level 1–2 trên bộ kiểm thử. Trong số còn lại, chọn chẩn đoán tốt hơn |
| Hai thay đổi liên tiếp không cải thiện | Quay về cấu hình tốt nhất đã lưu. Chuyển sang nguồn bằng chứng khác hoặc fine-tune thay vì tiếp tục sửa prompt | Đây là quy ước tiết kiệm thời gian của nhóm. Khi chênh lệch nhỏ, kiểm tra lại trên fold khác trước khi chọn |
| Fine-tune thiếu VRAM hoặc thua prompting | Thử 10 bước với batch 1, giảm độ dài, chia theo hàm. Nếu vẫn thiếu, dùng mô hình nhỏ hơn | Hoàn thành và báo cáo cả hai hướng theo đề. Có thể chọn prompting để nộp nếu tốt hơn |

### Bước 6 — Chốt cấu hình và kiểm tra file nộp

Khi có train, triển khai hướng B song song với việc cải thiện A nếu nhóm có đủ người. Thử một lượt huấn luyện ngắn trước, kiểm tra loss hữu hạn, lưu và nạp lại adapter, rồi mới chạy dài. Chọn theo validation riêng cho từng task. Dùng một tập giữ lại chưa tham gia chỉnh prompt để xác nhận lựa chọn. Không có bằng chứng rằng một cấu hình luôn tốt nhất trên private.

Kiểm tra **file đầy đủ** do hệ thống cuối tạo ra bằng lệnh dưới. Đặt file ở đường dẫn tương ứng hoặc sửa `--file`. Không dùng tùy chọn giới hạn số bài.

```powershell
py -3.12 -m src.quickcheck check --task 1 --data $public --file "$run/task1/predictions.json"
py -3.12 -m src.quickcheck check --task 2 --data $public --file "$run/task2/predictions.json"
py -3.12 -m src.quickcheck check --task 3 --data $public --file "$run/task3/predictions.json"
```

Kỳ vọng `Valid rows 328 full input` và thông báo không có nhãn. Công cụ không thể xác nhận tính đúng của P1, điểm private hoặc mức phản hồi chỉ từ JSON. Dùng thêm bộ kiểm tra chính thức khi có. Chưa có lý do nộp nếu chỉ qua kiểm tra cấu trúc. Giữ lượt nộp cho cấu hình đã vượt bản trước trên validation.

**Phạm vi đã có.** `quickcheck.py` dùng thư viện chuẩn Python, chạy prompting cục bộ, kiểm tra định dạng và đo sơ bộ. Bộ chạy C++ cách ly, truy xuất ví dụ train, chặn điểm tiên quyết bằng mã, đánh giá ngữ nghĩa phản hồi, fine-tune và lệnh tái lập toàn hệ thống là các phần cần triển khai tiếp. Không đưa dữ liệu sinh viên, dự đoán, log hoặc trọng số đã học lên Git.

**Sản phẩm cuối kỳ** gồm repository riêng tư có hướng dẫn và lệnh tái lập, báo cáo 10–15 trang, model card, slide cho 15 phút trình bày và 10 phút hỏi đáp, bảng đóng góp và `predictions.json` cho private. Ghi công cụ AI đã dùng và mục đích ở cuối báo cáo. Không phát tán bài làm, tìm danh tính sinh viên hay chia sẻ dự đoán giữa các nhóm.

## 8. Kết quả chạy thử cục bộ

Ngày 16/12/2026, dùng Python 3.12, Ollama 0.6.5, RTX 2060 6 GiB, `mistral:latest` có digest `f974a74358d62a017b37c6f424fcdf2744ca02926c4f952513ddf474b2fa5091`. Nhiệt độ 0, seed 42, cửa sổ 4.096 token, tối đa 512 token sinh. Dữ liệu và file dự đoán nằm ngoài Git. Không có lượt nộp leaderboard nào trong phép thử.

| Task 1 trên cùng 8 bài | QWK | MAE | Số bài lệch ≥ 3 điểm | QWK một câu | QWK nhiều câu |
|---|---:|---:|---:|---:|---:|
| `base` | 0,7128 | 1,50 | 1 | 0,1818 | 0,9841 |
| `checklist` | 0,8351 | 1,25 | 1 | 0,5455 | 0,9841 |

**Quyết định tạm thời.** Dùng `checklist` cho lượt 32 bài ở bước 5. Toàn bộ cải thiện MAE đến từ một bài EX02 giảm sai số từ 7 xuống 5 điểm. Cả hai biến thể đều đánh giá sai khả năng biên dịch ở bài này. Hơn nữa, số dự đoán đúng `complexity` giảm từ 6 xuống 5 và `code_quality` giảm từ 8 xuống 7. Vì vậy ưu tiên thử bổ sung tín hiệu biên dịch trong môi trường cách ly trước khi chỉnh thêm prompt. Bốn bài mỗi đề và thứ tự lấy cố định chưa đủ để kết luận biến thể nào tốt nhất.

**Task 2 và 3 chỉ thử hai bài mỗi task.** Ban đầu mô hình liệt kê quá nhiều lỗi và một lần sinh Task 3 chạm giới hạn. Khi chuyển sang xét đúng/sai riêng cho từng nhãn, micro-F1 Task 2 tăng từ 0,20 lên 0,50 và macro-F1 từ 0,0667 lên 0,10. Task 3 hoàn thành cả hai bài, micro-F1 nhãn đạt 0,2857. Một phản hồi Level 1 đã nêu nguyên nhân cụ thể nên công cụ hiện dùng câu mẫu ở mức này. Chạy lại không còn cảnh báo cú pháp trên hai bài, nhưng vẫn có chẩn đoán sai. Chưa thể suy ra điểm sư phạm từ kết quả này.

**Ưu tiên tiếp theo.** So sánh hai cách sinh Task 3 trên cùng tập có nhãn. Một cách sinh cả lỗi và phản hồi cùng lúc như hiện tại. Cách còn lại dùng dự đoán Task 2 rồi mới diễn đạt. Giữ cách thứ hai nếu chẩn đoán chính xác hơn và tỷ lệ vượt mức không tăng. Nếu cả hai gán nhiều lỗi thừa, kiểm tra từng nhãn với bằng chứng từ mã trước khi sinh nhận xét.

## Phụ lục — Kiểm tra lại số liệu bằng Python

Chạy đoạn sau với Python 3 từ thư mục gốc dự án. Đoạn mã chỉ đọc dữ liệu, không biên dịch hay thực thi bài làm.

```python
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

base = Path("data/public-test-cham-diem-phan-hoi-2-files")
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
