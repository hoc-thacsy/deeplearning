# Dữ liệu và đề bài

[Đề bài môn học](debai.md) · [Yêu cầu phản biện trước đây](debai2.md) · [Hướng dẫn chạy](../docs/REPRODUCE.md)

## Dùng trên máy khác

Nhánh `main` của kho riêng đã có dữ liệu cho ba task. Sau khi clone hoặc pull, các tệp đã ở đúng vị trí. Không cần tải lại, giải nén hay chạy mô hình để lấy dữ liệu. Nếu máy cũ có thay đổi riêng trong thư mục dữ liệu, sao lưu trước khi pull.

**Phạm vi sử dụng** · Đây là bài làm sinh viên đã ẩn danh. Theo [mục 9 của đề](../debaifull.md), chỉ sử dụng cho đồ án và giữ cả kho lẫn lịch sử Git ở chế độ riêng tư. Không chia sẻ dữ liệu, mã nguồn hoặc dự đoán với nhóm khác. Tên tập public chỉ phân biệt với tập chấm riêng. Dữ liệu lớp không được cấp phép phân phối theo giấy phép mã nguồn của dự án.

| Thư mục | Nội dung |
|---|---|
| `public-test-cham-diem-phan-hoi-2-files/` | 32 bài mẫu, 328 bài public, đề, rubric, 3 bảng đầu vào mỗi tập, 2 CSV và 360 tệp C++ |
| `t3-feedback/` | Bảng mức phản hồi và mẫu định dạng Task 3 |
| `examples/` | Ví dụ định dạng Task 1 và Task 2, bỏ mã tải xuống khỏi tên tệp |
| `private/` | Chưa có dữ liệu chấm riêng. Thư mục này được loại khỏi Git |

## Kiểm tra dữ liệu

Hai ZIP gốc của bộ mẫu và public có SHA-256 đúng với phiếu tải xuống. Cả 374 tệp đã giải nén trong hai bộ đều khớp từng byte với nội dung ZIP. Kho lưu bản đã giải nén để tránh lưu trùng. ZIP và phiếu tải xuống chứa thông tin tài khoản được giữ tại máy gốc.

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

Cạnh mỗi `exams.json` cần có `label_space.json`, `task1_grading.json`, `task2_error_taxonomy.json` và `task3_feedback.json`. Sau khi cài `src/requirements.txt`, chạy `python -m src.reproduce_best --check-input` từ gốc dự án để kiểm tra mã bài, đề, CSV và mức yêu cầu. Hai bài public có mã nguồn trống từ bản gốc.

Hai tệp JSON bổ sung của Task 3 khác SHA-256 trên phiếu tải xuống. Giữ nguyên hai tệp đã dùng để chạy thí nghiệm. Trong 700 yêu cầu, toàn bộ 328 mã bài public có mức phản hồi khớp. Không dùng 372 dòng còn lại để suy ra tập private. [Ghi nhận về mã băm của gói Task 3](../archive/docs/HUONG_GIAI_QUYET.md#11-gói-bổ-sung-datat3-feedback) giải thích vì sao cần giữ bản gốc và kiểm tra thêm theo mã bài.

## Khi chỉ chuyển một phần cache

Để tái lập V4/V9/V6 từ cache, ưu tiên chuyển các mục sau bên trong `runs/`. Giữ cả tệp `evidence_inputs.sha256` của lần chạy cũ nếu có để kiểm tra dữ liệu nguồn.

- `rl/tests/`, `rl/llm/`, `rl/review/`
- `task2_v2/warnings/`, `refined/probes/`, `task13/probes/`
- `v5/synthetic/dataset.json` và `v5/synthetic/programs/`
- `v9/io/`, `v10/controls.json` và `v10/functions/`

Chạy `python -m src.handoff` để kiểm tra các tệp nộp đã lưu và xem đường dẫn trên máy hiện tại. Mỗi bản public có 328 dự đoán. Các tệp `sample_submission_*.json` chỉ minh họa một bài.
