# Chấm bài C++ và phản hồi tiếng Việt

[Đề bài](data/debai.md) · [Chuẩn bị dữ liệu](data/README.md) · [Tái lập](docs/REPRODUCE.md) · [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Kế hoạch tiếp theo](docs/KE_HOACH_TOP_1.md)

## Tìm tệp

| Thư mục | Nội dung |
|---|---|
| [data/](data/) | Đề bài, dữ liệu do lớp cấp, mức phản hồi và mẫu định dạng |
| [src/](src/) | [Ba task](src/tasks/), [luật chấm](src/grading/), [kiểm thử C++](src/probes/), [mô hình](src/models/), [thí nghiệm](src/experiments/) và [lệnh PowerShell](src/scripts/) |
| [tests/](tests/) | Kiểm thử đơn vị |
| [results/](results/) | [Nhật ký nộp bài](results/NOP_BAI/README.md), bản đã đối chiếu SHA-256 trong `NOP_BAI/01_TOT_NHAT/`, cache và kết quả chạy trong `runs/` |
| [docs/](docs/) | Báo cáo, slide, thẻ mô hình, hướng dẫn và kế hoạch |
| [archive/](archive/README.md) | Mã, lệnh chạy và tài liệu các thử nghiệm cũ |

## Kết quả public theo ảnh ngày 19/12/2026

| Task | Mã nguồn | Điểm đã ghi nhận | Hạng |
|---|---|---|---|
| Chấm rubric | [V8](src/experiments/task1_v8.py) | QWK 0,9090 (+0,0061) | 2 |
| Phân loại lỗi | [V11](src/experiments/task2_v11.py) | Macro-F1 0,3665 | 1 |
| Phản hồi tiếng Việt | [V12](src/experiments/task3_v11.py) | 0,5099 (+0,0465) | 2 |

**Hạng 1/8 public**, trung bình 1,67. Hạng chính thức phụ thuộc tập private. [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Thí nghiệm V8 và V12](docs/CAI_TIEN_V8_V12.md).

## Lấy kết quả ngay sau khi clone

[Task 1 V8](results/NOP_BAI/01_TOT_NHAT/Task1_V8_0.9090/predictions.json) · [Task 2 V11](results/NOP_BAI/01_TOT_NHAT/Task2_V11_0.3665/predictions.json) · [Task 3 V12](results/NOP_BAI/01_TOT_NHAT/Task3_V12_0.5099/predictions.json) · [ZIP cả ba](results/NOP_BAI/01_TOT_NHAT/V8_V11_V12.zip). Các tệp có sẵn trong Git. Có thể kiểm tra bằng Python 3.10+ mà không cài thêm thư viện hoặc chạy mô hình.

```bash
python -m src.verify_submissions --current
python -m src.portable_results check
```

Chỉ khi muốn xem lại các tệp trung gian, dùng `python -m src.portable_results restore`. Lệnh giữ nguyên các tệp đã có và dừng nếu nội dung khác. Kho này phải giữ riêng tư do chứa dự đoán của nhóm.

## Ứng viên chưa nộp

Ưu tiên [Task 3 V13](docs/TASK3_V13.md), sau đó cân nhắc [Task 1 V11](docs/TASK1_V11.md). [ZIP hai tệp thử](results/NOP_BAI/02_THU_NGHIEM/V11_V13.zip) nằm riêng với các tệp đã đạt điểm. [Kế hoạch](docs/KE_HOACH_TOP_1.md).

## Chạy từ thư mục gốc

Trong môi trường Python đã kích hoạt, cài thư viện và kiểm thử trước khi nạp dữ liệu.

```bash
python -m pip install -r src/requirements.txt
python -m unittest -q
```

| Khi đã có | Lệnh |
|---|---|
| Dữ liệu trong [data/](data/README.md) | `python -m src.reproduce_best --check-input` |
| Cache được tạo mới, thiếu bản nộp cũ | `python -m src.experiments.rebuild_public` để đối chiếu từng mã băm |
| Dữ liệu và bản sao ngày 19/12 | `python -m src.verify_submissions --current` |
| Dữ liệu và ba tệp nộp cũ V4/V9/V6 | `python -m src.verify_submissions` |
| Dữ liệu và cache đầy đủ từ máy cũ | `python -m src.reproduce_best --best-public` |
| Dữ liệu và môi trường Windows, WSL, Ollama để tạo lại cache | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -BestPublic` |

Xem [hướng dẫn tái lập](docs/REPRODUCE.md) để chạy từng bước, huấn luyện LoRA và xử lý tập private. Mã nguồn dùng [đường dẫn chung](src/paths.py). Git lưu các kết quả đã chọn và bản nén thí nghiệm. Mã nguồn sinh viên, dữ liệu gốc của lớp và trọng số mô hình nằm ngoài Git.

## Hồ sơ báo cáo ngày 18/12

Các bản PDF và slide ghi nhận đợt trước. [Kết quả ngày 19/12](results/BANG_XEP_HANG_3_TASK.md) được cập nhật riêng.

- Tiếng Việt · [Báo cáo](docs/BAO_CAO_VI.pdf) · [Slide](docs/SLIDES_VI.pptx) · [Thẻ mô hình](docs/MODEL_CARD_VI.md) · [Hỏi đáp](docs/HOI_DAP.md) · [Cách trình bày](docs/CACH_TRINH_BAY_VI.md)
- English · [Report](docs/REPORT_EN.pdf) · [Slides](docs/SLIDES_EN.pptx) · [Model card](docs/MODEL_CARD_EN.md) · [Q&A](docs/QA_EN.md)
- [Bảng đóng góp](docs/DONG_GOP.md) · [Bản thảo tiếng Việt](docs/BAO_CAO_VI.md) · [English draft](docs/REPORT_EN.md)
