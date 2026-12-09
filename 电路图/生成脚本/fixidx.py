# -*- coding: utf-8 -*-
p = "gen.py"
s = open(p, encoding="utf-8").read()
old = """    body = [f'<header><h1>基础电路图册</h1><p>共 {len(CIRCUITS)} 个电路，按 6 类整理。'
            f'图片全部是矢量 SVG，双击可单独放大查看；本页可直接用浏览器打开。</p></header>']"""
new = """    body = [f'<header><h1>基础电路图册</h1><p>共 {len(CIRCUITS)} 个电路，按 6 类整理。'
            f'图片全部是矢量 SVG，双击可单独放大查看；本页可直接用浏览器打开。</p>'
            f'<p style="margin-top:10px;padding:10px 14px;background:#fff7ed;border-left:4px solid #c05621;'
            f'border-radius:0 6px 6px 0;color:#7b341e;font-size:15px">'
            f'<b>怎么看电流：</b>图上橙色流动虚线 + 箭头就是电流走的路，会自己动。'
            f'<b>没有橙色虚线的支路 = 这一时刻没有电流</b>（比如 Buck 的续流二极管在开关导通时不流、'
            f'空载时负载电阻不流）。放大后动画照常流动。</p></header>']"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
