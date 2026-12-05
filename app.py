#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QtScrcpy 键位编辑器 - 独立运行入口（PyInstaller 打包用）

双击 exe：后台起本地服务 → 打开一个无地址栏的 Edge/Chrome 应用窗口 → 关窗即退出。
"""
import os, sys, time, subprocess, threading, ctypes

BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import server

APP_NAME = "QtScrcpy-Keymap-Editor"


def find_browser():
    cands = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def profile_dir():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    d = os.path.join(base, APP_NAME, "browser-profile")
    os.makedirs(d, exist_ok=True)
    return d


def msgbox(text):
    try:
        ctypes.windll.user32.MessageBoxW(0, text, "QtScrcpy 键位编辑器", 0x10)
    except Exception:
        pass


def main():
    if getattr(sys, "frozen", False):
        try:
            sys.stdout = open(os.devnull, "w")
            sys.stderr = open(os.devnull, "w")
        except Exception:
            pass
    sys.argv = [sys.argv[0], "--no-open"]
    threading.Thread(target=server.serve, daemon=True).start()
    for _ in range(100):
        if server.PORT:
            break
        time.sleep(0.1)
    if not server.PORT:
        msgbox("本地服务启动失败。")
        return
    url = "http://127.0.0.1:%d/" % server.PORT
    # 健康检查：确认服务真的能响应，再开窗口
    import urllib.request
    ok = False
    for _ in range(40):
        try:
            urllib.request.urlopen(url + "api/info", timeout=1).read(1)
            ok = True
            break
        except Exception:
            time.sleep(0.15)
    if not ok:
        msgbox("本地服务没有响应（端口 %d）。请重试；若反复失败，检查是否被安全软件拦截。" % server.PORT)
        return
    b = find_browser()
    if b:
        try:
            p = subprocess.Popen([
                b,
                "--app=" + url,
                "--user-data-dir=" + profile_dir(),
                "--window-size=1280,860",
                "--no-first-run",
                "--no-default-browser-check",
                "--no-proxy-server",
                "--disable-features=Translate",
            ])
            p.wait()
            return
        except Exception:
            pass
    import webbrowser
    webbrowser.open(url)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
