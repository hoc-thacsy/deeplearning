# Lịch sử phát triển

[Hướng dẫn hiện hành](../README.md) · [Các thí nghiệm cũ](experiments/) · [Kịch bản PowerShell cũ](scripts/) · [Tài liệu theo phiên bản](docs/)

Các con số dưới đây ghi lại thời điểm thử nghiệm. Chạy lệnh từ thư mục gốc dự án. Một số thí nghiệm cần dự đoán hoặc cache cũ.

**Kiểm toán dữ liệu V9.** Hai đề public thiếu dấu so sánh trong ba khoảng ràng buộc, liên quan 131/328 bài. Đầu vào Task 3 mẫu có đủ nhãn Task 2 ở 32/32 bài, trường này vắng ở public. Trên mẫu, hai cách bỏ sót một nhãn đúng có cùng Micro-F1 nhưng mức giảm Macro-F1 chênh 23 lần. Xem bằng chứng và cách khắc phục ở trang 2–4 của báo cáo. Chạy `py -3.10 -m src.experiments.eda_v9` sau khi tái lập để kiểm tra.

[Thí nghiệm Task 1 V2 và Task 3 V5](docs/DOI_CHIEU_TASK1_TASK3.md). Chạy `py -3.10 -m archive.experiments.evaluate_task13` khi đã có cache. Chạy `py -3.12 -m archive.experiments.audit_task3_drop` để đối chiếu hai tệp Task 3.

[Đối chiếu Task 2 V1–V6 trước lần cập nhật bảng mới nhất](docs/DOI_CHIEU_TASK2.md). Chạy `py -3.10 -m archive.experiments.compare_task2_versions` với dữ liệu và cache hiện có để kiểm tra lại.

[Task 2 V5 và Task 3 V4](docs/BAO_CAO_THUC_NGHIEM_V5.md) gồm bộ sinh dữ liệu C++ tổng hợp được kiểm chứng bằng sandbox, mô hình học từ bằng chứng kết hợp với luật, kiểm tra phản hồi nhiều lớp và LoRA trên GPU. Đọc thêm [phản biện Codex và Claude](docs/PHAN_BIEN_CODEX_VA_CLAUDE.md) và [lộ trình hoàn thiện](docs/LO_TRINH_HOAN_THIEN_DO_AN.md). Chạy `.\archive\scripts\run_v5.ps1` để tái lập thí nghiệm cũ.

Thí nghiệm cũ [Task 2 V4 và Task 3 V3](docs/CAI_TIEN_V4.md). Chạy `.\archive\scripts\run_v4.ps1 -FromCache` để tái lập. Trên 32 bài mẫu, Task 2 đạt Macro-F1 0,7634 so với 0,7522 của V3.

Đọc [báo cáo chuẩn hóa và so sánh LoRA với RL](docs/BAO_CAO_TASK2_LORA_RL.md) để xem kết quả trên 32 bài có nhãn và lộ trình cho ba task. Với dữ liệu và cache trên máy hiện tại, chạy `.\archive\scripts\run_task2_joint.ps1` để tái lập. Dùng `.\archive\scripts\run_task2_joint.ps1 -CheckOnly` để kiểm tra lại kết quả đã lưu.

**Task 2 v3 đạt 0,3484 trên public.** Xem [phân tích lỗi, thí nghiệm LoRA và kế hoạch tiếp theo](docs/KE_HOACH_TASK2_FINETUNE.md). Hai cấu hình LoRA được đánh giá cục bộ và chưa dùng để nộp.

Xem [thử nghiệm Task 2 V3 và Task 3 V2](docs/CAI_TIEN_TASK_2_3.md). Các đường dẫn `results/runs/` trong tài liệu cũ mô tả lúc sinh tệp. Tra vị trí lưu hiện tại bằng [danh mục SHA-256](../results/runs/KHO_KHONG_NOP/danh_muc.csv).

Các mốc trước gồm [thử nghiệm bandit cho ba task](docs/KET_QUA_RL.md) và [Task 2 v2](docs/TASK2_V2.md).

Đọc [hướng giải và số liệu thực nghiệm](docs/HUONG_GIAI_QUYET.md). Đi thẳng tới [mục 7 để chạy thử](docs/HUONG_GIAI_QUYET.md#7-chạy-nhanh-kiểm-thử-từng-bước-và-quyết-định-đổi-hướng) hoặc [mục 8 để xem kết quả](docs/HUONG_GIAI_QUYET.md#8-kết-quả-chạy-thử-cục-bộ).

**Task 3** có bảng 700 mức phản hồi trong gói `data/t3-feedback/`. Cả 328 bài public đều khớp mức yêu cầu. Xem [mục 1.1](docs/HUONG_GIAI_QUYET.md#11-gói-bổ-sung-t3-feedback) để phân biệt số yêu cầu với số bài có mã nguồn và bước 1 ở mục 7 để chạy kiểm tra `--levels`.
