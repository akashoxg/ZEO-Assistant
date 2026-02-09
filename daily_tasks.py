"""
ZEO Voice Assistant - Daily Tasks Module
==========================================
Handles daily routine tasks like opening apps, web search, etc.
"""

import os
import subprocess
import webbrowser
from datetime import datetime
import requests

from config import USER_NAME


class DailyTasks:
    """Handles daily routine tasks for ZEO."""
    
    def __init__(self):
        """Initialize daily tasks handler."""
        # Common Windows applications
        self.apps = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe",
            "explorer": "explorer.exe",
            "file explorer": "explorer.exe",
            "command prompt": "cmd.exe",
            "cmd": "cmd.exe",
            "terminal": "wt.exe",
            "settings": "ms-settings:",
            "control panel": "control.exe",
            "task manager": "taskmgr.exe",
            "word": "winword.exe",
            "excel": "excel.exe",
            "powerpoint": "powerpnt.exe",
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "spotify": "spotify.exe",
            "vscode": "code",
            "vs code": "code",
            "visual studio code": "code"
        }
    
    def open_application(self, app_name: str) -> str:
        """
        Open an application by name.
        
        Args:
            app_name: Name of the application to open
        
        Returns:
            Status message
        """
        app_lower = app_name.lower().strip()
        
        # Check if it's a known app
        if app_lower in self.apps:
            try:
                app_path = self.apps[app_lower]
                if app_path.startswith("ms-"):
                    os.system(f"start {app_path}")
                else:
                    subprocess.Popen(app_path, shell=True)
                return f"Opening {app_name} for you, {USER_NAME}!"
            except Exception as e:
                return f"Sorry, couldn't open {app_name}. Error: {e}"
        
        # Try to open it directly
        try:
            os.startfile(app_name)
            return f"Opening {app_name}!"
        except:
            pass
        
        # Try searching in start menu
        try:
            subprocess.Popen(f'start "" "{app_name}"', shell=True)
            return f"Trying to open {app_name}..."
        except:
            return f"Sorry {USER_NAME}, mujhe {app_name} nahi mila. Kya naam sahi hai?"
    
    def search_web(self, query: str) -> str:
        """
        Search the web using default browser.
        
        Args:
            query: Search query
        
        Returns:
            Status message
        """
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(search_url)
        return f"Searching Google for '{query}'..."
    
    def open_website(self, url: str) -> str:
        """
        Open a website in the default browser.
        
        Args:
            url: Website URL
        
        Returns:
            Status message
        """
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        webbrowser.open(url)
        return f"Opening {url}..."
    
    def get_time(self) -> str:
        """Get current time."""
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        return f"{USER_NAME}, abhi {time_str} baj rahe hain."
    
    def get_date(self) -> str:
        """Get current date."""
        now = datetime.now()
        date_str = now.strftime("%d %B %Y, %A")
        return f"Aaj {date_str} hai."
    
    def get_weather(self, city: str = "Delhi") -> str:
        """
        Get weather information.
        
        Args:
            city: City name
        
        Returns:
            Weather information string
        """
        try:
            # Using wttr.in for simple weather (no API key needed)
            response = requests.get(
                f"https://wttr.in/{city}?format=%C+%t",
                timeout=5
            )
            if response.status_code == 200:
                weather = response.text.strip()
                return f"{city} ka weather: {weather}"
            else:
                return f"Sorry, {city} ka weather nahi mil paya."
        except Exception as e:
            return f"Weather check nahi ho paya. Internet connection check karo."
    
    def play_music(self, platform: str = "youtube") -> str:
        """
        Open music platform.
        
        Args:
            platform: Music platform name
        
        Returns:
            Status message
        """
        music_urls = {
            "youtube": "https://music.youtube.com",
            "youtube music": "https://music.youtube.com",
            "spotify": "https://open.spotify.com",
            "gaana": "https://gaana.com",
            "jiosaavn": "https://www.jiosaavn.com",
            "wynk": "https://wynk.in"
        }
        
        platform_lower = platform.lower()
        if platform_lower in music_urls:
            webbrowser.open(music_urls[platform_lower])
            return f"Opening {platform} for music!"
        else:
            webbrowser.open(music_urls["youtube"])
            return "Opening YouTube Music!"
    
    def set_volume(self, level: int) -> str:
        """
        Set system volume (Windows).
        
        Args:
            level: Volume level (0-100)
        
        Returns:
            Status message
        """
        try:
            # Using nircmd for volume control (if available)
            # Otherwise, returning guidance
            level = max(0, min(100, level))
            return f"Volume control through voice coming soon! Abhi {level}% set karna hai."
        except:
            return "Volume control not available right now."
    
    def take_screenshot(self) -> str:
        """Take a screenshot."""
        try:
            import pyautogui
            from pathlib import Path
            
            screenshots_dir = Path.home() / "Pictures" / "ZEO Screenshots"
            screenshots_dir.mkdir(exist_ok=True)
            
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            filepath = screenshots_dir / filename
            
            screenshot = pyautogui.screenshot()
            screenshot.save(str(filepath))
            
            return f"Screenshot saved: {filepath}"
        except ImportError:
            return "Screenshot ke liye pyautogui install karo: pip install pyautogui"
        except Exception as e:
            return f"Screenshot nahi le paya: {e}"
    
    def tell_joke(self) -> str:
        """Tell a random joke."""
        jokes = [
            "Ek programmer ne apni biwi se kaha: 'Go to the market, get 1 egg. If they have milk, get 12.' Biwi 12 eggs le aayi kyunki milk thi! 😄",
            "Bug fix karte karte 3 naye bugs aa gaye. Yahi toh developer life hai! 😅",
            "Student: 'Sir WiFi ka password kya hai?' Teacher: 'Padhai karo!' Student: *types* 'PadhaiKaro' - Incorrect password. 😂",
            "Boss: 'Tumhara kaam kaisa chal raha hai?' Me: 'localhost pe toh sab theek hai!' 🤣",
            "Programmer ki prayer: 'Bhagwan, agar tu hai toh mera code pehli baar mein run kara de!' 🙏😄"
        ]
        import random
        return random.choice(jokes)


# Singleton instance
_daily_tasks = None

def get_daily_tasks() -> DailyTasks:
    """Get the singleton daily tasks instance."""
    global _daily_tasks
    if _daily_tasks is None:
        _daily_tasks = DailyTasks()
    return _daily_tasks


if __name__ == "__main__":
    # Test daily tasks
    dt = DailyTasks()
    
    print("\n🛠️ Testing Daily Tasks...")
    print("-" * 40)
    
    print(dt.get_time())
    print(dt.get_date())
    print(dt.tell_joke())
