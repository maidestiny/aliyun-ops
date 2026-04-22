@echo off
echo ========================================
echo 阿里云运维平台 - 后端服务启动脚本
echo ========================================
cd /d d:\aliyun-ops\backend
echo.
echo 当前目录: %CD%
echo.
echo Python 版本:
.\venv\Scripts\python.exe --version
echo.
echo 启动后端服务...
echo 服务地址: http://localhost:8000
echo.
.\venv\Scripts\python.exe main.py
