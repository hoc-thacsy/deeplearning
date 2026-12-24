# Kế hoạch cải thiện thứ hạng

**25/12 lúc 00:13 · [Proof25 giảm còn 0,3779, hạng 5/15](SAU_PROOF25.md).** Nếu chưa khôi phục và còn lượt, nộp lại [Task 2 Order24 · 0,3820](../results/NOP_BAI/01_TOT_NHAT/Task2_Order24_0.3820/predictions.json). Không nộp lại Proof25. Giữ Task 3 ở 0,5320, chưa xác định tệp. Kiểm tra bằng `python3 -S -m src.handoff`.

## Lịch sử đến ngày 24/12

**24/12 · [Đối thoại Codex và Gemini Pro, kiểm tra ba task](PHAN_BIEN_3_TASK_24_12.md).** Giữ lượt nộp. Cần kiểm tra lại P1, bổ sung dữ liệu nhãn hiếm và đối chiếu các phản hồi mức 2.

**24/12/2026 lúc 22:24** · [Task 2 Order24 đạt 0,3820 và bản thử Focus24](GEMINI_24_12.md). Hạng ba đạt 0,4155. Các mốc bên dưới là lịch sử.

**23/12/2026 lúc 16:37** · Giữ Task 2 Contrast 0,3798 và Task 3 Contrast 0,5305, cùng hạng 4/15. [Ưu tiên Task 2 và kiểm tra nhóm lỗi thứ tự](DOI_CHUNG_LOC_TRUNG.md) · [Task 1](TASK1_CLAUDE_23_12.md). Các mốc bên dưới thuộc lịch sử.

## Kế hoạch ngày 21/12/2026 · Ưu tiên Task 1

[Ảnh lúc 10:44 ngày 20/12](../results/BANG_XEP_HANG_3_TASK.md) ghi **hạng 1/9 public**. Hạng trung bình 1,33 so với 2,67 của hạng nhì. Chỉ Task 1 có thể nâng hạng trung bình lên 1,00 nếu các kết quả khác giữ nguyên. Tập private quyết định hạng chính thức.

| Task | Kết quả đã ghi nhận | Mục tiêu và hành động |
|---|---|---|
| 1 | V15 · 0,9180 · hạng 2 | Cần vượt 0,9286. Nhắm ít nhất 0,9287 trên bảng hiển thị. Giữ V15 làm đối chứng. |
| 2 | V15 · 0,3695 · hạng 1 | Nếu hạn mức cho phép, khôi phục [V13 · 0,3718](../results/NOP_BAI/01_TOT_NHAT/Task2_V13_0.3718/predictions.json). Khoảng cách với 0,3630 tăng từ 0,0065 lên 0,0088. |
| 3 | V19 · 0,5221 · chưa rõ hạng | Ưu tiên khôi phục [V18b](../results/NOP_BAI/01_TOT_NHAT/Task3_V18b_0.5282/predictions.json). V18b từng đạt 0,5282. |

## Kết quả kiểm chứng ngày 20/12

[Đối chứng mới của cả ba task](DOI_CHUNG_3_TASK_20_12.md) đã tách nguyên nhân ở sáu bài P1, kiểm tra biến đếm và chạy các ca biên. Giữ Task 1 V15. Task 3 V19 giảm 0,0061. Nếu chỉ còn một lượt chung và vẫn ở V19, ưu tiên khôi phục V18b. Sau đó mới khôi phục Task 2 V13 nếu vẫn ở V15.

[Task 3 V20](TASK3_V20.md) thử sửa sáu chẩn đoán Level 3 về loại trùng trên nền V18b. Chưa có điểm public. Chỉ cân nhắc khi có cả lượt thử và lượt khôi phục.

## Kế hoạch ban đầu · Kiểm chứng trước khi chọn tệp Task 1

1. Đọc lại [V16 và V17](TASK1_SAU_V16.md). QWK giảm 0,0012 và 0,0057. Sáu thay đổi về treo và thiếu giá trị trả về làm tăng ít nhất 44 đơn vị sai số bình phương khi xét chung theo giả định trong phân tích. Không áp dụng lại các mức trừ đó. Không giảm đồng loạt chỉ vì các bản GCC cho kết quả khác nhau.
2. **Đo sai lệch ở P1 trước.** Tám bài bị chặn trong mẫu chiếm 127/144 đơn vị sai số bình phương. Trong lần kiểm sâu mới nhất, 21 bài public qua P1 theo bộ gọi cũ gồm 9 bài đúng đủ trường ở mọi cấu hình, 3 bài chỉ đúng ở một số cấu hình và 9 bài chưa khớp đủ. Xem trước 3 bài nhạy với cấu hình và 6/40 bài bị chặn mà bộ thử chưa gọi được. Chưa đủ căn cứ sửa điểm đồng loạt. Đối chiếu chữ ký, quy ước biến đếm, ngày tháng và danh sách lồng bằng bộ gọi chính thức nếu có. So với một bộ gọi độc lập trên tệp gốc, đảo thứ tự và rút gọn. Ghi riêng lỗi bộ gọi, lỗi dữ liệu và lỗi chương trình. Giữ ràng buộc P1 sai thì không tính phần phụ thuộc.
3. Thử riêng từng thay đổi với nền V15. Chấm lại trên các họ lời giải độc lập có nhãn và thực sự chịu tác động. Ghi QWK, MAE, số bài sai từ 3 điểm và độ khớp sáu chiều. Tách hiệu năng khỏi sai kết quả bằng hai mức tối ưu và nhiều kích thước. Nếu thiếu nhãn đối chứng, giữ điểm cũ ở trường hợp mơ hồ.
4. Tính cận QWK theo [phương pháp đã dùng](CAN_QWK.md) trước khi nộp. Nhánh ba bài treo từng có cận trên 0,92536, nhánh bốn bài hiệu năng chỉ 0,9226. Cả hai đều thiếu dư địa vượt 0,9286. Chỉ thử khi có cơ sở tăng trên mẫu độc lập và cận chưa loại mục tiêu. Hiện chưa có tệp Task 1 mới đạt các tiêu chí này.

## Dùng lượt theo hạn mức thật

Chạy `python -m src.handoff` và kiểm tra lịch sử, điểm đối thủ, số lượt và thời gian còn lại. [Đề](../data/debai.md#L73) ghi 2 lượt/ngày/nhóm. Ảnh chưa cho biết hạn mức mới hay cách phân bổ. Không nộp thử để kiểm tra hạn mức.

- **Nếu dùng chung hai lượt và có ứng viên Task 1 đủ bằng chứng**, dành một lượt thử và một lượt khôi phục [V15](../results/NOP_BAI/01_TOT_NHAT/Task1_V15_0.9180/predictions.json) nếu điểm giảm. Sau khi đã khôi phục Task 3, nếu không có ứng viên thì ưu tiên khôi phục Task 2 V13. Có thể giữ lượt chưa dùng.
- **Nếu lượt riêng từng task**, khôi phục Task 2 V13 khi được phép và giữ hai lượt Task 1 cho thử nghiệm có đối chứng. Không tính lượt nhầm 0,3797 vào thành tích. Nếu chưa báo sự cố, xem [bản ghi](RA_SOAT_NOP_NHAM_TASK2.md).
- **Task 3** đã tăng 0,0030 nhờ 17 lời P1. Không nộp V18ab. Nếu cần nghiên cứu tiếp, chấm mù cặp nhận xét V16a và V18b theo từng loại lỗi, đảo thứ tự trình bày, giữ nhãn cố định. Chỉ thử nhóm mới khi có bằng chứng độc lập và lượt khôi phục.

## Lịch sử trước 15:09 · [Thử nghiệm 16](THU_NGHIEM_16.md)

Giữ Task 1 V11 và Task 2 V11. Với Task 3, chỉ nên thử [V15b](../results/NOP_BAI/02_THU_NGHIEM/Task3_V15b/predictions.json) khi có thể nộp lại [V13](../results/NOP_BAI/03_DA_NOP/2026-12-19_1201/Task3_V13_0.5114/predictions.json) nếu điểm giảm. Điểm bằng nhau sau làm tròn chưa bảo đảm cùng hạng. Nếu Task 3 xuống hạng 3 trong khi các hạng khác giữ nguyên, hai nhóm đứng đầu cùng có trung bình 2,00.

## Khuyến nghị trước thử nghiệm 16

1. Giữ bộ đang dẫn đầu. [Task 3 V14](TASK3_V14.md) là ứng viên đáng kiểm chứng trước. F1 nhãn mẫu tăng 0,01041 nhưng chỉ một bài thật tốt hơn. Bảy cải thiện tổng hợp đều thuộc dạng ghép tên. Mỗi tiêu chí của Qwen đổi ý ở 33/47 cặp khi đảo thứ tự. Không có căn cứ quy đổi mức tăng F1 thành mức tăng điểm máy chủ. Để giảm rủi ro, cần đối chứng độc lập chỉ sửa văn bản, giữ nhãn cố định và kiểm tra mức 2 trên các ca do nhóm tự tạo.
2. [Task 1 V12](TASK1_V12.md) đổi bảy điểm logic. Cận có điều kiện 0,919725 thấp hơn mục tiêu. Nhóm đang hơn người dẫn đầu khoảng 8 lượt logic nhưng kém 19 lượt độ phức tạp và 11 lượt ca biên. V3 từng trừ điểm 21 bài loại trùng có chi phí gần bậc hai và QWK giảm 0,0038. Trước khi thử lại, cần phân biệt cách làm có thể chấp nhận ở cận đề với lỗi vượt thời gian thật. Kiểm tra cận trên bằng chương trình đối chứng. Cần kiểm tra giao diện P1 vì lỗi tập trung ở đó trên mẫu. Không bỏ quy tắc tiên quyết.
3. Giữ Task 2 V11. [Đề](../data/debai.md) ghi hai lượt mỗi ngày mỗi nhóm. Không suy ra số lượt thực tế còn lại từ ảnh. Bản chính và các đợt cũ nằm trong [nhật ký](../results/NOP_BAI/README.md).

## Lịch sử đợt 11:40 ngày 19/12

[Bản lưu](../results/NOP_BAI/03_DA_NOP/2026-12-19_1140/) V8/V11/V12 đạt 0,9090, 0,3665 và 0,5099.

## Lịch sử đợt 11:05 ngày 19/12

[Bộ ba đã nộp](../results/NOP_BAI/README.md) · [ZIP dự phòng kèm điểm](../results/NOP_BAI/03_DA_NOP/2026-12-19/2026-12-19.zip). Đã đối chiếu nguồn với tệp trong ZIP trước khi nộp và lưu riêng các bản đã chấm.

| Bản | Điểm public | Thay đổi | Quyết định |
|---|---:|---:|---|
| [Task 1 V6](TASK1_V6.md) | 0,9029 | +0,0038 | Giữ. Tập trung những bài sai nhiều điểm vì QWK phạt theo bình phương độ lệch |
| [Task 2 V11](TASK2_V11.md) | 0,3665 | +0,0034 | Giữ hạng nhất, chưa có lợi ích trực tiếp về hạng nếu tiếp tục tăng |
| [Task 3 V9b](TASK3_V9.md) | 0,4634 | −0,0168 | Giữ bản sao làm mốc. Chưa thể khôi phục đúng V6 từng đạt 0,4802 |

[Task 1 V7](TASK1_V7.md) đã kiểm tra độ phức tạp và ca biên trên các bài không có kết quả. Mức trần QWK có điều kiện dưới 0,9151. Còn xa mốc 0,9287. Hai nhóm này thiếu lần lượt khoảng 20 và 15 lượt khớp so với hạng nhất. Mục tiêu tiếp theo là giảm các sai lệch lớn của tổng điểm, đặc biệt trên bài nhiều câu. Xem [đối chiếu các chiều rubric](../results/BANG_XEP_HANG_3_TASK.md).

[Task 3 V10](TASK3_V10.md) thử thu hẹp nhãn phụ. Cả hai tập phát triển đều tăng nhẹ F1 nhãn, nhưng chỉ đổi 15/328 bài public. Chưa đủ căn cứ để dùng lượt. Bản cũ 0,4802 cũng sẽ đứng thứ tư nếu các điểm khác giữ nguyên.

Trong 32 mẫu thật Task 1 V6, bốn bài lệch 5, 6, 8 và 6 điểm chiếm 161/171 tổng bình phương sai số. Ba bài đầu bị chặn P1 và một bài bị chú thích toàn bộ. Đây là dữ liệu phát triển. Cần xác minh cách gọi hàm đọc tệp, cách xử lý bài bị chú thích và quy định chấm phần làm được. Tiếp tục tuân thủ P1, không tự cho điểm các câu phụ thuộc khi P1 sai.

### Hướng kiểm chứng tiếp theo

Khi có thêm bài đã chấm ở bốn dạng đề còn thiếu, dành riêng các bài này để đánh giá. Ưu tiên kiểm tra nhãn thừa trong Task 3. Thử nghiệm [tách theo đề](../src/experiments/diagnosis_study.py) trên 32 mẫu cho F1 trung bình từng bài như sau. Hai tập nhãn rỗng cùng lúc tính 1.

| Cách xác định nhãn | GCC 11 | GCC 15 |
|---|---:|---:|
| Kết hợp luật và mô hình với ngưỡng 0,80 | 0,67500 | 0,63750 |
| Tăng ngưỡng lên 0,95 | 0,73333 | 0,69792 |
| Chỉ dùng luật | 0,85729 | 0,83750 |

Mỗi lượt giữ lại một đề để đo, học mô hình trên đề còn lại và dữ liệu tổng hợp. Các luật đã tham khảo cả hai đề. Chỉ số này chỉ đo bộ nhãn, không thể suy ra điểm phản hồi. V9b giữ nguyên nhãn. [Khôi phục cache](REPRODUCE.md) để đọc `results/runs/experiments/rank_study/runs/diagnosis-v2/summary.json`.

## Mốc so sánh vòng trước · V5, V10, V8

Đã chạy 32 bài có nhãn, 328 bài public và 439 chương trình tổng hợp từ 15 gốc. 239/328 bài public thuộc bốn dạng vắng mặt trong tập mẫu. Điểm bên dưới đo trên cùng dữ liệu ở hai môi trường. Mẫu thật đã được xem khi phát triển quy tắc. Chưa có điểm public cho ba bản thử.

| So sánh | GCC 11.4 | GCC 15.2 | Nhận xét |
|---|---:|---:|---|
| [Task 1 V4 → V5](TASK1_V5.md) · QWK 32 mẫu | 0,7722 → 0,7803 | 0,7660 → 0,7760 | Hai bài đổi, số bài lệch từ 3 điểm giảm từ 6 còn 5 |
| Task 1 · MAE 32 mẫu | 1,1562 → 1,0938 | 1,2188 → 1,1562 | Thấp hơn tốt hơn |
| [Task 2 V9 → V10](TASK2_V10.md) · Macro-F1 32 mẫu | 0,76340 → 0,76340 | 0,70340 → 0,70340 | Không có mẫu ghép tên |
| Task 2 · Macro-F1 439 bài tổng hợp | 0,65039 → 0,65067 | 0,63439 → 0,63467 | Tăng 0,00028 ở cả hai môi trường, từ hai gốc |
| [Task 3 V6 → V8 ABC](TASK3_V8.md) · F1 tập từ 18 mẫu Level 2 | 0,26205 → 0,26080 | 0,25550 → 0,25498 | Ba mẫu đổi. Chỉ số này không đo điểm sư phạm của máy chủ |

**Task 3.** Ưu tiên kiểm định phản hồi cho ghép tên, đọc CSV và các hàm sau P1. Các phép dò nhận ra 63/63 lỗi được cài vào chương trình đối chứng và không báo sai ở 26 ca đúng. Điều này xác nhận phép dò trên tình huống thiết kế. V7 từng tăng độ trùng từ nhưng mất 0,0191 điểm public. Không chọn bản nộp chỉ theo số lỗi cài được phát hiện hay chỉ số từ vựng.

**Task 1.** Sáu thay đổi public gồm bốn bài loại trùng, một hàm lũy thừa tự viết và một trường hợp tương thích trình biên dịch. Không cho điểm các câu sau khi trượt P1. Nếu bộ V4 dựng lại đạt đúng 0,8991 và dùng QWK chuẩn trên 328 bài, cận trên của riêng sáu thay đổi này ở cả hai môi trường đều dưới 0,927. Giả định về điểm của bản dựng chưa được xác nhận. Muốn thu hẹp chênh lệch với 0,9286 cần thêm bằng chứng về điều kiện P1, cách cho điểm từng phần và ca biên.

**Task 2.** Chỉ hai bài ghép tên thỏa cả 63 ca thử và hết lỗi khi thay một phép so sánh trên bản sao tạm. Giữ hạng nhất hiện có. Mẫu độc lập do giảng viên gán nhãn sẽ giúp xác định khi nào lỗi dấu bằng cần cả nhãn logic lẫn thuật toán.

## Ba tệp thử sau khi đối chiếu hai môi trường

Những tệp trung gian của đợt cũ trong thư mục stability có thể xem sau khi chạy `python -m src.portable_results restore`.

Chọn bộ GCC 11.4 làm nền vì gần cấu hình Ubuntu 22.04 trong báo cáo và tái lập được Macro-F1 mẫu lẫn tổng hợp của V9. Chỉ giữ thay đổi nếu hai môi trường cho cùng đầu ra trước sửa và cùng đầu ra sau sửa trên cùng mã bài. Những hàng còn lại giữ dự đoán GCC 11.4. Đây là cách chọn bảo thủ nhằm kiểm soát chênh lệch giữa hai lần chạy. Cả hai đều khác bản đã chấm.

| Tệp thử cục bộ | Số bài khác giữa hai bản nền | Sửa trên GCC 11 / 15 | Giữ sau đối chiếu | Đầu SHA-256 |
|---|---:|---:|---:|---|
| Task 1 V5 (`task1/predictions.json`) | 7 | 6 / 6 | 6 | `3fd2c67d93c1` |
| Task 2 V10 (`task2/predictions.json`) | 15 | 2 / 2 | 2 | `1607ed4d6a3a` |
| Task 3 V8 đã lọc (`task3/predictions.json`) | 40 | 28 / 30 | 23 | `a447b98f0123` |

Mỗi tệp hợp lệ cho đủ 328 mã. Task 3 giữ 328 bộ nhãn, 115 phản hồi Level 1 và 50 phản hồi Level 3 của V6 dựng trên GCC 11.4. Chỉ 23 phản hồi Level 2 đổi, gồm 11 bài ghép tên, 7 bài trận đánh, 3 bài cây và 2 bài danh sách. Không có cảnh báo từ bộ kiểm tra mức và lộ lời giải. So với V6 trên máy chủ, chưa biết có bao nhiêu hàng khác.

Nếu điểm Task 3 là trung bình đều của 328 bài và chỉ 23 bài đổi so với bản đã chấm, mỗi bài đổi cần tăng trung bình khoảng 0,317 để đạt 0,5024. Cả hai giả định đều chưa xác nhận. Đây là phép tính về phạm vi, không phải dự báo.

## Sai lệch khi chạy lại và dữ liệu cần bổ sung

Không còn ba tệp cũ V4/V9/V6. SHA-256 trong [danh mục](../src/submission_archive.py) vẫn giữ nguyên. Dữ liệu nguồn đã qua kiểm tra. Cùng mô hình Qwen2.5-Coder 1.5B, cùng lượt suy luận đầu, seed 42 và cùng 439 biến thể tổng hợp được giữ lại. Lượt xem xét thứ hai dùng kết quả chạy C++ riêng của từng môi trường. Công cụ C++11 chạy trong Bubblewrap, lần lượt với thư viện và trình biên dịch Ubuntu 22.04 và Ubuntu 26.04. Cả hai dùng cùng máy Linux và Python 3.12.

| Bản | SHA-256 lịch sử | Dựng GCC 11 | Dựng GCC 15 |
|---|---|---|---|
| Task 1 V4 | `0599058723da` | `cc24a1f47d37` | `d3d7ee28fcf1` |
| Task 2 V9 | `43c5af99c66d` | `4a22c1b06cdd` | `929f1150202b` |
| Task 3 V6 | `1910aca66d2a` | `04fdaa40f8b5` | `bd6a53212259` |

Cả hai môi trường biên dịch thành công 247/328 bài. Trong 19 bài public có kết quả khác nhau ở bước kiểm thử C++ đầu tiên, đã chạy lại mỗi bài thêm hai lần trong thư mục tạm, không dùng lại kết quả cũ. GCC 11 (`gcc11_checks.json`) lặp đúng cả hai lượt trên 12/19 bài. GCC 15 (`gcc15_checks.json`) đạt 14/19. Tổng cộng 8 bài dao động ở ít nhất một môi trường. Không bài nào trong 8 bài này được sửa bởi ba bản thử đã lọc. Chưa thể quy mọi khác biệt cho phiên bản GCC. Trên Task 3, giữa hai lần dựng V6 có 37 bộ nhãn và 31 phản hồi khác nhau, hợp lại là 40 bài.

- Nếu hệ thống cho phép tải lại lịch sử, ưu tiên V6 lúc 17:08 ngày 18/12, rồi đối chiếu SHA-256 trước khi tính tới lượt thử. Bộ V6/V11/V9b đã có bản sao riêng.
- Hữu ích nhất cho bước phát triển là mẫu bổ sung đã chấm hợp lệ cho ghép tên, loại trùng, cây và trận đánh. Cần ưu tiên mẫu Level 2, cách cho điểm khi P1 đọc thiếu hoặc sai trường, và quy tắc phân biệt nhãn logic với thuật toán. Không cần gửi lại bộ public hiện có.
- [Đề bài](../data/debai.md) giới hạn hai lượt/ngày/nhóm và tính bài nộp gần nhất. Hai bộ đã nộp ngày 19/12 là V6/V11/V9b và V8/V11/V12. Xếp hạng private chiếm 30% điểm đồ án. Phân tích sai lệch có thể dùng trong phần đánh giá khả năng tái lập, chưa đủ để kết luận dữ liệu hoặc bộ chấm sai.

## Cách chạy với cache hiện tại

Các lệnh sau chạy từ thư mục gốc Linux có Bubblewrap và môi trường Python của dự án. Lệnh đầu dựng lại từng task trong `results/runs/experiments/rebuilt/`. Chỉ phục hồi bản đã chấm vào `01_TOT_NHAT` nếu trùng SHA-256. Ba lệnh tiếp theo dùng bằng chứng cùng môi trường. Lệnh cuối đối chiếu kết quả của hai môi trường đã lưu.

```bash
.venv/bin/python -m src.experiments.rebuild_public
.venv/bin/python -m src.experiments.task1_v5
.venv/bin/python -m src.experiments.task2_v10
.venv/bin/python -m src.experiments.task3_v8
.venv/bin/python -m src.experiments.stability
.venv/bin/python -m unittest -q
```

Để tạo lại từ đầu, chuẩn bị cache riêng trong hai thư mục làm việc theo [hướng dẫn](REPRODUCE.md). Với cache mới dùng `src.experiments.rebuild_public` sau các bước tạo bằng chứng và đối chứng thay cho bước kiểm tra cứng SHA lịch sử. Chạy bốn lệnh thí nghiệm đầu ở từng môi trường. Truyền đường dẫn tới hai thư mục `runs` cho `stability` bằng `--primary` và `--secondary`. Trên máy này chúng lần lượt là `results/runs/experiments/gcc11/` và `results/runs/`. Git lưu dự đoán và bản nén cache. Dữ liệu lớp gốc được quản lý riêng.

Đã dùng OpenAI Codex chia công việc theo ba task, kiểm thử và đối chiếu lại kết quả. Claude CLI đối chiếu phép tính thứ hạng và phản biện phương pháp trên số liệu tổng hợp đã bỏ tên. Không cung cấp mã sinh viên cho Claude. Phần suy luận trên bài làm dùng Qwen cục bộ.

## Phụ lục · Chuyển máy khi có dữ liệu và bộ bằng chứng gốc

Từ PowerShell, dùng tài khoản có quyền đọc repository. Chọn thư mục cha chưa có thư mục `deeplearning`.

```powershell
git clone --branch main https://github.com/hoc-thacsy/deeplearning.git
Set-Location .\deeplearning
git log -1 --oneline
py -3.10 -m pip install -r src/requirements.txt
py -3.10 -m unittest -q
git switch -c experiment/task3-v8
```

Nếu đã clone trên máy đó, kiểm tra `git status -sb`, bảo lưu thay đổi đang làm rồi chạy `git switch main` và `git pull --ff-only origin main`. Có thể sửa code và chạy kiểm thử đơn vị ngay khi có Python 3.10 cùng các thư viện. Kho lưu riêng dự đoán và bản nén cache. Kho riêng đã có bộ mẫu và public của lớp. Môi trường Python và trọng số mô hình nền nằm ngoài Git.

Để tái lập, đặt lại dữ liệu được cấp quyền theo [mục 2](REPRODUCE.md#2-dữ-liệu-do-lớp-cấp), kể cả `data/t3-feedback/task3_requested_levels.json`. Cài WSL Ubuntu 22.04, g++, Bubblewrap và Ollama theo hướng dẫn. Nếu chuyển cache giữa hai máy được phép dùng dữ liệu, dùng kênh riêng, giữ nguyên đường dẫn dưới `results/runs/`, phiên bản mô hình và dấu kiểm tra đầu vào. Khi thiếu một phần cache, thêm `-Prepare`. Khi dữ liệu hoặc phiên bản thay đổi, tạo lại từ thư mục sạch. Không chạy mã sinh viên ngoài sandbox.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\src\scripts\run_project.ps1 -BestPublic
py -3.10 -m src.verify_submissions
py -3.10 -m src.experiments.audit_task3_v6
```

Đối chiếu các tiền tố SHA-256 sau khi trình kiểm tra xác nhận đủ 328 mã mỗi tệp. Nếu sai, dừng và xem lại dữ liệu, cache, phiên bản công cụ và xuống dòng Windows. Không sửa mã băm kỳ vọng để bỏ qua sai lệch.

| Thư mục trong `results/NOP_BAI/01_TOT_NHAT/` | Đầu SHA-256 của `predictions.json` |
|---|---|
| Task1_V4_0.8991 | `0599058723da` |
| Task2_V9_0.3631 | `43c5af99c66d` |
| Task3_V6_0.4802 | `1910aca66d2a` |

`-Private` vẫn dùng V2, V7, V6. Chỉ xem xét chuyển các thay đổi public sau khi thử với cấu trúc và điều kiện của tập riêng tư được cấp. Các lệnh trên không gửi bài.
