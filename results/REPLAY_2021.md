# Đối chiếu lần chạy trên máy Linux

Bộ đã chấm lúc 20:21 ngày 19/12/2026 được đối chiếu bằng `python -m src.replay_1201 --current` với mã tái lập từ commit `e99195e`. Máy dùng Intel Core i5-14400, Python 3.12.14, g++ 15.2 và Bubblewrap. Lệnh chạy trong thư mục tạm với dữ liệu lớp và kết quả chạy trước đã lưu. Bước task2_v12 tạo cả V12 và V13. Bước task3_v15 tạo cả V15 và V15b.

```text
portable_results 0.62 s
experiments.task1_v9 0.4 s
experiments.task1_v10 0.33 s
experiments.task1_v11 0.14 s
experiments.task2_v11 30.49 s
experiments.task3_v13 2.59 s
experiments.task1_v15 0.97 s
experiments.task3_v14 9.06 s
experiments.task3_v15 0.59 s
experiments.task2_v12 18.78 s
OK Task1_V15 1a077c1536b8f5f3478c2e7f7cad7465c1741b642d907ff861742074f86f5759
OK Task2_V13 e1bb446a533e11d9b45225a79c592a5380f0e43999f8be8741c4407b9c81ca62
OK Task3_V15b f2855ec37a9abd2ee7601c4ad003c5a937947a1847563f56a3ca4d3549706e85
Total elapsed 64.0 s
```

[Manifest đối chiếu](NOP_BAI/03_DA_NOP/2026-12-19_2021/manifest.json) · [Bảng điểm theo ảnh](BANG_XEP_HANG_3_TASK.md) · [Hướng dẫn tái lập](../docs/REPRODUCE.md)

Đơn vị thời gian là giây. Hai bước của Task 2 chiếm 49,27 trong 64,00 giây. Phạm vi gồm giải nén, chạy lại các bước quyết định, một số phép thử bổ sung và đối chiếu tệp. Huấn luyện LoRA, tạo toàn bộ câu trả lời mô hình và đo điểm private nằm ngoài phạm vi. SHA-256 kiểm tra nội dung tệp local. Bảng điểm public do người học cung cấp.
