# Phản biện phương pháp của Codex và Claude

Rà soát ngày 17/12/2026. Mỗi nhận định đều đã chạy lại trên mã và cache hiện có. Số liệu chi tiết nằm trong [báo cáo thực nghiệm v5](BAO_CAO_THUC_NGHIEM_V5.md). Điểm leaderboard chỉ lấy các mốc do người dùng xác nhận: Task 1 0,8892, Task 2 0,3125 / 0,3292 / 0,3484, Task 3 v1 0,4756. Việc đang đứng hạng 1 không được dùng làm bằng chứng, vì chưa có nhóm khác nộp.

## 1. Kiểm chứng các nhận định của Codex về v4 (commit `758de89`)

### 1.1. Bỏ cứng nhãn "Lỗi edge case": Codex đúng, v4 đã sai lập luận

- **32 mẫu không đại diện cho 328 bài public.** Mẫu chỉ có 2 dạng đề, trong khi 4 dạng còn lại chiếm 72,9% public. Không có bằng chứng nào cho thấy public không có nhãn edge case. Mẫu chỉ cho thấy giảng viên **ít dùng** nhãn này: 0/32 bài có nhãn, dù 22/32 bài bị trừ điểm `edge_case` (đã kiểm lại).
- **Về toán học:** F1 của nhãn edge case là 2TP/(2TP+FP+FN). Nếu bỏ mọi dự đoán thì TP = 0, nên F1 = 0. Với Macro-F1 cố định trên 10 nhãn và `zero_division=0` (mặc định của scikit-learn, đã đối chiếu bằng test), việc bỏ nhãn **không bao giờ làm tăng** F1 của nhãn đó và chỉ có thể làm giảm. Việc này chỉ có lợi khi script chấm bỏ qua nhãn vắng, khi dùng `zero_division=1`, hoặc với Micro-F1 (bớt FP). Kiểm tra trên mẫu: dự đoán hoàn hảo chỉ đạt 0,9 với `zero_division=0` và 1,0 với `zero_division=1`.
- **Rủi ro trên private:** nếu tập này có nhãn edge case thì v4 chắc chắn có F1 = 0 cho nhãn đó, tức mất tới 0,1 Macro-F1 so với một hệ có bắt được vài trường hợp.
- **Vì sao `v3_func_rule` có cùng điểm mẫu với v4 đầy đủ:** trên mẫu, cả nhãn thật lẫn v3 đều không có edge case nào. Vì vậy thay đổi (a) **không đo được** trên mẫu. Số 0,7634 hoàn toàn đến từ thay đổi (b).
- **Quyết định v5:** Task 2 giữ dự đoán edge case như v3 (13 bài). Xác suất của mô hình học cho nhãn này bằng 0 vì dữ liệu tổng hợp không có ví dụ dương, nên nhãn chỉ xuất hiện khi luật có bằng chứng. Task 3 bỏ nhãn này, vì Task 3 chấm từng bài: một nhãn gần như không bao giờ được giảng viên dùng thì gây hại nhiều hơn lợi. Hai metric khác nhau nên dùng hai quy tắc quyết định khác nhau.

### 1.2. "P1 đúng" khi dữ liệu chưa đúng: Codex đúng

Đã kiểm lại trên `runs/v4/task3`. Có **11** bài ghi "P1 đúng" dù kiểm tra trường chi tiết dưới 100%, trong đó **7** bài có tên trường cụ thể không khớp (năm mất, năm sinh, danh sách trận, danh sách tướng). Thêm **3** bài có kết quả P1 phụ thuộc giá trị ban đầu của tham số `n`. Ngoài ra có 2 bài chỉ ghi "P1 đúng." trong khi vẫn có nhãn lỗi.

Task 3 v4 phân tầng câu nhận xét theo đúng phần đã kiểm được:
- Chưa cài đặt.
- Không gọi được theo giao diện, nên chưa đủ bằng chứng để kết luận.
- Sai: nêu số bản ghi, tên hoặc thứ tự.
- Đọc đủ bản ghi, đúng tên và thứ tự, nhưng trường X chưa khớp.
- Cấu trúc khác khai báo nên chưa kiểm được các trường.
- Phụ thuộc giá trị ban đầu của `n`.
- "P1 đúng trên các tệp thử", chỉ khi mọi probe đều đạt.

Sau khi sửa, chỉ còn 9 bài bắt đầu bằng "P1 đúng" (trước đây là 22), và đều qua mọi kiểm tra.

### 1.3. Nhãn rỗng nhưng còn câu chưa làm: Codex đúng

Hai bài Class01-Test2-S03 và S33 có nhãn rỗng, trong khi phản hồi ghi "P4 chưa làm". Theo đề, nhãn rỗng nghĩa là "bài không mắc lỗi nào", nên hai bài này không nhất quán. Trên mẫu, giảng viên gán "Lỗi logic" cho bài chưa hoàn thiện: S210 "Chưa hoàn thiện." được gán logic, S217 được gán biên dịch + logic, S101 ("P3 không làm") được gán logic. Giảng viên không dùng "Lỗi hàm" cho trường hợp này. Quy ước v5 là: khi P1 đạt nhưng còn câu P2–P4 chưa làm thì gán Lỗi logic. Quy ước áp dụng cho cả luật, dữ liệu tổng hợp và Task 3. Không thêm nhãn ngoài `label_space.json`. Sau khi sửa, không còn bài nào có nhãn rỗng mà phản hồi lại nêu lỗi.

### 1.4. Rủi ro Level 2: Codex đúng, và regex của chính dự án còn báo sai theo cả hai chiều

Đã chạy bộ kiểm tra nhiều lớp [feedback_audit.py](feedback_audit.py) trên mọi phiên bản Task 3.

| Phiên bản | Bài có vi phạm nghiêm trọng | Chi tiết |
|---|---:|---|
| v3 (`758de89`, của Claude) | 14 | 10 bài Level 2 trích kiểu C++ (`vector<General>`, `Node::Node`, `::value_type`) qua thông báo GCC, 2 bài chỉ ghi "P1 đúng." dù có nhãn, 2 bài mô tả lỗi nhưng nhãn rỗng |
| **v4 (mới)** | **0** | Không còn trích kiểu C++, không còn "did you mean". 61 bài vẫn trích thông báo GCC nhưng đã qua bộ lọc |

Regex không đủ để chứng minh an toàn ngữ nghĩa. Bộ kiểm tra mới tách thành 8 lớp, mỗi lớp nêu lý do khi báo:
- trích mã;
- chỉ dẫn sửa;
- gợi ý sửa của compiler;
- nêu vị trí ở Level 1;
- nêu nguyên nhân ở Level 1;
- khen trong khi có nhãn lỗi;
- nhãn không được nhắc tới;
- con số không có trong bằng chứng.

Thêm vào đó là LLM-judge cục bộ, chỉ để tham khảo.

Khi xây bộ kiểm tra, chính các regex đã báo sai: `++` trùng với chữ "C++11", "nên" theo nghĩa "do đó", "thay vì" khi chỉ đang mô tả hiện tượng, "Em thử tự kiểm tra lại" là lời động viên. Các trường hợp này đã có unit test riêng.

Bài học: khi một bộ lọc chặn văn bản, vẫn phải đọc mẫu bị chặn. Ở lần chạy đầu, có 73 phản hồi bị đẩy về văn bản tối thiểu chỉ vì lỗi regex.

## 2. Phản biện các phương pháp của Codex

| Câu hỏi | Đánh giá có bằng chứng |
|---|---|
| LoRA chỉ ở `layers.23.mlp.down_proj` có đủ khả năng học không? | Không. Biểu diễn được cache trước, nên LoRA chỉ cộng một nhiễu hạng thấp vào đầu ra MLP cuối, rồi đi qua RMSNorm và lớp tuyến tính. Thực nghiệm khớp với nhận định: LoRA (0,179) không tốt hơn chỉ học lớp phân loại (0,192). Bản v5 thử LoRA trên mọi phép chiếu của 24 lớp, xem báo cáo thực nghiệm. |
| 40 bước toàn tập trên 24 bài có overfit không? | Có dấu hiệu rõ. Khoảng 55 nghìn tham số học trên 24 mẫu, nhiều nhãn chỉ có 0–2 ví dụ dương. Logistic 64 tín hiệu đạt 0,267 khi chia 4 phần nhưng chỉ 0,06 khi giữ riêng một dạng đề, tức là học thuộc theo dạng đề. |
| Phần thưởng 85% Macro + 15% Micro có hợp lý không? | Mục tiêu khớp metric, nhưng Macro-F1 tính trên lô 24–32 bài với nhãn có 0–2 mẫu dương thì gần như rời rạc. Một bit đổi có thể làm F1 của nhãn nhảy 0 → 1. Phương sai rất lớn, tín hiệu thưởng thưa. |
| REINFORCE có hợp với multi-label không? | Ít phù hợp. Hành động gồm 10 biến Bernoulli độc lập, phần thưởng ở mức cả tập, nên việc gán công cho từng nhãn yếu. Mốc trung bình leave-one-out chỉ giảm một phần phương sai. Với trọng số nền bị đóng băng, RL không tạo được đặc trưng mới. Kết quả: RL chỉ thắng 1/3 seed và chênh lệch nhỏ hơn độ lệch chuẩn. Điều chỉnh ngưỡng hoặc dùng hàm mất mát cho nhãn lệch (ASL) giải quyết đúng vấn đề hơn. |
| UCB Bandit có phải RL? | Đúng nghĩa thì đó là chọn chiến lược hoặc siêu tham số bằng bandit: 4 hành động, phần thưởng một bước, không có trạng thái. Nên gọi là "tối ưu lựa chọn chiến lược" để không bị bắt lỗi khi bảo vệ. |
| Chuẩn hóa đặc trưng và chia fold có rò rỉ không? | Chuẩn hóa và ngưỡng được học trong từng fold (đã kiểm tra mã), nên không rò rỉ số liệu. Tuy vậy có **rò rỉ thiết kế**: các tín hiệu và luật được tạo sau khi đọc cả 32 nhãn, nên điểm ngoài fold của các đặc trưng này vẫn lạc quan. |
| So sánh luật và fine-tune có công bằng không? | Không. Luật v3/v4 được viết trên chính 32 bài (0,75–0,76 là điểm phát triển), còn mô hình học bị chấm ngoài fold. Đánh giá sạch duy nhất cho luật là trên dữ liệu tổng hợp, nơi luật chưa từng thấy: Macro-F1 trên 10 nhãn là 0,595. Riêng dạng cây chỉ đạt 0,47 và ghép tên 0,54. |
| Mô hình 0.5B có đủ phân tích mã C++ không? | Một mình thì không. Mô hình cần nhận bằng chứng thực thi (biên dịch, ca thử, UBSan) làm đầu vào. Ngay cả Mistral 7B nhận đủ bằng chứng vẫn chỉ đạt 0,08–0,16 khi prompting. |
| Có phương pháp đơn giản hơn mà tổng quát tốt hơn không? | Có. Hồi quy logistic trên đặc trưng bằng chứng không phụ thuộc dạng đề, học từ chương trình C++ tổng hợp có lỗi đã kiểm chứng. Chỉ học từ dữ liệu tổng hợp, chưa thấy nhãn thật nào, đã đạt 0,50 trên 32 bài thật. Khi giữ riêng một dạng đề đạt 0,52, so với 0,06–0,20 của các phương án trước. |

**Các vấn đề khác cả hai AI chưa nêu**
1. Mỗi fold chỉ có 7–9 bài. Nhãn mảng/chuỗi chỉ có 1 bài dương, nên F1 của nhãn này hoàn toàn do một fold quyết định.
2. Nested selection trên 32 bài luôn chọn α = 0, tức chỉ dùng luật. Lý do là luật đã được viết trên đúng các bài đó. Chọn siêu tham số trên dữ liệu đã dùng để thiết kế sẽ tự khuếch đại thiên lệch.
3. Ở bộ mẫu, đầu vào Task 3 có trường `taxonomy_error`. Ở public, trường này bị thay bằng `test_report`. Mô tả metric ở hai tập cũng khác nhau. Đánh giá Task 3 trên mẫu mà dùng nhãn thật là rò rỉ.
4. Không có yêu cầu Level 4 trong cả 700 ID (177 / 376 / 147 cho Level 1/2/3). Nhánh Level 4 chưa từng được kiểm thử.
5. EX02-S214 chỉ toàn chú thích, không biên dịch được (thiếu `main`), nhưng giảng viên vẫn chấm `compilable = 1` và chỉ gán nhãn style.

## 3. Tự phản biện v5

- Quy ước gán nhãn cho dữ liệu tổng hợp do nhóm chọn. Một số quy ước dựa trên lời giảng viên ở mẫu. Nếu giảng viên gán khác trên các dạng đề mới, mô hình học sẽ lệch theo quy ước của nhóm.
- Dữ liệu tổng hợp gồm 439 chương trình từ 15 lời giải gốc. Độ đa dạng thấp hơn nhiều so với bài sinh viên thật. Nhãn thuật toán chỉ có 6 ví dụ, edge case không có ví dụ nào.
- α = 0,5 và ngưỡng 0,4 được chọn trên dữ liệu tổng hợp với cách giữ riêng theo lời giải gốc, sau đó áp dụng một lần lên dữ liệu thật. Đây là cách tránh chọn trên 32 bài. Tuy vậy, phân bố dữ liệu tổng hợp không giống dữ liệu thật.
- Không có số đo nào ở đây dự báo được điểm public. Mọi so sánh với v3/v4 trên public chỉ là thống kê mô tả. Ví dụ, tần suất nhãn của v5 gần với tần suất trên mẫu hơn v3, nhưng đó không phải bằng chứng về độ chính xác.
