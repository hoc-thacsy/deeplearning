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
        "Một chương trình in thiếu một số. Lỗi nằm ở cách trình bày hay chương trình đã làm mất một phần tử? Nhóm dùng các cặp đầu vào để phân biệt hai giả thuyết. Ngày 23/12, hai bản Contrast cùng hạng 4/15 từng task. Task 2 đạt 0,3798, Micro-F1 0,5000. Task 3 đạt 0,5305. Task 1 dùng mốc V15. Nhánh Claude V4 đạt 0,9283. Chưa có ảnh tổng mới. Đây là điểm public. Chưa có điểm private.",
        "Large Language Model     /     Đồ án nhóm     /     23.12.2026    /    Public",
        True,
    )
    word(s, 0.68, 1.10, 12, 1.87, "Chấm bài C++ và\nphản hồi tiếng Việt", 51, W, True)
    word(s, 0.72, 3.32, 11.3, 0.67, "Kết hợp mô hình ngôn ngữ với kiểm thử chương trình", 24, T, True)
    box(s, 0.72, 4.34, 11.9, 0.015, "456171")
    for j, (v, title) in enumerate(
        [
            ("0,9180", "V15   ·   QWK"),
            ("0,3798", "Contrast   ·   Macro-F1"),
            ("0,5305", "Contrast   ·   Phản hồi"),
        ]
    ):
        x = 0.72 + 4.05 * j
        word(s, x, 4.68, 3.8, 0.85, v, 39, W, True)
        word(s, x, 5.63, 3.9, 0.6, title, 17, "D2E6EA")
    word(s, 0.72, 6.27, 11.90, 0.45,
         "23/12/2026   ·   Task 2 tăng 0,0071 so với Hybrid. Task 3 bằng Hybrid 2. Cả hai hạng 4/15.", 15, T, True)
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
        "Thứ nhất, nếu chép nhãn ở đầu vào Task 3 mẫu thì Micro-F1 của Task 2 đạt 1 mà chưa cần đọc mã. Trường này vắng ở cả 328 bài public. Nhóm loại nó khỏi suy luận. Thứ hai, phần mô tả hai đề mất dấu so sánh ở ba khoảng giá trị. Trường ràng buộc vẫn ghi đủ cận. Có 131 bài dùng hai đề đó, chưa biết bao nhiêu bài bị chấm sai. Thứ ba, nhìn vào biểu đồ bên phải. Cả 124 bài nhiều câu đều yêu cầu mức 2, chiếm 76,1% mức này. Để so sánh công bằng, cần chấm nhiều mức trên cùng một chương trình.",
        "Báo cáo tr. 3    /    32 bài mẫu và 328 bài public, ghép theo mã bài",
    )
    for j, (val, title, detail) in enumerate([
        ("32/32", "mẫu có sẵn nhãn", "Đầu vào Task 3 chứa đáp án Task 2.\nTrên public, trường này vắng mặt."),
        ("131/328", "bài dùng đề thiếu dấu", "Mô tả mất dấu so sánh ở ba khoảng.\nTrường ràng buộc vẫn ghi đủ cận."),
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
        "Macro-F1 nhạy với lỗi hiếm trong 32 bài mẫu",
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
        "QWK phạt bình phương chênh lệch điểm và điều chỉnh theo phân phối kỳ vọng. Chúng tôi kiểm tra phần lời giải đã đúng bằng các cặp đầu vào có quan hệ biết trước. Ví dụ thêm bản sao sau lần xuất hiện đầu không được làm đổi kết quả loại trùng. V15 thay đổi đúng một điểm trên 20 bài, gồm 10 bài ghép tên và 10 bài loại trùng. Có 15 bài tăng và 5 bài giảm. Đổi cặp seed, 17 quyết định lặp lại. Độ khớp logic và ca biên đều giảm nhẹ. Độ phức tạp tăng từ 89,02% lên 89,94%. V16 và V17 đều giảm. Khi thử lại 110 bài đơn được V15 chấm từ 9 điểm, 92 bài khớp toàn bộ. V18 chỉ hạ điểm ca biên ở một bài bỏ số 0. Chưa có điểm public cho V18.",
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
        "Trong 15 bài danh sách, 3 bài không biên dịch, 4 bài qua P1 và 8 bài bị chặn. Hệ thống cho cả tám bài 1 điểm, năm bài có điểm tham chiếu cao hơn. Ba sai lệch lớn nhất là 5, 6 và 8. Thử khởi tạo biến đếm bằng 0 hoặc số dòng sẵn có trên ba tệp. Không bài nào chuyển từ sai sang đúng chỉ nhờ truyền sẵn số dòng. Ba bài vẫn gặp lỗi chuyển đổi số. Trên public, trong 21 bài qua P1, chỉ chín bài khớp đủ trường ở mọi cấu hình. Ba bài khác chỉ khớp khi truyền sẵn số dòng. Giảng viên cần xác nhận cách gọi hàm trước khi nhóm đổi luật.",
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
        "Thêm hai nhãn vòng lặp làm giảm điểm public",
        65,
        "V12 và V13 xuất phát từ V11. Chỉ V13 tăng điểm, nhờ thêm một nhãn vòng lặp ở bài lọc trùng. Từ V13, nhóm thử riêng V14 với số Armstrong và V15 với hai lỗi vòng lặp. Hai lỗi ở V15 có bằng chứng chạy chương trình. Trên dữ liệu tổng hợp, Macro-F1 tăng 0,00566 nhờ bốn biến thể cùng gốc. Trên public, Macro-F1 giảm 0,0023 và Micro-F1 giảm 0,0016. Điểm 0,3797 từ lượt nộp nhầm tệp Task 3 đã được loại khỏi thí nghiệm. Hybrid bỏ hai nhãn thuật toán sau khi kiểm tra dãy lớn, đạt 0,3727. Hybrid 2 đạt 0,3676 và hạng 5/15. Sáu nhãn thuật toán dương tính mô phỏng đều ở bài Armstrong. Trong 36 đối chứng, cây nhận đúng 28 loại hành vi. Contrast thêm hai nhãn thuật toán ở bài chỉ loại trùng liền kề, đạt 0,3798. V16 xóa nhầm ba nhãn logic trong 13 lần lọc trên bài mô phỏng. V17b chỉ tin lỗi đầu tiên được hai bản GCC xác nhận hoặc một thay đổi cận sửa được cả 32 ca thử. Cách này sửa một nhãn mẫu và giữ nguyên toàn bộ dự đoán public của V13.",
        "Báo cáo tr. 9    /    Macro-F1, 439 bài tổng hợp và 328 bài public",
    )
    rows(s,["Bản","Thay đổi","Tổng hợp","Public","So với mốc*"],
         [["V11","Mốc ban đầu","0,65159","0,3665","—"],
          ["V12","Mảng / chuỗi","0,65731","0,3659","−0,0006"],
          ["V13","Một nhãn lặp","0,65769","0,3718","+0,0053"],
          ["V14","Số Armstrong","0,65769","0,3706","−0,0012"],
          ["V15","Hai nhãn lặp","0,66335","0,3695","−0,0023"],
          ["Hybrid","Lọc thuật toán","—","0,3727","+0,0009"]],
         [1.65,3.46,2.21,2.16,2.42],1.81,0.49,(3,),17)
    word(s,0.73,5.36,11.8,0.45,"* Chênh lệch public so với V11 cho V12 và V13, so với V13 cho V14, V15 và Hybrid.",15,M)

    takeaway(s, "Contrast thêm 2 nhãn thuật toán vào Hybrid. Macro-F1 tăng từ 0,3727 lên 0,3798.")
    s = page(
        "Task 3",
        "Cùng một lỗi, ba mức trợ giúp",
        70,
        "Hai dãy có cùng hai giá trị phân biệt nhưng vị trí lặp khác nhau. Đây là ví dụ minh họa tự tạo. Ở mức 1, chỉ cần nhắc người học kiểm tra lại. Mức 2 mô tả điều kiện làm lộ lỗi. Mức 3 đưa cách đối chiếu hai dãy để người học tự tìm ra nguyên nhân. V20 dùng kiểu đối chiếu này cho hai bài chỉ loại được số trùng liền kề. Bốn bài khác có dấu hiệu khác, ví dụ đếm đúng nhưng bỏ phần tử đầu. Cả sáu nhận xét thay đổi đều ở mức 3. Nhóm giữ nguyên mọi nhãn và không đưa mã sửa.",
        "Báo cáo tr. 10    /    Ví dụ minh họa, ba mức được yêu cầu trên public",
    )
    for j, (v, example) in enumerate(
        [
            ("115 bài", "Có ca thử chưa đạt. Em kiểm tra lại bài nhé."),
            ("163 bài", "Bước lọc trùng còn giữ hai giá trị giống nhau khi có phần tử khác xen giữa."),
            (
                "50 bài",
                "Em thử hai dãy 7, 7, 6 và 7, 6, 7. Khi xét số 7 thứ hai, chương trình đã so sánh với những phần tử nào?",
            ),
        ]
    ):
        y = 1.94 + j * 1.29
        word(s, 0.72, y, 2.1, 0.51, f"Mức {j+1}", 22, G, True)
        word(s, 0.72, y + 0.52, 2.1, 0.44, v, 16, M)
        box(s, 2.51, y + 0.03, 0.032, 0.9, G)
        word(s, 2.87, y - 0.06, 9.64, 1.11, example, 19, N)
    takeaway(s, "V20 sửa sáu nhận xét mức 3 từ V18b. Cả 328 bộ nhãn được giữ nguyên.")
    s = page(
        "Đánh giá phản hồi",
        "Đổi lời nhận xét có thể làm điểm giảm",
        65,
        "Hybrid 2 giữ nguyên lời và bỏ 12 nhãn logic. Điểm tăng 0,0008. Hybrid 3 đổi cả nhãn và lời về tên tệp cố định ở bốn bài. Điểm giảm 0,0107 còn 0,5198. Chưa xác định được phần nào làm giảm điểm. Khi có ví dụ truy xuất, Qwen và Mistral đều đổi lựa chọn khi đảo thứ tự trên hai mẫu chuyển chuỗi sang số. Contrast sửa ba lời mức 3 và đạt 0,5305, bằng Hybrid 2. V18a và V18b được thử riêng từ V16a. Ở V18b, nhóm sửa 17 lời về câu đọc tệp và đạt 0,5282. Khi cụ thể hóa thêm sáu lời ở V19, điểm giảm 0,0061. Người nộp xác nhận điểm tổng. Chưa biết câu nào bị trừ. V20 quay lại V18b và thử trên 31 chương trình loại trùng. Cả mười đối chứng đúng kỳ vọng, nhưng thiếu mẫu thật cho dạng này. Trong một đánh giá trước, khi đảo thứ tự hai phiên bản, Qwen đổi đánh giá sư phạm ở 52 trong 70 cặp. Vì vậy cần hai người chấm độc lập và đảo thứ tự trình bày.",
        "Báo cáo tr. 10 và 12    /    Điểm public Task 3 trên 328 bài",
    )
    rows(
        s,
        ["Bản", "So với", "Thay đổi", "Public", "Chênh lệch"],
        [
            ["V15b", "—", "Mốc so sánh", "0,5198", "—"],
            ["V16a", "V15b", "Bỏ 38 trích dẫn GCC", "0,5252", "+0,0054"],
            ["V18a", "V16a", "49 lời về biên dịch", "0,5229", "−0,0023"],
            ["V18b", "V16a", "17 lời về đọc tệp P1", "0,5282", "+0,0030"],
            ["V19", "V18b", "6 lời mức 2 về P1", "0,5221", "−0,0061"],
            ["Hybrid", "V18b", "19 câu hỏi mức 1", "0,5297", "+0,0015"],
            ["Hybrid 2", "Hybrid", "Bỏ 12 nhãn logic", "0,5305", "+0,0008"],
        ],
        [1.58, 1.65, 4.47, 2.08, 2.12], 1.85, 0.48, (6,), 17,
    )
    takeaway(s, "Contrast sửa 3 lời mức 3, vẫn đạt 0,5305. V20 chưa có điểm public.")
    s = page(
        "Chi phí",
        "Tách chi phí huấn luyện và tái lập từ cache",
        55,
        "Hai hàng đầu lấy từ nhật ký, hàng ba đo lại trên RTX 2060 6 GiB. Hai hàng cuối đo trên i5-14400. Tái lập bộ lúc 7 giờ cần kết quả có sẵn. Bộ tốt nhất V15, V13 và V18b đã được tính lại hai lần từ bản nền và cache trên WSL, mất 74,33 và 73,09 giây. Cả hai lần khớp cả ba mã băm. Riêng V20 được tạo từ V18b với 31 bài và 10 chương trình đối chứng. Ba lần chạy cho cùng mã băm, trung vị 9,44 giây. Chi phí API cho huấn luyện và suy luận cục bộ bằng 0, còn điện, công xây ca thử và kiểm duyệt chưa đo. Nạp lại LoRA gốc cho cả 3.600 xác suất khớp nhật ký ở độ chính xác float32. Với bài mới, cần tính thêm chi phí tạo bằng chứng.",
        "Báo cáo tr. 13    /    Thời gian từng công đoạn, hai cấu hình máy",
    )
    rows(
        s,
        ["Công đoạn", "Khối lượng", "Giây", "Điều kiện"],
        [
            ["Mistral", "64 lượt", "916,9", "RTX 2060"],
            ["Huấn luyện LoRA", "3 vòng", "393,7", "Đỉnh 2.372 MiB"],
            ["Suy luận LoRA", "360 bài", "25,27", "Đã nạp mô hình"],
            ["Tái lập bộ 07:00", "328 bài", "65,13", "CPU, đã có cache"],
            ["Tạo Task 3 V20", "31 bài + 10 đối chứng", "9,44", "Trung vị từ 3 lần"],
        ],
        [3.35, 3.52, 1.62, 3.41],
        1.90,
        0.62,
        (5,),
        17,
    )
    takeaway(s, "Chưa đo thời gian xử lý trọn quy trình khi nhận một bài hoàn toàn mới.")
    s = page(
        "Kết luận",
        "Giảng viên giữ quyền quyết định điểm",
        45,
        "Nhóm đề xuất dùng kết quả để hỗ trợ giảng viên. Hai nhánh chẩn đoán khác nhau ở 68 trong 328 bài lúc 10 giờ 44 ngày 20/12. Sau Hybrid còn 64 bài. Sau Hybrid 2 còn 52 bài. Với Contrast là 54 bài. Nên duyệt các bất đồng và kiểm tra ngẫu nhiên cả những bài đồng thuận. Task 1 V16 và V17 đều giảm so với V15. Thử nghiệm tiếp theo cần kiểm tra giao diện đọc tệp và các trường dữ liệu lồng nhau. Nhóm chưa có điểm private. Xin cảm ơn thầy cô và các bạn. Nhóm xin chuyển sang phần trao đổi 10 phút.",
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
        "Trước Hybrid   ·   Hạng 4/15   ·   Trung bình 4,67   ·   Chưa có điểm private",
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
