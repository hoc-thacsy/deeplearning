# Thẻ mô hình • Chấm bài C++ và phản hồi tiếng Việt

**Phiên bản 18/12/2026.** Hệ thống nghiên cứu phục vụ giảng viên. Đơn vị đánh giá là một bài nộp cho một đề. Chưa kiểm chứng trên tập riêng tư. Không dùng làm căn cứ duy nhất để quyết định điểm hoặc xử lý kỷ luật.

## Các thành phần

| Thành phần | Cách dùng | Điểm public từng đạt |
|---|---|---:|
| Task 1 V2 | Sáu chiều rubric, điểm 0–10, kiểm tra điều kiện P1 | QWK 0,8973 |
| Task 2 V7 | Phân loại đa nhãn với 10 loại lỗi, cho phép tập rỗng | Macro-F1 0,3612 |
| Task 3 V6 | Mô hình nhãn riêng, phản hồi theo mức 1–3, kiểm tra lộ lời giải | 0,4802 |
| Task 2 V9 | Thử nghiệm tách lỗi bỏ số 0 khỏi thiếu số lượng | Chưa nộp |

**Mô hình dùng khi suy luận.** Qwen2.5-Coder 1.5B chạy cục bộ qua Ollama, đầu ra có cấu trúc và lượt phân loại bổ sung khi cần. Hệ thống kết hợp bằng chứng từ GCC, ca chạy cách ly và UBSan. Task 3 dùng thêm hồi quy logistic trên 86 đặc trưng và mẫu câu. Không truyền nhận xét, nhãn đầu vào Task 3 hoặc mức yêu cầu vào Task 1–2.

**Đối chứng nghiên cứu.** Mistral 7B zero-shot và truy xuất hai ví dụ từ phần huấn luyện. Qwen2.5-Coder 0.5B được fine-tune bằng LoRA hạng 8 trên 24 lớp, alpha 16, dropout 0,05, đầu phân loại 10 nhãn, BCE có trọng số, ngưỡng 0,5. Chỉ dùng LoRA trong thí nghiệm so sánh. Cấu hình nộp không cộng tự động các nhãn do LoRA dự đoán.

## Dữ liệu và đánh giá

32 bài mẫu có nhãn thuộc 2 dạng đề, 328 bài public thuộc 6 dạng đề. Tập tổng hợp giữ 439 chương trình từ 15 lời giải gốc. Nhãn tổng hợp được gán theo biến đổi có chủ đích. LoRA V9 chỉ học từ dữ liệu tổng hợp. Mô hình nhãn Task 3 học từ tổng hợp và 32 bài thật. Khóa seed 42. Hệ thống không học từ nhãn thật của public.

Mistral zero-shot đạt Macro-F1 0,07872, truy xuất đạt 0,16410. V7 đạt 0,76340 trên chính 32 bài đã dùng phát triển luật. Thiếu bốn dạng đề và một nhãn không có ví dụ dương làm giảm giá trị ngoại suy của phép đo này. LoRA V9 đạt Macro-F1 0,32516 và Micro-F1 0,44660 trên 32 bài mẫu. Có 157 bước cập nhật hữu hiệu, 8 bước bị bỏ qua do điều chỉnh thang gradient. Đã so xác suất trước và sau nạp tại dung sai 0,00001. Bộ trọng số kèm đầu phân loại ở `runs/v9/controlled/adapter_head.safetensors`, SHA-256 `a14b95c215a2d64ced85448a4b3cfe81c9ca03525ed3664461dc2afabcd984fc`.

## Giới hạn và biện pháp bảo vệ

Hai trong sáu đề public thiếu dấu so sánh trong ba khoảng ràng buộc. Có 131/328 bài dùng các đề này. Hệ thống dùng đặc tả theo dạng đề trong joint_llm.py. Khi áp dụng cho lớp mới, cần xác nhận cận và tính bao hàm từ đề gốc trước khi chạy cả lô.

- Đầu vào cho sáu dạng đề đã hỗ trợ. Chặn mã đề hoặc mức phản hồi ngoài phạm vi thay vì tự suy diễn yêu cầu mới.
- Giữ riêng dữ liệu lớp, mã nguồn, dự đoán và trọng số. Chỉ chạy C++ trong Bubblewrap với giới hạn tài nguyên. Không thực thi bài nộp trực tiếp trên máy chủ.
- Kiểm tra tự động có thể sai ở chương trình thiếu hàm, sai đường dẫn, hành vi bất định và câu tiên quyết. Trong sử dụng thực tế, giảng viên cần xem lại trường hợp lỗi hạ tầng, chênh lệch lớn và phản hồi có nguy cơ tiết lộ đáp án. Pipeline thi chạy tự động, không sửa nhãn từng bài.
- Chưa có căn cứ kết luận công bằng theo nhóm nhân khẩu. Không truy tìm danh tính. Nên giám sát sai số theo dạng đề, tỷ lệ không biên dịch, tỷ lệ nhãn rỗng và mức phản hồi.

## Môi trường và tái lập

Hai CPU Xeon E5-2680 v4, RAM khoảng 64 GiB, RTX 2060 6 GiB, Windows và WSL Ubuntu 22.04. PyTorch 2.14.1+cu126, Transformers 4.52.4, PEFT 0.21.3. Phiên bản đầy đủ và lệnh chạy ở [hướng dẫn](REPRODUCE.md). Chi phí API cho huấn luyện và suy luận cục bộ là 0 USD. Không tính điện, phần cứng hoặc công cụ hỗ trợ phát triển.
