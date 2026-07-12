# Setting Up Shutdown Medicine Reminders

This guide explains how to enable medicine reminders when you close/shutdown your laptop.

## What It Does
- Monitors for Windows shutdown/sleep events
- Shows a system notification with your medicine reminders before the system closes
- Keeps running in the background while you use your computer

## Installation

### 1. Install Required Dependencies
```bash
pip install -r requirements.txt
```

The new dependencies added:
- `win10toast` - For Windows system notifications
- `wmi` - For monitoring system events (requires Windows)
- `pywin32` - Supporting library for WMI

### 2. Run the Reminder Service

You have three options:

#### **Option A: Simple Batch File (Recommended for Windows)**
Double-click `start_reminder_service.bat` to start the service in the background.

```cmd
start_reminder_service.bat
```

Then run your Flask app in another terminal:
```bash
python app.py
```

#### **Option B: Manual Terminal Start**
Open TWO terminal windows (or use split terminals in VS Code):

**Terminal 1** - Start the reminder service:
```bash
.venv\Scripts\activate
python shutdown_reminder.service
```

**Terminal 2** - Start the Flask app:
```bash
.venv\Scripts\activate
python app.py
```

#### **Option C: Run in Background with Python**
```bash
python -c "import subprocess; subprocess.Popen(['python', 'shutdown_reminder.py'])"
python app.py
```

## How to Use

1. **Start both services** (reminder service + Flask app)
2. **Add your medicine reminders** in the web app at http://127.0.0.1:5000
3. **When you shutdown/close your laptop**, a Windows notification will appear showing your medicine reminders
4. **Take your medicine** before the system closes

## Example Reminders
- 08:00 - Aspirin
- 14:00 - Blood Pressure Medicine  
- 20:00 - Vitamin D

All active reminders will be shown in a single notification when shutdown is detected.

## Troubleshooting

### "WMI initialization error"
- The service falls back to polling mode
- This is normal and the app will still work

### Notifications not showing
- Check that your Windows notification settings allow notifications
- Ensure the reminder service is running
- Try clicking the notification toast area in Windows

### Permission denied errors
- Run your terminal as Administrator if WMI monitoring fails
- The fallback mode doesn't require admin

## Stopping the Service

To stop the reminder service:
1. **If using batch file**: Close the "Medicine Reminder Service" window
2. **If in terminal**: Press `Ctrl+C` to stop
3. **If running hidden**: Find `python shutdown_reminder.py` in Task Manager and end the process

## Technical Details

The service uses Windows Management Instrumentation (WMI) to listen for:
- `Win32_ComputerShutdownEvent` - System shutdown
- `Win32_ProcessStopTrace` - System stopping

If WMI is not available, it falls back to periodic polling mode.
