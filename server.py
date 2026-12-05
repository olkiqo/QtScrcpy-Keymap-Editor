#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QtScrcpy 键位映射可视化编辑器 - 本地服务端（Windows / macOS / Linux，仅用 Python 标准库）

启动后请保持命令行窗口打开；关闭窗口 = 停止服务。
日志写入同目录 _server.log。

环境变量（可选）：
  QTSCRCPY_KEYMAP_DIR  指定运行时键位目录
  ADB_PATH             指定 adb 可执行文件
"""
import os, sys, json, shutil, subprocess, datetime, webbrowser, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
if getattr(sys, "frozen", False):
    # PyInstaller 打包：以 exe 所在目录作为 QtScrcpy 目录（放哪就探测哪）
    EXE_DIR = os.path.dirname(os.path.abspath(sys.executable))
    QTDIR = EXE_DIR
else:
    EXE_DIR = BASE
    QTDIR = os.path.dirname(BASE)
HOME = os.path.expanduser("~")
IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"
PORT = None

LOG_FILE = os.path.join(BASE, "_server.log")
CAPTURE = os.path.join(BASE, "_capture.png")

def _first_dir(paths):
    for p in paths:
        if p and os.path.isdir(p):
            return p
    return None

# ---- keymap 目录候选（按平台）----
if IS_WIN:
    _appdata = os.environ.get("APPDATA", "")
    USER_CANDIDATES = [
        os.environ.get("QTSCRCPY_KEYMAP_DIR"),
        os.path.join(_appdata, "QtScrcpy", "QtScrcpy", "keymap") if _appdata else None,
        os.path.join(_appdata, "QtScrcpy", "keymap") if _appdata else None,
    ]
    TEMPLATE_CANDIDATES = [os.path.join(QTDIR, "keymap")]
elif IS_MAC:
    USER_CANDIDATES = [
        os.environ.get("QTSCRCPY_KEYMAP_DIR"),
        os.path.join(HOME, "Library", "Application Support", "QtScrcpy", "QtScrcpy", "keymap"),
        os.path.join(HOME, "Library", "Application Support", "QtScrcpy", "keymap"),
        os.path.join(HOME, "Library", "Preferences", "QtScrcpy", "QtScrcpy", "keymap"),
        os.path.join(HOME, "Library", "Preferences", "QtScrcpy", "keymap"),
    ]
    TEMPLATE_CANDIDATES = [
        os.path.join(QTDIR, "keymap"),
        os.path.join(QTDIR, "QtScrcpy.app", "Contents", "MacOS", "keymap"),
        os.path.join(QTDIR, "QtScrcpy.app", "Contents", "Resources", "keymap"),
        os.path.join(QTDIR, "Contents", "MacOS", "keymap"),
        os.path.join(QTDIR, "Contents", "Resources", "keymap"),
        os.path.join(QTDIR, "..", "keymap"),
    ]
else:  # Linux
    _xdg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config")
    USER_CANDIDATES = [
        os.environ.get("QTSCRCPY_KEYMAP_DIR"),
        os.path.join(_xdg, "QtScrcpy", "QtScrcpy", "keymap"),
        os.path.join(_xdg, "QtScrcpy", "keymap"),
    ]
    TEMPLATE_CANDIDATES = [os.path.join(QTDIR, "keymap")]

USER_KEYMAP_DIR = _first_dir(USER_CANDIDATES) or next((p for p in USER_CANDIDATES if p), None)
TEMPLATE_KEYMAP_DIR = _first_dir(TEMPLATE_CANDIDATES)

ADB_CANDIDATES = [
    os.environ.get("ADB_PATH"),
    os.path.join(EXE_DIR, "adb.exe"),
    os.path.join(EXE_DIR, "adb"),
    os.path.join(QTDIR, "adb.exe"),
    os.path.join(QTDIR, "adb"),
    os.path.join(QTDIR, "Contents", "MacOS", "adb"),
    "adb",
    "/opt/homebrew/bin/adb",
    "/usr/local/bin/adb",
    "/usr/bin/adb",
]

def info(s=""):
    """noconsole 打包时 sys.stdout 可能为 None，避免 print 抛异常。"""
    try:
        if sys.stdout is not None:
            print(s, flush=True)
    except Exception:
        pass

def flog(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass

def find_adb():
    for p in ADB_CANDIDATES:
        if not p:
            continue
        if os.path.isabs(p):
            if os.path.isfile(p):
                return p
        else:
            w = shutil.which(p)
            if w:
                return w
    return "adb"

def run(cmd, timeout=40, quiet=False):
    kw = {}
    if IS_WIN:
        kw["creationflags"] = 0x08000000  # CREATE_NO_WINDOW：避免 adb 子进程弹黑窗
    if quiet:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout, **kw)
    return subprocess.run(cmd, capture_output=True, timeout=timeout, **kw)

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

def keymap_dirs():
    dirs = []
    if USER_KEYMAP_DIR:
        dirs.append(USER_KEYMAP_DIR)
    if TEMPLATE_KEYMAP_DIR and TEMPLATE_KEYMAP_DIR not in dirs:
        dirs.append(TEMPLATE_KEYMAP_DIR)
    return dirs

def read_keymap(filename):
    for d in keymap_dirs():
        p = os.path.join(d, filename)
        if os.path.isfile(p):
            with open(p, "r", encoding="utf-8-sig") as f:
                return p, f.read()
    return None, None

def target_dirs(targets):
    dirs = []
    if targets in ("both", "appdata") and USER_KEYMAP_DIR:
        dirs.append(USER_KEYMAP_DIR)
    if targets in ("both", "desktop"):
        d = TEMPLATE_KEYMAP_DIR or USER_KEYMAP_DIR
        if d and d not in dirs:
            dirs.append(d)
    return dirs

def write_keymap(filename, text, targets):
    json.loads(text)  # validate
    dirs = target_dirs(targets)
    if not dirs:
        raise RuntimeError("未找到可写的键位目录，请设置 QTSCRCPY_KEYMAP_DIR")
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
    for d in keymap_dirs():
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
                self._json(200, {
                    "platform": sys.platform,
                    "appdata": USER_KEYMAP_DIR,
                    "desktop": TEMPLATE_KEYMAP_DIR,
                    "devices": adb_devices(),
                    "files": list_files(),
                    "adb": find_adb(),
                })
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
    global PORT
    port = 8765
    srv = None
    while srv is None:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), H)
        except OSError:
            port += 1
            if port > 8790:
                raise
    PORT = port
    url = "http://127.0.0.1:%d" % port
    flog("server start " + url)
    info("=" * 64)
    info(" QtScrcpy Keymap Editor")
    info(" URL: " + url)
    info(" platform: " + sys.platform + "   adb: " + find_adb())
    info(" runtime keymap: " + str(USER_KEYMAP_DIR))
    info(" template keymap: " + str(TEMPLATE_KEYMAP_DIR))
    info(" * Keep this window OPEN. Closing it stops the server. *")
    info("=" * 64)
    if "--no-open" not in sys.argv:
        threading.Timer(0.7, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        flog("server stop (KeyboardInterrupt)")

if __name__ == "__main__":
    serve()
