# Task 3 V8 · Đối chứng ngày 19/12/2026

Các bảng dưới đây dùng GCC 15.2. Xem [đối chiếu với GCC 11.4 và bộ tệp thử cuối](KE_HOACH_TOP_1.md).

**Giữ V6 trên bảng xếp hạng.** V6 đã đạt 0,4802 theo ảnh người dùng cung cấp. Chưa nộp V8. Chưa có bằng chứng đủ mạnh để dự đoán V8 vượt 0,4878 hoặc 0,5023.

Bản V6 tải lên trước đây có SHA-256 bắt đầu bằng `1910aca66d2a`. Bản [dựng lại trong máy](../results/runs/experiments/rebuilt/task3/predictions.json) bắt đầu bằng `bd6a53212259`. Mọi phép so sánh bên dưới dùng bản dựng lại. Dự đoán lại trong bộ nhớ bằng cùng cache cũng cho đủ 328 kết quả trùng bản dựng lại. Cần tệp `predictions.json` của lượt nộp 17:08 ngày 18/12 để tách riêng ảnh hưởng của môi trường và của thay đổi V8.

## Kết quả

| Biến thể | Phản hồi public thay đổi | Độ trùng từ F1 trên 18 mẫu Level 2 | SHA-256 rút gọn |
|---|---:|---:|---|
| V6 dựng lại | 0 | 0,25550 | `bd6a53212259` |
| A, ghép tên | 11 | 0,25550 | `f1bf807b4892` |
| B, P2–P4 | 3 | 0,25550 | `5d8c3fbdfa1d` |
| C, đọc CSV | 17 | 0,25498 | `3b4da55779bb` |
| [ABC](../results/runs/experiments/task3_v8/rebuilt/ABC/predictions.json) | 30 | 0,25498 | `7ce29090a4be` |

Một bài thuộc cả B và C. Trong 30 bài có 11 bài ghép tên, 6 bài danh sách, 3 bài cây và 10 bài trận đánh. Cả bốn biến thể giữ nguyên 328 bộ nhãn, toàn bộ 115 văn bản Level 1, 50 văn bản Level 3 và 73 phản hồi Level 2 có lỗi biên dịch. Đã đối chiếu yêu cầu mức và chạy `validate`, `audit`, `leakage` trên từng biến thể. Các kiểm tra tự động đều qua, vẫn cần xem xét thủ công chất lượng sư phạm.

32 bài mẫu chỉ có hai dạng đề, Armstrong và danh sách. Tập nhãn cho mỗi dạng được dự đoán khi giữ riêng dạng đó, dùng các bài thật thuộc dạng còn lại và tập tổng hợp để huấn luyện. Phản hồi mẫu chỉ dùng để đo độ trùng từ sau khi sinh. A và B không thay đổi mẫu nào, C thay ba mẫu danh sách. Mức giảm 0,00052 là tín hiệu yếu. Không có nhãn chấm Task 3 public hoặc công thức quy đổi F1 tập từ sang điểm hệ thống.

## Thử nghiệm trong Bubblewrap

- **A.** Kiểm tra các cặp tên có quan hệ khác nhau giữa ký tự thứ hai của từ đầu và ký tự đầu của từ sau. Chỉ dùng triệu chứng lặp trên ít nhất hai cặp khác nhau trong cùng nhóm. Loại lần chạy lỗi, đầu ra không phải một từ viết thường và quan sát mơ hồ. Ba bài có thêm triệu chứng riêng ngoài chẩn đoán ban đầu. Tám bài có thêm điều kiện đầu vào cụ thể.
- **B.** Chỉ xét hàm đã cài đặt, chưa có kết luận và qua điều kiện tiên quyết P1. Hai hàm qua mọi ca của bộ thử riêng, bốn hàm có kết quả sai, một hàm dừng bất thường. Một hàm không gọi được giữ nguyên phản hồi.
- **C.** Giữ tên tệp, số bản ghi và tham số khởi tạo. Chạy riêng P1 với tệp gốc, tệp đảo thứ tự và tệp thay một ô quốc tịch hoặc địa điểm. Chỉ giữ triệu chứng nhất quán trên cả ba tệp. Kiểm tra số bản ghi, tên, thứ tự trước khi quy lỗi cho trường chi tiết. Với danh sách bên trong bản ghi, chỉ kiểm tra số lượng và phần tử đầu tiên.

| Bộ dò | Gốc chương trình | Lỗi cài được phát hiện | Bỏ sót | Báo sai trên ca đúng |
|---|---:|---:|---:|---:|
| A, ghép tên | 3 | 9/9 | 0 | 0/3 |
| B, danh sách | 2 | 6/6 | 0 | 0/6 |
| B, cây | 2 | 6/6 | 0 | 0/6 |
| B, trận đánh | 2 | 6/6 | 0 | 0/6 |
| C, danh sách | 2 | 16/16 | 0 | 0/2 |
| C, cây | 1 | 8/8 | 0 | 0/1 |
| C, trận đánh | 2 | 12/12 | 0 | 0/2 |

Bộ dò dùng quy tắc cố định. Các cặp đối chứng được nhóm theo gốc và không dùng để học ngưỡng. Hai nguồn cây có cùng phần đọc CSV nên chỉ tính một gốc ở C. Một số gốc cũng được dùng để tạo dữ liệu tổng hợp cho mô hình nhãn có sẵn. 63/63 và 0/26 đo khả năng nhận ra triệu chứng trên ca thiết kế, không ước lượng độ chính xác trên bài thật hoặc mức tăng so với V6.

## Chạy lại

Dùng Linux hoặc WSL có Bubblewrap và GCC. Các cache bắt buộc nằm trong `results/runs/rl/tests`, `results/runs/refined/probes` và `results/runs/task2_v2/warnings`. Xem [kế hoạch](KE_HOACH_TOP_1.md) về đường dẫn dữ liệu và khôi phục kết quả.

```bash
.venv/bin/python -m unittest discover -s tests -p test_task3_v8.py
.venv/bin/python -m src.experiments.task3_v8
.venv/bin/python -m src.experiments.task3_v8 --baseline results/runs/experiments/rebuilt/task3/predictions.json
.venv/bin/python -m src.experiments.task3_v8 --proxy
```

Lệnh mặc định ưu tiên tệp đã lưu trong `results/NOP_BAI/01_TOT_NHAT/Task3_V6_0.4802/`, sau đó tới tệp dựng lại. Nếu không có tệp và đủ cache mô hình, chương trình tái tạo V6 trong bộ nhớ. Nếu thiếu cache mô hình, chương trình dùng nhãn quy tắc như chế độ `--proxy`. Khi nhận đúng tệp gốc theo SHA-256, mọi hàng có bằng chứng cục bộ dẫn đến văn bản khác được giữ nguyên. Tệp khác phải khớp toàn bộ văn bản của bộ sinh V6 với nhãn đã cung cấp.

Xem [báo cáo từng nhánh](../results/runs/experiments/task3_v8/rebuilt/report.json) và [đối chứng](../results/runs/experiments/task3_v8/controls.json). Thư mục `task3_v8` phân tách `pinned` cho V6 trùng mã băm lịch sử, `rebuilt` cho V6 dựng lại và `proxy` cho chế độ nhãn quy tắc. Tất cả là tệp thí nghiệm cục bộ. Không đưa tệp thử vào thư mục nộp bài.
