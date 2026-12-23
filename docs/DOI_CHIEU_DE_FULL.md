# Đối chiếu đề đầy đủ ngày 23/12/2026

Theo mục 3–9 của `debaifull.md` do lớp cấp, bảng public là tập phát triển. **Thứ hạng chính thức lấy từ private và chiếm 30%**. Trên ảnh ngày 23/12 nhóm đứng 4/15. Điểm tốt nhất từng task đến từ ba lượt riêng. Không dùng tổng hợp này làm bằng chứng đã đạt hạng cao hơn.

## Quyết định dùng lượt nộp

[Kết quả Hybrid ngày 23/12](HYBRID_23_12.md) thay thế khuyến nghị khôi phục V13 và V18b. Task 2 đạt 0,3727 và Task 3 đạt 0,5297. Giữ Task 1 V15. Hạn mức hai lượt mỗi ngày cho cả nhóm gồm cả tệp sai định dạng.

## Đối chiếu theo trọng số

| Tiêu chí | Bằng chứng đã có | Việc còn cần làm |
|---|---|---|
| Private 30% | Đã xác minh V15/V13/V18b trên 328 bài public | Tách bộ tạo đặc trưng và luật khỏi đường dẫn, mã băm và mã bài public. Chạy thử với đầu vào mới. Chế độ private cũ còn dùng V2/V7/V6. |
| Phương pháp 25% | Mistral 7B trực tiếp và truy xuất hai ví dụ, Qwen2.5-Coder 0.5B tinh chỉnh LoRA cục bộ, hệ kết hợp bằng chứng chạy và LLM | Giữ cố định phiên bản và seed 42. Tách rõ đối chứng LoRA khỏi hệ được chọn. Mô hình đối chứng chỉ thực nghiệm trên Task 2. |
| Ablation và lỗi 15% | [Báo cáo tr. 7–12](BAO_CAO_VI.pdf) và phép thử V17 bên dưới | Với luật mới, tách theo dạng đề thật và chương trình gốc mô phỏng. Đếm cả số gốc độc lập. |
| Báo cáo và trình bày 20% | [14 trang](BAO_CAO_VI.pdf), [model card](MODEL_CARD_VI.pdf), [slide](SLIDES_VI.pdf), [kịch bản 15 phút và hỏi đáp](CACH_TRINH_BAY_VI.md), khai báo công cụ ở cuối báo cáo | Bổ sung kết quả private khi có, xác nhận bảng phân công và dành 10 phút hỏi đáp. |
| Tái lập 10% | [Một lệnh trên Linux/WSL](REPRODUCE.md) và kiểm tra LoRA gốc trên Windows | Cần dữ liệu lớp và các bản nền. Tái lập từ đầu trên máy mới cần chuẩn bị riêng mô hình và cache. |

Không gán nhãn bằng tay cho test, không sửa từng bài khi suy luận, không truy danh tính, không công khai dữ liệu, mã hoặc dự đoán. Không dùng trường `feedback` cho Task 1 và 2. Lệnh tái lập chặn đọc hai tệp Task 3 trong lúc tính lại hai task đầu. Phạm vi kiểm tra này không bao trùm quá trình tạo mọi cache cũ.

## Task 2 V17 và V17b

Đề cho phép tập nhãn rỗng. Tiêu chí chính là Macro-F1 trên mười nhãn, nên kiểm tra từng nhãn hiếm trước khi tăng số nhãn dự đoán. Từ V13, [mã thử nghiệm](../src/experiments/task2_v17.py) chỉ xét bổ sung nhãn lỗi vòng lặp.

1. Với lỗi biên dịch, V17 tìm biến chưa khai báo trong điều kiện vòng lặp ở sáu chẩn đoán đầu. Một lỗi cú pháp trước đó có thể kéo theo lỗi ở dòng sau. V17b chỉ giữ ca có chẩn đoán đầu cùng dòng và cùng nguyên nhân trong cả hai bộ kết quả GCC 11 và 15.
2. Với bài Armstrong biên dịch được, thử từng thay đổi cận trên bản sao cách ly. Bản gốc phải sai ít nhất ba ca mỗi bộ 16 đầu vào. Chỉ giữ khi duy nhất một thay đổi sửa đủ 32 ca ở cả hai mức tối ưu. Không ghi đè mã gốc.

| Bộ đo | V13 Macro / Micro | V17 Macro / Micro | V17b Macro / Micro |
|---|---|---|---|
| 32 mẫu · GCC 11 | 0,77674 / 0,85057 | 0,78734 / 0,86364 | 0,78734 / 0,86364 |
| 32 mẫu · GCC 15 | 0,71340 / 0,82759 | 0,72401 / 0,84091 | 0,72401 / 0,84091 |
| 439 mô phỏng · GCC 11 | 0,65769 / 0,74948 | 0,67408 / 0,75923 | 0,67700 / 0,76236 |
| 439 mô phỏng · GCC 15 | 0,64170 / 0,73582 | 0,65808 / 0,74574 | 0,66100 / 0,74880 |

Trên 32 mẫu đã tham khảo khi thiết kế, chỉ một nhãn đổi và đúng. Trong 439 bài mô phỏng, nhánh biến chưa khai báo gán thừa cả sáu nhãn so với nhãn mô phỏng. V17b loại được sáu ca. Nhánh sửa cận thêm đúng 15 nhãn nhưng chúng chỉ thuộc hai chương trình gốc. Các con số không đủ để suy ra điểm private.

Trên public, 51 bài lọt vào nhánh chẩn đoán và hai bài vào nhánh sửa cận. V17 thêm ba nhãn ở nhánh đầu. V17b không thay đổi bài nào so với V13. Cả hai chưa được nộp. Chạy sau khi cài môi trường Linux/WSL và đặt dữ liệu lớp.

```bash
python -m src.portable_results restore
python -m src.experiments.task2_v17
```

Kết quả ở `results/runs/experiments/task2_v17/report.json`. Hai cột GCC dùng hai bộ bằng chứng nền lưu sẵn. Phép kiểm bổ sung chạy với GCC cục bộ.

## Khả năng tái lập và chi phí

- `python -m src.replay_best` tính lại bước quyết định từ bản nền V11, V11 và V15b. Hai lần mất 74,33 và 73,09 giây. Cả ba tệp đều khớp 328 mã và SHA-256. Với ba chương trình chỉ báo dừng trên GCC 11, kiểm tra bổ sung bằng thư viện C++ ở chế độ debug xác nhận truy cập vượt phạm vi.
- `src.replay_lora` nạp lại Qwen2.5-Coder 0.5B, LoRA hạng 8 và đầu phân loại mười nhãn trên RTX 2060 6 GiB. Thời gian sau khi nạp là 25,27 giây. Trên 32 mẫu và 328 bài public, cả 3.600 xác suất float32 khớp bản lưu. Macro-F1 mẫu 0,32516, Micro-F1 0,44660. Nhật ký huấn luyện gốc ghi 393,7 giây cho ba vòng. Lần kiểm tra này chỉ chạy suy luận. Chi phí API thương mại cho huấn luyện và suy luận cục bộ là 0 USD. Chưa tính điện và công cụ phát triển.
- Trọng số và dữ liệu cũ lưu ngoài Git. Không trộn `runs/` và `results/runs/` khi nạp lại LoRA. [Phiên bản, mã băm, môi trường và lệnh](REPRODUCE.md).

## Bằng chứng đề xuất xét thưởng

| Hiện tượng | Định lượng | Cách xử lý đề xuất |
|---|---|---|
| Đầu vào mẫu Task 3 lộ đáp án Task 2 | Trùng 32/32 tập nhãn, trường này vắng ở 328/328 bài public | Bỏ nhãn khỏi đầu vào mẫu, tách lược đồ đầu vào và đáp án, kiểm tra các trường được phép đọc. |
| Nhãn vắng trong tập mẫu | Dự đoán đúng toàn bộ vẫn đạt 0,90 khi chia đều 10 nhãn và đặt F1 nhãn vắng bằng 0. Bỏ một lỗi hiếm làm Macro-F1 giảm 0,10 so với 0,00435 khi bỏ một lỗi logic. | Công bố số mẫu dương và quy ước nhãn vắng. Báo cáo thêm Macro-F1 trên nhãn có mẫu dương. Đây là mô phỏng cục bộ, chưa xác nhận cách chấm của máy chủ. |
| Thiếu dấu so sánh ở ba khoảng trong `statement` của hai đề. `problems[].constraints` vẫn ghi các cận | 58 bài Armstrong và 73 bài loại trùng dùng các đề đó, tổng 131/328. Chưa biết bao nhiêu bài bị ảnh hưởng điểm. | Đối chiếu đề gốc, giữ ký hiệu bất đẳng thức khi xuất dữ liệu và kiểm thử tại hai đầu mút. |

## Hướng thử tiếp

Ưu tiên kiểm tra câu đọc tệp P1 của Task 1 bằng các ca hợp lệ độc lập và kiểm thử lại cách chấm khi câu tiên quyết sai. Với Task 2, tách lỗi bị kéo theo sau lỗi biên dịch đầu, đo theo từng nhãn và từng gốc thay vì tối ưu trên 32 mẫu. Với Task 3, giữ V18b làm mốc, tách hai thử nghiệm thay nhãn và thay lời. Trên mức 1–2, tự động loại phản hồi lộ mã sửa hoặc lời giải. Chưa có căn cứ chọn bản mới chỉ từ điểm mô phỏng.
