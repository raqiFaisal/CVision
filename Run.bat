@echo off
setlocal
cd /d "%~dp0"
set "PATH=%ProgramFiles%\Tesseract-OCR;%LOCALAPPDATA%\Programs\Tesseract-OCR;%PATH%"
if not exist ".venv\Scripts\python.exe" (
 echo Please run Install.bat first.
 pause
 exit /b 1
)
where tesseract.exe >nul 2>&1 || echo Scanned PDFs need Tesseract OCR. Text PDFs still work.
.venv\Scripts\python.exe launch.py
if errorlevel 1 pause
