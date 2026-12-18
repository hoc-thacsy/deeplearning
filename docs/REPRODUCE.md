# Cài đặt và tái lập

Bắt đầu với [hướng dẫn chuyển máy và kế hoạch thử nghiệm](KE_HOACH_TOP_1.md). Bộ V4, V9, V6 trùng bảng public sau lần nộp 17:08 ngày 18/12/2026.

## 1. Chuẩn bị máy

Các lệnh PowerShell dưới đây chạy từ thư mục gốc. Môi trường đã kiểm tra gồm Windows, Python 3.10.11, WSL Ubuntu 22.04, GCC C++11, Bubblewrap, Ollama và RTX 2060. Máy chỉ chạy lại ba file tốt nhất từ cache không cần CUDA. Cài WSL và Ollama trước khi tạo lại bằng chứng. Cài g++ và bubblewrap bằng trình quản lý gói của Ubuntu. Không chạy mã sinh viên nếu bài tự kiểm tra sandbox thất bại.

```powershell
py -3.10 -m pip install -r requirements.txt
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/g++ --version
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/bwrap --version
ollama list
py -3.10 -m unittest -q
```

Nếu thiếu mô hình, lấy bản cục bộ bằng `ollama pull qwen2.5-coder:1.5b` và `ollama pull mistral:latest`. So SHA-256 trên máy với bảng bên dưới. Tên thẻ có thể thay đổi theo thời gian. Dừng nếu digest khác. Không gửi dữ liệu lớp đến dịch vụ suy luận bên ngoài.

| Thành phần | Phiên bản đã kiểm tra |
|---|---|
| Qwen2.5-Coder 1.5B | `d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668` |
| Mistral 7B | `f974a74358d62a017b37c6f424fcdf2744ca02926c4f952513ddf474b2fa5091` |
| Qwen/Qwen2.5-Coder-0.5B | `8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301` |
| Trọng số nền 0.5B | `aff8914ec707fcaf9e2d4dc97197cded50b1c63e1d3a7a82e56f54d83ea47f80` |

## 2. Dữ liệu do lớp cấp

Giải nén đúng cấu trúc sau trên máy được phép sử dụng dữ liệu. Không đưa các thư mục này lên Git.

```text
public-test-cham-diem-phan-hoi-2-files/
    sample_dataset/sample_dataset/
    public_test_release/public_test_release/
        data_files/
t3-feedback/task3_requested_levels.json
```

Mỗi tập cần exams.json, label_space.json, ba JSON đầu vào task và submissions/. Lưu nguyên mã đề và tên tệp. Nhãn mẫu dùng cho huấn luyện và đánh giá. Không truyền phản hồi hay nhãn trong input Task 3 mẫu vào Task 1 hoặc Task 2.

## 3. Một lệnh tái lập các bản tốt nhất

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -BestPublic
```

Nếu thiếu thư mục kiểm thử, script gọi WSL tạo bằng chứng, Ollama tạo dự đoán và lượt xem xét tiếp theo, rồi chạy cảnh báo GCC, UBSan, ca bổ sung và sinh dữ liệu tổng hợp nếu thiếu. Khi đã có cache một phần, thêm `-Prepare` để hoàn thành các bước còn thiếu. Khi thay nguồn, công cụ hoặc phiên bản, dùng vùng làm việc sạch để tránh dùng lại kết quả cũ.

Bước cơ sở tự tính điểm và nhãn, huấn luyện lại mô hình tuyến tính của Task 3, dựng phản hồi rồi kiểm tra ba tệp. Thư mục cơ sở là `runs/reproduced/task1`, `task2` và `task3`, mỗi thư mục có predictions.json. SHA-256 phải trùng ba mã trong EXPECTED của submission_archive.py. Chạy `py -3.10 verify_submissions.py` để đối chiếu các tệp với danh mục trên máy hoặc với mã băm đã cố định khi thiếu danh mục. Tệp được tạo theo cách xuống dòng Windows. Không cần tệp dự đoán cũ hay danh mục lưu trữ để sinh kết quả.

**Kết quả cần chọn khi dùng -BestPublic.** Tham số này chạy thêm ca đối chứng V9, bộ gọi hàm V4 trong WSL và kiểm tra mã băm ba bản. Các thư mục dưới `NOP_BAI/01_TOT_NHAT/` là `Task1_V4_0.8991`, `Task2_V9_0.3631` và `Task3_V6_0.4802`. Mỗi thư mục có predictions.json. Các đầu ra Task 1 và Task 2 ở runs/reproduced chỉ là mốc V2 và V7. Bản Task 3 V7 đạt 0,4611 được giữ trong kho điểm thấp.

Đã kiểm tra trên máy hiện tại với dữ liệu và cache sẵn có. Chưa chạy lại toàn bộ từ một máy trắng. Khác phiên bản trình biên dịch, giới hạn thời gian hoặc Ollama có thể làm thay đổi kết quả. Không ghi đè file khác nội dung.

## 4. EDA, V9 và thí nghiệm LLM

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -V9
py -3.10 compare_v9.py --prompt
```

EDA lưu tại `runs/v9/eda.json`. V9 dùng ca thử đối chứng, không phụ thuộc V8. Tệp V9 nằm trong `NOP_BAI/01_TOT_NHAT/Task2_V9_0.3631/`. Lệnh so sánh dựng lại bốn phần chia, kiểm tra 64 prompt và gọi Mistral khi thiếu cache. Các bản ghi Mistral lịch sử chỉ lưu khóa prompt. Digest ở bảng là của phiên bản đang cài, không chứng minh được digest tại thời điểm tạo từng bản ghi cũ. Có thể dùng thư mục làm việc sạch để tái tạo.

Cài GPU riêng. Lệnh tải trọng số chỉ tải từ phiên bản đã ghim. Tập huấn luyện LoRA V9 gồm 439 bài tổng hợp. Chọn ngưỡng 0,5 trước đánh giá, giữ seed 42, dùng CUBLAS_WORKSPACE_CONFIG và thuật toán xác định. Không học từ tập public.

```powershell
py -3.10 -m venv .venv-gpu
.\.venv-gpu\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cu126 torch==2.14.1+cu126
.\.venv-gpu\Scripts\python.exe -m pip install -r requirements-gpu.txt
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_task2_pilot.ps1 -WeightsOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -V9 -Train -Compare
```

Dùng `-Replay` thay `-Train` để nạp lại bộ trọng số và so xác suất. Thư mục `runs/v9/controlled/` gồm adapter_head.safetensors, training.json và inference.json. Sau khi chạy lại, so số liệu ở `runs/v9/comparison.json` với báo cáo. Phiên bản GPU và hạt giống giúp giảm biến thiên, không bảo đảm số thực giống tuyệt đối trên máy khác.

### Tái lập phép so sánh Task 1 V4 và Task 3 V7

Chạy `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -BestPublic -Trials13` để tái lập thêm Task 3 V7 đã giảm điểm. Tệp này được ghi riêng tại `runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V7_0.4611.json`. Xem [số liệu và giới hạn](THU_NGHIEM_13.md).

## 5. Tập private

Chưa có dữ liệu riêng tư. Khi lớp cấp tập cùng lược đồ, đặt gốc chứa exams.json trong `private/`, tách khỏi public. Nếu đề mới hoặc mức 4 xuất hiện, cần bổ sung hỗ trợ theo đặc tả đề trước khi chạy. ID không được trùng tập mẫu. Cần giữ data_files của public để chạy lại các bài mẫu.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -Private -Prepare
```

Chế độ này giữ các cấu hình V2, V7, V6, dùng cache riêng và mức yêu cầu trong dữ liệu private. Đầu ra dự kiến `runs/private/submission/task1/predictions.json` và tương tự cho Task 2–3. Không đổi tên public thành private. Việc nộp lên hệ thống không nằm trong pipeline.

## 6. Dựng báo cáo và slide

```powershell
py -3.10 docs/render.py VI
py -3.10 docs/render.py EN
```

Nguồn văn bản và bảng trình chiếu nằm cạnh các PDF trong docs. Trình dựng dùng Arial của Windows. Số liệu là ảnh chụp thí nghiệm ngày 18/12, cần cập nhật đồng thời tài liệu và thẻ mô hình nếu chọn cấu hình mới. Không chia sẻ dữ liệu lớp, checkpoint hay tệp dự đoán với nhóm khác.
