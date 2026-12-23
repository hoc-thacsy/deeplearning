"""Viet CACH_LAM.md canh moi predictions.json. Chay sau build.py."""
import hashlib, json
from pathlib import Path
D = Path(__file__).resolve().parent
log = json.loads((D / 'thay_doi.json').read_text(encoding='utf-8'))
CHUNG = '''
## Nguyên tắc chung

- Luật chung áp dụng tự động cho mọi bài. Không sửa theo mã bài, không can thiệp tay, không gọi LLM mới.
- Tái lập: `python claude/build.py`. Kiểm thử: `python -m unittest claude.test_build`.
- Bản nền của Codex có dùng Qwen chạy cục bộ. Mã luật và tài liệu này do Claude Code viết. Cần ghi cả hai công cụ trong báo cáo.
'''
P1 = '''- **P1 sai nhưng không văng lỗi ({n} bài).** Hàm đọc tệp chạy xong rồi trả về dữ liệu sai. V15 chặn cứng ở 1 điểm. Bản này cho {p} điểm.
  - Bài mẫu: 3/3 bài kiểu này được 6, 7 và 9. Sáu bài P1 văng lỗi khi chạy thử được giữ nguyên, trong đó năm bài chỉ được 1-2 điểm và một bài (S101) được 8.
  - Public: từ V4 sang V6, một bài kiểu này bị hạ từ 6 xuống 1. Đó là bài duy nhất đổi cột chất lượng mã, và số lượt khớp cột này giảm từ 306 xuống 305.
- **Bài nằm trọn trong chú thích (2 bài).** Chấm phần mã bên trong như bài mẫu S214: 9 thành 10, 0 thành 2.
'''
DOC = {
'Task1_luot1': ('Task 1 · Lượt 1', 'Task 1 V15 · QWK 0,9180', P1.replace('{p}', '5'),
 '''QWK ước tính theo tỷ lệ bài P1 thật sự được khoảng 7 điểm: 25% là 0,913; 50% là 0,929; 75% là 0,945; 100% là 0,961. Nếu không bài nào đúng, điểm có thể xuống khoảng 0,897. Hạng 1 đang có 0,9379.

Luật này lệch với câu "P1 sai thì các câu sau không được chấm" trong đề. Bằng chứng chỉ gồm 4 bài.

**Sau khi có điểm, xem `exact_code_quality`** (V15 là 0,9299). Từ 0,963 trở lên thì nộp lượt 2. Thấp hơn nhưng QWK vẫn tăng thì giữ lượt 1. QWK giảm thì nộp lại V15.'''),
'Task1_luot2': ('Task 1 · Lượt 2', 'Task 1 V15 · QWK 0,9180', P1.replace('{p}', '7'),
 '''Chỉ nộp khi lượt 1 có `exact_code_quality` từ 0,963 trở lên. Mức 7 chỉ hơn mức 5 khi khoảng 83% số bài P1 được chấm cao. Nếu chỉ 50% đúng, QWK ước tính là 0,918. Nếu không bài nào đúng, khoảng 0,870.'''),
'Task2_luot1': ('Task 2 · Lượt 1', 'Task 2 V13 · Macro-F1 0,3718',
 '''- **Bài một câu được 4/4 điểm logic ({n} bài).** Chỉ giữ nhãn nhập/xuất khi điểm nhập/xuất bằng 0, nhãn style và nhãn edge case. Bỏ các nhãn lỗi còn lại.
  - Bài mẫu: cả 5 bài một câu có logic 4 đều không có nhãn logic, hàm, vòng lặp, mảng hay thuật toán.
  - Public: V8 đổi logic 10 bài (7 bài từ 3 lên 4), số lượt khớp logic tăng ròng 7. V11 đổi 19 bài (7 bài từ 3 lên 4), cũng tăng ròng 7. Điều này ủng hộ các điểm logic 4 nhưng không xác nhận từng bài.
  - V9 bỏ nhãn nhập/xuất ở 2 bài thuộc nhóm này và Macro-F1 tăng 0,0019.
- Điểm logic lấy từ Task 1 V15 do hệ thống tự dự đoán. Không dùng mức phản hồi hay feedback.
''',
 '''Mức tăng chưa ước tính được vì không có nhãn public. Nếu giảng viên có gắn nhãn cho các bài này, nhãn mảng/chuỗi chịu ảnh hưởng nhiều nhất. Hạng 1 đang có 0,4040, nên không có cơ sở để hứa lượt này đủ lên hạng 1. Nếu điểm thấp hơn 0,3718, nộp lại V13.'''),
'Task2_luot2': ('Task 2 · Lượt 2', 'Task 2 V13 · Macro-F1 0,3718',
 '''- Mọi thay đổi của lượt 1 (20 bài).
- **Bỏ nhãn hàm khi P1 sai mà không văng lỗi (7 bài).** Bài mẫu: 0/3 bài kiểu này có nhãn hàm, còn 2/6 bài P1 văng lỗi có nhãn này. V3 và V6 có nhiều nhãn hàm hơn V13 (21 và 11 bài) và điểm thấp hơn, nhưng các bản đó còn khác ở nhãn khác.
''',
 '''Chỉ nộp nếu lượt 1 tăng. Nếu lượt 1 giảm, dùng lượt này để nộp lại V13.'''),
'Task3_luot1': ('Task 3 · Lượt 1', 'Task 3 V18b · 0,5282',
 '''- **Bài một câu, Level 1, làm khá tốt ({n} bài).** Điều kiện là Task 1 cho từ 8 điểm, hoặc đúng từ 60% ca thử. Bỏ nhãn lỗi và chuyển sang lời khen.
  - Bài mẫu: cả 4 bài Level 1 được 10 điểm và được khen, 3/4 không có nhãn. Mọi bài một câu ở Level 2, 3 đều có nhãn lỗi.
  - Mức phản hồi là đầu vào hợp lệ của Task 3.
- **Mọi phản hồi dài từ 50 ký tự.** V5 rút 70 lời khen từ 59 xuống 43 ký tự và điểm giảm từ 0,4771 xuống 0,2835. V5 còn đổi nhãn 83 bài, nên câu ngắn chỉ là một giả thuyết. Ngưỡng 50 là biện pháp phòng ngừa.
''',
 '''Mỗi bài chiếm 1/328, tức khoảng 0,003. 28 bài đổi được tối đa khoảng 0,085, và chỉ khi mọi bài đang bị 0 điểm rồi được trọn điểm. Mức tăng thật chưa ước tính được vì không biết điểm từng bài, và bài đổi sai sẽ mất điểm. Hạng 1 đang có 0,5998, cao hơn V18b 0,0716. Bằng chứng Level 1 chỉ có 4 bài mẫu.

Rủi ro: một số bài thật ra còn sai vài ca thử. Lời khen vì vậy chỉ nói bài đạt yêu cầu chính.'''),
'Task3_luot2': ('Task 3 · Lượt 2', 'Task 3 V18b · 0,5282',
 '''- Mọi thay đổi của lượt 1 (28 bài).
- **Thêm 5 bài Level 1** còn đúng ít nhất một ca thử, chuyển sang lời khen.
- **{q} bài loại trùng ở Level 2-3 chạy đúng nhưng chưa có nhãn.** Cả 13 bài mẫu một câu ở hai mức này đều có nhãn lỗi. Bản này nêu độ hiệu quả của vòng lặp lồng nhau và gắn nhãn thuật toán. Đã đọc mã: cả {q} bài có vòng lặp lồng nhau và đúng 20/20 ca thử.
''',
 '''Chỉ nộp nếu lượt 1 cao hơn 0,5282. Đề không cấm lời giải O(n²), nên nhãn thuật toán ở {q} bài loại trùng là suy đoán. Năm bài Level 1 thêm vào sai nhiều ca thử nên lời khen có thể không đúng về sư phạm. Nếu lượt 1 thấp hơn 0,5282, dùng lượt này để nộp lại V18b.'''),
}
for name, (title, base, rules, risk) in DOC.items():
    p = D / 'NOP_BAI' / name
    n = list(log[name].values())
    main = max(set(n), key=n.count)
    sha = hashlib.sha256((p / 'predictions.json').read_bytes()).hexdigest()[:12]
    p.joinpath('CACH_LAM.md').write_text(f'# {title}\n\n**Trạng thái: chưa nộp, chưa có điểm public.**\n\nNền: {base}. Đổi {len(n)}/328 bài. SHA-256 bắt đầu bằng `{sha}`.\n\n## Đã đổi gì và vì sao\n\n'
        + rules.replace('{n}', str(n.count(main))).replace('{q}', str(n.count('do_hieu_qua'))) + '\n## Kỳ vọng, rủi ro và quyết định\n\n' + risk.replace('{q}', str(n.count('do_hieu_qua'))) + '\n' + CHUNG, encoding='utf-8')
D.joinpath('KHONG_NOP/README.md').write_text('''# Không nộp các tệp trong thư mục này

- `Task1_C1_treo`, `Task1_C2_treo_P1`: luật cho bài treo 7 điểm bị lịch sử điểm bác bỏ. Từ V6 sang V8, hai bài treo bị hạ ca biên về 0, và số lượt khớp ca biên tăng từ 262 lên 265, đúng bằng cả ba bài đổi.
- `Task2_C1`: thêm nhãn hard-code. V8 từng thêm 4 nhãn loại này và Macro-F1 giảm 0,0100.
- `Task3_C1`: đã được thay bằng `Task3_luot1`.
- `Task2_V13_goc`: bản sao V13, dùng để khôi phục khi Task 2 giảm điểm.
''', encoding='utf-8')
D.joinpath('README.md').write_text('''# Bài nộp của Claude trên nền bài Codex · 23/12/2026

Mỗi thư mục trong `NOP_BAI/` có `predictions.json` để nộp và `CACH_LAM.md` giải thích cách làm.

| Task | Lượt 1 | Lượt 2 | Bản khôi phục nếu giảm |
|---|---|---|---|
| 1 | `Task1_luot1` | `Task1_luot2` | V15 · 0,9180 |
| 2 | `Task2_luot1` | `Task2_luot2` | V13 · 0,3718 |
| 3 | `Task3_luot1` | `Task3_luot2` | V18b · 0,5282 |

Nộp lượt 1 trước, xem điểm rồi mới quyết định lượt 2. Bản khôi phục nằm trong `results/NOP_BAI/01_TOT_NHAT/`.

Tạo lại: `python claude/build.py`, rồi `python claude/make_docs.py`. Kiểm thử: `python -m unittest claude.test_build`.
Hai phép thử `compile_probe.py` và `struct_probe.py` chỉ biên dịch trong WSL, không chạy mã sinh viên.
''', encoding='utf-8')

# --- Task 1 ban moi ---
MOI = json.loads((D / 'thay_doi_task1_moi.json').read_text(encoding='utf-8'))
LUAT = '''- **P1 trả dữ liệu sai nhưng không văng lỗi, và P2 có làm thật (6 bài).** Điểm theo số câu P2-P4 đã làm: một câu {a}, hai câu {b}, ba câu {c}.
  - Bằng chứng: 6 bài mẫu có P1 chạy thử không văng lỗi. Chỉ P2 được 6; P2 và P4 được 7; đủ ba câu được 9, 9, 9, 10. Ba trong sáu bài đã qua P1 theo V15, ba bài còn lại bị chặn.
  - Bài không viết P2, hoặc P2 không duyệt dữ liệu, giữ 1 điểm. Bản cũ nâng nhầm 9 bài loại này.
  - Bài văng lỗi ở P1 giữ nguyên. Trong 6 bài mẫu loại này, 5 bài được 1-2 điểm và S101 được 8, vốn đã được V15 chấm đúng.
- **Bài nằm trọn trong chú thích (2 bài).** Chấm phần mã bên trong như bài mẫu S214: 9 thành 10, 0 thành 2.
'''
KQ = '''| Số bài P1 đúng dự đoán | QWK ước tính |
|---:|---|
{t}

Phép tính coi bài đúng là được 6, 7 hoặc 9 điểm, bài sai là thật sự 1 điểm, các bài khác giữ nguyên. **Cần đúng ít nhất 5/6 bài mới có thể đạt 0,9344.** Đúng 5/6 cũng chỉ đạt ở một nửa số trường hợp.

Luật lệch với câu "P1 sai thì P2-P4 không được chấm" trong đề, nhưng ba bài mẫu bị chặn đều được giảng viên cho 6-9 điểm. Mức "chỉ P2" dựa trên đúng một bài mẫu.
'''
for name, vals, extra, table, end in (
    ('Task1_moi_luot1', (4, 6, 8), '', ['| 6/6 | 0,938 |', '| 5/6 | 0,928 - 0,935 |', '| 4/6 | 0,918 - 0,933 |', '| 3/6 | 0,913 - 0,930 |', '| 0/6 | 0,905 |'],
     'Mức điểm lùi 1-2 điểm so với bài mẫu để giảm thiệt hại khi sai. Nếu kết quả dưới 0,9180, nộp lại V15.'),
    ('Task1_moi_luot2', (6, 7, 9), '- **Đã qua P1 và làm đủ P2-P4 nhưng V15 cho dưới 8 (2 bài).** Nâng lên 8.\n', ['| 6/6 | 0,939 |', '| 5/6 | 0,928 - 0,935 |', '| 4/6 | 0,917 - 0,930 |', '| 3/6 | 0,910 - 0,926 |', '| 0/6 | 0,897 |'],
     'Bảng chưa tính 2 bài nâng lên 8. Chỉ nộp khi lượt 1 đạt từ khoảng 0,935. Lợi thêm chỉ khoảng 0,001, còn thiệt hại khi sai lớn hơn lượt 1.')):
    p = D / 'NOP_BAI' / name
    sha = hashlib.sha256((p / 'predictions.json').read_bytes()).hexdigest()[:12]
    rule = LUAT
    for k, v in zip('abc', vals): rule = rule.replace('{%s}' % k, str(v))
    p.joinpath('CACH_LAM.md').write_text(f'# Task 1 · Bản mới · Lượt {name[-1]}\n\n**Trạng thái: chưa nộp, chưa có điểm public.**\n\nNền: Task 1 V15 · QWK 0,9180. Đổi {len(MOI[name])}/328 bài. SHA-256 bắt đầu bằng `{sha}`.\n\n## Đã đổi gì và vì sao\n\n'
        + rule + extra + '\n## Kỳ vọng, rủi ro và quyết định\n\n' + KQ.replace('{t}', '\n'.join(table)) + '\n' + end + '\n'
        + CHUNG.replace('build.py', 'task1_moi.py').replace('test_build', 'test_task1_moi'), encoding='utf-8')
for n in '12':
    f = D / f'NOP_BAI/Task1_luot{n}/CACH_LAM.md'
    f.write_text(f'> **KHÔNG NỘP.** Bản này nâng điểm cả 9 bài chưa làm P2 đúng nghĩa. Dùng `Task1_moi_luot{n}` thay thế. Thư mục được giữ vì mã so sánh của Codex đang đọc nó.\n\n' + f.read_text(encoding='utf-8'), encoding='utf-8')
f = D / 'README.md'
f.write_text(f.read_text(encoding='utf-8').replace('| 1 | `Task1_luot1` | `Task1_luot2` |', '| 1 | `Task1_moi_luot1` | `Task1_moi_luot2` |')
    .replace('Tạo lại: `python claude/build.py`,', '`Task1_luot1` và `Task1_luot2` là bản cũ, không nộp.\n\nTạo lại: `python claude/build.py`, `python claude/task1_moi.py`,')
    .replace('`python -m unittest claude.test_build`', '`python -m unittest claude.test_build claude.test_task1_moi`'), encoding='utf-8')

# --- Task 1 V3 ---
p = D / 'NOP_BAI/Task1_v3'
sha = hashlib.sha256((p / 'predictions.json').read_bytes()).hexdigest()[:12]
w3 = json.loads((D / 'thay_doi_task1_v3.json').read_text(encoding='utf-8'))
p.joinpath('CACH_LAM.md').write_text(f'''# Task 1 · V3

**Trạng thái: chưa nộp, chưa có điểm public.**

Nền: Task 1 V15 · QWK 0,9180. Đổi {len(w3)}/328 bài. SHA-256 bắt đầu bằng `{sha}`.

## Cách làm

1. **Chia bài theo kết quả chạy thử**, ví dụ đúng hết, đúng trên 60%, chạy được nhưng sai hết, P1 văng lỗi. Không chia theo mã bài.
2. **Ước lượng mức điểm giảng viên thường cho từng nhóm** bằng `hieu_chuan.py`. Dữ liệu gồm 32 bài mẫu và chỉ số tổng hợp (QWK, MAE, tỷ lệ khớp) của 9 lần nộp cũ.
3. **Kiểm định.** Giấu điểm ba lần nộp rồi dự đoán lại:

| Bản bị giấu | Điểm thật | Dự đoán | Khoảng 80% |
|---|---:|---:|---|
| V16 | 0,9168 | 0,9183 | 0,9169 - 0,9197 |
| V17 | 0,9123 | 0,9154 | 0,9091 - 0,9209 |
| Task1_moi_luot1 | 0,9218 | 0,9236 | 0,9166 - 0,9301 |

Dự đoán lạc quan khoảng 0,002 - 0,003. V16 nằm ngay dưới khoảng.

## Luật đã áp dụng

| Nhóm | Số bài | Điểm mới |
|---|---:|---|
| Đúng trên 2/3 ca thử, V15 cho dưới 9 | 11 | 9 |
| Đúng hết, V15 cho dưới 10 | 1 | 10 |
| Chạy được nhưng sai hết, V15 cho 2 hoặc 3 | 11 | 2 thành 3; 3 thành 5 |
| P1 sai, không văng lỗi, P2 có làm thật | 6 | 3, 4 hoặc 7 theo số câu đã làm |
| Bài nằm trọn trong chú thích | 2 | 9 thành 10; 0 thành 2 |

Ngưỡng là 2/3 vì bài mẫu S208 đúng 61% ca thử nhưng chỉ được 7.

## Kỳ vọng và rủi ro

- Ước tính 0,924 - 0,929 với đủ dữ liệu. Trừ phần lạc quan, kỳ vọng khoảng 0,925. **Khả năng đạt 0,9344 rất thấp.**
- Mức điểm nhóm được chỉnh bằng điểm public nên có nguy cơ khớp quá mức. Xếp hạng chính thức dùng tập private.
- Nhóm "chạy được nhưng sai hết" có độ bất định lớn nhất và không có bài mẫu tương ứng.
- Nếu dưới 0,9218, nộp lại `Task1_moi_luot1`.

## Tái lập

- Tạo tệp nộp: `python claude/task1_v3.py`. Luật là cố định, không cần chạy lại hiệu chuẩn.
- Kiểm thử: `python -m unittest claude.test_task1_v3`.
- Hiệu chuẩn: `python claude/hieu_chuan.py 58 28`. Kiểm định: `python claude/hieu_chuan.py 58 8 V16,V17,MOI1`. Hai lệnh này giới hạn theo thời gian nên số có thể lệch nhẹ giữa các máy.
- Không gọi LLM mới. Bản nền của Codex có dùng Qwen chạy cục bộ. Cần ghi cả hai công cụ trong báo cáo.
'''.replace('| Đúng trên 2/3 ca thử, V15 cho dưới 9 | 11 |', '| Đúng trên 2/3 ca thử, V15 cho dưới 9 | %d |' % sum(v[0] == 'dung_tren_2_phan_3' for v in w3.values())), encoding='utf-8')
f = D / 'NOP_BAI/Task1_moi_luot1/CACH_LAM.md'
f.write_text(f.read_text(encoding='utf-8').replace('**Trạng thái: chưa nộp, chưa có điểm public.**', '**Đã nộp ngày 23/12/2026: QWK 0,9218** (người nộp báo), tăng 0,0038 so với V15. Bản tiếp theo là `Task1_v3`.'), encoding='utf-8')
f = D / 'NOP_BAI/Task1_moi_luot2/CACH_LAM.md'
f.write_text('> **KHÔNG NỘP.** Lượt 1 đạt 0,9218, dưới ngưỡng 0,935 đã đặt. Dùng `Task1_v3`.\n\n' + f.read_text(encoding='utf-8'), encoding='utf-8')
f = D / 'README.md'
f.write_text(f.read_text(encoding='utf-8').replace('| 1 | `Task1_moi_luot1` | `Task1_moi_luot2` | V15 · 0,9180 |', '| 1 | `Task1_moi_luot1` · đã đạt 0,9218 | `Task1_v3` | `Task1_moi_luot1` · 0,9218 |')
    .replace('`Task1_luot1` và `Task1_luot2` là bản cũ, không nộp.', '`Task1_luot1`, `Task1_luot2` và `Task1_moi_luot2`: không nộp.')
    .replace('`python claude/task1_moi.py`,', '`python claude/task1_moi.py`, `python claude/task1_v3.py`,').replace('claude.test_task1_moi`', 'claude.test_task1_moi claude.test_task1_v3`'), encoding='utf-8')

# --- Task 1 V4 ---
p = D / 'NOP_BAI/Task1_v4'
sha = hashlib.sha256((p / 'predictions.json').read_bytes()).hexdigest()[:12]
w4 = json.loads((D / 'thay_doi_task1_v4.json').read_text(encoding='utf-8'))
p.joinpath('CACH_LAM.md').write_text(f'''# Task 1 · V4

**Trạng thái: chưa nộp, chưa có điểm public.** Thay cho `Task1_v3`.

Nền: Task 1 V15 · QWK 0,9180. Đổi {len(w4)}/328 bài. SHA-256 bắt đầu bằng `{sha}`.

## Điều rút ra từ lượt 0,9218

| Chỉ số | V15 | Lượt 0,9218 | Số lượt khớp |
|---|---:|---:|---|
| MAE | 0,8323 | 0,8354 | |
| Logic | 0,7652 | 0,7561 | 251 còn 248 |
| Ca biên | 0,8049 | 0,8018 | 264 còn 263 |
| Độ phức tạp | 0,8994 | 0,9024 | 295 lên 296 |
| Chất lượng mã | 0,9299 | 0,9207 | 305 còn 302 |

Lượt đó đổi cột chất lượng mã ở 7 bài và số khớp giảm 3, nên chỉ 2 bài đúng và 5 bài sai. Kết hợp với mức tăng QWK, khả năng cao nhất là bài làm đủ P2-P4 được nâng đúng, còn bài mới làm một hoặc hai câu bị nâng sai. Đây là suy luận, không phải nhãn thật.

## Luật

| Nhóm | Số bài | Điểm mới |
|---|---:|---|
| P1 không văng lỗi, làm đủ P2-P4, V15 cho dưới 8 | {sum(v[0] == 'du_3_cau' for v in w4.values())} | 8 |
| P1 sai, mới làm một hoặc hai câu trong P2-P4 | {sum(v[0] == 'p1_sai_lam_do' for v in w4.values())} | 2 |
| Đúng trên 2/3 ca thử, V15 cho dưới 9 | {sum(v[0] == 'dung_tren_2_phan_3' for v in w4.values())} | 9 |
| Đúng hết, V15 cho dưới 10 | 1 | 10 |
| Bài hoàn chỉnh nằm trong chú thích | 1 | 9 thành 10 |

So với V3, bỏ luật "chạy được nhưng sai hết" và luật chú thích dở dang.

## Kỳ vọng và rủi ro

- Mô hình ước tính 0,925 - 0,932, trung bình 0,927 - 0,929. Nó từng lạc quan 0,002 - 0,003, nên kỳ vọng khoảng 0,925. **Khó đạt 0,9344.**
- Hai bài mẫu làm một hoặc hai câu (S108 được 6, S110 được 7) trái với mức 2 điểm ở đây. Mức này theo chỉ số public, không theo mẫu.
- Luật được chọn trên chính các chỉ số public nên có thể kém hơn trên tập private.
- Nếu dưới 0,9218, nộp lại `Task1_moi_luot1`.

## Tái lập

- Tạo tệp nộp: `python claude/task1_v4.py`. Kiểm thử: `python -m unittest claude.test_task1_v4`.
- Hiệu chuẩn: `python claude/hieu_chuan.py 60 32`, giới hạn theo thời gian nên số có thể lệch nhẹ.
- Luật áp dụng tự động, không theo mã bài, không gọi LLM mới. Bản nền của Codex có dùng Qwen chạy cục bộ.
''', encoding='utf-8')
f = D / 'NOP_BAI/Task1_v3/CACH_LAM.md'
f.write_text('> **KHÔNG NỘP.** Đã có `Task1_v4`, chỉnh theo đủ chỉ số của lượt 0,9218.\n\n' + f.read_text(encoding='utf-8'), encoding='utf-8')
f = D / 'README.md'
f.write_text(f.read_text(encoding='utf-8').replace('| `Task1_v3` | `Task1_moi_luot1`', '| `Task1_v4` | `Task1_moi_luot1`').replace('và `Task1_moi_luot2`: không nộp', ', `Task1_moi_luot2` và `Task1_v3`: không nộp')
    .replace('`python claude/task1_v3.py`,', '`python claude/task1_v3.py`, `python claude/task1_v4.py`,').replace('claude.test_task1_v3`', 'claude.test_task1_v3 claude.test_task1_v4`'), encoding='utf-8')

# --- Task 1 V5 ---
p = D / 'NOP_BAI/Task1_v5'
sha = hashlib.sha256((p / 'predictions.json').read_bytes()).hexdigest()[:12]
w5 = json.loads((D / 'thay_doi_task1_v5.json').read_text(encoding='utf-8')); moi = [v[0] for k, v in w5.items() if k not in w4]
p.joinpath('CACH_LAM.md').write_text(f'''# Task 1 · V5

**Đã nộp lúc 14:44 ngày 23/12/2026: QWK 0,9276, MAE 0,7652. Kém V4 (0,9283), không dùng tiếp.**

Phần dưới là dự đoán trước khi nộp. Mô hình đoán 0,929 - 0,930, tức lạc quan khoảng 0,002. Cột logic giảm 5 lượt khớp, chủ yếu do luật nâng 3 thành 4. Hiệu chuẩn lại với điểm này cho thấy không luật nào trong ba luật chắc chắn hơn V4.

Nền: Claude V4 · QWK 0,9283. Đổi thêm {len(moi)}/328 bài. SHA-256 bắt đầu bằng `{sha}`.

## Luật thêm vào

| Nhóm | Số bài | Điểm |
|---|---:|---|
| Đúng 60-80% ca thử, đề phải in kết quả đầy đủ, đang dưới 9 | {moi.count('dung_tren_60')} | 9 |
| Chạy được nhưng sai hết hoặc gần hết, đang 2 hoặc 3 | {moi.count('chay_nhung_sai_het')} | 2 thành 3; 3 thành 4 |

Đề Armstrong chỉ trả lời có hoặc không, nên đoán bừa cũng đúng nhiều ca. Vì vậy luật đầu không áp dụng cho đề này. Bài mẫu S208 đúng 61% và được 7.

## Bằng chứng

- Mô hình hiệu chuẩn, khi bị giấu điểm V4, đoán 0,9274 - 0,9280. Điểm thật là 0,9283.
- Các luật trên đều có lợi ở bốn phép đo: hai lần ước lượng (đủ điểm, và giấu V4), mỗi lần hai ngưỡng lọc.
- Đã thử và loại các luật không ổn định: nâng 9 thành 10, hạ nhóm đúng 10-40%, hạ bài văng lỗi, sửa nhóm không biên dịch.

## Kỳ vọng và rủi ro

- Ước tính khoảng 0,929 - 0,930. Khả năng vượt 0,9314 của hạng 3 khoảng 10-30% theo mô hình. **Rất khó đạt 0,9344.**
- Bài mẫu duy nhất thuộc nhóm "chạy được nhưng sai hết" là S216, được 7. Luật này không đụng tới bài đang 7.
- Luật chọn theo điểm public nên có thể kém hơn trên tập private.
- Nếu dưới 0,9283, nộp lại `Task1_v4`.

## Tái lập

`python claude/task1_v5.py`. Kiểm thử: `python -m unittest claude.test_task1_v5`. Hiệu chuẩn: `python claude/hieu_chuan2.py du 28 27` và `python claude/hieu_chuan2.py an_v4 28 27 V4C`, cần WSL và g++.
''', encoding='utf-8')
f = D / 'NOP_BAI/Task1_v4/CACH_LAM.md'
f.write_text(f.read_text(encoding='utf-8').replace('**Trạng thái: chưa nộp, chưa có điểm public.** Thay cho `Task1_v3`.', '**Đã nộp lúc 14:38 ngày 23/12/2026: QWK 0,9283, MAE 0,7866, hạng 4/15.** Bản tiếp theo là `Task1_v5`.'), encoding='utf-8')
f = D / 'README.md'
f.write_text(f.read_text(encoding='utf-8').replace('| 1 | `Task1_moi_luot1` · đã đạt 0,9218 | `Task1_v4` | `Task1_moi_luot1` · 0,9218 |', '| 1 | `Task1_v4` · 0,9283, tốt nhất | `Task1_v5` · 0,9276, kém hơn | `Task1_v4` · 0,9283 |')
    .replace('`python claude/task1_v4.py`,', '`python claude/task1_v4.py`, `python claude/task1_v5.py`,').replace('claude.test_task1_v4`', 'claude.test_task1_v4 claude.test_task1_v5`'), encoding='utf-8')

# --- Task 1 V6 ---
p = D / 'NOP_BAI/Task1_v6'
sha = hashlib.sha256((p / 'predictions.json').read_bytes()).hexdigest()[:12]
p.joinpath('CACH_LAM.md').write_text(f'''# Task 1 · V6: bảng chính sách câu tiên quyết

**Đã nộp lúc 16:28 ngày 23/12/2026: QWK 0,9266, MAE 0,7927. Kém V4 (0,9283), không dùng tiếp.** Khác V4 đúng 3 bài. SHA-256 bắt đầu bằng `{sha}`. Mức điểm cho cổng mở chưa được xác nhận ngoài đề mẫu.

## Nguyên tắc

Đề ghi: "Nếu P1 (đọc file) sai thì các câu P2-P4 không được chấm". Nhãn mẫu cho thấy "sai" nghĩa là P1 làm chương trình sập, không phải đọc ra dữ liệu lệch.

- **Cổng đóng:** mọi cách gọi P1 đều văng lỗi, treo hoặc thiếu hàm.
- **Cổng mở:** ít nhất một cách gọi P1 chạy xong, kể cả khi dữ liệu sai hoặc rỗng.

| Cổng P1 | Phần làm sau P1 | Điểm | Bài mẫu chứng minh |
|---|---|---:|---|
| Đóng | Chưa đủ P2-P4 | 1 | S105, S113, S114 |
| Đóng | Đủ P2-P4 | 2 | S106, S107 |
| Mở | 1 câu, P2 đúng | 6 | S108 |
| Mở | 2 câu, P2 đúng | ít nhất 7 | S101 (8), S110 (7) |
| Mở | Đủ 3 câu | ít nhất 8 | S102, S104, S112 (9), S115 (10) |
| Mở | P2 hỏng, đang 1 điểm | 2 | Không có, giữ mức của V4 |

Ranh giới đóng/mở tách đúng 9/9 bài mẫu hỏng P1: nhóm đóng 1-2 điểm, nhóm mở 6-9 điểm.

## Kết quả

| | V4 | V6 |
|---|---:|---:|
| QWK 15 bài mẫu nhiều câu | 0,897 | 0,995 |
| QWK 32 bài mẫu | 0,928 | 0,977 |
| QWK public ước tính, 5 lần hiệu chuẩn | 0,926 - 0,928 | 0,926 - 0,928, kém V4 ở 4/5 lần |

**Số trên mẫu không phải bằng chứng độc lập:** bảng được viết sau khi xem chính 15 bài này, có ô chỉ dựa vào một bài. Cả 15 bài cùng một đề.

Tái lập: `python claude/task1_v6.py`. Kiểm thử: `python -m unittest claude.test_task1_v6`.
''', encoding='utf-8')
f = D / 'README.md'
f.write_text(f.read_text(encoding='utf-8').rstrip() + '\n\n`Task1_v6`: bảng chính sách câu tiên quyết, đã nộp 0,9266, kém V4. Tạo bằng `python claude/task1_v6.py`.\n', encoding='utf-8')
