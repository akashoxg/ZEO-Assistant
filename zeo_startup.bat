@echo off
:: ZEO Voice Assistant - Startup Launcher
:: Runs startup_ask.py to prompt user

set ZEO_PATH=c:\Users\akash\OneDrive\Desktop\ZEO - my assistant
cd /d "%ZEO_PATH%"

:: Run the prompt script (hidden console for the launcher itself)
start /min pythonw startup_ask.py

exit
