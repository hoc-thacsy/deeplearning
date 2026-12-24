# Bàn giao cho máy khác · 25/12/2026

**25/12 lúc 00:13 · [Proof25 giảm còn 0,3779, hạng 5/15](SAU_PROOF25.md).** Nếu chưa khôi phục và còn lượt, nộp lại [Task 2 Order24 · 0,3820](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Không nộp lại Proof25. Giữ Task 3 ở 0,5320, chưa xác định tệp. Kiểm tra bằng `python3 -S -m src.handoff`.

## Lịch sử đến ngày 24/12

**24/12 · [Deep Research và kết quả thử trên cả ba task](NGHIEN_CUU_24_12.md).** Giữ lượt nộp. Hai bộ trọng số LoRA đã được lưu riêng. Task 3 Evidence24 thay 8 phản hồi mức 2 và chưa có điểm public.

**24/12 · [Đối thoại Codex và Gemini Pro, kiểm tra ba task](PHAN_BIEN_3_TASK_24_12.md).**

**24/12/2026 lúc 22:24 · Task 2 hạng 4/15.** Giữ [Order24 · 0,3820](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Chỉ thử [Focus24](../results/NOP_BAI/02_THU_NGHIEM/Task2_Focus24/predictions.json) nếu còn lượt khôi phục. [Trang hỏi Gemini, phản biện và kiểm chứng](GEMINI_24_12.md) · [Huấn luyện LoRA và ba task](THU_NGHIEM_24_12.md).

**Task 1, 23/12 lúc 16:28** · Bản **đang nộp trên bảng là Claude V6 · 0,9266**, hạng 4/15 (`claude/NOP_BAI/Task1_v6`, SHA-256 `81abf0c0d0eb`). Bản **tốt nhất vẫn là Claude V4 · 0,9283** (`3b0e95474453`). Cần rà việc tính điểm P1 trước khi chọn bản cuối. Các dòng ghi Task 1 V15 bên dưới là mốc cũ. [Đủ các lượt Task 1](TASK1_CLAUDE_23_12.md).

**Task 2 và 3, 23/12 lúc 16:37** · Cả hai bản Contrast đã nộp và cùng hạng 4/15. Tiếp tục từ [Task 2 Contrast 0,3798](../results/NOP_BAI/01_TOT_NHAT/Task2_Contrast_0.3798/predictions.json) và [Task 3 Contrast 0,5305](../results/NOP_BAI/01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json). Task 3 bằng Hybrid 2. [So sánh, thử nghiệm và hướng tiếp](DOI_CHUNG_LOC_TRUNG.md). Chạy `python -m src.contrast_archive` để kiểm tra ngay sau khi lấy mã.

Các mốc trước Contrast gồm Task 2 Hybrid · 0,3727, Task 3 Hybrid 2 · 0,5305 và Task 1 V15 · 0,9180. [Tái lập các bản nền](REPRODUCE.md) bằng `python -m src.replay_hybrid`. Các chỉ dẫn nộp cũ bên dưới chỉ dùng tra cứu lịch sử.

Trước lượt V19, Trương Long đứng **1/9 public**, hạng trung bình 1,33. [Bảng lúc 10:44](../results/NOP_BAI/03_DA_NOP/2026-12-20_1044/manifest.json) dùng Task 1 V15 · 0,9180, Task 2 V15 · 0,3695 và Task 3 V18b · 0,5282. Bảng dưới chọn **điểm cao nhất từng task trong các lượt nộp đúng tệp**, nên dùng V13 ở Task 2. Người nộp xác nhận hai phiên bản mới. Mã băm tính trên máy. Hạng chính thức phụ thuộc private.

| Task | Mốc đã chấm | Hạng | Tệp cần giữ | Đầu SHA-256 |
|---|---|---:|---|---|
| 1 | V15 · QWK 0,9180 · MAE 0,8323 | 2 | [Task1_V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) | `1a077c1536b8` |
| 2 | V13 · Macro-F1 0,3718 · Micro-F1 0,4938 | 1 | [Task2_V13](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) | `e1bb446a533e` |
| 3 | V18b · 0,5282 | 1 | [Task3_V18b](../results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json) | `d59855d5380f` |

## Mở ngay trên máy mới

[Dữ liệu](../data/README.md) đi kèm nhánh main gồm 32 bài mẫu, 328 bài public, hai CSV, bảng mức phản hồi và ví dụ nộp của cả ba task. Không cần giải nén hoặc chép dữ liệu từ máy cũ. Giữ kho riêng tư và bảo vệ cả lịch sử Git. Nếu máy cũ có bản dữ liệu đã chỉnh sửa, sao lưu bản đó trước khi pull.

Dùng tài khoản có quyền với kho riêng. Nếu chưa có dự án, chạy hai lệnh sau.

```bash
git clone --branch main https://github.com/hoc-thacsy/deeplearning.git
cd deeplearning
```

Với bản sao đã có, ở thư mục chứa README, kiểm tra nhánh và thay đổi local bằng `git status -sb`. Trên nhánh main chạy `git pull --ff-only origin main`. Nếu đang có sửa đổi riêng, lưu chúng trước hoặc dùng thư mục clone mới.

**Chạy `python -m src.handoff`** từ thư mục gốc. Trên Windows có thể thay `python` bằng `py -3`, trên Linux bằng `python3`. Lệnh chỉ đọc, dùng Python 3.10 trở lên và thư viện chuẩn. Nó in đường dẫn tuyệt đối, kiểm tra 328 mã bài mỗi task, SHA-256, ZIP dự phòng, tài liệu, bản lưu V19, các tệp thử V18, V16, V20 theo thứ tự ba task cùng tình trạng các tệp đầu vào chính. Không cần GPU, Ollama, dữ liệu lớp hoặc huấn luyện lại để lấy các kết quả đã nộp.

- [Manifest](../results/NOP_BAI/01_TOT_NHAT/manifest.json) xác định bộ dự phòng vì thư mục có cả bản cũ. [ZIP dự phòng](../results/NOP_BAI/01_TOT_NHAT/V15_V13_V18b.zip) dùng để lưu. Cổng chấm nhận một `predictions.json` đúng task.
- [Gói tài liệu](BO_NOP.zip) gồm báo cáo 14 trang, model card một trang, PPTX có ghi chú và PDF slide. [Bảng đóng góp](DONG_GOP.docx) để nhóm điền, ký riêng. [Kịch bản 15 phút](CACH_TRINH_BAY_VI.md) và [hỏi đáp 10 phút](HOI_DAP.md) dùng để tập trình bày.
- Bảng trên ghi bộ dự phòng cập nhật lúc 10:44. [Đề](../data/debai.md) tính lượt mới nhất và một lượt lỗi cũng có thể làm mất hạng. Kiểm tra lịch sử trên cổng. Các lệnh trong hướng dẫn này không gửi bài.

## Thứ tự ưu tiên nâng điểm

[Kế hoạch 21/12](KE_HOACH_TOP_1.md) ưu tiên Task 1. Ở mốc 10:44, chỉ Task 1 còn có thể cải thiện thứ hạng trực tiếp. Chưa xác nhận hạng sau V19. Kiểm tra hạn mức trên cổng trước khi thử. [Tệp từng task](../results/NOP_BAI/README.md).

### Task 3 · Khôi phục V18b nếu vẫn ở V19

Lúc 10:42, V18b đạt 0,5282, dẫn 0,0084. Bản này chỉ sửa 17 lời mức 2 về đọc tệp P1 trên nền V16a. Bộ nhãn trên 328 bài được giữ nguyên.

[So sánh tách nhóm](TASK3_V18.md) ghi V18a sửa 49 lời biên dịch và giảm 0,0023. Không ghép lại cả hai nhóm vào V18ab.

[V20 chưa có điểm public](TASK3_V20.md). Tệp này được tạo từ V18b, giữ nguyên mọi nhãn và chỉ đổi sáu phản hồi mức 3 về loại trùng. Sáu bài P1 đã đổi ở V19 trở lại nguyên văn V18b. Có thể [mở tệp thử](../results/NOP_BAI/02_THU_NGHIEM/Task3_V20/predictions.json) mà không cần chạy lại. Chỉ cân nhắc thử khi còn lượt khôi phục.

### Task 1 · Xác minh câu tiên quyết và điểm từng phần

V17 cách hạng đầu **0,0163 QWK**. V15 cách 0,0106. Mốc hiển thị để vượt 0,9286 là 0,9287. Với V15, khoảng cách theo tỷ lệ khớp lớn nhất ở độ phức tạp (0,8994 so với 0,9482) và ca biên (0,8049 so với 0,8445). Đây là hướng điều tra, chưa chỉ ra lỗi ở từng bài.

- Tạo chương trình đối chứng cho P1 với tệp gốc, tệp rút gọn và đảo thứ tự. Đối chiếu quy ước biến đếm, ngày tháng, trường lồng và chữ ký hàm với đề. Theo phép thử mới trên 21 bài qua P1, 9 bài khớp đủ ở mọi cấu hình, 3 bài khớp một phần cấu hình và 9 bài chưa khớp đủ. Chưa đủ bằng chứng để hạ đồng loạt các bài khác. P1 sai thì không cộng điểm câu phụ thuộc.
- Tách phép thử hiệu năng khỏi logic. Kiểm tra dãy tăng, toàn trùng, có số 0, có số âm và kích thước sát cận đã xác minh. Kiểm tra ghép tên bằng liệt kê tiền tố. Lặp với seed mới, hai mức tối ưu GCC. V15 lặp lại 17/20 quyết định khi đổi seed.
- So QWK, MAE, số bài lệch ít nhất ba điểm và sáu tỷ lệ khớp theo dạng đề. Bảo toàn điểm các bài không thuộc phạm vi. [Mã V15](../src/experiments/task1_v15.py) · [Bộ thử](../src/probes/task1_v15.py) · [Đối chứng P1](KIEM_TRA_V11.md).

### Task 2 · Mốc V13 là 0,3718

Task 2 V15 đạt 0,3695 lúc 10:44, Micro-F1 0,4922. Hơn hạng nhì 0,0065. [Lượt nhầm 0,3797](RA_SOAT_NOP_NHAM_TASK2.md) đã được thay thế và loại khỏi so sánh. Chưa có thông tin về phản hồi của giảng viên.

[Task 2 V15](TASK2_V15.md) thử thêm hai nhãn, giảm 0,0023 so với V13. Trước khi có Hybrid, nhóm cân nhắc khôi phục V13 để tăng khoảng cách lên 0,0088 nếu các điểm khác giữ nguyên.

V13 và V15 đều từng đứng đầu Task 2. V12 thêm nhãn mảng/chuỗi và giảm 0,0006 so với V11. V13 thêm nhãn vòng lặp ở bài khác và tăng 0,0053. Hai kết quả này cho thấy cần thử từng luật riêng. Không gộp V12 vào V13 theo mặc định.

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
python -m src.experiments.round20 --build
python -m unittest -q
```

Lệnh replay tái lập bộ lịch sử lúc 07:00, gồm V15, V13 và V16a. Kiểm tra hai lượt mới bằng python -m src.experiments.task2_v15 và python -m src.experiments.task3_v18. Lần đo trên i5-14400 mất 65,13 giây. Thời gian tùy máy. Nếu restore báo đụng tệp khác nội dung, dùng bản clone sạch để giữ các kết quả riêng. Khi sửa tài liệu, chạy `python -m src.render` rồi kiểm thử lại. [Kiểm toán](KIEM_TOAN_DU_LIEU.md) · [Cấu hình](REPRODUCE.md) · [Lịch sử điểm](../results/BANG_XEP_HANG_3_TASK.md).

**Phần còn thiếu.** Tập private chưa được cấp trong kho. Lệnh `-Private` hiện dùng các phiên bản cũ V2/V7/V6. Trước khi chấm chính thức cần chuyển các luật mới sang hàm nhận tập đầu vào, thay đường dẫn và mã băm cố định cho public, dùng cache riêng, kiểm thử lại trên dữ liệu đúng lược đồ. Không tái sử dụng 328 dự đoán public cho private. Máy hiện tại có bộ LoRA gốc ở `runs/` ngoài Git. [Kiểm tra lại mô hình](REPRODUCE.md) cho 3.600 xác suất khớp nhật ký. Bản sao Git riêng lẻ thiếu trọng số và một phần nhật ký thô.

## Lời nhắn để tiếp tục với trợ lý trên PC khác

> Đọc debaifull.md nếu có trên máy, docs/DOI_CHIEU_DE_FULL.md và docs/RA_SOAT_23_12.md. Chạy python -m src.handoff. Đọc docs/HYBRID_23_12.md. Tập trung kiểm tra P1 và dùng hai bản Hybrid nếu cần khôi phục Task 2 hoặc Task 3. Không tự gửi bài.
