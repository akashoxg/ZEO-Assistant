"""
ZEO Startup Prompt
==================
Asks the user if they want to run ZEO on Windows startup.
"""

import sys
import os
import subprocess
import tkinter as tk
from tkinter import messagebox
from config import ASSISTANT_NAME

def ask_to_start():
    """Show a popup asking to start ZEO."""
    root = tk.Tk()
    root.withdraw()  # Hide main window
    
    # Make sure it's on top
    root.attributes('-topmost', True)
    
    # Ask user
    response = messagebox.askyesno(
        f"Start {ASSISTANT_NAME}?", 
        f"Do you want to activate {ASSISTANT_NAME} Voice Assistant now?",
        icon='question'
    )
    
    root.destroy()
    return response

def main():
    """Main entry point."""
    if ask_to_start():
        # User said YES - start ZEO in wake word mode
        
        # Path to main.py
        current_dir = os.path.dirname(os.path.abspath(__file__))
        main_script = os.path.join(current_dir, "main.py")
        
        # Use pythonw if available to hide console
        python_exe = sys.executable
        if "python.exe" in python_exe:
            pythonw = python_exe.replace("python.exe", "pythonw.exe")
            if os.path.exists(pythonw):
                python_exe = pythonw
        
        # Launch ZEO
        subprocess.Popen([python_exe, main_script, "--wake"], cwd=current_dir)

if __name__ == "__main__":
    main()
