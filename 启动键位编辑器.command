#!/bin/bash
# QtScrcpy Keymap Editor — macOS launcher
# 双击运行；如提示「无法打开」，先在终端执行：
#   chmod +x "启动键位编辑器.command"
cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
  echo "未找到 python3。请先安装 Python 3："
  echo "  brew install python3     # 或从 https://www.python.org/downloads/ 下载"
  read -n 1 -s -r -p "按任意键退出..."
  echo
  exit 1
fi

echo "使用 Python: $(command -v python3)"
exec python3 server.py
