# QtScrcpy Keymap Editor

English | [简体中文](README.md)

![banner](docs/banner.png)

A web-based **visual editor for QtScrcpy key mappings**: load a game screenshot, click/drag keys onto the picture, auto-generate the JSON, then write it back into QtScrcpy with one click (automatic backup).

> Zero dependencies: Python standard library + a browser. Nothing to install.
> Supported on **Windows / macOS (Intel & Apple Silicon) / Linux**.

## ⬇️ Download

- **Latest ZIP (v1.1.0)**: [QtScrcpy-Keymap-Editor-v1.1.0.zip](https://github.com/olkiqo/QtScrcpy-Keymap-Editor/releases/download/v1.1.0/QtScrcpy-Keymap-Editor-v1.1.0.zip)
- **Standalone exe (no Python needed)**: [QtScrcpy-Keymap-Editor-standalone.exe](https://github.com/olkiqo/QtScrcpy-Keymap-Editor/releases/download/v1.1.0/QtScrcpy-Keymap-Editor-standalone.exe)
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
- 👁️ **Small eyes (free look)** — configurable trigger key and position (type fixed to `KMT_CLICK`); delete `mouseMoveMap.smallEyes` with one click when not needed
- 🎚️ **View parameters** — edit `startPos` and `speedRatioX/Y` directly (smaller = more sensitive); `startPos` is drawn as a green crosshair on the screenshot and can be dragged or placed with "Place on image"
- 📝 **Raw JSON tab** — two-way sync between visual editor and raw JSON
- 📤 **Export / Replace** — download the JSON, or write it into QtScrcpy (runtime + template folders, with automatic `.bak-<time>` backups)
- 🧹 **Auto-crop** — one click to strip black bars from local screenshots
- 💓 **Service status light** — shows online/offline state in the page header
- 🌐 **Chinese/English UI toggle** — one button in the header, remembered across sessions
- 🍎 **Cross-platform** — Windows, macOS (Intel & Apple Silicon), Linux

## 🖥️ Platform support

| Platform | Supported | Launch |
|---|---|---|
| Windows 10/11 | ✅ | double-click `启动键位编辑器.bat` |
| macOS 12+ (Intel / Apple Silicon) | ✅ | double-click `启动键位编辑器.command` |
| Linux | ✅ | `./start.sh` |

### macOS notes

- Requires **Python 3**: `brew install python3` (or the arm64 build from python.org — native on Apple Silicon)
- Requires **adb**: `brew install android-platform-tools`; if you already have QtScrcpy.app you can also use the adb bundled with it
- Make the launcher executable the first time:

  ```bash
  chmod +x "启动键位编辑器.command"
  ```

- If the downloaded zip is quarantined by Gatekeeper ("cannot verify developer"), run:

  ```bash
  xattr -dr com.apple.quarantine QtScrcpy-Keymap-Editor
  ```

- The tool auto-detects the keymap folder and adb. Override with env vars if needed:

  ```bash
  QTSCRCPY_KEYMAP_DIR="$HOME/Library/Application Support/QtScrcpy/QtScrcpy/keymap" \
  ADB_PATH="$HOME/Library/Android/sdk/platform-tools/adb" \
  ./启动键位编辑器.command
  ```

## 🚀 Quick Start

### Windows

1. Install [Python 3](https://www.python.org/downloads/)
2. Place this folder inside your QtScrcpy install directory (or anywhere — the tool auto-resolves `../keymap` and `../adb.exe`)
3. Double-click **`启动键位编辑器.bat`**
4. The browser opens `http://127.0.0.1:8765`
5. Click **"Capture"** → **"＋ Add key"** → click a position → press the keyboard key
6. Click **"Replace"** → re-select the script in QtScrcpy and press `~` to enable the mapping

### macOS

1. Install Python 3 and adb (see notes above)
2. Place this folder anywhere (next to `QtScrcpy.app` is fine)
3. `chmod +x "启动键位编辑器.command"`
4. Double-click **`启动键位编辑器.command`** (or run `./启动键位编辑器.command`)
5. Same steps as Windows from there
6. If changes don't apply, re-select the script in QtScrcpy and press `~`

### Linux

```bash
python3 server.py
```

> ⚠️ Keep the terminal window open; closing it stops the server.

### Standalone (Windows, no Python)

Download `QtScrcpy-Keymap-Editor-standalone.exe`, place it **next to `QtScrcpy.exe`** (so it can find `adb.exe` and `keymap`), and double-click:

- starts the local server in the background (no console window)
- opens a chromeless app window (Edge/Chrome app mode)
- closing that window exits the app

> Single ~8.4 MB file with Python embedded — no Python install required.

## 📁 Project Structure

```
QtScrcpy-Keymap-Editor/
├─ server.py              # Local server (Python stdlib): keymap read/write, adb capture, backups (cross-platform)
├─ app.py                 # Standalone entry (bundled to a single exe with PyInstaller)
├─ index.html             # Editor UI (Canvas + vanilla JS, zh/en)
├─ 启动键位编辑器.bat       # Windows launcher
├─ 启动键位编辑器.command   # macOS launcher
├─ start.sh               # Linux launcher
├─ README.md              # Chinese README
├─ README_EN.md           # English README (this file)
├─ LICENSE                # MIT
└─ docs/
   ├─ banner.png
   ├─ screenshot.png      # Chinese UI
   └─ screenshot_en.png   # English UI
```

## ⚙️ How it works

- `server.py` runs a local HTTP server on `127.0.0.1:8765` (works on Windows / macOS / Linux) and exposes:
  - `GET /api/info` — keymap dirs, platform, device list
  - `GET/POST /api/keymap` — read/write the keymap JSON
  - `POST /api/capture` — capture a screenshot via `adb screencap`
- Keymap locations (auto-detected; override with `QTSCRCPY_KEYMAP_DIR`):
  - **Windows**: `%APPDATA%\QtScrcpy\QtScrcpy\keymap\` (runtime), `<QtScrcpy>\keymap\` (template)
  - **macOS**: `~/Library/Application Support/QtScrcpy/.../keymap`, `~/Library/Preferences/QtScrcpy/.../keymap`, `keymap` inside the `.app`, etc.
  - **Linux**: `~/.config/QtScrcpy/.../keymap`
- "Replace" writes to **both** the runtime and template locations by default and keeps a `.bak-<time>` backup.

## ❓ FAQ

| Problem | Fix |
|---|---|
| Page says "service disconnected" | The console/terminal window was closed; restart the launcher |
| Capture fails with `Failed to fetch` | Service not running; restart the launcher |
| macOS: double-clicking `.command` does nothing | `chmod +x` it first, and check Gatekeeper quarantine (see above) |
| macOS: adb not found | `brew install android-platform-tools`, or set `ADB_PATH` |
| Positions are inaccurate | Use "Capture"; for local screenshots, use "Auto-crop" first |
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

- **v1.1.0** — Chinese/English UI toggle (remembered); added macOS (Intel / Apple Silicon) and Linux support; `server.py` is now cross-platform with auto-detection of keymap dirs and `adb`; zip preserves Unix executable bits
- **v1.0.0** — visual editing, device capture, press-to-bind, mouse side buttons, small eyes, auto-backup, one-click replace

## 📄 License

[MIT](LICENSE)
