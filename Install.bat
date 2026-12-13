@echo off
setlocal
cd /d "%~dp0"
py -3.12 -c "import struct;assert struct.calcsize('P')==8" >nul 2>&1
if errorlevel 1 (
 echo Please install Python 3.12 x64 with the Python launcher from python.org.
 pause
 exit /b 1
)
py -3.12 -m venv .venv || goto failed
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-windows.txt || goto failed
.venv\Scripts\python.exe setup_model.py || goto failed
set "PATH=%ProgramFiles%\Tesseract-OCR;%LOCALAPPDATA%\Programs\Tesseract-OCR;%PATH%"
where tesseract.exe >nul 2>&1
if errorlevel 1 winget install --id UB-Mannheim.TesseractOCR --exact
.venv\Scripts\python.exe -c "from local_model import start;start();print('Local model ready.')" || goto failed
echo Setup complete. Open Run.bat to start CVision.
pause
exit /b 0
:failed
echo Setup failed. Check the message above and run Install.bat again.
pause
exit /b 1
