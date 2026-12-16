# Chấm bài C++ và phản hồi tiếng Việt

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

Lệnh cuối tạo dự đoán thử trên hai bài mẫu. File này chỉ dùng để kiểm tra luồng chạy. Công cụ hiện hỗ trợ prompting, kiểm tra định dạng và đánh giá sơ bộ cho ba task. Các phần fine-tune và kiểm thử C++ cách ly được mô tả trong kế hoạch.

Repo riêng tư. Giữ bộ dữ liệu, bài làm sinh viên, kết quả và log ngoài Git. Xem [đề bài](debai.md) để biết các yêu cầu về bảo mật và liêm chính học thuật.
