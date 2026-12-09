# -*- coding: utf-8 -*-
"""生成基础电路图册：每个电路一张 SVG + 一个总目录 HTML。
只用标准库，直接 python gen.py 即可重新生成全部。"""
import math, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1180, 740
BG = "#fbfbfd"; INK = "#2f3a4a"; TXT = "#1f2733"; MUT = "#6b7785"
RED = "#d64545"; BLUE = "#2b6cb0"; GRN = "#2f855a"; ORA = "#c05621"
FONT = "Microsoft YaHei, PingFang SC, Noto Sans CJK SC, sans-serif"

def add(a, b): return (a[0] + b[0], a[1] + b[1])
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def unit(a):
    l = math.hypot(*a) or 1
    return (a[0] / l, a[1] / l)
def perp(a): return (-a[1], a[0])
def f(p): return f"{p[0]:.1f},{p[1]:.1f}"

class Canvas:
    def __init__(self):
        self.it = []
        self.flows = []          # 参与"电流流动"动画的导线段，方向 a→b
    # ---- 基础 ----
    def wire(self, a, b, c=INK, w=2.6, dash=None, f=False):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.it.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                       f'stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}/>')
        if f:
            self.flows.append((a, b))
    def poly(self, pts, fill="none", stroke=None, w=0):
        st = f' stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"' if stroke else ''
        self.it.append(f'<polygon points="{" ".join(f(p) for p in pts)}" fill="{fill}"{st}/>')
    def path(self, d, fill="none", stroke=INK, w=2.6, dash=None):
        dd = f' stroke-dasharray="{dash}"' if dash else ''
        self.it.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" '
                       f'stroke-linejoin="round" stroke-linecap="round"{dd}/>')
    def node(self, p, r=4.6):
        self.it.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{INK}"/>')
    def term(self, p, label, side="left", c=INK):
        self.it.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="5.5" fill="#fff" stroke="{c}" stroke-width="2.6"/>')
        dx = -16 if side == "left" else 16
        self.txt((p[0] + dx, p[1] + 6), label, 16, c, "end" if side == "left" else "start")
    def txt(self, p, s, size=17, c=TXT, anchor="middle", weight="normal", italic=False):
        st = ' font-style="italic"' if italic else ''
        self.it.append(f'<text x="{p[0]:.1f}" y="{p[1]:.1f}" font-size="{size}" fill="{c}" '
                       f'text-anchor="{anchor}" font-weight="{weight}"{st}>{esc(s)}</text>')
    def box(self, x, y, w_, h_, label="", sub_="", c=INK, fill="#fff", sw=2.6, size=16):
        self.it.append(f'<rect x="{x}" y="{y}" width="{w_}" height="{h_}" rx="4" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
        if label:
            self.txt((x + w_ / 2, y + h_ / 2 + (0 if not sub_ else -6)), label, size, TXT, "middle", "bold")
        if sub_:
            self.txt((x + w_ / 2, y + h_ / 2 + 16), sub_, size - 3, MUT)
    # ---- 电源符号 ----
    def vcc(self, p, label="+5V", c=GRN):
        self.wire(p, (p[0], p[1] - 24), c)
        self.wire((p[0] - 16, p[1] - 24), (p[0] + 16, p[1] - 24), c)
        self.txt((p[0], p[1] - 34), label, 16, c, "middle", "bold")
    def gnd(self, p, c=INK):
        self.wire(p, (p[0], p[1] + 10), c)
        for i, wd in enumerate((30, 20, 10)):
            y = p[1] + 10 + i * 8
            self.wire((p[0] - wd / 2, y), (p[0] + wd / 2, y), c, 2.6)
    # ---- 二端元件（自动按方向摆放）----
    def _two(self, a, b, kind, label="", lside=1, c=INK):
        d = unit(sub(b, a)); n = perp(d); m = mul(add(a, b), 0.5)
        vert = abs(d[1]) > 0.5
        def put(txt, dy=5):
            if not txt: return
            if vert:
                q = add(m, mul(n, 26 * lside))
                self.txt((q[0], q[1] + dy), txt, 16, RED, "start" if n[0] * lside > 0 else "end", "bold")
            else:
                q = add(m, mul(n, 30 * lside))
                self.txt((q[0], q[1] + dy), txt, 16, RED, "middle", "bold")
        if kind == "res":
            half = 22; wid = 9
            self.wire(a, sub(m, mul(d, half)), c); self.wire(add(m, mul(d, half)), b, c)
            p1 = add(add(sub(m, mul(d, half)), mul(n, wid)), (0, 0))
            pts = [add(sub(m, mul(d, half)), mul(n, wid)), add(add(m, mul(d, half)), mul(n, wid)),
                   add(add(m, mul(d, half)), mul(n, -wid)), add(sub(m, mul(d, half)), mul(n, -wid))]
            self.poly(pts, "#fff", c, 2.6)
            put(label)
        elif kind in ("cap", "cp"):
            self.wire(a, sub(m, mul(d, 5)), c)
            self.wire(add(m, mul(d, 5)), b, c)
            wl = 17
            self.wire(add(sub(m, mul(d, 5)), mul(n, wl)), add(sub(m, mul(d, 5)), mul(n, -wl)), c, 3.4)
            if kind == "cp":
                self.path(f"M {add(add(m, mul(d,5)), mul(n,wl))[0]:.1f} {add(add(m, mul(d,5)), mul(n,wl))[1]:.1f} "
                          f"Q {add(add(m, mul(d,18)), (0,0))[0]:.1f} {m[1]:.1f} "
                          f"{add(add(m, mul(d,5)), mul(n,-wl))[0]:.1f} {add(add(m, mul(d,5)), mul(n,-wl))[1]:.1f}", stroke=c, w=3.4)
            else:
                self.wire(add(add(m, mul(d, 5)), mul(n, wl)), add(add(m, mul(d, 5)), mul(n, -wl)), c, 3.4)
            put(label, 30 if vert else 5)
        elif kind in ("d", "zener", "led", "schottky"):
            tri = 13; wd = 13
            self.wire(a, sub(m, mul(d, tri)), c); self.wire(add(m, mul(d, tri)), b, c)
            tip = add(m, mul(d, tri)); base = sub(m, mul(d, tri))
            self.poly([tip, add(base, mul(n, wd)), add(base, mul(n, -wd))], "#fff", c, 2.6)
            if kind == "zener":
                bl = [add(tip, mul(n, wd)), add(tip, mul(n, -wd))]
                self.wire(bl[0], bl[1], c, 3.4)
                self.wire(bl[0], add(bl[0], mul(d, -7)), c, 3.4)
                self.wire(bl[1], add(bl[1], mul(d, 7)), c, 3.4)
            elif kind == "schottky":
                bl = [add(tip, mul(n, wd)), add(tip, mul(n, -wd))]
                self.wire(bl[0], bl[1], c, 3.4)
                self.wire(bl[0], add(bl[0], mul(d, -6)), c, 3.4)
                self.wire(bl[1], add(bl[1], mul(d, 6)), c, 3.4)
            else:
                self.wire(add(tip, mul(n, wd)), add(tip, mul(n, -wd)), c, 3.4)
            if kind == "led":
                for k in (0, 1):
                    o = (m[0] + 14 + k * 9, m[1] + 6 - k * 9)
                    e = (o[0] + 13, o[1] - 13)
                    self.wire(o, e, c, 1.8)
                    self.poly([e, (e[0] - 6, e[1] + 1.5), (e[0] - 1.5, e[1] + 6)], c)
            put(label)
        return m
    def res(self, a, b, label="", lside=1): return self._two(a, b, "res", label, lside)
    def cap(self, a, b, label="", lside=1): return self._two(a, b, "cap", label, lside)
    def cp(self, a, b, label="", lside=1): return self._two(a, b, "cp", label, lside)
    def diode(self, a, b, label="", lside=1, kind="d"): return self._two(a, b, kind, label, lside)
    def led(self, a, b, label="", lside=1): return self._two(a, b, "led", label, lside)
    def zener(self, a, b, label="", lside=1): return self._two(a, b, "zener", label, lside)
    # ---- 开关 ----
    def sw(self, a, b, closed=False, label=""):
        d = unit(sub(b, a)); n = perp(d); m = mul(add(a, b), 0.5)
        self.wire(a, sub(m, mul(d, 22)), INK); self.wire(add(m, mul(d, 22)), b, INK)
        p1 = sub(m, mul(d, 22)); p2 = add(m, mul(d, 22))
        self.it.append(f'<circle cx="{p1[0]:.1f}" cy="{p1[1]:.1f}" r="3.6" fill="{INK}"/>')
        self.it.append(f'<circle cx="{p2[0]:.1f}" cy="{p2[1]:.1f}" r="3.6" fill="{INK}"/>')
        if closed:
            self.wire(p1, p2, INK, 2.8)
        else:
            self.wire(p2, add(sub(m, mul(d, 26)), mul(n, 26)), INK, 2.8)
        if label:
            q = add(m, mul(n, 34))
            self.txt((q[0], q[1] + 5), label, 15, MUT)
    # ---- 三极管 ----
    def npn(self, cx, cy, label="Q1", flip=False):
        s = -1 if flip else 1
        self.wire((cx - 44 * s, cy), (cx - 12 * s, cy))
        self.wire((cx - 12 * s, cy - 22), (cx - 12 * s, cy + 22), INK, 3.6)
        self.wire((cx - 12 * s, cy - 10), (cx + 14 * s, cy - 26)); self.wire((cx + 14 * s, cy - 26), (cx + 14 * s, cy - 52))
        self.wire((cx - 12 * s, cy + 10), (cx + 14 * s, cy + 26)); self.wire((cx + 14 * s, cy + 26), (cx + 14 * s, cy + 52))
        tip = (cx + 2 * s, cy + 18.5)
        self.poly([add(tip, (2 * s, 7)), add(tip, (-8 * s, 2.5)), add(tip, (-1 * s, -3))], INK)
        self.it.append(f'<circle cx="{cx + 2 * s}" cy="{cy}" r="38" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        if label:
            self.txt((cx + 44 * s, cy + 2), label, 15, MUT, "start" if s > 0 else "end")
        return {"b": (cx - 44 * s, cy), "c": (cx + 14 * s, cy - 52), "e": (cx + 14 * s, cy + 52)}
    def pnp(self, cx, cy, label="Q1", flip=False):
        s = -1 if flip else 1
        self.wire((cx - 44 * s, cy), (cx - 12 * s, cy))
        self.wire((cx - 12 * s, cy - 22), (cx - 12 * s, cy + 22), INK, 3.6)
        self.wire((cx - 12 * s, cy - 10), (cx + 14 * s, cy - 26)); self.wire((cx + 14 * s, cy - 26), (cx + 14 * s, cy - 52))
        self.wire((cx - 12 * s, cy + 10), (cx + 14 * s, cy + 26)); self.wire((cx + 14 * s, cy + 26), (cx + 14 * s, cy + 52))
        tip = (cx - 6 * s, cy - 13)
        self.poly([add(tip, (-2 * s, -7)), add(tip, (8 * s, -2.5)), add(tip, (1 * s, 3))], INK)
        self.it.append(f'<circle cx="{cx + 2 * s}" cy="{cy}" r="38" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        if label:
            self.txt((cx + 44 * s, cy + 2), label, 15, MUT, "start" if s > 0 else "end")
        return {"b": (cx - 44 * s, cy), "c": (cx + 14 * s, cy + 52), "e": (cx + 14 * s, cy - 52)}
    def nmos(self, cx, cy, label="Q1"):
        self.wire((cx - 44, cy), (cx - 18, cy))
        self.wire((cx - 18, cy - 26), (cx - 18, cy + 26), INK, 3.6)
        for y0, y1 in ((-28, -13), (-7, 7), (13, 28)):
            self.wire((cx - 8, cy + y0), (cx - 8, cy + y1), INK, 3.2)
        self.wire((cx - 8, cy - 20), (cx + 16, cy - 20)); self.wire((cx + 16, cy - 20), (cx + 16, cy - 52))
        self.wire((cx - 8, cy + 20), (cx + 16, cy + 20)); self.wire((cx + 16, cy + 20), (cx + 16, cy + 52))
        self.wire((cx - 8, cy), (cx + 6, cy), INK, 3.2)
        self.poly([(cx - 8, cy), (cx + 2, cy - 5), (cx + 2, cy + 5)], INK)
        self.it.append(f'<circle cx="{cx + 2}" cy="{cy}" r="38" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        self.txt((cx + 40, cy + 2), label, 15, MUT, "start")
        return {"g": (cx - 44, cy), "d": (cx + 16, cy - 52), "s": (cx + 16, cy + 52)}
    # ---- 运放/比较器 ----
    def opamp(self, x, y, name="LM393", sub_="比较器"):
        h = 58
        self.poly([(x, y - h), (x, y + h), (x + 96, y)], "#fff", INK, 2.6)
        self.txt((x + 12, y - 26), "+", 22, TXT, "start", "bold")
        self.txt((x + 12, y + 34), "−", 24, TXT, "start", "bold")
        self.txt((x + 62, y - 40), name, 14, MUT, "middle")
        self.txt((x + 46, y + 6), sub_, 13, MUT, "middle")
        return {"p": (x, y - 28), "n": (x, y + 28), "o": (x + 96, y)}
    # ---- 标注 ----
    def note_arrow(self, a, b, c=BLUE, w=2.0):
        self.path(f"M {a[0]:.1f} {a[1]:.1f} L {b[0]:.1f} {b[1]:.1f}", stroke=c, w=w, dash="5 4")
    def lbl(self, p, s, c=BLUE, size=15, anchor="start", weight="bold"):
        self.txt(p, s, size, c, anchor, weight)

def doc(title, subtitle, cv, notes, footer=""):
    parts = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>']
    parts.append(f'<text x="56" y="62" font-size="30" font-weight="bold" fill="{TXT}">{esc(title)}</text>')
    if subtitle:
        parts.append(f'<text x="56" y="96" font-size="17" fill="{MUT}">{esc(subtitle)}</text>')
    parts.append(f'<line x1="56" y1="118" x2="{W-56}" y2="118" stroke="#dde2e9" stroke-width="2"/>')
    parts.append("".join(cv.it))
    # ---- 电流方向：流动虚线 + 箭头 ----
    if cv.flows:
        parts.append('<defs><marker id="af" viewBox="0 0 10 10" refX="9.5" refY="5" '
                     'markerWidth="4.6" markerHeight="4.6" orient="auto">'
                     f'<path d="M0,1.2 L10,5 L0,8.8 z" fill="{ORA}"/></marker></defs>')
        for a, b in cv.flows:
            parts.append(
                f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                f'stroke="{ORA}" stroke-width="3.2" stroke-linecap="round" '
                f'stroke-dasharray="10 16" opacity="0.72" marker-end="url(#af)">'
                f'<animate attributeName="stroke-dashoffset" values="26;0" dur="1.15s" '
                f'repeatCount="indefinite"/></line>')
    y = 546
    parts.append(f'<line x1="56" y1="{y-24}" x2="{W-56}" y2="{y-24}" stroke="#dde2e9" stroke-width="2"/>')
    for i, (tag, txt) in enumerate(notes):
        col = {1: BLUE, 2: GRN, 3: ORA}.get(tag, TXT)
        parts.append(f'<circle cx="70" cy="{y-6}" r="12" fill="#eef2f7"/>')
        parts.append(f'<text x="70" y="{y}" font-size="13" fill="{MUT}" text-anchor="middle">{tag}</text>')
        parts.append(f'<text x="94" y="{y}" font-size="17" fill="{TXT}">{esc(txt)}</text>')
        y += 34
    if footer:
        parts.append(f'<text x="56" y="{H-26}" font-size="13" fill="#9aa5b1">{footer}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}">' + "".join(parts) + "</svg>")

# =====================================================================
#  电路定义
# =====================================================================
CIRCUITS = []

def reg(cat, idx, name, draw, title, subtitle, notes):
    CIRCUITS.append(dict(cat=cat, idx=idx, name=name, draw=draw, title=title,
                         subtitle=subtitle, notes=notes))

# ---------- 01 分流/限流 ----------
def c01():
    cv = Canvas(); x = 300
    cv.vcc((x, 168), "+5V")
    cv.wire((x, 168), (x, 190), f=True)
    cv.res((x, 190), (x, 300), "R1 1.7kΩ")
    cv.wire((x, 300), (x, 336), f=True); cv.node((x, 336))
    cv.res((x, 336), (x, 446), "R2 3.3kΩ")
    cv.wire((x, 446), (x, 476), f=True); cv.gnd((x, 476))
    cv.wire((x, 336), (620, 336), f=True); cv.node((620, 336))
    cv.lbl((628, 330), "Vout = 3.3V", BLUE)
    cv.lbl((628, 356), "→ 单片机 ADC", BLUE, 15)
    cv.wire((620, 336), (620, 380), f=True)
    cv.box(560, 380, 130, 58, "后级", "（高阻才准）", c=BLUE)
    cv.wire((620, 438), (620, 462), f=True); cv.gnd((620, 462))
    cv.node((x, 336))
    cv.lbl((110, 320), "分压比", MUT, 15, "start", "normal")
    cv.lbl((110, 342), "R2/(R1+R2)", MUT, 15, "start", "normal")
    return cv

def c02():
    cv = Canvas(); x = 340
    cv.vcc((x, 168), "+5V")
    cv.wire((x, 168), (x, 196), f=True)
    cv.res((x, 196), (x, 300), "R 220Ω")
    cv.wire((x, 300), (x, 336), f=True)
    cv.led((x, 336), (x, 400), "", 1)   # 阳极在上，阴极朝下
    cv.lbl((x + 40, 356), "LED 红色", RED)
    cv.lbl((x + 40, 380), "Vf ≈ 2V", MUT, 15, "start", "normal")
    cv.wire((x, 400), (x, 436), f=True); cv.gnd((x, 436))
    cv.lbl((x + 44, 404), "长脚(阳极)朝上", BLUE, 15)
    cv.lbl((x + 44, 428), "短脚(阴极)接地", BLUE, 15)
    cv.lbl((640, 246), "I = (5−2)/220", MUT, 16, "start", "normal")
    cv.lbl((640, 272), "= 13.6 mA", MUT, 16, "start", "normal")
    return cv

# ---------- 02 二极管 ----------
def c03():
    cv = Canvas()
    cv.term((110, 250), "+9V 输入", "left")
    cv.wire((110, 250), (200, 250), f=True)
    cv.diode((200, 250), (320, 250), "D1 1N4007", 1)
    cv.wire((320, 250), (560, 250), f=True)
    cv.box(560, 210, 150, 90, "后级电路")
    cv.wire((635, 300), (635, 390), f=True)
    cv.wire((635, 390), (110, 390), f=True)
    cv.term((110, 390), "− 输入", "left")
    cv.lbl((330, 214), "只让电流朝一个方向走", BLUE, 15)
    cv.lbl((330, 300), "接反 → 二极管截止，整机没电", MUT, 15, "start", "normal")
    return cv

def c04():
    cv = Canvas()
    cv.term((110, 250), "+12V", "left")
    cv.wire((110, 250), (200, 250), f=True)
    cv.res((200, 250), (330, 250), "R 470Ω", 1)
    cv.wire((330, 250), (420, 250), f=True); cv.node((420, 250))
    cv.zener((420, 350), (420, 250), "ZD 5.1V", 1)
    cv.wire((420, 350), (420, 390), f=True); cv.gnd((420, 390))
    cv.wire((420, 250), (600, 250), f=True)
    cv.res((600, 250), (600, 350), "RL 1kΩ", -1)
    cv.wire((600, 350), (600, 390), f=True); cv.gnd((600, 390))
    cv.node((420, 250)); cv.node((600, 250))
    cv.lbl((650, 250), "Vout ≈ 5.1V", BLUE)
    cv.lbl((480, 210), "稳压管反着接", BLUE, 15)
    return cv

def c05():
    cv = Canvas()
    cv.vcc((300, 170), "+12V")
    cv.wire((300, 170), (620, 170), f=True)
    q = cv.npn(430, 368, "Q1 8050")
    xc = q["c"][0]
    cv.wire((xc, 170), (xc, 200), f=True)
    cv.box(xc - 22, 200, 44, 90, "", "", fill="#eef4fb")
    cv.txt((xc, 252), "线圈", 15, TXT)
    cv.wire((xc, 290), q["c"], f=True)
    cv.wire(q["e"], (q["e"][0], q["e"][1] + 22), f=True); cv.gnd((q["e"][0], q["e"][1] + 22))
    cv.wire(q["b"], (330, 368))
    cv.res((230, 368), (330, 368), "Rb 1kΩ", -1)
    cv.wire((230, 368), (190, 368)); cv.term((190, 368), "GPIO", "left")
    # 续流二极管：反并联在线圈两端，阴极朝 +12V
    cv.wire((xc, 200), (600, 200))
    cv.diode((600, 290), (600, 200), "", 1)
    cv.wire((xc, 290), (600, 290))
    cv.node((xc, 200)); cv.node((600, 200)); cv.node((xc, 290)); cv.node((600, 290))
    cv.lbl((630, 226), "D1 1N4007 · 阴极朝 +12V", BLUE, 15)
    cv.lbl((630, 248), "断电瞬间线圈产生反压，", MUT, 14, "start", "normal")
    cv.lbl((630, 268), "二极管给它一条泄放通路", MUT, 14, "start", "normal")
    return cv

def c06():
    cv = Canvas()
    cv.term((120, 240), "USB +5V", "left")
    cv.wire((120, 240), (200, 240), f=True)
    cv.diode((200, 240), (320, 240), "D1", 1)
    cv.wire((320, 240), (520, 240), f=True)
    cv.term((120, 360), "电池 +3.7V", "left")
    cv.wire((120, 360), (200, 360), f=True)
    cv.diode((200, 360), (320, 360), "D2", 1)
    cv.wire((320, 360), (520, 360), f=True)
    cv.wire((520, 240), (520, 360), f=True); cv.node((520, 300))
    cv.wire((520, 300), (700, 300), f=True)
    cv.lbl((708, 294), "Vout = 较高那路 −0.7V", BLUE)
    cv.lbl((708, 320), "另一只二极管自动反偏截止", MUT, 15, "start", "normal")
    return cv

# ---------- 03 三极管/MOS ----------
def c07():
    cv = Canvas()
    cv.vcc((300, 170), "+5V")
    cv.wire((300, 170), (502, 170), f=True)
    q = cv.npn(470, 398, "Q1 S8050")
    xc = q["c"][0]
    cv.wire((xc, 170), (xc, 202), f=True)
    cv.it.append(f'<circle cx="{xc}" cy="232" r="30" fill="#fff" stroke="{INK}" stroke-width="2.6"/>')
    cv.wire((xc - 18, 214), (xc + 18, 250)); cv.wire((xc - 18, 250), (xc + 18, 214))
    cv.wire((xc, 262), q["c"], f=True)
    cv.txt((xc, 288), "负载", 14, MUT)
    cv.wire(q["e"], (q["e"][0], q["e"][1] + 22), f=True); cv.gnd((q["e"][0], q["e"][1] + 22))
    cv.wire(q["b"], (330, 398))
    cv.res((230, 398), (330, 398), "Rb 1kΩ", -1)
    cv.wire((230, 398), (190, 398)); cv.term((190, 398), "GPIO 3.3V", "left")
    cv.lbl((640, 300), "Ib > Ic/10 才算饱和", BLUE, 15)
    cv.lbl((640, 322), "饱和后 Vce ≈ 0.2V", MUT, 15, "start", "normal")
    return cv

def c08():
    cv = Canvas()
    cv.vcc((300, 170), "+12V")
    cv.wire((300, 170), (640, 170), f=True)
    q = cv.pnp(470, 300, "Q1 S8550")
    xc = q["e"][0]
    cv.wire((xc, 170), q["e"], f=True)
    cv.wire(q["c"], (xc, 352), f=True)
    cv.box(xc - 42, 352, 84, 72, "负载")
    cv.wire((xc, 424), (xc, 448), f=True); cv.gnd((xc, 448))
    cv.wire(q["b"], (330, 300))
    cv.res((230, 300), (330, 300), "Rb 1kΩ", -1)
    cv.wire((230, 300), (190, 300)); cv.term((190, 300), "GPIO", "left")
    cv.lbl((640, 240), "发射极接电源", BLUE, 15)
    cv.lbl((640, 264), "基极拉低才导通", BLUE, 15)
    cv.lbl((640, 288), "（逻辑是反的）", MUT, 14, "start", "normal")
    return cv

def c09():
    cv = Canvas()
    cv.vcc((300, 170), "+12V")
    cv.wire((300, 170), (700, 170), f=True)
    q = cv.nmos(500, 352, "Q1 AO3400")
    xd = q["d"][0]
    cv.wire((xd, 170), (xd, 194), f=True)
    cv.box(xd - 38, 194, 76, 74, "负载")
    cv.wire((xd, 268), q["d"], f=True)
    cv.wire(q["s"], (xd, q["s"][1] + 24), f=True); cv.gnd((xd, q["s"][1] + 24))
    cv.wire(q["g"], (360, 352))
    cv.res((280, 352), (360, 352), "Rg 100Ω", -1)
    cv.wire((280, 352), (230, 352)); cv.term((230, 352), "GPIO", "left")
    cv.node((392, 352))
    cv.wire((392, 352), (392, 376))
    cv.res((392, 376), (392, 456), "10k 下拉", 1)
    cv.wire((392, 456), (392, 478)); cv.gnd((392, 478))
    cv.lbl((660, 300), "栅极必须下拉", ORA, 15)
    cv.lbl((660, 322), "否则一上电就误导通", MUT, 14, "start", "normal")
    return cv

def c10():
    cv = Canvas()
    cv.vcc((300, 160), "+5V")
    cv.wire((300, 160), (700, 160), f=True)
    q1 = cv.npn(430, 300, "Q1", flip=True)
    q2 = cv.npn(620, 300, "Q2")
    xc1, xc2 = q1["c"][0], q2["c"][0]
    # Rset 从电源到 Q1 集电极
    cv.wire((xc1, 160), (xc1, 172), f=True)
    cv.res((xc1, 172), (xc1, 246), "Rset 3.9kΩ", -1)
    cv.wire((xc1, 246), q1["c"], f=True)
    # 二极管接法：集电极短路到基极（从上方绕过）
    cv.wire((xc1, 248), (xc1, 226))
    cv.wire((xc1, 226), (500, 226))
    cv.wire((500, 226), (500, 300))
    # 基极相连
    cv.wire(q1["b"], q2["b"])
    cv.node((500, 300))
    # Q2 集电极接负载
    cv.wire((xc2, 246), q2["c"], f=True)
    cv.box(xc2 - 22, 176, 44, 58, "", "", fill="#eef4fb")
    cv.txt((xc2, 208), "负载", 14, TXT)
    cv.wire((xc2, 160), (xc2, 176), f=True)
    cv.wire(q1["e"], (q1["e"][0], q1["e"][1] + 22)); cv.gnd((q1["e"][0], q1["e"][1] + 22))
    cv.wire(q2["e"], (q2["e"][0], q2["e"][1] + 22)); cv.gnd((q2["e"][0], q2["e"][1] + 22))
    cv.node(q1["c"])
    cv.lbl((700, 300), "Q2 复制 Q1 的电流", BLUE, 15)
    cv.lbl((700, 322), "I ≈ (5−0.7)/Rset ≈ 1.1mA", MUT, 15, "start", "normal")
    return cv

# ---------- 04 RC ----------
def c11():
    cv = Canvas(); x = 340
    cv.vcc((x, 168), "+5V")
    cv.wire((x, 168), (x, 190), f=True)
    cv.res((x, 190), (x, 300), "R 100kΩ")
    cv.wire((x, 300), (x, 340), f=True); cv.node((x, 334))
    cv.cap((x, 340), (x, 430), "C 10µF", -1)
    cv.wire((x, 430), (x, 462), f=True); cv.gnd((x, 462))
    cv.wire((x, 334), (600, 334), f=True)
    cv.lbl((608, 328), "Vout：慢慢往上爬", BLUE)
    cv.node((x, 334))
    cv.lbl((608, 356), "τ = RC = 1 秒", MUT, 15, "start", "normal")
    return cv

def c12():
    cv = Canvas()
    cv.vcc((260, 168), "+5V")
    cv.wire((260, 168), (260, 190), f=True)
    cv.res((260, 190), (260, 290), "上拉 10k", 1)
    cv.wire((260, 290), (260, 330), f=True); cv.node((260, 330))
    cv.sw((260, 340), (260, 400), False, "按键")
    cv.wire((260, 330), (260, 340))
    cv.wire((260, 400), (260, 430), f=True); cv.gnd((260, 430))
    cv.wire((260, 330), (420, 330), f=True)
    cv.res((420, 330), (520, 330), "R 10k", -1)
    cv.wire((520, 330), (600, 330), f=True); cv.node((560, 330))
    cv.wire((560, 330), (560, 366))
    cv.cap((560, 366), (560, 436), "C 100nF", 1)
    cv.wire((560, 436), (560, 462)); cv.gnd((560, 462))
    cv.wire((600, 330), (640, 330), f=True)
    cv.box(640, 300, 120, 60, "74HC14", "施密特", c=BLUE)
    cv.wire((760, 330), (830, 330), f=True)
    cv.lbl((838, 324), "给 MCU", BLUE, 15)
    cv.lbl((838, 350), "干干净净", MUT, 14, "start", "normal")
    cv.lbl((330, 250), "τ = 10k × 100nF = 1ms", MUT, 15, "start", "normal")
    return cv

def c13():
    cv = Canvas()
    cv.term((120, 300), "输入 Vin", "left")
    cv.wire((120, 300), (220, 300), f=True)
    cv.res((220, 300), (360, 300), "R 1kΩ", -1)
    cv.wire((360, 300), (430, 300), f=True)
    cv.wire((430, 300), (430, 320)); cv.node((430, 300))
    cv.cap((430, 320), (430, 400), "C 100nF", 1)
    cv.wire((430, 400), (430, 430)); cv.gnd((430, 430))
    cv.wire((430, 300), (760, 300), f=True)
    cv.lbl((768, 294), "输出 = 去掉高频毛刺", BLUE)
    cv.lbl((150, 212), "截止频率 fc = 1/(2πRC) ≈ 1.6kHz", MUT, 15, "start", "normal")
    cv.lbl((150, 236), "低于 fc 的通过，高于 fc 的衰减", MUT, 15, "start", "normal")
    return cv

# ---------- 05 电源 ----------
def c14():
    cv = Canvas()
    cv.term((110, 270), "+9V 输入", "left")
    cv.wire((110, 270), (200, 270), f=True); cv.node((200, 270))
    cv.cp((200, 270), (200, 370), "100µF", 1)
    cv.wire((200, 370), (200, 400)); cv.gnd((200, 400))
    cv.wire((200, 270), (360, 270), f=True)
    cv.box(360, 230, 180, 80, "7805", "线性稳压", c=BLUE)
    cv.txt((370, 268), "IN", 12, MUT, "start"); cv.txt((530, 268), "OUT", 12, MUT, "end")
    cv.txt((450, 340), "GND", 12, MUT)
    cv.wire((450, 310), (450, 350)); cv.gnd((450, 350))
    cv.wire((540, 270), (640, 270), f=True); cv.node((640, 270))
    cv.cp((640, 270), (640, 370), "10µF", 1)
    cv.wire((640, 370), (640, 400)); cv.gnd((640, 400))
    cv.wire((640, 270), (760, 270), f=True)
    cv.lbl((768, 264), "+5V 输出", GRN)
    cv.lbl((768, 290), "压差需 ≥2V", MUT, 14, "start", "normal")
    return cv

def c15():
    cv = Canvas()
    cv.term((100, 260), "+12V", "left")
    cv.wire((100, 260), (180, 260), f=True)
    cv.box(180, 232, 90, 56, "开关", "MOS", c=BLUE)
    cv.wire((270, 260), (400, 260), f=True); cv.node((330, 260))
    cv.res((400, 260), (500, 260), "L 22µH", -1)
    cv.wire((500, 260), (600, 260), f=True); cv.node((560, 260))
    # 续流：阳极接地，阴极朝开关节点
    cv.diode((330, 352), (330, 260), "D1 肖特基", 1)
    cv.wire((330, 352), (330, 376)); cv.gnd((330, 376))
    cv.cp((560, 260), (560, 356), "C 220µF", 1)
    cv.wire((560, 356), (560, 392)); cv.gnd((560, 392))
    cv.wire((600, 260), (700, 260), f=True)
    cv.res((700, 260), (700, 360), "RL", 1)
    cv.wire((700, 360), (700, 392), f=True); cv.gnd((700, 392))
    cv.lbl((330, 232), "阴极朝上", MUT, 14, "start", "normal")
    cv.lbl((430, 470), "Vout ≈ D × Vin（D 是占空比）", MUT, 15, "middle", "normal")
    return cv

def c16():
    cv = Canvas()
    cv.vcc((260, 170), "+5V")
    cv.wire((260, 170), (860, 170), f=True)
    cv.node((330, 170)); cv.wire((330, 170), (330, 200))
    cv.cap((330, 200), (330, 270), "0.1µF", 1)
    cv.wire((330, 270), (330, 296)); cv.gnd((330, 296))
    cv.lbl((306, 232), "紧挨芯片引脚", BLUE, 14, "end")
    cv.node((600, 170)); cv.wire((600, 170), (600, 200))
    cv.cap((600, 200), (600, 270), "10µF", 1)
    cv.wire((600, 270), (600, 296)); cv.gnd((600, 296))
    cv.lbl((576, 236), "入口储能", BLUE, 14, "end")
    cv.wire((800, 170), (800, 210))
    cv.box(730, 210, 180, 120, "芯片", "VCC / GND", c=BLUE)
    cv.wire((775, 330), (775, 356)); cv.gnd((775, 356))
    cv.lbl((620, 400), "去耦电容要贴近引脚，回路面积越小越好", MUT, 15, "middle", "normal")
    return cv

# ---------- 06 比较器/振荡/接口 ----------
def c17():
    cv = Canvas()
    op = cv.opamp(460, 300)
    cv.vcc((150, 170), "+5V")
    cv.wire((150, 170), (860, 170), f=True)
    # 基准分压（给 − 端）
    cv.wire((150, 170), (150, 190), f=True)
    cv.res((150, 190), (150, 340), "R1 10k", 1)
    cv.wire((150, 340), (150, 360), f=True); cv.node((150, 360))
    cv.res((150, 380), (150, 430), "R2 10k", 1)
    cv.wire((150, 360), (150, 380))
    cv.wire((150, 430), (150, 452), f=True); cv.gnd((150, 452))
    cv.wire((150, 360), (420, 360), f=True); cv.wire((420, 360), (420, 328)); cv.wire((420, 328), op["n"])
    cv.lbl((196, 392), "基准 2.5V（R1=R2 时）", MUT, 15, "start", "normal")
    # 信号进 + 端
    cv.term((300, 272), "信号输入", "left")
    cv.wire((300, 272), (400, 272), f=True); cv.wire((400, 272), op["p"]); cv.node((400, 272))
    # 正反馈（迟滞）
    cv.wire((700, 300), (700, 230), f=True)
    cv.res((700, 230), (580, 230), "R 1M 正反馈", -1)
    cv.wire((580, 230), (400, 230), f=True); cv.wire((400, 230), (400, 272), f=True)
    # 上拉（集电极开路必须）
    cv.wire((800, 170), (800, 190), f=True)
    cv.res((800, 190), (800, 272), "上拉 10k", 1)
    cv.wire((800, 272), (800, 300), f=True)
    cv.wire(op["o"], (800, 300)); cv.node((700, 300)); cv.node((800, 300))
    cv.wire((800, 300), (900, 300), f=True)
    cv.lbl((908, 294), "输出", BLUE)
    cv.lbl((430, 440), "正反馈让上行/下行阈值不一样，信号在阈值附近抖动也不会乱跳", MUT, 15, "middle", "normal")
    return cv

def c18():
    cv = Canvas()
    cv.box(470, 200, 190, 200, "", "", c=BLUE)
    cv.txt((565, 296), "NE555", 20, TXT, "middle", "bold")
    cv.txt((480, 266), "7", 13, MUT, "start")
    cv.txt((480, 366), "2/6", 13, MUT, "start")
    cv.txt((650, 306), "3", 13, MUT, "end")
    cv.txt((572, 216), "8", 13, MUT, "start")
    cv.txt((572, 392), "1", 13, MUT, "start")
    cv.vcc((565, 160), "+5V")
    cv.wire((565, 160), (565, 200), f=True)
    cv.wire((565, 400), (565, 418)); cv.gnd((565, 418))
    # R1 从电源到 7 脚
    cv.vcc((400, 170), "+5V")
    cv.wire((400, 170), (400, 180))
    cv.res((400, 180), (400, 254), "R1 10k", -1)
    cv.wire((400, 254), (400, 260), f=True); cv.node((400, 260))
    cv.wire((400, 260), (470, 260))
    # R2 从 7 脚到 2/6 脚
    cv.res((400, 272), (400, 348), "R2 47k", -1)
    cv.wire((400, 260), (400, 272))
    cv.wire((400, 348), (400, 362), f=True); cv.node((400, 362))
    cv.wire((400, 362), (470, 362))
    # 定时电容
    cv.wire((400, 362), (400, 374), f=True)
    cv.cp((400, 374), (400, 446), "C 10µF", 1)
    cv.wire((400, 446), (400, 464)); cv.gnd((400, 464))
    # 输出
    cv.wire((660, 300), (830, 300), f=True)
    cv.lbl((838, 294), "3 脚：方波输出", BLUE)
    cv.lbl((838, 320), "→ 蜂鸣器 / LED", MUT, 14, "start", "normal")
    return cv

def c19():
    cv = Canvas()
    cv.term((110, 240), "MCU 输出", "left")
    cv.wire((110, 240), (200, 240), f=True)
    cv.res((200, 240), (300, 240), "R 390Ω", -1)
    cv.wire((300, 240), (370, 240), f=True)
    cv.box(370, 200, 200, 150, "", "", c=BLUE)
    cv.txt((424, 228), "LED", 13, MUT, "middle")
    cv.led((420, 238), (420, 306))
    cv.it.append(f'<line x1="470" y1="192" x2="470" y2="358" stroke="{INK}" stroke-width="1.6" stroke-dasharray="6 5"/>')
    # 光敏三极管（竖向小管子）
    cv.it.append(f'<circle cx="522" cy="278" r="19" fill="#fff" stroke="{INK}" stroke-width="2.2"/>')
    cv.wire((512, 262), (512, 294), INK, 3.2)
    cv.wire((512, 268), (530, 258)); cv.wire((512, 288), (530, 298))
    cv.poly([(524, 296), (516, 292), (522, 286)], INK)
    cv.txt((522, 236), "光敏管", 13, MUT, "middle")
    cv.txt((470, 384), "隔离带：两边不共地", 13, MUT, "middle")
    cv.txt((376, 234), "1", 12, MUT, "start")
    cv.txt((376, 306), "2", 12, MUT, "start")
    cv.txt((564, 246), "4", 12, MUT, "end")
    cv.txt((564, 306), "3", 12, MUT, "end")
    # 输入侧：阴极回流接地
    cv.wire((370, 302), (300, 302), f=True); cv.wire((300, 302), (300, 340), f=True); cv.gnd((300, 340))
    # 输出侧：集电极上拉 5V，发射极接地
    cv.vcc((660, 150), "+5V")
    cv.wire((660, 150), (660, 160), f=True)
    cv.res((660, 160), (660, 240), "上拉 10k", 1)
    cv.wire((660, 240), (660, 250), f=True)
    cv.wire((570, 250), (660, 250)); cv.node((660, 250))
    cv.wire((660, 250), (780, 250), f=True)
    cv.lbl((788, 244), "输出（反相）", BLUE)
    cv.wire((570, 310), (620, 310)); cv.wire((620, 310), (620, 348)); cv.gnd((620, 348))
    cv.lbl((700, 300), "右边用自己的电源", MUT, 14, "start", "normal")
    cv.lbl((700, 322), "和左边完全隔开", MUT, 14, "start", "normal")
    return cv

def c20():
    cv = Canvas()
    cv.vcc((340, 160), "+12V")
    cv.wire((340, 160), (600, 160), f=True)
    for (x, y, n) in ((440, 220, "Q1"), (600, 220, "Q2"), (440, 400, "Q3"), (600, 400, "Q4")):
        cv.box(x - 34, y - 26, 68, 52, n, "", c=BLUE)
    cv.wire((440, 246), (440, 300), f=True); cv.wire((600, 246), (600, 300))
    cv.wire((440, 320), (440, 374)); cv.wire((600, 320), (600, 374), f=True)
    cv.it.append(f'<circle cx="520" cy="310" r="34" fill="#fff" stroke="{INK}" stroke-width="2.6"/>')
    cv.txt((520, 318), "M", 22, TXT, "middle", "bold")
    cv.wire((440, 300), (486, 300), f=True); cv.wire((554, 300), (600, 300), f=True)
    cv.wire((440, 320), (486, 320)); cv.wire((554, 320), (600, 320))
    cv.wire((440, 194), (440, 160), f=True); cv.wire((600, 194), (600, 160))
    cv.wire((440, 426), (440, 462)); cv.gnd((440, 462))
    cv.wire((600, 426), (600, 462), f=True); cv.gnd((600, 462))
    cv.lbl((700, 250), "Q1+Q4 导通 → 正转", BLUE, 14)
    cv.lbl((700, 272), "Q2+Q3 导通 → 反转", BLUE, 14)
    cv.lbl((700, 300), "同侧同时导通 = 短路", ORA, 14)
    return cv

reg("01-电阻基础", "01", "电阻分压", c01,
    "电阻分压：把高电压按比例降下来",
    "R1、R2 串在一起，中间那一点的电压只跟两个阻值的比例有关",
    [(1, "Vout = Vin × R2/(R1+R2)，例：5 × 3.3/(1.7+3.3) = 3.3V"),
     (2, "分压电流 = 5V/5k = 1mA；负载要 ≥10kΩ 才不影响结果"),
     (3, "接 LED、继电器这种吃电流的负载会立刻掉压，得用三极管或 LDO")])
reg("01-电阻基础", "02", "LED限流电阻", c02,
    "LED 限流电阻：LED 靠电流驱动，不靠电压",
    "串一只电阻把电流卡在 5~20mA，否则 LED 要么不亮要么烧",
    [(1, "R = (Vcc − Vf)/I，例：(5−2)/220 = 13.6mA"),
     (2, "红色 Vf≈2V，蓝/白 Vf≈3.2V；电流一般取 5~20mA"),
     (3, "LED 长脚是阳极（接正），短脚阴极接地；接反不亮但不烧")])
reg("02-二极管", "03", "二极管防反接", c03,
    "二极管防反接：接反了也不烧板子",
    "电源入口串一只二极管，电流只能朝一个方向走",
    [(1, "正接：正常供电，代价是压降 0.7V（肖特基 0.3V）"),
     (2, "反接：二极管截止，整机断电，芯片安全"),
     (3, "大电流场合发热明显，1A 时 0.7W；可用 PMOS 防反接，压降几乎为 0")])
reg("02-二极管", "04", "齐纳稳压", c04,
    "齐纳（稳压）二极管：简单粗暴地卡住电压",
    "稳压管反着接，超过它的稳压值就导通，把电压钳在那儿",
    [(1, "R = (Vin − Vz)/(Iz + IL)，Iz 取 5~10mA 才稳"),
     (2, "空载时电流全部灌进稳压管，所以 R 不能太小，否则烧管"),
     (3, "只适合小电流（几十 mA）；电流一大就用 78xx 或 LDO")])
reg("02-二极管", "05", "继电器续流二极管", c05,
    "续流二极管：保护三极管不被线圈“反噬”",
    "继电器/电机断电瞬间，线圈会产生反向高压，二极管给它一条泄放的路",
    [(1, "二极管反向并联在线圈两端，阴极朝 +12V"),
     (2, "没有它，断电瞬间几百伏尖峰会击穿三极管（常见炸管原因）"),
     (3, "用 1N4148（小电流）或 1N4007；响应速度要求高就用肖特基")])
reg("02-二极管", "06", "二极管OR供电", c06,
    "二极管 OR：谁有电就用谁",
    "两路电源各串一只二极管，接到同一个点上，自动选电压高的那路",
    [(1, "输出 = 较高那路 −0.7V；另一只自动反偏截止，不会倒灌"),
     (2, "常见于 USB + 电池双供电、主备电源切换"),
     (3, "压降会损失能量；要求高就用理想二极管芯片（MOS 方案）")])
reg("03-三极管与MOS", "07", "NPN低边开关", c07,
    "NPN 三极管开关（低边开关）",
    "用小电流的 GPIO 控制大电流的负载，开关放在负载和地之间",
    [(1, "Ic = β × Ib；工程上取 Ib = Ic/10，保证深度饱和"),
     (2, "Rb = (Vgpio − 0.7)/Ib，例：3.3V 驱 100mA 负载取 1kΩ"),
     (3, "饱和后 Vce≈0.2V，会有少量发热；大电流要换 MOS")])
reg("03-三极管与MOS", "08", "PNP高边开关", c08,
    "PNP高边开关",
    "开关放在电源侧，控制“给不给电”，负载一端始终接地",
    [(1, "基极拉低（<0.7V）导通，拉高关断 —— 逻辑是反的"),
     (2, "GPIO 是 3.3V、电源是 12V 时不能直连，要用 NPN 反相驱动"),
     (3, "高边开关的好处：负载外壳不带电，检修安全")])
reg("03-三极管与MOS", "09", "MOS低边开关", c09,
    "MOS 管开关（低边）",
    "栅极几乎不吃电流，同样电流下发热比三极管小得多",
    [(1, "栅极串 100Ω 抑制振铃，栅极必须加 10k 下拉（否则上电误导通）"),
     (2, "选型看 Rds(on) 和 Vgs(th)：3.3V 驱动要选“逻辑电平”MOS"),
     (3, "源极接地（低边）才好驱动；放高边需要自举或专用驱动")])
reg("03-三极管与MOS", "10", "镜像恒流源", c10,
    "镜像恒流源：用一只电阻定电流",
    "Q1 自己接成二极管当基准，Q2 复制它的电流，负载电流不随负载变",
    [(1, "I ≈ (Vcc − 0.7)/Rset，例：(5−0.7)/3.9k ≈ 1.1mA"),
     (2, "两只管子要同型号、同批次、同温度，最好做在同一芯片里"),
     (3, "精度一般（±10%），要求高就用运放 + 采样电阻或恒流 IC")])
reg("04-RC与滤波", "11", "RC延时", c11,
    "RC延时：电容“慢慢充电”",
    "上电后电压不是立刻到位，而是按指数曲线往上爬",
    [(1, "τ = R×C，1τ 到 63%，3τ 到 95%，5τ 基本充满"),
     (2, "例：100k × 10µF = 1 秒，可做上电复位、软启动、渐亮"),
     (3, "后面接 CMOS 输入必须加施密特，否则慢边沿会让芯片自激")])
reg("04-RC与滤波", "12", "按键硬件消抖", c12,
    "按键硬件消抖：一次按下只算一次",
    "机械触点会弹跳几毫秒，RC 把它抹平，施密特再把边沿修陡",
    [(1, "τ = 10k × 100nF = 1ms，正好盖住弹跳时间"),
     (2, "上拉 10k 保证松开时是高电平；按下时被拉到地"),
     (3, "软件消抖（延时 10~20ms 再读）也能解决，硬件消抖更省 CPU")])
reg("04-RC与滤波", "13", "RC低通滤波", c13,
    "RC 低通：把高频毛刺抹掉",
    "电阻串、电容并，高频被电容“短路”到地，低频照常通过",
    [(1, "fc = 1/(2πRC)，例：1k × 100nF ≈ 1.6kHz"),
     (2, "常见用途：ADC 采样前、传感器信号、电源纹波"),
     (3, "一阶滤波衰减很慢（每十倍频 20dB），要求高要做二阶或加运放")])
reg("05-电源与稳压", "14", "7805线性稳压", c14,
    "78xx / LDO 线性稳压",
    "输入高一点、输出稳在 5V，外围只要两只电容",
    [(1, "压差要够：7805 需 ≥2V，LDO 只要 0.1~0.5V"),
     (2, "发热 P = (Vin−Vout)×I，例：12→5V、0.5A 就是 3.5W，必须加散热片"),
     (3, "输入输出都要电容（0.33µF / 0.1µF），否则可能自激振荡")])
reg("05-电源与稳压", "15", "Buck降压", c15,
    "Buck降压：效率 90% 的“开关电源”",
    "开关快速通断 + 电感储能 + 二极管续流，把高压切成低压",
    [(1, "Vout ≈ D × Vin（D 是占空比），12V→5V 需要 D≈42%"),
     (2, "二极管必须是肖特基（开关速度快、压降低）"),
     (3, "布局是生死线：输入电容、电感、二极管回路要尽量短粗")])
reg("05-电源与稳压", "16", "去耦电容", c16,
    "去耦电容：芯片旁边那两只小电容",
    "芯片瞬间吃电流时，由就近的电容先顶上，避免电源被拉塌",
    [(1, "每个电源引脚旁 0.1µF（高频），电源入口 10µF（储能）"),
     (2, "必须就近放置，引脚到电容的回路越短越好"),
     (3, "少了它：芯片随机复位、通信误码、ADC 跳数 —— 最难查的故障")])
reg("06-比较器与接口", "17", "比较器迟滞", c17,
    "比较器 + 迟滞：判断“过没过线”",
    "一个输入接基准，另一个接信号；输出只有高、低两种状态",
    [(1, "加正反馈（1M）形成迟滞：上行阈值 ≠ 下行阈值，避免抖动"),
     (2, "LM393 是集电极开路输出，必须外接上拉电阻"),
     (3, "比较器不是运放：不要拿它做线性放大")])
reg("06-比较器与接口", "18", "555无稳振荡", c18,
    "555 无稳振荡：自己产生方波",
    "两只电阻给电容充电/放电，输出脚不停翻转",
    [(1, "f = 1.44/((R1+2R2)×C)，例：10k/47k/10µF ≈ 1.4Hz（闪灯）"),
     (2, "占空比 = (R1+R2)/(R1+2R2)，永远大于 50%"),
     (3, "5 脚悬空即可；要求高稳定性用晶振或单片机 PWM")])
reg("06-比较器与接口", "19", "光耦隔离", c19,
    "光耦隔离：强弱电各过各的",
    "里面一只 LED 照一只光敏三极管，靠光传信号，两边不共地",
    [(1, "输入侧串限流电阻：(5−1.2)/10mA ≈ 380Ω，取 390Ω"),
     (2, "输出侧是光敏三极管，集电极要上拉，逻辑可能是反的"),
     (3, "关键参数 CTR（电流传输比），会随温度和时间衰减")])
reg("06-比较器与接口", "20", "H桥正反转", c20,
    "H 桥：让电机正转、反转",
    "四只开关组成 H 形，对角两只同时导通，电机两端极性就翻转",
    [(1, "Q1+Q4 导通正转，Q2+Q3 导通反转，全关是刹车/停止"),
     (2, "同侧上下同时导通 = 电源短路，必须做死区或互锁"),
     (3, "驱动感性负载还要加续流二极管；现成方案是 L298N、DRV8871")])

# =====================================================================
def main():
    cards = {}
    for c in CIRCUITS:
        svg = doc(c["title"], c["subtitle"], c["draw"](), c["notes"],
                  "基础电路图册 · " + c["cat"] + " · 双击 svg 用浏览器打开，可放大不失真")
        d = os.path.join(ROOT, c["cat"])
        os.makedirs(d, exist_ok=True)
        fn = f'{c["idx"]}-{c["name"]}.svg'
        with open(os.path.join(d, fn), "w", encoding="utf-8") as fh:
            fh.write(svg)
        cards.setdefault(c["cat"], []).append((c, f'{c["cat"]}/{fn}'))
    # 目录页
    NET = {}
    nf = os.path.join(ROOT, "网表.json")
    if os.path.exists(nf):
        with open(nf, encoding="utf-8") as fh:
            NET = json.load(fh)
    css = """
    *{box-sizing:border-box}body{margin:0;background:#f2f4f7;color:#1f2733;
    font-family:'Microsoft YaHei','PingFang SC',sans-serif}
    header{padding:34px 48px 18px}h1{margin:0;font-size:30px}
    header p{margin:8px 0 0;color:#6b7785;font-size:15px}
    h2{margin:34px 48px 14px;font-size:21px;border-left:5px solid #2b6cb0;padding-left:10px}
    .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(430px,1fr));gap:20px;padding:0 48px}
    .card{background:#fff;border:1px solid #e2e7ee;border-radius:10px;overflow:hidden;position:relative;
    box-shadow:0 1px 3px rgba(20,30,50,.06)}
    .card img{width:100%;display:block;border-bottom:1px solid #eef1f5;cursor:zoom-in}
    .card:hover img{filter:brightness(.97)}
    .zoom{position:absolute;top:8px;right:8px;background:rgba(20,30,50,.6);color:#fff;
    font-size:12px;line-height:1;padding:5px 9px;border-radius:20px;pointer-events:none}
    #lb{position:fixed;inset:0;background:rgba(14,19,28,.94);display:none;z-index:99}
    #lb.on{display:flex;flex-direction:column}
    #lb .bar{padding:10px 18px;color:#c7d2de;font-size:13px;display:flex;gap:16px;
    align-items:center;border-bottom:1px solid rgba(255,255,255,.08)}
    #lb .bar b{color:#fff;font-size:15px}
    #lb .bar a{color:#8ab4f8;text-decoration:none}
    #lb .bar span{margin-left:auto;color:#8894a3}
    #lb .wrap{flex:1;overflow:auto;padding:16px;text-align:center;line-height:0}
    #lb img{background:#fff;border-radius:4px;box-shadow:0 12px 50px rgba(0,0,0,.55);
    display:inline-block;vertical-align:top;cursor:zoom-out}
    .cap{padding:12px 16px 16px}.cap b{font-size:16px}
    .cap span{display:block;color:#6b7785;font-size:13px;margin-top:3px}
    .f{margin-top:6px;font-size:13px;color:#2b6cb0}
    .k{margin-top:4px;font-size:13px;color:#c05621}
    .cj{margin-top:10px;padding-top:9px;border-top:1px dashed #e2e7ee;display:flex;
    align-items:center;gap:8px;flex-wrap:wrap}
    .cj a,.cj button{font:13px/1.2 inherit;padding:6px 11px;border-radius:6px;cursor:pointer;
    border:1px solid #2b6cb0;background:#2b6cb0;color:#fff;text-decoration:none}
    .cj button{background:#fff;color:#2b6cb0}
    .cj button.ok{background:#2f855a;border-color:#2f855a;color:#fff}
    .cj i{font-style:normal;font-size:12px;color:#9aa5b1}
    footer{padding:30px 48px;color:#9aa5b1;font-size:13px}
    """
    body = [f'<header><h1>基础电路图册</h1><p>共 {len(CIRCUITS)} 个电路，按 6 类整理。'
            f'图片全部是矢量 SVG，双击可单独放大查看；本页可直接用浏览器打开。</p>'
            f'<p style="margin-top:10px;padding:10px 14px;background:#fff7ed;border-left:4px solid #c05621;'
            f'border-radius:0 6px 6px 0;color:#7b341e;font-size:15px">'
            f'<b>怎么看电流：</b>图上橙色流动虚线 + 箭头就是电流走的路，会自己动。'
            f'<b>没有橙色虚线的支路 = 这一时刻没有电流</b>（比如 Buck 的续流二极管在开关导通时不流、'
            f'空载时负载电阻不流）。放大后动画照常流动。</p></header>']
    for cat in sorted(cards):
        body.append(f"<h2>{cat}</h2><div class='grid'>")
        for c, path in cards[cat]:
            panel = ""
            key = f'{c["idx"]}-{c["name"]}'
            if key in NET:
                import urllib.parse
                q = urllib.parse.quote(NET[key], safe="")
                url = "https://www.falstad.com/circuit/circuitjs.html?cct=" + q
                panel = (f"<div class='cj'><a href=\"{url}\" target=\"_blank\" rel=\"noreferrer\">"
                         f"在 CircuitJS 打开</a>"
                         f"<button class='copy' data-n=\"{esc(key)}\">复制网表</button>"
                         f"<i>或用 CircuitJS 的 文件→打开 选 {esc(key)}.txt</i></div>")
            body.append(f"""<div class='card'><img src="{path}" alt="{c['name']}"><span class='zoom'>⤢ 点击放大</span>
<div class='cap'><b>{c['idx']} {c['name']}</b><span>{c['subtitle']}</span>
<div class='f'>{c['notes'][0][1]}</div><div class='k'>注意：{c['notes'][2][1]}</div>{panel}</div></div>""")
        body.append("</div>")
    body.append("<footer>由本地脚本 生成脚本/gen.py + genjs.py 生成；改脚本即可增删电路、改网表。</footer>")
    body.append("""<div id="lb"><div class="bar"><b id="lbt"></b><a id="lba" target="_blank"
rel="noreferrer">在新标签单独打开</a><span>滚轮缩放 · 双击复位 · Esc 关闭</span></div>
<div class="wrap" id="lbw"><img id="lbi" alt=""></div></div>""")
    js = ("<script>const NETS=" + json.dumps(NET, ensure_ascii=False) +
          ";document.querySelectorAll('button.copy').forEach(b=>{b.onclick=()=>{"
          "const t=NETS[b.dataset.n]||'';const done=()=>{b.textContent='已复制';b.classList.add('ok');"
          "setTimeout(()=>{b.textContent='复制网表';b.classList.remove('ok')},1200)};"
          "if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done).catch(()=>{"
          "const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();"
          "document.execCommand('copy');a.remove();done()})}else{"
          "const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();"
          "document.execCommand('copy');a.remove();done()}}});"
          # ---- 点击放大查看 ----
          "const W0=1180,H0=740;let S=1,base=1;"
          "const lb=document.getElementById('lb'),lbi=document.getElementById('lbi'),"
          "lbw=document.getElementById('lbw'),lbt=document.getElementById('lbt'),lba=document.getElementById('lba');"
          "function apply(){lbi.style.width=(W0*S)+'px';lbi.style.height=(H0*S)+'px'}"
          "function fit(){base=Math.min(1,(lbw.clientWidth-32)/W0);S=base;apply()}"
          "function open(src,title){lbi.src=src;lbi.alt=title;lba.href=src;lbt.textContent=title;"
          "lb.classList.add('on');document.body.style.overflow='hidden';fit();lbw.scrollTop=0;lbw.scrollLeft=0}"
          "function close(){lb.classList.remove('on');document.body.style.overflow='';lbi.src=''}"
          "document.querySelectorAll('.card img').forEach(im=>im.addEventListener('click',"
          "()=>{const b=im.closest('.card').querySelector('.cap b');"
          "open(im.getAttribute('src'),b?b.textContent:im.alt)}));"
          "lbi.addEventListener('dblclick',fit);"
          "lbw.addEventListener('wheel',e=>{e.preventDefault();const r=e.deltaY<0?1.12:1/1.12;"
          "S=Math.min(4,Math.max(0.3,S*r));apply();},{passive:false});"
          "lbw.addEventListener('click',e=>{if(e.target===lbw)close()});"
          "document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});"
          "</script>")
    html = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
            f'<title>基础电路图册</title><style>{css}</style><body>' + "".join(body) + js + "</body></html>")
    with open(os.path.join(ROOT, "总目录.html"), "w", encoding="utf-8") as fh:
        fh.write(html)
    print("生成完成：", len(CIRCUITS), "个电路")
    for cat in sorted(cards):
        print(" ", cat, len(cards[cat]))

if __name__ == "__main__":
    main()
