"""把综述 Markdown 转成 Word（python-docx），并按中文论文常用排版规范落版。

排版预设（详见 `.qoder/skills/litreview-word-format/SKILL.md`）：
  正文：宋体 / Times New Roman，小四（12pt），1.5 倍行距，段前段后 0，首行缩进 2 字符，两端对齐
  一级标题：黑体，二号（22pt），居中，段前 0、段后 18pt，单倍行距
  二级标题：黑体，三号（16pt），左对齐，段前 24pt、段后 18pt
  三级标题：黑体，四号（14pt），段前 18pt、段后 12pt
  四级标题：黑体，小四（12pt），段前 12pt、段后 6pt
  参考文献：宋体，五号（10.5pt），悬挂缩进 2 字符，单倍行距
  图表题注：宋体，五号，居中；表内文字五号
  页边距：上下 2.54cm，左右 3.17cm；页脚居中页码，小五（9pt）

只支持本报告用到的子集：#/##/###/#### 标题、正文段、无序列表、清单、表格、
```代码块```、> 引用、**加粗**、<sup>/<sub>、图片。
"""

import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- 排版预设（改这里即可换模板）----
BODY_CJK = "宋体"
BODY_LATIN = "Times New Roman"
HEAD_CJK = "黑体"
BODY_SIZE = 12.0          # 小四
REF_SIZE = 10.5           # 五号
TAB_SIZE = 10.5           # 五号
CAP_SIZE = 10.5           # 五号
NOTE_SIZE = 9.0           # 小五
LINE = 1.5                # 正文 1.5 倍行距
FIRST_INDENT = BODY_SIZE * 2   # 首行缩进 2 字符
REF_INDENT = REF_SIZE * 2      # 参考文献悬挂缩进 2 字符
HEAD_SIZES = {1: 22.0, 2: 16.0, 3: 14.0, 4: 12.0}          # 二号/三号/四号/小四
HEAD_SPACE = {1: (0, 18), 2: (24, 18), 3: (18, 12), 4: (12, 6)}


def set_font(run, size=None, bold=None, mono=False, color=None, cjk=BODY_CJK, latin=BODY_LATIN):
    f = run.font
    f.name = "Consolas" if mono else latin
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if color:
        f.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), "Consolas" if mono else latin)
    rfonts.set(qn("w:hAnsi"), "Consolas" if mono else latin)
    rfonts.set(qn("w:eastAsia"), cjk)


def add_rich(par, text, size=BODY_SIZE, mono=False, color=None, cjk=BODY_CJK, latin=BODY_LATIN):
    """处理 **加粗**、`行内代码`、<sub>下标</sub>、<sup>上标</sup>。"""
    for seg in re.split(r"(<sub>.+?</sub>|<sup>.+?</sup>|\*\*.+?\*\*|`[^`]+`)", text):
        if not seg:
            continue
        if seg.startswith("<sub>") and seg.endswith("</sub>"):
            r = par.add_run(seg[5:-6])
            set_font(r, size - 1.0, color=color, cjk=cjk, latin=latin)
            r.font.subscript = True
        elif seg.startswith("<sup>") and seg.endswith("</sup>"):
            r = par.add_run(seg[5:-6])
            set_font(r, size - 1.0, color=color, cjk=cjk, latin=latin)
            r.font.superscript = True
        elif seg.startswith("**") and seg.endswith("**") and len(seg) > 4:
            r = par.add_run(seg[2:-2])
            set_font(r, size, bold=True, color=color, cjk=cjk, latin=latin)
        elif seg.startswith("`") and seg.endswith("`") and len(seg) > 2:
            r = par.add_run(seg[1:-1])
            set_font(r, size - 0.5, mono=True, color=(0x8B, 0x2E, 0x2E), cjk=cjk, latin=latin)
        else:
            r = par.add_run(seg)
            set_font(r, size, mono=mono, color=color, cjk=cjk, latin=latin)


def add_page_number(doc):
    """页脚居中页码：宋体小五。"""
    sec = doc.sections[0]
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    set_font(run, NOTE_SIZE)


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = BODY_LATIN
    st.font.size = Pt(BODY_SIZE)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_CJK)
    st.paragraph_format.line_spacing = LINE
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(0)
    for sec in doc.sections:
        sec.top_margin = sec.bottom_margin = Cm(2.54)
        sec.left_margin = sec.right_margin = Cm(3.17)
    add_page_number(doc)
    return doc


def parse_table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if not re.match(r"^[\s:\-|]+$", lines[i].strip()):
            rows.append(cells)
        i += 1
    return rows, i


def add_table(doc, rows):
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        for ci in range(ncol):
            cell = t.cell(ri, ci)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            add_rich(p, row[ci] if ci < len(row) else "", size=TAB_SIZE, color=(0, 0, 0))
            if ri == 0:
                for r in p.runs:
                    r.font.bold = True
    doc.add_paragraph()


def convert(src, dst):
    src_file = src
    doc = new_doc()
    lines = open(src, encoding="utf-8").read().splitlines()
    i, n = 0, len(lines)
    in_refs = False
    while i < n:
        ln = lines[i]
        s = ln.strip()

        m = re.match(r"^!\[(.*?)\]\((.+?)\)\s*$", s)
        if m:
            alt, img = m.group(1), m.group(2)
            fig = img if os.path.isabs(img) else os.path.join(os.path.dirname(os.path.abspath(src_file)), img)
            if os.path.exists(fig):
                doc.add_picture(fig, width=Inches(5.9))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                if alt:
                    cap = doc.add_paragraph()
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cap.paragraph_format.space_before = Pt(3)
                    cap.paragraph_format.space_after = Pt(6)
                    add_rich(cap, alt, size=CAP_SIZE)
            i += 1
            continue

        if s.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(12)
            r = p.add_run("\n".join(buf))
            set_font(r, 9, mono=True, color=(0x1F, 0x3B, 0x57))
            doc.add_paragraph()
            continue

        if re.match(r"^-{3,}$|^\*{3,}$", s):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            borders = pPr.makeelement(qn("w:pBdr"), {})
            bottom = borders.makeelement(qn("w:bottom"), {})
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "4")
            bottom.set(qn("w:color"), "999999")
            borders.append(bottom)
            pPr.append(borders)
            i += 1
            continue

        if s.startswith("|"):
            rows, i = parse_table(lines, i)
            add_table(doc, rows)
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            lvl, text = len(m.group(1)), m.group(2)
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 1.0
            pf.keep_with_next = True
            before, after = HEAD_SPACE[min(lvl, 4)]
            pf.space_before = Pt(before)
            pf.space_after = Pt(after)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if lvl == 1 else WD_ALIGN_PARAGRAPH.LEFT
            add_rich(p, text, size=HEAD_SIZES[min(lvl, 4)], cjk=HEAD_CJK, latin=BODY_LATIN)
            for r in p.runs:
                r.font.bold = True
                r.font.color.rgb = RGBColor(0, 0, 0)
            in_refs = "参考文献" in text
            i += 1
            continue

        if in_refs and re.match(r"^\[\d+\]", s):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 1.0
            pf.space_before = Pt(0)
            pf.space_after = Pt(3)
            pf.left_indent = Pt(REF_INDENT)
            pf.first_line_indent = Pt(-REF_INDENT)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_rich(p, s, size=REF_SIZE)
            i += 1
            continue

        if re.match(r"^(表|图)\s*\d+", s) or s.startswith("注："):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if not s.startswith("注：") else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(6 if not s.startswith("注：") else 3)
            p.paragraph_format.space_after = Pt(3)
            add_rich(p, s, size=CAP_SIZE if not s.startswith("注：") else NOTE_SIZE)
            i += 1
            continue

        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(24)
            p.paragraph_format.line_spacing = 1.5
            add_rich(p, s.lstrip("> ").strip(), size=10.5, color=(0x44, 0x44, 0x44))
            i += 1
            continue

        m = re.match(r"^-\s+\[( |x|X)\]\s+(.*)$", s)
        if m:
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.line_spacing = 1.5
            add_rich(p, ("☑ " if m.group(1).lower() == "x" else "☐ ") + m.group(2))
            i += 1
            continue

        if re.match(r"^[-*]\s+", s):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.line_spacing = 1.5
            add_rich(p, re.sub(r"^[-*]\s+", "", s))
            i += 1
            continue

        if re.match(r"^\d+\.\s+", s):
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.line_spacing = 1.5
            add_rich(p, re.sub(r"^\d+\.\s+", "", s))
            i += 1
            continue

        if not s:
            i += 1
            continue

        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = LINE
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.first_line_indent = Pt(FIRST_INDENT)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if s.startswith("关键词"):
            pf.first_line_indent = Pt(0)
        add_rich(p, s)
        i += 1

    doc.save(dst)
    print("写出 %s（%.1f KB）" % (dst, os.path.getsize(dst) / 1024.0))


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "综述写作实证报告.md")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "文献综述写作实证报告.docx")
    convert(src, dst)
