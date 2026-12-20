# Rà soát lượt chọn nhầm Task 3 V18a cho Task 2

Ngày 20/12/2026, người nộp xác nhận đã chọn tệp Task 3 V18a ở Task 2. Ảnh bảng public khi đó ghi 0,3797. **Lúc 10:44, Task 2 V15 đã thay lượt này, đạt 0,3695.** Nhóm loại 0,3797 khỏi đánh giá Task 2 và giữ V13 · 0,3718 làm mốc tốt nhất. Chưa có xác nhận từ giảng viên về cách xử lý lượt nhầm. Nếu chưa báo, giữ lịch sử và báo riêng để thầy cô biết lượt đã được thay bằng đúng tệp.

## Vì sao cổng có thể chấm điểm

- [Đề bài](../data/debai.md#L41) quy định Task 2 chấm Macro-F1 trên tập nhãn lỗi. Task 3 cũng xuất `taxonomy_error`. Trên bộ public, hai task có cùng 328 mã bài và mọi trường đầu vào chung đều khớp. Task 3 có thêm `target_feedback_level`.
- So theo mã bài, V18a khác V13 ở tập nhãn của **66/328 bài**, với 36 lượt thêm nhãn và 39 lượt bỏ nhãn. Nếu cổng chỉ đọc nhãn, điểm có thể tăng hoặc giảm. Thiếu nhãn chuẩn và mã chấm của cổng nên chưa thể tái tính 0,3797 hay kết luận trường nào bị bỏ qua.
- Cả 328 đầu ra V18a có thêm `feedback`. [Bộ kiểm tra trong kho](../src/quickcheck.py#L96) yêu cầu Task 2 chỉ có `taxonomy_error` trong `output`. [Đề nêu yêu cầu định dạng](../data/debai.md#L77). Việc cổng hiện điểm chưa xác nhận tệp phù hợp với quy định.

## Rủi ro nằm ở cách tạo nhãn

[Đề bài, dòng 68](../data/debai.md#L68) ghi “Cấm dùng trường feedback làm input cho Task 1 và Task 2”. Trường thừa ở đầu ra tự nó chưa chứng minh đã dùng phản hồi của giảng viên làm đầu vào. Trong 328 đầu vào public Task 3 không có phản hồi hay nhãn chuẩn. Tuy nhiên, một số luật Task 3 dùng mức phản hồi yêu cầu và đọc lại phản hồi do hệ thống tự sinh ở phiên bản trước để chọn nhãn.

V18a giữ nguyên 328 danh sách nhãn của Task 3 V16a và V15b. Đã chạy lại riêng năm quyết định đổi nhãn ở hai bước trước đó bằng dữ liệu kiểm thử lưu sẵn. Mỗi lần chỉ đổi một yếu tố tại bước đang xét và so với quyết định gốc. Số liệu dưới đây đếm các bài có quyết định khác đi.

| Luật được kiểm tra | Số bài | Đổi mức yêu cầu thành 3 | Để trống phản hồi tự sinh trước đó |
|---|---:|---:|---:|
| [V14 · initial_count](../src/experiments/task3_v14.py#L197) | 1 | 1 | 1 |
| [V14 · missing_reader](../src/experiments/task3_v14.py#L204) | 1 | 1 | 0 |
| [V15b · path](../src/experiments/task3_v15.py#L139) | 1 | 1 | 1 |
| [V15b · input_prompt](../src/experiments/task3_v15.py#L175) | 2 | 2 | 0 |

Đây là năm trường hợp kiểm tra có chủ đích. Chúng không cho biết tổng số bài chịu tác động trong toàn bộ quy trình hay phần điểm tăng do từng luật. [Bước V15b](../src/experiments/task3_v15.py#L258) lấy văn bản từ dự đoán trước đó. [V18a](../src/experiments/task3_v18.py) giữ nhãn, nên xóa riêng trường `feedback` ở tệp cuối vẫn giữ nguyên những quyết định này. Cần giảng viên xác nhận cách áp dụng quy định đối với phản hồi tự sinh và đầu vào riêng của Task 3.

## Hướng dẫn tại thời điểm phát hiện

1. Lưu riêng ảnh lịch sử, mã lượt và thời gian nộp nếu cổng có hiển thị. Giữ nguyên tệp gốc. Đầu SHA-256 của bản V18a trên máy là `ac38bd8827bf`. Ảnh bảng điểm không cho biết mã băm phía cổng.
2. Báo riêng với giảng viên, xin kiểm tra, hủy lượt hoặc hướng dẫn khôi phục. Tránh nộp thử lại hay chia sẻ dữ liệu bài làm. [Đề](../data/debai.md#L73) ghi giới hạn 2 lượt/ngày/nhóm, ảnh không cho thấy số lượt còn lại.
3. Nếu được hướng dẫn nộp lại và còn lượt, dùng [Task 2 V13 · 0,3718](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json). Mã băm và lược đồ khớp bản lưu. Đã tái lập [bước từ V11 lên V13](../src/experiments/task2_v12.py#L75) từ đầu vào Task 2 và hai bộ kết quả chạy đã lưu, khớp 328/328 dự đoán trên mỗi bộ. Phép kiểm này chỉ xác minh bước cuối.

Lệnh kiểm tra tệp dự phòng từ gốc dự án chỉ đọc dữ liệu trên máy.

```powershell
python -X utf8 -m src.verify_submissions --current --task 2 --file results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json
```

### Tin nhắn đề xuất

> Thưa thầy/cô, nhóm em đã chọn nhầm tệp dự đoán Task 3 V18a khi nộp Task 2. Cổng hiển thị 0,3797, trước đó bản Task 2 V13 đạt 0,3718. Tệp nộp nhầm có thêm trường feedback. Một số luật chọn nhãn của Task 3 có xét mức phản hồi yêu cầu và nội dung phản hồi do hệ thống tự sinh ở bước trước. Nhóm em đã nộp đúng tệp Task 2 V15 lúc 10:44, được 0,3695. Em xin báo để thầy/cô kiểm tra và hướng dẫn nếu cần xử lý thêm. Em cảm ơn thầy/cô.
