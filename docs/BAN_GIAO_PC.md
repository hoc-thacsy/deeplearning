# Bàn giao cho máy khác · 19/12/2026 lúc 20:21

Trương Long đứng **1/9 trên bảng public**, trung bình hạng 1,67. Giữ ba tệp dưới đây. Tên phiên bản theo nhật ký và tệp đã mở khi gửi ảnh. Cổng hiển thị điểm và giờ nộp, còn mã băm được tính trên tệp local. Hạng chính thức phụ thuộc private.

| Task | Mốc đã chấm | Hạng | Tệp cần giữ | Đầu SHA-256 |
|---|---|---:|---|---|
| 1 | V15 · QWK 0,9180 · MAE 0,8323 | 2 | [Task1_V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | `1a077c1536b8` |
| 2 | V13 · Macro-F1 0,3718 · Micro-F1 0,4938 | 1 | [Task2_V13](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) | `e1bb446a533e` |
| 3 | V15b · 0,5198 | 2 | [Task3_V15b](../results/NOP_BAI/01_TOT_NHAT/Task3_V15b_0.5198/predictions.json) | `f2855ec37a9a` |

## Mở ngay trên máy mới

Dùng tài khoản có quyền với kho riêng. Nếu chưa có dự án, chạy hai lệnh sau.

```bash
git clone --branch main https://github.com/hoc-thacsy/deeplearning.git
cd deeplearning
```

Với bản sao đã có, ở thư mục chứa README, kiểm tra nhánh và thay đổi local bằng `git status -sb`. Trên nhánh main chạy `git pull --ff-only origin main`. Nếu đang có sửa đổi riêng, lưu chúng trước hoặc dùng thư mục clone mới.

**Chạy `python -m src.handoff`** từ thư mục gốc. Trên Windows có thể thay `python` bằng `py -3`, trên Linux bằng `python3`. Lệnh chỉ đọc, dùng Python 3.10 trở lên và thư viện chuẩn. Nó in đường dẫn tuyệt đối, kiểm tra 328 mã bài mỗi task, SHA-256, ZIP dự phòng, tài liệu, bản thử V16a và tình trạng các tệp đầu vào chính. Không cần GPU, Ollama, dữ liệu lớp hoặc huấn luyện lại để lấy các kết quả đã nộp.

- [Manifest](../results/NOP_BAI/01_TOT_NHAT/manifest.json) xác định bộ đang dùng vì thư mục có cả bản cũ. [ZIP dự phòng](../results/NOP_BAI/01_TOT_NHAT/V15_V13_V15b.zip) dùng để lưu. Cổng chấm nhận một `predictions.json` đúng task.
- [Gói tài liệu](BO_NOP.zip) gồm báo cáo 14 trang, model card một trang, PPTX có ghi chú và PDF slide. [Bảng đóng góp](DONG_GOP.docx) để nhóm điền, ký riêng. [Kịch bản 15 phút](CACH_TRINH_BAY_VI.md) và [hỏi đáp 10 phút](HOI_DAP.md) dùng để tập trình bày.
- Kiểm tra lịch sử trên cổng trước khi nộp. Mốc trên là lần cuối được ghi nhận. [Đề](../data/debai.md) tính lượt mới nhất và một lượt lỗi cũng có thể làm mất hạng. Chỉ thử khi còn lượt khôi phục và còn thời gian. Các lệnh trong hướng dẫn này không gửi bài.

## Thứ tự ưu tiên nâng điểm

### 1. Task 3 · Kiểm tra mức trợ giúp trước khi đổi nhãn

V15b và hạng đầu đều hiển thị 0,5198. Chưa biết cách phá hòa. Nếu được hạng 1 Task 3 và hai hạng kia giữ nguyên, trung bình sẽ là 1,33. Mốc 0,5199 là mục tiêu theo ảnh hiện tại.

[Task3_V16a](../results/NOP_BAI/02_THU_NGHIEM/Task3_V16a/predictions.json) đã tạo, chưa có điểm public trong hồ sơ. Chạy `python -m src.experiments.task3_v16a` để xác minh. Tệp giữ nguyên mọi bộ nhãn và toàn bộ mức 1, 3. Chỉ bỏ phần trích nguyên văn GCC cuối 38/163 phản hồi mức 2, giữ vị trí và giải thích tiếng Việt. 35/38 thuộc bài nhiều câu. Cắt trích dẫn có thể làm mất chi tiết hữu ích.

Nếu thử vào lượt mới, lưu ảnh và đối chiếu với V15b. Giữ khi điểm tăng hoặc cùng điểm và hạng tốt hơn. Khi điểm giảm, mất hạng hoặc lỗi, ưu tiên khôi phục [V15b](../results/NOP_BAI/01_TOT_NHAT/Task3_V15b_0.5198/predictions.json). Nếu điểm và hạng không đổi, giữ lượt còn lại và ghi kết quả hòa. Không suy diễn rằng trích dẫn nào cũng bị phạt.

Thử nghiệm kế tiếp nên cố định nhãn và nguyên nhân, chỉ đổi cách diễn đạt. Sinh các mức 1–3 cho cùng bài đối chứng, đảo thứ tự, chấm mù độ chính xác, mức tiết lộ và tính hữu ích. Mức 1 và 2 phải tránh mã sửa và lời giải. [Mã V15b](../src/experiments/task3_v15.py) · [Đối chứng V16a](../src/experiments/task3_v16a.py).

### 2. Task 1 · Xác minh câu tiên quyết và điểm từng phần

Còn cách hạng đầu **0,0106 QWK**. Mốc hiển thị để vượt 0,9286 là 0,9287. Khoảng cách theo tỷ lệ khớp lớn nhất ở độ phức tạp (0,8994 so với 0,9482) và ca biên (0,8049 so với 0,8445). Đây là hướng điều tra, chưa chỉ ra lỗi ở từng bài.

- Tạo chương trình đối chứng cho P1 với tệp gốc, tệp rút gọn và đảo thứ tự. Đối chiếu quy ước biến đếm, ngày tháng, trường lồng và chữ ký hàm với đề. Ở 20 bài nhiều câu trên 1 điểm, phép kiểm sâu chỉ xác nhận đủ trường ở 7 bài. Chưa đủ bằng chứng để hạ đồng loạt các bài khác. P1 sai thì không cộng điểm câu phụ thuộc.
- Tách phép thử hiệu năng khỏi logic. Kiểm tra dãy tăng, toàn trùng, có số 0, có số âm và kích thước sát cận đã xác minh. Kiểm tra ghép tên bằng liệt kê tiền tố. Lặp với seed mới, hai mức tối ưu GCC. V15 lặp lại 17/20 quyết định khi đổi seed.
- So QWK, MAE, số bài lệch ít nhất ba điểm và sáu tỷ lệ khớp theo dạng đề. Bảo toàn điểm các bài không thuộc phạm vi. [Mã V15](../src/experiments/task1_v15.py) · [Bộ thử](../src/probes/task1_v15.py) · [Đối chứng P1](KIEM_TRA_V11.md).

### 3. Task 2 · Bảo toàn khoảng cách 0,0088

V13 dẫn đầu, tăng thêm điểm chỉ tạo khoảng cách. V12 thêm nhãn mảng/chuỗi và giảm 0,0006 so với V11. V13 thêm nhãn vòng lặp ở bài khác và tăng 0,0053. Hai kết quả này cho thấy cần thử từng luật riêng. Không gộp V12 vào V13 theo mặc định.

Bốn lượt bỏ sót trên mẫu đều ở Armstrong. Tạo các cặp chương trình tự viết có cùng kết quả sai nhưng khác nguyên nhân như dừng lặp sớm, sai số mũ, mất chữ số 0. Thêm nhiều cách cài đặt độc lập. Đánh giá sau khi loại từng họ chương trình gốc, đo Macro-F1 đủ 10 lớp, Micro-F1 và FP/FN từng nhãn. Bỏ thay đổi nếu lợi ích chỉ đến từ một gốc. Bốn sửa đúng tổng hợp của mỗi luật V12/V13 từng biến mất khi loại đúng một gốc. Không dùng feedback để suy luận Task 1 hoặc 2. [Tệp tạo V13 nằm trong task2_v12.py](../src/experiments/task2_v12.py) · [Phân tích](TASK2_V12.md).

## Tái lập và phát triển tiếp

Lệnh kiểm tra nhanh trên máy trống khác với tái lập. Dùng Linux hoặc WSL, GCC, Bubblewrap, Python 3.12 và [dữ liệu lớp](../data/README.md) để chạy các bước sau. Cài LibreOffice Impress, fontconfig và phông Lato nếu dựng lại tài liệu.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r src/requirements.txt
python -m src.portable_results restore
python -m src.replay_1201 --current
python -m src.experiments.course_audit
python -m unittest -q
```

Lệnh replay tạo lại các bước cuối trong thư mục tạm, kiểm SHA-256 cả ba bản. Lần đo trên i5-14400 mất 64 giây. Thời gian tùy máy. Nếu restore báo đụng tệp khác nội dung, dùng bản clone sạch để giữ các kết quả riêng. Khi sửa tài liệu, chạy `python -m src.render` rồi kiểm thử lại. [Kiểm toán](KIEM_TOAN_DU_LIEU.md) · [Cấu hình](REPRODUCE.md) · [Lịch sử điểm](../results/BANG_XEP_HANG_3_TASK.md).

**Phần còn thiếu.** Tập private chưa được cấp trong kho. Lệnh `-Private` hiện dùng các phiên bản cũ V2/V7/V6. Trước khi chấm chính thức cần chuyển các luật mới sang hàm nhận tập đầu vào, thay đường dẫn và mã băm cố định cho public, dùng cache riêng, kiểm thử lại trên dữ liệu đúng lược đồ. Không tái sử dụng 328 dự đoán public cho private. Bộ trọng số LoRA cũ cùng một phần nhật ký thô chưa có trong kho. Đối chứng LoRA cần huấn luyện lại nếu muốn xác minh từ đầu.

## Lời nhắn để tiếp tục với trợ lý trên PC khác

> Đọc docs/BAN_GIAO_PC.md, docs/KIEM_TOAN_DU_LIEU.md và data/debai.md. Chạy python -m src.handoff. Giữ nguyên V15/V13/V15b. Đọc lịch sử mới nhất trước khi chọn thử nghiệm. Ưu tiên kiểm tra Task 3 V16a, sau đó đối chứng P1 của Task 1 và lỗi Armstrong của Task 2. Lưu bản mới vào thư mục riêng, so với mốc đã chấm và báo lại các thay đổi, rủi ro cùng đường dẫn local. Không gán nhãn thủ công cho test và không tự nộp bài.
