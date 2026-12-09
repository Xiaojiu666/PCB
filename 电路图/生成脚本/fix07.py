# -*- coding: utf-8 -*-
p = "gen.py"
s = open(p, encoding="utf-8").read()
i = s.index("def c07(")
j = s.index("def c08(")
seg = s[i:j]
old = "cv.wire((300, 170), (620, 170), f=True)"
assert old in seg, "not in c07"
seg2 = seg.replace(old, "cv.wire((300, 170), (502, 170), f=True)", 1)
s = s[:i] + seg2 + s[j:]
open(p, "w", encoding="utf-8").write(s)
print("ok", "502" in seg2)
