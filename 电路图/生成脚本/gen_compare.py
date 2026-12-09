# -*- coding: utf-8 -*-
"""单独生成一张"分压中点带载"四格对比图。
来源：用户问"我加了个灯，电压怎么没变"。
    python gen_compare.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import Canvas, BG, INK, TXT, MUT, RED, BLUE, GRN, ORA, FONT, esc

W, H = 1180, 960
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "01-电阻基础", "01-电阻分压-带载对比.svg")

X0, BX0 = 190, 340      # 主干 / 灯支路相对格左的偏移
MID, GY = 132, 192      # 中点 / 地线 相对格顶的偏移


def panel(cv, ox, oy, kind):
    x, bx = ox + X0, ox + BX0
    # ---- 主干 ----
    cv.vcc((x, oy + 42), "+5V")
    cv.wire((x, oy + 42), (x, oy + 56))
    cv.res((x, oy + 56), (x, oy + 116))
    cv.wire((x, oy + 116), (x, oy + MID))
    cv.node((x, oy + MID))
    cv.res((x, oy + MID), (x, oy + GY))
    cv.gnd((x, oy + GY))
    cv.txt((x - 28, oy + 94), "R1 1.7k", 14, RED, "end", "bold")
    cv.txt((x - 28, oy + 170), "R2 3.3k", 14, RED, "end", "bold")
    cv.txt((x + 9, oy + MID - 11), "中点", 13, BLUE, "start", "bold")

    if kind == "a":
        cv.wire((x, oy + 50), (bx, oy + 50))
        cv.wire((bx, oy + 50), (bx, oy + 62))
        cv.res((bx, oy + 62), (bx, oy + 122))
        cv.wire((bx, oy + 122), (bx, oy + 130))
        cv.led((bx, oy + 130), (bx, oy + 170))
        cv.wire((bx, oy + 170), (bx, oy + GY))
        cv.gnd((bx, oy + GY))
        cv.txt((bx + 44, oy + 99), "220Ω", 13, RED, "start", "bold")
        cv.txt((bx + 44, oy + 156), "LED", 13, RED, "start", "bold")
        cv.txt((bx + 44, oy + 40), "灯走这条路", 12.5, GRN, "start", "bold")

    elif kind == "b":
        cv.wire((x, oy + MID), (bx, oy + MID))
        cv.wire((bx, oy + MID), (bx, oy + 142))
        cv.led((bx, oy + 182), (bx, oy + 142))      # 阴极朝上 = 反偏
        cv.wire((bx, oy + 182), (bx, oy + GY))
        cv.gnd((bx, oy + GY))
        cv.txt((bx + 44, oy + 162), "LED 反接", 13, RED, "start", "bold")

    elif kind == "c":
        cv.wire((x, oy + MID), (bx, oy + MID))
        cv.wire((bx, oy + MID), (bx, oy + 142))
        cv.led((bx, oy + 142), (bx, oy + 182))      # 阳极朝上 = 正偏
        cv.wire((bx, oy + 182), (bx, oy + GY))
        cv.gnd((bx, oy + GY))
        cv.txt((bx + 44, oy + 162), "LED 正接", 13, RED, "start", "bold")

    else:                                           # 断线 / 悬空
        cv.wire((x, oy + MID), (bx, oy + MID))
        cv.wire((bx, oy + MID), (bx, oy + 142))
        cv.led((bx, oy + 142), (bx, oy + 182))
        cv.wire((bx, oy + 182), (bx, oy + 186))
        cv.term((bx, oy + 186), "", "left")         # 空心端子 = 悬空
        cv.wire((bx - 10, oy + 196), (bx + 10, oy + 214), RED, 3.4)
        cv.wire((bx + 10, oy + 196), (bx - 10, oy + 214), RED, 3.4)
        cv.txt((bx + 44, oy + 162), "LED", 13, RED, "start", "bold")
        cv.txt((bx + 22, oy + 214), "这里断了", 13, RED, "start", "bold")


def head(cv, ox, oy, tag, title, ok):
    cv.it.append(f'<rect x="{ox-10}" y="{oy-40}" width="540" height="340" rx="10" '
                 f'fill="#fff" stroke="#e4e9f0" stroke-width="1.6"/>')
    cv.txt((ox + 4, oy - 16), tag, 18, GRN if ok else ORA, "start", "bold")
    cv.txt((ox + 32, oy - 16), title, 16.5, TXT, "start", "bold")


def verdict(cv, ox, oy, big, col, mid, note):
    cv.txt((ox + 258, oy + 244), big, 21, col, "middle", "bold")
    cv.txt((ox + 258, oy + 266), mid, 14, MUT, "middle")
    cv.txt((ox + 258, oy + 289), note, 13.5, col, "middle")


def build():
    cv = Canvas()
    p = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>']
    p.append(f'<text x="56" y="52" font-size="27" font-weight="bold" fill="{TXT}">'
             f'分压中点"带载"四种情况：为什么加了个灯，电压没变</text>')
    p.append(f'<text x="56" y="82" font-size="15.5" fill="{MUT}">'
             f'同一个 5V / R1=1.7k / R2=3.3k 分压电路，灯接在四个不同位置，中点电压完全不同</text>')
    p.append(f'<line x1="56" y1="104" x2="{W-56}" y2="104" stroke="#dde2e9" stroke-width="2"/>')

    L, R, T, B = 40, 620, 190, 560

    head(cv, L, T, "①", "灯并在 5V 与地之间", True)
    panel(cv, L, T, "a")
    verdict(cv, L, T, "中点 = 3.30 V", GRN,
            "I(LED) = 13.6 mA · 灯正常亮", "✓ 电源是硬的，灯不碰中点")

    head(cv, R, T, "②", "中点到地，LED 接反", False)
    panel(cv, R, T, "b")
    verdict(cv, R, T, "中点 = 3.30 V", ORA,
            "I = 0.00 mA · 灯不亮", "✗ 反偏截止，等于这根线没接")

    head(cv, L, B, "③", "中点到地，LED 正接", False)
    panel(cv, L, B, "c")
    verdict(cv, L, B, "中点 = 1.75 V（↓1.55）", RED,
            "I ≈ 1.4 mA · 灯只极暗地亮", "✗ 钳在导通压降上，这才是真带载")

    head(cv, R, B, "④", "中点到地，但线断了", False)
    panel(cv, R, B, "d")
    verdict(cv, R, B, "中点 = 3.30 V", ORA,
            "I = 0.00 mA · 灯不亮", "✗ 没回路，跟悬空一样")

    p.append("".join(cv.it))
    p.append(f'<line x1="56" y1="884" x2="{W-56}" y2="884" stroke="#dde2e9" stroke-width="2"/>')
    p.append(f'<text x="56" y="910" font-size="16" fill="{TXT}" font-weight="bold">'
             f'只有 ③ 算"带载"。判断标准不是"接了几个元件"，而是中点上到底有没有电流流过。</text>')
    p.append(f'<text x="56" y="936" font-size="15.5" fill="{MUT}">'
             f'① 并在电源上、② 反接、④ 断路，电流都是 0 —— 没有电流，电压当然纹丝不动。</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="{FONT}">' + "".join(p) + "</svg>")


svg = build()
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(svg)
print("wrote", OUT, len(svg), "bytes")
