@echo off
REM Morning intraday briefing runner (for Windows Task Scheduler)
cd /d "C:\Users\patel\Desktop\PROJECTS\stock-api"
set PYTHONIOENCODING=utf-8
"C:\Users\patel\AppData\Local\Programs\Python\Python311\python.exe" -X utf8 -m app.cli send-briefing --top-n 10 >> "C:\Users\patel\Desktop\PROJECTS\stock-api\briefing.log" 2>&1
