"""把报告 markdown 转成 Word（python-docx）。只支持本报告用到的子集：
标题 #/##/###、正文段、无序列表、- [ ] 清单、表格、```代码块```、> 引用、**加粗**。

为什么自己写解析而不装 pandoc：本机出网被策略代理拒绝，装不了外部工具；
项目自带的 python-docx 足够覆盖本书排版，且转换结果可复现。
"""

import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
CJK = "微软雅黑"
LATIN = "Segoe UI"


def set_font(run, size=None, bold=None, mono=False, color=None):
    f = run.font
    f.name = "Consolas" if mono else LATIN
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
    rfonts.set(qn("w:eastAsia"), CJK)


def add_rich(par, text, size=10.5, mono=False, color=None):
    """处理 **加粗**、`行内代码`、<sub>下标</sub>、<sup>上标</sup>（期刊引文与化学式需要）。"""
    for seg in re.split(r"(<sub>.+?</sub>|<sup>.+?</sup>|\*\*.+?\*\*|`[^`]+`)", text):
        if not seg:
            continue
        if seg.startswith("<sub>") and seg.endswith("</sub>"):
            r = par.add_run(seg[5:-6])
            set_font(r, size - 1.0, color=color)
            r.font.subscript = True
        elif seg.startswith("<sup>") and seg.endswith("</sup>"):
            r = par.add_run(seg[5:-6])
            set_font(r, size - 1.0, color=color)
            r.font.superscript = True
        elif seg.startswith("**") and seg.endswith("**") and len(seg) > 4:
            r = par.add_run(seg[2:-2])
            set_font(r, size, bold=True, color=color)
        elif seg.startswith("`") and seg.endswith("`") and len(seg) > 2:
            r = par.add_run(seg[1:-1])
            set_font(r, size - 0.5, mono=True, color=(0x8B, 0x2E, 0x2E))
        else:
            r = par.add_run(seg)
            set_font(r, size, mono=mono, color=color)


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = LATIN
    st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), CJK)
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Pt(54)
        sec.top_margin = sec.bottom_margin = Pt(54)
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
            add_rich(p, row[ci] if ci < len(row) else "", size=9, color=(0x22, 0x22, 0x22))
            if ri == 0:
                for r in p.runs:
                    r.font.bold = True
    doc.add_paragraph()


def convert(src, dst):
    src_file = src
    doc = new_doc()
    lines = open(src, encoding="utf-8").read().splitlines()
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()

        m = re.match(r"^!\[(.*?)\]\((.+?)\)\s*$", s)
        if m:
            alt, src = m.group(1), m.group(2)
            fig = src if os.path.isabs(src) else os.path.join(os.path.dirname(os.path.abspath(src_file)), src)
            if os.path.exists(fig):
                doc.add_picture(fig, width=Inches(6.4))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                if alt:
                    cap = doc.add_paragraph()
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_rich(cap, alt, size=9, color=(0x55, 0x55, 0x55))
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
            # 分隔线：Word 里用一条细横线代替，不保留 `---` 字面
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            borders = pPr.makeelement(qn("w:pBdr"), {})
            bottom = borders.makeelement(qn("w:bottom"), {})
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "4")
            bottom.set(qn("w:color"), "CCCCCC")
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
            if lvl == 1:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_rich(p, text, size=20)
                for r in p.runs:
                    r.font.bold = True
            else:
                p = doc.add_heading(level=min(lvl - 1, 4))
                add_rich(p, text, size={2: 15, 3: 12.5, 4: 11}.get(lvl, 11))
                for r in p.runs:
                    r.font.bold = True
                    r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)
            i += 1
            continue

        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(18)
            add_rich(p, s.lstrip("> ").strip(), size=9.5, color=(0x55, 0x55, 0x55))
            i += 1
            continue

        m = re.match(r"^-\s+\[( |x|X)\]\s+(.*)$", s)
        if m:
            p = doc.add_paragraph(style="List Bullet")
            add_rich(p, ("☑ " if m.group(1).lower() == "x" else "☐ ") + m.group(2))
            i += 1
            continue

        if re.match(r"^[-*]\s+", s):
            p = doc.add_paragraph(style="List Bullet")
            add_rich(p, re.sub(r"^[-*]\s+", "", s))
            i += 1
            continue

        if re.match(r"^\d+\.\s+", s):
            p = doc.add_paragraph(style="List Number")
            add_rich(p, re.sub(r"^\d+\.\s+", "", s))
            i += 1
            continue

        if not s:
            i += 1
            continue

        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        add_rich(p, s)
        i += 1

    doc.save(dst)
    print("写出 %s（%.1f KB）" % (dst, os.path.getsize(dst) / 1024.0))


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "综述写作实证报告.md")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "文献综述写作实证报告.docx")
    convert(src, dst)
