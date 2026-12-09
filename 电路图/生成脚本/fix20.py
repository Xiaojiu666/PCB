# -*- coding: utf-8 -*-
p = "gen.py"
s = open(p, encoding="utf-8").read()
i = s.index("def c20(")
j = s.index('reg("01-电阻基础"')
seg = s[i:j]

pairs = [
 ("cv.wire((340, 160), (700, 160), f=True)", "cv.wire((340, 160), (600, 160), f=True)"),
 ("cv.wire((440, 374), (440, 320), f=True)", "cv.wire((440, 374), (440, 320))"),
 ("cv.wire((440, 426), (440, 462), f=True)", "cv.wire((440, 426), (440, 462))"),
 ("cv.wire((440, 374), (440, 320)); cv.wire((600, 374), (600, 320))",
  "cv.wire((440, 374), (440, 320)); cv.wire((600, 320), (600, 374), f=True)"),
 ("cv.wire((440, 300), (486, 300)); cv.wire((554, 300), (600, 300))",
  "cv.wire((440, 300), (486, 300), f=True); cv.wire((554, 300), (600, 300), f=True)"),
 ("cv.wire((600, 426), (600, 462)); cv.gnd((600, 462))",
  "cv.wire((600, 426), (600, 462), f=True); cv.gnd((600, 462))"),
 ("cv.wire((440, 194), (440, 160)); cv.wire((600, 194), (600, 160))",
  "cv.wire((440, 194), (440, 160), f=True); cv.wire((600, 194), (600, 160), f=True)"),
]
for a, b in pairs:
    if a not in seg:
        print("MISS", a[:44])
    seg = seg.replace(a, b, 1)
s = s[:i] + seg + s[j:]
open(p, "w", encoding="utf-8").write(s)
print("c20 patched")
