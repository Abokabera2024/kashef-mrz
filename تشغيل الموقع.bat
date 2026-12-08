@echo off
chcp 65001 >nul
cd /d "%~dp0backend"
python -m pip install -q -r requirements.txt
echo.
echo افتح على الكمبيوتر:  http://localhost:8000
echo ومن الموبايل (نفس الواي فاي) افتح العنوان اللي تحت ده بعد :8000
ipconfig | findstr /i "IPv4"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
