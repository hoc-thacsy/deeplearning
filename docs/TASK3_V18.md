# Task 3 · V18b đạt 0,5282 lúc 10:42 ngày 20/12/2026

**Giữ [V18b](../results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json)**. Người nộp xác nhận phiên bản, ảnh ghi điểm 0,5282, hạng 1/9, hơn hạng nhì 0,0084. Đây là mức cao nhất đã ghi nhận. [Nhật ký chấm](../results/NOP_BAI/03_DA_NOP/2026-12-20_1044/manifest.json).

| Phiên bản | Thay đổi so với V16a | Điểm | Chênh lệch |
|---|---|---:|---:|
| V16a | Mốc | 0,5252 | 0 |
| V18a | 49 nhận xét biên dịch | 0,5229 | −0,0023 |
| V18b | 17 nhận xét P1 | 0,5282 | +0,0030 |

V18b cao hơn V18a 0,0053. Hai phiên bản khác nhau ở 66 nhận xét, vì vậy chỉ so từng bản với V16a để tách riêng tác động. Lợi ích của nhóm P1 chưa xác định được cho từng loại lỗi. Không ưu tiên V18ab. Lần tiếp theo nên chấm mù riêng những trường hợp còn thiếu bằng chứng về P1 và giữ nguyên nhãn. [Kế hoạch 21/12](KE_HOACH_TOP_1.md).

## Vì sao chọn cách này

V15b đạt 0,5198. [V16a](../src/experiments/task3_v16a.py) bỏ 38 trích dẫn GCC ở mức 2, giữ nhãn và tăng 0,0054. Đây là lần so sánh gần nhất có thể tách tác động của thay đổi lời văn. [V17](THU_NGHIEM_20.md) đồng thời đổi lời và nhãn ở 5 bài nên khó xác định nguyên nhân nếu điểm thay đổi. V18 giữ nguyên cả 328 danh sách nhãn theo đúng thứ tự, giữ toàn bộ 115 lời mức 1 và 50 lời mức 3.

**Nhóm A** sửa 49 trong 163 lời mức 2. Có 70 chẩn đoán biên dịch đối chiếu được dòng và cột với GCC 14.2. Trong số đó, 33 nhận xét được bổ sung vai trò của câu, chẳng hạn P2 dựng cây tìm kiếm hoặc tạo danh sách tùy đề. 35 nhận xét làm rõ cách diễn đạt nguyên nhân, trong đó 19 nhận xét cũng thuộc nhóm 33. Vẫn giữ vị trí gốc, dùng mô tả tiếng Việt, bỏ qua gợi ý sửa tự động và không chép đoạn mã. Ví dụ, thay vì chỉ báo biểu thức chưa hợp lệ, có thể xác định toán hạng bị thiếu trước dấu đóng ngoặc. Các phép so sánh dùng bằng chứng GCC 11 và 15 đã lưu, vị trí GCC 14 chạy mới và tên hàm trong mã.

**Nhóm B** sửa 17 nhận xét P1 về đọc tệp. Bộ thử chỉ kiểm tra số lượng và thứ tự tên trước khi đối chiếu với phép kiểm đủ trường. Dữ liệu gồm tệp gốc, tệp đảo thứ tự và tệp rút gọn. Đối với mảng, thử cả biến đếm bằng 0 và bằng số dòng. Từ đó xác định 5 trường hợp hàm kết thúc thiếu giá trị trả về, 4 lỗi chuyển dữ liệu thành số, 3 lỗi chỉ số, 2 trường hợp phụ thuộc biến đếm, 2 trường hợp sai tên hoặc thứ tự và 1 trường hợp sai số lượng. Bốn nhận xét bỏ phần kiểm tra riêng câu phụ. Giữ quy định P1 là tiên quyết. Rủi ro là giảng viên có thể coi thông tin về P2–P4 cũng hữu ích cho chẩn đoán.

V18ab là hợp của hai nhóm trên 66 bài khác nhau. V18b khôi phục nguyên văn 49 nhận xét biên dịch của V16a và chỉ đổi 17 nhận xét P1. So V18b với V16a để đánh giá nhóm B. Ảnh V18a chỉ có điểm tổng, chưa cho biết từng nhận xét hay tiêu chí nào bị trừ.

## Kiểm chứng và giới hạn

- Trên 32 bài mẫu, A đổi 2 lời, B đổi 2 lời khác. Hai lời A định vị lỗi trả về ở P2 và lỗi biểu thức ở P1. Hai lời B phân biệt được hàm chuyển chuỗi thành số nguyên và số thực như nhận xét mẫu. Chương trình chỉ đọc đầu vào khi sinh các thay đổi. Không dùng phản hồi đích để quyết định nội dung.
- Mỗi tệp public đủ 328 mã bài, khớp cấu trúc và nhãn V16a. Hai bộ kiểm tra tĩnh về mức phản hồi và lộ lời giải không gắn cờ. Điều này không thay thế đánh giá của giảng viên. Mẫu ít, thiếu bốn dạng đề. Không suy ra xác suất tăng điểm hay cận giảm cho Task 3 từ các phép kiểm này.
- Máy có trường `target_feedback_level` đủ 328 bài trong `task3_feedback.json`. Phân bố 115/163/50 khớp [kiểm toán cũ](KIEM_TOAN_DU_LIEU.md). Chưa có tệp yêu cầu riêng `task3_requested_levels.json` để đối chiếu lại lần này. Khi tệp có mặt, chương trình tự đối chiếu cả hai nguồn.
- [Manifest](../results/NOP_BAI/02_THU_NGHIEM/Task3_V18a/manifest.json) lưu SHA-256 và số thay đổi. Đầu mã băm lần lượt là `ac38bd8827bf` cho A, `d59855d5380f` cho B và `326312a9cccf` cho AB.

## Tái lập

Chạy `python -X utf8 -m src.experiments.task3_v18` để kiểm tra tệp. Trên máy không có dữ liệu lớp, lệnh kiểm tra mã băm, mã bài, nhãn và phép gộp. Khi có dữ liệu, lệnh kiểm tra thêm mức và cấu trúc theo đề. Xem [bộ sinh](../src/experiments/task3_v18.py) và [phép thử](../src/probes/task3_v18.py).

Muốn sinh lại cần hai thư mục lớp, Python có NumPy cho bước tổng hợp, kho chạy cũ và tệp kiểm tra P1 ở [phần tái lập Task 1](TASK1_SAU_V16.md). Hai lệnh chạy mã C++ dưới đây cần Linux với Bubblewrap, GCC 14.2 và util-linux trong môi trường cách ly. Không đưa mã sinh viên lên Git.

```bash
python -m src.portable_results restore
python -m src.probes.task1_recheck > results/runs/task1_recheck.json
python -m src.probes.task3_v18 > results/runs/task3_v18_probes.json
python -m src.experiments.task3_v18 --build
python -m unittest -q tests.test_task3_v18
```
