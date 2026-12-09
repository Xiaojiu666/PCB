# -*- coding: utf-8 -*-
"""把若干电路按横向偏移拼到一张画布上，用本地 circuitjs 截图自检。"""
import sys, os, subprocess, urllib.parse, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genjs

HDR = genjs.HDR
TMP = tempfile.gettempdir()
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'


def build(names, step=600):
    parts = []
    for i, n in enumerate(names):
        fn = dict((c[1], c[2]) for c in genjs.CIRCUITS)[n]
        body = fn(i * step).split("\n", 1)[1]
        parts.append(body)
    return HDR + "\n" + "\n".join(parts)


def shot(text, out, w=1900, h=680):
    url = 'http://127.0.0.1:8777/circuitjs.html?cct=' + urllib.parse.quote(text, safe='')
    ud = os.path.join(TMP, 'chr_' + str(os.getpid()))
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--user-data-dir=' + ud, '--window-size=%d,%d' % (w, h),
                    '--virtual-time-budget=5000', '--screenshot=' + out, url],
                   capture_output=True, text=True, timeout=120)
    return os.path.exists(out)


if __name__ == '__main__':
    groups = [
        ["01-电阻分压", "02-LED限流电阻", "03-二极管防反接"],
        ["04-齐纳稳压", "05-继电器续流二极管", "06-二极管OR供电"],
        ["07-NPN低边开关", "08-PNP高边开关", "09-MOS低边开关"],
        ["10-镜像恒流源", "11-RC延时", "12-按键硬件消抖"],
        ["13-RC低通滤波", "14-7805线性稳压", "15-Buck降压"],
        ["16-去耦电容", "17-比较器迟滞", "18-555无稳振荡"],
        ["19-光耦隔离", "20-H桥正反转"],
    ]
    idx = int(sys.argv[1])
    names = groups[idx]
    out = os.path.join(TMP, 'q%d.png' % idx)
    ok = shot(build(names), out)
    print(out, ok)
