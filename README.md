# Chấm bài C++ và phản hồi tiếng Việt

**Máy mới** · [Đọc bàn giao và kế hoạch cho từng task](docs/BAN_GIAO_PC.md). Chạy `python -m src.handoff` từ gốc dự án để xác minh bộ kết quả và xem đường dẫn trên máy này. Chỉ cần Python 3.10 trở lên.

> **19/12/2026 lúc 20:21 · Hạng 1/9.** Task 2 [V13](results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) dẫn đầu với Macro-F1 0,3718 và Micro-F1 0,4938. Giữ V13. [Đối chiếu V11, V12 và V13](docs/TASK2_V12.md).
>
> **Thử nghiệm tiếp theo** · [Task 3 V16a](results/NOP_BAI/02_THU_NGHIEM/Task3_V16a/predictions.json) đã tạo sẵn, chưa có điểm máy chủ trong nhật ký. Chỉ cân nhắc thử khi còn lượt khôi phục V15b.
>
> [Hướng dẫn trên PC khác](results/NOP_BAI/README.md#task-3-v16a) · [V15b dự phòng, 0,5198](results/NOP_BAI/01_TOT_NHAT/Task3_V15b_0.5198/predictions.json). Đây là lịch riêng cho Task 3.

[Đề bài](data/debai.md) · [Chuẩn bị dữ liệu](data/README.md) · [Tái lập](docs/REPRODUCE.md) · [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Kế hoạch tiếp theo](docs/KE_HOACH_TOP_1.md)

[Bộ báo cáo theo mốc 20:21 ngày 19/12](docs/BO_NOP.zip) · [Báo cáo 14 trang](docs/BAO_CAO_VI.pdf) · [PowerPoint](docs/SLIDES_VI.pptx) · [PDF slide](docs/SLIDES_VI.pdf) · [Thẻ mô hình](docs/MODEL_CARD_VI.pdf) · [Bảng đóng góp riêng](docs/DONG_GOP.docx)

[Kiểm toán dữ liệu](docs/KIEM_TOAN_DU_LIEU.md) · [Bảng số liệu tổng hợp](results/runs/experiments/course_audit/report_2021.json) · [Kịch bản 15 phút](docs/CACH_TRINH_BAY_VI.md) · [Hỏi đáp](docs/HOI_DAP.md)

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
| Chấm rubric | [V15](src/experiments/task1_v15.py) | QWK 0,9180 (+0,0034) | 2 |
| Phân loại lỗi | [V13](src/experiments/task2_v12.py) | Macro-F1 0,3718 | 1 |
| Phản hồi tiếng Việt | [V15b](src/experiments/task3_v15.py) | 0,5198 (+0,0084) | 2 |

**Hạng 1/9 public**, trung bình 1,67. Hạng chính thức phụ thuộc tập private. [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Task 1 V15](docs/TASK1_V15.md) · [Task 3 V15b](docs/THU_NGHIEM_16.md).

## Lấy kết quả ngay sau khi clone

[Task 1 V15](results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) · [Task 2 V13](results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) · [Task 3 V15b](results/NOP_BAI/01_TOT_NHAT/Task3_V15b_0.5198/predictions.json) · [ZIP cả ba](results/NOP_BAI/01_TOT_NHAT/V15_V13_V15b.zip). Các tệp có sẵn trong Git. Có thể kiểm tra bằng Python 3.10+ mà không cài thêm thư viện hoặc chạy mô hình.

```bash
python -m src.verify_submissions --current
python -m src.portable_results check
```

Chỉ khi muốn xem lại các tệp trung gian, dùng `python -m src.portable_results restore`. Lệnh giữ nguyên các tệp đã có và dừng nếu nội dung khác. Kho này phải giữ riêng tư do chứa dự đoán của nhóm.

## Tái lập bộ public 20:21 bằng một lệnh

Trên Linux đã cài g++, Bubblewrap, thư viện Python và [dữ liệu lớp](data/README.md), chạy `python -m src.replay_1201 --current`. Lệnh dùng cache trong Git và phiên bản nền, tính lại các bước cuối trong thư mục tạm và kiểm tra ba mã SHA-256. Không cần tải mô hình. Các lệnh `--best-public` và `-BestPublic` dưới đây thuộc đợt cũ 18/12.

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

## Hồ sơ báo cáo ngày 19/12

- [Bản thảo](docs/BAO_CAO_VI.md) · [Slide PDF](docs/SLIDES_VI.pdf) · [Kịch bản 15 phút](docs/CACH_TRINH_BAY_VI.md) · [Hỏi đáp 10 phút](docs/HOI_DAP.md)
- [Kiểm toán dữ liệu và thước đo](docs/KIEM_TOAN_DU_LIEU.md) · [Số liệu tổng hợp](results/runs/experiments/course_audit/report.json)
- [Hồ sơ 18/12, bao gồm bản tiếng Anh cũ](archive/docs/2026-12-18/). Các tài liệu trong thư mục này dùng số liệu của đợt trước.
