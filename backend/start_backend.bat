@echo off
echo ========================================
echo Starting backend service...
echo ========================================
cd /d d:\aliyun-ops\backend
echo Current directory: %CD%
echo.
echo Python version:
venv\Scripts\python.exe --version
echo.
echo Running main.py...
venv\Scripts\python.exe main.py 2>&1
echo.
echo Exit code: %ERRORLEVEL%
echo.
echo Press any key to exit...
pause >nul
