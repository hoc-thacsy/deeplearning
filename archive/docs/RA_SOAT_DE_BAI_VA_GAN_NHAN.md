# Gán nhãn và rà soát yêu cầu đồ án

Rà soát ngày 17/12/2026 theo [đề bài](../../data/debai.md), [README bộ mẫu](../../data/public-test-cham-diem-phan-hoi-2-files/sample_dataset/sample_dataset/README.md), dữ liệu thực tế và mã ở commit `5773e79`. Các số dưới đây là thống kê cục bộ. Không có đáp án ẩn hoặc lượt nộp mới.

## 1. Dữ liệu nào có thể dùng?

| Nguồn | Cách dùng đề xuất |
|---|---|
| 32 bài mẫu | Dùng nhãn giảng viên để phát triển và đánh giá chéo. Ghi rõ nguồn là bộ minh họa. Ba task dùng chung 32 bài. |
| 328 bài public | Chạy suy luận tự động và kiểm tra định dạng. Cả ba task đều thiếu `output`. Điểm leaderboard chỉ là số tổng hợp. |
| 700 yêu cầu mức phản hồi | 328 yêu cầu khớp bài có mã nguồn. 372 ID còn lại chỉ có mức yêu cầu. Không thể suy ra nhãn lỗi hay điểm từ mức này. |
| C++ do nhóm tự tạo | Tạo cặp chương trình đúng và biến thể có lỗi biết trước. Dùng để kiểm thử và thử huấn luyện bổ sung, lưu riêng nguồn nhãn. |
| Dữ liệu train chưa gán nhãn được phép sử dụng | Tạo nhãn yếu bằng kiểm thử kết hợp LLM. Đo độ tin cậy trên dữ liệu có nhãn trước khi đưa vào huấn luyện. |

Mục 9 cấm gán nhãn thủ công cho tập test dù chỉ một phần. Mục 5 gọi tập public là dev. Đề không nêu rõ có được dùng dự đoán tự động của chính tập dev để huấn luyện lại hay không. Quyết định hiện tại là tách public khỏi huấn luyện, chọn ngưỡng và tính thưởng RL. Nếu muốn thử cách đó, cần làm rõ với giảng viên. Câu hỏi đề xuất là “Nhóm có được dùng nhãn giả hoàn toàn tự động trên 328 bài public/dev để huấn luyện lại mô hình trước khi nộp không, hay chỉ được suy luận trên tập này?”

Không dùng trường `feedback` làm đầu vào Task 1 hoặc Task 2. Không gửi dữ liệu sinh viên ra ngoài phạm vi lớp. Nếu dùng API thương mại để huấn luyện, cần đồng thời bảo đảm quy định bảo mật và báo cáo chi phí.

## 2. Tạo nhãn có kiểm chứng

1. Chọn bốn dạng thiếu mẫu có nhãn gồm ghép tên, loại trùng, cây tìm kiếm và danh sách trận đánh. Bắt đầu từ [các chương trình đối chứng](../experiments/check_task2_synthetic.py). Ba cặp nhiều câu hiện cố ý để P1 chưa hoàn thành nhằm kiểm tra riêng P3. Chỉ dùng chúng cho mục tiêu này đến khi có chương trình hoàn chỉnh.
2. Tạo nhiều lời giải gốc độc lập. Mỗi biến thể thay đổi một hành vi, chẳng hạn làm mất thứ tự khi loại trùng. Ghi lỗi chủ đích, đầu vào gây sai, kết quả kỳ vọng và kết quả quan sát. Chỉ nhận nhãn khi bản gốc đạt và bản biến đổi sai đúng đặc điểm cần kiểm tra.
3. Với mã train chưa có nhãn, kết hợp GCC, kiểm thử, UBSan và LLM cục bộ xét độc lập từng nhãn. Mỗi nhãn có ba trạng thái là có bằng chứng, có bằng chứng loại trừ hoặc chưa rõ. Bỏ qua ô chưa rõ khi tính loss. Đừng biến một lỗi chắc chắn thành chín nhãn âm. Khi nộp chỉ xuất nhãn hợp lệ theo đề.
4. Chia nhóm theo lời giải gốc trước khi sinh biến thể. Tách bài dùng đo chất lượng khỏi ví dụ prompting và dữ liệu cập nhật mô hình. So sánh cùng một tập giữ lại giữa mô hình dùng nhãn thật và mô hình thêm nhãn yếu. Ghi precision, recall, số bài có thể gán cho từng nhãn và Macro-F1. Không tự chấm mô hình bằng chính nhãn nó tạo.
5. Với Task 1, kiểm thử có thể xác nhận một số chiều rubric và điều kiện chấm. Với Task 3, có thể sinh phản hồi theo mức với bằng chứng đầu vào. Giữ riêng điểm ước lượng và phản hồi máy tạo, không ghi nhận là đáp án của giảng viên.

## 3. Vì sao cần thận trọng với nhãn giả?

Đối chiếu trực tiếp 32 bài mẫu có nhãn Task 2 với các tín hiệu hiện có.

| Quy tắc thử | Số bài bị gắn nhãn | Số bài có đúng nhãn đó | Số bài gắn thừa |
|---|---:|---:|---:|
| GCC thất bại → lỗi biên dịch | 7 | 6 | 1 |
| Điểm nhập/xuất dưới 1 → lỗi nhập/xuất | 13 | 2 | 11 |
| Điểm logic dưới 4 → lỗi logic | 25 | 12 | 13 |
| Điểm edge case dưới 2 → lỗi edge case | 22 | 0 | 22 |
| Điểm chất lượng mã dưới 1 → lỗi style | 8 | 0 | 8 |

Các dòng liên quan rubric dùng điểm giảng viên để phân tích quan hệ giữa hai task trên mẫu. Chúng không phải đầu vào mô hình. Trong 26 bài được giảng viên cho điểm biên dịch 1, vẫn có 16 bài mất điểm edge case và không có bài nào mang nhãn tương ứng. Đây là bằng chứng hai cách chấm không thể thay thế nhau trên mẫu. Chưa đủ căn cứ kết luận giảng viên gán nhãn sai.

Lượt Qwen 1.5B chọn một lỗi chính trong [joint_llm.py](../../src/models/joint_llm.py) khớp trọn tập nhãn 2/32 bài, Macro-F1 0,06865. Có 12/32 bài mang nhiều nhãn nên cách hỏi này không thể trả đủ cho những bài đó. [quickcheck.py](../../src/quickcheck.py) đã hỗ trợ hỏi 10 quyết định độc lập, nhưng file thử Task 2 của biến thể này trong `results/runs/pilot/` chỉ có 2 bài. Nên chạy đối chứng đa nhãn trên đầy đủ 32 bài trước khi chọn mô hình tạo nhãn.

## 4. Đối chiếu yêu cầu nộp

| Mục | Đã kiểm tra | Phần cần hoàn thiện |
|---|---|---|
| Task 1 | 328 bản ghi hợp lệ. Cả 39 bài mà bộ kiểm thử đánh dấu bị chặn ở P1 có tổng tối đa 1. | Báo cáo QWK, MAE, exact match từng chiều trên mẫu và nêu giới hạn của bộ thử. |
| Task 2 | 328 bản ghi hợp lệ, [thí nghiệm LoRA và RL](BAO_CAO_TASK2_LORA_RL.md) có đánh giá chéo. | Lập bảng chung prompting đa nhãn và fine-tune trên cùng 32 bài với cùng quy ước F1. |
| Task 3 | Dữ liệu mẫu có nhãn lỗi trong đầu vào khớp nhãn thật Task 2 ở 32/32 bài. Public không có trường này. Mã hiện tại tự dự đoán nhãn. File v2 đủ 328 mức, bộ lọc không phát hiện lộ lời giải ở Level 1–2. | Loại nhãn thật khỏi đầu vào đánh giá. Đo riêng mức tuân thủ và độ đúng chẩn đoán so với giảng viên trên mẫu. Chưa có ví dụ Level 4 trong hai tập. |
| Phương pháp | Có prompting, fine-tune open-weight cục bộ, seed, phiên bản, phần cứng và ablation. | Nêu rõ mô hình thực sự tạo bản nộp và mô hình thử nghiệm. Đề không bắt buộc RL hoặc fine-tune riêng cả ba task. |
| Tái lập | Có script PowerShell, 39 kiểm thử đơn vị đạt khi rà soát. | Khóa phiên bản phụ thuộc, thử từ thư mục sạch và bổ sung nhận đường dẫn dữ liệu mới. Cấu hình hiện gắn với public và các mã đề đã biết. |
| Hồ sơ | Có nhiều báo cáo thử nghiệm Markdown. | Chưa thấy bản cuối 10–15 trang đã dàn trang, model card cho hệ thống cuối, slide 15 phút và kế hoạch hỏi đáp 10 phút, bảng đóng góp được cả nhóm xác nhận. Cuối báo cáo ghi công cụ AI và công việc đã dùng. |
| Private | Chưa thấy gói private hoặc script kiểm định chính thức trong thư mục. | Khi được cấp, chạy suy luận tự động và xuất riêng một `predictions.json` cho mỗi task, kiểm tra đủ ID và quy định của ban tổ chức. |

**Thứ tự ưu tiên** là hoàn thành đối chứng đa nhãn và kiểm tra Task 3 trên mẫu, chuẩn bị chạy private, rồi hoàn thiện hồ sơ. Thử nhãn yếu trên mã tự tạo có thể tiến hành song song. Theo mục 6, phương pháp, phân tích lỗi, báo cáo và tái lập chiếm tổng cộng 70% điểm cơ bản. Phần thứ hạng private chiếm 30%.
