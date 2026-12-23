"""Render the Vietnamese report, model card and editable talk. Run from the repository root."""

from pathlib import Path
from html import escape
import re
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import subprocess
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from src.paths import PROJECT_ROOT

DOC = PROJECT_ROOT / "docs"
DARK, INK, ACCENT, SUB, LIGHT, WASH, ORANGE, WHITE = (
    "112E43",
    "18384B",
    "007465",
    "466375",
    "E1F3EF",
    "F1F5F7",
    "D47030",
    "FFFFFF",
)
L = 45
W, H = A4
B = W - 2 * L


def color(hex_):
    return HexColor("#" + hex_)


def register():
    for name, style in zip(("R", "B", "H"), ("Regular", "Bold", "Heavy")):
        path = Path("/usr/share/fonts/truetype/lato") / f"Lato-{style}.ttf"
        if not path.exists() and Path("C:/Windows/Fonts/arial.ttf").exists():
            path = Path("C:/Windows/Fonts") / ("arial.ttf" if name == "R" else "arialbd.ttf")
        if not path.exists():
            path = Path(
                subprocess.check_output(["fc-match", "-f", "%{file}", f"Lato:style={style}"], text=True)
            )
        fm.registerFont(TTFont(name, str(path)))


sections = [
    "Tổng quan",
    "Dữ liệu",
    "Kiểm toán",
    "Thước đo",
    "Kiến trúc",
    "Thí nghiệm",
    "Ablation",
    "Task 1",
    "Task 2",
    "Task 3",
    "Phân tích lỗi",
    "Độ nhạy",
    "Vận hành",
    "Thảo luận",
    "Thẻ mô hình",
]
sources = [
    "Bảng public · 23/12/2026   /   32 bài mẫu và 328 bài public",
    "Kiểm toán dữ liệu · Đếm theo mã bài trong từng tập",
    "Kiểm toán dữ liệu · Đối chiếu trường đầu vào, đề và mức yêu cầu",
    "Thử nghiệm giả lập · Mười lớp, quy ước F1 bằng 0 khi vắng lớp",
    "Quy trình suy luận · C++11, GCC và Bubblewrap",
    "Cấu hình đã lưu · Mistral f974a74358d6, Qwen d7372fd82851, 8123ea2e9354 và 845dbda0ea48",
    "Đối chứng · Nhật ký V7, V9 và báo cáo Task 2 V11",
    "Task 1 · Bảng public và kiểm tra biên 110 bài đơn của V15",
    "Task 2 · Macro-F1 trên dữ liệu mô phỏng và public · V16–V17b chỉ đo cục bộ",
    "Task 3 · Bảng public ngày 23/12 · V20 chỉ đo cục bộ",
    "Phân tích lỗi · 32 bài có điểm tham chiếu",
    "Độ nhạy · Kiểm toán dữ liệu và đánh giá mù V13, V15b",
    "Tái lập · Bộ lúc 07:00 ngày 20/12/2026 và ba lần tạo V20",
    "Học phần Large Language Model · 23/12/2026",
    "Thẻ mô hình · Bản dành cho giảng viên và trợ giảng",
]
widths = {
    1: [0.38, 0.16, 0.27, 0.19],
    2: [0.25, 0.09, 0.10, 0.56],
    3: [0.32, 0.17, 0.17, 0.17, 0.17],
    4: [0.61, 0.20, 0.19],
    5: [0.33, 0.18, 0.49],
    6: [0.34, 0.66],
    7: [0.46, 0.16, 0.16, 0.22],
    8: [0.25, 0.14, 0.15, 0.46],
    9: [0.22, 0.19, 0.21, 0.38],
    10: [0.30, 0.70],
    11: [0.44, 0.19, 0.20, 0.17],
    12: [0.48, 0.21, 0.31],
    13: [0.28, 0.19, 0.15, 0.38],
    15: [0.19, 0.33, 0.24, 0.24],
}


def txt(c, x, y, s, z=10, fg=INK, font="R", align="left"):
    c.setFillColor(color(fg))
    c.setFont(font, z)
    {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[align](x, y, s)


def block(c, x, y, w, h, fill, r=0):
    c.setFillColor(color(fill))
    c.roundRect(x, y, w, h, r, fill=1, stroke=0)


def fig(c, tag, y):
    if tag in ("!coverage", "!errors"):
        cov = tag == "!coverage"
        a, b, frac = (
            ("239  ·  Các dạng chưa có mẫu", "89  ·  Đã có mẫu", 239 / 328)
            if cov
            else ("127  ·  Tám bài bị chặn ở P1", "17  ·  Bài khác", 127 / 144)
        )
        w = B * frac
        block(c, L, y - 23, w, 23, ACCENT)
        block(c, L + w, y - 23, B - w, 23, DARK)
        txt(c, L + 9, y - 15, a, 10.3, WHITE, "B")
        txt(c, L + B - 6, y - 15, b if cov else "17", 10.3, WHITE, "B", "right")
        note = (
            "Tỷ trọng trên public   /   Bốn dạng thiếu mẫu chiếm 72,9%."
            if cov
            else "Sai số bình phương   /   Nhóm bị chặn chiếm 88,2%. 24 bài còn lại đóng góp 17 đơn vị."
        )
        txt(c, L, y - 39, note, 9.7, SUB, "B")
    if tag == "!flow":
        for j, (a, b) in enumerate(
            [
                ("Đề và mã", "C++11"),
                ("Chạy cách ly", "GCC và UBSan"),
                ("Chẩn đoán", "Qwen và luật"),
                ("Kết quả", "Điểm, lỗi, gợi ý"),
            ]
        ):
            x = L + j * (B + 15) / 4
            block(c, x, y - 49, 115, 49, ACCENT if j == 3 else DARK, 5)
            txt(c, x + 57.5, y - 19, a, 11, WHITE, "B", "center")
            txt(c, x + 57.5, y - 35, b, 9.8, LIGHT, "R", "center")
            if j < 3:
                txt(c, x + 122.5, y - 31, "›", 18, ACCENT, "H", "center")
    if tag in ("!labels", "!rubric"):
        labels = tag == "!labels"
        ds = (
            [
                ("Logic", 12),
                ("Biên dịch", 6),
                ("Vòng lặp", 6),
                ("Hàm", 5),
                ("Thuật toán", 4),
                ("Gán cứng", 3),
                ("Nhập xuất", 2),
                ("Phong cách", 2),
                ("Mảng, chuỗi", 1),
                ("Ca biên", 0),
            ]
            if labels
            else list(
                zip(
                    ["Biên dịch", "Nhập xuất", "Logic", "Ca biên", "Độ phức tạp", "Chất lượng"],
                    [0.9085, 0.8537, 0.7652, 0.8049, 0.8994, 0.9299],
                )
            )
        )
        txt(
            c,
            L,
            y - 10,
            (
                "LƯỢT NHÃN THẬT    /    32 BÀI MẪU"
                if labels
                else "TỶ LỆ KHỚP TỪNG CHIỀU    /    V15 TRÊN 328 BÀI PUBLIC"
            ),
            9,
            ACCENT,
            "H",
        )
        rows = len(ds) // 2
        for j, (name, val) in enumerate(ds):
            x = L + (j // rows) * (B + 17) / 2
            yy = y - 31 - j % rows * 19
            txt(c, x, yy, name, 10, INK, "B")
            block(c, x + 72, yy, 128, 7, "DFE9ED", 2)
            if val:
                block(c, x + 72, yy, 128 * val / (12 if labels else 1), 7, ACCENT, 2)
            txt(
                c, x + 241, yy, str(val) if labels else f"{val:.2%}".replace(".", ","), 10, DARK, "H", "right"
            )


def para(s, size, font="R", fg=INK, lead=1.35):
    body = re.sub(
        r"arXiv:([0-9.]+[0-9])",
        r'<link href="https://arxiv.org/abs/\1" color="#007465">arXiv:\1</link>',
        escape(s),
    )
    return Paragraph(
        body,
        ParagraphStyle(
            "p", fontName=font, fontSize=size, leading=size * lead, textColor=color(fg), splitLongWords=0
        ),
    )


def make_table(i, t, n, size):
    data = [[v.strip() for v in row.strip("|").split("|")] for row in t.splitlines()]
    data.pop(1)
    ww = widths[i]
    if n == 1:
        ww = {
            7: [0.52, 0.20, 0.28],
            9: [0.19, 0.17, 0.16, 0.48],
            10: [0.11, 0.13, 0.41, 0.16, 0.19],
            12: [0.23, 0.20, 0.18, 0.12, 0.27],
        }[i]
    if any(len(row) != len(ww) for row in data):
        raise ValueError(f"Wrong table column count on page {i}")
    grid = []
    for j, row in enumerate(data):
        grid.append(
            [
                para(v, size - 0.9, "B" if j * k == 0 else "R", WHITE if not j else INK, 1.22)
                for k, v in enumerate(row)
            ]
        )
    tt = Table(grid, colWidths=[x * B for x in ww])
    tt.setStyle(
        TableStyle(
            [
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [color(WASH), color("F9FBFC")]),
                ("BACKGROUND", (0, 0), (-1, 0), color(DARK)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LINEBELOW", (0, -1), (-1, -1), 0.45, color("BACDD3")),
            ]
        )
    )
    return tt


def layout(page, i, size):
    header, *body = re.split(r"\n{2,}", page.strip())
    title, lead = header.split("\n> ")
    title = title[2:]
    z = min(25, 25 * (B - 0.5) / fm.stringWidth(title, "H", 25))
    items = []
    num = 0
    for t in (title, lead, *body):
        gap = 1
        if t.startswith("!"):
            items.append(
                (t, {"!coverage": 42, "!errors": 42, "!labels": 114, "!rubric": 78, "!flow": 51}[t], 1)
            )
            continue
        if t.startswith("|"):
            obj = make_table(i, t, num, size)
            num += 1
        elif t.startswith("## "):
            gap = 1.28
            obj = para(t[3:], size + 2, "H", DARK, 1.17)
        elif t == title:
            obj = para(t, z, "H", DARK, 1.13)
            gap = 0
        elif t == lead:
            obj = para(t, size + 1.35, "B", ACCENT, 1.28)
        elif t.startswith("["):
            obj = para(t, size - 0.7, "R", INK, 1.25)
            gap = 0.53
        else:
            obj = para(t, size)
        h = obj.wrap(B, 1000)[1]
        items.append((obj, h, gap))
    return items, (H - 119 - sum(e[1] for e in items)) / sum(e[2] for e in items)


def report(name, num):
    pages = (DOC / (name + ".md")).read_text(encoding="utf8").strip().split("\n---\n")
    assert len(pages) == num
    c = Canvas(str(DOC / (name + ".pdf")), pagesize=A4, invariant=True)
    c.setTitle(pages[0].splitlines()[0][2:])
    c.setAuthor("Nhóm đồ án Large Language Model")
    for idx, page in enumerate(pages, 1):
        i = idx if num > 1 else 15
        block(c, L, H - 42, 8, 10, ACCENT)
        txt(c, L + 16, H - 41, "LARGE  LANGUAGE  MODEL     /     ĐỒ ÁN CAO HỌC", 9, DARK, "H")
        txt(c, W - L, H - 41, sections[i - 1].upper(), 9, ACCENT, "H", "right")
        block(c, L, H - 53, B, 0.7, "B5D0D2")
        for k in range(122, 94, -1):
            items, space = layout(page, i, k / 10)
            if space >= 7:
                break
        assert space >= 4, (i, k, space)
        y = H - 68
        for obj, h, gap in items:
            y -= min(18, space) * gap
            if isinstance(obj, str):
                fig(c, obj, y)
            else:
                obj.drawOn(c, L, y - h)
            y -= h
        print(name, idx, "body", k / 10, "bottom", round(y, 1), "gap", round(space, 1))
        block(c, L, 39, B, 0.7, "B5D0D2")
        txt(c, L, 23, sources[i - 1], 8.4, SUB, "B")
        txt(c, W - L, 23, f"{idx:02}   /   {num:02}", 9, DARK, "H", "right")
        c.showPage()
    c.save()


def package():
    if not (DOC / "SLIDES_VI.pdf").is_file():
        raise FileNotFoundError("PowerPoint PDF export failed")
    with ZipFile(DOC / "BO_NOP.zip", "w", ZIP_DEFLATED) as z:
        for filename in ("BAO_CAO_VI.pdf", "MODEL_CARD_VI.pdf", "SLIDES_VI.pptx", "SLIDES_VI.pdf"):
            z.write(DOC / filename, filename)


if __name__ == "__main__":
    register()
    report("BAO_CAO_VI", 14)
    report("MODEL_CARD_VI", 1)
    from src.presentation import deck, contribution

    deck(DOC)
    contribution(DOC)
    with TemporaryDirectory() as d:
        subprocess.run(
            [
                "libreoffice",
                "-env:UserInstallation=" + Path(d).as_uri(),
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                d,
                str(DOC / "SLIDES_VI.pptx"),
            ],
            check=True,
        )
        (DOC / "SLIDES_VI.pdf").write_bytes((Path(d) / "SLIDES_VI.pdf").read_bytes())
    package()
