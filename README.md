# ZEO - Your Personal Voice Assistant 🎤

```
███████╗███████╗ ██████╗ 
╚══███╔╝██╔════╝██╔═══██╗
  ███╔╝ █████╗  ██║   ██║
 ███╔╝  ██╔══╝  ██║   ██║
███████╗███████╗╚██████╔╝
╚══════╝╚══════╝ ╚═════╝ 
```

A personalized voice assistant for Windows that responds to **"Hey ZEO"**, speaks Hindi/Hinglish/English, and helps with daily tasks!

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎤 **Wake Word** | Say "Hey ZEO" to activate |
| 🗣️ **Multilingual** | Hindi, Hinglish, and English support |
| 💬 **AI Conversations** | Powered by Google Gemini |
| 🔔 **Reminders** | Set and manage voice reminders |
| 📱 **App Launch** | Open any application by voice |
| 🔍 **Web Search** | Search Google hands-free |
| ⏰ **Time/Date** | Quick queries |
| 🌤️ **Weather** | Get weather updates |
| 😄 **Entertainment** | Tell jokes and more! |

## 🚀 Quick Start

### 1. Install Dependencies

```powershell
cd "c:\Users\akash\OneDrive\Desktop\ZEO - my assistant"
pip install -r requirements.txt
```

> **Note for PyAudio**: If pip install fails, download the wheel from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) and install manually.

### 2. Get Gemini API Key (FREE)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key
4. Open `config.py` and replace `YOUR_API_KEY_HERE` with your key

### 3. Run ZEO

```powershell
python main.py
```

## 🎯 Usage Modes

| Mode | Command | Description |
|------|---------|-------------|
| **Interactive** | `python main.py` | Press ENTER to speak |
| **Wake Word** | `python main.py --wake` | Say "Hey ZEO" to activate |
| **Text Only** | `python main.py --text` | Type commands (no voice) |

## 🗣️ Example Commands

### English
- "What time is it?"
- "Open Notepad"
- "Search for Python tutorials"
- "Set a reminder to take medicine in 30 minutes"
- "What's the weather in Delhi?"
- "Tell me a joke"

### Hindi/Hinglish
- "Kya time hua?"
- "Chrome kholo"
- "YouTube search karo Python sikho"
- "5 minute mein reminder set karo - paani peena hai"
- "Mumbai ka mausam kaisa hai?"
- "Koi joke sunao"

## 📁 Project Structure

```
ZEO - my assistant/
├── main.py                    # Main entry point
├── config.py                  # Configuration settings
├── ai_brain.py               # Gemini AI integration
├── speech_recognition_module.py  # Speech to text
├── text_to_speech.py         # Text to speech
├── wake_word.py              # Wake word detection
├── command_router.py         # Command routing
├── daily_tasks.py            # App launch, search, etc.
├── reminders.py              # Reminder management
├── requirements.txt          # Dependencies
└── data/
    └── reminders.json        # Saved reminders
```

## ⚙️ Configuration

Edit `config.py` to customize:

```python
ASSISTANT_NAME = "ZEO"      # Assistant's name
USER_NAME = "Akash"         # Your name
GEMINI_API_KEY = "..."      # Your API key
TTS_RATE = 150              # Speech speed
```

## 🛠️ Troubleshooting

### "PyAudio not found"
```powershell
pip install pipwin
pipwin install pyaudio
```

### "Microphone not working"
1. Check microphone permissions in Windows Settings
2. Ensure correct microphone is set as default

### "Speech not recognized"
- Speak clearly and closer to the microphone
- Check internet connection (required for Google Speech API)

## 🤝 Created By

Built with ❤️ for **Akash** by Antigravity AI Assistant

---

**Say "Hey ZEO" and let's get started!** 🚀
