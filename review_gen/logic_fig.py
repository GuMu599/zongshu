"""生成综述的"组织逻辑图"：Pillow 画方框、总线箭头与反馈回路，输出 PNG 供 Word 内嵌。

设计约束：
1. 分段标签放在左侧留白，不与箭头交叉；
2. 起点到四类机制用"总线下分"画法，避免四条斜线互相压字；
3. 评价章的反向反馈走右侧专用通道，不穿过任何方框。
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "logic.png")

W, H = 1560, 1210
INK = (33, 37, 41)
GREY = (95, 105, 115)
LINE = (88, 108, 128)
F_MECH = (232, 240, 250)
F_STRAT = (231, 244, 236)
F_EVAL = (251, 242, 228)
F_END = (240, 240, 245)

FONTS = [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc",
         r"C:\Windows\Fonts\simhei.ttf"]


def font(size):
    for p in FONTS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def box(d, xy, text, fill, fs=24):
    d.rounded_rectangle(xy, radius=14, fill=fill, outline=LINE, width=2)
    f = font(fs)
    lines = text.split("\n")
    hh = [d.textbbox((0, 0), ln, font=f)[3] for ln in lines]
    total = sum(hh) + (len(lines) - 1) * 7
    y = xy[1] + (xy[3] - xy[1] - total) / 2
    for ln, h in zip(lines, hh):
        w = d.textbbox((0, 0), ln, font=f)[2]
        d.text((xy[0] + (xy[2] - xy[0] - w) / 2, y), ln, font=f, fill=INK)
        y += h + 7


def arrow(d, p0, p1, wid=3, color=LINE, dash=False, head=12):
    x0, y0 = p0
    x1, y1 = p1
    if dash:
        n = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        for i in range(0, n - 10, 22):
            a, b = i / n, min(1.0, (i + 11) / n)
            d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a),
                    (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=color, width=wid)
    else:
        d.line([p0, p1], fill=color, width=wid)
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (1, -1):
        d.line([(x1, y1), (x1 - head * math.cos(ang - s * 0.42),
                           y1 - head * math.sin(ang - s * 0.42))], fill=color, width=wid)


def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.text((56, 34), "图 1  钙钛矿太阳能电池稳定性综述的组织逻辑", font=font(33), fill=INK)
    d.text((56, 86), "问题 → 机制 → 途径 → 评价 → 趋势，评价口径反向修正前两章的判断",
           font=font(21), fill=GREY)

    # 起点
    box(d, (470, 150, 1090, 228), "效率提升与商业化对长期运行的要求", F_MECH, 27)

    # 总线分到四类机制
    d.line([(780, 228), (780, 268)], fill=LINE, width=3)
    d.line([(310, 268), (1240, 268)], fill=LINE, width=3)

    mech = [("离子迁移\n与界面退化", 170, 310),
            ("组分与相\n不稳定性", 480, 620),
            ("力学应力\n与晶界损伤", 790, 930),
            ("水氧侵入\n与传输层退化", 1100, 1240)]
    d.text((56, 292), "第 2 章\n失稳机制", font=font(21), fill=(70, 92, 112), spacing=4)
    for t, x0, cx in mech:
        box(d, (x0, 330, x0 + 280, 448), t, F_MECH, 25)
        arrow(d, (cx, 268), (cx, 326))

    # 策略层
    d.text((56, 512), "第 3 章\n抑制途径", font=font(21), fill=(58, 100, 74), spacing=4)
    strat = ["界面\n工程", "传输层\n结构调控", "组分与\n添加剂", "晶界\n动态调控", "应力管理\n与柔性器件"]
    xs = [150, 400, 650, 900, 1150]
    for t, x0 in zip(strat, xs):
        box(d, (x0, 552, x0 + 230, 662), t, F_STRAT, 24)
    arrow(d, (780, 450), (780, 548), wid=5)
    d.text((792, 480), "机制决定策略方向", font=font(19), fill=GREY)

    # 评价层
    box(d, (300, 752, 1380, 862),
        "第 4 章  评价方法与数据可比性\n测试协议（ISOS 谱系）· 指标（保持率 / T80 / 归一化寿命）· 折算假设与适用边界",
        F_EVAL, 24)
    arrow(d, (780, 664), (780, 748), wid=5)

    # 反馈通道（右侧专用）
    arrow(d, (1380, 807), (1466, 807), dash=True, color=(150, 152, 156), wid=3)
    d.line([(1466, 807), (1466, 389)], fill=(150, 152, 156), width=3)
    arrow(d, (1466, 389), (1386, 389), dash=True, color=(150, 152, 156), wid=3)
    d.text((1400, 556), "评\n价\n口\n径\n修\n正\n机\n制\n判\n断", font=font(18),
           fill=(130, 132, 136), spacing=2)

    # 问题与趋势
    box(d, (300, 930, 1380, 1032),
        "第 5 章  存在问题与发展趋势\n组合应力数据缺失 · 报告口径不统一 · 早期失效判据不足 · 绿色工艺与规模化",
        F_MECH, 24)
    arrow(d, (780, 864), (780, 926), wid=5)

    # 结论
    box(d, (620, 1062, 940, 1130), "第 6 章  结论", F_END, 25)
    arrow(d, (780, 1034), (780, 1058), wid=5)

    img.save(OUT)
    print("写出", OUT, img.size)


if __name__ == "__main__":
    main()
