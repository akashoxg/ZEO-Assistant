"""
╔═══════════════════════════════════════════════════════════════════╗
║                    ZEO - Your Personal Assistant                   ║
║                         "Hey ZEO, I'm listening!"                  ║
╚═══════════════════════════════════════════════════════════════════╝

Main entry point for the ZEO Voice Assistant.
Run this file to start ZEO: python main.py
"""

import sys
import time
import random
import threading

from config import ASSISTANT_NAME, USER_NAME, GREETINGS
from text_to_speech import get_tts, speak
from speech_recognition_module import get_recognizer
from command_router import route_command
from reminders import get_reminder_manager
from wake_word import get_wake_word_detector, SimpleWakeWord

# Try to import GUI popup
try:
    from gui_popup import ZEOPopup
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("ℹ️ GUI popup not available")


class ZEOAssistant:
    """Main ZEO Assistant class that orchestrates all modules."""
    
    def __init__(self, use_gui: bool = True):
        """Initialize ZEO."""
        print("""
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║     ███████╗███████╗ ██████╗                                      ║
║     ╚══███╔╝██╔════╝██╔═══██╗                                     ║
║       ███╔╝ █████╗  ██║   ██║                                     ║
║      ███╔╝  ██╔══╝  ██║   ██║                                     ║
║     ███████╗███████╗╚██████╔╝                                     ║
║     ╚══════╝╚══════╝ ╚═════╝                                      ║
║                                                                   ║
║          Your Personal Voice Assistant                            ║
║          Created for Akash                                        ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
        """)
        
        print("🚀 Initializing ZEO...")
        print("-" * 50)
        
        # Initialize components
        self.tts = get_tts()
        self.recognizer = get_recognizer()
        self.reminders = get_reminder_manager()
        self.wake_detector = None
        
        # GUI popup (Siri-like interface)
        self.use_gui = use_gui and GUI_AVAILABLE
        self.popup = ZEOPopup() if self.use_gui else None
        if self.use_gui:
            print("✅ GUI popup: enabled")
        
        self.running = False
        self.listening_for_command = False
        
        print("-" * 50)
        print("✅ ZEO is ready!")
    
    def greet(self):
        """Greet the user."""
        greeting = random.choice(GREETINGS)
        speak(greeting)
    
    def show_popup(self, status: str = "👋 Hey! How can I help?"):
        """Show the Siri-like popup."""
        if self.popup:
            # Run popup in separate thread
            def _show():
                self.popup.show(status)
            thread = threading.Thread(target=_show, daemon=True)
            thread.start()
            time.sleep(0.3)  # Brief pause for popup to appear
    
    def hide_popup(self, delay: float = 2.0):
        """Hide the popup after delay."""
        if self.popup:
            self.popup.hide_after(delay)
    
    def on_wake_word(self):
        """Called when wake word is detected."""
        if self.listening_for_command:
            return  # Already listening
        
        self.listening_for_command = True
        
        try:
            # Show popup with greeting
            if self.popup:
                self.show_popup(f"👋 Hey {USER_NAME}! How can I help?")
                time.sleep(0.5)
                self.popup.set_listening()
            
            # Greet user (voice)
            self.greet()
            
            # Listen for command
            command = self.recognizer.listen()
            
            if command:
                print(f"\n👤 {USER_NAME}: {command}")
                
                # Update popup with user's command
                if self.popup:
                    self.popup.show_user_input(command)
                    self.popup.set_thinking()
                
                # Route command and get response
                response = route_command(command)
                
                # Update popup with response
                if self.popup:
                    self.popup.show_response(response)
                    self.popup.set_speaking()
                
                # Speak response
                if response:
                    speak(response)
                
                # Hide popup after speaking
                if self.popup:
                    self.hide_popup(3.0)
                
                # Check for exit command
                if any(word in command.lower() for word in ['bye', 'exit', 'quit', 'stop']):
                    self.stop()
            else:
                if self.popup:
                    self.popup.update_status("❌ Couldn't hear you")
                    self.hide_popup(2.0)
                speak("Sorry, main sun nahi paya. Phir se bolo.")
        
        finally:
            self.listening_for_command = False
    
    def on_wake_word_with_popup(self):
        """Wake word handler that shows popup."""
        # Show popup first, then process in thread
        if self.popup and not self.listening_for_command:
            self.show_popup(f"👋 Hey {USER_NAME}!")
        
        # Process command in thread
        thread = threading.Thread(target=self._process_wake_command, daemon=True)
        thread.start()
    
    def _process_wake_command(self):
        """Process command after wake word (runs in thread)."""
        if self.listening_for_command:
            return
        
        self.listening_for_command = True
        
        try:
            time.sleep(0.3)
            
            # Update popup to listening
            if self.popup:
                self.popup.set_listening()
            
            # Greet
            greeting = random.choice(GREETINGS)
            speak(greeting)
            
            # Listen for command
            command = self.recognizer.listen()
            
            if command:
                print(f"\n👤 {USER_NAME}: {command}")
                
                # Update popup
                if self.popup:
                    self.popup.show_user_input(command)
                    time.sleep(0.3)
                    self.popup.set_thinking()
                
                # Get response
                response = route_command(command)
                
                # Update popup and speak
                if self.popup:
                    self.popup.show_response(response)
                    self.popup.set_speaking()
                
                if response:
                    speak(response)
                
                # Hide popup
                if self.popup:
                    self.hide_popup(3.0)
                
                # Check exit
                if any(word in command.lower() for word in ['bye', 'exit', 'quit', 'stop']):
                    self.stop()
            else:
                if self.popup:
                    self.popup.update_status("❌ Couldn't hear you")
                    self.hide_popup(2.0)
                speak("Sorry, main sun nahi paya.")
        
        finally:
            self.listening_for_command = False
    
    def start_interactive(self):
        """Start ZEO in interactive mode (keyboard trigger)."""
        self.running = True
        
        print("\n" + "=" * 50)
        print("🎤 ZEO Interactive Mode")
        print("=" * 50)
        print("Press ENTER to speak to ZEO")
        print("Type 'quit' to exit")
        print("=" * 50 + "\n")
        
        # Start reminder checker
        self.reminders.start_background_checker(speak)
        
        speak(f"Hello {USER_NAME}! Main ZEO hoon, aapka personal assistant. Kaise help kar sakta hoon?")
        
        while self.running:
            try:
                user_input = input("\n⏎ Press ENTER to speak (or type 'quit'): ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    speak(f"Goodbye {USER_NAME}! See you soon!")
                    self.running = False
                    break
                
                self.on_wake_word()
            
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user")
                speak(f"Bye {USER_NAME}!")
                self.running = False
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def start_wake_word(self):
        """Start ZEO with wake word detection and popup."""
        self.running = True
        
        print("\n" + "=" * 50)
        print("🎤 ZEO Wake Word Mode (with Popup)")
        print("=" * 50)
        print("Say 'Hey ZEO', 'Hello ZEO', or just 'ZEO' to activate!")
        print("A popup will appear when I hear you!")
        print("Press Ctrl+C to exit")
        print("=" * 50 + "\n")
        
        # Start reminder checker
        self.reminders.start_background_checker(speak)
        
        # Use simple wake word detector
        self.wake_detector = SimpleWakeWord()
        self.wake_detector.start(self.on_wake_word_with_popup)
        
        speak(f"Hello {USER_NAME}! Main ZEO ready hoon. Jab zaroorat ho, 'Hey ZEO' bolo!")
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n👋 Shutting down...")
            speak(f"Bye {USER_NAME}!")
        finally:
            self.stop()
    
    def start_text_mode(self):
        """Start ZEO in text-only mode (no voice)."""
        self.running = True
        
        print("\n" + "=" * 50)
        print("⌨️ ZEO Text Mode")
        print("=" * 50)
        print("Type your commands (type 'quit' to exit)")
        print("=" * 50 + "\n")
        
        print(f"🤖 ZEO: Hello {USER_NAME}! Type your commands below.\n")
        
        while self.running:
            try:
                command = input(f"👤 {USER_NAME}: ").strip()
                
                if not command:
                    continue
                
                if command.lower() in ['quit', 'exit', 'q', 'bye']:
                    print(f"🤖 ZEO: Goodbye {USER_NAME}! See you soon!")
                    self.running = False
                    break
                
                response = route_command(command)
                print(f"🤖 ZEO: {response}\n")
            
            except KeyboardInterrupt:
                print(f"\n\n🤖 ZEO: Bye {USER_NAME}!")
                self.running = False
                break
    
    def stop(self):
        """Stop ZEO."""
        self.running = False
        self.reminders.stop()
        if self.wake_detector:
            self.wake_detector.stop()
        if self.popup:
            self.popup.hide()
        print("🛑 ZEO stopped")


def main():
    """Main entry point."""
    # Check command line arguments
    use_gui = True
    mode = None
    
    for arg in sys.argv[1:]:
        arg_lower = arg.lower()
        if arg_lower in ['--wake', '-w', 'wake']:
            mode = 'wake'
        elif arg_lower in ['--text', '-t', 'text']:
            mode = 'text'
        elif arg_lower in ['--no-gui', '--nogui']:
            use_gui = False
        elif arg_lower in ['--help', '-h', 'help']:
            print("""
ZEO Voice Assistant - Usage:

  python main.py              Interactive mode (press ENTER to speak)
  python main.py --wake       Wake word mode with popup (say "Hey ZEO")
  python main.py --text       Text-only mode (no voice)
  python main.py --no-gui     Disable popup GUI
  python main.py --help       Show this help message

Get started:
  1. Install dependencies: pip install -r requirements.txt
  2. Set your Gemini API key in config.py
  3. Run: python main.py --wake
  
Say "Hey ZEO", "Hello ZEO", or just "ZEO" to activate!
            """)
            return
    
    zeo = ZEOAssistant(use_gui=use_gui)
    
    if mode == 'wake':
        zeo.start_wake_word()
    elif mode == 'text':
        zeo.start_text_mode()
    else:
        # Default: Interactive mode
        zeo.start_interactive()


if __name__ == "__main__":
    main()
