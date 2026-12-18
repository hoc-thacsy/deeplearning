# Chấm bài C++ và phản hồi tiếng Việt

**[Bắt đầu trên máy khác và kế hoạch lên hạng 1](docs/KE_HOACH_TOP_1.md)** · **[Cài đặt và tái lập](docs/REPRODUCE.md)** · [Báo cáo 15 trang](docs/BAO_CAO_VI.pdf) · [Thẻ mô hình](docs/MODEL_CARD_VI.md) · [Slide 15 phút](docs/SLIDES_VI.pptx) · [Hỏi đáp 10 phút](docs/HOI_DAP.md)

**English** · [Report](docs/REPORT_EN.pdf) · [Model card](docs/MODEL_CARD_EN.md) · [Slides](docs/SLIDES_EN.pptx) · [Q&A](docs/QA_EN.md)

[Cách trình bày theo tiêu chí chấm](docs/CACH_TRINH_BAY_VI.md) · [Bảng đóng góp cần xác nhận](docs/DONG_GOP.md) · [Báo cáo dạng văn bản](docs/BAO_CAO_VI.md) · [Text version](docs/REPORT_EN.md)

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run_project.ps1 -BestPublic
```

**[Hạng 2/7 public](BANG_XEP_HANG_3_TASK.md)** với Task 1 V4 (0,8991, hạng 2), Task 2 V9 (0,3631, hạng 1) và Task 3 V6 (0,4802, hạng 4, đã nộp lại lúc 17:08 ngày 18/12/2026). Hạng trung bình 2,33 bằng nhóm dẫn đầu. [Bộ tệp nên giữ](NOP_BAI/README.md) gồm V4, V9 và V6. [Task 3 V7 giảm 0,0191](docs/THU_NGHIEM_13.md) so với V6. Mục tiêu gần nhất là vượt 0,4878 ở Task 3 trong khi giữ hai hạng còn lại. JSON, dữ liệu lớp và trọng số chỉ có trên máy được cấp quyền. Lệnh trên tính lại cả ba bản và đối chiếu SHA-256. Xem [hướng dẫn](docs/REPRODUCE.md) để chạy từ cache, tạo mới bằng chứng, fine-tune, nạp lại LoRA và xử lý tập private khi được cấp.

**Đánh giá V9 ngày 18/12/2026.** Qwen 0.5B fine-tune trên 439 bài tổng hợp đạt Macro-F1 0,32516 trên 32 bài thật. Mistral zero-shot đạt 0,07872, truy xuất ngoài fold đạt 0,16410. V7 đạt 0,76340 trên chính các mẫu phát triển luật. V9 sửa cách chẩn đoán khi giá trị 0 biến mất ở bài loại trùng. V9 bỏ hai lượt nhãn nhập/xuất so với V7 và tăng 0,0019 Macro-F1 trên public. LoRA là thí nghiệm riêng. Chưa có điểm private.

### Lịch sử phát triển

**Kiểm toán dữ liệu V9.** Hai đề public thiếu dấu so sánh trong ba khoảng ràng buộc, liên quan 131/328 bài. Đầu vào Task 3 mẫu có đủ nhãn Task 2 ở 32/32 bài, trường này vắng ở public. Trên mẫu, hai cách bỏ sót một nhãn đúng có cùng Micro-F1 nhưng mức giảm Macro-F1 chênh 23 lần. Xem bằng chứng và cách khắc phục ở trang 2–4 của báo cáo. Chạy `py -3.10 eda_v9.py` sau khi tái lập để kiểm tra.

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
