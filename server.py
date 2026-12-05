#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QtScrcpy 键位映射可视化编辑器 - 本地服务端（仅用 Python 标准库）

启动后请保持命令行窗口打开；关闭窗口 = 停止服务（页面会提示"服务已断开"）。
日志写入同目录 _server.log。
"""
import os, json, shutil, subprocess, datetime, webbrowser, threading, sys, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
QTDIR = os.path.dirname(BASE)  # 本工具位于 QtScrcpy 目录下的 keymap_tool
DESKTOP_KEYMAP = os.path.join(QTDIR, "keymap")
APPDATA_KEYMAP = os.path.join(os.environ.get("APPDATA", ""), "QtScrcpy", "QtScrcpy", "keymap")
CAPTURE = os.path.join(BASE, "_capture.png")
LOG_FILE = os.path.join(BASE, "_server.log")

ADB_CANDIDATES = [os.path.join(QTDIR, "adb.exe"), os.path.join(QTDIR, "adb"), "adb"]

def flog(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass

def find_adb():
    for p in ADB_CANDIDATES:
        if os.path.isfile(p):
            return p
    return "adb"

def run(cmd, timeout=40, quiet=False):
    if quiet:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)
    return subprocess.run(cmd, capture_output=True, timeout=timeout)

def adb_devices():
    try:
        r = run([find_adb(), "devices"])
    except Exception as e:
        flog("adb devices error: " + repr(e))
        return []
    out = r.stdout.decode("utf-8", "ignore")
    res = []
    for line in out.splitlines()[1:]:
        p = line.split()
        if len(p) >= 2 and p[1] == "device":
            res.append(p[0])
    return res

def capture(serial=None):
    adb = find_adb()
    if not serial:
        ds = adb_devices()
        if not ds:
            raise RuntimeError("adb 未检测到设备，请确认 USB/无线已连接并开启调试")
        serial = ds[0]
    tmp = "/sdcard/_kt_capture.png"
    run([adb, "-s", serial, "shell", "screencap", "-p", tmp], timeout=60, quiet=True)
    r = run([adb, "-s", serial, "pull", tmp, CAPTURE], timeout=60)
    if not os.path.exists(CAPTURE) or os.path.getsize(CAPTURE) < 100:
        raise RuntimeError("截图失败: " + r.stderr.decode("utf-8", "ignore")[:200])
    with open(CAPTURE, "rb") as f:
        hdr = f.read(33)
    w = int.from_bytes(hdr[16:20], "big")
    h = int.from_bytes(hdr[20:24], "big")
    flog("capture ok %dx%d from %s" % (w, h, serial))
    return serial, w, h

def read_keymap(filename):
    for d in (APPDATA_KEYMAP, DESKTOP_KEYMAP):
        p = os.path.join(d, filename)
        if os.path.isfile(p):
            with open(p, "r", encoding="utf-8-sig") as f:
                return p, f.read()
    return None, None

def write_keymap(filename, text, targets):
    json.loads(text)  # 先校验合法
    dirs = []
    if targets in ("both", "desktop"):
        dirs.append(DESKTOP_KEYMAP)
    if targets in ("both", "appdata"):
        dirs.append(APPDATA_KEYMAP)
    if not dirs:
        raise RuntimeError("未知的写入目标: " + str(targets))
    written = []
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, filename)
        if os.path.isfile(p):
            bak = p + ".bak-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            try:
                shutil.copy2(p, bak)
            except Exception:
                pass
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        written.append(p)
        flog("written: " + p)
    return written

def list_files():
    files = set()
    for d in (APPDATA_KEYMAP, DESKTOP_KEYMAP):
        if os.path.isdir(d):
            for n in os.listdir(d):
                if n.lower().endswith(".json"):
                    files.add(n)
    return sorted(files)

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _bytes(self, code, data, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            u = urlparse(self.path); q = parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                with open(os.path.join(BASE, "index.html"), "rb") as f:
                    self._bytes(200, f.read(), "text/html; charset=utf-8")
            elif u.path == "/api/info":
                self._json(200, {"desktop": DESKTOP_KEYMAP, "appdata": APPDATA_KEYMAP,
                                 "devices": adb_devices(), "files": list_files(), "adb": find_adb()})
            elif u.path == "/api/keymap":
                fn = q.get("file", ["cj2.json"])[0]
                p, text = read_keymap(fn)
                self._json(200, {"path": p, "text": text, "file": fn})
            elif u.path == "/api/capture.png":
                if os.path.isfile(CAPTURE):
                    with open(CAPTURE, "rb") as f:
                        self._bytes(200, f.read(), "image/png")
                else:
                    self._json(404, {"error": "还没有截图"})
            else:
                self._json(404, {"error": "not found"})
        except Exception as e:
            flog("GET error: " + repr(e))
            try: self._json(500, {"error": str(e)})
            except Exception: pass

    def do_POST(self):
        try:
            u = urlparse(self.path); q = parse_qs(u.query)
            n = int(self.headers.get("Content-Length", "0") or 0)
            body = self.rfile.read(n) if n else b""
            if u.path == "/api/capture":
                serial, w, h = capture()
                self._json(200, {"serial": serial, "w": w, "h": h})
            elif u.path == "/api/keymap":
                fn = q.get("file", ["cj2.json"])[0]
                targets = q.get("target", ["both"])[0]
                written = write_keymap(fn, body.decode("utf-8"), targets)
                self._json(200, {"written": written})
            else:
                self._json(404, {"error": "not found"})
        except Exception as e:
            flog("POST error: " + repr(e))
            try: self._json(500, {"error": str(e)})
            except Exception: pass

def serve():
    port = 8765
    srv = None
    while srv is None:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), H)
        except OSError:
            port += 1
            if port > 8790:
                raise
    url = "http://127.0.0.1:%d" % port
    flog("server start " + url)
    print("=" * 64)
    print(" QtScrcpy 键位映射编辑器")
    print(" 浏览器地址: " + url)
    print(" ★ 请保持本窗口打开！关闭本窗口 = 停止服务 ★")
    print("=" * 64)
    if "--no-open" not in sys.argv:
        threading.Timer(0.7, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        flog("server stop (KeyboardInterrupt)")

if __name__ == "__main__":
    serve()
