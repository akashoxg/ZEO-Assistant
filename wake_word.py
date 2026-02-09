"""
ZEO Voice Assistant - Wake Word Detection Module
==================================================
Continuously listens for "Hey ZEO" wake word.
Uses sounddevice for Python 3.14+ compatibility.
"""

import time
import threading
from typing import Callable, Optional

from config import WAKE_WORD, USER_NAME

# Check which audio backend is available
AUDIO_AVAILABLE = False
try:
    import sounddevice as sd
    import numpy as np
    AUDIO_AVAILABLE = True
except ImportError:
    print("⚠️ sounddevice not available for wake word detection")


class WakeWordDetector:
    """Detects wake word "Hey ZEO" to activate the assistant."""
    
    def __init__(self):
        """Initialize the wake word detector."""
        self.running = False
        self.callback: Optional[Callable] = None
        self.available = AUDIO_AVAILABLE
        
        if not AUDIO_AVAILABLE:
            print("❌ Wake word detection unavailable - install sounddevice")
    
    def start(self, callback: Callable):
        """
        Start listening for wake word.
        
        Args:
            callback: Function to call when wake word is detected
        """
        if not self.available:
            print("❌ Cannot start wake word detection - no audio backend")
            return None
        
        self.callback = callback
        self.running = True
        
        thread = threading.Thread(target=self._listen_loop, daemon=True)
        thread.start()
        
        print(f"👂 Listening for wake word: '{WAKE_WORD}'")
        return thread
    
    def _listen_loop(self):
        """Main listening loop using speech recognition."""
        from speech_recognition_module import SpeechRecognizer
        
        recognizer = SpeechRecognizer()
        # Extended wake word variations including "Hello ZEO", "Hey ZEO", and just "ZEO"
        wake_variations = [
            # Primary wake words
            "hey zeo", "hello zeo", "hi zeo", "zeo",
            # Common misrecognitions
            "he zeo", "a zeo", "haze io", "hey geo", 
            "haizio", "hey z o", "hey zero", "a geo", 
            "hey jio", "he geo", "hello geo", "hi geo",
            "jio", "geo", "zero", "halo zeo", "alo zeo"
        ]
        
        while self.running:
            try:
                # Listen for a short phrase
                text = recognizer.listen(timeout=3)
                
                if text:
                    text_lower = text.lower()
                    # Check for wake word variations
                    for wake in wake_variations:
                        if wake in text_lower:
                            print(f"🎯 Wake word detected: '{text}'")
                            if self.callback:
                                self.callback()
                            time.sleep(1)  # Cooldown
                            break
            
            except Exception as e:
                # Silently continue on errors
                time.sleep(0.5)
    
    def stop(self):
        """Stop listening for wake word."""
        self.running = False
        print("🛑 Wake word detection stopped")


class SimpleWakeWord:
    """
    Simple wake word detection using continuous listening.
    Fallback when advanced detection is not available.
    """
    
    def __init__(self):
        """Initialize simple wake word detector."""
        self.running = False
        self.callback: Optional[Callable] = None
        self.available = AUDIO_AVAILABLE
    
    def start(self, callback: Callable):
        """Start listening with speech recognition."""
        if not self.available:
            print("❌ Wake word detection unavailable")
            return None
        
        self.callback = callback
        self.running = True
        
        thread = threading.Thread(target=self._listen_loop, daemon=True)
        thread.start()
        
        print(f"👂 Listening for '{WAKE_WORD}' (continuous mode)")
        return thread
    
    def _listen_loop(self):
        """Continuous listening loop."""
        from speech_recognition_module import SpeechRecognizer
        
        recognizer = SpeechRecognizer()
        # Extended wake word variations including "Hello ZEO", "Hey ZEO", and just "ZEO"
        wake_variations = [
            # Primary wake words
            "hey zeo", "hello zeo", "hi zeo", "zeo",
            # Common misrecognitions
            "he zeo", "a zeo", "haze io", "hey geo", 
            "haizio", "hey z o", "hey zero", "a geo", 
            "hey jio", "he geo", "hello geo", "hi geo",
            "jio", "geo", "zero", "halo zeo", "alo zeo"
        ]
        
        while self.running:
            try:
                text = recognizer.listen(timeout=3)
                if text:
                    text_lower = text.lower()
                    for wake in wake_variations:
                        if wake in text_lower:
                            print(f"🎯 Wake word detected: '{text}'")
                            if self.callback:
                                self.callback()
                            time.sleep(1)
                            break
            except:
                time.sleep(0.5)
    
    def stop(self):
        """Stop listening."""
        self.running = False


def get_wake_word_detector():
    """Get appropriate wake word detector."""
    if AUDIO_AVAILABLE:
        return WakeWordDetector()
    else:
        return SimpleWakeWord()


if __name__ == "__main__":
    # Test wake word detection
    print("\n🎤 Testing Wake Word Detection...")
    print("-" * 40)
    print(f"Say '{WAKE_WORD}' to test detection")
    print("Press Ctrl+C to stop\n")
    
    def on_wake():
        print(f"✅ WAKE WORD DETECTED! ZEO is listening for {USER_NAME}...")
    
    detector = get_wake_word_detector()
    if detector.available:
        detector.start(on_wake)
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            detector.stop()
            print("\n👋 Test ended")
    else:
        print("❌ Wake word detection not available")
