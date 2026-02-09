"""
ZEO Voice Assistant - Command Router
======================================
Routes user commands to appropriate handlers.
"""

import re
from typing import Tuple, Optional
from daily_tasks import get_daily_tasks
from reminders import get_reminder_manager
from ai_brain import get_brain
from config import USER_NAME


class CommandRouter:
    """Routes voice commands to appropriate handlers."""
    
    def __init__(self):
        """Initialize the command router."""
        self.daily_tasks = get_daily_tasks()
        self.reminders = get_reminder_manager()
        self.ai_brain = get_brain()
    
    def route(self, command: str) -> str:
        """
        Route a command to the appropriate handler.
        
        Args:
            command: User's voice command
        
        Returns:
            Response string
        """
        command_lower = command.lower().strip()
        
        # Check for specific command patterns
        handler, response = self._check_patterns(command_lower, command)
        if response:
            return response
        
        # Default to AI conversation
        return self.ai_brain.think(command)
    
    def _check_patterns(self, cmd_lower: str, original: str) -> Tuple[Optional[str], Optional[str]]:
        """Check command against known patterns."""
        
        # ===== TIME & DATE =====
        if any(word in cmd_lower for word in ['time', 'samay', 'baje', 'kitne baje']):
            return 'time', self.daily_tasks.get_time()
        
        if any(word in cmd_lower for word in ['date', 'tarikh', 'aaj', 'din', 'today']):
            if 'reminder' not in cmd_lower:
                return 'date', self.daily_tasks.get_date()
        
        # ===== APP OPENING =====
        open_patterns = [
            r'open\s+(.+)',
            r'launch\s+(.+)',
            r'start\s+(.+)',
            r'(.+)\s+kholo',
            r'(.+)\s+open\s+karo',
            r'(.+)\s+chalu\s+karo'
        ]
        for pattern in open_patterns:
            match = re.search(pattern, cmd_lower)
            if match:
                app_name = match.group(1).strip()
                return 'open', self.daily_tasks.open_application(app_name)
        
        # ===== WEB SEARCH =====
        search_patterns = [
            r'search\s+(?:for\s+)?(.+)',
            r'google\s+(.+)',
            r'(.+)\s+search\s+karo',
            r'(.+)\s+dhundho',
            r'find\s+(.+)'
        ]
        for pattern in search_patterns:
            match = re.search(pattern, cmd_lower)
            if match:
                query = match.group(1).strip()
                return 'search', self.daily_tasks.search_web(query)
        
        # ===== WEBSITE =====
        website_patterns = [
            r'go\s+to\s+(.+\.(?:com|org|in|net|io))',
            r'open\s+website\s+(.+)',
            r'(.+\.(?:com|org|in|net|io))\s+kholo'
        ]
        for pattern in website_patterns:
            match = re.search(pattern, cmd_lower)
            if match:
                url = match.group(1).strip()
                return 'website', self.daily_tasks.open_website(url)
        
        # ===== REMINDERS =====
        # Add reminder
        reminder_patterns = [
            r'(?:set\s+)?(?:a\s+)?reminder\s+(?:to\s+)?(.+?)\s+(?:in|at|after)\s+(.+)',
            r'remind\s+me\s+(?:to\s+)?(.+?)\s+(?:in|at|after)\s+(.+)',
            r'(.+?)\s+(?:ke\s+liye|ka)\s+reminder\s+(?:set\s+karo|lagao)\s+(.+)',
            r'(.+)\s+(?:minute|hour|baje).+reminder'
        ]
        for pattern in reminder_patterns:
            match = re.search(pattern, cmd_lower)
            if match:
                text = match.group(1).strip()
                time_str = match.group(2).strip() if len(match.groups()) > 1 else "5 minutes"
                return 'reminder_add', self.reminders.add_reminder(text, time_str)
        
        # List reminders
        if any(phrase in cmd_lower for phrase in ['my reminder', 'list reminder', 'show reminder', 
                                                    'mere reminder', 'reminder dikha', 'reminder kya']):
            return 'reminder_list', self.reminders.list_reminders()
        
        # Clear reminders
        if any(phrase in cmd_lower for phrase in ['clear reminder', 'delete reminder', 
                                                    'reminder delete', 'reminder hata']):
            return 'reminder_clear', self.reminders.clear_reminders()
        
        # ===== WEATHER =====
        weather_patterns = [
            r'weather\s+(?:in\s+)?(\w+)?',
            r'mausam\s+(?:kaisa\s+)?(?:hai\s+)?(\w+)?',
            r'(\w+)\s+(?:ka\s+)?(?:weather|mausam)'
        ]
        for pattern in weather_patterns:
            match = re.search(pattern, cmd_lower)
            if match:
                city = match.group(1) if match.group(1) else "Delhi"
                return 'weather', self.daily_tasks.get_weather(city)
        
        if 'weather' in cmd_lower or 'mausam' in cmd_lower:
            return 'weather', self.daily_tasks.get_weather()
        
        # ===== MUSIC =====
        music_patterns = [
            r'play\s+music(?:\s+on\s+(.+))?',
            r'music\s+(?:chalao|bajao)(?:\s+(.+))?',
            r'open\s+(spotify|youtube\s*music|gaana|jiosaavn)'
        ]
        for pattern in music_patterns:
            match = re.search(pattern, cmd_lower)
            if match:
                platform = match.group(1) if match.group(1) else "youtube"
                return 'music', self.daily_tasks.play_music(platform)
        
        # ===== JOKE =====
        if any(word in cmd_lower for word in ['joke', 'funny', 'hasao', 'mazak', 'chutkula']):
            return 'joke', self.daily_tasks.tell_joke()
        
        # ===== SCREENSHOT =====
        if any(word in cmd_lower for word in ['screenshot', 'screen shot', 'capture screen']):
            return 'screenshot', self.daily_tasks.take_screenshot()
        
        # ===== STOP/EXIT =====
        if any(word in cmd_lower for word in ['stop', 'exit', 'quit', 'bye', 'goodbye', 
                                                'band karo', 'ruk jao', 'bye bye']):
            return 'exit', f"Goodbye {USER_NAME}! Jab zaroorat ho, 'Hey ZEO' bolo!"
        
        # ===== THANK YOU =====
        if any(word in cmd_lower for word in ['thank', 'thanks', 'shukriya', 'dhanyawad']):
            return 'thanks', f"Arey {USER_NAME}, koi baat nahi! Main hamesha ready hoon!"
        
        # No pattern matched
        return None, None


# Singleton instance
_router = None

def get_router() -> CommandRouter:
    """Get singleton router instance."""
    global _router
    if _router is None:
        _router = CommandRouter()
    return _router


def route_command(command: str) -> str:
    """Convenience function to route a command."""
    return get_router().route(command)


if __name__ == "__main__":
    # Test the router
    router = CommandRouter()
    
    test_commands = [
        "What time is it?",
        "Open notepad",
        "Search for Python tutorials",
        "Set a reminder to drink water in 5 minutes",
        "Tell me a joke",
        "Weather in Mumbai",
        "Play music on spotify"
    ]
    
    print("\n🔀 Testing Command Router...")
    print("-" * 40)
    
    for cmd in test_commands:
        print(f"\n👤 Command: {cmd}")
        response = router.route(cmd)
        print(f"🤖 Response: {response}")
