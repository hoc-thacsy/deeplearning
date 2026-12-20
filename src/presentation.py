"""Native PowerPoint elements, speaker notes and a separate, blank contribution form."""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from docx import Document
from docx.shared import Cm, Pt as WordPt, RGBColor as WordRGB
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

N = "112E43"
D = "18384B"
G = "007465"
M = "466375"
A = "AD4A18"
L = "E1F3EF"
F = "F1F5F7"
W = "FFFFFF"
T = "63DEC2"


def rgb(h):
    return RGBColor.from_string(h)


def box(s, x, y, w, h, c):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid()
    r.fill.fore_color.rgb = rgb(c)
    r.line.fill.background()
    r.shadow.inherit = False


def word(s, x, y, w, h, msg, z=19, c=D, b=False, align="left", face="Lato"):
    shape = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for j, line in enumerate(msg.split("\n")):
        p = tf.add_paragraph() if j else tf.paragraphs[0]
        p.space_before = p.space_after = Pt(0)
        p.line_spacing = 1.04
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        r = p.add_run()
        r.text = line
        r.font.name = face
        r.font.size = Pt(z)
        r.font.bold = b
        r.font.color.rgb = rgb(c)


def rows(s, header, data, ws, y=2.0, h=0.66, hi=(), size=18):
    for i, row in enumerate([header] + data):
        x = 0.72
        box(s, x, y + i * h, sum(ws), h - 0.02, N if i == 0 else L if i in hi else F if i % 2 else "FAFBFC")
        for j, (t, w) in enumerate(zip(row, ws)):
            word(
                s,
                x + 0.14,
                y + i * h,
                w - 0.28,
                h,
                t,
                size - 2 if not i else size,
                W if not i else G if i in hi else N,
                i == 0 or i in hi or j == 0,
                "left" if not j else "center",
            )
            x += w


def takeaway(s, msg):
    box(s, 0.72, 6.05, 0.065, 0.51, G)
    word(s, 0.96, 5.93, 11.65, 0.73, msg, 18, G, True)


def deck(doc):
    p = Presentation()
    p.slide_width = Inches(13 + 1 / 3)
    p.slide_height = Inches(7.5)
    p.core_properties.author = "Nhóm đồ án Large Language Model"
    p.core_properties.title = "Chấm bài C++ và phản hồi tiếng Việt"
    log = [
        "# Kịch bản thuyết trình 15 phút",
        "Mở PowerPoint ở chế độ diễn giả để xem ghi chú. Dành 10 phút tiếp theo cho phần [hỏi đáp](HOI_DAP.md).",
    ]
    seconds = 0

    def page(section, title, t, note, source, dark=False):
        nonlocal seconds
        s = p.slides.add_slide(p.slide_layouts[6])
        i = len(p.slides)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(N if dark else W)
        fg = W if dark else N
        ac = T if dark else G
        box(s, 0.72, 0.47, 0.125, 0.125, ac)
        word(s, 0.97, 0.32, 11.5, 0.4, "LLM     /     " + section.upper(), 13, ac, True)
        if i > 1:
            word(s, 0.70, 0.86, 12.05, 0.74, title, 32, fg, True)
        box(s, 0.72, 6.88, 11.90, 0.014, "406175" if dark else "BCD3D5")
        word(s, 0.72, 6.94, 11, 0.35, source, 12, "C9DCE5" if dark else M)
        word(s, 11.36, 6.93, 1.24, 0.35, f"{i:02}   /   14", 13, ac, True, "right")

        def stamp(v):
            return f"{v//60:02}:{v%60:02}"

        timer = stamp(seconds) + " – " + stamp(seconds + t)
        s.notes_slide.notes_text_frame.text = timer + "  ·  " + str(t) + " giây\n\n" + note
        log.extend([f"## {timer}  ·  {i}. {title}", note])
        seconds += t
        return s

    s = page(
        "Đồ án cao học",
        "Chấm bài C++ và phản hồi tiếng Việt",
        40,
        "Một chương trình in thiếu một số. Lỗi nằm ở cách trình bày, hay chương trình làm mất một phần tử? Nhóm dùng các cặp đầu vào để phân biệt hai giả thuyết, rồi kiểm tra tác động lên điểm, nhãn và lời gợi ý. Mốc public lúc 07:00 ngày 20/12 có 328 bài. Nhóm dùng Task 1 V15, Task 2 V13 và Task 3 V16a. Ba thứ hạng là 2, 1, 1, trung bình 1,33. Nhóm đã xem điểm để chọn cấu hình nên cần kiểm tra trên tập private độc lập.",
        "Large Language Model     /     Đồ án nhóm     /     20.12.2026    /    Public 07:00",
        True,
    )
    word(s, 0.68, 1.10, 12, 1.87, "Chấm bài C++ và\nphản hồi tiếng Việt", 51, W, True)
    word(s, 0.72, 3.32, 11.3, 0.67, "Kết hợp mô hình ngôn ngữ với kiểm thử chương trình", 24, T, True)
    box(s, 0.72, 4.34, 11.9, 0.015, "456171")
    for j, (v, title) in enumerate(
        [
            ("0,9180", "V15   ·   QWK"),
            ("0,3718", "V13   ·   Macro-F1"),
            ("0,5252", "V16a   ·   Phản hồi"),
        ]
    ):
        x = 0.72 + 4.05 * j
        word(s, x, 4.68, 3.8, 0.85, v, 39, W, True)
        word(s, x, 5.63, 3.9, 0.6, title, 17, "D2E6EA")
    s = page(
        "Dữ liệu",
        "Bốn dạng đề chưa có mẫu gắn nhãn",
        60,
        "Tập 32 bài thật chỉ có số Armstrong và danh sách tướng. Dữ liệu public mở rộng sang bốn dạng khác. Tỷ lệ 72,9% cho thấy một phép đo tốt trên mẫu có thể kém trên public. Điểm mẫu cũng lệch về hai đầu, chỉ có hai bài từ 3 đến 6 điểm. Chúng tôi kiểm tra khóa ghép giữa cả ba nhiệm vụ trước khi phân tích.",
        "Báo cáo tr. 2    /    Số lượng bài nộp theo dạng đề",
    )
    for j, (q, v, lab) in enumerate(
        [
            ("Ghép tên", 73, 0),
            ("Loại trùng", 73, 0),
            ("Trận đánh", 50, 0),
            ("Cây tìm kiếm", 43, 0),
            ("Armstrong", 58, 17),
            ("Danh sách tướng", 31, 15),
        ]
    ):
        y = 2.08 + j * 0.59
        word(s, 0.72, y, 2.42, 0.42, q, 17, N, True)
        box(s, 3.17, y + 0.08, 4.25 * v / 73, 0.26, G if lab == 0 else "68869A")
        word(s, 3.3 + 4.25 * v / 73, y, 0.72, 0.42, str(v), 17, N, True)
    word(s, 8.54, 2.11, 4, 1.1, "239 / 328", 44, G, True)
    word(s, 8.58, 3.27, 3.95, 1.0, "bài public thuộc bốn dạng đề chưa có mẫu.", 21, N)
    word(s, 8.58, 4.60, 3.99, 0.85, "32 mẫu có nhãn gồm 17 bài Armstrong và 15 bài danh sách.", 16, M)
    takeaway(s, "Chỉ có hai bài mẫu đạt từ 3 đến 6 điểm. Khả năng chấm một phần còn khó đánh giá.")
    s = page(
        "Kiểm toán dữ liệu",
        "Ba vấn đề có thể làm lệch đánh giá",
        65,
        "Thứ nhất, nếu chép nhãn ở đầu vào Task 3 mẫu thì Micro-F1 của Task 2 đạt 1 mà chưa cần đọc mã. Trường này vắng ở cả 328 bài public. Nhóm loại nó khỏi suy luận. Thứ hai, hai đề mất dấu so sánh ở ba khoảng giá trị. Có 131 bài dùng hai đề đó, chưa biết bao nhiêu bài bị chấm sai. Thứ ba, nhìn vào biểu đồ bên phải. Cả 124 bài nhiều câu đều yêu cầu mức 2, chiếm 76,1% mức này. Để so sánh công bằng, cần chấm nhiều mức trên cùng một chương trình.",
        "Báo cáo tr. 3    /    32 bài mẫu và 328 bài public, ghép theo mã bài",
    )
    for j, (val, title, detail) in enumerate([
        ("32/32", "mẫu có sẵn nhãn", "Đầu vào Task 3 chứa đáp án Task 2.\nTrên public, trường này vắng mặt."),
        ("131/328", "bài dùng đề thiếu dấu", "Ba khoảng số thiếu toán tử so sánh.\nCần đối chiếu với đề gốc."),
    ]):
        y=1.93+1.97*j
        word(s,0.72,y,2.09,0.6,val,31,G,True)
        word(s,2.90,y+0.045,3.36,0.55,title,18,N,True)
        word(s,0.73,y+0.69,5.55,0.89,detail,17,M)
    box(s,6.35,1.97,0.015,3.76,"C2D3D9")
    word(s,6.8,1.92,5.81,0.58,"Mức phản hồi theo dạng bài",20,N,True)
    for j,(one,many) in enumerate(((115,0),(39,124),(50,0))):
        y=2.74+0.72*j
        word(s,6.8,y,1.15,0.49,f"Mức {j+1}",16,M,True)
        x=7.93
        for value,fill in [(one,N),(many,G)]:
            if value:
                w=4.65*value/163
                box(s,x,y,w,0.5,fill)
                word(s,x,y,w,0.5,str(value),16,W,True,"center")
                x+=w
    for j,(msg,fill) in enumerate((("Một câu",N),("Nhiều câu",G))):
        x=7.93+2.11*j
        box(s,x,5.16,0.2,0.2,fill)
        word(s,x+0.30,5.02,1.85,0.48,msg,15,M)
    takeaway(s, "Cả 124 bài nhiều câu đều ở mức 2. Nên thử nhiều mức trên cùng một bài.")
    s = page(
        "Thước đo",
        "Bỏ sót nhãn hiếm làm Macro-F1 giảm gấp 23 lần",
        70,
        "Có 41 lượt nhãn trong 32 bài. Với cách tính F1 bằng 0 khi mẫu số bằng 0, nhãn ca biên vắng mặt khiến dự đoán đúng hết chỉ đạt Macro-F1 0,9. Giả lập xóa một lượt logic rồi lặp lại với lượt mảng duy nhất. Micro-F1 bằng nhau, nhưng mức giảm Macro-F1 là 0,00435 so với 0,10. Đây là phép đo theo mã cục bộ. Cần hỏi rõ quy ước máy chủ.",
        "Báo cáo tr. 4    /    Giả lập trên 32 mẫu thật, chia đều cho 10 lớp",
    )
    rows(
        s,
        ["Nhãn bỏ khi dự đoán", "Số lượt dương", "Macro-F1", "Micro-F1"],
        [
            ["Không bỏ nhãn nào", "41 tổng cộng", "0,90000", "1,00000"],
            ["Một nhãn logic", "12 logic", "0,89565", "0,98765"],
            ["Một nhãn mảng hoặc chuỗi", "1 mảng hoặc chuỗi", "0,80000", "0,98765"],
        ],
        [4.33, 3.1, 2.24, 2.23],
        2.05,
        0.77,
        (3,),
        17,
    )
    word(
        s,
        0.74,
        5.24,
        11.84,
        0.58,
        "Lớp ca biên vắng mặt. Bộ đo cục bộ quy ước F1 bằng 0 khi mẫu số bằng 0.",
        18,
        M,
    )
    takeaway(s, "Công bố số mẫu dương và Micro-F1 cùng Macro-F1 để thấy ảnh hưởng của lớp hiếm.")
    s = page(
        "Phương pháp",
        "Một ca chạy có thể phân biệt hai giả thuyết",
        60,
        "Đây là ca tự tạo. Thay 31 bằng 0 nhưng giữ số giá trị phân biệt. Số đầu tiên vẫn đếm đúng số phần tử được in ra, nhưng số 0 đã mất. Có thể loại giả thuyết chỉ quên in số lượng. Lỗi thuộc dữ liệu hoặc logic, chưa biết chính xác nguyên nhân trong mã. Kiểm thử C++11 được chạy trong Bubblewrap, có giới hạn và không có mạng.",
        "Báo cáo tr. 5 và 9    /    Ví dụ tự tạo về bài loại trùng",
        True,
    )
    for j, (k, a, b) in enumerate(
        [
            ("Đầu vào", "31  32  31", "0  32  0"),
            ("Kỳ vọng", "2  31  32", "2  0  32"),
            ("Quan sát", "2  31  32", "1  32"),
        ]
    ):
        x = 0.74 + j * 4.1
        word(s, x, 2.04, 3.9, 0.5, k, 19, T, True)
        box(s, x, 2.75, 3.59, 0.017, "628195")
        word(s, x, 2.93, 3.9, 0.77, a, 27, W, True)
        word(s, x, 3.93, 3.9, 0.77, b, 27, "FFBA87" if j == 2 else W, True)
    word(
        s, 0.74, 5.25, 11.85, 1.05, "Cấu trúc đếm vẫn hợp lệ. Chương trình đã bỏ mất giá trị 0.", 24, T, True
    )
    s = page(
        "Mô hình",
        "Ba cách dùng mô hình ngôn ngữ",
        80,
        "Hướng đầu dùng Mistral với cùng mẫu JSON, có hoặc không có hai ví dụ truy xuất. Chúng tôi chọn ví dụ ngoài phần dữ liệu đang đo. Hướng thứ hai đóng băng Qwen2.5-Coder 0.5B, gắn LoRA và đầu phân loại mười nhãn trên 439 bài tổng hợp. Hướng kết hợp dùng tín hiệu mô hình, các lần chạy độc lập và quy tắc từng đề. Khi câu đọc tệp sai, các câu phụ thuộc không được cộng điểm.",
        "Báo cáo tr. 5–7    /    Seed 42, suy luận tại máy",
    )
    for j, (head, body, tail) in enumerate(
        [
            ("Lời nhắc", "Mistral 7B", "Không ví dụ hoặc hai ví dụ gần nhất theo đặc trưng kiểm thử."),
            (
                "Tinh chỉnh",
                "Qwen2.5-Coder 0.5B",
                "LoRA hạng 8, ba vòng học trên 439 biến thể của 15 chương trình gốc.",
            ),
            ("Kết hợp", "Qwen 1.5B và 7B", "Đối chiếu chẩn đoán với GCC, ca biên và quy định tiên quyết."),
        ]
    ):
        x = 0.72 + j * 4.11
        box(s, x, 2.03, 3.64, 0.065, G if j == 2 else "93AEBC")
        word(s, x, 2.31, 3.78, 0.62, head, 24, N, True)
        word(s, x, 3.09, 3.85, 0.52, body, 19, G, True)
        word(s, x, 3.87, 3.65, 1.53, tail, 18, D)
    takeaway(s, "Các cấu hình có dữ liệu học khác nhau. So sánh từng cặp để tách tác động.")
    s = page(
        "Ablation",
        "Tín hiệu Qwen giúp giảm hai lượt bỏ sót",
        75,
        "So theo cặp. Thêm ví dụ giúp Mistral tăng Macro-F1, đồng thời gây thêm nhãn thừa. Với luật V7, giữ bằng chứng chạy cố định, bật lại Qwen làm số bỏ sót giảm từ 6 xuống 4, số nhãn thừa vẫn là 10. Các kết quả này lấy từ nhật ký cũ. Ở V11, tách quy tắc nhập xuất và điều kiện. Quy tắc thứ nhất làm đổi một bài thật, quy tắc thứ hai chỉ cải thiện trên ba bài tổng hợp.",
        "Báo cáo tr. 7    /    Số liệu thí nghiệm lịch sử trên 32 mẫu phát triển",
    )
    rows(
        s,
        ["Cấu hình phân loại", "Macro-F1", "Micro-F1", "Khớp bộ nhãn"],
        [
            ["Mistral không ví dụ", "0,07872", "0,10345", "4/32"],
            ["Mistral thêm hai ví dụ", "0,16410", "0,34667", "4/32"],
            ["Qwen 0.5B với LoRA", "0,32516", "0,44660", "3/32"],
            ["Luật V7 tắt Qwen", "0,73795", "0,81395", "21/32"],
            ["Luật V7 bật Qwen", "0,76340", "0,84091", "21/32"],
        ],
        [4.8, 2.23, 2.22, 2.65],
        1.86,
        0.64,
        (5,),
    )
    takeaway(s, "Số bài đúng toàn bộ nhãn vẫn là 21. Mức tăng nằm ở các bài đúng một phần.")
    s = page(
        "Task 1",
        "V15 giảm sai số tổng trên 328 bài public",
        70,
        "QWK phạt bình phương chênh lệch điểm và điều chỉnh theo phân phối kỳ vọng. Chúng tôi kiểm tra phần lời giải đã đúng bằng các cặp đầu vào có quan hệ biết trước. Ví dụ thêm bản sao sau lần xuất hiện đầu không được làm đổi kết quả loại trùng. V15 thay đổi đúng một điểm trên 20 bài, gồm 10 bài ghép tên và 10 bài loại trùng. Có 15 bài tăng và 5 bài giảm. Đổi cặp seed, 17 quyết định lặp lại. Độ khớp logic và ca biên đều giảm nhẹ. Độ phức tạp tăng từ 89,02% lên 89,94%. Không có đáp án từng bài public nên nhóm đọc đồng thời QWK, MAE và từng chiều.",
        "Báo cáo tr. 8    /    Bốn mốc public ngày 19/12/2026",
    )
    rows(
        s,
        ["Phiên bản", "QWK ↑", "MAE ↓", "Khớp logic", "Khớp ca biên"],
        [
            ["V6", "0,9029", "0,9512", "0,7317", "0,7988"],
            ["V8", "0,9090", "0,9055", "0,7530", "0,8079"],
            ["V11", "0,9146", "0,8567", "0,7744", "0,8110"],
            ["V15", "0,9180", "0,8323", "0,7652", "0,8049"],
        ],
        [2.3, 2.2, 2.2, 2.6, 2.6],
        1.87,
        0.61,
        (4,),
    )
    word(
        s,
        0.74,
        5.08,
        11.86,
        0.78,
        "V15 đổi 10 bài ghép tên và 10 bài loại trùng. Đổi cặp seed, 17/20 quyết định lặp lại.",
        18,
        M,
    )
    takeaway(s, "So với V11, QWK tăng 0,0034. Tỷ lệ khớp logic và ca biên đều giảm.")
    s = page(
        "Phân tích lỗi",
        "Tám bài bị chặn chiếm 88,2% sai số bình phương",
        80,
        "Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài qua P1 và 8 bài bị chặn. Hệ thống cho cả tám bài 1 điểm, năm bài có điểm tham chiếu cao hơn. Ba sai lệch lớn nhất là 5, 6 và 8. Thử khởi tạo biến đếm bằng 0 hoặc số dòng sẵn có trên ba tệp. Không bài nào chuyển từ sai sang đúng chỉ nhờ truyền sẵn số dòng. Ba bài vẫn gặp lỗi chuyển đổi số. Cần kiểm tra đầy đủ các trường của P1. Giảng viên cần xem lại những bất đồng này.",
        "Báo cáo tr. 11    /    Task 1 V15, toàn bộ 32 bài có nhãn",
    )
    word(s, 0.71, 1.95, 7.0, 1.08, "127 / 144", 50, G, True)
    word(
        s,
        7.33,
        2.06,
        5.2,
        0.86,
        "Tám bài bị chặn ở P1 đều nhận 1 điểm. Năm bài có điểm tham chiếu cao hơn.",
        17,
        N,
    )
    box(s, 0.72, 3.31, 11.9 * 127 / 144, 0.46, G)
    box(s, 0.72 + 11.9 * 127 / 144, 3.31, 11.9 * 17 / 144, 0.46, N)
    word(s, 0.72, 3.98, 8.3, 0.5, "127 đơn vị   /   Tám bài bị chặn ở câu đọc tệp", 17, G, True)
    word(s, 8.69, 3.98, 3.94, 0.5, "17   /   24 bài còn lại", 17, N, True, "right")
    word(
        s,
        0.72,
        4.95,
        11.9,
        0.61,
        "MAE ở bài danh sách là 1,4667, so với 0,2353 ở bài Armstrong.",
        21,
        N,
        True,
    )
    takeaway(s, "Đổi cách khởi tạo biến đếm chưa giúp bài nào vượt qua cả ba tệp thử.")
    s = page(
        "Task 2",
        "Cả hai luật đều tăng Macro-F1 trên dữ liệu tổng hợp",
        65,
        "V12 và V13 là hai nhánh độc lập từ V11. Mỗi nhánh chỉ thêm một nhãn trên một bài public. Với chuỗi, bỏ ký tự NUL giúp đúng 48 trên 64 lượt thử. Với bài loại trùng, đổi cận đầu vòng lặp in giúp cả 70 lượt chuyển sang đúng. Trên public, V12 giảm 0,0006 còn V13 tăng 0,0053 so với V11. Bốn nhãn được sửa đúng trên dữ liệu tổng hợp của mỗi luật đều đến từ một chương trình gốc. Mẫu lớp thiếu cả hai dạng đề. Bốn lượt bỏ sót nhãn trên mẫu đều ở Armstrong.",
        "Báo cáo tr. 9 và 11    /    Macro-F1, 439 bài tổng hợp và 328 bài public",
    )
    rows(s,["Nhánh","Thêm một nhãn","Tổng hợp","Public","So với V11*"],
         [["V11","Mốc ban đầu","0,65159","0,3665","—"],
          ["V12","Mảng / chuỗi","0,65731","0,3659","−0,0006"],
          ["V13","Vòng lặp","0,65769","0,3718","+0,0053"]],
         [1.65,3.46,2.21,2.16,2.42],1.91,0.68,(3,),18)
    word(s,0.73,4.76,11.8,0.40,"* Chênh lệch trên public. Hai nhánh đều xuất phát từ V11.",15,M)
    word(s,0.73,5.19,11.83,0.52,"Cả ba đạt 0,77674 trên mẫu vì mẫu thiếu cả hai dạng đề vừa sửa.",18,N,True)
    takeaway(s, "Trên public, chỉ V13 tăng điểm. Micro-F1 của V13 đạt 0,4938.")
    s = page(
        "Task 3",
        "Cùng một lỗi, ba mức trợ giúp",
        70,
        "Quay lại dãy 0, 32, 0. Đây là ví dụ tự tạo. Mức 1 chỉ báo có vấn đề. Mức 2 chỉ ra vị trí và nguyên nhân nhưng không đưa mã sửa. Mức 3 giúp người học truy vết. V16a bỏ 38 trích dẫn GCC ở mức 2, giữ nguyên nhãn, dòng, cột và lý do bằng tiếng Việt. Điểm public tăng 0,0054. Chưa biết máy chủ tính điểm mỗi thành phần thế nào. Trên public, Task 2 và Task 3 bất đồng ở 66 bộ nhãn. Trong 24 bài mẫu hai nhánh đồng ý, cả hai vẫn có thể sai. Bảy bài trong nhóm đó sai cả hai nhánh. Không có công thức quy đổi từ F1 nhãn sang điểm phản hồi.",
        "Báo cáo tr. 10    /    Ví dụ minh họa, ba mức được yêu cầu trên public",
    )
    for j, (v, example) in enumerate(
        [
            ("115 bài", "Có ca thử chưa đạt. Em kiểm tra lại bài nhé."),
            ("163 bài", "Ở bước lọc trùng, giá trị 0 đầu tiên đã bị xem như một phần tử lặp."),
            (
                "50 bài",
                "Thử theo dõi trạng thái đánh dấu với dãy 0, 32, 0. Giá trị chưa gặp và số 0 có bị biểu diễn giống nhau không?",
            ),
        ]
    ):
        y = 1.94 + j * 1.29
        word(s, 0.72, y, 2.1, 0.51, f"Mức {j+1}", 22, G, True)
        word(s, 0.72, y + 0.52, 2.1, 0.44, v, 16, M)
        box(s, 2.51, y + 0.03, 0.032, 0.9, G)
        word(s, 2.87, y - 0.06, 9.64, 1.11, example, 19, N)
    takeaway(s, "V16a bỏ 38 trích dẫn GCC ở mức 2. Điểm tăng từ 0,5198 lên 0,5252, nhãn giữ nguyên.")
    s = page(
        "Đánh giá phản hồi",
        "Đảo thứ tự làm thay đổi phần lớn lựa chọn",
        65,
        "Trong 70 cặp có sửa nhận xét, Qwen2.5 7B đánh giá mù ở hai thứ tự. Chỉ có 12 cặp nhất quán về chẩn đoán và 18 cặp nhất quán về sư phạm, tính cả hòa. Khi chấm riêng từng văn bản, V15b cao hơn ở 7 bài, bằng ở 60 và thấp hơn ở 3. So sánh này chỉ xét V13 với V15b. Điểm public tăng 0,0084 ở bước đó. Muốn kiểm tra tính hữu ích, cần hai giảng viên duyệt độc lập theo mức và mã nguyên nhân.",
        "Báo cáo tr. 10 và 12    /    Qwen2.5 7B, hai thứ tự, nhiệt độ 0",
    )
    for j, (v, a, b) in enumerate([("Chẩn đoán", 12, 58), ("Sư phạm", 18, 52)]):
        y = 2.05 + j * 0.98
        word(s, 0.72, y, 2.28, 0.62, v, 19, N, True)
        x = 3.07
        for k, fill in [(a, G), (b, "CFDEEA")]:
            width = 9.5 * k / 70
            box(s, x, y, width, 0.62, fill)
            word(s, x, y, width, 0.62, str(k), 16, W if fill != "CFDEEA" else N, True, "center")
            x += width
    for j, (label, fill) in enumerate([("Nhất quán", G), ("Đổi kết luận", "CFDEEA")]):
        x = 3.08 + j * 2.88
        box(s, x, 4.12, 0.22, 0.22, fill)
        word(s, x + 0.31, 3.98, 3.3, 0.48, label, 16, M)
    word(
        s,
        0.72,
        4.99,
        11.9,
        0.6,
        "Từ V13 đến V15b, F1 nhãn mẫu tăng từ 0,7542 lên 0,8146. V16a giữ nguyên mức này.",
        18,
        N,
        True,
    )
    takeaway(s, "Cần người chấm độc lập để đánh giá đúng nguyên nhân và mức trợ giúp.")
    s = page(
        "Chi phí",
        "Tách chi phí huấn luyện và tái lập từ cache",
        55,
        "Ba hàng đầu là nhật ký của máy RTX 2060 6 GiB. Hàng cuối là lần tính lại trên máy i5-14400, có sẵn kết quả trước và các phiên bản nền. Chi phí API cho huấn luyện và suy luận cục bộ bằng 0, còn điện, công xây ca thử và kiểm duyệt chưa đo. Không có adapter LoRA gốc trong kho để xác nhận lại phép đo lịch sử. Với bài mới, cần tính thêm chi phí tạo bằng chứng.",
        "Báo cáo tr. 13    /    Thời gian từng công đoạn, hai cấu hình máy",
    )
    rows(
        s,
        ["Công đoạn", "Khối lượng", "Giây", "Điều kiện"],
        [
            ["Mistral", "64 lượt", "916,9", "RTX 2060"],
            ["Huấn luyện LoRA", "3 vòng", "393,7", "Đỉnh 2.372 MiB"],
            ["Suy luận LoRA", "360 bài", "19,33", "Đã nạp mô hình"],
            ["Tái lập ba tệp", "328 bài", "65,13", "CPU, đã có cache"],
        ],
        [3.89, 2.66, 1.87, 3.48],
        2,
        0.70,
        (4,),
    )
    takeaway(s, "Chưa đo thời gian xử lý trọn quy trình khi nhận một bài hoàn toàn mới.")
    s = page(
        "Kết luận",
        "Giảng viên giữ quyền quyết định điểm",
        45,
        "Nhóm đề xuất sử dụng hệ thống như một công cụ hỗ trợ. Ba tệp V15, V13 và V16a đã khớp mã băm khi tính lại từ cache. Hai nhánh chẩn đoán khác bộ nhãn ở 66 trong 328 bài. Có thể ưu tiên duyệt các bất đồng, đồng thời kiểm tra ngẫu nhiên cả những bài đồng thuận. Ba bản thử V16, V14 và V17 chưa có điểm. Điểm private chưa được công bố. Trước khi triển khai, cần tách tập kiểm định, kiểm tra giao diện đọc tệp và tổ chức chấm mù phản hồi. Xin cảm ơn thầy cô và các bạn. Nhóm xin chuyển sang phần trao đổi 10 phút.",
        "Báo cáo tr. 14 và thẻ mô hình    /    Thảo luận 10 phút",
        True,
    )
    for j, (tag, v) in enumerate(
        [
            ("Dữ liệu", "Giữ riêng đủ sáu dạng đề. Loại trường làm lộ nhãn."),
            ("Chấm điểm", "Rà soát bất đồng ở P1 và các bài lỗi môi trường."),
            ("Phản hồi", "Chấm mù theo mức trợ giúp và kiểm tra lộ lời giải."),
        ]
    ):
        y = 2.06 + j * 1.03
        word(s, 0.74, y, 2.84, 0.62, tag, 22, T, True)
        word(s, 3.56, y, 9.03, 0.62, v, 19, W)
    box(s, 0.72, 5.34, 11.9, 0.016, "456171")
    word(
        s,
        0.73,
        5.61,
        11.89,
        0.81,
        "Hạng public 1/9   ·   Trung bình 1,33   ·   Chưa có kết quả private",
        21,
        T,
        True,
    )
    assert seconds == 900 and len(p.slides) == 14
    p.save(doc / "SLIDES_VI.pptx")
    (doc / "CACH_TRINH_BAY_VI.md").write_text("\n\n".join(log) + "\n", encoding="utf8")


def contribution(root):
    path = root / "DONG_GOP.docx"
    if path.exists():
        return  # Never overwrite the group's changes.
    d = Document()
    d.core_properties.author = "Nhóm đồ án Large Language Model"
    d.core_properties.title = "Bảng đóng góp và xác nhận"
    sec = d.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    sec.left_margin = sec.right_margin = Cm(1.8)
    st = d.styles["Normal"]
    st.font.name = "Lato"
    st.font.size = WordPt(11)
    st.font.color.rgb = WordRGB.from_string(N)

    def line(msg, size=11, bold=False, shade=N):
        pr = d.add_paragraph()
        pr.paragraph_format.space_after = WordPt(9)
        r = pr.add_run(msg)
        r.font.size = WordPt(size)
        r.bold = bold
        r.font.color.rgb = WordRGB.from_string(shade)

    line("LARGE LANGUAGE MODEL     /     ĐỒ ÁN NHÓM", 11, True, G)
    line("Bảng đóng góp và xác nhận", 23, True)
    line("Đề tài     Chấm bài C++ và phản hồi tiếng Việt", 13, True)
    line(
        "Nhóm  ...............................................       Lớp  ..............................................."
    )
    line(
        "Mỗi thành viên ghi tên, mã học viên, phần việc đã thực hiện và minh chứng cụ thể. Cả nhóm cùng kiểm tra nội dung trước khi từng thành viên ký xác nhận."
    )
    t = d.add_table(rows=8, cols=5)
    t.style = "Table Grid"
    t.autofit = False
    for j, (head, w) in enumerate(
        zip(
            ("STT", "Họ và tên", "Mã học viên", "Công việc và minh chứng", "Chữ ký"),
            (1.2, 3.9, 2.9, 6.6, 2.8),
        )
    ):
        t.columns[j].width = Cm(w)
        for i in range(8):
            cell = t.cell(i, j)
            cell.width = Cm(w)
            t.rows[i].height = Cm(2.0 if i else 1.05)
            if not i or j == 0:
                r = cell.paragraphs[0].add_run(head if not i else str(i))
                r.bold = True
                r.font.size = WordPt(10)
            if not i:
                r.font.color.rgb = WordRGB.from_string(W)
                e = OxmlElement("w:shd")
                e.set(qn("w:fill"), N)
                cell._tc.get_or_add_tcPr().append(e)
    line("")
    line("Chúng tôi đã đối chiếu phần việc của từng thành viên và thống nhất nội dung trên.", 11, True)
    line("Ngày ............. tháng ............. năm .....................")
    d.save(path)
