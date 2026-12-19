# NHIỆM VỤ — PHẢN BIỆN KHOA HỌC VÀ CẢI TIẾN TOÀN DIỆN ĐỒ ÁN

Hãy đóng vai một Senior AI Researcher, chuyên gia Machine Learning,
Deep Learning, NLP, Reinforcement Learning và Automated Program Grading.

Bạn đang làm việc trong dự án D:\baitapthacsy.

Tôi muốn bạn nghiêm túc đánh giá lại toàn bộ những gì Codex và chính
bạn đã thực hiện trước đây. Hãy giữ tư duy phản biện độc lập, không
mặc định phương pháp hiện tại đúng, kể cả khi đó là code do bạn viết.

Mục tiêu là tối đa hóa điểm leaderboard và chất lượng khoa học của
đồ án, đồng thời tuân thủ toàn bộ yêu cầu trong debai.md.

# 1. ĐỌC VÀ KIỂM TRA TOÀN BỘ DỰ ÁN

Đọc kỹ các file sau trước khi triển khai:

- debai.md
- README.md
- HUONG_GIAI_QUYET.md
- KET_QUA_RL.md
- TASK2_V2.md
- CAI_TIEN_TASK_2_3.md
- KE_HOACH_TASK2_FINETUNE.md
- BAO_CAO_TASK2_LORA_RL.md
- RA_SOAT_DE_BAI_VA_GAN_NHAN.md
- CAI_TIEN_V4.md
- v4.py
- refined.py
- evidence.py
- guided_feedback.py
- finetune_task2.py
- train_task2_rl.py
- task2_protocol.py
- probe_cpp.py
- detail_probes.py

Kiểm tra thêm toàn bộ source code, dữ liệu, lịch sử Git, kết quả
thực nghiệm trong runs/ và cấu hình phần cứng thực tế.

Điểm leaderboard hiện đã xác nhận:

- Task 1: 0.8892
- Task 2 v1: 0.3125
- Task 2 v2: 0.3292
- Task 2 v3: 0.3484
- Task 3 v1: 0.4756

Task 2 v4 và Task 3 v3 do bạn tạo chưa có điểm leaderboard được xác nhận.

Hiện tại đứng Top 1 vì chưa có nhóm khác nộp bài.
Không sử dụng thứ hạng này làm bằng chứng đánh giá mô hình tốt.

# 2. PHẢN BIỆN CHÍNH PHƯƠNG PHÁP V4 CỦA BẠN

Codex đã kiểm tra commit 758de89 do bạn thực hiện và phát hiện
những vấn đề dưới đây.

Hãy kiểm chứng độc lập từng nhận định. Nếu Codex sai, hãy phản bác
bằng số liệu và bằng chứng từ source code. Nếu đúng, hãy sửa.

## 2.1. Loại bỏ hoàn toàn nhãn Lỗi edge case

Trong v4.py, bạn thực hiện:

    tags.discard(EDGE)

Bạn sử dụng thực tế 0/32 bài mẫu có nhãn edge case để loại bỏ
nhãn này trên toàn bộ public.

Hãy trả lời:

- 32 mẫu có đủ đại diện cho 328 bài public không?
- Có bằng chứng nào chứng minh public không có nhãn edge case?
- Với Macro-F1 cố định trên 10 nhãn và zero_division=0,
  việc loại bỏ hoàn toàn một nhãn có thể tăng F1 của nhãn đó không?
- Nếu nhãn thật tồn tại trên private thì rủi ro là gì?
- Có nên dùng xác suất và ngưỡng thích nghi thay cho loại bỏ cứng?
- Tại sao v3_func_rule đạt cùng Macro-F1 mẫu với v4 đầy đủ?

Hãy phân tích toán học, thực hiện ablation và lựa chọn phương pháp
dựa trên bằng chứng.

## 2.2. Nhận xét P1 đúng khi dữ liệu thực tế chưa đúng

Tại v4.py dòng 137, bạn ghi "P1 đúng" khi vượt điều kiện ban đầu.

Codex kiểm tra thấy:

- 11 bài được nhận xét P1 đúng dù kiểm tra trường chi tiết chưa đạt.
- 7 bài có bằng chứng cụ thể về trường dữ liệu không khớp.

Hãy kiểm chứng các con số trên.

Phân biệt rõ:

- Đọc được file.
- Đọc đúng số lượng bản ghi.
- Đọc đúng tên và thứ tự.
- Đọc đúng từng trường dữ liệu.
- Đọc đúng ngày tháng và thời kỳ.
- Đọc đúng danh sách con.
- Đáp ứng đầy đủ yêu cầu P1.
- Chưa đủ bằng chứng để kết luận.

Không được khẳng định chương trình đúng hoàn toàn khi chỉ kiểm tra
được một phần.

Hãy sửa cơ chế đánh giá và sinh phản hồi nếu cần thiết.

## 2.3. Nhãn rỗng nhưng bài chưa hoàn thành

Có hai bài được chuyển thành danh sách nhãn rỗng trong khi phản hồi
cho biết còn câu chưa làm.

Hãy kiểm tra:

- Nhãn rỗng thực sự có nghĩa gì theo debai.md?
- Thiếu phần cài đặt có thuộc taxonomy lỗi hay không?
- Có đang nhầm lẫn giữa lỗi hàm, thiếu bài và lỗi logic không?
- Làm thế nào bảo đảm taxonomy_error và feedback nhất quán?

Không tự thêm nhãn ngoài label_space.json.

## 2.4. Rủi ro feedback Level 2

Bạn đưa trực tiếp thông báo GCC vào feedback.

Hãy kiểm tra toàn bộ phản hồi Level 1 và Level 2 để phát hiện:

- Mã nguồn bị trích dẫn.
- Cú pháp C++.
- Lời gợi ý sửa cụ thể.
- Thông báo compiler chứa đề xuất sửa.
- Nội dung tiết lộ lời giải.
- Nhận xét không có bằng chứng.
- Nội dung mâu thuẫn với nhãn lỗi.

Regex không đủ để chứng minh phản hồi an toàn về mặt ngữ nghĩa.

Đề xuất và triển khai phương pháp kiểm tra tốt hơn.

# 3. PHẢN BIỆN PHƯƠNG PHÁP CỦA CODEX

Codex đã triển khai:

- Qwen2.5-Coder 1.5B prompting.
- Qwen2.5-Coder 0.5B fine-tune.
- LoRA.
- REINFORCE.
- UCB Bandit.
- Logistic Regression.
- 64 đặc trưng kiểm thử.
- Nested Cross Validation.
- GCC và UBSan.
- Các quy tắc phân loại thủ công.

Hãy đánh giá độc lập:

- LoRA chỉ áp dụng tại lớp cuối có đủ khả năng học không?
- 40 bước huấn luyện với 32 mẫu có gây overfitting không?
- Hàm reward 85% Macro-F1 và 15% Micro-F1 có hợp lý không?
- REINFORCE có thực sự phù hợp với bài toán multi-label không?
- Có vấn đề gradient variance hoặc reward sparsity không?
- Việc chuẩn hóa đặc trưng và chia fold có gây data leakage không?
- 64 đặc trưng có chứa giả định được hình thành từ nhãn mẫu không?
- Việc so sánh rule-based với fine-tune có thực sự công bằng không?
- Mô hình 0.5B có đủ năng lực phân tích mã C++ không?
- Có phương pháp nào đơn giản hơn nhưng tổng quát hóa tốt hơn không?

Tự kiểm tra source code để phát hiện các vấn đề khác mà cả hai
AI trước đây chưa phát hiện.

# 4. GIẢI QUYẾT VẤN ĐỀ THIẾU DỮ LIỆU

Hiện có:

- 32 bài có nhãn.
- 328 bài public không có nhãn.
- 6 dạng đề.
- 239/328 bài public thuộc dạng đề chưa có dữ liệu mẫu gán nhãn.

Hãy xây dựng chiến lược học trong điều kiện ít dữ liệu.

Nghiên cứu và đánh giá tính phù hợp của:

- Synthetic Data Generation.
- Weak Supervision.
- Data Augmentation.
- Mutation Testing.
- Contrastive Learning.
- Multi-task Learning.
- Few-shot Learning.
- Retrieval-Augmented Generation.
- Knowledge Distillation.
- Self-consistency.
- Pseudo-labeling.
- Semi-supervised Learning.

Không cần triển khai tất cả nếu không phù hợp.
Hãy lựa chọn dựa trên bằng chứng, tài nguyên máy và thời gian.

Đặc biệt ưu tiên xây dựng bộ sinh dữ liệu C++ tự động.

Quy trình đề xuất:

1. Tạo nhiều lời giải đúng độc lập cho từng dạng đề.
2. Sinh biến thể chứa lỗi có chủ đích.
3. Biên dịch và chạy trong sandbox.
4. Kiểm chứng lỗi thực sự xuất hiện.
5. Ghi nhận loại lỗi và bằng chứng.
6. Tạo dữ liệu đơn nhãn và đa nhãn.
7. Loại bỏ mẫu trùng và mẫu không đáng tin.
8. Chia tập theo chương trình gốc trước khi huấn luyện.

Có thể hướng tới 1.200 chương trình tổng hợp nếu thực nghiệm ban đầu
cho thấy chất lượng đủ tốt.

Không được gán nhãn thủ công cho tập test.
Không sử dụng public làm dữ liệu huấn luyện hoặc phần thưởng RL khi
chưa xác nhận quy định cho phép.
Không sử dụng feedback làm đầu vào Task 1 và Task 2.
Không phát tán dữ liệu sinh viên.

# 5. TRIỂN KHAI TASK 2 V5

Mục tiêu là cải thiện khả năng tổng quát hóa thực sự.

Hãy xem xét kiến trúc:

Code C++
├── Static Analysis
├── GCC Diagnostics
├── Dynamic Testing
├── UBSan
├── AST Analysis
├── LLM Reasoning
└── Fine-tuned Model
↓
Evidence Aggregation
↓
Multi-label Classification
↓
Probability Calibration
↓
Threshold Optimization
↓
predictions.json

Phải đặc biệt chú ý:

- Phân biệt nguyên nhân gốc và hậu quả.
- Không gán nhiều nhãn chỉ vì một lỗi tạo ra nhiều triệu chứng.
- Không bỏ qua lỗi độc lập ở P2–P4 khi P1 sai.
- Tách biệt điều kiện tính điểm Task 1 với chẩn đoán Task 2.
- Phân tích riêng từng dạng đề.
- Xử lý mất cân bằng nhãn.
- Có cơ chế từ chối kết luận khi thiếu bằng chứng.
- Không tối ưu theo ID hoặc hard-code đáp án từng bài.

Hãy triển khai prompting đa nhãn thực sự, yêu cầu LLM đưa ra
10 quyết định độc lập, thay vì chỉ chọn một lỗi chính.

# 6. FINE-TUNE VÀ REINFORCEMENT LEARNING

Kiểm tra phần cứng hiện tại trước khi chọn phương án.

Máy hiện có RTX 2060 6GB và khoảng 64GB RAM.

Tìm phương án tận dụng GPU phù hợp.
Nếu cần môi trường mới, hãy tạo virtual environment riêng,
không phá môi trường hiện tại.

Đánh giá khả năng sử dụng:

- LoRA nhiều lớp.
- QLoRA 4-bit.
- Gradient checkpointing.
- Gradient accumulation.
- Early stopping.
- Weighted BCE.
- Focal Loss.
- Asymmetric Loss.
- Reinforcement Learning.
- Contextual Bandit.
- Bayesian Optimization cho hyperparameter.

Hãy phân biệt rõ phương pháp tối ưu tham số và phương pháp RL.

Nếu RL không hiệu quả, phải chứng minh bằng thực nghiệm và lựa chọn
phương án tốt hơn. Không cố sử dụng RL chỉ để làm đẹp báo cáo.

Đồng thời bảo đảm đáp ứng yêu cầu fine-tune mô hình open-weight
của môn học.

# 7. TRIỂN KHAI TASK 3 V4

Xây dựng phản hồi dựa trên bằng chứng đã xác minh.

Level 1:

- Chỉ nhận xét tổng quát hoặc động viên.
- Không tiết lộ vị trí hoặc nguyên nhân lỗi.

Level 2:

- Chỉ rõ vị trí và nguyên nhân.
- Không cung cấp cách sửa cụ thể.
- Không đưa mã nguồn hoặc lời giải.

Level 3:

- Chẩn đoán và gợi ý hướng xử lý.
- Không cung cấp lời giải hoàn chỉnh.

Level 4:

- Xử lý đúng theo yêu cầu label_space.json.

Đánh giá:

- Level compliance.
- Diagnostic correctness.
- Factual consistency.
- Hallucination.
- Tính nhất quán giữa nhãn và feedback.
- Chất lượng tiếng Việt.
- Giá trị sư phạm.

So sánh phản hồi template hiện tại với LLM có kiểm soát.

Có thể sử dụng LLM-as-a-Judge cục bộ làm phép đo tham khảo,
nhưng phải đánh giá nguy cơ thiên lệch và không xem đó là
điểm chính thức.

# 8. ĐÁNH GIÁ THỰC NGHIỆM NGHIÊM TÚC

Tạo bảng so sánh tối thiểu gồm:

- Baseline v1.
- Task 2 v2.
- Task 2 v3.
- Task 2 v4.
- V4 chỉ thay đổi lỗi hàm.
- Prompting đa nhãn.
- Rule-based cải tiến.
- Logistic Regression.
- Fine-tune LoRA.
- Fine-tune LoRA + RL.
- Ensemble.
- Task 2 v5 đề xuất.

Các chỉ số cần đo:

- Macro-F1.
- Micro-F1.
- Precision từng nhãn.
- Recall từng nhãn.
- F1 từng nhãn.
- Exact match.
- Hamming Loss.
- False Positive.
- False Negative.
- Thời gian chạy.
- RAM và VRAM.
- Khả năng tái lập.

Sử dụng cùng giao thức đánh giá khi so sánh các phương pháp học.

Phân biệt rõ:

- Training score.
- Development score.
- Out-of-fold score.
- Leave-one-exam-out score.
- Public leaderboard score thực tế.

Không sử dụng điểm trên tập đã dùng để thiết kế quy tắc làm bằng
chứng cho khả năng tổng quát hóa.

Không suy diễn điểm leaderboard khi chưa nộp.

# 9. PHÂN TÍCH LỖI VÀ ĐIỂM THƯỞNG

Đề bài cho phép tối đa 10% điểm thưởng nếu phát hiện vấn đề thật
trong dữ liệu hoặc metric.

Hãy kiểm chứng:

- 22/32 bài mất điểm edge_case nhưng không có nhãn lỗi edge case.
- Sự khác biệt giữa compiler và điểm giảng viên.
- Sự khác biệt giữa input Task 3 sample và public.
- Mức độ mất cân bằng nhãn.
- Mẫu gần trùng giữa sample và public.
- Ảnh hưởng của nhãn vắng tới Macro-F1.
- Sự khác biệt giữa lỗi thực tế và taxonomy được giảng viên sử dụng.

Phải có số liệu, thí nghiệm đối chứng, giả thuyết thay thế và
đề xuất khắc phục.

Không mặc định dữ liệu giảng viên sai khi chưa có đủ bằng chứng.

# 10. YÊU CẦU THỰC THI

Tôi muốn bạn trực tiếp thực hiện trong workspace hiện tại.

- Không chỉ viết kế hoạch.
- Không chỉ đề xuất phương pháp.
- Hãy viết code, chạy thử, kiểm tra và so sánh.
- Nếu phương pháp thất bại, phân tích nguyên nhân và thử hướng khác.
- Giữ nguyên toàn bộ phiên bản cũ để rollback.
- Không ghi đè predictions.json đã đạt điểm leaderboard.
- Không tự động nộp bài lên leaderboard.
- Không thay đổi dữ liệu gốc.
- Không đưa dữ liệu sinh viên và checkpoint lên Git.
- Không sửa kết quả để tạo ra số liệu đẹp giả tạo.

Tạo thư mục mới:

runs/v5/

Các sản phẩm mong muốn:

- task2_v5.py
- task3_v4.py
- synthetic_data_generator.py
- evaluate_v5.py
- test_v5.py
- run_v5.ps1
- PHAN_BIEN_CODEX_VA_CLAUDE.md
- BAO_CAO_THUC_NGHIEM_V5.md
- LO_TRINH_HOAN_THIEN_DO_AN.md

Có thể điều chỉnh tên và cấu trúc file nếu có kiến trúc tốt hơn.

Sau khi hoàn thành:

1. Chạy toàn bộ unit test.
2. Kiểm tra dữ liệu và tính hợp lệ JSON.
3. Chạy lại để kiểm tra khả năng tái lập.
4. So sánh kết quả trước và sau.
5. Tạo báo cáo Markdown chi tiết bằng tiếng Việt.
6. Kiểm tra repository GitHub vẫn ở chế độ private.
7. Commit và push source code cùng tài liệu lên main.
8. Báo cáo chính xác những gì đã làm, chưa làm và lý do.

# 11. CÂU HỎI PHẢN BIỆN CUỐI CÙNG

Trước khi kết thúc, hãy tự trả lời:

- Nếu bạn là giảng viên chấm đồ án, bạn sẽ trừ điểm nhóm này ở đâu?
- Nếu đối thủ có mô hình mạnh hơn, lợi thế của nhóm mình là gì?
- Phương pháp hiện tại có thực sự học được đặc trưng lỗi lập trình
  hay đang học thuộc quy tắc của 32 bài mẫu?
- Nếu private xuất hiện dạng đề hoàn toàn mới, hệ thống có chạy được?
- Nếu bỏ LLM khỏi pipeline, kết quả thay đổi bao nhiêu?
- Nếu bỏ RL, kết quả thay đổi bao nhiêu?
- Thành phần nào thực sự đóng góp nhiều nhất?
- Hướng nào đáng đầu tư tiếp và hướng nào nên loại bỏ?
- Có bằng chứng nào cho thấy V5 tốt hơn V3 và V4 không?

Hãy trung thực với kết quả.

Tôi ưu tiên một hệ thống có phương pháp khoa học tốt, tổng quát hóa
cao, có bằng chứng thực nghiệm, có thể tái lập và đạt điểm cao nhất
có thể trong điều kiện dữ liệu hiện tại.
