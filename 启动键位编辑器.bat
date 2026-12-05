@echo off
chcp 65001 >nul
title QtScrcpy Keymap Editor
cd /d "%~dp0"
set "PY="
where python >nul 2>nul
if not errorlevel 1 (
  python -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  where py >nul 2>nul
  if not errorlevel 1 (
    py -c "import sys" >nul 2>nul
    if not errorlevel 1 set "PY=py"
  )
)
if not defined PY (
  set "PY=C:\Users\peshi\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
)
echo Using Python: %PY%
"%PY%" "%~dp0server.py"
pause
