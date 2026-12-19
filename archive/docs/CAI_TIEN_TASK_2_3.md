# Task 2 v3 và Task 3 v2 ngày 17/12/2026

> Tài liệu lịch sử. [Chọn tệp nộp theo điểm mới nhất](../../results/NOP_BAI/README.md).

**Cập nhật sau khi nộp.** Task 2 v3 đạt 0,3484. Giữ v3 làm mốc thay cho v2. Xem [kiểm tra và thí nghiệm LoRA tiếp theo](KE_HOACH_TASK2_FINETUNE.md). Các mục dưới đây ghi lại thời điểm chuẩn bị bản nộp.

## Chọn file để nộp

Mốc public do người dùng cung cấp là 0,8892 cho Task 1, 0,3125 rồi 0,3292 cho Task 2 và 0,4756 cho Task 3. Giữ nguyên Task 1. Hai bản mới chưa nộp, chưa có điểm public. Khi chỉ có một nhóm tham gia, hạng nhất chưa cho biết mức độ cạnh tranh.

| Bảng | File thử mới trên máy | File để quay lại nếu giảm điểm |
|---|---|---|
| Task 2 | [v3](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V3_0.3484.json) | [v2](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task2_V2_0.3292.json) |
| Task 3 | [v2](../../results/runs/KHO_KHONG_NOP/CHUA_CO_DIEM/Task3_V2.json) | [v1](../../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V1_0.4756.json) |

1. Kiểm tra số lượt còn lại. Theo đề, mỗi nhóm có 2 lượt mỗi ngày và bảng tính bài mới nhất. Nộp sai định dạng vẫn mất lượt.
2. Thử Task 2 trước. Chọn đúng file trong thư mục `results/runs/refined/task2/` và ghi lại điểm. Nếu điểm thấp hơn 0,3292, ưu tiên dùng lượt còn lại để khôi phục bản cũ khi cần giữ điểm. Kiểm tra riêng các quy tắc mới cho bài mảng và chuỗi trước khi thử tiếp.
3. Thử Task 3 ở bảng riêng khi còn lượt. Chọn file trong `results/runs/refined/task3/`. Nếu dưới 0,4756, giữ bản cũ làm mốc và thử tách riêng tác động của thay đổi nhãn và thay đổi cách diễn đạt ở lần sau. Hai bảng chấm riêng. Chưa có bằng chứng điểm của bảng này dự báo được điểm bảng kia.

## Kiểm tra trên máy

Từ thư mục gốc, nếu đã có đủ dữ liệu và kết quả trung gian, chạy PowerShell như sau.

```powershell
.\archive\scripts\run_refined.ps1 -FromCache
```

Lệnh chạy kiểm thử, sinh hai JSON và kiểm tra từng bảng bằng `quickcheck.py`. Cần thấy 328 dòng hợp lệ ở mỗi bảng và 328 mức phản hồi khớp ID. Xem [báo cáo cục bộ](../../results/runs/refined/report.json) để kiểm tra thay đổi theo nhãn. File public không có nhãn thật.

Khi chạy lần đầu, chuẩn bị [dữ liệu được cấp riêng](HUONG_GIAI_QUYET.md), Python 3.12 trên Windows, WSL Ubuntu 22.04 có g++ 11, Python 3.10+, Bubblewrap, thư viện UBSan và Ollama cục bộ có `qwen2.5-coder:1.5b`. Đặt `data/t3-feedback/task3_requested_levels.json` bên cạnh các thư mục dữ liệu theo hướng dẫn. Chạy từ thư mục sạch khi đổi dữ liệu, mô hình hoặc bộ thử để tránh dùng kết quả cũ.

```powershell
.\archive\scripts\run_refined.ps1 -Port 11434
```

Đổi cổng nếu Ollama dùng cổng khác. Lệnh tạo các mốc cũ nếu thiếu, thu thập cảnh báo GCC, chạy chẩn đoán bổ sung trong Bubblewrap và thực hiện các bước kiểm tra trên. Khi đã có đủ mốc cũ, lệnh giữ nguyên file đã nộp. Các file trong `results/runs/refined/` được tạo lại. Mã C++ có hành vi không xác định hoặc vượt thời gian có thể cho kết quả khác giữa hai lần chạy mới.

## Task 2

Dùng lại kết quả Qwen cục bộ và [bản 2](TASK2_V2.md). Bản 3 bổ sung 12 ca Armstrong, 8 ca ghép tên và 5 ca loại trùng ngoài bộ thử gốc. Bộ thử phân biệt thiếu số lượng, sai thứ tự, còn phần tử lặp và ghép tiền tố hợp lệ nhưng chưa nhỏ nhất. Với CSV, kiểm tra từng nhóm trường khi tên đã khớp. UBSan và kiểm tra thư viện C++ giúp phát hiện truy cập vượt giới hạn, lỗi con trỏ và hàm thiếu giá trị trả về. Không tự gán lỗi logic chỉ vì tràn số khi đầu ra vẫn đạt các ca gốc.

| Đo trên 32 bài mẫu | v2 | v3 |
|---|---:|---:|
| Macro-F1 trên 10 nhãn | 0,70786 | 0,75221 |
| Micro-F1 | 0,74747 | 0,82222 |
| F1 lỗi logic | 0,7333 | 0,8462 |
| F1 lỗi vòng lặp | 0,5333 | 0,7273 |
| F1 lỗi hàm | 0,6667 | 0,6154 |

Nhãn của 46/328 bài public thay đổi. Bộ mẫu đã được dùng để chọn quy tắc, chỉ có hai dạng đề và không có mẫu dương cho lỗi edge case. F1 lỗi hàm giảm vì có thêm một dự đoán dương sai so với nhãn mẫu. Giữ tín hiệu thiếu giá trị trả về vì bộ kiểm tra bắt được khi chạy. Cần kiểm chứng bằng dữ liệu độc lập. Lượt này không huấn luyện lại bandit hay trọng số Qwen. Yêu cầu fine-tune mô hình open-weight của đồ án vẫn cần làm riêng.

## Task 3

Bản mới dùng nhãn của Task 2 v3, thay đổi 304 phản hồi. Trước đây, Task 2 v2 và Task 3 v1 lệch nhãn 58 bài. Hai file mới khớp nhãn cả 328 bài. Chỉ dùng mức phản hồi sau khi phân loại Task 2 xong.

- Level 1 có 115 bài. Chỉ báo tình trạng chung hoặc khen.
- Level 2 có 163 bài. Chỉ rõ vị trí và nguyên nhân nếu đủ bằng chứng. Số câu dùng mô tả chung “có lỗi cú pháp hoặc khai báo chưa hợp lệ” giảm từ 31 xuống 3.
- Level 3 có 50 bài. Gắn gợi ý với đúng ca gây lỗi khi có thể. Số phản hồi nêu dòng mã tăng từ 3 lên 21.

Kiểm tra tự động không phát hiện dấu hiệu lộ mã sửa ở Level 1 và 2. Các số đếm chỉ mô tả phạm vi chẩn đoán. Chưa có bộ chấm ngữ nghĩa chính thức để đo độ đúng so với nhận xét giảng viên. Giữ toàn bộ dự đoán, kết quả trung gian và dữ liệu sinh viên ngoài Git.
