# Task 2 · Chọn lượt thử sau V11

**V11 đang đứng đầu với Macro-F1 0,3665 và Micro-F1 0,4914.** Ảnh 19/12/2026 ghi giờ nộp 11:05. Tên phiên bản dựa trên nhật ký, điểm và giờ nộp. Mã SHA-256 đối chiếu các bản sao local. Cổng chấm không hiển thị mã này.

Hạng 2 đạt 0,3630 nên khoảng cách hiện tại là 0,0035. Tăng điểm Task 2 chỉ giúp nới khoảng cách khi đang hạng 1. Nếu tụt xuống hạng 2 ở Task 2 và các hạng khác giữ nguyên, trung bình hạng tổng sẽ là 2,00, bằng nhóm đang đứng sau. Kết quả chính thức phụ thuộc tập private.

## Chọn đúng tệp

| Bản | Mục đích | Thay đổi so với V11 | Đầu SHA-256 |
|---|---|---|---|
| [V11](../results/NOP_BAI/01_TOT_NHAT/Task2_V11_0.3665/predictions.json) | Giữ điểm hoặc nộp lại | 328 bài, 370 lượt nhãn | `672d3fa415c7` |
| [V12](../results/NOP_BAI/02_THU_NGHIEM/Task2_V12/predictions.json) | Thử trước, chưa nộp | Thêm một nhãn mảng/chuỗi cho một bài | `2c0a28cbc85d` |
| [V13](../results/NOP_BAI/02_THU_NGHIEM/Task2_V13/predictions.json) | Phương án độc lập, chưa nộp | Thêm một nhãn vòng lặp cho một bài khác | `e1bb446a533e` |

Mỗi tệp thử giữ nguyên 327 bài và tất cả nhãn của V11. **V13 không chứa thay đổi của V12.** Cả ba tệp đều có tên `predictions.json`. Chọn đúng thư mục và đúng Task 2. Mở thư mục dự án trên PC khác, cập nhật bằng `git pull --ff-only origin main`, rồi chạy `python -m src.experiments.task2_v12` nếu muốn kiểm tra ba tệp bằng Python 3.10 trở lên. Không cần dữ liệu lớp để kiểm tra.

## Quyết định theo số lượt còn lại

Nếu bắt buộc điểm không giảm dù chỉ tạm thời, giữ V11. [Đề bài](../data/debai.md) tính lần nộp mới nhất và nêu hạn mức hai lượt mỗi ngày mỗi nhóm. Người nộp báo còn ba lượt Task 2. Kiểm tra số lượt thực tế và hạn chót trên cổng trước khi thử. Một lần lỗi cũng có thể mất hạng và tốn lượt.

1. Chỉ thử V12 khi còn ít nhất hai lượt dùng được. Nếu điểm tăng, dừng. Nếu bằng điểm và giữ hạng, không cần dùng thêm lượt.
2. Nếu V12 giảm, ưu tiên nộp lại V11. Chỉ cân nhắc V13 thay cho bước này khi vẫn còn ít nhất hai lượt, bảng đối thủ giữ nguyên và chấp nhận thử thêm. Nếu tệp bị từ chối, ưu tiên khôi phục V11 sau khi kiểm tra nguyên nhân.
3. Luôn dành lượt cuối để khôi phục V11 khi bản đang tính điểm thấp hơn 0,3665. Xác nhận lại điểm và hạng sau mỗi lần. Hạng còn phụ thuộc điểm mới của người khác.

## Vì sao thử từng nhãn

[V8](../results/NOP_BAI/README.md) từng thêm bốn nhãn hard-code và giảm 0,0100 Macro-F1 so với V7. Một nhãn hiếm có thể làm Macro-F1 thay đổi đáng kể. Hai luật mới xét riêng từng lỗi rồi so sánh với V11. Các luật dựa vào mã nguồn và hành vi khi chạy. Không dùng phản hồi Task 3, nhãn tay hay nhánh phân loại theo mã bài.

- **V12, ghép tên.** Vòng lặp đọc cả vị trí bằng độ dài chuỗi và đưa ký tự NUL vào đầu ra. Trên bản sao tạm, đổi đúng một dấu `<=` thành `<`. Cả 64 đầu vào đều hết ký tự thừa, không thay đổi các ký tự còn lại sau chuẩn hóa khoảng trắng. Số đầu ra đúng tăng từ 0 lên 48. Vẫn còn 16 kết quả sai, nên giữ nhãn logic.
- **V13, lọc trùng.** Bản sao bắt đầu vòng lặp in từ vị trí 0 thay cho 1, tránh bỏ phần tử đầu. Số kết quả đúng tăng từ 0 lên 70 trong 70 lượt, gồm 62 đầu vào khác nhau. Có mảng một phần tử, số âm, giá trị trùng và mảng 10.000 phần tử. Lỗi có thể đã được người chấm mô tả bằng các nhãn có sẵn.
- **Hướng đã loại.** Thử thêm lỗi logic khi kết quả kèm chữ thừa và giữ cả dãy có phần tử lặp. Trong bộ tổng hợp, một lỗi hàm cũng gây hiện tượng này. Nhãn logic thêm vào sai trên trường hợp đó và làm giảm cả hai chỉ số.

Các phép thử mới dùng Bubblewrap, GCC 15.2, C++11, hai hạt giống, hai mức tối ưu `-O0` và `-O2`. Bản sao sửa lỗi chỉ tồn tại trong thư mục tạm. Năm đối chứng trên chương trình tự tạo đều qua. Hai bộ bằng chứng cũ từ GCC 11 và GCC 15 chọn cùng thay đổi trên public.

## Đối chứng trên dữ liệu có nhãn

Mỗi ô ghi Macro-F1 / Micro-F1. V12 và V13 được so riêng với V11.

| Bộ dữ liệu | V11 | V12 | V13 | Thêm logic, đã loại |
|---|---:|---:|---:|---:|
| 32 mẫu, bộ GCC 11 | 0,77674 / 0,85057 | như V11 | như V11 | như V11 |
| 32 mẫu, bộ GCC 15 | 0,71340 / 0,82759 | như V11 | như V11 | như V11 |
| 439 tổng hợp, bộ GCC 11 | 0,65159 / 0,74600 | 0,65731 / 0,74948 | 0,65769 / 0,74948 | 0,65146 / 0,74548 |
| 439 tổng hợp, bộ GCC 15 | 0,63560 / 0,73232 | 0,64128 / 0,73582 | 0,64170 / 0,73582 | 0,63546 / 0,73181 |

**Giới hạn bằng chứng.** Bộ 32 mẫu có nhãn của giảng viên thiếu cả hai dạng đề. Mỗi luật thêm đúng bốn nhãn theo quy ước tạo lỗi tổng hợp. Bốn trường hợp của mỗi luật đều từ một chương trình gốc, lần lượt là `nameA` và `uniqA`. Khi loại gốc tương ứng, mức tăng về 0. Bài kiểm tra vòng lặp tổng hợp chủ yếu sai cận cuối, còn thay đổi trên public ở cận đầu. Đối chứng riêng xác nhận hành vi khi sai cận đầu. Không có căn cứ chuyển mức tăng trên bộ tổng hợp thành điểm dự báo public.

## Cận giảm có điều kiện

Giả sử cổng chấm toàn bộ 328 bài với Macro-F1 là trung bình đều F1 của 10 nhãn, giữ nguyên đáp án và làm tròn bốn chữ số. Với một nhãn có P dự đoán dương, T nhãn dương thật và A lần trùng, F1 ban đầu bằng 2A/(P+T). Nếu thêm một dự đoán sai, mức giảm Macro-F1 là

```text
2A / (10 × (P+T) × (P+T+1)) ≤ 1 / (10 × (2P+1))
```

Vì A ≤ min(P,T), vế trái lớn nhất ở T = A = P. Nếu nhãn thêm đúng, điểm tăng. Lấy mức thấp nhất do làm tròn của V11 là 0,36645, rồi trừ cận giảm của từng bản. Mức cao nhất theo làm tròn của đối thủ hiện tại là 0,36305.

| Bản | P | Cận giảm Macro-F1 | Cận dưới có điều kiện, làm tròn xuống |
|---|---:|---:|---:|
| V12 | 36 | 1/730 ≈ 0,001370 | 0,36508 |
| V13 | 19 | 1/390 ≈ 0,002564 | 0,36388 |

Hai cận đều trên 0,36305 khi các giả định đúng. Cộng cả hai mức giảm được khoảng 0,003934, lớn hơn khoảng cách 0,0035 nên chưa gộp. Nếu chỉ một phần bài được tính, cách tính khác, đối thủ tăng điểm hoặc bài nộp lỗi, kết luận về hạng có thể thay đổi. Đây là phép kiểm tra rủi ro, không dự đoán nhãn ẩn hay xác suất tăng điểm.

## Tái lập

[Luật và bộ thử](../src/probes/task2_v12.py) · [Đánh giá và đóng gói](../src/experiments/task2_v12.py) · [Số liệu từng nhãn](../results/runs/experiments/task2_v12/report.json) · [Kiểm thử](../tests/test_task2_v12.py)

Để tạo lại bằng chứng với [môi trường và dữ liệu lớp](REPRODUCE.md), chạy từ gốc dự án trên Linux.

```bash
python -m src.portable_results restore
python -m src.experiments.task2_v12 --build
python -m unittest tests.test_task2_v12
```

Codex hỗ trợ viết luật, chạy kiểm thử, phân tích cận giảm và soạn tài liệu này. Chưa sử dụng lượt nào cho hai bản thử.
