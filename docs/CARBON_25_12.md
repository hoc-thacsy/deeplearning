# Phản biện với Gemini Carbon ngày 25/12/2026

Xem thêm [bốn vòng với toàn bộ đề gốc và kết quả kiểm chứng](CARBON_DE_GOC_25_12.md).

## Quyết định cho lượt nộp

**Nếu Task 2 vẫn ở 0,3779 và còn lượt, ưu tiên khôi phục [Order24](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json).** Tệp lưu trong kho có SHA-256 bắt đầu bằng `7bf34b4912fa`. Mốc 0,3820 được ghép với tên bản theo lịch sử trao đổi, chưa có mã băm từ cổng. Nếu điểm cũ lặp lại và bảng giữ nguyên, kết quả sẽ hơn hạng 4 đúng 0,0007. Để vượt hạng 3 ở bốn chữ số cần 0,4156, tức thêm 0,0336 từ Order24.

Task 1 có mốc tốt nhất [V4](../results/NOP_BAI/01_TOT_NHAT/Task1_Claude_V4_0.9283/predictions.json) 0,9283 và điểm hiển thị gần nhất của V6 là 0,9266. Giữ Task 3 trên cổng ở 0,5320. Chưa xác định được tệp nào đạt điểm này. Đợt kiểm tra không thay tệp nộp và không gửi bài lên cổng.

[Nhật ký năm lượt](../results/portable/next25/carbon25.json) lưu các ý kiến theo thời điểm phát biểu, gồm cả nhận định đã bị bác bỏ. [Kết quả kiểm chứng](../results/portable/next25/carbon_checks.json) và [lịch sử nộp](../results/BANG_XEP_HANG_3_TASK.md) là căn cứ quyết định.

## Hướng ưu tiên cho Task 2

Bộ 32 bài có nhãn chỉ gồm Armstrong và danh sách. Bốn dạng còn thiếu chiếm **239/328 bài public (72,9%)** và 86/106 bài mà Order24 dự đoán từ hai nhãn trở lên. Các con số sau mô tả đầu ra của hệ thống. Không có nhãn thật trên public để xác định bao nhiêu dự đoán sai.

| Dạng đề | Bài public | Dự đoán rỗng | Từ hai nhãn | Phép đối chiếu nên làm |
|---|---:|---:|---:|---|
| Lọc trùng | 73 | 22 | 32 | Đổi miền giá trị, giữ nguyên mẫu lặp và thứ tự. Tách mất số 0, sai thứ tự và vượt biên. |
| Trận đánh | 50 | 0 | 21 | Phân biệt lỗi đọc CSV với lỗi của hàm sau P1 bằng đầu vào tự tạo trong phép thử riêng. |
| Ghép tên | 73 | 32 | 21 | Tách tên ghép không hợp lệ khỏi tên hợp lệ chưa nhỏ nhất khi hai ký tự bằng nhau. |
| Cây | 43 | 0 | 12 | Phân biệt lỗi đọc, dựng và duyệt cây bằng các đối chứng có cùng số nút, khác cấu trúc. |
| Danh sách | 31 | 0 | 9 | Đã có 15 mẫu. |
| Armstrong | 58 | 35 | 11 | Đã có 17 mẫu. |

**Thí nghiệm kế tiếp** nên kiểm tra cách ánh xạ triệu chứng sang nhãn theo từng dạng đề. Ưu tiên lọc trùng. Order24 dồn 32/36 dự đoán lỗi mảng vào dạng này. Giữ riêng thông tin quan sát được, vị trí lỗi và nhãn dự đoán để có thể kiểm tra từng bước. Chẳng hạn, một ca chạy mất số 0 chưa phân biệt được lỗi đánh dấu trong mảng với một điều kiện loại nhầm phần tử.

Carbon gợi ý 3–4 bài có nhãn cho mỗi dạng còn thiếu. Đây là quy mô thí điểm 12–16 bài, chưa đủ để ước lượng chắc chắn Macro-F1 của 10 nhãn. Chỉ lấy từ dữ liệu huấn luyện bổ sung được phép dùng, gồm cả bài đúng, lỗi đơn và lỗi phối hợp. Không chọn riêng các bài bị dự đoán nhiều nhãn. Không gán tay nhãn cho public hay private. Đề và quy định chấm đã có trong kho. Cần thêm ví dụ chuẩn về cách gán nhãn cho cùng triệu chứng ở từng dạng.

Nếu có dữ liệu bổ sung, so sánh Order24 với một bộ phân loại nhỏ điều chỉnh từng nhãn từ kết quả chạy và thông tin dạng bài. Giữ trọn các biến thể của cùng một mã gốc trong cùng phần chia. Đánh giá trên mã gốc chưa dùng khi chọn luật, báo cáo cả Macro-F1, Micro-F1 và TP/FP/FN từng nhãn. Thử thêm lượt giữ riêng cả dạng đề để đánh giá chuyển miền. Nếu chỉ cải thiện trên biến thể tự tạo hoặc trên một bản GCC, chưa thay bản nộp.

## Các đề xuất đã kiểm tra

### Nhãn biên dịch có che các lỗi còn lại không?

Carbon ban đầu đề xuất bỏ nhãn hệ quả khi gặp lỗi biên dịch. Codex kiểm tra biến thể mạnh nhất, chỉ giữ biên dịch nếu đã có nhãn đó. Trong 6 mẫu mang nhãn này, 3 mẫu còn có nhãn khác. Thử nghiệm làm mất thêm một nhãn đúng ở cả hai môi trường. Carbon rút khuyến nghị áp dụng rộng.

| Macro-F1 nội bộ trên cùng 32 bài | GCC 11 | GCC 15 |
|---|---:|---:|
| Luật V13 | 0,77674 | 0,71340 |
| Chỉ giữ biên dịch nếu có | 0,75674 | 0,69340 |
| Bỏ quyền tự thêm nhãn mảng từ cờ vượt biên trong hàm refine | 0,77674 | 0,74674 |

Hàng cuối giữ các cảnh báo độc lập, chỉ ngắt một quy tắc. Lợi ích trên GCC 15 đến từ một dương giả. Trên 20 bài lọc trùng có cảnh báo ở cả hai môi trường, mỗi nhánh mất 3 nhãn mảng và có một tập nhãn trở thành rỗng. Tập 32 bài đã được dùng khi phát triển luật nên số đo này chỉ có giá trị thăm dò.

### Phân biệt lỗi phụ thuộc vào độ dài và giá trị

Codex xây dựng 18 chương trình đối chứng từ hai cách lọc trùng. Mỗi chương trình chạy 16 ca, cùng bộ kiểm tra được dùng trên 64/73 bài lọc trùng biên dịch được. Cả 18 đối chứng cho đúng dấu hiệu hành vi dự kiến. Đây là kiểm tra bộ đo. Không có đánh giá F1 trên nhãn giả định của các đối chứng.

Tám trong 20 bài từng có cảnh báo vượt biên chỉ báo lỗi ở đầu vào khác dãy lặp toàn 17. Carbon suy đoán cả tám dùng mảng đánh dấu theo giá trị. Codex bác bỏ suy luận này bằng một bộ đệm chỉ chứa được hai giá trị phân biệt. Bộ đệm đó cũng qua dãy lặp toàn 17 và có thể vượt biên khi gặp nhiều giá trị khác nhau.

Phép thử bổ sung dùng 5 chương trình đối chứng và 64 bài biên dịch được. Với độ dài 10 và 50, giữ nguyên thứ tự tương đối và các vị trí bằng nhau rồi dịch dãy sang bốn miền giá trị. Mỗi cấu hình chạy tối đa ba lần, dừng sớm nếu kết quả thay đổi. Không tắt cơ chế bảo vệ của hệ thống. Trong nhóm 20 bài, hai bài khớp đủ chuỗi đúng, vượt biên, đúng, vượt biên khi lần lượt dùng số dương nhỏ, số âm, dãy có số 0 và số lớn. Hai bài dao động. Ở 44 bài còn lại, hai bài khớp dấu hiệu bỏ số 0. Các dấu hiệu này chưa xác định nguyên nhân hoặc nhãn giảng viên. Khi lặp lại toàn bộ thí nghiệm, kết quả gộp của phép dịch giá trị trùng nhau, còn một số dấu hiệu ở bộ 16 ca có dao động.

### Lấy giao nhãn từ hai môi trường

Order24 kế thừa dự đoán V13 đã lưu. Để tránh so sánh hai bản dùng chung đầu vào dự đoán, Codex dựng lại luật V13 từ hai bộ nhớ đệm riêng, gồm cảnh báo, kết quả chạy và phiếu mô hình. Nhánh GCC 11 khớp tệp V13 ở 328/328 bài. Nhánh GCC 15 khác 15 bài, mỗi bài một nhãn. Bảy bài Order24 sửa so với V13 đều nằm ngoài nhóm này. Phép so sánh giữ cố định bảy thay đổi đó. Kết quả có thể phụ thuộc cả phiếu mô hình và hành vi chương trình, chưa thể quy mọi khác biệt cho phiên bản GCC.

Trên 32 mẫu, lấy giao đạt 0,74674, lấy hợp đạt 0,74340. Cả hai đều thấp hơn GCC 11. Trên 328 bài, lấy giao bỏ một dự đoán ở từng nhãn logic, vòng lặp, mảng và thuật toán. Order24 dự đoán các nhãn này lần lượt 115, 20, 36 và 32 lần.

Với p dự đoán của một nhãn, loại đúng một dương giả cải thiện F1 nhiều nhất khi p−1 dự đoán còn lại đều đúng và không bỏ sót. Khi đó F1 tăng từ 2(p−1)/(2p−1) lên 1. Nếu Macro-F1 lấy trung bình đều 10 nhãn, tổng cận tăng là **0,00599654**. Cận giảm là **0,02271396** khi cộng các cận riêng. Đó là giới hạn toán học, không phải dự báo. Nhận xét cuối của Carbon rằng hai nhãn tốt tự mâu thuẫn với Macro-F1 0,3820 là sai. Hai nhãn tốt vẫn có thể đi cùng tám nhãn yếu. Kết luận dừng thử lấy giao vẫn đúng.

## Task 1 và Task 3

**Task 1.** Với bộ kiểm tra đọc tệp độc lập, 7 trong 15 mẫu nhiều câu không trả đủ tên đúng thứ tự trên tệp gốc theo điều kiện đo. Bốn trong bảy có tổng điểm thật trên 1. Cả hai nhóm đều có dấu vết đọc tệp và getline. Bộ dữ liệu chỉ cung cấp sáu điểm rubric và tổng điểm, không có nhãn đạt P1 riêng. Phải kiểm tra lại cách gọi hàm với tệp chuẩn và tham số số dòng. Khi đã xác nhận P1 sai, không tính P2–P4. Không dùng tệp đã thay đổi định dạng để mở khóa điểm. Trên public, 4/32 bài bị chặn theo phép đo này có tổng V4 dự đoán trên 1 và cần rà soát quy tắc.

**Task 3.** Trong 59 thay đổi của Ground25 so với Contrast, 47 trường hợp chỉ thay lời ở mức 2, tạo 46 cặp khác nhau. Cả hai bản đều không bị bộ lọc báo vi phạm trên 47 trường hợp này. Bộ lọc có thể bỏ sót lời giải diễn đạt bằng văn bản. Chọn câu ngắn hơn theo số từ tách bằng khoảng trắng chỉ đúng 1/6 cặp đối chứng có đáp án. Vì thế nên giữ nhãn cố định khi kiểm tra lời, đối chiếu nguyên nhân với chẩn đoán chính và giữ mức gợi ý. Không lấy độ dài làm tiêu chí quyết định.

## Tái lập và chi phí

Với dữ liệu và bộ nhớ đệm theo [hướng dẫn thí nghiệm](THU_NGHIEM_25_12.md), chạy tại gốc dự án trên Linux với GCC và Bubblewrap. Lệnh đầu cập nhật tệp tổng hợp kiểm chứng tại máy, không ghi dữ liệu từng bài vào báo cáo. Các lệnh này không gọi API và không nộp bài.

```bash
.venv/bin/python -m src.experiments.carbon25
.venv/bin/python -m unittest discover -s tests -q
```

Codex thiết kế, lập trình và kiểm chứng. Gemini Carbon phản biện từ thống kê tổng hợp và đối chứng tự tạo. Không gửi mã sinh viên, mã định danh, phản hồi giảng viên hay tệp dự đoán cho Gemini. Lượt đầu ở mức HIGH không có văn bản trả về và thiếu thống kê chi phí. Năm lượt có trả lời đều dùng `gemini-4-carbon` mức LOW và dừng bình thường. Tổng đầu vào 19.419 token, đầu ra 4.077 token. Theo [đơn giá API Google](https://aistudio.google.com/docs/choosing-a-model) 4 USD và 20 USD mỗi triệu token, chi phí ước tính của năm lượt là 0,1592 USD, chưa tính lượt đầu. Chưa đối chiếu hóa đơn. Bản ghi phản biện được lưu để đọc lại mà không cần gọi model.
