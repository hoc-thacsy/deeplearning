# Phản biện theo đề gốc ngày 25/12/2026

**Quyết định sau bốn vòng.** Giữ Task 3 ở 0,5320 trên cổng. Chưa có phép thử nào chứng minh bản mới sẽ tăng điểm. Nếu Task 2 vẫn là Proof25 ở 0,3779 và có lượt khôi phục, ưu tiên [Order24](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json) theo [lịch sử đã lưu](CARBON_25_12.md). Mốc 0,3820 là kết quả trước đây, chưa có mã băm từ cổng để xác nhận tệp. Chưa nộp hoặc đổi tệp dự đoán trong đợt này.

## Carbon đã nhận gì?

Mỗi vòng gửi lại đề đồ án từ `debaifull.md`, nội dung sáu đề lập trình cùng chính sách chấm từ `exams.json`, rubric, 10 nhãn lỗi và bốn mức phản hồi từ `label_space.json`. Sáu đề gồm Armstrong, lọc trùng, ghép tên, danh sách, cây tìm kiếm nhị phân và trận đánh. [Bộ tạo ngữ cảnh](../src/carbon_context.py) kiểm tra phiên bản nguồn, che mã lớp và mã ví dụ, kèm tóm tắt năm vòng trước, điểm và các thí nghiệm đã chạy. Từ vòng hai, mỗi yêu cầu kèm cả những câu hỏi và trả lời trước đó trong đợt này.

Không gửi bài làm sinh viên, phản hồi giảng viên hay tệp dự đoán. [Nhật ký bốn vòng](../results/portable/next25/carbon_with_brief.json) lưu câu hỏi, câu trả lời, mã băm của phần đính kèm 28.550 ký tự và số token. Cả bốn lượt dùng `gemini-4-carbon` mức LOW và kết thúc với `STOP`. API ghi nhận 45.363 token đầu vào và 4.107 token đầu ra. Các ý kiến ban đầu có sai sót. Xem [số liệu kiểm chứng cục bộ](../results/portable/next25/brief_checks.json) trước khi sử dụng.

## Task 3 · Phát hiện có thể đưa vào mục vấn đề dữ liệu

Đề yêu cầu hệ thống tự chẩn đoán lỗi. Tuy nhiên, cả 32 đầu vào mẫu đều chứa `taxonomy_error`. Khi so sánh theo tập nhãn trên cùng bài, 32/32 trùng với đầu ra chuẩn Task 2. Trên public, 0/328 đầu vào có trường này. Mô hình đọc toàn bộ JSON mẫu có thể thấy đáp án và cho kết quả đánh giá quá lạc quan. Chênh lệch này chưa chứng minh mô hình trước đây từng sử dụng đáp án.

Đã giới hạn các trường đầu vào tại [bộ đọc dùng chung](../src/experiments/task3_v18.py). Xóa hoặc thay nhãn bằng giá trị nhiễu cho kết quả đọc giống nhau ở 32/32 mẫu và 328/328 bài public. [Kiểm thử tích hợp](../tests/test_brief25.py) còn chạy lại bước tạo Ground25 từ Contrast với dữ liệu gốc rồi dữ liệu thêm nhãn nhiễu. Cả hai lần đều khớp 328/328 dự đoán Ground25 đã lưu. Phép thử này chỉ xác nhận bước vừa chạy lại. Chưa biết tệp nào đạt 0,5320.

Bộ lọc nhận diện mã nguồn gắn cờ 13/18 phản hồi mẫu mức 2. Trong 12 trường hợp, lần khớp đầu là dấu chấm phẩy hoặc mũi tên. Chỉ riêng các ký tự ấy chưa đủ chứng minh phản hồi cho sẵn lời giải. Với Contrast, Evidence24 và Ground25, mỗi bản có 0 cờ trong 278 phản hồi mức 1–2. Vẫn cần đối chiếu nội dung với nguyên nhân lỗi và mức được phép hướng dẫn.

## Task 2 · Kiểm tra giới hạn của phép đo

Tập 32 mẫu không có nhãn ca biên dương. Để kiểm tra hàm tính điểm, dùng nhãn chuẩn Task 2 làm bản sao đối chứng, sau đó thêm một nhãn ca biên sai vào mỗi bản sao. Không dùng đầu vào Task 3 trong phép đo.

| Đối chứng trên 32 bài | Dương tính giả | Macro-F1 | Micro-F1 |
|---|---:|---:|---:|
| Sao đúng nhãn chuẩn | 0 | 0,90000 | 1,00000 |
| Thêm nhãn ca biên vào mọi bản sao | 32 | 0,90000 | 0,71930 |

Hàm nội bộ lấy trung bình cố định 10 nhãn và quy ước F1 bằng 0 khi mẫu số bằng 0. Với nhãn không có ví dụ dương, TP luôn bằng 0 nên F1 của nhãn vẫn bằng 0 dù số dương tính giả tăng. Carbon đã sửa nhận định ở vòng cuối. Đây là phép thử hàm tính điểm, không đo chất lượng mô hình và không suy ra phân bố nhãn hay cách tính trên tập ẩn.

Khi chọn mô hình cần báo cáo thêm số mẫu dương, TP, FP, FN từng nhãn và Micro-F1. Bốn dạng đề vắng trong mẫu chiếm 239/328 bài public. Ưu tiên đối chứng lọc trùng trên các dãy có cùng cấu trúc lặp, thay đổi giá trị 0, vị trí và miền giá trị. Tách sai thứ tự, mất phần tử và truy cập vượt biên trước khi quyết định gán nhãn. Không tự thêm nhãn từ một triệu chứng đơn lẻ như cách thử đã giảm điểm ở Proof25.

## Task 1 · Kiểm thử theo chính sách của từng đề

Trong 15 mẫu nhiều câu, 9/10 bài khớp mẫu định nghĩa `main` và 2/3 bài có dấu hiệu dùng thư viện ngoài danh sách có tổng điểm dương. Cần phân biệt cách phát hiện bằng biểu thức chính quy với kết luận vi phạm theo đề. Vẫn áp dụng điều kiện tiên quyết khi xác nhận P1 sai. Không suy ra kết quả từng câu chỉ từ điểm tổng.

Ở câu P4 của đề cây, khi xóa một nút có hai con, đề yêu cầu lấy nút trái nhất của cây con phải. Duyệt trung thứ tự không phân biệt được hai cách thay nút cùng bảo toàn thứ tự. Kiểm tra thêm hình dạng cây bằng duyệt tiền thứ tự có đánh dấu nhánh rỗng bắt được cả lỗi lấy nút tiền nhiệm và lỗi làm mất con phải của nút thay. Khi nhiều nút cùng bị xóa, chỉ so danh sách khóa còn lại và thứ tự để tránh áp đặt thứ tự xóa. Bản đúng qua cả năm ca ở hai mức tối ưu GCC.

Trong 43 bài cây, 20 bài qua kiểm tra biên dịch ở hai bộ lưu, 6 bài qua kiểm tra các trường P1 và 2 bài trong số đó có thân P4 được nhận diện. Cả hai đều trượt cả ca giữ nguyên cây. Chưa đo được tác động tới QWK và không thể suy rộng cho 43 bài.

## Đọc lại và tái lập

Trên máy có dữ liệu cùng bộ nhớ đệm theo [hướng dẫn thí nghiệm](THU_NGHIEM_25_12.md), chạy từ thư mục gốc trên Linux có GCC và Bubblewrap.

```bash
.venv/bin/python -m src.experiments.brief25
.venv/bin/python -m unittest discover -s tests -q
python3 -m src.gemini_lab --port 8766
```

Vào [phòng thí nghiệm tại máy](http://127.0.0.1:8766/) và chọn **Xem 4 vòng Codex và Carbon có đề gốc** để đọc lại miễn phí. Muốn hỏi mới, chọn `gemini-4-carbon` rồi đánh dấu **Đính kèm đề gốc cho Gemini Carbon**. Chỉ Carbon nhận phần đính kèm. Tùy chọn này gửi đề và tóm tắt đã duyệt, không tự gửi lại toàn bộ nhật ký bốn vòng. Yêu cầu mới có thể tính phí. Đọc bản lưu và chạy kiểm thử không gọi Gemini.

Codex viết mã kiểm thử, chạy đối chứng và tổng hợp kết quả. Gemini Carbon đọc đặc tả, phản biện cách diễn giải và đề nghị phép kiểm tra. Chỉ dùng số liệu đo được để báo cáo.
