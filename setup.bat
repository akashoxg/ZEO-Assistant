@echo off
echo ========================================
echo    ZEO Voice Assistant - Quick Setup
echo ========================================
echo.

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt

echo.
echo [2/3] Testing microphone...
python -c "import speech_recognition as sr; m = sr.Microphone(); print('Microphone OK!')"

echo.
echo [3/3] Setup complete!
echo.
echo ========================================
echo    IMPORTANT: Get your FREE API Key
echo ========================================
echo.
echo 1. Go to: https://makersuite.google.com/app/apikey
echo 2. Create an API key
echo 3. Edit config.py and add your key
echo.
echo ========================================
echo    To start ZEO, run: python main.py
echo ========================================
echo.
pause
