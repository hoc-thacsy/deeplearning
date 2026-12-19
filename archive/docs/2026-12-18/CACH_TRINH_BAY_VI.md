# Cách trình bày phương pháp và kết quả

Dùng cùng [báo cáo 15 trang](BAO_CAO_VI.pdf), [12 slide](SLIDES_VI.pptx) và [phần hỏi đáp](HOI_DAP.md). Các đoạn dưới đây là lời gợi ý để giải thích quyết định kỹ thuật. Khi thuyết trình, có thể dùng ví dụ 153 và dãy có số 0 thay cho việc trình chiếu mã sinh viên.

## Đối chiếu với yêu cầu chấm đồ án

| Tiêu chí | Tỷ trọng | Minh chứng trong báo cáo |
|---|---:|---|
| Hạng private | 30% | Trang 1 và 13 ghi kết quả public. Chờ kết quả private trước khi kết luận. |
| Phương pháp và thiết kế thí nghiệm | 25% | Trang 5–8 trình bày kiểm thử, prompting, huấn luyện LoRA và các biến được giữ cố định. |
| Ablation và phân tích lỗi | 15% | Trang 8–13 so sánh từng phiên bản, ví dụ sai cụ thể và thử bỏ nhóm chương trình cùng gốc. |
| Báo cáo và trình bày | 20% | Báo cáo 14 trang, 12 slide trong 15 phút và 10 phút hỏi đáp. |
| Tái lập và chất lượng mã | 10% | Trang 15, hướng dẫn cài đặt, kiểm thử và mã băm tệp. |
| Phát hiện về dữ liệu hoặc metric | Tối đa +10% | Trang 2–4 đưa bằng chứng, tác động và phương án khắc phục. Việc cộng điểm do giảng viên quyết định. |

## 1. Mở đầu bằng vấn đề chấm bài

“Nhóm em cần giải quyết ba câu hỏi cho mỗi chương trình C++. Bài làm được bao nhiêu điểm? Có thể mắc đồng thời những lỗi nào? Nên gợi ý đến đâu để sinh viên còn tự sửa được? Một chương trình có thể in sai vì xử lý sai dữ liệu, vì in thiếu thông tin, hoặc vì cả hai. Nhóm em thiết kế bộ thử để phân biệt các nguyên nhân đó trước khi đưa ra nhận xét.”

Giải thích hạng bằng trung bình thứ tự 2, 1 và 4, tức 2,33 bằng nhóm đang xếp đầu. Tránh cộng QWK, Macro-F1 và điểm phản hồi thành một điểm chung. Task 1 V4 đạt QWK 0,8991 và MAE 0,9848. Task 2 V9 đạt Macro-F1 0,3631 và Micro-F1 0,4867. Nộp lại Task 3 V6 lúc 17:08 đưa điểm từ 0,4611 lên 0,4802, vẫn dưới 0,4878 của hạng ba. Mốc 0,8973 của V2 dùng trong bảng lịch sử.

## 2. Vì sao cần phân tích lại dữ liệu?

Trong 328 bài public, 239 bài thuộc bốn dạng chưa có nhãn mẫu. Nếu chia ngẫu nhiên 32 bài mẫu, cả phần học lẫn phần đánh giá vẫn chỉ có hai dạng. Vì vậy nhóm xây thêm bộ sinh chương trình, thay đổi có chủ đích một hoặc hai hành vi, chạy kiểm tra rồi giữ 439 chương trình từ 15 chương trình gốc. Các biến thể cùng gốc có thể mắc lỗi tương tự. Khi đánh giá V9, nhóm đo lại sau khi loại cả nhóm có cải thiện.

Ví dụ về tính toàn vẹn dữ liệu nằm ở đề số Armstrong. Đối chiếu [EX02](../data/public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/exams.json#L85) với [Class03-Midterm-1](../data/public-test-cham-diem-phan-hoi-2-files/public_test_release/public_test_release/exams.json#L22) trên máy có dữ liệu lớp. Trong bản public, các ký hiệu so sánh ở phần ràng buộc đã biến mất. Hai đề có 131 bài nộp liên quan. Chưa thể nói 131 bài đều bị chấm sai.

## 3. LLM tham gia ở những bước nào?

- **Prompting.** Qwen2.5-Coder 1.5B đọc mô tả đề theo mã đề và mã nguồn đã làm sạch, trả sáu điểm cùng một lỗi chính. Khi cần, lượt hai nhận thêm triệu chứng từ bộ kiểm thử để phân loại lại. Tắt đầu ra của hai lượt trong khi giữ nguyên bằng chứng thực thi làm Macro-F1 trên mẫu giảm 0,02545.
- **Truy xuất.** Với Mistral 7B, nhóm so sánh cùng nhiệm vụ phân loại mười nhãn khi không có ví dụ và khi thêm hai ví dụ gần nhất từ các phần huấn luyện. Khoảng cách dựa trên đặc trưng của kết quả chạy. Số lượt bỏ sót giảm từ 38 xuống 28, số lượt gán thừa tăng từ 14 lên 21. Đây là sự đánh đổi cần báo cáo cùng mức tăng Macro-F1.
- **Fine-tune.** Qwen2.5-Coder 0.5B giữ cố định trọng số nền. Nhóm huấn luyện LoRA và đầu phân loại trên dữ liệu tổng hợp. Mỗi nhãn có một xác suất riêng nên một bài có thể nhận nhiều nhãn hoặc không nhận nhãn nào. Sau khi lưu và nạp lại mô hình, nhóm kiểm tra xác suất trên 32 bài. Phép hợp và giao với V7 đều giảm Macro-F1 trên mẫu, nên LoRA giữ vai trò đối chứng.

Không truyền feedback, nhãn lỗi đầu vào Task 3 hay mức yêu cầu vào Task 1–2. Mã nguồn của các thí nghiệm nằm ở [joint_llm.py](../src/models/joint_llm.py), [compare_v9.py](../src/experiments/compare_v9.py) và [finetune_v9.py](../src/models/finetune_v9.py).

## 4. Minh họa ba quyết định

**Chấm điểm.** Với đề Armstrong, nhóm tính đáp án độc lập bằng số học nguyên. Nếu lời giải luôn lập phương, 153 vẫn cho kết quả đúng. Số 1634 cần số mũ bốn nên giúp phát hiện sai lệch. Với đề nhiều câu, nếu P1 đọc tệp thất bại theo bộ thử, các phần phụ thuộc bị chặn. Có 4/7 trường hợp bị chặn có điểm tham chiếu trên 1. Nhóm cần đối chiếu bộ gọi hàm và quy ước điểm thành phần trước khi kết luận về nhãn.

**Phân loại lỗi.** Dãy [31, 32, 31] có hai giá trị phân biệt. Thay 31 bằng 0 vẫn có hai giá trị. Nếu đầu ra là “1 32”, số lượng in ra khớp độ dài danh sách thực tế, nhưng danh sách thiếu số 0. Nhóm tạo 18 cặp đầu vào, kiểm tra cấu trúc và thứ tự, rồi chỉ bỏ nhãn nhập/xuất khi bộ thử xác nhận mẫu lỗi này. [Quy tắc V9](../src/tasks/task2_v9.py) thay đổi đúng hai bài so với V7. Không chỉnh dự đoán thủ công theo mã bài.

**Phản hồi.** V6 có bộ chẩn đoán riêng. Nhóm giữ nguyên nhãn V4 và chỉ thu gọn 32 phản hồi mức 3 có nhiều gợi ý. Có thể minh họa bằng ba mức tăng dần từ “Em thử một giá trị đặc biệt” tới “Dãy có số 0 bị thiếu phần tử” và “Em thử theo dõi trạng thái đánh dấu ở lần đầu gặp số 0”. Đây là ví dụ minh họa tự viết. Dữ liệu hiện có chỉ bao phủ mức 1–3.

## 5. Kết luận có thể bảo vệ bằng số liệu

“Task 2 V9 đạt 0,3631 Macro-F1 trên public. So với V8, mức tăng 0,0119 bao gồm cả việc gỡ bốn nhãn hard-code. Khi dùng V7 làm đối chứng, mức tăng còn 0,0019 và chỉ có hai lượt nhãn nhập/xuất thay đổi. Trên dữ liệu tổng hợp, lợi ích biến mất sau khi loại một nhóm chương trình. Vì vậy nhóm ghi nhận kết quả public và dành kết luận về khả năng xử lý đề mới cho tập private.”

Khi nói về chi phí, phân biệt 0 USD phí API với 393,7 giây huấn luyện trên RTX 2060 6 GiB. Điện năng và chi phí sở hữu phần cứng chưa đo. Khi nói về triển khai, đề xuất giảng viên kiểm tra các ca P1 bất thường và hỗ trợ phúc khảo. Quy trình suy luận dự thi chạy tự động.
