"""
ZEO Voice Assistant - GUI Popup Module
========================================
Siri-like on-screen popup that appears when wake word is detected.
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
from config import ASSISTANT_NAME, USER_NAME


class ZEOPopup:
    """Modern Siri-like popup for ZEO assistant."""
    
    def __init__(self):
        """Initialize the popup window."""
        self.root = None
        self.is_visible = False
        self.animation_running = False
        self.pulse_colors = ["#667eea", "#764ba2", "#f093fb", "#764ba2"]
        self.current_color_index = 0
        
    def _create_window(self):
        """Create the popup window."""
        self.root = tk.Tk()
        self.root.title("ZEO")
        
        # Remove window decorations (frameless)
        self.root.overrideredirect(True)
        
        # Set window size and position (bottom center of screen)
        window_width = 400
        window_height = 200
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        x = (screen_width - window_width) // 2
        y = screen_height - window_height - 100  # 100px from bottom
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Make window stay on top
        self.root.attributes('-topmost', True)
        
        # Transparent background effect (Windows)
        self.root.attributes('-alpha', 0.95)
        
        # Dark theme background
        self.root.configure(bg='#1a1a2e')
        
        # Create main frame with rounded corners effect
        self.main_frame = tk.Frame(self.root, bg='#1a1a2e', padx=20, pady=15)
        self.main_frame.pack(fill='both', expand=True)
        
        # ZEO Logo/Icon area (pulsing circle)
        self.canvas = tk.Canvas(
            self.main_frame, 
            width=80, 
            height=80, 
            bg='#1a1a2e', 
            highlightthickness=0
        )
        self.canvas.pack(pady=(10, 5))
        
        # Create pulsing circle
        self.circle = self.canvas.create_oval(
            10, 10, 70, 70,
            fill='#667eea',
            outline='#764ba2',
            width=3
        )
        
        # ZEO text inside circle
        self.canvas.create_text(
            40, 40,
            text="Z",
            font=('Segoe UI', 24, 'bold'),
            fill='white'
        )
        
        # Status label (shows what ZEO is doing)
        self.status_label = tk.Label(
            self.main_frame,
            text="👋 Hey! How can I help?",
            font=('Segoe UI', 14),
            fg='white',
            bg='#1a1a2e'
        )
        self.status_label.pack(pady=(5, 5))
        
        # Transcript label (shows what user said / ZEO's response)
        self.transcript_label = tk.Label(
            self.main_frame,
            text="",
            font=('Segoe UI', 11),
            fg='#b8b8b8',
            bg='#1a1a2e',
            wraplength=360
        )
        self.transcript_label.pack(pady=(0, 10))
        
        # Close button (X in corner)
        self.close_btn = tk.Label(
            self.root,
            text="✕",
            font=('Segoe UI', 12),
            fg='#666',
            bg='#1a1a2e',
            cursor='hand2'
        )
        self.close_btn.place(x=window_width-30, y=5)
        self.close_btn.bind('<Button-1>', lambda e: self.hide())
        self.close_btn.bind('<Enter>', lambda e: self.close_btn.config(fg='white'))
        self.close_btn.bind('<Leave>', lambda e: self.close_btn.config(fg='#666'))
        
        # Bind click anywhere to close
        self.root.bind('<Escape>', lambda e: self.hide())
        
    def _pulse_animation(self):
        """Animate the pulsing circle."""
        if not self.animation_running or not self.root:
            return
            
        # Cycle through colors
        self.current_color_index = (self.current_color_index + 1) % len(self.pulse_colors)
        color = self.pulse_colors[self.current_color_index]
        
        try:
            self.canvas.itemconfig(self.circle, fill=color)
            self.root.after(500, self._pulse_animation)
        except:
            pass
    
    def show(self, status="👋 Hey! How can I help?"):
        """Show the popup with animation."""
        def _show():
            if self.root is None:
                self._create_window()
            
            self.status_label.config(text=status)
            self.transcript_label.config(text="")
            self.is_visible = True
            self.animation_running = True
            self._pulse_animation()
            
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
            self.root.mainloop()
        
        if not self.is_visible:
            thread = threading.Thread(target=_show, daemon=True)
            thread.start()
    
    def update_status(self, status: str):
        """Update the status text."""
        if self.root and self.is_visible:
            try:
                self.root.after(0, lambda: self.status_label.config(text=status))
            except:
                pass
    
    def update_transcript(self, text: str):
        """Update the transcript text."""
        if self.root and self.is_visible:
            try:
                self.root.after(0, lambda: self.transcript_label.config(text=text))
            except:
                pass
    
    def set_listening(self):
        """Set status to listening mode."""
        self.update_status("🎤 Listening...")
        
    def set_thinking(self):
        """Set status to thinking mode."""
        self.update_status("🤔 Thinking...")
        
    def set_speaking(self, response: str = ""):
        """Set status to speaking mode."""
        self.update_status("🔊 Speaking...")
        if response:
            # Truncate long responses
            display_text = response[:100] + "..." if len(response) > 100 else response
            self.update_transcript(display_text)
    
    def show_user_input(self, text: str):
        """Show what the user said."""
        self.update_transcript(f'🗣️ "{text}"')
    
    def show_response(self, text: str):
        """Show ZEO's response."""
        display_text = text[:150] + "..." if len(text) > 150 else text
        self.update_transcript(f'💬 {display_text}')
    
    def hide(self):
        """Hide the popup."""
        self.animation_running = False
        self.is_visible = False
        
        if self.root:
            try:
                self.root.quit()
                self.root.destroy()
            except:
                pass
            self.root = None
    
    def hide_after(self, seconds: float = 3.0):
        """Hide the popup after a delay."""
        def _delayed_hide():
            time.sleep(seconds)
            self.hide()
        
        thread = threading.Thread(target=_delayed_hide, daemon=True)
        thread.start()


# Singleton instance
_popup_instance = None

def get_popup() -> ZEOPopup:
    """Get the singleton popup instance."""
    global _popup_instance
    if _popup_instance is None:
        _popup_instance = ZEOPopup()
    return _popup_instance


def show_popup(status: str = "👋 Hey! How can I help?"):
    """Show the ZEO popup."""
    get_popup().show(status)


def hide_popup():
    """Hide the ZEO popup."""
    get_popup().hide()


def update_popup_status(status: str):
    """Update popup status."""
    get_popup().update_status(status)


if __name__ == "__main__":
    # Test the popup
    print("Testing ZEO Popup...")
    popup = ZEOPopup()
    
    def test_sequence():
        time.sleep(1)
        popup.set_listening()
        time.sleep(2)
        popup.show_user_input("What time is it?")
        time.sleep(1)
        popup.set_thinking()
        time.sleep(1)
        popup.show_response("Akash, abhi 3:10 PM baj rahe hain.")
        popup.set_speaking()
        time.sleep(3)
        popup.hide()
    
    threading.Thread(target=test_sequence, daemon=True).start()
    popup.show("👋 Hey Akash! How can I help?")
