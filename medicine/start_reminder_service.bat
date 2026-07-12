@echo off
REM This batch file starts the medicine reminder service in the background

echo Starting Medicine Reminder Service...

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start the shutdown reminder service
start "Medicine Reminder Service" python shutdown_reminder.py

echo Medicine Reminder Service started in the background.
echo You can now run: python app.py
pause
