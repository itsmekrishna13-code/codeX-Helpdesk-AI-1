@echo off
cd D:\Srujan hackathon\codeX\backend
:loop
py -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 >> backend_log.txt 2>&1
timeout /t 5 >nul
goto loop