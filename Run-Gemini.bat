@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Please run Install.bat first.
 pause
 exit /b 1
)
set "PATH=%ProgramFiles%\Tesseract-OCR;%LOCALAPPDATA%\Programs\Tesseract-OCR;%PATH%"
.venv\Scripts\python.exe launch.py --gemini
if errorlevel 1 pause
