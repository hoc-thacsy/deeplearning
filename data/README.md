# Dữ liệu và đề bài

[Đề bài môn học](debai.md) · [Yêu cầu phản biện trước đây](debai2.md) · [Hướng dẫn chạy](../docs/REPRODUCE.md)

## Lấy kết quả trên máy mới

[Tệp nộp hiện tại](../results/NOP_BAI/01_TOT_NHAT/) đã có trong Git. Chạy `python -m src.verify_submissions --current` để xác minh ba tệp. Dùng `python -m src.portable_results restore` để xem lại các kết quả trung gian. Bảng dưới đây dành cho trường hợp muốn dùng dữ liệu gốc của lớp và chạy lại thí nghiệm.

## Chuyển từ máy cũ

Đặt các thư mục theo bảng dưới đây, tính từ gốc dự án. Giữ nguyên tên và cấu trúc bên trong mỗi thư mục.

| Nguồn | Vị trí mới | Dùng để |
|---|---|---|
| `public-test-cham-diem-phan-hoi-2-files/` | `data/public-test-cham-diem-phan-hoi-2-files/` | Đọc bài mẫu và public |
| `t3-feedback/` | `data/t3-feedback/` | Đối chiếu mức yêu cầu Task 3 |
| `sample_submission_task1*.json`, `sample_submission_task2*.json` | `data/examples/` | Xem định dạng. Mẫu Task 3 nằm trong gói `t3-feedback/` |
| `runs/` | `results/runs/` | Chạy lại từ cache |
| `NOP_BAI/01_TOT_NHAT/` | `results/NOP_BAI/01_TOT_NHAT/` | Kiểm tra ba bản đã nộp bằng SHA-256 |
| Tập private khi được cấp | `data/private/` | Đặt `exams.json` ngay trong thư mục này |

## Kiểm tra dữ liệu

Gói chính chứa hai ZIP con. Giải nén từng tệp vào thư mục cùng tên. Các tệp quan trọng nằm ở các đường dẫn sau.

```text
data/
├── public-test-cham-diem-phan-hoi-2-files/
│   ├── sample_dataset/sample_dataset/
│   │   ├── exams.json
│   │   └── submissions/
│   └── public_test_release/public_test_release/
│       ├── exams.json
│       ├── data_files/
│       └── submissions/
└── t3-feedback/task3_requested_levels.json
```

Cạnh mỗi `exams.json` cần có `label_space.json`, `task1_grading.json`, `task2_error_taxonomy.json` và `task3_feedback.json`. Chạy `python -m src.reproduce_best --check-input` từ gốc dự án để kiểm tra mã bài, đề, CSV và mức yêu cầu.

Đợt phát hành này có 32 bài mẫu và 328 bài public. Trong 700 mức yêu cầu, 328 khớp với public. [Ghi nhận về mã băm của gói Task 3](../archive/docs/HUONG_GIAI_QUYET.md#11-gói-bổ-sung-datat3-feedback) giải thích vì sao cần giữ bản gốc và kiểm tra thêm theo mã bài.

## Khi chỉ chuyển một phần cache

Để tái lập V4/V9/V6 từ cache, ưu tiên chuyển các mục sau bên trong `runs/`. Giữ cả tệp `evidence_inputs.sha256` của lần chạy cũ nếu có để kiểm tra dữ liệu nguồn.

- `rl/tests/`, `rl/llm/`, `rl/review/`
- `task2_v2/warnings/`, `refined/probes/`, `task13/probes/`
- `v5/synthetic/dataset.json` và `v5/synthetic/programs/`
- `v9/io/`, `v10/controls.json` và `v10/functions/`

Chỉ cần dữ liệu public, mức phản hồi và ba tệp thật để chạy `python -m src.verify_submissions`. Mỗi bản có 328 dự đoán. Các tệp `sample_submission_*.json` chỉ minh họa một bài.
