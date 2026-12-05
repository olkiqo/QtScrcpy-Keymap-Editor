# QtScrcpy Keymap Editor

English | [简体中文](README.md)

![banner](docs/banner.png)

A web-based **visual editor for QtScrcpy key mappings**: load a game screenshot, click/drag keys onto the picture, auto-generate the JSON, then write it back into QtScrcpy with one click (automatic backup).

> Zero dependencies: Python standard library + a browser. Nothing to install.

## ⬇️ Download

- **Latest ZIP (v1.0.0)**: [QtScrcpy-Keymap-Editor-v1.0.0.zip](https://github.com/olkiqo/QtScrcpy-Keymap-Editor/releases/download/v1.0.0/QtScrcpy-Keymap-Editor-v1.0.0.zip)
- or clone the repo: `git clone https://github.com/olkiqo/QtScrcpy-Keymap-Editor.git`

## Screenshot

Chinese UI:

![screenshot](docs/screenshot.png)

English UI:

![English screenshot](docs/screenshot_en.png)

## ✨ Features

- 🖼️ **Visual placement** — click/drag key nodes directly on the screenshot or mirror frame, WYSIWYG
- 📷 **Live device capture** — grabs the real mirrored frame via adb `screencap`, so coordinates match the device screen (no letterbox/scaling error)
- ⌨️ **Press-to-bind** — after placing a node, just press the keyboard key; it is converted to the QtScrcpy `Key_XX` name automatically
- 🖱️ **Full mouse button support** — Left / Middle / Right / Mouse 4-5 (`XButton1` / `XButton2`)
- 👁️ **Small eyes (free look)** — configurable trigger key and position (type fixed to `KMT_CLICK`)
- 🎚️ **View parameters** — edit `startPos` and `speedRatioX/Y` directly (smaller = more sensitive)
- 📝 **Raw JSON tab** — two-way sync between visual editor and raw JSON
- 📤 **Export / Replace** — download the JSON, or write it into QtScrcpy (runtime + template folders, with automatic `.bak-<time>` backups)
- 🧹 **Auto-crop** — one click to strip black bars from local screenshots
- 💓 **Service status light** — shows online/offline state in the page header
- 🌐 **Chinese/English UI toggle** — one button in the header, remembered across sessions

## 🚀 Quick Start

1. Install [Python 3](https://www.python.org/) (Windows)
2. Place this folder inside your QtScrcpy install directory (or anywhere — the tool auto-resolves `../keymap` and `../adb.exe`)
3. Double-click **`启动键位编辑器.bat`** (Start Keymap Editor)
4. The browser opens `http://127.0.0.1:8765`
5. Click **"从设备截图" (Capture from device)** → **"＋ 添加键位" (Add key)** → click a position → press the keyboard key
6. Click **"直接替换" (Replace)** → re-select the script in QtScrcpy and press `~` to enable the mapping

> ⚠️ A black console window opens; keep it open — closing it stops the local service.

## 📁 Project Structure

```
QtScrcpy-Keymap-Editor/
├─ server.py            # Local server (Python stdlib): keymap read/write, adb capture, backups
├─ index.html           # Editor UI (Canvas + vanilla JS)
├─ 启动键位编辑器.bat     # One-click launcher (auto-detects Python)
├─ README.md            # Chinese README
├─ README_EN.md         # English README (this file)
├─ LICENSE              # MIT
└─ docs/
   ├─ banner.png
   └─ screenshot.png
```

## ⚙️ How it works

- `server.py` runs a local HTTP server on `127.0.0.1:8765` and exposes:
  - `GET /api/info` — keymap dirs, device list
  - `GET/POST /api/keymap` — read/write the keymap JSON
  - `POST /api/capture` — capture a screenshot via `adb screencap`
- Keymap file locations:
  - **Runtime (what QtScrcpy actually reads)**: `%APPDATA%\QtScrcpy\QtScrcpy\keymap\`
  - **Template (shipped with the install)**: `<QtScrcpy>\keymap\`
- "Replace" writes to **both** locations by default and keeps a `.bak-<time>` backup.

## ❓ FAQ

| Problem | Fix |
|---|---|
| Page says "service disconnected" | The console window was closed; re-run `启动键位编辑器.bat` |
| Capture fails with `Failed to fetch` | Service not running; restart the launcher |
| Positions are inaccurate | Use "Capture from device"; for local screenshots, use "Auto-crop" first |
| View is too twitchy / too slow | Tune `speedRatioX/Y`: **smaller = more sensitive, larger = slower** |
| Changes not applied | Re-select the script in QtScrcpy, then press `~` |

## 🧭 Keymap JSON cheat sheet

```json
{
  "switchKey": "Key_QuoteLeft",
  "mouseMoveMap": {
    "startPos": { "x": 0.57, "y": 0.26 },
    "speedRatioX": 2.2,
    "speedRatioY": 1.0,
    "smallEyes": {
      "comment": "small eyes", "type": "KMT_CLICK",
      "key": "Key_Alt", "pos": { "x": 0.763, "y": 0.298 },
      "switchMap": false
    }
  },
  "keyMapNodes": [
    { "comment": "fire", "type": "KMT_CLICK", "key": "LeftButton",
      "pos": { "x": 0.79, "y": 0.717 }, "switchMap": false }
  ]
}
```

- Coordinates are **relative** (0–1), with the origin at the top-left of the picture
- `speedRatio = drag distance / mouse delta`, so **larger value = slower sensitivity**

## 📜 Changelog

- **v1.0.0** — visual editing, device capture, press-to-bind, mouse side buttons, small eyes, auto-backup, one-click replace

## 📄 License

[MIT](LICENSE)
