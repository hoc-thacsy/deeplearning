# Giới hạn tăng QWK khi đã có MAE

**Đợt 12:01.** Chạy `python -m src.experiments.score_ceiling Task1_V12` để đối chiếu V12 với mốc V11 đã nộp, QWK 0,9146 và MAE 0,8567. Cận trên có điều kiện làm tròn lên là 0,919725. Với các bản thử trước đó chương trình dùng mốc V8 như bên dưới.

Kết quả Task 1 V8 trên bảng public là QWK 0,9090, MAE 0,9055. Nếu hệ thống dùng QWK chuẩn trên thang 0–10, 328 bài trọng số đều, không đổi tập chấm và làm tròn tới bốn chữ số, **V9 có QWK dưới 0,9268 và V10 dưới 0,9280**. Cả hai mức đều thấp hơn 0,9286 của người dẫn đầu. Phép tính chỉ dùng hai vectơ dự đoán, hai chỉ số tổng hợp và thang điểm. Không cần biết điểm thật từng bài.

Chạy `python -m src.experiments.score_ceiling Task1_V9` từ bản clone. Thay tham số cuối bằng tên phiên bản để kiểm tra một bản khác. [Mã tính](../src/experiments/score_ceiling.py) và [kiểm thử trên ví dụ giả lập](../tests/test_portable_results.py) chỉ dùng thư viện chuẩn.

## Cách tính

Gọi $p$ là dự đoán V8, $p+c$ là bản mới, $y$ là điểm tham chiếu, $d=y-p$, $u$ là trung bình của $p$ và $S=\sum_i(p_i-u)^2$. Đặt $A=n(\mathrm{MAE}+0{,}00005)$, $q_+$ và $q_-$ là QWK đã hiển thị cộng và trừ 0,00005. Khi đó $\sum_i |d_i|\le A$.

Mẫu số của QWK sau khi khử hệ số chung là $E=S+\sum_i(y_i-u)^2$. Với QWK cũ $q=1-\sum_i d_i^2/E$, khai triển cho

$$qE = 2S+2\sum_i(p_i-u)d_i.$$

Gọi $D=2\sum_i c_i d_i-\sum_i c_i^2$ là mức giảm tổng sai số bình phương. Mỗi số hạng của $D$ tuyến tính theo $y_i$ nên tổng các giá trị lớn nhất tại hai đầu thang điểm là một cận trên $D_{max}$.

Lấy $k$ nhỏ nhất trong các tỷ lệ $p_i/c_i$ khi $c_i>0$ và $(10-p_i)/|c_i|$ khi $c_i<0$. Theo dấu của $d_i$, ta có $10|d_i|+2(p_i-5)d_i\ge 2kc_id_i$. Cộng các bất đẳng thức này cho

$$qE\ge 2S-(10+|10-2u|)A+k(D+\sum_i c_i^2).$$

Gọi $\Delta$ là thay đổi mẫu số. Nó bằng $\sum_i(2p_i c_i+c_i^2)-2\bar y\sum_i c_i$. Dùng hai đầu khoảng $[u-A/n,u+A/n]$ giao với $[0,10]$ để chặn $\Delta$ từ dưới và trên. Từ đó $E+\Delta\ge F+BD$, với

$$ F=\frac{2S-(10+|10-2u|)A+k\sum_i c_i^2}{q_+}+\Delta_{min},\qquad B=k/q_+ . $$

Đặt $M=(1-q_-)\max(0,\Delta_{max})$. QWK mới bằng $q+(D+(1-q)\Delta)/(E+\Delta)$. Nếu $D+M\le0$ thì nó không vượt $q_+$. Nếu $D+M>0$ và $F>BM$, phân thức $(D+M)/(F+BD)$ tăng theo $D$ và có mẫu dương. Dùng $D_{max}$ cho cận cuối cùng. Khi không đủ điều kiện, mã trả cận hiển nhiên 1.

Với V9, $D_{max}=164$, $k=1{,}5$, $F$ xấp xỉ 8.889,64 và $B$ xấp xỉ 1,65007. Cận là 0,927881 khi làm tròn lên sáu chữ số. Cận chỉ loại trừ một số mục tiêu. Cận cao hơn điểm đối thủ không đảm bảo vượt hạng.

## Siết cận khi chỉ sửa một vài điểm

Đặt $L=\sum_i(10|d_i|+2(p_i-5)d_i)$ và $C=(2S-(10+|10-2u|)A)/q_++\Delta_{min}$. Khi đó mẫu số mới ít nhất là $C+L/q_+$. Đặt $L_*=\sum_{c_i\ne0}2p_i(10-p_i)$ và $h=(D_{max}+M)/(C+L_*/q_+)$ khi mẫu dương.

Nếu $10h\le q_+\min_{c_i\ne 0}|c_i|$, biểu thức $D-hL/q_+$ theo mỗi $d_i$ có độ dốc cùng dấu với $c_i$ ở cả hai phía của 0, hoặc có độ dốc 0. Vị trí cực đại vẫn nằm ở đầu mút dùng để chặn $D$. Với $c_i=0$, phần phạt nhỏ nhất bằng 0. Suy ra $D-hL/q_+\le D_{max}-hL_*/q_+$, nên $D+M\le h(C+L/q_+)$. Mức tăng tối đa không vượt $h$. Kết hợp hai cận bằng cách lấy số nhỏ hơn nếu đủ điều kiện.

| Phiên bản | Cận dùng MAE đầu tiên | Cận sau khi siết, làm tròn lên |
|---|---:|---:|
| V9 | 0,927881 | 0,926715 |
| V10 | 0,929238 | 0,927936 |

Với [V11](TASK1_V11.md), cùng phép tính cho cận 0,929227 khi làm tròn lên.
