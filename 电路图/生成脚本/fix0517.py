# -*- coding: utf-8 -*-
p = "gen.py"
s = open(p, encoding="utf-8").read()

# c05：二极管标签并入蓝字，避免与灰色注释重叠
s = s.replace('cv.diode((600, 290), (600, 200), "D1 1N4007", 1)',
              'cv.diode((600, 290), (600, 200), "", 1)', 1)
s = s.replace('cv.lbl((630, 226), "阴极朝 +12V", BLUE, 15)',
              'cv.lbl((630, 226), "D1 1N4007 · 阴极朝 +12V", BLUE, 15)', 1)

# c17：R1/R2 标签改到左侧，右侧补电流方向
s = s.replace('cv.res((150, 190), (150, 340), "R1 10k", -1)',
              'cv.res((150, 190), (150, 340), "R1 10k", 1)', 1)
s = s.replace('cv.res((150, 380), (150, 430), "R2 10k", -1)',
              'cv.res((150, 380), (150, 430), "R2 10k", 1)', 1)
s = s.replace('cv.wire((700, 300), (700, 230))', 'cv.wire((700, 300), (700, 230), f=True)', 1)
s = s.replace('cv.wire((580, 230), (400, 230)); cv.wire((400, 230), (400, 272))',
              'cv.wire((580, 230), (400, 230), f=True); cv.wire((400, 230), (400, 272), f=True)', 1)
s = s.replace('cv.wire((800, 170), (800, 190))', 'cv.wire((800, 170), (800, 190), f=True)', 1)
s = s.replace('cv.wire((800, 272), (800, 300))', 'cv.wire((800, 272), (800, 300), f=True)', 1)
s = s.replace('cv.wire((800, 300), (900, 300))', 'cv.wire((800, 300), (900, 300), f=True)', 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
