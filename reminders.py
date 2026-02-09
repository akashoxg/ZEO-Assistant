"""
ZEO Voice Assistant - Reminders Module
========================================
Manages reminders with persistent storage and notifications.
"""

import json
import re
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional

from config import REMINDERS_FILE, USER_NAME


class ReminderManager:
    """Manages reminders for ZEO."""
    
    def __init__(self):
        """Initialize the reminder manager."""
        self.reminders: List[Dict] = []
        self.reminder_thread: Optional[threading.Thread] = None
        self.running = False
        self.tts = None  # Will be set when TTS is available
        
        self._ensure_data_dir()
        self._load_reminders()
    
    def _ensure_data_dir(self):
        """Ensure the data directory exists."""
        REMINDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    def _load_reminders(self):
        """Load reminders from file."""
        if REMINDERS_FILE.exists():
            try:
                with open(REMINDERS_FILE, 'r', encoding='utf-8') as f:
                    self.reminders = json.load(f)
                print(f"📋 Loaded {len(self.reminders)} reminders")
            except Exception as e:
                print(f"⚠️ Error loading reminders: {e}")
                self.reminders = []
        else:
            self.reminders = []
    
    def _save_reminders(self):
        """Save reminders to file."""
        try:
            with open(REMINDERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Error saving reminders: {e}")
    
    def add_reminder(self, text: str, time_str: str) -> str:
        """
        Add a new reminder.
        
        Args:
            text: Reminder message
            time_str: Time string (e.g., "5 minutes", "2 hours", "3:30 PM")
        
        Returns:
            Confirmation message
        """
        reminder_time = self._parse_time(time_str)
        
        if not reminder_time:
            return f"Sorry {USER_NAME}, mujhe time samajh nahi aaya. Try '5 minutes' ya '3:30 PM'"
        
        reminder = {
            "id": len(self.reminders) + 1,
            "text": text,
            "time": reminder_time.isoformat(),
            "created": datetime.now().isoformat(),
            "notified": False
        }
        
        self.reminders.append(reminder)
        self._save_reminders()
        
        time_display = reminder_time.strftime("%I:%M %p")
        return f"Done {USER_NAME}! Reminder set for {time_display}: {text}"
    
    def _parse_time(self, time_str: str) -> Optional[datetime]:
        """Parse time string to datetime."""
        time_str = time_str.lower().strip()
        now = datetime.now()
        
        # Pattern: X minutes/hours
        relative_pattern = r'(\d+)\s*(minute|minutes|min|hour|hours|hr|second|seconds|sec)'
        match = re.search(relative_pattern, time_str)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)
            
            if 'hour' in unit or 'hr' in unit:
                return now + timedelta(hours=amount)
            elif 'minute' in unit or 'min' in unit:
                return now + timedelta(minutes=amount)
            elif 'second' in unit or 'sec' in unit:
                return now + timedelta(seconds=amount)
        
        # Pattern: HH:MM AM/PM
        time_pattern = r'(\d{1,2}):?(\d{2})?\s*(am|pm)?'
        match = re.search(time_pattern, time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2)) if match.group(2) else 0
            period = match.group(3)
            
            if period == 'pm' and hour != 12:
                hour += 12
            elif period == 'am' and hour == 12:
                hour = 0
            
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            return target
        
        return None
    
    def list_reminders(self) -> str:
        """Get list of pending reminders."""
        pending = [r for r in self.reminders if not r['notified']]
        
        if not pending:
            return f"{USER_NAME}, abhi koi pending reminder nahi hai."
        
        lines = [f"📋 {USER_NAME}, aapke {len(pending)} reminders hain:"]
        for r in pending[:5]:  # Show max 5
            time_obj = datetime.fromisoformat(r['time'])
            time_str = time_obj.strftime("%I:%M %p")
            lines.append(f"  • {time_str}: {r['text']}")
        
        if len(pending) > 5:
            lines.append(f"  ... aur {len(pending) - 5} aur hain")
        
        return "\n".join(lines)
    
    def clear_reminders(self) -> str:
        """Clear all reminders."""
        count = len(self.reminders)
        self.reminders = []
        self._save_reminders()
        return f"Done! {count} reminders clear kar diye."
    
    def check_reminders(self) -> List[Dict]:
        """Check for due reminders."""
        now = datetime.now()
        due = []
        
        for reminder in self.reminders:
            if reminder['notified']:
                continue
            
            reminder_time = datetime.fromisoformat(reminder['time'])
            if reminder_time <= now:
                reminder['notified'] = True
                due.append(reminder)
        
        if due:
            self._save_reminders()
        
        return due
    
    def start_background_checker(self, tts_callback):
        """Start background thread to check reminders."""
        self.tts = tts_callback
        self.running = True
        
        def checker():
            while self.running:
                due = self.check_reminders()
                for reminder in due:
                    message = f"Reminder for {USER_NAME}: {reminder['text']}"
                    print(f"🔔 {message}")
                    if self.tts:
                        self.tts(message)
                time.sleep(30)  # Check every 30 seconds
        
        self.reminder_thread = threading.Thread(target=checker, daemon=True)
        self.reminder_thread.start()
        print("⏰ Reminder checker started!")
    
    def stop(self):
        """Stop the background checker."""
        self.running = False


# Singleton instance
_reminder_manager = None

def get_reminder_manager() -> ReminderManager:
    """Get the singleton reminder manager."""
    global _reminder_manager
    if _reminder_manager is None:
        _reminder_manager = ReminderManager()
    return _reminder_manager


if __name__ == "__main__":
    # Test reminders
    rm = ReminderManager()
    
    print("\n📋 Testing Reminder System...")
    print("-" * 40)
    
    # Test adding reminders
    print(rm.add_reminder("Take a break", "1 minute"))
    print(rm.add_reminder("Drink water", "5 minutes"))
    print()
    print(rm.list_reminders())
