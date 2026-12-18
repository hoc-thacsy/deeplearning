# Chấm bài C++ và phản hồi tiếng Việt

**[Cập nhật Task 2 lúc 14:44 ngày 18/12/2026](BANG_XEP_HANG_3_TASK.md)** · V8 đạt 0,3512, hạng 3/7. Khi còn lượt, ưu tiên [khôi phục V7 đạt 0,3612](NOP_BAI/01_TOT_NHAT/Task2_V7_0.3612/predictions.json).

**[Tệp nộp và nhật ký thí nghiệm](NOP_BAI/README.md)**. Ba bản tốt nhất ở `NOP_BAI/01_TOT_NHAT` gồm Task 1 V2 (0,8973), Task 2 V7 (0,3612) và Task 3 V6 (0,4802). Chạy `py -3.12 verify_submissions.py` để kiểm tra ba tệp. `py -3.12 task2_v8.py` chỉ đối chiếu V8 trong kho và ghi báo cáo.

[Thí nghiệm Task 1 V2 và Task 3 V5](DOI_CHIEU_TASK1_TASK3.md). Chạy `py -3.10 evaluate_task13.py` khi đã có cache. Chạy `py -3.12 audit_task3_drop.py` để đối chiếu hai tệp Task 3.

[Đối chiếu Task 2 V1–V6 trước lần cập nhật bảng mới nhất](DOI_CHIEU_TASK2.md). Chạy `py -3.10 compare_task2_versions.py` với dữ liệu và cache hiện có để kiểm tra lại.

[Task 2 V5 và Task 3 V4](BAO_CAO_THUC_NGHIEM_V5.md) gồm bộ sinh dữ liệu C++ tổng hợp được kiểm chứng bằng sandbox, mô hình học từ bằng chứng kết hợp với luật, kiểm tra phản hồi nhiều lớp và LoRA trên GPU. Đọc thêm [phản biện Codex và Claude](PHAN_BIEN_CODEX_VA_CLAUDE.md) và [lộ trình hoàn thiện](LO_TRINH_HOAN_THIEN_DO_AN.md). Chạy `.\run_v5.ps1` để tái lập thí nghiệm cũ.

Thí nghiệm cũ [Task 2 V4 và Task 3 V3](CAI_TIEN_V4.md). Chạy `.\run_v4.ps1 -FromCache` để tái lập. Trên 32 bài mẫu, Task 2 đạt Macro-F1 0,7634 so với 0,7522 của V3.

Đọc [báo cáo chuẩn hóa và so sánh LoRA với RL](BAO_CAO_TASK2_LORA_RL.md) để xem kết quả trên 32 bài có nhãn và lộ trình cho ba task. Với dữ liệu và cache trên máy hiện tại, chạy `.\run_task2_joint.ps1` để tái lập. Dùng `.\run_task2_joint.ps1 -CheckOnly` để kiểm tra lại kết quả đã lưu.

**Task 2 v3 đạt 0,3484 trên public.** Xem [phân tích lỗi, thí nghiệm LoRA và kế hoạch tiếp theo](KE_HOACH_TASK2_FINETUNE.md). Hai cấu hình LoRA được đánh giá cục bộ và chưa dùng để nộp.

Xem [thử nghiệm Task 2 V3 và Task 3 V2](CAI_TIEN_TASK_2_3.md). Các đường dẫn `runs/` trong tài liệu cũ mô tả lúc sinh tệp. Tra vị trí lưu hiện tại bằng [danh mục SHA-256](runs/KHO_KHONG_NOP/danh_muc.csv).

Các mốc trước gồm [thử nghiệm bandit cho ba task](KET_QUA_RL.md) và [Task 2 v2](TASK2_V2.md).

Đọc [hướng giải và số liệu thực nghiệm](HUONG_GIAI_QUYET.md). Đi thẳng tới [mục 7 để chạy thử](HUONG_GIAI_QUYET.md#7-chạy-nhanh-kiểm-thử-từng-bước-và-quyết-định-đổi-hướng) hoặc [mục 8 để xem kết quả](HUONG_GIAI_QUYET.md#8-kết-quả-chạy-thử-cục-bộ).

**Task 3** có bảng 700 mức phản hồi trong gói `t3-feedback/`. Cả 328 bài public đều khớp mức yêu cầu. Xem [mục 1.1](HUONG_GIAI_QUYET.md#11-gói-bổ-sung-t3-feedback) để phân biệt số yêu cầu với số bài có mã nguồn và bước 1 ở mục 7 để chạy kiểm tra `--levels`.

### Kiểm tra nhanh trên Windows

```powershell
py -3.12 -m unittest -v
py -3.12 quickcheck.py --help
```

Hai lệnh trên chỉ cần thư viện chuẩn Python. Để chạy mô hình, chuẩn bị dữ liệu được cấp riêng theo mục 1, mở Ollama cục bộ với `mistral:latest`, rồi chạy từ thư mục gốc của repo.

```powershell
py -3.12 quickcheck.py audit
$run = "runs/" + (Get-Date -Format "yyyyMMdd-HHmmss")
py -3.12 quickcheck.py run --task 1 --variant checklist --per-exam 1 --file "$run/demo.json"
```

Lệnh cuối tạo dự đoán thử trên hai bài mẫu để kiểm tra luồng chạy. Quy trình đầy đủ có kiểm thử C++ cách ly và chạy Qwen cục bộ. Chạy `.\run_task2_pilot.ps1` riêng cho thí nghiệm fine-tune khi có dữ liệu và môi trường ở mục 5 của kế hoạch.

Repo riêng tư. Giữ bộ dữ liệu, bài làm sinh viên, kết quả và log ngoài Git. Xem [đề bài](debai.md) để biết các yêu cầu về bảo mật và liêm chính học thuật.
