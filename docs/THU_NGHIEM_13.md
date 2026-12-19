# Task 3 V7 và Task 1 V4 • 18/12/2026

**Đã chấm cả hai bản.** Task 1 V4 tăng 0,0056 so với V3 lên 0,8991. Task 3 V7 giảm 0,0191 so với V6 xuống 0,4611. Các hạng 2, 1, 4 giữ nguyên. Thứ tự hiển thị từ 1 xuống 2 khi hai nhóm cùng 2,33. Chưa có quy tắc phá hòa để xác định nguyên nhân. Lúc 17:08 đã nộp lại Task 3 V6, đạt lại 0,4802, vẫn hạng 4. Giữ V4, V9 và V6. Xem [hướng thử tiếp](KE_HOACH_TOP_1.md).

| Mục tiêu khi các điểm khác giữ nguyên | Ngưỡng cần vượt | Mốc cao hơn một đơn vị hiển thị | Hạng trung bình mới |
|---|---:|---:|---:|
| Task 3 hạng 3 | 0,4878 | 0,4879 | 2,00 |
| Task 3 hạng 2 | 0,5023 | 0,5024 | 1,67 |
| Task 3 hạng 1 | 0,5198 | 0,5199 | 1,33 |
| Task 1 hạng 1 | 0,9286 | 0,9287 | 2,00 |

## Task 3 V7

[V7 lưu kho, 0,4611](../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task3_V7_0.4611.json) · [V6 đạt 0,4802](../results/NOP_BAI/01_TOT_NHAT/Task3_V6_0.4802/predictions.json) · [Mã nguồn](../src/experiments/task3_v7.py)

V5 từng thay đổi đồng thời nhãn và cách viết, khiến khó xác định nguyên nhân giảm điểm. V7 chỉ thay cách mô tả lỗi biên dịch ở Level 2. Vẫn giữ nguyên 328 tập nhãn và toàn bộ văn bản Level 1, Level 3. Số dòng chỉ nêu một lần trong các câu sửa. Bộ sinh giữ trích đoạn đã lọc gợi ý sửa của GCC, thêm tên phần nếu dòng lỗi nằm trong thân hàm nhận diện được. Trường hợp chưa xác định được lý do hoặc kiểm tra mức gợi ý thất bại sẽ giữ V6.

| Phép kiểm | V6 | V7 |
|---|---:|---:|
| Phản hồi Level 2 public | 163 | 163 |
| Lặp cùng số dòng | 60 | 3 |
| Tổng phản hồi dưới 50 ký tự | 0 | 0 |
| Trung bình từ Level 2 | 40,23 | 36,89 |
| F1 tập từ Level 2 trên mẫu | 0,26005 | 0,26268 |

57 phản hồi thay đổi, trong đó 25 phản hồi được thêm vị trí P1–P4. Hai nhánh dùng cùng bộ nhãn. Trên tập mẫu, mỗi dạng đề được dự đoán bằng mô hình nhãn học trên dạng còn lại và 439 chương trình tổng hợp. Chỉ ba trong 18 phản hồi Level 2 mẫu thay đổi. Biến thể bỏ hẳn thông báo GCC đạt F1 tập từ 0,21526, không xuất tệp nộp. Thước đo này có thể ưu ái trích dẫn giống nhau. Chưa biết tác động lên bộ chấm sư phạm.

**Kết quả thực tế.** Việc dựa vào độ trùng từ tăng 0,00263 để ưu tiên V7 đã không dự báo đúng điểm public. Nếu điểm là trung bình đều trên 328 bài và các phản hồi không đổi được chấm như cũ, mức giảm bình quân trên 57 bài đổi là 0,0191 × 328 / 57 ≈ 0,110. Đây là ước tính có điều kiện. Chưa thể xác định do cách rút gọn câu, thêm vị trí hay biến thiên bộ chấm. Cần thử tách riêng từng yếu tố, giữ V6 làm mốc và ưu tiên đánh giá chẩn đoán có đúng nguyên nhân hay không.

## Task 1 V4

[V4 đạt 0,8991](../results/NOP_BAI/01_TOT_NHAT/Task1_V4_0.8991/predictions.json) · [V2 đạt 0,8973](../results/runs/KHO_KHONG_NOP/DIEM_THAP/Task1_V2_0.8973.json) · [Mã nguồn](../src/tasks/task1_v4.py)

Dùng V2 làm mốc vì V3 trừ điểm độ phức tạp ở 21 bài và giảm QWK xuống 0,8935. V4 chỉ xem xét các hàm đã viết khi P1 đạt. Hàm có kết quả cũ, dù đúng hay sai, giữ nguyên cách tính cũ. Hàm chưa đo được cần qua tất cả ca thử độc lập để được ghi nhận đúng. Chỉ tham chiếu thành viên bên trong bộ gọi thử được điều chỉnh theo cách viết gần đúng do GCC gợi ý. Không chỉnh mã sinh viên.

- Có 60 ca đối chứng chức năng với ba dạng đề, thêm đối chứng thứ tự đảo ngược và giới hạn thay tên. Mỗi P2 hoặc P3 có năm ca, P4 có mười ca với nhiều vị trí xóa khác nhau.
- 95 lượt chạy trên mẫu và 270 lượt trên public. Trong 45 hàm public cần kiểm tra, V4 gọi được 7/8 hàm từng thiếu kết quả. Một hàm vẫn chưa đo được. Hai hàm đạt 5/5 ca là P2 danh sách tướng và P3 đếm trận đánh theo khoảng năm.
- Hai tổng điểm thay đổi từ 3 lên 6 và từ 3 lên 5. V4 giữ nguyên điều kiện P1 và không đổi dự đoán trên 32 bài mẫu, QWK 0,7678 và MAE 1,1562. Mức tăng public so với V2 là 0,0018.

### Cận trên QWK

Giả sử V2 được chấm bằng QWK chuẩn trên đúng 328 bài, không trọng số theo bài, điểm từ 0 đến 10 với khoảng cách đều. Gọi A là tổng bình phương sai số, B là tổng kỳ vọng bình phương sai số khi ghép ngẫu nhiên dự đoán với điểm tham chiếu. Khi đó QWK bằng 1 − A/B.

Từ hai thay đổi trên, A có thể giảm tối đa 33 + 24 = 57 nếu cả hai điểm thật là 10. B tăng tối đa 43 vì biến thiên bằng 43 trừ 10 lần trung bình điểm thật. B mới ít nhất bằng tổng bình phương độ lệch các dự đoán V4 quanh trung bình của chính chúng, tức 5322,97256. Dùng riêng các cận lỏng này và tính cả sai số làm tròn QWK V2, ta có

```text
QWK V4 ≤ 0,89735 + (57 + 0,10275 × 43) / 5322,97256 < 0,9089
```

Điểm public thực tế 0,8991 tăng 0,0018 so với V2 và cao hơn hạng 3 là 0,0067. Để nhắm tới 0,9286, cần thêm bằng chứng cho các nhóm sai số lớn, nhất là bất đồng ở P1. Không bỏ điều kiện tiên quyết để tăng điểm trên mẫu.

## Tái lập từ thư mục gốc

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -BestPublic -Trials13
py -3.10 -m unittest -q
```

Xem [môi trường và dữ liệu](REPRODUCE.md). Các số liệu được lưu ở [Task 1](../results/runs/v10/task1_v4.json) và [Task 3](../results/runs/v10/task3_v7.json). verify_submissions.py chỉ chấp nhận V4, V9 và V6 theo thứ tự ba task. Lệnh không gửi bài và không đổi cấu hình private.
