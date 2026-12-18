# Tiếp tục trên máy khác • Mục tiêu hạng 1

**Mốc 17:08 ngày 18/12/2026** · [Bốn bảng điểm](../BANG_XEP_HANG_3_TASK.md) · [Nhật ký và tệp](../NOP_BAI/README.md) · [Cài đặt đầy đủ](REPRODUCE.md)

Trương Long xếp **2/7**. Hạng của ba task là **2, 1, 4**, cùng tổng 7 với nhóm đầu **1, 5, 1**. Đề chưa nêu cách phá hòa. Task 3 V6 đã được nộp lại và đạt 0,4802. Giữ nguyên cả ba bản đang hiển thị. Ưu tiên thử Task 3 vì chỉ cần lên một hạng ở đây để vượt nhóm đầu nếu các điểm khác giữ nguyên.

| Thay đổi riêng một task | Hiện tại | Mốc nhắm tới | Cần tăng | Ba hạng mới | Trung bình |
|---|---:|---:|---:|---|---:|
| Task 3 lên thứ ba | 0,4802 | 0,4879 | +0,0077 | 2, 1, 3 | 2,00 |
| Task 3 lên thứ hai | 0,4802 | 0,5024 | +0,0222 | 2, 1, 2 | 1,67 |
| Task 3 lên thứ nhất | 0,4802 | 0,5199 | +0,0397 | 2, 1, 1 | 1,33 |
| Task 1 lên thứ nhất | 0,8991 | 0,9287 | +0,0296 | 1, 1, 4 | 2,00 |

Mỗi mục tiêu cao hơn đối thủ một đơn vị ở chữ số thập phân thứ tư. Đây là phép tính trên bảng đang hiển thị. Điểm Task 3 và QWK có thang đánh giá khác nhau. Chưa biết điểm riêng từng bài hoặc quy tắc làm tròn nội bộ. Điểm chính thức phụ thuộc tập private.

## 1. Mở dự án trên máy mới

Từ PowerShell, dùng tài khoản có quyền đọc repository. Chọn thư mục cha chưa có thư mục `deeplearning`.

```powershell
git clone --branch main https://github.com/hoc-thacsy/deeplearning.git
Set-Location .\deeplearning
git log -1 --oneline
py -3.10 -m pip install -r requirements.txt
py -3.10 -m unittest -q
git switch -c experiment/task3-v8
```

Nếu đã clone trên máy đó, kiểm tra `git status -sb`, bảo lưu thay đổi đang làm rồi chạy `git switch main` và `git pull --ff-only origin main`. Có thể sửa code và chạy kiểm thử đơn vị ngay khi có Python 3.10 cùng các thư viện. Tệp JSON, mã sinh viên, cache, mô hình, môi trường Python và checkpoint nằm ngoài Git.

Để tái lập, đặt lại dữ liệu được cấp quyền theo [mục 2](REPRODUCE.md#2-dữ-liệu-do-lớp-cấp), kể cả `t3-feedback/task3_requested_levels.json`. Cài WSL Ubuntu 22.04, g++, Bubblewrap và Ollama theo hướng dẫn. Nếu chuyển cache giữa hai máy được phép dùng dữ liệu, dùng kênh riêng, giữ nguyên đường dẫn dưới `runs/`, phiên bản mô hình và dấu kiểm tra đầu vào. Khi thiếu một phần cache, thêm `-Prepare`. Khi dữ liệu hoặc phiên bản thay đổi, tạo lại từ thư mục sạch. Không chạy mã sinh viên ngoài sandbox.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -BestPublic
py -3.10 verify_submissions.py
py -3.10 audit_task3_v6.py
```

Đối chiếu các tiền tố SHA-256 sau khi trình kiểm tra xác nhận đủ 328 mã mỗi tệp. Nếu sai, dừng và xem lại dữ liệu, cache, phiên bản công cụ và xuống dòng Windows. Không sửa mã băm kỳ vọng để bỏ qua sai lệch.

| Thư mục trong `NOP_BAI/01_TOT_NHAT/` | Đầu SHA-256 của `predictions.json` |
|---|---|
| Task1_V4_0.8991 | `0599058723da` |
| Task2_V9_0.3631 | `43c5af99c66d` |
| Task3_V6_0.4802 | `1910aca66d2a` |

`-Private` vẫn dùng V2, V7, V6. Chỉ xem xét chuyển các thay đổi public sau khi thử với cấu trúc và điều kiện của tập riêng tư được cấp. Các lệnh trên không gửi bài.

## 2. Task 3 V8 • Thử từng thay đổi từ V6

**Bắt đầu ở [audit_task3_v6.py](../audit_task3_v6.py).** Lệnh này chỉ đọc dữ liệu cục bộ, đối chiếu văn bản Level 2 với [bộ sinh V6](../task3_v6.py) rồi in số liệu gộp. Trong 163 phản hồi Level 2, 73 bài không biên dịch được. Trong 90 bài biên dịch được có 26 bài battle, 20 bài cây, 15 bài danh sách, 24 bài tên đăng nhập và 5 bài loại trùng.

V7 đã sửa 57 phản hồi biên dịch, giảm lặp số dòng từ 60 xuống 3. F1 tập từ trên 18 mẫu tăng 0,26005 → 0,26268 nhưng điểm public giảm 0,0191. Không dùng riêng độ trùng từ hoặc độ ngắn để chọn ứng viên. V5 đổi cả văn bản và nhãn nên khó quy nguyên nhân. Xem [đối chứng V7](THU_NGHIEM_13.md).

| Thử nghiệm độc lập | Bằng chứng ở V6 | Việc cần lập trình và kiểm tra |
|---|---|---|
| A · Tên đăng nhập | 21/24 phản hồi chứa ít nhất một câu mẫu từ `LABEL_SENTENCE`. Có 5 bài mà cùng triệu chứng xuất hiện ít nhất hai lượt kiểm tra nhưng thiếu cụm mô tả nguyên văn của bộ sinh. | Trong nhánh riêng của `single_v4`, ưu tiên mô tả đúng một triệu chứng đã xác nhận bằng hai đầu vào khác nhau. Tách kết quả ghép sai tiền tố (2), ghép hợp lệ nhưng chưa nhỏ nhất (2) và tiền tố thừa (1). Kiểm tra ngữ nghĩa trước khi thay câu chung. Giữ V6 nếu câu cũ đã diễn đạt đủ. |
| B · Hàm sau P1 | [Bộ kiểm tra V4](../probe_task1_v4.py) đo thêm 7 hàm trên 3 bài Level 2. Hai hàm qua tất cả ca, năm hàm trượt ít nhất một ca. Một hàm khác vẫn chưa đo được. | Từ V6 gốc, dùng kết quả kiểm tra độc lập trong `later_parts` khi P1 cho phép và trạng thái cũ chưa biết. Phân biệt sai kết quả với dừng bất thường. Chỉ mô tả hành vi quan sát được. Bỏ qua hàm chưa đo được. |
| C · Mở rộng nếu A và B quá hẹp | 61 bài Level 2 biên dịch được thuộc ba dạng nhiều phần. Nhóm B chỉ bao phủ ba bài trong số này. | Tách theo từng dạng, kiểm tra riêng lỗi đọc thiếu bản ghi, sai thứ tự và sai trường dữ liệu bằng các tệp đối chứng chỉ đổi một thuộc tính. Đo tỷ lệ chẩn đoán khớp lỗi đã cài và số bài đúng bị báo sai trước khi sinh phản hồi. |

Các số đếm trên chỉ khoanh vùng cần kiểm tra. Hai lượt thử có thể trùng đầu vào. Thiếu cụm nguyên văn có thể do cách diễn đạt tương đương. Để thấy giới hạn phạm vi, giả sử điểm là trung bình đều trên 328 bài thì mức tăng 0,0077 cần tổng cải thiện 2,5256. Nếu chỉ đổi năm bài, mỗi bài phải tăng trung bình khoảng 0,5051. Chưa có công thức chấm để xác nhận giả định này. Dùng A và B để kiểm tra giả thuyết trước khi cân nhắc một lượt nộp.

### Điều kiện chọn ứng viên

1. Tạo `task3_v8.py` riêng và ghi thử vào `runs/experiments/task3_v8/`. Dùng V6 làm đối chứng cho từng biến thể. Giữ cố định seed 42 và phiên bản công cụ. Tự động xử lý toàn bộ bài, không gán quy tắc theo mã sinh viên.
2. So sánh theo mã bài. Giữ đủ 328 tập nhãn, 115 văn bản Level 1, 50 văn bản Level 3 và 73 phản hồi Level 2 không biên dịch được. Mọi thay đổi phải có bằng chứng khớp nhóm thử. Dùng `quickcheck.validate`, `feedback_audit.audit` và `guided_feedback.leakage`. Loại bản có vi phạm mức, mã sửa hoặc lời giải.
3. Chuẩn bị cặp chương trình đúng và sai đã biết nguyên nhân. Chia theo chương trình gốc để tránh biến thể cùng nguồn xuất hiện ở cả hai phía. Báo cáo số chẩn đoán đúng, bỏ sót và báo sai theo dạng đề, kèm số bài thực sự đổi. Yêu cầu có cải thiện ở nhiều gốc, không tăng báo sai trên đối chứng đúng. Nếu thiếu bằng chứng, giữ V6.
4. Ghi kết quả từng thử nghiệm vào [nhật ký](../NOP_BAI/README.md) và [báo cáo](BAO_CAO_VI.md). Ghi rõ bản đối chứng, số bài thay đổi, mã băm, điểm mẫu, điểm public nếu có và lý do giữ hoặc loại. Theo [đề](../debai.md), public giới hạn hai lượt mỗi ngày mỗi nhóm. Kiểm tra số lượt thực tế và dành một lượt quay lại V6 khi cần.

## 3. Task 1 V5 và Task 2 V9

**Task 1.** V4 đạt QWK 0,8991 và MAE 0,9848. Hạng đầu đạt 0,9286 và 0,7744. Khoảng cách tỷ lệ đúng ở độ phức tạp và ca biên tương đương chênh lệch ròng khoảng 24 và 16 trên 328 bài. Chưa biết chính xác bài nào sai. V3 từng trừ điểm theo thời gian và mất 0,0038 QWK so với V2. Không áp dụng lại quy tắc đó hàng loạt.

- V5a kiểm tra giao diện và điều kiện P1 bằng cặp tệp có cùng bản ghi nhưng khác tham số khởi tạo, rồi đo riêng nhóm sai tổng từ ba điểm trở lên. Giữ quy định tiên quyết. Trên mẫu, 5/6 sai số lớn ở V2 thuộc danh sách liên kết.
- V5b tách ca biên và độ phức tạp. Thử dữ liệu rỗng khi hợp lệ, một phần tử, lặp và giới hạn đề. Đối chiếu tăng trưởng số phép toán trên nhiều kích thước với cấu trúc mã. Đánh giá QWK, MAE và sáu chiều trên các nhóm giữ lại. Dùng [cận QWK](../task1_v4.py) để sàng lọc thay đổi quá nhỏ nếu cùng thang và giả định chấm. Mốc 0,9000 vẫn chỉ đứng thứ hai.

**Task 2.** Giữ V9. Macro-F1 0,3631 chỉ hơn 0,0001 dù Micro-F1 0,4867 thấp hơn 0,5077 của nhóm thứ hai. Nếu họ vượt lên và các hạng khác giữ nguyên, ngay cả khi Task 3 lên hạng ba thì trung bình của mình cũng chỉ về 2,33. Chỉ thử ngoại tuyến trên các nhãn có đủ đối chứng độc lập. Đo Macro-F1 theo từng nhãn và loại lần lượt từng chương trình gốc. V9 đã mất toàn bộ lợi thế tổng hợp khi bỏ một gốc. Cấm dùng trường feedback làm đầu vào Task 1 và Task 2.
