# -*- coding: utf-8 -*-
"""Build the defense deck for 峰学蔚来 · 一眼通行."""
import os
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.ns import qn
from lxml import etree

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
LOGO = os.path.join(BASE, "logo_circle.png")
OUT = os.path.join(ROOT, "峰学蔚来_一眼通行_智能门禁答辩.pptx")

# ---------------- palette ----------------
INK = "1B0F36"
INK2 = "29164F"
CARD_D = "2C1955"
CARD_D2 = "231340"
BORDER_D = "493272"
CREAM = "F8F3E9"
PAPER = "FFFCF5"
MUTED_D = "BCAFD1"
LINE_D = "3D2B61"
TEXT = "241C35"
MUTED = "6F6781"
LINE_C = "DCD1BF"
GOLD = "D9A64A"
GOLD_L = "EFCB86"
GOLD_D = "8A5C15"
GOLD_BG = "F3E7CD"
PLUM = "4B2A7B"
VIOLET = "6C4BB3"
LAV = "EFE8F8"
LAV_LINE = "D8CBE9"
GREEN = "2F7D63"
GREEN_BG = "E3F0E9"
RED = "B54836"
RED_BG = "F7E4DD"

SERIF = "Noto Serif SC"
BODY = "Noto Sans SC"
MONO = "Consolas"
NUM = "Bahnschrift"

SW, SH = 13.333, 7.5
M = 0.65
CW = SW - 2 * M  # 12.033
TOTAL_SLIDES = 11

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


# ---------------- low-level helpers ----------------
def rgb(hexstr):
    return RGBColor.from_string(hexstr)


def style_run(run, font=BODY, size=12, bold=False, color=TEXT, italic=False, spc=None, ea=None):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    rPr = run._r.get_or_add_rPr()
    if spc is not None:
        rPr.set("spc", str(int(spc * 100)))
    # East Asian font
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", ea or font)


def R(text, **kw):
    return (text, kw)


def P(*runs, **kw):
    d = {"runs": list(runs)}
    d.update(kw)
    return d


def rich(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0), base=None):
    base = base or {}
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_right, tf.margin_top, tf.margin_bottom = [Inches(v) for v in margins]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = para.get("align", PP_ALIGN.LEFT)
        if "line" in para:
            p.line_spacing = para["line"]
        p.space_before = Pt(para.get("before", 0))
        p.space_after = Pt(para.get("after", 0))
        for text, st in para["runs"]:
            r = p.add_run()
            r.text = text
            merged = dict(base)
            merged.update(st)
            style_run(r,
                      font=merged.get("font", BODY),
                      size=merged.get("size", 12),
                      bold=merged.get("bold", False),
                      color=merged.get("color", TEXT),
                      italic=merged.get("italic", False),
                      spc=merged.get("spc"),
                      ea=merged.get("ea"))
    return tb


def txt(slide, x, y, w, h, text, size=12, color=TEXT, font=BODY, bold=False, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, italic=False, line=None, spc=None, margins=(0, 0, 0, 0)):
    paras = []
    for ln in str(text).split("\n"):
        paras.append(P(R(ln, size=size, color=color, font=font, bold=bold, italic=italic, spc=spc), align=align))
    if line:
        for p in paras:
            p["line"] = line
    return rich(slide, x, y, w, h, paras, anchor=anchor, margins=margins)


def shape(slide, x, y, w, h, fill=None, line=None, lw=0.75, rounded=0.0, dash=None, kind=None):
    if kind is None:
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.5, rounded / (min(w, h) / 2.0))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = dash
    s.shadow.inherit = False
    s.text_frame.text = ""
    return s


def lineto(slide, x1, y1, x2, y2, color=LINE_C, lw=0.75, dash=None, arrow=False, arrow_size="med"):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = dash
    if arrow:
        ln = c.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", arrow_size)
        tail.set("len", arrow_size)
    # override the theme's effectRef shadow on connectors
    etree.SubElement(c._element.spPr, qn("a:effectLst"))
    return c


def pill(slide, x, y, w, h, text, fill, border=None, color=TEXT, size=9, bold=True, font=BODY, align=PP_ALIGN.CENTER):
    shape(slide, x, y, w, h, fill=fill, line=border, lw=0.75, rounded=h / 2.0)
    txt(slide, x + 0.04, y, w - 0.08, h, text, size=size, color=color, font=font, bold=bold, align=align, anchor=MSO_ANCHOR.MIDDLE)


def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def footer(slide, page, dark=False):
    col = LINE_D if dark else LINE_C
    tcol = "9A8DB5" if dark else "8A8198"
    pcol = GOLD_L if dark else GOLD_D
    lineto(slide, M, 7.08, SW - M, 7.08, color=col, lw=0.75)
    txt(slide, M, 7.14, 5.0, 0.22, "峰学蔚来 · 一眼通行", size=8, color=tcol, font=BODY)
    txt(slide, SW - M - 1.3, 7.14, 1.3, 0.22, f"{page:02d} / {TOTAL_SLIDES:02d}", size=8, color=pcol, font=NUM,
        bold=True, align=PP_ALIGN.RIGHT)


def header(slide, eyebrow, title, lead=None, dark=False, title_size=30):
    ecol = GOLD_L if dark else GOLD_D
    tcol = CREAM if dark else INK
    lcol = MUTED_D if dark else MUTED
    lineto(slide, M, 0.53, M + 0.22, 0.53, color=ecol, lw=1.25)
    txt(slide, M + 0.34, 0.40, 8.0, 0.26, eyebrow, size=10, color=ecol, font=BODY, bold=True, spc=1.2)
    txt(slide, M, 0.71, CW - 0.2, 0.62, title, size=title_size, color=tcol, font=SERIF, bold=True, spc=0.4)
    if lead:
        txt(slide, M, 1.39, CW - 0.2, 0.32, lead, size=11.5, color=lcol, font=BODY)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def new_slide(color=CREAM):
    s = prs.slides.add_slide(BLANK)
    bg(s, color)
    return s


def ring(slide, cx, cy, d, color, lw=0.75):
    shape(slide, cx - d / 2, cy - d / 2, d, d, fill=None, line=color, lw=lw, kind=MSO_SHAPE.OVAL)


# ---------------- code highlighting ----------------
CODE_TOKEN = re.compile(
    r"(//.*$)|(\"(?:[^\"\\]|\\.)*\")|\b(while|for|if|else|int|return|static|const|bool|void)\b|"
    r"\b(HAL_[A-Za-z0-9_]+|memset|strcmp|sizeof|VideoCapture|CascadeClassifier|detectMultiScale|equalizeHist|resize|compareFace)\b|"
    r"\b(GPIOB|GPIO_PIN_[0-9]+|LOCK_STATE|TEMP_VAL|HUMP_VAL|CAP_CTL|GPIOA|USART1|uint8_t)\b|\b(\d+)\b"
)


def code_runs(line, size=9.2, base_color="EDE6F6", cn_font=BODY):
    runs = []
    pos = 0
    for m in CODE_TOKEN.finditer(line):
        if m.start() > pos:
            runs.append((line[pos:m.start()], dict(font=MONO, size=size, color=base_color, ea=cn_font)))
        text = m.group(0)
        kw = dict(font=MONO, size=size, color=base_color, ea=cn_font)
        if m.group(1):
            kw["color"] = "8E81AA"
        elif m.group(2):
            kw["color"] = GOLD_L
        elif m.group(3):
            kw["color"] = "C8B4F3"
        elif m.group(4):
            kw["color"] = GOLD_L
        elif m.group(5):
            kw["color"] = "8FD3C1"
        elif m.group(6):
            kw["color"] = "F2A48F"
        runs.append((text, kw))
        pos = m.end()
    if pos < len(line):
        runs.append((line[pos:], dict(font=MONO, size=size, color=base_color, ea=cn_font)))
    return runs


def code_block(slide, x, y, w, h, lines, size=9.2, line_pt=13.6, pad_x=0.2, pad_y=0.12):
    shape(slide, x, y, w, h, fill="140A29", rounded=0.09)
    paras = []
    for ln in lines:
        paras.append(P(*code_runs(ln, size=size), line=Pt(line_pt)))
    rich(slide, x + pad_x, y + pad_y, w - 2 * pad_x, h - 2 * pad_y, paras)


# ============================================================
# SLIDE 1 — COVER
# ============================================================
s = new_slide(INK)
# decorative rings (echo the badge)
ring(s, 10.55, 3.72, 5.55, "3A285D", 0.75)
ring(s, 10.55, 3.72, 5.05, "6F5224", 0.9)
ring(s, 10.55, 3.72, 6.05, "2E1D4C", 0.6)
# faint gold dots
for dx, dy in [(-3.02, -1.3), (-3.05, 1.45), (2.95, -1.5)]:
    shape(s, 10.55 + dx, 3.72 + dy, 0.06, 0.06, fill=GOLD, kind=MSO_SHAPE.OVAL)

# logo on cover — placed manually after rings
s.shapes.add_picture(LOGO, Inches(8.43), Inches(1.60), Inches(4.24), Inches(4.24))
txt(s, 8.2, 6.05, 4.7, 0.25, "队徽 · 铁汉柔情 2026", size=8.5, color="A99CC2", font=BODY, align=PP_ALIGN.CENTER)

# eyebrow
lineto(s, 0.85, 0.88, 1.13, 0.88, color=GOLD, lw=1.5)
txt(s, 1.27, 0.75, 5.8, 0.26, "峰学蔚来 · 2026 项目答辩", size=10.5, color=GOLD_L, font=BODY, bold=True, spc=1.5)

# title
txt(s, 0.82, 1.35, 7.3, 1.2, "一眼通行", size=68, color=CREAM, font=SERIF, bold=True, spc=2.0)
lineto(s, 0.87, 2.72, 1.77, 2.72, color=GOLD, lw=1.6)
txt(s, 0.85, 2.94, 7.3, 0.55, "智能门禁系统", size=27, color=CREAM, font=SERIF, bold=True, spc=1.0)
txt(s, 0.85, 3.58, 7.3, 0.34, "基于 STM32G030 与 OpenCV 的人脸识别门禁原型", size=14.5, color=MUTED_D, font=BODY)

# stack chips
chips = [("人脸识别", 1.12), ("STM32G030", 1.25), ("Qt 5.4", 0.92), ("UART 115200", 1.42)]
cx = 0.85
for label, w in chips:
    shape(s, cx, 4.17, w, 0.36, fill="251344", line="4A346D", lw=0.75, rounded=0.18)
    txt(s, cx, 4.17, w, 0.36, label, size=9.2, color=GOLD_L, font=BODY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += w + 0.12

# team block
lineto(s, 0.87, 4.98, 7.7, 4.98, color="3E2C63", lw=0.75)
txt(s, 0.85, 5.16, 3.0, 0.4, "峰学蔚来", size=21, color=GOLD_L, font=SERIF, bold=True, spc=1.5)
rich(s, 0.85, 5.65, 7.3, 0.32, [P(
    R("学功夫，练武术，", size=14.5, color=CREAM, font=BODY),
    R("deepsleep", size=14.5, color=GOLD_L, font=MONO, bold=True),
    R("好舒服", size=14.5, color=CREAM, font=BODY),
)])
txt(s, 0.85, 6.18, 7.0, 0.26, "8 人团队 · 目标用时 06:10 / 07:00 · 预留 50 s 余量", size=9.5, color="A99CC2", font=BODY)
footer(s, 1, dark=True)
notes(s, "【发言人】成员 01（项目负责人，请替换为真实姓名）\n【时段】0:00–0:45（45 秒）｜P1–P2\n\n【讲稿】\n各位老师好，我们是峰学蔚来。我们的口号是：学功夫，练武术，deepsleep好舒服。我们带来的项目是「一眼通行」——一套基于 STM32G030 和 OpenCV 的智能门禁系统。\n\n【动作提示】\n开场站定，语速放慢；说到“一眼通行”时手指向大标题，说完直接翻到 P2，不在此页停留。")

# ============================================================
# SLIDE 2 — BACKGROUND & GOALS
# ============================================================
s = new_slide(CREAM)
header(s, "01  /  背景与目标", "钥匙会丢，脸不会。",
       "把“身份”变成一把不用携带的钥匙——这是「一眼通行」的起点。")
footer(s, 2)

# left: three pain points
rows = [
    ("钥匙", "丢了就进不了门，临时配一把还要跑一趟。"),
    ("密码", "容易忘、容易泄露，换一次要通知所有人。"),
    ("门禁卡", "可以转借、可以复制，最后不知道在谁手里。"),
]
y = 2.00
for i, (lab, desc) in enumerate(rows):
    txt(s, M, y - 0.03, 0.9, 0.4, lab, size=17, color=INK, font=SERIF, bold=True)
    txt(s, M + 1.28, y + 0.02, 5.3, 0.28, desc, size=11, color=TEXT, font=BODY)
    if i < len(rows) - 1:
        lineto(s, M, y + 0.63, M + 6.55, y + 0.63, color=LINE_C, lw=0.75)
    y += 0.82

# insight callout
shape(s, M, 4.66, 0.06, 0.92, fill=GOLD)
txt(s, M + 0.22, 4.68, 6.3, 0.32, "我们的判断：把“认凭证”换成“认人”。", size=15.5, color=INK, font=SERIF, bold=True)
txt(s, M + 0.22, 5.08, 6.2, 0.28, "人脸不占手、不靠记忆，也不容易被转借。", size=10.5, color=MUTED, font=BODY)

# scope row
pill(s, M, 6.05, 0.95, 0.3, "原型范围", fill=LAV, border=LAV_LINE, color=PLUM, size=8.5)
txt(s, M + 1.08, 6.05, 5.9, 0.3, "单用户模板 · 本地识别 · 真实开锁执行 · 状态回传", size=9.8, color=TEXT, font=BODY, anchor=MSO_ANCHOR.MIDDLE)

# right dark panel
px, py, pw, ph = 7.72, 1.95, 4.96, 4.75
shape(s, px, py, pw, ph, fill=INK, rounded=0.14)
txt(s, px + 0.32, py + 0.27, 4.2, 0.24, "设计目标  /  DESIGN GOALS", size=8.5, color=GOLD_L, font=BODY, bold=True, spc=1.3)
goals = [
    ("01", "无接触", "摄像头看一眼，手不用停。"),
    ("02", "低成本", "PC 复用现有算力，MCU 只做实时执行。"),
    ("03", "可闭环", "开锁之后，状态要能回得来、看得见。"),
]
gy = py + 0.70
for num, name, desc in goals:
    txt(s, px + 0.32, gy + 0.02, 0.45, 0.28, num, size=10.5, color=GOLD_L, font=NUM, bold=True)
    txt(s, px + 0.86, gy - 0.05, 3.6, 0.34, name, size=15.5, color=CREAM, font=SERIF, bold=True)
    txt(s, px + 0.86, gy + 0.31, 3.75, 0.28, desc, size=9.8, color=MUTED_D, font=BODY)
    gy += 0.88
lineto(s, px + 0.32, py + 3.37, px + pw - 0.32, py + 3.37, color=BORDER_D, lw=0.75)
txt(s, px + 0.32, py + 3.50, 2.0, 0.22, "核心判定", size=8.2, color=GOLD_L, font=BODY, bold=True, spc=1.0)
# mini decision chain
chain = [("人脸", 0.72, "2F1B58", CREAM), ("score > 0.70", 1.38, GOLD, INK), ("open", 0.78, "2F1B58", CREAM)]
cx = px + 0.32
for label, w, fill, col in chain:
    pill(s, cx, py + 3.78, w, 0.34, label, fill=fill, border=None, color=col, size=8.8, bold=True, font=MONO if label != "人脸" else BODY)
    cx += w
    if label != "open":
        txt(s, cx, py + 3.78, 0.26, 0.34, "›", size=14, color=GOLD_L, font=BODY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        cx += 0.26
txt(s, px + 0.32, py + 4.24, 4.25, 0.24, "仅当已录入模板且 state == 0 时触发", size=8.6, color=MUTED_D, font=BODY)
notes(s, "【发言人】成员 01（项目负责人）\n【时段】0:00–0:45（本页约 35 秒）｜P2\n\n【讲稿】\n为什么做它？钥匙会丢，密码会忘，门禁卡会借；但脸就长在身上。所以我们想用一张脸作为钥匙：不用接触、不用额外耗材。设计目标就三条：无接触、低成本、可闭环——PC 复用人脸算力，STM32 负责开锁和状态回传，做成一个跑得通、讲得清、能复现的端到端原型。\n\n【衔接】\n“八个人怎么分工？请架构负责人介绍。”")

# ============================================================
# SLIDE 3 — TEAM & DIVISION
# ============================================================
s = new_slide(CREAM)
header(s, "02  /  团队分工", "八个人，一条完整的链路",
       "从需求到收尾，8 个岗位各守一段；每人 35–55 秒，目标 06:10 完成，预留 50 秒余量。")
footer(s, 3)
# small logo top right
s.shapes.add_picture(LOGO, Inches(11.95), Inches(0.38), Inches(0.82), Inches(0.82))
txt(s, 11.50, 1.22, 1.72, 0.2, "峰学蔚来", size=8.5, color=GOLD_D, font=BODY, bold=True, align=PP_ALIGN.CENTER, spc=0.8)

team = [
    ("01", "项目负责人", "需求定义 · 计划统筹 · 开场", "需求清单 / 答辩脚本", "45s", GOLD_D),
    ("02", "系统架构师", "总体架构 · 分层设计 · 接口约定", "架构图 / 接口说明", "55s", PLUM),
    ("03", "硬件工程师", "核心板与底板 · 引脚资源规划", "引脚分配表", "45s", PLUM),
    ("04", "嵌入式工程师", "STM32 GPIO · USART · 接收中断", "下位机固件", "45s", VIOLET),
    ("05", "上位机工程师", "Qt 事件循环 · 串口收发", "上位机总控", "45s", VIOLET),
    ("06", "视觉算法工程师", "Haar 检测 · 模板录入 · 相似度比对", "识别模块", "55s", VIOLET),
    ("07", "测试工程师", "联调验收 · 问题定位 · 回归建议", "测试记录 / 复盘", "45s", GREEN),
    ("08", "文档与汇报", "技术文档 · 亮点提炼 · 总结呈现", "总结与收尾", "35s", GREEN),
]
cw = (CW - 3 * 0.16) / 4.0
ch = 1.90
for i, (num, role, module, deliver, tm, accent) in enumerate(team):
    col, row = i % 4, i // 4
    x = M + col * (cw + 0.16)
    y = 1.95 + row * (ch + 0.16)
    shape(s, x, y, cw, ch, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
    # number + member
    txt(s, x + 0.18, y + 0.11, 0.55, 0.4, num, size=20, color=accent, font=NUM, bold=True)
    txt(s, x + 0.72, y + 0.18, 1.15, 0.24, f"成员 {num}", size=9, color=accent, font=BODY, bold=True, spc=0.5)
    # time pill
    pill(s, x + cw - 0.72, y + 0.16, 0.54, 0.27, tm, fill="F1EADB", border=None, color=accent, size=8.3, bold=True, font=NUM)
    # role
    txt(s, x + 0.19, y + 0.55, cw - 0.34, 0.32, role, size=14.5, color=INK, font=BODY, bold=True)
    # module
    txt(s, x + 0.19, y + 0.95, cw - 0.34, 0.44, module, size=9.8, color=MUTED, font=BODY, line=1.1)
    # divider + deliverable
    lineto(s, x + 0.19, y + 1.50, x + cw - 0.19, y + 1.50, color=LINE_C, lw=0.6)
    txt(s, x + 0.19, y + 1.58, 0.46, 0.22, "交付", size=8.2, color=GOLD_D, font=BODY, bold=True)
    txt(s, x + 0.65, y + 1.575, cw - 0.78, 0.24, deliver, size=9.0, color=TEXT, font=BODY)

# timeline (speaking relay)
times = [45, 55, 45, 45, 45, 55, 45, 35]
accents = [GOLD_D, PLUM, PLUM, VIOLET, VIOLET, VIOLET, GREEN, GREEN]
txt(s, M, 6.00, 6.0, 0.24, "发言接力  ·  8 人共 06:10", size=9.8, color=INK, font=BODY, bold=True, spc=0.5)
txt(s, SW - M - 5.0, 6.01, 5.0, 0.22, "7:00 上限  ·  预留 50 s 余量", size=8.8, color=MUTED, font=BODY, align=PP_ALIGN.RIGHT)
total = sum(times)
tx = M
ty = 6.31
for i, (tm, accent) in enumerate(zip(times, accents)):
    w = tm / total * CW - 0.035
    shape(s, tx, ty, w, 0.34, fill=accent, rounded=0.06)
    txt(s, tx, ty, w, 0.34, f"{i+1:02d} · {tm}s", size=8.2, color="FFFFFF", font=NUM, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tx += w + 0.035
txt(s, M, 6.76, CW, 0.22, "注：卡片中的“成员 01–08”为占位姓名，答辩前请替换为真实姓名；每人只讲自己的模块，翻页即交接。", size=8.5, color=MUTED, font=BODY)
notes(s, "【发言人】成员 02（系统架构师）\n【时段】0:45–1:40（本页约 15 秒）｜P3\n\n【讲稿】\n我们 8 个人按四个小组接力，每人 35 到 55 秒，总时长 6 分 10 秒，留出 50 秒余量：01 统筹与开场，02 架构，03 硬件，04 下位机，05 上位机，06 算法，07 测试，08 总结。\n\n【动作提示】\n不要逐张念卡片，手沿底部时间轴从左划到右即可。\n【衔接】\n“我们具体是怎么分层的？看下一页。”")

# ============================================================
# SLIDE 4 — ARCHITECTURE
# ============================================================
s = new_slide(INK)
header(s, "03  /  系统架构", "三层分工，把“看一眼”变成“开一次锁”",
       "感知在 PC，调度在 Qt，执行在 STM32；中间用一根 115200 的串口线连起来。", dark=True)
footer(s, 4, dark=True)
col_gap = 0.55
col_w = (CW - 2 * col_gap) / 3.0
cols = [
    ("01", "感知层  /  PC 视觉", [
        ("USB 摄像头", "VideoCapture(0) · 25 ms 定时采样"),
        ("OpenCV 人脸引擎", "Haar 检测 · 100×100 模板 · 余弦相似度"),
        ("判定 Gate", "score > 0.70 且 state == 0"),
    ]),
    ("02", "控制层  /  Qt 总控", [
        ("QTimer · 25 ms", "globalSlot()：采图 / 检测 / 显示 / 按键"),
        ("状态与决策", "state：0 关锁 → 1 开锁；防重复发令"),
        ("QSerialPort · COM6", "115200 · 8N1 · readyRead 异步接收"),
    ]),
    ("03", "执行层  /  STM32G030", [
        ("USART1 RX 空闲中断", "PA9 / PA10 · strcmp 指令分发"),
        ("GPIO 执行", "PB7 开锁 · PB0–PB2 三路指示灯"),
        ("PB8 状态 + 1 s 回传", "LOCK_STATE 帧上行，形成闭环"),
    ]),
]
for ci, (num, title, nodes) in enumerate(cols):
    x = M + ci * (col_w + col_gap)
    txt(s, x, 1.94, 0.36, 0.26, num, size=10.5, color=GOLD_L, font=NUM, bold=True)
    txt(s, x + 0.36, 1.91, col_w - 0.36, 0.3, title, size=12.8, color=CREAM, font=BODY, bold=True, spc=0.4)
    lineto(s, x, 2.28, x + col_w, 2.28, color=BORDER_D, lw=0.75)
    for ni, (nt, ns) in enumerate(nodes):
        ny = 2.40 + ni * 1.18
        shape(s, x, ny, col_w, 1.04, fill=CARD_D, line=BORDER_D, lw=0.75, rounded=0.10)
        shape(s, x + 0.22, ny + 0.235, 0.05, 0.05, fill=GOLD_L, kind=MSO_SHAPE.OVAL)
        txt(s, x + 0.36, ny + 0.15, col_w - 0.5, 0.3, nt, size=13, color=CREAM, font=BODY, bold=True)
        txt(s, x + 0.22, ny + 0.52, col_w - 0.4, 0.42, ns, size=9.4, color=MUTED_D, font=BODY, line=1.12)

# arrows between layers
for gi, lab in enumerate(["数据", "串口"]):
    gx = M + col_w + gi * (col_w + col_gap) + col_gap / 2.0
    shape(s, gx - 0.17, 3.82, 0.34, 0.28, fill=GOLD, kind=MSO_SHAPE.RIGHT_ARROW)
    txt(s, gx - 0.36, 4.15, 0.72, 0.24, lab, size=7.6, color=MUTED_D, font=BODY, align=PP_ALIGN.CENTER)

# bottom closed-loop strip
shape(s, M, 6.05, CW, 0.62, fill=CARD_D2, line=BORDER_D, lw=0.75, rounded=0.10)
txt(s, M + 0.22, 6.05, 0.7, 0.62, "闭环", size=10, color=GOLD_L, font=BODY, bold=True, anchor=MSO_ANCHOR.MIDDLE, spc=1.0)
steps = ["摄像头取帧", "人脸匹配", "串口 open", "PB7 开锁", "PB8 状态", "PC 更新"]
x = M + 0.95
widths = [1.02, 1.0, 1.02, 1.0, 1.0, 0.86]
for i, (st, w) in enumerate(zip(steps, widths)):
    txt(s, x, 6.05, w, 0.62, st, size=9.5, color=CREAM, font=BODY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, bold=(i in (2, 3)))
    x += w
    if i < len(steps) - 1:
        txt(s, x, 6.05, 0.3, 0.62, "→", size=10.5, color=GOLD_L, font=BODY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        x += 0.3
notes(s, "【发言人】成员 02（系统架构师）\n【时段】0:45–1:40（本页约 40 秒）｜P4\n\n【讲稿】\n系统分三层。感知层在 PC：摄像头每 25 毫秒采一帧，OpenCV 做人脸检测、模板录入和比对。控制层是 Qt 控制台：分数超过 0.70 且处于关锁状态，就通过串口发 open。链路是 115200、8N1。执行层是 STM32G030：串口空闲中断收到 open 后拉高 PB7 开锁，PB0 到 PB2 控制指示灯；PB8 读锁状态，主循环每秒回传。最下面这条就是完整闭环。\n\n【衔接】\n“先看执行层的硬件怎么分配引脚。”")

# ============================================================
# SLIDE 5 — HARDWARE
# ============================================================
s = new_slide(CREAM)
header(s, "04  /  硬件平台", "小芯片，刚好管住一把锁",
       "STM32G030C8T6 + G030 底板：算力留给 PC，实时控制留给 MCU。")
footer(s, 5)

# left dark spec card
lx, ly, lw_, lh = M, 1.95, 4.20, 4.75
shape(s, lx, ly, lw_, lh, fill=INK, rounded=0.14)
txt(s, lx + 0.30, ly + 0.27, 3.2, 0.24, "主控  /  MCU", size=8.5, color=GOLD_L, font=BODY, bold=True, spc=1.3)
rich(s, lx + 0.30, ly + 0.55, 3.6, 0.9, [P(
    R("64", size=54, color=CREAM, font=NUM, bold=True),
    R(" MHz", size=18, color=GOLD_L, font=NUM, bold=True),
)], base={"line": 0.95})
txt(s, lx + 0.30, ly + 1.45, 3.6, 0.36, "STM32G030C8T6", size=17, color=CREAM, font=BODY, bold=True, spc=0.4)
txt(s, lx + 0.30, ly + 1.82, 3.6, 0.26, "Cortex-M0+  ·  LQFP48", size=10.2, color=MUTED_D, font=BODY)
lineto(s, lx + 0.30, ly + 2.24, lx + lw_ - 0.30, ly + 2.24, color=BORDER_D, lw=0.75)
txt(s, lx + 0.30, ly + 2.40, 3.0, 0.22, "时钟链", size=8.3, color=GOLD_L, font=BODY, bold=True, spc=1.0)
rich(s, lx + 0.30, ly + 2.68, 3.65, 0.3, [P(
    R("HSI 16 MHz", size=10.5, color=CREAM, font=MONO),
    R("  →  PLL ×8 ÷2  →  ", size=10.0, color=MUTED_D, font=MONO),
    R("64 MHz", size=10.5, color=GOLD_L, font=MONO, bold=True),
)])
# tiny tags
tags = [("CubeMX 6.12.1", 1.22), ("HAL FW_G0 V1.6.0", 1.5), ("SWD 调试", 0.88)]
tx = lx + 0.30
for label, w in tags:
    shape(s, tx, ly + 3.18, w, 0.31, fill=CARD_D, line=BORDER_D, lw=0.6, rounded=0.15)
    txt(s, tx, ly + 3.18, w, 0.31, label, size=8.0, color=MUTED_D, font=BODY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tx += w + 0.08
txt(s, lx + 0.30, ly + 3.70, 3.6, 0.26, "G030 核心板  +  G030 底板", size=9.8, color=CREAM, font=BODY, bold=True)
txt(s, lx + 0.30, ly + 4.06, 3.55, 0.42, "让 MCU 专注确定性执行：\n开锁、亮灯、报状态。", size=10.0, color=MUTED_D, font=BODY, line=1.18)

# right pin table card
tx0, ty0, tw, th = 5.08, 1.95, 7.60, 4.75
shape(s, tx0, ty0, tw, th, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.12)
pad = 0.14
col_ws = [1.35, 1.42, 2.18, 2.37]
col_x = [tx0 + pad]
for w in col_ws[:-1]:
    col_x.append(col_x[-1] + w)
header_y = ty0 + 0.14
shape(s, tx0 + pad, header_y, sum(col_ws), 0.44, fill=INK, rounded=0.07)
heads = ["引脚", "方向 / 模式", "功能", "软件落点"]
for i, htxt in enumerate(heads):
    txt(s, col_x[i] + 0.12, header_y, col_ws[i] - 0.12, 0.44, htxt, size=9.3, color=CREAM, font=BODY, bold=True, anchor=MSO_ANCHOR.MIDDLE, spc=0.4)
rows = [
    ("PB0 · PB1 · PB2", "推挽输出", "3 路 LED 指示灯", 'led_open / led_close'),
    ("PB7", "推挽输出", "门锁执行 · 开锁", 'open → PB7=1 / flag=1 → PB7=0'),
    ("PB8", "上拉输入", "门锁状态反馈", '主循环读取 → LOCK_STATE 上报'),
    ("PA9 · PA10", "USART1 复用", "TX / RX · 115200 8N1", '空闲中断收令 / 主循环上报'),
    ("PA13 · PA14", "SWD 调试", "SWDIO / SWCLK", '下载 · 在线调试'),
]
row_y = header_y + 0.50
row_h = 0.70
for ri, (pin, mode, func, code) in enumerate(rows):
    yy = row_y + ri * row_h
    if ri % 2 == 0:
        shape(s, tx0 + pad, yy, sum(col_ws), row_h, fill="F5EFE2", rounded=0.05)
    txt(s, col_x[0] + 0.12, yy, col_ws[0] - 0.1, row_h, pin, size=9.6, color=PLUM, font=MONO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, col_x[1] + 0.11, yy, col_ws[1] - 0.12, row_h, mode, size=9.9, color=TEXT, font=BODY, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, col_x[2] + 0.11, yy, col_ws[2] - 0.12, row_h, func, size=10.2, color=TEXT, font=BODY, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, col_x[3] + 0.11, yy, col_ws[3] - 0.12, row_h, code, size=8.4, color=MUTED, font=MONO, anchor=MSO_ANCHOR.MIDDLE, line=1.02)
    if ri < len(rows) - 1:
        lineto(s, tx0 + pad, yy + row_h, tx0 + pad + sum(col_ws), yy + row_h, color=LINE_C, lw=0.55)
note_y = row_y + len(rows) * row_h + 0.10
txt(s, tx0 + 0.24, note_y, tw - 0.45, 0.46,
    "选型逻辑：Haar 检测需要图像缓存与较高算力，交给 PC；\nG030 以 KB 级 RAM 和 64 MHz 专注毫秒级 I/O。",
    size=9.0, color=MUTED, font=BODY, line=1.18)
notes(s, "【发言人】成员 03（硬件工程师）\n【时段】1:40–2:25（45 秒）｜P5\n\n【讲稿】\n硬件是 G030 核心板加底板。主控 STM32G030C8T6，Cortex-M0+ 内核，HSI 经 PLL 倍频到 64 兆。引脚分三组：PB0、PB1、PB2 推挽输出，驱动三路 LED；PB7 推挽输出，作为开锁执行信号；PB8 上拉输入，读回锁状态。通信走 USART1，PA9 发、PA10 收，115200、8N1，中断优先级 0；PA13、PA14 留作 SWD 下载调试。选 G030 的原因是资源刚好够用、成本低、HAL 库成熟，适合做执行端而不是算力端。\n\n【衔接】\n“引脚定了，固件怎么让它们动起来？”")

# ============================================================
# SLIDE 6 — FIRMWARE
# ============================================================
s = new_slide(CREAM)
header(s, "05  /  下位机固件", "中断收命令，主循环报状态",
       "前后台架构：串口空闲中断负责“快响应”，while(1) 负责“周期上报”。")
footer(s, 6)

# left init flow (dark)
lx, ly, lw_, lh = M, 1.95, 4.02, 4.75
shape(s, lx, ly, lw_, lh, fill=INK, rounded=0.14)
txt(s, lx + 0.26, ly + 0.24, 3.2, 0.24, "上电初始化", size=8.6, color=GOLD_L, font=BODY, bold=True, spc=1.2)
steps = [
    "HAL_Init()",
    "SystemClock_Config() · 64 MHz",
    "MX_GPIO_Init()",
    "MX_USART1_UART_Init()",
    "HAL_UARTEx_ReceiveToIdle_IT(buf, 32)",
    "while (1) · 主循环",
]
sy = ly + 0.62
step_h, step_gap = 0.54, 0.125
cx_line = lx + 0.40
lineto(s, cx_line, sy + 0.27, cx_line, sy + 5 * (step_h + step_gap) + 0.27, color=BORDER_D, lw=1.0)
for i, st in enumerate(steps):
    yy = sy + i * (step_h + step_gap)
    hi = i == 4
    if hi:
        shape(s, lx + 0.20, yy, lw_ - 0.40, step_h, fill=CARD_D, line=GOLD, lw=0.75, rounded=0.08)
        shape(s, cx_line - 0.135, yy + step_h / 2 - 0.135, 0.27, 0.27, fill=GOLD, kind=MSO_SHAPE.OVAL)
        txt(s, cx_line - 0.135, yy + step_h / 2 - 0.135, 0.27, 0.27, str(i + 1), size=8.2, color=INK, font=NUM, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    else:
        shape(s, cx_line - 0.125, yy + step_h / 2 - 0.125, 0.25, 0.25, fill=INK, line=GOLD_L if i == 5 else BORDER_D, lw=0.8, kind=MSO_SHAPE.OVAL)
        txt(s, cx_line - 0.125, yy + step_h / 2 - 0.125, 0.25, 0.25, str(i + 1), size=7.8, color=GOLD_L if i == 5 else MUTED_D, font=NUM, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    fs = 8.3 if i == 4 else 9.5
    txt(s, lx + 0.68, yy, lw_ - 0.84, step_h, st, size=fs, color=CREAM if i != 5 else GOLD_L, font=MONO, bold=(i in (4, 5)), anchor=MSO_ANCHOR.MIDDLE)
txt(s, lx + 0.26, ly + 4.45, lw_ - 0.5, 0.22, "中断只做轻量分发；周期动作交给主循环。", size=8.5, color=MUTED_D, font=BODY)

# right top card A
ax, ay, aw, ah = 4.92, 1.95, 7.76, 2.20
shape(s, ax, ay, aw, ah, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
txt(s, ax + 0.24, ay + 0.16, 3.5, 0.3, "A · 串口接收中断", size=13.2, color=INK, font=BODY, bold=True)
pill(s, ax + aw - 1.82, ay + 0.16, 1.58, 0.28, "事件驱动 · 快响应", fill=GOLD_BG, border=None, color=GOLD_D, size=8.2, bold=True)
txt(s, ax + 0.24, ay + 0.50, aw - 0.45, 0.24,
    "USART1_IRQHandler  →  HAL_UART_IRQHandler  →  HAL_UARTEx_RxEventCallback(huart, Size)",
    size=8.2, color=MUTED, font=MONO)
cmds = [
    ('"open"', "PB7 = 1", "开锁"),
    ('"led_open"', "PB0 | PB1 | PB2 = 1", "三路 LED 亮"),
    ('"led_close"', "PB0 | PB1 | PB2 = 0", "三路 LED 灭"),
]
for i, (cmd, act, desc) in enumerate(cmds):
    yy = ay + 0.84 + i * 0.34
    pill(s, ax + 0.24, yy, 1.08, 0.28, cmd, fill=LAV, border=None, color=PLUM, size=9.0, bold=True, font=MONO)
    txt(s, ax + 1.46, yy - 0.01, 1.65, 0.3, act, size=9.4, color=INK, font=MONO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, ax + 3.10, yy - 0.01, 2.2, 0.3, "· " + desc, size=9.4, color=MUTED, font=BODY, anchor=MSO_ANCHOR.MIDDLE)
txt(s, ax + 0.24, ay + 1.92, aw - 0.45, 0.22, "处理完：memset(buf, 0, 32) 并重新挂起 ReceiveToIdle_IT，持续监听。", size=8.6, color=MUTED, font=BODY)

# right bottom card B
bx, by, bw, bh = 4.92, 4.30, 7.76, 2.40
shape(s, bx, by, bw, bh, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
txt(s, bx + 0.24, by + 0.14, 3.0, 0.3, "B · 主循环", size=13.2, color=INK, font=BODY, bold=True)
pill(s, bx + bw - 2.02, by + 0.14, 1.78, 0.28, "1 s 周期 · 状态回传", fill=GOLD_BG, border=None, color=GOLD_D, size=8.2, bold=True)
code_lines = [
    "while (1) {",
    "  int flag = HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_8);",
    "  cmd.type = LOCK_STATE; cmd.lock_state = flag;",
    "  HAL_UART_Transmit(&huart1, (uint8_t*)&cmd, sizeof(cmd), 1000);",
    "  if (flag == 1) HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, 0);",
    "  HAL_Delay(1000);   // 每秒上报 + 状态复位",
    "}",
]
code_block(s, bx + 0.22, by + 0.52, bw - 0.44, 1.74, code_lines, size=9.1, line_pt=13.4, pad_x=0.2, pad_y=0.11)
notes(s, "【发言人】成员 04（嵌入式工程师）\n【时段】2:25–3:10（45 秒）｜P6\n\n【讲稿】\n下位机固件是典型的前后台：初始化后挂起串口空闲中断，主循环每秒读一次 PB8、组包上报。中断里按字符串分发三条下行命令：open 拉高 PB7；led_open 和 led_close 控制 PB0 到 PB2 三盏灯；处理完清空缓冲、重新挂接收。主循环里如果读到 PB8 为 1，会把 PB7 拉低，实现状态复位。也就是说，串口中断负责快响应，主循环负责周期上报。\n\n【衔接】\n“下位机听懂了，上位机是怎么发号施令的？”")

# ============================================================
# SLIDE 7 — HOST / QT / SERIAL
# ============================================================
s = new_slide(CREAM)
header(s, "06  /  上位机总控", "两个事件源，让摄像头和串口同时在线",
       "QCoreApplication 事件循环：25 ms 定时器负责“看”，readyRead 信号负责“听”。")
footer(s, 7)

# left event loop card
lx, ly, lw_, lh = M, 1.95, 4.98, 4.75
shape(s, lx, ly, lw_, lh, fill=INK, rounded=0.14)
txt(s, lx + 0.26, ly + 0.22, 3.2, 0.24, "Qt 事件循环  /  EVENT LOOP", size=8.4, color=GOLD_L, font=BODY, bold=True, spc=1.1)
pill(s, lx + 1.24, ly + 0.58, 2.50, 0.36, "QCoreApplication::exec()", fill=CARD_D, border=BORDER_D, color=CREAM, size=8.8, bold=False, font=MONO)
# arrows down to lanes
lineto(s, lx + 1.49, ly + 0.94, lx + 1.49, ly + 1.18, color=GOLD, lw=0.9, arrow=True)
lineto(s, lx + 3.49, ly + 0.94, lx + 3.49, ly + 1.18, color=GOLD, lw=0.9, arrow=True)
lane_w = (lw_ - 3 * 0.22) / 2.0
lanes = [
    ("QTimer · 25 ms", "globalSlot()", ["cap.read → cvtColor 灰度", "detectMultiScale → 画框", "imshow + waitKey(1)", "E 录入 · Q 退出"], "≈ 40 次/秒的检测节拍"),
    ("QSerialPort", "readyRead → serialSlot()", ["可读字节 ≥ 16 B", "read 16 B → cmd_t", "switch(cmd.type)", "更新 state / 打印"], "来数据才触发，不占轮询"),
]
for i, (tag, fn, items, foot) in enumerate(lanes):
    x = lx + 0.22 + i * (lane_w + 0.22)
    y = ly + 1.18
    shape(s, x, y, lane_w, 2.96, fill=CARD_D, line=BORDER_D, lw=0.75, rounded=0.10)
    txt(s, x + 0.16, y + 0.14, lane_w - 0.25, 0.22, tag, size=8.4, color=GOLD_L, font=MONO, bold=True)
    txt(s, x + 0.16, y + 0.42, lane_w - 0.25, 0.3, fn, size=10.8, color=CREAM, font=BODY, bold=True)
    lineto(s, x + 0.16, y + 0.82, x + lane_w - 0.16, y + 0.82, color=BORDER_D, lw=0.6)
    paras = []
    for it in items:
        paras.append(P(R("· ", size=9.5, color=GOLD_L, font=BODY, bold=True), R(it, size=8.8, color=MUTED_D, font=MONO), line=1.15, after=5))
    rich(s, x + 0.16, y + 0.94, lane_w - 0.22, 1.5, paras)
    lineto(s, x + 0.16, y + 2.36, x + lane_w - 0.16, y + 2.36, color=BORDER_D, lw=0.6)
    txt(s, x + 0.16, y + 2.47, lane_w - 0.22, 0.24, foot, size=7.8, color=GOLD_L, font=BODY)
txt(s, lx + 0.24, ly + 4.30, lw_ - 0.45, 0.26, "两个事件源共享同一线程，由事件循环串行调度，避免读写冲突。", size=8.5, color=MUTED_D, font=BODY)

# right serial config chips
rx, rw = 5.90, 6.78
configs = [("COM6", 0.92, MONO), ("115200", 1.02, NUM), ("8 数据位", 1.06, BODY), ("1 停止位", 1.06, BODY), ("无校验", 0.92, BODY), ("无流控", 0.92, BODY)]
cx = rx
for label, w, fnt in configs:
    shape(s, cx, 1.95, w, 0.38, fill=LAV, line=LAV_LINE, lw=0.6, rounded=0.19)
    txt(s, cx, 1.95, w, 0.38, label, size=8.8, color=PLUM, font=fnt, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += w + 0.105

# protocol card
px, py, pw, ph = rx, 2.50, rw, 2.06
shape(s, px, py, pw, ph, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
txt(s, px + 0.22, py + 0.14, 3.0, 0.28, "通信协议", size=12.2, color=INK, font=BODY, bold=True)
txt(s, px + pw - 2.65, py + 0.17, 2.45, 0.22, "二进制上行  ·  ASCII 下行", size=8.4, color=MUTED, font=BODY, align=PP_ALIGN.RIGHT)
lineto(s, px + 4.05, py + 0.55, px + 4.05, py + ph - 0.16, color=LINE_C, lw=0.6)
# uplink
txt(s, px + 0.22, py + 0.52, 3.6, 0.22, "上行  cmd_t（MCU → PC）", size=8.2, color=GOLD_D, font=BODY, bold=True, spc=0.6)
# type takes two lines so it never crowds the divider
rich(s, px + 0.22, py + 0.78, 3.75, 0.4, [
    P(R("type", size=8.5, color=PLUM, font=MONO, bold=True), R("  0 LOCK_STATE · 1 TEMP_VAL", size=8.3, color=MUTED, font=BODY)),
    P(R("        2 HUMP_VAL · 3 CAP_CTL", size=8.3, color=MUTED, font=BODY)),
], base={"line": 1.05})
fields = [
    ("lock_state", "0 关锁 / 1 开锁", MUTED),
    ("temp", "温度值（当前固件未上报）", "948BA6"),
    ("hump", "湿度值（协议预留）", "948BA6"),
]
for i, (fname, fdesc, col) in enumerate(fields):
    yy = py + 1.20 + i * 0.22
    rich(s, px + 0.22, yy, 3.75, 0.22, [P(
        R(fname, size=8.5, color=PLUM, font=MONO, bold=True),
        R("  " + fdesc, size=8.3, color=col, font=BODY),
    )])
# downlink
txt(s, px + 4.25, py + 0.52, 2.3, 0.22, "下行（PC → MCU）", size=8.2, color=GOLD_D, font=BODY, bold=True, spc=0.6)
txt(s, px + 4.25, py + 0.82, 2.3, 0.38, '"open"', size=20, color=PLUM, font=MONO, bold=True)
txt(s, px + 4.25, py + 1.25, 2.35, 0.22, "4 B ASCII · 识别通过即发", size=8.5, color=TEXT, font=BODY, bold=True)
txt(s, px + 4.25, py + 1.52, 2.35, 0.4, "STM32 另支持 led_open /\nled_close 控制指示灯", size=8.0, color=MUTED, font=BODY, line=1.12)

# state machine card
sx, sy, sw_, sh_ = rx, 4.70, rw, 2.00
shape(s, sx, sy, sw_, sh_, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
txt(s, sx + 0.22, sy + 0.13, 4.5, 0.28, "防重复开锁状态机", size=12.2, color=INK, font=BODY, bold=True)
txt(s, sx + sw_ - 3.10, sy + 0.17, 2.9, 0.22, "发令即置位，收到回报才复位", size=8.3, color=MUTED, font=BODY, align=PP_ALIGN.RIGHT)
pills = [("state = 0 · 关锁", LAV, LAV_LINE, PLUM, 1.42), ("发 open · state = 1", INK, None, CREAM, 1.52), ("state 复位 0", LAV, LAV_LINE, PLUM, 1.22)]
pxs = [sx + 0.22, sx + 2.35, sx + 4.55]
for (lab, fillc, bordc, colc, w), xx in zip(pills, pxs):
    pill(s, xx, sy + 0.64, w, 0.42, lab, fill=fillc, border=bordc, color=colc, size=9.2, bold=True, font=MONO if "state" in lab else BODY)
# arrows + labels
for i, (x1, x2, lab) in enumerate([(pxs[0] + 1.42, pxs[1], "score > 0.70"), (pxs[1] + 1.52, pxs[2], "lock_state == 0")]):
    lineto(s, x1 + 0.06, sy + 0.85, x2 - 0.05, sy + 0.85, color=GOLD_D, lw=1.1, arrow=True)
    txt(s, x1 - 0.22, sy + 1.10, x2 - x1 + 0.44, 0.22, lab, size=7.6, color=MUTED, font=MONO, align=PP_ALIGN.CENTER)
txt(s, sx + 0.22, sy + 1.52, sw_ - 0.44, 0.32, "只有收到下位机 lock_state = 0，才允许下一次识别开锁，避免串口重复发送。", size=8.8, color=MUTED, font=BODY)
notes(s, "【发言人】成员 05（上位机工程师）\n【时段】3:10–3:55（45 秒）｜P7\n\n【讲稿】\n上位机是 Qt 控制台程序，只依赖 core 和 serialport 两个模块。它跑两个事件源：QTimer 每 25 毫秒触发 globalSlot，做采图、检测、显示和按键处理；QSerialPort 的 readyRead 触发 serialSlot，解析下位机上报。串口固定 COM6、115200、8 位数据、1 位停止、无校验。识别通过后 write 发 4 字节 open，并把本地 state 置 1；只有下位机回报 lock_state 为 0，state 才复位，避免重复开锁。上行协议是按结构体直接收发的，字节对齐的问题下一页复盘会讲。\n\n【衔接】\n“score 是怎么算出来的？交给算法负责人。”")

# ============================================================
# SLIDE 8 — VISION ALGORITHM
# ============================================================
s = new_slide(CREAM)
header(s, "07  /  视觉算法", "五步，把一张脸变成 0.70 以上的分数",
       "轻量模板法：Haar 管“找到脸”，直方图均衡管“抗光照”，余弦相似度管“像不像”。")
footer(s, 8)

steps = [
    ("01", "采集", "VideoCapture(0)", "cap.read(src) · 25 ms 定时"),
    ("02", "灰度", "cvtColor(→ GRAY)", "BGR 三通道转单通道灰度"),
    ("03", "检测", "detectMultiScale()", "Haar alt2 级联 · 多脸检测"),
    ("04", "对齐", "100×100 + equalizeHist", "最大人脸 · 直方图均衡"),
    ("05", "比对", "compareFace(a, b)", "去均值余弦相似度 · > 0.70"),
]
gap = 0.24
bw_ = (CW - 4 * gap) / 5.0
by_ = 1.93
bh_ = 1.68
for i, (num, name, code, sub) in enumerate(steps):
    x = M + i * (bw_ + gap)
    last = i == 4
    shape(s, x, by_, bw_, bh_, fill=INK if last else PAPER, line=None if last else LINE_C, lw=0.75, rounded=0.11)
    txt(s, x + 0.18, by_ + 0.12, 0.5, 0.22, num, size=9.5, color=GOLD_L if last else GOLD_D, font=NUM, bold=True, spc=0.8)
    txt(s, x + 0.18, by_ + 0.36, bw_ - 0.3, 0.32, name, size=14.5, color=CREAM if last else INK, font=BODY, bold=True)
    txt(s, x + 0.18, by_ + 0.82, bw_ - 0.3, 0.26, code, size=8.6, color=GOLD_L if last else PLUM, font=MONO, bold=True)
    txt(s, x + 0.18, by_ + 1.17, bw_ - 0.3, 0.36, sub, size=8.6, color=MUTED_D if last else MUTED, font=BODY, line=1.1)
    if not last:
        shape(s, x + bw_ + gap / 2 - 0.09, by_ + bh_ / 2 - 0.12, 0.18, 0.24, fill=GOLD, kind=MSO_SHAPE.CHEVRON)

# formula card
fx, fy, fw, fh = M, 3.82, 7.08, 1.32
shape(s, fx, fy, fw, fh, fill=INK, rounded=0.12)
txt(s, fx + 0.24, fy + 0.13, 4.0, 0.22, "相似度怎么算  /  COSINE SIMILARITY", size=8.2, color=GOLD_L, font=BODY, bold=True, spc=1.1)
rich(s, fx + 0.24, fy + 0.39, fw - 0.45, 0.26, [P(
    R("a′ = a − mean(a)      b′ = b − mean(b)", size=9.8, color=MUTED_D, font=MONO),
)])
rich(s, fx + 0.24, fy + 0.64, fw - 0.45, 0.38, [P(
    R("score = (a′ · b′) / ( ‖a′‖₂ · ‖b′‖₂ )", size=15.5, color=GOLD_L, font=MONO, bold=True),
)])
txt(s, fx + 0.24, fy + 1.04, fw - 0.45, 0.22, "s ∈ [-1, 1]，越大越像 · 阈值 0.70 为经验值，可按现场光照与误识率调整", size=8.3, color=MUTED_D, font=BODY)

# two mode cards
my, mh = 5.27, 1.43
mw = (7.08 - 0.14) / 2.0
mode1 = [
    ("录入模式", "按 E", [
        "最大人脸 → 100×100 → equalizeHist",
        "g_faceTemplate 驻留内存",
        "saveTemplate() → face_model.yml；重启自动加载",
    ]),
    ("识别模式", "自动", [
        "已有模板 + 检测到人脸 + state == 0",
        "取最大人脸 → compareFace(cur, tmpl)",
        "score > 0.70 → 打印 face matched · 发送 open",
    ]),
]
for i, (title, tag, lines) in enumerate(mode1):
    x = M + i * (mw + 0.14)
    shape(s, x, my, mw, mh, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
    txt(s, x + 0.18, my + 0.12, 1.4, 0.26, title, size=11.2, color=INK, font=BODY, bold=True)
    pill(s, x + mw - 0.86, my + 0.13, 0.68, 0.24, tag, fill=GOLD_BG, border=None, color=GOLD_D, size=7.8, bold=True)
    paras = []
    for j, ln in enumerate(lines):
        paras.append(P(R("· ", size=8.6, color=GOLD_D, font=BODY, bold=True), R(ln, size=8.5, color=TEXT if j < 2 else PLUM, font=BODY, bold=(j == 2)), line=1.1, after=2))
    rich(s, x + 0.18, my + 0.46, mw - 0.3, 0.92, paras)

# right why card
wx, wy, ww, wh_ = 7.90, 3.82, 4.78, 2.88
shape(s, wx, wy, ww, wh_, fill=LAV, line=LAV_LINE, lw=0.75, rounded=0.12)
txt(s, wx + 0.25, wy + 0.16, ww - 0.4, 0.3, "为什么选这套轻量方案", size=12.2, color=PLUM, font=BODY, bold=True)
whys = [
    ("零训练", "不需要数据集和 GPU，规则清晰、可复现。"),
    ("CPU 可跑", "Haar 级联 + 小模板，普通 PC 即可实时。"),
    ("可解释", "分数、阈值、最大人脸策略，出错可定位。"),
    ("可持久化", "模板写入 face_model.yml，重启自动加载。"),
]
for i, (k, v) in enumerate(whys):
    yy = wy + 0.57 + i * 0.47
    shape(s, wx + 0.26, yy + 0.08, 0.055, 0.055, fill=GOLD_D, kind=MSO_SHAPE.OVAL)
    rich(s, wx + 0.42, yy, ww - 0.62, 0.44, [P(
        R(k, size=9.2, color=PLUM, font=BODY, bold=True),
        R("  " + v, size=9.0, color=TEXT, font=BODY),
    )], base={"line": 1.08})
txt(s, wx + 0.25, wy + 2.52, ww - 0.45, 0.22, "方法定位：轻量模板匹配，不是深度学习", size=8.3, color=PLUM, font=BODY, italic=True)
notes(s, "【发言人】成员 06（视觉算法工程师）\n【时段】3:55–4:50（55 秒）｜P8\n\n【讲稿】\n视觉链路五步：采集、灰度、Haar 检测、对齐、比对。摄像头取帧后转灰度，用 OpenCV 自带的 haarcascade_frontalface_alt2 检测人脸；按 E 录入时取面积最大的人脸，裁剪、缩放到 100×100，再做直方图均衡，增强光照鲁棒性，模板存进内存，也写到 face_model.yml，重启自动加载。识别时同样提特征，和模板做去均值后的余弦相似度，公式在屏幕上；分数大于 0.70 并且当前关锁，就发 open。说明一点：我们用的是轻量模板匹配，不是深度学习，所以可解释、零训练，但对大角度和光照变化敏感，阈值也需要现场调。\n\n【衔接】\n“这套链路联调时，我们踩到了一个很典型的坑。”")

# ============================================================
# SLIDE 9 — TEST & RETROSPECTIVE
# ============================================================
s = new_slide(CREAM)
header(s, "08  /  联调与复盘", "先搭通链路，再揪出那 4 个字节",
       "按 4 个检查点验收；最值得讲的一个问题，是上下位机结构体没对齐。")
footer(s, 9)

checks = [
    ("CHECK 01", "串口握手", "上电后每 1 s 收到 1 帧 LOCK_STATE；printf 打印 open / close。"),
    ("CHECK 02", "人脸录入", "正脸按 E 打印 enroll success；生成 face_model.yml，重启自动加载。"),
    ("CHECK 03", "识别开锁", "分数 > 0.70 且 state == 0：打印 face matched 并发送 open，PB7 拉高。"),
    ("CHECK 04", "状态回环", "PB8 变化后 PB7 复位；上位机按 LOCK_STATE 打印 open / close。"),
]
cw4 = (CW - 3 * 0.15) / 4.0
for i, (tag, title, crit) in enumerate(checks):
    x = M + i * (cw4 + 0.15)
    y = 1.93
    shape(s, x, y, cw4, 1.55, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.11)
    txt(s, x + 0.18, y + 0.13, 1.5, 0.2, tag, size=8.0, color=GOLD_D, font=NUM, bold=True, spc=1.1)
    shape(s, x + cw4 - 0.46, y + 0.17, 0.26, 0.26, fill=GOLD_BG, kind=MSO_SHAPE.OVAL)
    txt(s, x + cw4 - 0.46, y + 0.17, 0.26, 0.26, str(i + 1), size=8.0, color=GOLD_D, font=NUM, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, x + 0.18, y + 0.38, cw4 - 0.3, 0.28, title, size=13.0, color=INK, font=BODY, bold=True)
    txt(s, x + 0.18, y + 0.76, cw4 - 0.33, 0.7, crit, size=8.9, color=MUTED, font=BODY, line=1.14)

# bottom left: issue card
ix, iy, iw, ih = M, 3.68, 6.95, 3.02
shape(s, ix, iy, iw, ih, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.12)
txt(s, ix + 0.22, iy + 0.14, 5.5, 0.28, "关键复盘：12 B 的帧，16 B 的读法", size=13.2, color=INK, font=BODY, bold=True)
pill(s, ix + iw - 0.94, iy + 0.15, 0.72, 0.26, "P0 · 必修", fill=RED_BG, border=None, color=RED, size=7.8, bold=True)
# packet bars
bar_x, blk_w = ix + 1.05, 1.12
rows_pkt = [("STM32 发", 3, False, "= 12 B"), ("Qt 端读", 4, True, "= 16 B")]
for ri, (lab, n, has_hump, total_lab) in enumerate(rows_pkt):
    yy = iy + 0.54 + ri * 0.38
    txt(s, ix + 0.22, yy, 0.8, 0.28, lab, size=8.5, color=TEXT, font=BODY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    blocks = ["type 4B", "lock_state 4B", "temp 4B", "hump 4B"] if has_hump else ["type 4B", "lock_state 4B", "temp 4B"]
    for bi, bt in enumerate(blocks):
        bx = bar_x + bi * blk_w
        hump = (bi == 3)
        shape(s, bx, yy, blk_w, 0.28, fill=RED_BG if hump else (LAV if not has_hump else "F2ECDE"),
              line=RED if hump else (LAV_LINE if not has_hump else LINE_C), lw=0.65, rounded=0.04,
              dash=MSO_LINE_DASH_STYLE.DASH if hump else None)
        txt(s, bx, yy, blk_w, 0.28, bt, size=8.0, color=RED if hump else (PLUM if not has_hump else TEXT), font=MONO, bold=hump, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, bar_x + n * blk_w + 0.08, yy, 1.35, 0.28, total_lab + ("（多 4 B）" if has_hump else ""), size=8.3, color=RED if has_hump else PLUM, font=BODY, bold=True, anchor=MSO_ANCHOR.MIDDLE)

txt(s, ix + 0.22, iy + 1.34, iw - 0.44, 0.5,
    "发送端每秒 12 B；接收端 bytesAvailable ≥ 16 才读 → 每读一次残留 +4 B，\n第 2 次读取起 type / lock_state 错位，锁状态被读成“垃圾值”。",
    size=8.8, color=TEXT, font=BODY, line=1.16)
# fix band
shape(s, ix + 0.22, iy + 1.94, iw - 0.44, 0.52, fill="F3E8D0", line=None, rounded=0.08)
rich(s, ix + 0.36, iy + 1.94, iw - 0.7, 0.52, [P(
    R("修复  ", size=9.0, color=RED, font=BODY, bold=True),
    R("共用协议头 · 固定 16 B 布局（补齐字段）· 加帧头 / 长度 / 校验", size=9.6, color=PLUM, font=BODY, bold=True),
)], anchor=MSO_ANCHOR.MIDDLE)
txt(s, ix + 0.22, iy + 2.58, iw - 0.44, 0.24, "回归口径：连续 60 s 接收无错位、无丢帧，锁状态与 PB8 实测一致。", size=8.5, color=MUTED, font=BODY)

# bottom right: limits card
ux, uy, uw, uh = 7.76, 3.68, 4.92, 3.02
shape(s, ux, uy, uw, uh, fill=PAPER, line=LINE_C, lw=0.75, rounded=0.12)
txt(s, ux + 0.22, uy + 0.14, 3.5, 0.28, "边界与待修复", size=13.2, color=INK, font=BODY, bold=True)
limits = [
    ("识别边界", "Haar 对光照、侧脸、遮挡敏感；单模板、无活体检测。"),
    ("阈值标定", "0.70 是经验值，需按现场样本调，不是通用常数。"),
    ("硬编码", "COM6、摄像头 0、OpenCV 与模型路径都写在代码里。"),
    ("交互形态", "命令行 + OpenCV 窗口，按 E 录入、Q 退出，暂无 GUI。"),
]
for i, (k, v) in enumerate(limits):
    yy = uy + 0.56 + i * 0.58
    shape(s, ux + 0.24, yy + 0.07, 0.06, 0.06, fill=GOLD_D, kind=MSO_SHAPE.OVAL)
    rich(s, ux + 0.40, yy, uw - 0.6, 0.54, [P(
        R(k + "  ", size=9.0, color=PLUM, font=BODY, bold=True),
        R(v, size=8.8, color=TEXT, font=BODY),
    )], base={"line": 1.12})
notes(s, "【发言人】成员 07（测试工程师）\n【时段】4:50–5:35（45 秒）｜P9\n\n【讲稿】\n联调按四个检查点走：串口一秒一包、按 E 能录入并落盘、分数过阈值能打印 open、锁状态能回传。过程中最有价值的发现，是协议结构体不一致：STM32 的 cmd_t 是两个 int 加一个 float，共 12 字节；Qt 端多了一个 hump，按 16 字节读。发送端每秒发 12 字节，接收端凑够 16 才读，缓冲每帧多出 4 字节，从第二次读取起字段就错位了。修复方案是共用头文件、固定 16 字节布局，再加帧头和校验。其他边界问题——单模板、硬编码、无活体检测——都列在右边。\n\n【衔接】\n“最后请文档与汇报负责人做总结。”")

# ============================================================
# SLIDE 10 — SUMMARY & OUTLOOK
# ============================================================
s = new_slide(INK)
header(s, "09  /  总结与展望", "已经搭好的，和接下来要补的",
       "一个端到端原型，一份清楚的问题清单。", dark=True)
footer(s, 10, dark=True)

lx = M
txt(s, lx, 1.92, 4.0, 0.24, "阶段成果  /  BUILT", size=8.5, color=GOLD_L, font=BODY, bold=True, spc=1.2)
done = [
    ("01", "端到端原型", "人脸匹配 → 串口 open → PB7 开锁 → PB8 回传 → PC 更新；\n主链路已搭好，协议修复后稳定闭环。"),
    ("02", "分层解耦", "PC 负责视觉、Qt 负责调度、MCU 负责实时执行；模块边界清晰，问题可定位。"),
    ("03", "可解释算法", "Haar + 100×100 模板 + 余弦相似度：零训练、可调阈值、模板落盘可恢复。"),
]
dy = 2.34
for num, title, desc in done:
    txt(s, lx, dy + 0.02, 0.55, 0.34, num, size=17, color=GOLD_L, font=NUM, bold=True)
    txt(s, lx + 0.62, dy - 0.03, 4.9, 0.3, title, size=15.0, color=CREAM, font=SERIF, bold=True)
    txt(s, lx + 0.62, dy + 0.33, 4.88, 0.58, desc, size=9.6, color=MUTED_D, font=BODY, line=1.18)
    dy += 1.16
# stat chips
stats = [("25 ms", "采样周期", 1.18), ("1 s", "上报周期", 1.02), ("0.70", "相似度阈值", 1.25), ("115200", "串口波特率", 1.32)]
sx = lx
for big, small, w in stats:
    shape(s, sx, 5.93, w, 0.55, fill=CARD_D, line=BORDER_D, lw=0.7, rounded=0.09)
    rich(s, sx + 0.12, 5.93, w - 0.18, 0.55, [P(
        R(big, size=12.5, color=GOLD_L, font=NUM, bold=True),
        R("  " + small, size=7.8, color=MUTED_D, font=BODY),
    )], anchor=MSO_ANCHOR.MIDDLE)
    sx += w + 0.1

# right roadmap
rx, rw = 6.72, 5.96
txt(s, rx, 1.92, 4.0, 0.24, "下一步  /  ROADMAP", size=8.5, color=GOLD_L, font=BODY, bold=True, spc=1.2)
road = [
    ("P0", RED, "协议修复", "共用头文件 · 固定 16 B 布局 · 帧头 / 长度 / 校验 · 补齐回归测试"),
    ("P1", GOLD_D, "算法升级", "LBPH / 轻量 CNN · 多模板注册 · 活体检测（防照片与视频）"),
    ("P1", GOLD_D, "工程化", "GUI 配置串口 / 阈值 / 模型路径 · 断线重连 · 运行日志"),
    ("P2", PLUM, "产品化", "断电常闭 · 应急开锁 · 防拆与远程告警 · 多用户管理"),
]
ry = 2.33
for pri, pcol, title, desc in road:
    shape(s, rx, ry, rw, 0.95, fill=CARD_D2, line=BORDER_D, lw=0.7, rounded=0.10)
    shape(s, rx + 0.14, ry + 0.14, 0.62, 0.67, fill=pcol, rounded=0.08)
    txt(s, rx + 0.14, ry + 0.14, 0.62, 0.67, pri, size=12.5, color="FFFFFF", font=NUM, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, rx + 0.94, ry + 0.13, rw - 1.1, 0.28, title, size=12.8, color=CREAM, font=BODY, bold=True)
    txt(s, rx + 0.94, ry + 0.49, rw - 1.1, 0.28, desc, size=8.9, color=MUTED_D, font=BODY)
    ry += 1.07
txt(s, rx, 6.64, rw, 0.24, "近期先做 P0：一个协议头，两端共用，先把“读对”做扎实。", size=8.8, color=GOLD_L, font=BODY)
notes(s, "【发言人】成员 08（文档与汇报）\n【时段】5:35–6:10（35 秒）｜P10–P11\n\n【讲稿】\n最后总结三点：第一，搭建了从人脸识别到开锁再到状态回传的端到端原型；第二，PC 视觉、Qt 调度、MCU 执行，分层清晰；第三，算法轻量、可解释、模板可持久化。下一步四件事：先修协议并做回归；再升级算法，加入多模板和活体检测；然后工程化，把串口、阈值、模型路径做成可配置；最后补上断电常闭和应急开锁。\n\n【衔接】\n“学功夫，练武术，deepsleep好舒服。峰学蔚来，感谢聆听！”（翻到 P11，全员站定）")

# ============================================================
# SLIDE 11 — CLOSING
# ============================================================
s = new_slide(INK)
ring(s, 2.80, 3.60, 4.45, "3A285D", 0.75)
ring(s, 2.80, 3.60, 4.08, "765826", 0.9)
s.shapes.add_picture(LOGO, Inches(0.90), Inches(1.75), Inches(3.80), Inches(3.80))
txt(s, 0.80, 5.78, 4.0, 0.24, "峰学蔚来 · 队徽「铁汉柔情 2026」", size=8.5, color="A99CC2", font=BODY, align=PP_ALIGN.CENTER)

rx = 5.42
lineto(s, rx, 1.53, rx + 0.42, 1.53, color=GOLD, lw=1.5)
txt(s, rx + 0.56, 1.41, 5.5, 0.26, "峰学蔚来  ·  一眼通行", size=10.5, color=GOLD_L, font=BODY, bold=True, spc=1.4)
txt(s, rx, 1.80, 7.0, 0.95, "感谢聆听", size=46, color=CREAM, font=SERIF, bold=True, spc=1.5)
txt(s, rx + 0.04, 2.78, 6.8, 0.36, "请各位老师批评指正", size=17.5, color=MUTED_D, font=BODY)
lineto(s, rx + 0.04, 3.42, rx + 1.0, 3.42, color=GOLD, lw=1.4)
rich(s, rx + 0.04, 3.66, 7.3, 0.42, [P(
    R("学功夫，练武术，", size=21, color=CREAM, font=SERIF, bold=True),
    R("deepsleep", size=21, color=GOLD_L, font=MONO, bold=True),
    R("好舒服", size=21, color=CREAM, font=SERIF, bold=True),
)])
txt(s, rx + 0.04, 4.28, 7.0, 0.26, "8 人接力  ·  目标 06:10 完成  ·  预留 50 s 余量", size=9.5, color="A99CC2", font=BODY)
# stack tags
tags = [("STM32G030", 1.28), ("OpenCV 3.4", 1.22), ("Qt 5.4", 0.9), ("UART 115200", 1.42)]
tx = rx + 0.04
for label, w in tags:
    shape(s, tx, 4.90, w, 0.36, fill="251344", line="4A346D", lw=0.75, rounded=0.18)
    txt(s, tx, 4.90, w, 0.36, label, size=9.0, color=GOLD_L, font=BODY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tx += w + 0.12
rich(s, rx + 0.04, 5.62, 7.0, 0.62, [P(
    R("Q & A", size=30, color=GOLD_L, font=NUM, bold=True),
    R("     欢迎各位老师提问", size=12.5, color=MUTED_D, font=BODY),
)], anchor=MSO_ANCHOR.MIDDLE)
footer(s, 11, dark=True)
notes(s, "【发言人】成员 08（文档与汇报）｜全员\n【时段】6:10 完成，之后进入提问（余量 50 s 至 7:00）｜P11\n\n【动作】\n成员 08 说完口号后翻到本页，8 位成员一起站定，向老师鞠躬致谢。\n\n【可能被问到的问题，提前分工】\n1. 为什么不用深度学习？→ 成员 06：原型目标是零训练、CPU 可跑、可解释；局限已列在 P8/P9。\n2. 12 B 和 16 B 具体怎么错位？→ 成员 07：每秒 12 B，够 16 B 才读，残留 4 B 累积，第 2 次起字段错位；修复是共用头文件 + 固定 16 B。\n3. 为什么人脸跑在 PC 不跑在 MCU？→ 成员 03：G030 是 Cortex-M0+、KB 级 RAM，无摄像头/图像算力，定位是实时执行端。\n4. 照片能不能开门？→ 成员 06：当前没有活体检测，这是已知边界，路线图 P1。\n5. 门锁状态怎么保证一致？→ 成员 04/05：PB8 读回，1 s 上报 LOCK_STATE；发令时 state 置 1，回报 0 才复位。")

# ---------------- properties & save ----------------
cp = prs.core_properties
cp.title = "一眼通行 · 基于 STM32G030 与 OpenCV 的智能门禁系统 答辩"
cp.author = "峰学蔚来"
cp.subject = "课程项目答辩 PPT（8 人 · 7 分钟）"
cp.keywords = "STM32G030; OpenCV; Qt; 人脸识别; 智能门禁; 峰学蔚来"
cp.comments = "答辩人数 8 人，目标用时 6:10，预留 50 s 至 7:00。封面队徽来自同目录 队徽.jpg。"

prs.save(OUT)
print("saved:", OUT)
print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
