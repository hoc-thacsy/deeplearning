# Chấm bài C++ và phản hồi tiếng Việt

**Mới nhất: [Task 2 v5 và Task 3 v4](BAO_CAO_THUC_NGHIEM_V5.md).** Có bộ sinh dữ liệu C++ tổng hợp được kiểm chứng bằng sandbox, mô hình học từ bằng chứng kết hợp với luật, kiểm tra phản hồi nhiều lớp và LoRA trên GPU. Đọc thêm [phản biện Codex và Claude](PHAN_BIEN_CODEX_VA_CLAUDE.md) và [lộ trình hoàn thiện](LO_TRINH_HOAN_THIEN_DO_AN.md). Chạy `.\run_v5.ps1`. File nộp thử nằm trong `runs/v5/task2/` và `runs/v5/task3/`, chưa nộp leaderboard.

Bản trước: [Task 2 v4 và Task 3 v3](CAI_TIEN_V4.md). Chạy `.\run_v4.ps1 -FromCache`. Hai file nộp thử nằm trong `runs/v4/task2/` và `runs/v4/task3/`. Trên 32 bài mẫu, Task 2 đạt Macro-F1 0,7634 so với 0,7522 của v3. Phản hồi Task 3 viết theo cách của giảng viên.

Đọc [báo cáo chuẩn hóa và so sánh LoRA với RL](BAO_CAO_TASK2_LORA_RL.md) để xem kết quả trên 32 bài có nhãn và lộ trình cho ba task. Với dữ liệu và cache trên máy hiện tại, chạy `.\run_task2_joint.ps1` để tái lập. Dùng `.\run_task2_joint.ps1 -CheckOnly` để kiểm tra lại kết quả đã lưu.

**Task 2 v3 đạt 0,3484 trên public.** Xem [phân tích lỗi, thí nghiệm LoRA và kế hoạch tiếp theo](KE_HOACH_TASK2_FINETUNE.md). Hai cấu hình LoRA được đánh giá cục bộ và chưa dùng để nộp.

Xem [hướng dẫn chạy, kiểm thử và nộp Task 2 v3 và Task 3 v2](CAI_TIEN_TASK_2_3.md). Chạy `.\run_refined.ps1 -FromCache` khi đã có đủ kết quả trung gian trên máy. Hai file nộp riêng nằm trong `runs/refined/task2/` và `runs/refined/task3/`.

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
