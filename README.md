# Chấm bài C++ và phản hồi tiếng Việt

[Đề bài](data/debai.md) · [Chuẩn bị dữ liệu](data/README.md) · [Tái lập](docs/REPRODUCE.md) · [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Kế hoạch tiếp theo](docs/KE_HOACH_TOP_1.md)

[Tải bộ báo cáo 19/12](docs/BO_NOP.zip) · [Báo cáo 14 trang](docs/BAO_CAO_VI.pdf) · [PowerPoint](docs/SLIDES_VI.pptx) · [Thẻ mô hình](docs/MODEL_CARD_VI.pdf) · [Bảng đóng góp riêng](docs/DONG_GOP.docx)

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
| Chấm rubric | [V11](src/experiments/task1_v11.py) | QWK 0,9146 (+0,0056) | 2 |
| Phân loại lỗi | [V11](src/experiments/task2_v11.py) | Macro-F1 0,3665 | 1 |
| Phản hồi tiếng Việt | [V13](src/experiments/task3_v13.py) | 0,5114 (+0,0015) | 2 |

**Hạng 1/8 public**, trung bình 1,67. Hạng chính thức phụ thuộc tập private. [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Task 1 V11](docs/TASK1_V11.md) · [Task 3 V13](docs/TASK3_V13.md).

## Lấy kết quả ngay sau khi clone

[Task 1 V11](results/NOP_BAI/01_TOT_NHAT/Task1_V11_0.9146/predictions.json) · [Task 2 V11](results/NOP_BAI/01_TOT_NHAT/Task2_V11_0.3665/predictions.json) · [Task 3 V13](results/NOP_BAI/01_TOT_NHAT/Task3_V13_0.5114/predictions.json) · [ZIP cả ba](results/NOP_BAI/01_TOT_NHAT/V11_V11_V13.zip). Các tệp có sẵn trong Git. Có thể kiểm tra bằng Python 3.10+ mà không cài thêm thư viện hoặc chạy mô hình.

```bash
python -m src.verify_submissions --current
python -m src.portable_results check
```

Chỉ khi muốn xem lại các tệp trung gian, dùng `python -m src.portable_results restore`. Lệnh giữ nguyên các tệp đã có và dừng nếu nội dung khác. Kho này phải giữ riêng tư do chứa dự đoán của nhóm.

## Ứng viên chưa nộp

[Thử nghiệm 16](docs/THU_NGHIEM_16.md) · [Task 3 V15b](results/NOP_BAI/02_THU_NGHIEM/Task3_V15b/predictions.json) khớp trọn bộ nhãn ở 18/32 bài mẫu, so với 15/32 ở V13. Chưa có điểm máy chủ. Task 1 V13 có cận trên QWK 0,92085 theo các giả định nêu trong thí nghiệm. Giữ bộ 12:01 làm mốc.

## Tái lập bộ public 12:01 bằng một lệnh

Trên Linux đã cài g++, Bubblewrap, thư viện Python và [dữ liệu lớp](data/README.md), chạy `python -m src.replay_1201`. Lệnh dùng cache trong Git và phiên bản nền, tính lại các bước cuối trong thư mục tạm và kiểm tra ba mã SHA-256. Không cần tải mô hình. Các lệnh `--best-public` và `-BestPublic` dưới đây thuộc đợt cũ 18/12.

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
