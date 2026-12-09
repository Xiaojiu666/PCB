# -*- coding: utf-8 -*-
"""把 circuitjs 网表 txt 载入本地运行的 circuitjs，截图，用于自查。
用法: python cjtest.py <txt路径> <输出png> [宽 高]"""
import sys, os, subprocess
from urllib.parse import quote

txt, out = sys.argv[1], sys.argv[2]
w = sys.argv[3] if len(sys.argv) > 3 else "1000"
h = sys.argv[4] if len(sys.argv) > 4 else "700"
data = open(txt, encoding="utf-8").read().strip()
url = "http://127.0.0.1:8777/circuitjs.html?cct=" + quote(data)
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--user-data-dir=" + os.environ["TEMP"] + r"\crC",
                "--window-size=" + w + "," + h, "--virtual-time-budget=6000",
                "--screenshot=" + out, url], capture_output=True)
print(out, os.path.exists(out), len(url))
