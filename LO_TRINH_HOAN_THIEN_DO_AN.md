# Lộ trình hoàn thiện đồ án

Cập nhật ngày 17/12/2026, sau khi làm v5. Theo mục 6 của [đề bài](debai.md), thứ hạng private chiếm 30%. 70% còn lại gồm phương pháp (25%), ablation và phân tích lỗi (15%), báo cáo (20%) và tái lập (10%). Ngoài ra có tối đa +10% điểm thưởng cho phát hiện về dữ liệu hoặc metric.

## 1. Nộp leaderboard (2 lượt/ngày, mỗi lượt kiểm một giả thuyết)

| Thứ tự | File | So với | Câu hỏi cần trả lời |
|---|---|---|---|
| 1 | `runs/v5/task2/predictions.json` | v3 0,3484 | Học từ dữ liệu tổng hợp kết hợp luật có tổng quát tốt hơn luật thuần trên 4 dạng đề không có mẫu không? |
| 2 | `runs/v5/task3/predictions.json` | v1 0,4756 | Nhãn v5 cộng phản hồi có kiểm chứng có cải thiện độ chính xác chẩn đoán không? |
| 3 | `runs/v4/task2_ablation/v3_func_rule/predictions.json` | v3 | Tách riêng tác động của quy tắc "Lỗi hàm" |
| 4 | `runs/v4/task2/predictions.json` | kết quả lượt 3 | Có nên bỏ edge case không? Câu trả lời cho biết quy ước `zero_division` của script chấm |

Nếu v5 thấp hơn 0,3484, nộp lại v3 bằng `runs/refined/task2/predictions.json`. File cũ vẫn còn nguyên. Không nộp tự động. Ghi mọi điểm vào bảng điểm của báo cáo.

## 2. Việc kỹ thuật tiếp theo, xếp theo giá trị trên chi phí

1. **Mở rộng dữ liệu tổng hợp** (cao nhất). Hiện có 15 lời giải gốc, mục tiêu 40–60, viết bởi nhiều thành viên để tăng độ đa dạng phong cách. Thêm đột biến cho các nhãn hiếm: thuật toán (độ phức tạp, dùng hàm bị cấm, kiểm tra tĩnh bằng regex hoặc AST), edge case (chỉ sai ở biên, ví dụ n = 1, chuỗi một ký tự, giá trị cực trị), style. Mục tiêu khoảng 1.200 chương trình. Theo dõi chỉ số Macro-F1 khi chỉ học từ dữ liệu tổng hợp rồi chấm trên 32 bài thật. Chỉ giữ các đột biến làm tăng chỉ số này.
2. **AST thật**: cài `tree-sitter-cpp` hoặc `clang -ast-dump` trong WSL để thay các regex tĩnh (biến không dùng, hằng viết cứng, vòng lặp lồng nhau, đệ quy, gọi hàm bị cấm).
3. **Hiệu chỉnh theo từng nhãn**: chỉ khi có tập train chính thức. Khi đó có thể dùng Platt scaling hoặc hồi quy isotonic trên tập xác nhận tách theo dạng đề. Với 32 bài thì không nên.
4. **Fine-tune**: chỉ tiếp tục nếu LoRA nhiều lớp vượt logistic trên giao thức tổng hợp → thật (xem báo cáo thực nghiệm). Thử Qwen2.5-Coder-1.5B với QLoRA 4-bit (cần `bitsandbytes`), độ dài 1.024, dữ liệu tổng hợp lớn hơn.
5. **Không ưu tiên**:
   - RL trực tiếp trên Macro-F1, vì đã chứng minh không ổn định.
   - Prompting 7B làm bộ phân loại chính (0,08–0,16).
   - Bayesian Optimization trên 32 bài, vì sẽ khuếch đại thiên lệch chọn mô hình.
6. **Task 3**: giữ template có kiểm chứng làm mặc định. LLM chỉ viết lại câu chữ khi qua mọi lớp kiểm tra (xem báo cáo thực nghiệm). Cần chuẩn bị nhánh Level 4 dù chưa có yêu cầu nào ở mức này.
7. **Tập private**: thêm tham số `--data` cho toàn bộ pipeline (probe, detail, warnings, v5). Hiện các đường dẫn đang cố định theo public. Thử chạy trên một thư mục sao chép có ID đổi tên để chắc chắn không phụ thuộc ID.
8. **Nếu nhận được tập train chính thức**:
   - Chạy lại `evaluate_v5.py` với nhãn thật làm tập xác nhận độc lập.
   - Học lại logistic hoặc LoRA trên tập train cộng dữ liệu tổng hợp.
   - Chọn α và ngưỡng trên tập xác nhận.
   - Giữ 32 bài mẫu làm tập phát triển lịch sử.

## 3. Hồ sơ nộp (chưa có, cần nhóm làm)

| Sản phẩm | Nguồn có sẵn | Việc còn lại |
|---|---|---|
| Báo cáo 10–15 trang | Các file `BAO_CAO_*.md`, `PHAN_BIEN_*.md`, `runs/v5/eval.json` | Gộp thành một văn bản: EDA, các hướng làm, bảng ablation, phân tích lỗi theo dạng đề, chi phí, hạn chế |
| Model card | Mục "Model card" trong báo cáo thực nghiệm v5 | Hoàn thiện, nêu rủi ro khi chấm thật |
| Slide 15 phút và hỏi đáp | Bảng kết quả và phần phản biện | Chuẩn bị câu trả lời cho mục 11 của debai2 |
| Bảng đóng góp | — | Cả nhóm xác nhận |
| Khai báo công cụ AI | Cuối mỗi báo cáo | Gộp danh sách: OpenAI Codex, Claude Code (Claude Opus 5.5) |
| `predictions.json` private | Pipeline v5 | Chạy khi có dữ liệu, kiểm tra định dạng |

## 4. Rủi ro cần nêu khi bảo vệ

- Luật được viết sau khi đọc 32 bài mẫu, và quy ước gán nhãn dữ liệu tổng hợp là do nhóm chọn.
- Không có tập kiểm tra độc lập có nhãn. Mọi số liệu cục bộ chỉ có tính thăm dò.
- Mã C++ có hành vi không xác định hoặc chạy quá thời gian có thể cho kết quả khác nhau giữa các lần chạy.
- Dữ liệu sinh viên, dự đoán, checkpoint và venv luôn nằm ngoài Git. Repo phải giữ chế độ riêng tư.
