# Phản biện Task 2 bằng Gemini và kiểm tra lại trên máy

**24/12 · [Deep Research và kết quả thử trên cả ba task](NGHIEN_CUU_24_12.md).** Giữ lượt nộp. Hai bộ trọng số LoRA đã được lưu riêng. Task 3 Evidence24 thay 8 phản hồi mức 2 và chưa có điểm public.

**24/12 · [Đối thoại Codex và Gemini Pro, kiểm tra ba task](PHAN_BIEN_3_TASK_24_12.md).**

## Quyết định ngày 24/12/2026

**Giữ [Order24 · 0,3820](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json) nếu chỉ còn một lượt.** Khi có ít nhất hai lượt và chấp nhận thử nghiệm, có thể dùng lượt đầu cho [Focus24](../results/NOP_BAI/02_THU_NGHIEM/Task2_Focus24/predictions.json). Nếu Macro-F1 giảm, nộp lại đúng Order24. Nếu tăng, giữ điểm mới. Không cần dùng hết lượt trong ngày. Chỉ chọn predictions.json của đúng Task 2.

| Bản | Macro-F1 public | Micro-F1 public | Đầu SHA-256 | Ghi chú |
|---|---:|---:|---|---|
| Contrast | 0,3798 | 0,5000 | f9384a26fad3 | Lượt 23/12 |
| Order24 | **0,3820** | **0,5008** | 7bf34b4912fa | Mốc khôi phục, hạng 4/15 |
| LoopFile24 | Chưa nộp | — | b5c5d370b5b8 | Thử nghiệm rộng, 7 thay đổi |
| Focus24 | Chưa nộp | — | 997bfb27594a | Thử nghiệm thu gọn, 5 thay đổi |

Ảnh lúc 22:24 ngày 24/12 cho biết điểm và thứ hạng. Tên bản Order24 được đối chiếu theo trao đổi và tệp đang mở. Ảnh không ghi mã băm tệp tải lên. [Nhật ký nộp](../results/NOP_BAI/03_DA_NOP/2026-12-24_Order24/manifest.json) lưu giả định này.

Order24 tăng 0,0022 Macro-F1 và 0,0008 Micro-F1. Điểm hạng ba đã tăng từ 0,3812 lên 0,4155. Nếu bảng đứng yên, cần ít nhất 0,4156 để vượt ở bốn chữ số. Người dẫn đầu đạt Macro-F1 0,4384 mặc dù Micro-F1 chỉ 0,4834. Các con số này không cho biết người khác dùng mô hình nào hay nhãn nào họ dự đoán tốt hơn.

## Mở trang để hỏi Gemini

Chạy ở thư mục gốc dự án, bằng Python 3.10 trở lên.

~~~bash
python3 -m src.gemini_lab
~~~

Mở [phòng thí nghiệm trên máy này](http://127.0.0.1:8765/). Trang [gemini.html](../src/web/gemini.html) dùng máy chủ Python để gọi API. Nếu cổng đang được dùng bởi phiên đã mở, truy cập trực tiếp trang đó. Có thể đổi cổng bằng tùy chọn --port 8766.

1. Chọn Task 1, 2 hoặc 3. Mỗi task có sẵn một prompt riêng, có thể sửa ngay trong ô nhập.
2. Ở Task 2, bấm **Xem 2 phản biện đã lưu** hoặc **Xem tổng hợp Gemini** để đọc lại ba phản hồi mà không gửi thêm yêu cầu. Prompt đã gửi lần trước nằm trong phần mở rộng của phản hồi lưu sẵn. Mẫu soạn mới đã cập nhật kết quả Focus24.
3. Chọn model chính và tùy ý thêm một model để so sánh. Mỗi model nhận một yêu cầu khi bấm gửi. **Soạn câu hỏi tổng hợp** chỉ điền văn bản. Kiểm tra lại nội dung rồi bấm gửi nếu muốn hỏi tiếp.
4. Dùng **Tải kết quả .md** để lưu prompt và phản hồi trước khi đổi task hoặc tải lại trang. Các câu hỏi mới không tự ghi lên đĩa. Không chạy mã do model trả về nếu chưa thẩm định.

Trên máy này máy chủ đọc GEMINI_API ở biến môi trường hoặc trong tệp .env tại gốc dự án. Khóa không nằm trong HTML và .env đã được Git bỏ qua. Đổi khóa trong .env có hiệu lực cho lần hỏi tiếp theo nếu không có biến môi trường ghi đè. AI Studio từng báo HTTP 429 do chạm giới hạn chi tiêu. Ba yêu cầu sau đó đã thành công. Khi lỗi này xuất hiện, kiểm tra [hạn mức dự án](https://aistudio.google.com/spend). Trang không tự đổi hạn mức hay tự gửi lại. Cách gọi tham khảo [hướng dẫn khóa API](https://ai.google.dev/gemini-api/docs/api-key) và [generateContent](https://ai.google.dev/api/generate-content).

Để thử thêm Qwen cục bộ, đặt biến LLAMA_SERVER trỏ tới bản llama-server hỗ trợ --offline và --reasoning off, hoặc truyền --llama-server kèm đường dẫn. Tham số --models-dir mặc định là thư mục models của người dùng. Hai tệp được hỗ trợ là Qwen3-4B-Q4_K_M.gguf và qwen35/Qwen3.5-4B-Q4_K_M.gguf. Tùy chọn này không cần khóa Gemini. Mỗi lượt nạp một tiến trình cho mỗi model rồi giải phóng khi xong.

## Gemini đã đề xuất gì

Hai model đã đọc yêu cầu bài toán, cách làm, phân bố nhãn, điểm đã nộp và kết quả thử nghiệm. Prompt chỉ chứa thông tin tổng hợp. Không gửi mã sinh viên, ID, phản hồi giáo viên hoặc tệp dự đoán. [Prompt và câu trả lời gốc](../results/portable/diagnosis24/gemini.json) có thể chứa nhận định sai của model. Bảng dưới ghi tên model thực tế theo trường modelVersion do API trả về.

| Lượt | Model yêu cầu | Model trả lời | Token tổng | Khuyến nghị |
|---|---|---|---:|---|
| 1 | gemini-2.5-flash | gemini-3.5-flash-lite | 2.151 | Giữ Order24 và thử chọn ngưỡng từng nhãn |
| 2 | gemini-3.5-flash | gemini-3.6-flash | 3.938 | Chỉ cân nhắc LoopFile24 nếu có lượt dự phòng, kiểm định theo mã gốc |
| 3 | gemini-3.5-flash | gemini-3.6-flash | 4.380 | Sau khi xem số đo mới, thu gọn từ 7 xuống 5 thay đổi |

Ba phản hồi thành công dùng tổng cộng 10.469 token theo usageMetadata. Chưa có hóa đơn xác nhận số tiền thực tế. Hai model Qwen cục bộ cũng được hỏi để đề xuất ca đối chứng, nhưng có câu trả lời nhầm điểm đầu bảng với điểm của nhóm. Tất cả điểm public trong báo cáo lấy từ nhật ký nộp và ảnh.

## Thử nghiệm chọn ngưỡng từng nhãn

Mô hình LoRA Qwen2.5-Coder-0.5B chỉ học trên 439 bài mô phỏng. Các phép thử đo trên cùng 32 bài thật. Ngưỡng quét từ 0,10 đến 0,85, bước 0,05. Khi đồng điểm ưu tiên gần 0,50. Nhãn không có mẫu dương để chỉnh giữ 0,50. Không dùng nhãn của bài đang đánh giá để chọn ngưỡng.

| Nguồn chọn ngưỡng | Macro-F1 | Micro-F1 |
|---|---:|---:|
| Cố định 0,50 | 0,38733 | 0,42478 |
| Dự đoán trên 15 nhóm mã gốc mô phỏng, mỗi lần loại một nhóm khỏi huấn luyện | 0,38395 | 0,43548 |
| 31 bài thật còn lại cho từng bài | 0,46509 | 0,53704 |
| Chỉ các bài thật thuộc dạng đề còn lại | 0,41993 | 0,50420 |

Ở hai dòng cuối, việc loại bài áp dụng cho bước chỉnh ngưỡng. Mô hình vẫn học trên toàn bộ dữ liệu mô phỏng. Hai dạng đề thật chỉ gồm Armstrong và danh sách liên kết. Bộ mẫu từng được dùng phát triển luật. Kết quả nội bộ không dự báo điểm trên cổng. Khi tráo thứ tự các hàng nhãn thật 500 lần ở cấu hình 15 nhóm, Macro-F1 trung bình là 0,15736 và phân vị 95% là 0,22509. Tráo nhãn là đối chứng kiểm tra tín hiệu phân loại, không chứng minh ngưỡng mới tốt hơn 0,50. Chưa thay các dự đoán đã nộp bằng đầu ra LoRA.

## Kiểm tra 5 thay đổi

- **Ba bài ghép tên.** Chạy trong Bubblewrap, biên dịch C++11 với UBSan. Thử từng thay đổi cận hoặc điều kiện dừng trên bản tạm. Mỗi bài có duy nhất một thay đổi giúp vượt 12 ca đầu và 46 ca tiếp theo ở cả -O0 và -O2. Ở -O1, liệt kê 39 tên đầu và 12 tên sau trên bảng chữ cái abc. Ba bản gốc sai lần lượt 36, 132 và 96 trong 468 ca mỗi bài. Cả ba bản tạm vượt toàn bộ. Không sửa tệp sinh viên.
- **Hai bài CSV.** Chỉ thêm nhãn hard-code khi cả GCC 11 và 15 đều biên dịch được, hàm prob2 gọi prob1 với chuỗi CSV cố định và prob1 dùng tham số đó để mở luồng đọc. Loại trường hợp chỉ truyền tên tệp từ main và loại hai bài không biên dịch trong nhóm đang xét. Kiểm tra cấu trúc này không thay thế bộ phân tích cú pháp C++ đầy đủ.
- **321 hay 323 bài giữ nguyên.** LoopFile24 giữ 321/328, Focus24 giữ 323/328 và không bỏ nhãn cũ. Trên bộ 32 mẫu, luật rộng so với V13 tăng Macro-F1 từ 0,77674 lên 0,78734 ở GCC 11 nhờ đúng một trường hợp biến chưa khai báo trong điều kiện lặp. Trên mô phỏng tăng từ 0,65769 lên 0,67840, gồm 13 nhãn lặp và 5 nhãn giới hạn đọc 20 dòng. Cơ chế này khác với hai đường dẫn CSV ở public. [Bảng đối chiếu chi tiết](../results/NOP_BAI/02_THU_NGHIEM/Task2_LoopFile24/manifest.json) thuộc bản rộng.

**Vì sao vẫn cần lượt khôi phục?** Các ca kiểm tra xác nhận lỗi chạy, chưa chứng minh giảng viên sẽ thêm đúng nhãn. Với p dự đoán dương cũ, thêm m dự đoán vào một nhãn, cận tăng Macro-F1 là 2m / [10 × (p + 2m)]. Cận này đạt được trong tình huống cực đoan khi toàn bộ dự đoán cũ của nhãn đều sai và chỉ m dự đoán thêm là dương thật. Với 20 nhãn vòng lặp cũ và 3 nhãn mới, cận là 0,02308, không đủ vượt khoảng cách 0,0335. Hai dự đoán hard-code có thể giúp hoặc làm giảm thêm. Với cả hai nhóm, cận giảm là 0,01531 nếu chấm trung bình đều 10 nhãn trên cùng 328 bài. Không có căn cứ cam kết hạng ba.

## Tái lập

~~~bash
python3 -m src.handoff
python3 -m unittest -q tests.test_gemini_lab tests.test_trials24
~~~

Trên máy có đủ dữ liệu và các bộ nhớ đệm theo [hướng dẫn huấn luyện](THU_NGHIEM_24_12.md), chạy lần lượt các lệnh sau. Không cần gọi lại Gemini.

~~~bash
.venv/bin/python -m src.probes.loop24
.venv/bin/python -m src.experiments.loop_file24
.venv-train24/bin/python -m src.experiments.review24
.venv/bin/python -m src.experiments.focus24
.venv/bin/python -m unittest -q tests.test_focus24
~~~

[Kết quả chỉnh ngưỡng và chạy lại C++](../results/portable/diagnosis24/review.json) · [Thông tin Focus24](../results/NOP_BAI/02_THU_NGHIEM/Task2_Focus24/manifest.json). Nên bổ sung nhãn độc lập cho các bài ghép tên và CSV được phép dùng để huấn luyện, ưu tiên phân biệt lỗi logic với lỗi vòng lặp. Chưa có dữ liệu private.
