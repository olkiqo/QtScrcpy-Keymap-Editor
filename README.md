# QtScrcpy 键位映射编辑器

**[English](README_EN.md) | 简体中文**

![banner](docs/banner.png)

一个基于网页的 **QtScrcpy 键位映射可视化编辑器**：载入游戏截图 → 在画面上点选/拖动键位 → 自动生成 JSON → 一键写回 QtScrcpy（自动备份）。

> 零依赖：只用 Python 标准库 + 浏览器，不用装任何包。

## ⬇️ 下载

- **最新版 ZIP（v1.0.0）**：[QtScrcpy-Keymap-Editor-v1.0.0.zip](https://github.com/olkiqo/QtScrcpy-Keymap-Editor/releases/download/v1.0.0/QtScrcpy-Keymap-Editor-v1.0.0.zip)
- 或克隆仓库：`git clone https://github.com/olkiqo/QtScrcpy-Keymap-Editor.git`

## 界面预览

中文界面：

![截图](docs/screenshot.png)

英文界面：

![英文截图](docs/screenshot_en.png)

## ✨ 功能特性

- 🖼️ **可视化对位** — 在截图/投屏画面上直接点选、拖动键位节点，所见即所得
- 📷 **从设备实时截图** — 调用 adb `screencap` 抓取真实画面，坐标即设备画面坐标，避免黑边/缩放误差
- ⌨️ **按下即绑定** — 放好位置后直接按键盘按键，自动转成 QtScrcpy 的 `Key_XX`
- 🖱️ **鼠标键完整支持** — 左键 / 中键 / 右键 / 鼠标4-5（`XButton1` / `XButton2`）
- 👁️ **小眼睛（视野）配置** — 触发键与位置可视化设置（类型固定 `KMT_CLICK`）
- 🎚️ **视角参数** — `startPos`、`speedRatioX/Y` 直接调，越小越灵敏
- 📝 **JSON 原文编辑** — 可视化与原文双向同步
- 📤 **导出 / 直接替换** — 下载 JSON，或一键写入 QtScrcpy（运行时目录 + 模板目录，写前自动备份 `.bak-时间`）
- 🧹 **自动去黑边** — 本地截图带黑边时一键裁掉
- 💓 **服务状态灯** — 页面顶部实时显示服务在线/断开
- 🌐 **中/英切换** — 右上角按钮一键切换界面语言（自动记忆）

## 🚀 快速开始

1. 安装 [Python 3](https://www.python.org/)（Windows）
2. 将本目录放到 QtScrcpy 的安装目录下（或任意位置，工具会自动拼接 `../keymap`、`../adb.exe`）
3. 双击 **`启动键位编辑器.bat`**
4. 浏览器自动打开 `http://127.0.0.1:8765`
5. 点「从设备截图」→「＋ 添加键位」→ 在画面上点位置 → 直接按键盘键
6. 点「直接替换」，回到 QtScrcpy 重新选择一次键位脚本并按下 `~` 开启映射

> ⚠️ 启动后会有一个黑色命令行窗口，**请保持打开**（关闭即停止服务）。

## 📁 目录结构

```
QtScrcpy-Keymap-Editor/
├─ server.py          # 本地服务（Python 标准库）：读写键位 / adb 截图 / 自动备份
├─ index.html         # 编辑器界面（Canvas + 原生 JS）
├─ 启动键位编辑器.bat   # 一键启动（自动寻找 Python）
├─ LICENSE            # MIT
└─ docs/
   ├─ banner.png
   └─ screenshot.png
```

## ⚙️ 工作原理

- `server.py` 在 `127.0.0.1:8765` 起一个本地 HTTP 服务，提供：
  - `GET /api/info` 键位目录、设备列表
  - `GET/POST /api/keymap` 读写键位 JSON
  - `POST /api/capture` 调用 `adb screencap` 截图
- 键位文件位置：
  - **运行时（QtScrcpy 实际读取）**：`%APPDATA%\QtScrcpy\QtScrcpy\keymap\`
  - **模板（安装目录自带）**：`<QtScrcpy>\keymap\`
- 「直接替换」默认**两份都写**，并生成 `.bak-时间` 备份。

## ❓ 常见问题

| 问题 | 解决 |
|---|---|
| 页面提示「服务已断开」 | 命令行窗口被关掉了，重新双击 `启动键位编辑器.bat` |
| 点截图报 `Failed to fetch` | 同上，服务未运行或已断开 |
| 键位坐标不准 | 用「从设备截图」；本地截图请先「自动去黑边」 |
| 视角太飘/太木 | 调 `speedRatioX/Y`：**越小越灵敏，越大越迟钝** |
| 改了文件不生效 | 在 QtScrcpy 里重新选择一次键位脚本，再按 `~` |

## 🧭 键位 JSON 速查

```json
{
  "switchKey": "Key_QuoteLeft",
  "mouseMoveMap": {
    "startPos": { "x": 0.57, "y": 0.26 },
    "speedRatioX": 2.2,
    "speedRatioY": 1.0,
    "smallEyes": {
      "comment": "小眼睛", "type": "KMT_CLICK",
      "key": "Key_Alt", "pos": { "x": 0.763, "y": 0.298 },
      "switchMap": false
    }
  },
  "keyMapNodes": [
    { "comment": "开枪", "type": "KMT_CLICK", "key": "LeftButton",
      "pos": { "x": 0.79, "y": 0.717 }, "switchMap": false }
  ]
}
```

- 坐标是**相对坐标**（0~1），以画面左上角为原点
- `speedRatio = 拖动距离 / 鼠标位移`，所以**数值越大越迟钝**

## 📜 更新日志

- **v1.0.0** — 可视化编辑、设备截图、按下即绑定、鼠标侧键、小眼睛、自动备份、直接替换

## 📄 许可证

[MIT](LICENSE)
