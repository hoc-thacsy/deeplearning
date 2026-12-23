# Cài đặt và tái lập

[Máy mới và kế hoạch cải tiến](BAN_GIAO_PC.md) · Chạy `python -m src.handoff` để tìm đúng tệp local.

## Thí nghiệm lọc trùng

Xác minh hai tệp đã chấm trong Git bằng `python -m src.contrast_archive`. Chạy `python -m src.experiments.replay_contrast23` khi có bộ nhớ đệm. [Dữ liệu cần chuẩn bị, mô hình và cách chạy lại](DOI_CHUNG_LOC_TRUNG.md).

## Bộ public sau Hybrid

Trên Linux hoặc WSL với môi trường và dữ liệu lớp như mục dưới, chạy `python -m src.replay_hybrid`. Lệnh kiểm tra và khôi phục cache, dựng ba bản nền, rồi tính lại Hybrid cho cả hai nhiệm vụ và Hybrid 2 cho Task 3 từ kiểm thử, điểm và nhãn đã dựng. Không cần thư mục Claude. Tệp tại `results/runs/best_public/` mang tên thư mục Task1_V15, Task2_Hybrid, Task3_Hybrid và Task3_Hybrid2. Khi chỉ xác minh các tệp đã lưu, chạy `python -m src.replay_hybrid --check`. [Điểm và hai bản đã loại](HYBRID_TIEP_THEO.md).

## Tái lập riêng bộ nền V15, V13 và V18b

Sau khi đặt [dữ liệu gốc được cấp](../data/README.md) và cài g++, Bubblewrap, Python 3.10+ cùng `src/requirements.txt` trong Linux hoặc WSL, chạy từ gốc kho.

```bash
python -m src.replay_best
```

Lệnh dùng thư mục tạm mới, kiểm tra bộ lưu trữ, khôi phục cache và tính lại các quyết định cuối. Tệp dự đoán đích được loại khỏi thư mục tính toán trung gian trước khi chạy. Tệp công bố chỉ dùng làm mốc kiểm tra. Task 1 chạy V15 từ V11, Task 2 chạy V13 từ V11, Task 3 tính lại V16a từ V15b rồi dựng V18b. Trong giai đoạn Task 1 và Task 2, tiến trình từ chối mở `task3_feedback.json` và `task3_requested_levels.json`. Xem [phạm vi tái lập và kiểm tra theo đề](DOI_CHIEU_DE_FULL.md).

Đầu ra dưới `results/runs/best_public/` gồm `Task1_V15`, `Task2_V13` và `Task3_V18b`. Mỗi thư mục có `predictions.json`. Nếu một tệp có sẵn khác mã băm, lệnh dừng để bảo toàn tệp. Mỗi tệp cần khớp 328 mã public và SHA-256 của bản đã chấm. Lệnh không huấn luyện lại LoRA, không gọi LLM mới và không tạo bài private.

Hai lần kiểm tra trên WSL Ubuntu 22.04, Python 3.10.12, GCC 11.4.0 dùng NumPy 2.2.6 và scikit-learn 1.6.1. Tại máy Windows này, các công cụ nằm trong thư mục cục bộ đã loại khỏi Git. Cách gọi tương ứng từ PowerShell ở thư mục dự án là

```powershell
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/env PATH=/mnt/d/baitapthacsy/runs/tools/usr/bin:/usr/bin:/bin PYTHONPATH=/mnt/d/baitapthacsy/runs/rank23_lib /usr/bin/python3 -m src.replay_best
```

Khi đổi máy, ưu tiên cài công cụ vào môi trường Linux rồi dùng lệnh Python trên. Tên thư mục tuyệt đối ở lệnh PowerShell chỉ áp dụng cho máy này.

## Kiểm tra kết quả và báo cáo sau lượt V19

Trên bản sao Git mới, chạy các lệnh sau từ gốc dự án với Python 3.10 trở lên. Các kiểm tra này đọc tệp đã lưu và chạy được khi chưa có dữ liệu lớp.

```bash
python -m src.handoff
python -m unittest -q tests.test_course_delivery tests.test_reader_trials tests.test_task3_v20
```

[Đối chứng ba nhiệm vụ](DOI_CHUNG_3_TASK_20_12.md) ghi các thay đổi và kết quả public đã xác nhận. [V20](TASK3_V20.md) được tạo từ Task 3 V18b. Mã băm của tệp phát hành bắt đầu bằng `2c976ff7276e`. Để đo lại thời gian ở trang 13, dùng Linux có dữ liệu mẫu và public của lớp, GPU không bắt buộc. Chuẩn bị môi trường như mục tái lập 07:00, sau đó chạy lệnh dưới đây. Lệnh ghi lại tệp V20. Lưu riêng thay đổi thử nghiệm của bạn trước khi chạy.

```bash
python -m timeit -r 3 -n 1 -v -s "import subprocess, sys" "subprocess.run([sys.executable, '-m', 'src.experiments.task3_v20', '--build'], check=True)"
```

Dùng trung vị ba lần trong dòng `raw times`. Khi lập báo cáo, thời gian thực đo bằng `perf_counter` cho từng tiến trình là 9,440 giây, 9,299 giây và 9,481 giây trên Core i5-14400, Python 3.12.14, GCC 15.2.0, bốn luồng chạy thử. Thời gian bao gồm khởi động, đối chứng, biên dịch, chạy cách ly, tạo và xác minh tệp. Đầu vào là dự đoán V18b có sẵn.

Để xuất lại báo cáo, sửa [bản thảo](BAO_CAO_VI.md), [thẻ mô hình](MODEL_CARD_VI.md) hoặc [nội dung slide và lời trình bày](../src/presentation.py), rồi chạy `python -m src.render` trên Linux có Lato, LibreOffice và các thư viện tạo tài liệu. Lệnh cập nhật [gói ZIP](BO_NOP.zip). Tệp đóng góp hiện có được giữ nguyên và để ngoài gói.

## Mốc lịch sử lúc 10:42 và 10:44 ngày 20/12

Chạy `python -m src.handoff` để kiểm tra bộ lúc 10:44 trước V19 gồm V15/V15/V18b và bộ điểm cao nhất từng task V15/V13/V18b. [Task 2 V15](TASK2_V15.md) có bước tái lập riêng trong Docker. [Task 3 V18b](TASK3_V18.md) dùng V16a làm đầu vào và giữ nguyên nhãn. Dùng hai lệnh sau để xác minh các tệp đã tạo.

```bash
python -m src.experiments.task2_v15
python -m src.experiments.task3_v18
```

Nếu thiếu tệp mức phản hồi riêng, bước kiểm tra Task 3 chỉ kiểm tra các mức nhúng trong đầu vào public. Để tính lại kiểm toán lịch sử cần tệp riêng theo hướng dẫn dữ liệu. Lệnh replay bên dưới vẫn nhắm đến mốc 07:00.

## Một lệnh tính lại kết quả 07:00 ngày 20/12

Môi trường đã kiểm tra dùng Linux, Python 3.12.14, g++ 15.2 với C++11, Bubblewrap và các gói trong `src/requirements.txt`. Trên Debian hoặc Ubuntu, cài g++ và bubblewrap bằng trình quản lý gói, sau đó tạo môi trường Python và đặt [dữ liệu lớp](../data/README.md) đúng vị trí.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r src/requirements.txt
```

Lệnh tái lập ba kết quả public đã chọn là

```bash
python -m src.replay_1201 --current
```

Lệnh giải nén bằng chứng trong thư mục tạm, bỏ bản sao các đầu ra cần tính rồi chạy Task 1 V9–V11 và V15, Task 2 V11 cùng hai nhánh V12 và V13, Task 3 V13–V16a. Bỏ `--current` để tái lập mốc 12:01. Cả ba phải khớp từng byte với SHA-256 ở [manifest](../results/NOP_BAI/01_TOT_NHAT/manifest.json). Khi thiếu cách ly, hệ thống dừng. Thí nghiệm dùng dữ liệu có sẵn, kết quả kiểm thử, phiên bản nền và một số bước kiểm thử bổ sung. Lệnh không huấn luyện LoRA hay tạo lại mọi lượt LLM. Bản sao hiện tại thiếu adapter LoRA và nhật ký thô đầy đủ từ lần huấn luyện cũ.

Để chạy [kiểm toán](KIEM_TOAN_DU_LIEU.md), dùng `python -m src.portable_results restore` rồi `python -m src.experiments.course_audit`. Phép đo lấy 32 mẫu và 328 bài public. Các mô hình trong đối chứng đã ghim mã băm Mistral ở `src/experiments/compare_v9.py`, Qwen Coder ở `src/models/joint_llm.py` và `src/models/finetune_v5.py`, Qwen đánh giá mù ở `src/experiments/review_round14.py`. Seed 42.

## Lấy tệp nộp trên máy mới

Dùng tài khoản đã có quyền truy cập kho riêng tư. Sau khi clone, [ba tệp có điểm cao nhất riêng từng task](../results/NOP_BAI/01_TOT_NHAT/) và [ZIP dự phòng](../results/NOP_BAI/01_TOT_NHAT/V15_V13_V18b.zip) dùng được ngay. Hai lệnh kiểm tra bên dưới chỉ dùng Python 3.10+ và thư viện chuẩn.

```bash
git clone --branch main https://github.com/hoc-thacsy/deeplearning.git
cd deeplearning
python -m src.verify_submissions --current
python -m src.portable_results check
```

Lệnh đầu với Python xác minh SHA-256, nội dung ZIP và 328 mã bài cho mỗi task. Lệnh sau kiểm tra [danh mục](../results/portable/index.json) và từng mục trong [kho thí nghiệm](../results/portable/experiments.zip). Trên Windows có thể dùng `py -3` thay cho `python`. Không gửi ZIP cho cổng chấm, mỗi task nhận một tệp JSON.

Khi cần xem báo cáo JSON và dùng lại bằng chứng, chạy `python -m src.portable_results restore`. Lệnh giải nén vào `results/runs/`, chỉ thêm tệp còn thiếu. Nếu đã có tệp cùng tên khác nội dung, lệnh dừng trước khi ghi. Dùng thư mục clone mới để giữ riêng từng đợt. Bên trong có kết quả các ca thử GCC 11 và 15, dữ liệu tổng hợp do nhóm tạo, dự đoán trung gian, số liệu, phiếu so sánh và lịch sử thí nghiệm. Cần bổ sung [dữ liệu gốc](../data/README.md) nếu muốn chạy chương trình chấm hoặc huấn luyện lại. Kho không chứa bài nộp C++ gốc của sinh viên, trọng số tải từ Ollama, khóa đăng nhập hay môi trường Python.

Hai bản đã chấm [Task 2 V12 và V13](TASK2_V12.md) có thể kiểm tra độc lập bằng `python -m src.experiments.task2_v12` ngay sau khi clone.

Các mục sau hướng dẫn tái lập thí nghiệm lịch sử. V4/V9/V6 là bộ ngày 18/12. Tệp gốc của bộ này không còn trên máy và hai lần dựng lại khác mã băm cũ. Bộ đã chấm lúc 11:40 ngày 19/12 là V8/V11/V12.

## Bằng chứng của bộ nộp lúc 07:00 ngày 20/12

[Nhật ký chạy](../results/REPLAY_20261220.md) ghi một lần tạo lại ba tệp trên máy CPU. Khi chạy lại, thời gian thay đổi theo máy. SHA-256 của ba đầu ra phải khớp, mỗi tệp có 328 mã bài. [Báo cáo kiểm toán](KIEM_TOAN_DU_LIEU.md) giải thích các nhóm bất đồng giữa hai bộ nhãn và cách phân tích mà không xuất mã bài. Có thể đọc trực tiếp [số liệu tổng hợp](../results/runs/experiments/course_audit/report_20261220.json) trong Git.

Sau khi khôi phục cache, chạy `python -m src.experiments.round20 --build` để tạo lại ba [bản thử](THU_NGHIEM_20.md). Chạy không có `--build` để xác minh tệp đã có trên máy mới.

## 1. Chuẩn bị máy

Các lệnh PowerShell dưới đây chạy từ thư mục gốc. Môi trường đã kiểm tra gồm Windows, Python 3.10.11, WSL Ubuntu 22.04, GCC C++11, Bubblewrap, Ollama và RTX 2060. Máy chỉ chạy lại ba file tốt nhất từ cache không cần CUDA. Cài WSL và Ollama trước khi tạo lại bằng chứng. Cài g++ và bubblewrap bằng trình quản lý gói của Ubuntu. Không chạy mã sinh viên nếu bài tự kiểm tra sandbox thất bại.

```powershell
py -3.10 -m pip install -r src/requirements.txt
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/g++ --version
wsl.exe -d Ubuntu-22.04 --exec /usr/bin/bwrap --version
ollama list
py -3.10 -m unittest -q
```

Nếu thiếu mô hình, lấy bản cục bộ bằng `ollama pull qwen2.5-coder:1.5b` và `ollama pull mistral:latest`. So SHA-256 trên máy với bảng bên dưới. Tên thẻ có thể thay đổi theo thời gian. Dừng nếu digest khác. Không gửi dữ liệu lớp đến dịch vụ suy luận bên ngoài.

| Thành phần | Phiên bản đã kiểm tra |
|---|---|
| Qwen2.5 7B, hai lượt đánh giá | `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e` |
| Qwen2.5-Coder 1.5B | `d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668` |
| Mistral 7B | `f974a74358d62a017b37c6f424fcdf2744ca02926c4f952513ddf474b2fa5091` |
| Qwen/Qwen2.5-Coder-0.5B | `8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301` |
| Trọng số nền 0.5B | `aff8914ec707fcaf9e2d4dc97197cded50b1c63e1d3a7a82e56f54d83ea47f80` |

## 2. Dữ liệu do lớp cấp

Xem [bảng chuyển thư mục từ máy cũ](../data/README.md). Giải nén dữ liệu trên máy được phép sử dụng theo cấu trúc sau.

```text
data/public-test-cham-diem-phan-hoi-2-files/
    sample_dataset/sample_dataset/
    public_test_release/public_test_release/
        data_files/
data/t3-feedback/task3_requested_levels.json
```

Mỗi tập cần exams.json, label_space.json, ba JSON đầu vào task và submissions/. Lưu nguyên mã đề và tên tệp. Nhãn mẫu dùng cho huấn luyện và đánh giá. Không truyền phản hồi hay nhãn trong input Task 3 mẫu vào Task 1 hoặc Task 2.

## 3. Tái lập bộ V4/V9/V6 lịch sử

**Đã có cache từ máy cũ.** Đặt nội dung thư mục `runs/` cũ vào `results/runs/`. Với Python đã cài các thư viện trong `src/requirements.txt`, có thể tái lập từ gốc dự án trên Linux hoặc Windows.

```bash
python -m src.reproduce_best --best-public
```

Lệnh này dùng lại bằng chứng đã lưu, tính lại dự đoán V4/V9/V6 và kiểm tra mã băm. Nếu chỉ cần kiểm tra ba tệp đã có trong `results/NOP_BAI/01_TOT_NHAT/`, chạy `python -m src.verify_submissions --current`.

**Tạo bằng chứng bằng WSL và Ollama.** Dùng lệnh sau trên Windows.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -BestPublic
```

Nếu thiếu thư mục kiểm thử, script gọi WSL tạo bằng chứng, Ollama tạo dự đoán và lượt xem xét tiếp theo, rồi chạy cảnh báo GCC, UBSan, ca bổ sung và sinh dữ liệu tổng hợp nếu thiếu. Khi đã có cache một phần, thêm `-Prepare` để hoàn thành các bước còn thiếu. Khi thay nguồn, công cụ hoặc phiên bản, dùng vùng làm việc sạch để tránh dùng lại kết quả cũ.

Bước cơ sở tự tính điểm và nhãn, huấn luyện lại mô hình tuyến tính của Task 3, dựng phản hồi rồi kiểm tra ba tệp. Thư mục cơ sở là `results/runs/reproduced/task1`, `task2` và `task3`, mỗi thư mục có predictions.json. SHA-256 phải trùng ba mã trong EXPECTED của submission_archive.py. Chạy `py -3.10 -m src.verify_submissions` để đối chiếu các tệp với danh mục trên máy hoặc với mã băm đã cố định khi thiếu danh mục. Tệp được tạo theo cách xuống dòng Windows. Không cần tệp dự đoán cũ hay danh mục lưu trữ để sinh kết quả.

**Mốc lịch sử của -BestPublic.** Tham số này từng tạo bộ V4/V9/V6 đạt 0,8991, 0,3631 và 0,4802. Các thư mục lưu phiên bản này có thể vắng trên bản sao mới. Dùng `python -m src.replay_best` ở đầu tài liệu để tái lập bộ mới.

Lần tái lập trước khi chuyển máy dùng dữ liệu và cache có sẵn. Khác phiên bản trình biên dịch, giới hạn thời gian hoặc Ollama có thể làm thay đổi kết quả. Không ghi đè file khác nội dung.

## 4. EDA, V9 và thí nghiệm LLM

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -V9
py -3.10 -m src.experiments.compare_v9 --prompt
```

EDA lưu tại `results/runs/v9/eda.json`. V9 dùng ca thử đối chứng, không phụ thuộc V8. Lệnh so sánh dựng lại bốn phần chia, kiểm tra 64 prompt và gọi Mistral khi thiếu cache. Các bản ghi Mistral lịch sử chỉ lưu khóa prompt. Digest ở bảng là của phiên bản đang cài, không chứng minh được digest tại thời điểm tạo từng bản ghi cũ. Có thể dùng thư mục làm việc sạch để tái tạo.

Cài GPU riêng. Lệnh tải trọng số chỉ tải từ phiên bản đã ghim. Tập huấn luyện LoRA V9 gồm 439 bài tổng hợp. Chọn ngưỡng 0,5 trước đánh giá, giữ seed 42, dùng CUBLAS_WORKSPACE_CONFIG và thuật toán xác định. Không học từ tập public.

```powershell
py -3.10 -m venv .venv-gpu
.\.venv-gpu\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cu126 torch==2.14.1+cu126
.\.venv-gpu\Scripts\python.exe -m pip install -r src/requirements-gpu.txt
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_task2_pilot.ps1 -WeightsOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -V9 -Train -Compare
```

Dùng `-Replay` thay `-Train` để nạp lại bộ trọng số và so xác suất. Thư mục `results/runs/v9/controlled/` gồm adapter_head.safetensors, training.json và inference.json. Sau khi chạy lại, so số liệu ở `results/runs/v9/comparison.json` với báo cáo. Phiên bản GPU và hạt giống giúp giảm biến thiên, không bảo đảm số thực giống tuyệt đối trên máy khác.

### Kiểm tra LoRA gốc trên máy có bộ lưu trữ cũ

Trong PowerShell tại gốc dự án, dùng môi trường GPU ở trên và chạy riêng tiến trình sau.

```powershell
.\.venv-gpu\Scripts\python.exe -m src.replay_lora
```

Cần dữ liệu lớp, đặc trưng kiểm thử gốc, mô hình nền tại `runs/finetune/base/`, `runs/v5/synthetic/dataset.json` và ba tệp `adapter_head.safetensors`, `training.json`, `inference.json` tại `runs/v9/controlled/`. Các tệp này nằm ngoài Git. Không thay dataset bằng bản cùng tên ở `results/runs/` vì SHA-256 khác. Xem [mã kiểm tra](../src/replay_lora.py) để đối chiếu hai mã băm đã ghim.

Chế độ ngoại tuyến nạp adapter và đầu phân loại, kiểm tra cấu hình, trọng số nền và mã băm, sau đó lưu riêng `results/runs/lora_recheck/inference.json`. Trên RTX 2060, thời gian sau khi nạp là 25,27 giây. Sai lệch tuyệt đối lớn nhất trong 360 × 10 xác suất float32 bằng 0, không đổi quyết định ở ngưỡng 0,5. Phép kiểm tra này xác nhận suy luận với trọng số gốc. Muốn đo độ ổn định huấn luyện phải chạy lại từ đầu trong môi trường riêng.

### Tái lập phép so sánh Task 1 V4 và Task 3 V7

Chạy `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -BestPublic -Trials13` để tái lập thêm Task 3 V7 đã giảm điểm. Tệp này được ghi riêng tại `results/runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V7_0.4611.json`. Xem [số liệu và giới hạn](THU_NGHIEM_13.md).

## 5. Tập private

Chưa có dữ liệu riêng tư. Khi lớp cấp tập cùng lược đồ, đặt gốc chứa exams.json trong `data/private/`, tách khỏi public. Nếu đề mới hoặc mức 4 xuất hiện, cần bổ sung hỗ trợ theo đặc tả đề trước khi chạy. ID không được trùng tập mẫu. Cần giữ data_files của public để chạy lại các bài mẫu.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -Private -Prepare
```

Chế độ này giữ các cấu hình V2, V7, V6, dùng cache riêng và mức yêu cầu trong dữ liệu private. Đầu ra dự kiến `results/runs/private/submission/task1/predictions.json` và tương tự cho Task 2–3. Không đổi tên public thành private. Việc nộp lên hệ thống không nằm trong pipeline.

## 6. Dựng báo cáo và slide

Cài phông Lato, fontconfig và LibreOffice Impress trên Linux. Với môi trường Python đã cài ở trên, chạy `python -m src.render`. Nguồn nằm ở `docs/BAO_CAO_VI.md`, `docs/MODEL_CARD_VI.md` và `src/presentation.py`. Bộ [ZIP](BO_NOP.zip) có bốn tệp, gồm báo cáo 14 trang, thẻ mô hình một trang, slide PPTX kèm ghi chú và slide PDF. Mẫu Word [bảng đóng góp](DONG_GOP.docx) để riêng cho nhóm điền và ký. Trình dựng giữ nguyên tệp Word nếu đã có.
