"""Build the reports and editable slide decks locally on Windows."""
from pathlib import Path
from html import escape
import re
import sys

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parent
NAVY, INK, TEAL, SOFT, WHITE, ORANGE = "12324A","213C50","007568","E7F4F1","FFFFFF","F2AE50"
for font, file in [("body","arial"),("bold","arialbd")]:
    pdfmetrics.registerFont(TTFont(font, "C:/Windows/Fonts/"+file+".ttf"))


def color(v):
    return HexColor("#"+v)


def pages(name):
    return (ROOT/name).read_text(encoding="utf8").strip().split("\n---\n")


def blocks(page):
    title,lead,body = page.strip().split("\n",2)
    yield "title",title[2:]
    yield "lead",lead[2:]
    for block in body.strip().split("\n\n"):
        if block.startswith("|"):
            rows = [[x.strip() for x in l.strip("|").split("|")] for l in block.splitlines()]
            yield "table",[rows[0],*rows[2:]]
        else:
            if block.startswith("## "):
                h,_,block = block.partition("\n")
                yield "sub",h[3:]
            if block:
                yield "text",block


def para(s, size, font="body", fg=INK, leading=1.33):
    return Paragraph(escape(s),ParagraphStyle("p",fontName=font,fontSize=size,
                     leading=size*leading,textColor=color(fg)))


def table(rows,width,fs):
    lengths = [min(35,max(map(len,c)))**0.70 for c in zip(*rows)]
    widths = [width*x/sum(lengths) for x in lengths]
    data = [[para(x,fs-.85,"bold" if not i else "body", WHITE if not i else INK,1.21)
             for x in row] for i,row in enumerate(rows)]
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),color(NAVY)),
                           ("ROWBACKGROUNDS",(0,1),(-1,-1),[color(SOFT),color("F3F7FA")]),
                           ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                           ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    return t


def flow(page, fs, width):
    elements=[]
    for kind,text in blocks(page):
        if kind=="title":
            obj = para(text,23.5,"bold",NAVY,1.13)
        elif kind=="lead":
            obj = para(text,fs+1,"bold",TEAL,1.28)
        elif kind=="sub":
            obj = para(text,fs+1.4,"bold",NAVY,1.22)
        elif kind=="table":
            obj = table(text,width,fs)
        else:
            obj = para(text,fs)
        _,h = obj.wrap(width,2000)
        elements.append((kind,obj,h,5 if kind=="sub" else 11))
    return elements


def pdf(pageset, path, en):
    w,h = A4
    c = canvas.Canvas(str(path),pagesize=A4)
    c.setTitle(pageset[0].strip().split("\n")[0][2:])
    margin=43
    for i,page in enumerate(pageset,1):
        c.setFillColor(color(TEAL))
        c.rect(0,h-7,w,7,fill=1,stroke=0)
        c.setFont("bold",9.2)
        c.drawString(margin,h-35,"LLM    /    C++11     •     " + ("EXPERIMENTAL REPORT" if en else "BÁO CÁO THỰC NGHIỆM"))
        c.drawRightString(w-margin,h-35,f"V9     /     {i:02d}")
        c.setStrokeColor(color("B9D6D4"))
        c.line(margin,45,w-margin,45)
        c.setFont("body",9)
        c.drawString(margin,28,"Trương Long     /     Large Language Model")
        c.drawRightString(w-margin,28,f"{i:02d}   /   {len(pageset):02d}")
        charts = {
            2: ("Public • "+("share of submissions" if en else "tỷ lệ bài theo độ phủ đề"),
                [("Seen types" if en else "Đã có đề mẫu",89/328),
                 ("Unseen types" if en else "Chưa có đề mẫu",239/328)]),
            4: ("Macro-F1 • "+("sensitivity" if en else "độ nhạy"),
                [("Perfect" if en else "Khớp toàn bộ",0.9),
                 ("Miss one logic" if en else "Bỏ một lỗi logic",0.89565),
                 ("Miss one array" if en else "Bỏ một lỗi mảng",0.8)]),
            6: ("Micro-F1 • Mistral 7B",[("Zero-shot",0.10345),("RAG",0.34667)]),
            8: ("Macro-F1 • "+("fusion" if en else "kết hợp nhãn"),
                [("V7",0.76340),("V7 OR LoRA",0.56255),("V7 AND LoRA",0.42773)]),
            9: ("QWK • Task 1",[("Qwen",0.0309),("V2",0.7678)]),
            11: ("Public • Task 3",[("V4",0.4771),("V5",0.2835),("V6",0.4802)])}
        graph=charts.get(i)
        reserve=34+len(graph[1])*16 if graph else 0
        for step in range(24):
            fs=13.1-step*.2
            elements=flow(page,fs,w-2*margin)
            full=sum(x[2]+x[3] for x in elements)
            if full<=h-112-reserve:
                break
        else:
            raise ValueError(f"Page {i} is too dense")
        y=h-59
        extra=min(12,(h-112-full-reserve)/len(elements))
        for kind,obj,height,pad in elements:
            y-=height
            obj.drawOn(c,margin,y)
            y-=pad+extra
        if graph:
            y-=7
            c.setFont("bold",10.5)
            c.setFillColor(color(NAVY))
            c.drawString(margin,y,graph[0])
            for name,v in graph[1]:
                y-=16
                c.setFont("body",10)
                c.setFillColor(color(INK))
                c.drawString(margin,y,name)
                c.drawRightString(w-margin,y,format(v,".4f").replace(".", "." if en else ","))
                for frac,clr in [(1,SOFT),(v,TEAL)]:
                    c.setFillColor(color(clr))
                    c.rect(margin+112,y+1,frac*(w-2*margin-164),8,fill=1,stroke=0)
        c.showPage()
    c.save()


def box(slide,x,y,w,h,fill):
    s=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(Inches,(x,y,w,h)))
    s.fill.solid()
    s.fill.fore_color.rgb=RGBColor.from_string(fill)
    s.line.fill.background()


def label(slide,x,y,w,h,text,size,fg=INK,bold=False,right=False):
    tb=slide.shapes.add_textbox(*map(Inches,(x,y,w,h))).text_frame
    tb.word_wrap=True
    tb.margin_left=tb.margin_right=tb.margin_top=tb.margin_bottom=0
    tb.vertical_anchor=MSO_ANCHOR.MIDDLE
    p=tb.paragraphs[0]
    p.text=text
    p.alignment=PP_ALIGN.RIGHT if right else PP_ALIGN.LEFT
    p.font.name="Arial"
    p.font.size=Pt(size)
    p.font.bold=bold
    p.font.color.rgb=RGBColor.from_string(fg)


def slides(source, reports, path, en):
    deck = Presentation()
    deck.slide_width=Inches(13.333)
    deck.slide_height=Inches(7.5)
    minutes=0
    for i,line in enumerate(source.read_text(encoding="utf8").strip().splitlines(),1):
        timing,title,headline,why,rows,closing = line.split("|")
        minutes+=int(timing)
        slide=deck.slides.add_slide(deck.slide_layouts[6])
        box(slide,0,0,13.34,7.5,"F8FAFC")
        box(slide,0,0,13.34,.1,TEAL)
        label(slide,.68,.36,10,.36,"TRƯƠNG LONG     /     LARGE LANGUAGE MODEL     /     C++11",12,TEAL,True)
        label(slide,11,.36,1.6,.35,f"{i:02d}   /   12",13,TEAL,True,True)
        label(slide,.65,.9,12,1.05,title,30,NAVY,True)
        box(slide,.67,2.2,4.22,3.56,NAVY)
        box(slide,.67,2.2,.085,3.56,ORANGE)
        label(slide,1,2.52,3.67,1.16,headline,34 if len(headline)<=10 else 25,WHITE,True)
        label(slide,1,3.82,3.5,1.5,why,18,"D8EFEA")
        for k,row in enumerate(rows.split("~")):
            term,body=row.split("=",1)
            y=2.17+1.22*k
            label(slide,5.33,y,7.24,.4,term,17,TEAL,True)
            label(slide,5.33,y+.37,7.26,.69,body,16,NAVY)
        box(slide,.67,6.13,11.97,.86,SOFT)
        label(slide,.9,6.15,11.47,.79,closing,16,NAVY,True)
        notes = slide.notes_slide.notes_text_frame
        indices = {2: (2, 12), 10: (10, 13), 12: (14, 15)}.get(i, (i,))
        narrative = "\n\n".join(text for j in indices for kind,text in blocks(reports[j-1])
                                if kind in ("text","lead"))
        notes.text = f"{timing} s\n{narrative}\n\n{closing}"
    assert minutes==900 and len(deck.slides)==12
    deck.save(str(path))


if __name__=="__main__":
    lang=sys.argv[1] if len(sys.argv)>1 else "VI"
    en=lang=="EN"
    stem="REPORT_EN" if en else "BAO_CAO_VI"
    items=pages(stem+".md")
    assert len(items)==15
    pdf(items, ROOT/(stem+".pdf"),en)
    slides(ROOT/("deck_"+lang+".txt"),items,ROOT/("SLIDES_"+lang+".pptx"),en)
    print("Rendered",stem)
