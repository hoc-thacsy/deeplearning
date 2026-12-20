# Task 2 V15 · Hai lỗi vòng lặp

**[V15](../results/NOP_BAI/03_DA_NOP/2026-12-20_1044/Task2_V15_0.3695/predictions.json) đạt Macro-F1 0,3695, Micro-F1 0,4922 lúc 10:44 ngày 20/12/2026, hạng 1/9.** Đầu SHA-256 là `78c05e4e3894`. So với [V13](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json), hai chỉ số giảm lần lượt 0,0023 và 0,0016. Khoảng cách với hạng nhì còn 0,0065. Điểm 0,3797 của [lượt nộp nhầm](RA_SOAT_NOP_NHAM_TASK2.md) đã được thay thế.

**Kết luận sau chấm.** Nếu cùng tập chấm và công thức Macro-F1 chuẩn bên dưới, mức giảm phù hợp với việc cả hai nhãn bổ sung đều là dương tính giả. Đây là suy luận từ điểm tổng. Không có nhãn tham chiếu từng bài. Dừng mở rộng luật này và giữ V13 làm mốc. Tệp manifest trong thư mục thử nghiệm giữ nguyên trạng thái trước chấm.

V15 giữ nguyên 326/328 bài của V13 và thêm đúng một nhãn “Lỗi vòng lặp” ở mỗi bài còn lại. Mỗi `output` chỉ có `taxonomy_error`. Thuật toán duyệt đầu vào Task 2, dùng mã nguồn, kết quả chạy và chẩn đoán theo dòng. Không chọn bài theo mã, không đọc đánh giá, nhãn hay mức phản hồi Task 3. Khi chặn mở các tệp JSON Task 3, chương trình vẫn tạo lại đúng SHA-256. Kiểm tra này áp dụng cho bước V13 → V15.

## Bằng chứng cho từng luật

**Lọc trùng.** Vòng lặp dịch phần tử tăng biến con trỏ nhưng kiểm tra biến khác. Cả hai vế của phép so sánh cùng giảm một đơn vị, nên khoảng cách không đổi. GCC 11 và GCC 15 đều ghi nhận 17 lần vượt biên ở cùng dòng sao chép trong 25 ca cũ. Chương trình cũng có mảng chỉ chứa được 100 phần tử trong khi đề cho tới 10.000.

Lần thử đầu chỉ sửa vòng lặp và còn sáu ca sai, đều có trên 100 phần tử. Sau khi thấy kết quả này, thử tách riêng dung lượng mảng. Bảng ghi số ca đúng trên 36 ca mới cho mỗi mức tối ưu GCC 14.2.0 với UBSan.

| Bản chạy tạm | `-O0` | `-O2` |
|---|---:|---:|
| Gốc | 7 | 7 |
| Chỉ sửa vòng lặp | 30 | 30 |
| Chỉ mở rộng mảng | 8 | 8 |
| Sửa cả hai | 36 | 36 |

V13 đã có nhãn mảng/chuỗi. V15 giữ nhãn này và bổ sung lỗi vòng lặp. Chỉ sửa trên bản sao tạm để kiểm chứng nguyên nhân.

**Ghép tên.** Một vòng lặp duyệt tới cả vị trí bằng chiều dài chuỗi và in ký tự NUL. Thay riêng cận đóng bằng cận mở. Trên cả hai mức tối ưu, số kết quả đúng tăng từ 0 lên 48/64 ở bộ cũ và từ 0 lên 36/36 ở bộ mới. Cả 100 ca hết NUL. Vẫn có 16 ca sai nên giữ nhãn logic. V12 từng thử nhãn mảng/chuỗi tại đây và giảm 0,0006. V14 thử một luật khác cho số Armstrong, giảm 0,0012 so với V13. Cả hai thay đổi đó đều bị loại khỏi V15.

## Đối chứng và cận tính trước khi nộp

| Bộ kiểm tra | Macro-F1 V13 | Macro-F1 V15 | Micro-F1 V13 | Micro-F1 V15 |
|---|---:|---:|---:|---:|
| 439 tổng hợp, kết quả nền GCC 11 | 0,65769 | 0,66335 | 0,74948 | 0,75294 |
| 439 tổng hợp, kết quả nền GCC 15 | 0,64170 | 0,64736 | 0,73582 | 0,73931 |

Tính lại từ số đúng, thừa và thiếu của V13 cho từng nhãn. Có bốn nhãn bổ sung đúng trong bảy ứng viên, đều thuộc họ `nameA`. Loại họ này thì lợi ích trên bộ tổng hợp bằng 0. Không thay đổi bài nào trong 32 mẫu có nhãn. Cả 10 đối chứng tự viết đều cho quyết định mong đợi, gồm hai cách lọc trùng, hai cách ghép tên và các đối chứng âm. Chúng xác minh hành vi của mã. Cách giảng viên gán nhãn cho tập public vẫn chưa biết.

Nếu chấm Macro-F1 chuẩn, trung bình đều 10 lớp trên đúng 328 bài, có 20 dự đoán dương cho lớp vòng lặp ở V13. Với hai lần thêm, chỉ cần ít nhất một nhãn được tính đúng thì điểm chưa làm tròn sẽ tăng so với V13. Nếu cả hai sai, [mức giảm tối đa](../src/experiments/task2_v12.py#L32) là `2 / (10 × (2 × 20 + 2)) = 1/210`. Tính cả sai số làm tròn V13, cận dưới là 0,366988, trên mức 0,3630 của hạng nhì trong ảnh. Đây là cận có điều kiện. Điểm 0,3797 của lượt nhầm không dùng làm mốc đánh giá. Cổng có thể dùng tập con hoặc cách tính khác và thứ hạng có thể đổi.

## Kiểm tra và tái lập

Hai lệnh sau chỉ kiểm tra tệp lưu và chạy kiểm thử. Có thể thay đường dẫn sau `--file` bằng tệp định tải lên. Chương trình từ chối sai mã băm, mã bài, trường thừa và thay đổi nhãn ngoài phạm vi.

```powershell
python -X utf8 -m src.experiments.task2_v15 --file results/NOP_BAI/02_THU_NGHIEM/Task2_V15/predictions.json
python -X utf8 -m unittest -q tests.test_task2_v15
```

Lệnh `python -X utf8 -m src.experiments.task2_v15 --build` cần dữ liệu lớp, kết quả chạy đã khôi phục, Docker và image cục bộ `course-task1-gcc:local` với GCC 14.2.0, Python 3 và prlimit. Mã C++ chạy trong container tạm, không mạng, không gắn thư mục máy chủ. Lệnh kiểm tra tệp đã có và không ghi đè bản khác. [Bộ sinh](../src/experiments/task2_v15.py) · [Phép thử](../src/probes/task2_v15.py) · [Tổng hợp số liệu](../results/NOP_BAI/02_THU_NGHIEM/Task2_V15/manifest.json).
