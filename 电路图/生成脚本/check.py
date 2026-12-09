# -*- coding: utf-8 -*-
"""把指定编号的 svg 竖排拼成一张检查页，供截图核对。用法: python check.py 05 07"""
import sys, os, glob, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nums = sys.argv[1:]
files = []
for n in nums:
    g = glob.glob(os.path.join(ROOT, "*", f"{n}-*.svg"))
    if g: files.append(g[0])
imgs = "".join(f'<div class="w"><img src="file:///{p.replace(os.sep, "/")}"></div>' for p in files)
html = f"""<!doctype html><meta charset="utf-8"><style>
body{{margin:0;background:#9aa5b1}}.w{{margin:0}}img{{display:block;width:1180px}}</style>{imgs}"""
tmp = os.path.join(ROOT, "生成脚本", "_check.html")
open(tmp, "w", encoding="utf-8").write(html)
out = os.path.join(os.environ["TEMP"], "check.png")
subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new",
                "--disable-gpu", "--hide-scrollbars", "--user-data-dir=" + os.environ["TEMP"] + r"\cr2",
                "--window-size=1180,%d" % (740 * len(files)),
                "--screenshot=" + out, "file:///" + tmp.replace(os.sep, "/")],
               capture_output=True)
print(out, os.path.exists(out))
