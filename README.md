# Chấm bài C++ và phản hồi tiếng Việt

**25/12 lúc 00:13 · [Proof25 giảm còn 0,3779, hạng 5/15](docs/SAU_PROOF25.md).** Nếu chưa khôi phục và còn lượt, nộp lại [Task 2 Order24 · 0,3820](results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Không nộp lại Proof25. Giữ Task 3 ở 0,5320, chưa xác định tệp. Kiểm tra bằng `python3 -S -m src.handoff`.

**Dữ liệu lớp** · Kho riêng đã có [32 bài mẫu và 328 bài public](data/README.md) cho cả ba task. Sau khi clone hoặc pull, có thể dùng ngay. Giữ kho riêng tư theo mục 9 của đề. Không chia sẻ dữ liệu hoặc lịch sử Git ra ngoài nhóm.

## Lịch sử đến ngày 24/12

**24/12 · [Deep Research và kết quả thử trên cả ba task](docs/NGHIEN_CUU_24_12.md).** Giữ lượt nộp. Hai bộ trọng số LoRA đã được lưu riêng. Task 3 Evidence24 thay 8 phản hồi mức 2 và chưa có điểm public.

**24/12 · [Đối thoại Codex và Gemini Pro, kiểm tra ba task](docs/PHAN_BIEN_3_TASK_24_12.md).**

**24/12/2026 lúc 22:24 · Task 2 hạng 4/15.** Giữ [Order24 · 0,3820](results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Chỉ thử [Focus24](results/NOP_BAI/02_THU_NGHIEM/Task2_Focus24/predictions.json) nếu còn lượt khôi phục. [Trang hỏi Gemini, phản biện và kiểm chứng](docs/GEMINI_24_12.md) · [Huấn luyện LoRA và ba task](docs/THU_NGHIEM_24_12.md).

**Máy mới** · [Đọc bàn giao và kế hoạch cho từng task](docs/BAN_GIAO_PC.md). Chạy `python -m src.handoff` từ gốc dự án để xác minh bộ kết quả và xem đường dẫn trên máy này. Chỉ cần Python 3.10 trở lên.

> **23/12/2026 lúc 16:37** · Task 2 Contrast đạt 0,3798 (Micro-F1 0,5000), Task 3 Contrast đạt 0,5305. Cả hai hạng 4/15. [Điểm, tệp và hướng tiếp theo](docs/DOI_CHUNG_LOC_TRUNG.md). [Task 1 Claude V4](docs/TASK1_CLAUDE_23_12.md) đạt 0,9283.
>
> **20/12/2026 lúc 10:44 · Hạng 1/9 public, trung bình 1,33.** Task 3 V18b đạt 0,5282, tăng 0,0030 so với V16a. Task 2 V15 đạt 0,3695, thấp hơn V13 đúng 0,0023. Task 1 V15 giữ 0,9180.
>
> [Ghi chú trong mã nguồn](src/README.md) · [Tệp đã nộp và bản dự phòng](results/NOP_BAI/README.md) · [Kế hoạch tiếp theo](docs/KE_HOACH_TOP_1.md) · [Đối chiếu Task 2](docs/TASK2_V15.md) · [Đối chiếu Task 3](docs/TASK3_V18.md)

[Đề bài đầy đủ](debaifull.md) · [Chuẩn bị dữ liệu](data/README.md) · [Tái lập](docs/REPRODUCE.md) · [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Kế hoạch tiếp theo](docs/KE_HOACH_TOP_1.md)

[Bộ báo cáo ngày 23/12 · cập nhật bảng điểm và thí nghiệm Task 2](docs/BO_NOP.zip) · [Báo cáo 14 trang](docs/BAO_CAO_VI.pdf) · [PowerPoint](docs/SLIDES_VI.pptx) · [PDF slide](docs/SLIDES_VI.pdf) · [Thẻ mô hình](docs/MODEL_CARD_VI.pdf) · [Bảng đóng góp riêng](docs/DONG_GOP.docx)

[Kiểm toán dữ liệu](docs/KIEM_TOAN_DU_LIEU.md) · [Bảng số liệu tổng hợp](results/runs/experiments/course_audit/report_20261220.json) · [Kịch bản 15 phút](docs/CACH_TRINH_BAY_VI.md) · [Hỏi đáp](docs/HOI_DAP.md)

## Tìm tệp

| Thư mục | Nội dung |
|---|---|
| [data/](data/) | Đề bài, dữ liệu do lớp cấp, mức phản hồi và mẫu định dạng |
| [src/](src/) | [Ba task](src/tasks/), [luật chấm](src/grading/), [kiểm thử C++](src/probes/), [mô hình](src/models/), [thí nghiệm](src/experiments/) và [lệnh PowerShell](src/scripts/) |
| [tests/](tests/) | Kiểm thử đơn vị |
| [results/](results/) | [Nhật ký nộp bài](results/NOP_BAI/README.md), bản đã đối chiếu SHA-256 trong `NOP_BAI/01_TOT_NHAT/`, cache và kết quả chạy trong `runs/` |
| [docs/](docs/) | Báo cáo, slide, thẻ mô hình, hướng dẫn và kế hoạch |
| [archive/](archive/README.md) | Mã, lệnh chạy và tài liệu các thử nghiệm cũ |

## Kết quả public theo ảnh lúc 10:44 ngày 20/12/2026, trước V19

| Task | Mã nguồn | Điểm đã ghi nhận | Hạng |
|---|---|---|---|
| Chấm rubric | [V15](src/experiments/task1_v15.py) | QWK 0,9180 (+0,0034) | 2 |
| Phân loại lỗi | [V15](src/experiments/task2_v15.py) | Macro-F1 0,3695 · Micro-F1 0,4922 | 1 |
| Phản hồi tiếng Việt | [V18b](src/experiments/task3_v18.py) | 0,5282 (+0,0030 so với V16a) | 1 |

**Ảnh cũ ngày 20/12 · Hạng 1/9 public**, trung bình 1,33. Hạng chính thức phụ thuộc tập private. [Bảng điểm](results/BANG_XEP_HANG_3_TASK.md) · [Task 1 V15](docs/TASK1_V15.md) · [Thử nghiệm 20/12](docs/THU_NGHIEM_20.md).

[Task 2 Contrast](results/NOP_BAI/01_TOT_NHAT/Task2_Contrast_0.3798/predictions.json) · [Task 3 Contrast](results/NOP_BAI/01_TOT_NHAT/Task3_Contrast_0.5305/predictions.json). Xác minh cả hai bằng `python -m src.contrast_archive`. [Cách tái lập](docs/DOI_CHUNG_LOC_TRUNG.md).

## Các bản nền trước Contrast

[Task 1 V15](results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) · [Task 2 Hybrid](results/NOP_BAI/01_TOT_NHAT/Task2_Hybrid_0.3727/predictions.json) · [Task 3 Hybrid 2](results/NOP_BAI/01_TOT_NHAT/Task3_Hybrid2_0.5305/predictions.json). Xác minh bằng `python -m src.replay_hybrid --check`.

## Bộ nền trước Hybrid

[Ảnh lúc 10:44](results/BANG_XEP_HANG_3_TASK.md) dùng Task 2 V15. Bộ dự phòng dưới đây giữ V13 có điểm cao hơn. Lượt nộp nhầm đã được [ghi riêng](docs/RA_SOAT_NOP_NHAM_TASK2.md).

[Task 1 V15](results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) · [Task 2 V13](results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json) · [Task 3 V18b](results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json) · [ZIP cả ba](results/NOP_BAI/01_TOT_NHAT/V15_V13_V18b.zip). Các tệp có sẵn trong Git. Có thể kiểm tra bằng Python 3.10+ mà không cài thêm thư viện hoặc chạy mô hình.

```bash
python -m src.verify_submissions --current
python -m src.portable_results check
```

Chỉ khi muốn xem lại các tệp trung gian, dùng `python -m src.portable_results restore`. Lệnh giữ nguyên các tệp đã có và dừng nếu nội dung khác. Kho này phải giữ riêng tư do chứa dự đoán của nhóm.

[Đối chứng Task 1 V18 và Task 2 V16](docs/DOI_CHUNG_3_TASK_20_12.md) cùng [Task 3 V20](docs/TASK3_V20.md) là các thử nghiệm chưa có điểm public. `python -m src.handoff` kiểm tra cả ba tệp thử với phiên bản gốc tương ứng trong bộ dự phòng.

## Tái lập bộ public tốt nhất từng task

Bộ nền trước Hybrid dùng `python -m src.replay_best` trên Linux hoặc WSL sau khi [chuẩn bị dữ liệu và môi trường](docs/REPRODUCE.md). Lệnh tính lại các bước quyết định của Task 1 V15, Task 2 V13 và Task 3 V18b từ các bản nền và bằng chứng đã lưu. Kết quả nằm ở `results/runs/best_public/`. Mỗi tệp phải khớp SHA-256. [Đối chiếu đề đầy đủ và thí nghiệm V17](docs/DOI_CHIEU_DE_FULL.md).

## Mốc cũ lúc 07:00 ngày 20/12

Trên Linux đã cài g++, Bubblewrap, thư viện Python và [dữ liệu lớp](data/README.md), chạy `python -m src.replay_1201 --current`. Lệnh dùng cache trong Git và phiên bản nền, tính lại các bước cuối trong thư mục tạm và kiểm tra ba mã SHA-256. Không cần tải mô hình. Các lệnh `--best-public` và `-BestPublic` dưới đây thuộc đợt cũ 18/12.

## Chạy từ thư mục gốc

Trong môi trường Python đã kích hoạt, cài thư viện và chạy kiểm thử.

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

Xem [hướng dẫn tái lập](docs/REPRODUCE.md) để chạy từng bước, huấn luyện LoRA và xử lý tập private. Mã nguồn dùng [đường dẫn chung](src/paths.py). Kho riêng lưu dữ liệu mẫu và public, các kết quả đã chọn và bản nén thí nghiệm. Tập private chưa được cấp.

## Hồ sơ báo cáo ngày 19/12

- [Bản thảo](docs/BAO_CAO_VI.md) · [Slide PDF](docs/SLIDES_VI.pdf) · [Kịch bản 15 phút](docs/CACH_TRINH_BAY_VI.md) · [Hỏi đáp 10 phút](docs/HOI_DAP.md)
- [Kiểm toán dữ liệu và thước đo](docs/KIEM_TOAN_DU_LIEU.md) · [Số liệu tổng hợp](results/runs/experiments/course_audit/report.json)
- [Hồ sơ 18/12, bao gồm bản tiếng Anh cũ](archive/docs/2026-12-18/). Các tài liệu trong thư mục này dùng số liệu của đợt trước.
