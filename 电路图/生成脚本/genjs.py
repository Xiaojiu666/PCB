# -*- coding: utf-8 -*-
"""把图册里的 20 个电路改写成 CircuitJS(circuitjs.html) 可直接导入的 .txt 网表。
坐标约定：x 右增，y 下增，栅格 16px。母线 TOP=96/112，GND=288/384。
"""
import os, json, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HDR = "$ 1 0.000005 10.20027730826997 50 5 50"


def num(v):
    """不用科学计数法，避免 1e-07 这种写法在不同版本里解析歧义。"""
    if v == int(v):
        return str(int(v))
    s = ("%.9f" % v).rstrip("0")
    return s.rstrip(".")


class CJ:
    """极简网表构造器，dx 用于把多个电路拼到一张画布上自检。
    CircuitJS 只在导线端点与元件接线柱重合处建立连接，所以 dump() 会
    把所有落在导线中间的接线柱自动拆成独立线段。"""

    def __init__(self, dx=0):
        self.dx = dx
        self.L = []      # 元件行
        self.WS = []     # 导线原始段
        self.P = []      # 接线柱坐标

    # --- 基础 ---
    def w(self, x1, y1, x2, y2):
        self.WS.append((x1 + self.dx, y1, x2 + self.dx, y2))

    def _post(self, x, y):
        self.P.append((x + self.dx, y))

    def _line(self, s):
        self.L.append(s)

    def g(self, x, y):
        self._post(x, y)
        self._line("g %d %d %d %d 0" % (x + self.dx, y, x + self.dx, y + 16))

    def txt(self, x, y, s, size=13):
        self._line("x %d %d %d %d 0 %d %s" % (x + self.dx, y, x + self.dx, y, size, s))

    # --- 元件 ---
    def v(self, x, y1, y2, val, wave=0, freq=60, duty=0.5):
        # y1 = 下端(负极/参考)，y2 = 上端(正极)
        self._post(x, y1)
        self._post(x, y2)
        self._line("v %d %d %d %d 0 %d %s %s 0 0 %s" %
                   (x + self.dx, y1, x + self.dx, y2, wave, num(freq), num(val), num(duty)))

    def r(self, x1, y1, x2, y2, ohm):
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("r %d %d %d %d 0 %s" % (x1 + self.dx, y1, x2 + self.dx, y2, num(ohm)))

    def c(self, x1, y1, x2, y2, farad):
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("c %d %d %d %d 0 %s 0 0" % (x1 + self.dx, y1, x2 + self.dx, y2, num(farad)))

    def l(self, x1, y1, x2, y2, henry):
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("l %d %d %d %d 0 %s 0" % (x1 + self.dx, y1, x2 + self.dx, y2, num(henry)))

    def d(self, x1, y1, x2, y2):
        # p1=阳极 p2=阴极（三角指向 p2）
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("d %d %d %d %d 2 default" % (x1 + self.dx, y1, x2 + self.dx, y2))

    def z(self, x1, y1, x2, y2, v):
        # p2=阴极
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("z %d %d %d %d 2 default %s" %
                   (x1 + self.dx, y1, x2 + self.dx, y2, num(v)))

    def led(self, x1, y1, x2, y2, r=1, g=0, b=0, imax=0.01):
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("162 %d %d %d %d 2 default %s %s %s %s" %
                   (x1 + self.dx, y1, x2 + self.dx, y2, num(r), num(g), num(b), num(imax)))

    def sw(self, x1, y1, x2, y2, closed=False):
        self._post(x1, y1)
        self._post(x2, y2)
        self._line("s %d %d %d %d 0 %d false" % (x1 + self.dx, y1, x2 + self.dx, y2, 1 if closed else 0))

    def _bj(self, x, y, dirn, pnp):
        self._line("t %d %d %d %d 0 %d 0 0 100" %
                   (x + self.dx, y, x + dirn * 32 + self.dx, y, -1 if pnp else 1))
        C = (x + dirn * 32, y - 16 * dirn * (1 if not pnp else -1))
        E = (x + dirn * 32, y + 16 * dirn * (1 if not pnp else -1))
        self._post(C[0], C[1])
        self._post(E[0], E[1])
        self._post(x, y)
        return C, E, (x, y)

    def npn(self, x, y):
        """基极在 (x,y)，管子朝右。返回 (C, E, B)。"""
        return self._bj(x, y, 1, False)

    def pnp(self, x, y):
        return self._bj(x, y, 1, True)

    def npn_l(self, x, y):
        """基极在 (x,y)，管子朝左。返回 (C, E, B)。"""
        return self._bj(x, y, -1, False)

    def oa(self, x1, y1, x2, y2, gain=100000):
        self._post(x1, y1 - 8)
        self._post(x1, y1 + 8)
        self._post(x2, y2)
        self._line("a %d %d %d %d 0 15 -15 0 0 0 %s" %
                   (x1 + self.dx, y1, x2 + self.dx, y2, num(gain)))

    # --- 输出：把导线在接线柱处切开 ---
    def dump(self):
        posts = set(self.P)
        # 导线端点落在别的导线中间时也必须断开，否则 T 形接头不通
        for (x1, y1, x2, y2) in self.WS:
            posts.add((x1, y1))
            posts.add((x2, y2))
        segs = []
        for (x1, y1, x2, y2) in self.WS:
            if y1 == y2:
                lo, hi = min(x1, x2), max(x1, x2)
                cuts = [lo, hi] + [p[0] for p in posts if p[1] == y1 and lo < p[0] < hi]
                cuts = sorted(set(cuts))
                for a, b in zip(cuts, cuts[1:]):
                    segs.append(("h", a, y1, b))
            elif x1 == x2:
                lo, hi = min(y1, y2), max(y1, y2)
                cuts = [lo, hi] + [p[1] for p in posts if p[0] == x1 and lo < p[1] < hi]
                cuts = sorted(set(cuts))
                for a, b in zip(cuts, cuts[1:]):
                    segs.append(("v", x1, a, b))
            else:
                raise ValueError("非正交导线 %r" % ((x1, y1, x2, y2),))
        out = []
        seen = set()
        for s in segs:
            if s in seen:
                continue
            seen.add(s)
            if s[0] == "h":
                out.append("w %d %d %d %d 0" % (s[1], s[2], s[3], s[2]))
            else:
                out.append("w %d %d %d %d 0" % (s[1], s[2], s[1], s[3]))
        return HDR + "\n" + "\n".join(self.L + out) + "\n"


# =====================================================================
# 01 电阻分压
def c01(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 208, 10000)
    c.r(240, 208, 240, 304, 4700)
    c.w(240, 304, 240, 384)
    c.w(64, 384, 240, 384)
    c.g(160, 384)
    c.w(240, 208, 320, 208)
    c.txt(320, 200, "Vout=12*4.7/(10+4.7)=3.83V")
    return c.dump()


# 02 LED 限流
def c02(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5)
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 192, 220)
    c.led(240, 192, 240, 272)
    c.w(240, 272, 240, 384)
    c.w(64, 384, 240, 384)
    c.g(160, 384)
    return c.dump()


# 03 防反接
def c03(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 144, 9)
    c.w(64, 144, 208, 144)
    c.d(208, 144, 288, 144)
    c.w(288, 144, 352, 144)
    c.r(352, 144, 352, 288, 1000)
    c.w(352, 288, 352, 384)
    c.w(64, 384, 352, 384)
    c.g(240, 384)
    return c.dump()


# 04 齐纳稳压
def c04(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 192, 470)
    c.z(240, 304, 240, 192, 5.1)          # 阴极朝上(接 +12)
    c.w(240, 192, 336, 192)
    c.r(336, 192, 336, 304, 1000)
    c.w(336, 304, 336, 384)
    c.w(240, 304, 240, 384)
    c.w(64, 384, 336, 384)
    c.g(288, 384)
    c.txt(352, 176, "Vout≈5.1V")
    return c.dump()


# 05 电感反峰 / 续流二极管
def c05(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 240, 112)
    c.sw(240, 112, 240, 160, closed=False)
    c.l(240, 160, 240, 272, 1)
    c.w(240, 272, 240, 384)
    c.w(64, 384, 240, 384)
    c.d(304, 272, 304, 160)                # 阳极接地侧，阴极朝线圈正端
    c.w(240, 160, 304, 160)
    c.w(240, 272, 304, 272)
    c.g(160, 384)
    c.txt(64, 96, "点开关闭合再断开，看电感反峰被二极管吃掉")
    return c.dump()


# 06 二极管 OR
def c06(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5)
    c.w(64, 112, 208, 112)
    c.v(144, 384, 192, 3.3)
    c.w(144, 192, 208, 192)
    c.d(208, 112, 288, 112)
    c.d(208, 192, 288, 192)
    c.w(288, 112, 288, 192)
    c.w(288, 192, 352, 192)
    c.r(352, 192, 352, 304, 1000)
    c.w(352, 304, 352, 384)
    c.w(64, 384, 352, 384)
    c.g(240, 384)
    return c.dump()


# 07 NPN 低边开关
def c07(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 304, 112)
    c.r(304, 112, 304, 208, 330)
    C, E, B = c.npn(272, 224)
    c.w(E[0], E[1], E[0], 384)
    c.v(176, 384, 224, 3.3)
    c.r(176, 224, B[0], B[1], 10000)
    c.w(64, 384, 304, 384)
    c.g(240, 384)
    return c.dump()


# 08 PNP 高边开关
def c08(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 240, 112)
    C, E, B = c.pnp(208, 176)              # E=(240,160) 接 +12，C=(240,192) 接负载
    c.w(240, 112, E[0], E[1])
    c.r(C[0], C[1], C[0], 288, 1000)
    c.w(C[0], 288, C[0], 384)
    c.w(B[0], B[1], 144, 176)
    c.r(144, 176, 144, 288, 10000)
    c.w(144, 288, 144, 384)
    c.w(64, 384, C[0], 384)
    c.g(192, 384)
    return c.dump()


# 09 MOS 低边（用 NPN 代替）
def c09(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 304, 112)
    c.r(304, 112, 304, 208, 100)
    C, E, B = c.npn(272, 224)
    c.w(E[0], E[1], E[0], 384)
    c.v(176, 384, 224, 5)
    c.r(176, 224, B[0], B[1], 10000)
    c.w(64, 384, 304, 384)
    c.g(240, 384)
    c.txt(64, 88, "CircuitJS 无 MOS，用 NPN 代替：栅极=基极")
    return c.dump()


# 10 镜像恒流源
def c10(k=None):
    c = CJ(k or 0)
    c.v(64, 288, 96, 12)
    c.w(64, 96, 352, 96)
    c.w(64, 288, 352, 288)
    c.g(272, 288)
    # Q1：基极朝左
    C1, E1, B1 = c.npn(160, 208)
    c.r(192, 96, 192, 192, 1000)           # 参考电阻
    c.w(160, 208, 144, 208)
    c.w(144, 208, 144, 192)
    c.w(144, 192, 192, 192)                # B1 与 C1 短接
    c.w(E1[0], E1[1], E1[0], 288)
    # Q2：基极朝右
    C2, E2, B2 = c.npn_l(384, 208)
    c.r(352, 96, 352, 192, 1000)           # Q2 负载
    c.w(384, 208, 400, 208)
    c.w(400, 208, 400, 240)
    c.w(400, 240, 160, 240)                # 两只管子基极相连
    c.w(160, 240, 160, 208)
    c.w(E2[0], E2[1], E2[0], 288)
    c.txt(64, 80, "Q1 定电流 I=0.6mA，Q2 照抄一份")
    return c.dump()


# 11 RC 延时
def c11(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5)
    c.w(64, 112, 240, 112)
    c.sw(240, 112, 240, 160, closed=False)
    c.r(240, 160, 240, 224, 10000)
    c.w(240, 224, 320, 224)
    c.c(320, 224, 320, 320, 0.00001)
    c.w(320, 320, 320, 384)
    c.w(64, 384, 320, 384)
    c.g(200, 384)
    c.txt(336, 208, "10k*10uF=0.1s 才充到 63%")
    return c.dump()


# 12 按键消抖
def c12(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5)
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 176, 10000)
    c.w(240, 176, 304, 176)
    c.sw(304, 176, 304, 256, closed=False)
    c.w(304, 256, 304, 384)
    c.c(240, 176, 240, 272, 0.0000001)
    c.w(240, 272, 240, 384)
    c.w(64, 384, 304, 384)
    c.g(160, 384)
    return c.dump()


# 13 RC 低通滤波
def c13(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5, wave=1, freq=1000)   # 1kHz 正弦
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 192, 1000)
    c.w(240, 192, 320, 192)
    c.c(320, 192, 320, 288, 0.0000001)
    c.w(320, 288, 320, 384)
    c.w(64, 384, 320, 384)
    c.g(200, 384)
    c.txt(336, 176, "fc=1/(2piRC)=1.6kHz，1kHz 基本不衰减")
    return c.dump()


# 14 7805（分立等效：齐纳 + 射极跟随）
def c14(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)
    c.w(64, 112, 336, 112)
    c.r(240, 112, 240, 176, 470)
    c.z(240, 272, 240, 176, 5.6)            # 阴极朝上
    c.w(240, 272, 240, 384)
    C, E, B = c.npn(304, 176)               # 基极接基准 5.6V
    c.w(240, 176, B[0], B[1])
    c.w(C[0], C[1], C[0], 112)
    c.w(E[0], E[1], 400, 192)
    c.r(400, 192, 400, 288, 1000)
    c.w(400, 288, 400, 384)
    c.w(64, 384, 400, 384)
    c.g(200, 384)
    c.txt(64, 88, "7805 内核＝基准 5.6V + 射极跟随，输出≈5.6-0.7≈4.9V")
    return c.dump()


# 15 Buck 降压
def c15(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 12)                   # 12V 输入
    c.w(64, 112, 240, 112)
    c.v(112, 384, 192, 3, wave=2, freq=20000)   # 20kHz 方波驱动
    c.r(112, 192, 208, 192, 1000)
    C, E, B = c.npn(208, 192)               # 开关管：B=(208,192) C=(240,176) E=(240,208)
    c.w(240, 112, C[0], C[1])
    c.w(E[0], E[1], 272, 208)               # 开关节点（拆成两段，让二极管阴极落在节点上）
    c.w(272, 208, 304, 208)
    c.d(272, 304, 272, 208)                 # 续流二极管：阳极接地，阴极朝节点
    c.w(272, 304, 272, 384)
    c.l(304, 208, 304, 304, 0.0005)
    c.w(304, 304, 384, 304)
    c.c(384, 304, 384, 368, 0.00047)
    c.w(384, 368, 384, 384)
    c.r(448, 304, 448, 368, 10)
    c.w(384, 304, 448, 304)
    c.w(448, 368, 448, 384)
    c.w(64, 384, 448, 384)
    c.g(200, 384)
    return c.dump()


# 16 去耦电容
def c16(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5)
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 176, 10)             # 走线/接插件电阻
    c.w(240, 176, 416, 176)
    c.c(288, 176, 288, 256, 0.0001)         # 100uF 大电容
    c.c(352, 176, 352, 256, 0.0000001)      # 0.1uF 小电容
    c.w(288, 256, 288, 384)
    c.w(352, 256, 352, 384)
    c.r(416, 176, 416, 224, 100)            # 负载
    c.v(416, 384, 224, 3, wave=2, freq=1000)  # 模拟 1kHz 脉冲电流
    c.w(64, 384, 416, 384)
    c.g(200, 384)
    c.txt(64, 88, "两只电容并联：大电容储能，小电容管高频")
    return c.dump()


# 17 比较器迟滞
def c17(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 112, 5)
    c.w(64, 112, 240, 112)
    c.r(240, 112, 240, 192, 10000)
    c.r(240, 192, 240, 272, 10000)
    c.w(240, 272, 240, 384)
    c.w(64, 384, 240, 384)
    c.g(160, 384)
    c.v(112, 384, 320, 1, wave=1, freq=100)   # 输入信号
    c.w(112, 320, 320, 320)
    c.w(320, 320, 320, 248)
    c.w(320, 248, 368, 248)
    c.w(240, 192, 304, 192)
    c.w(304, 192, 304, 232)
    c.w(304, 232, 336, 232)                   # 2.5V 基准进反相端
    c.oa(336, 240, 432, 240)
    c.w(368, 248, 336, 248)
    c.r(368, 248, 368, 192, 1000000)          # 正反馈
    c.w(368, 192, 480, 192)
    c.w(480, 192, 480, 240)
    c.led(496, 240, 496, 304)
    c.w(432, 240, 496, 240)
    c.r(496, 304, 496, 368, 330)
    c.w(496, 368, 496, 384)
    c.w(64, 384, 496, 384)
    return c.dump()


# 18 无稳振荡（分立等效，代替 555）
def c18(k=None):
    c = CJ(k or 0)
    c.v(64, 288, 96, 9)
    c.w(64, 96, 352, 96)
    c.w(64, 288, 352, 288)
    c.g(272, 288)
    C1, E1, B1 = c.npn(160, 208)             # C=(192,192) E=(192,224)
    C2, E2, B2 = c.npn_l(384, 208)           # C=(352,192) E=(352,224)
    c.r(192, 96, 192, 192, 470)
    c.r(352, 96, 352, 192, 470)
    c.w(E1[0], E1[1], E1[0], 288)
    c.w(E2[0], E2[1], E2[0], 288)
    # 交叉耦合电容 C_B：B2 -> C1
    c.w(384, 208, 416, 208)
    c.w(416, 208, 416, 336)
    c.c(416, 336, 320, 336, 0.0000022)
    c.w(320, 336, 320, 368)
    c.w(320, 368, 96, 368)
    c.w(96, 368, 96, 192)
    c.w(96, 192, 192, 192)
    # 交叉耦合电容 C_A：B1 -> C2
    c.w(160, 208, 128, 208)
    c.w(128, 208, 128, 320)
    c.c(128, 320, 224, 320, 0.0000022)
    c.w(224, 320, 224, 352)
    c.w(224, 352, 400, 352)
    c.w(400, 352, 400, 192)
    c.w(400, 192, 352, 192)
    c.txt(64, 80, "等效 555 无稳：两只管子轮流导通，周期≈1.4RC")
    return c.dump()


# 19 光耦隔离（两侧独立供电，中间耦合用 407 光耦元件手动补上）
def c19(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 128, 5)                     # 一次侧 5V
    c.w(64, 128, 208, 128)
    c.r(208, 128, 208, 176, 330)             # 限流电阻
    c.led(208, 176, 208, 240)                # 相当于光耦里的发光管
    c.w(208, 240, 208, 384)
    c.w(64, 384, 208, 384)
    c.g(160, 384)
    c.v(320, 384, 96, 12)                    # 二次侧 12V，独立地
    c.w(320, 96, 416, 96)
    c.r(416, 96, 416, 160, 1000)
    c.led(416, 160, 416, 224, r=0, g=1, b=0)  # 相当于光敏管那侧的负载
    c.w(416, 224, 416, 384)
    c.w(320, 384, 416, 384)
    c.g(368, 384)
    c.txt(64, 88, "两边各自供电、地不相连＝隔离；中间用 407 光耦把左右接起来")
    return c.dump()


# 20 H 桥正反转
def c20(k=None):
    c = CJ(k or 0)
    c.v(64, 384, 96, 12)
    c.w(64, 96, 352, 96)
    c.w(64, 384, 352, 384)
    c.g(272, 384)
    c.sw(208, 96, 208, 160, closed=True)
    c.sw(352, 96, 352, 160, closed=False)
    c.sw(208, 288, 208, 352, closed=False)
    c.sw(352, 288, 352, 352, closed=True)
    c.w(208, 160, 208, 208)
    c.w(208, 208, 208, 288)
    c.w(352, 160, 352, 208)
    c.w(352, 208, 352, 288)
    c.w(208, 352, 208, 384)
    c.w(352, 352, 352, 384)
    c.r(208, 208, 352, 208, 20)              # 电机（用 20 欧电阻代替）
    c.txt(64, 80, "对角线两只开关同时合上，电机就转；换另一对就反转")
    return c.dump()


CIRCUITS = [
    ("01-电阻基础", "01-电阻分压", c01),
    ("01-电阻基础", "02-LED限流电阻", c02),
    ("02-二极管", "03-二极管防反接", c03),
    ("02-二极管", "04-齐纳稳压", c04),
    ("02-二极管", "05-继电器续流二极管", c05),
    ("02-二极管", "06-二极管OR供电", c06),
    ("03-三极管与MOS", "07-NPN低边开关", c07),
    ("03-三极管与MOS", "08-PNP高边开关", c08),
    ("03-三极管与MOS", "09-MOS低边开关", c09),
    ("03-三极管与MOS", "10-镜像恒流源", c10),
    ("04-RC与滤波", "11-RC延时", c11),
    ("04-RC与滤波", "12-按键硬件消抖", c12),
    ("04-RC与滤波", "13-RC低通滤波", c13),
    ("05-电源与稳压", "14-7805线性稳压", c14),
    ("05-电源与稳压", "15-Buck降压", c15),
    ("05-电源与稳压", "16-去耦电容", c16),
    ("06-比较器与接口", "17-比较器迟滞", c17),
    ("06-比较器与接口", "18-555无稳振荡", c18),
    ("06-比较器与接口", "19-光耦隔离", c19),
    ("06-比较器与接口", "20-H桥正反转", c20),
]

if __name__ == "__main__":
    net = {}
    for cat, name, fn in CIRCUITS:
        d = os.path.join(ROOT, cat)
        os.makedirs(d, exist_ok=True)
        body = fn()
        with open(os.path.join(d, name + ".txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
        net[name] = body
    with open(os.path.join(ROOT, "网表.json"), "w", encoding="utf-8") as fh:
        json.dump(net, fh, ensure_ascii=False)
    print("写入", len(net), "个网表")

