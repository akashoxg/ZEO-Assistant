"""
ZEO Voice Assistant - Text to Speech Module
=============================================
Converts text responses to natural speech.
"""

import pyttsx3
import threading
from config import TTS_RATE, TTS_VOLUME, ASSISTANT_NAME


class TextToSpeech:
    """Handles text-to-speech conversion for ZEO."""
    
    def __init__(self):
        """Initialize the TTS engine."""
        self.engine = pyttsx3.init()
        self._configure_engine()
        self._lock = threading.Lock()
    
    def _configure_engine(self):
        """Configure TTS engine settings."""
        self.engine.setProperty('rate', TTS_RATE)
        self.engine.setProperty('volume', TTS_VOLUME)
        
        # Try to set a good voice
        voices = self.engine.getProperty('voices')
        
        # Prefer female voice if available (sounds more natural for assistant)
        for voice in voices:
            if 'zira' in voice.name.lower() or 'female' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
        else:
            # Use first available voice
            if voices:
                self.engine.setProperty('voice', voices[0].id)
    
    def speak(self, text: str, block: bool = True):
        """
        Speak the given text.
        
        Args:
            text: The text to speak
            block: If True, wait for speech to complete
        """
        with self._lock:
            print(f"🔊 {ASSISTANT_NAME}: {text}")
            self.engine.say(text)
            if block:
                self.engine.runAndWait()
    
    def speak_async(self, text: str):
        """Speak text in a separate thread (non-blocking)."""
        thread = threading.Thread(target=self.speak, args=(text, True))
        thread.daemon = True
        thread.start()
        return thread
    
    def stop(self):
        """Stop any ongoing speech."""
        self.engine.stop()
    
    def set_rate(self, rate: int):
        """Set speech rate (words per minute)."""
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)."""
        self.engine.setProperty('volume', max(0.0, min(1.0, volume)))
    
    def get_available_voices(self):
        """Get list of available voices."""
        return self.engine.getProperty('voices')


# Singleton instance
_tts_instance = None

def get_tts() -> TextToSpeech:
    """Get the singleton TTS instance."""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TextToSpeech()
    return _tts_instance


def speak(text: str, block: bool = True):
    """Convenience function to speak text."""
    get_tts().speak(text, block=block)


if __name__ == "__main__":
    # Test the TTS
    tts = TextToSpeech()
    print("Testing Text-to-Speech...")
    tts.speak("Hello Akash! Main ZEO hoon, aapka personal assistant. Kya help chahiye?")
    print("TTS test complete!")
