"""
ZEO Voice Assistant - Speech Recognition Module
=================================================
Converts speech to text with Hindi/Hinglish/English support.
Uses sounddevice for Python 3.14+ compatibility.
Includes noise cancellation for clearer voice recognition.
"""

import io
import wave
import tempfile
import os
import speech_recognition as sr
from config import LANGUAGES, DEFAULT_LANGUAGE, LISTEN_TIMEOUT, PHRASE_TIMEOUT, SAMPLE_RATE

# Check which audio backend is available
AUDIO_BACKEND = None
NOISE_REDUCTION_AVAILABLE = False

try:
    import sounddevice as sd
    import numpy as np
    AUDIO_BACKEND = "sounddevice"
    print("✅ Audio backend: sounddevice")
except ImportError:
    try:
        import pyaudio
        AUDIO_BACKEND = "pyaudio"
        print("✅ Audio backend: pyaudio")
    except ImportError:
        print("⚠️ No audio backend available. Voice input disabled.")
        print("   Install with: pip install sounddevice")

# Try to import noise reduction
try:
    import noisereduce as nr
    NOISE_REDUCTION_AVAILABLE = True
    print("✅ Noise cancellation: enabled")
except ImportError:
    print("ℹ️ Noise reduction not available. Install with: pip install noisereduce")


class SpeechRecognizer:
    """Handles speech-to-text conversion for ZEO with noise cancellation."""
    
    def __init__(self):
        """Initialize the speech recognizer."""
        self.recognizer = sr.Recognizer()
        self.available = AUDIO_BACKEND is not None
        self.microphone = None
        self.noise_profile = None  # Stores ambient noise profile
        
        # Configure recognizer settings for better accuracy
        self.recognizer.energy_threshold = 300  # Lower = more sensitive
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8  # Seconds of silence to consider end of phrase
        
        if AUDIO_BACKEND == "pyaudio":
            try:
                self.microphone = sr.Microphone()
                self._calibrate_pyaudio()
            except Exception as e:
                print(f"⚠️ Microphone error: {e}")
                self.available = False
        elif AUDIO_BACKEND == "sounddevice":
            try:
                # Test sounddevice access
                devices = sd.query_devices()
                input_device = sd.default.device[0]
                if input_device is not None:
                    print(f"🎤 Using microphone: {sd.query_devices(input_device)['name']}")
                else:
                    print("🎤 Using default microphone")
                
                # Capture ambient noise profile for noise reduction
                self._calibrate_noise_profile()
            except Exception as e:
                print(f"⚠️ Sounddevice error: {e}")
                self.available = False
        else:
            print("ℹ️ Speech recognition disabled - no audio backend")
    
    def _calibrate_pyaudio(self):
        """Calibrate using PyAudio microphone."""
        if self.microphone:
            print("🎤 Calibrating microphone...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("✅ Microphone calibrated!")
    
    def _calibrate_noise_profile(self):
        """Capture ambient noise for noise reduction."""
        if not NOISE_REDUCTION_AVAILABLE or AUDIO_BACKEND != "sounddevice":
            return
        
        print("🔇 Capturing ambient noise profile...")
        try:
            # Record 1 second of ambient noise
            noise_sample = sd.rec(
                int(1 * SAMPLE_RATE),
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype=np.float32
            )
            sd.wait()
            self.noise_profile = noise_sample.flatten()
            print("✅ Noise profile captured!")
        except Exception as e:
            print(f"⚠️ Could not capture noise profile: {e}")
            self.noise_profile = None
    
    def _apply_noise_reduction(self, audio_data: np.ndarray) -> np.ndarray:
        """Apply noise reduction to audio data."""
        if not NOISE_REDUCTION_AVAILABLE:
            return audio_data
        
        try:
            # Convert to float for processing
            if audio_data.dtype == np.int16:
                audio_float = audio_data.astype(np.float32) / 32768.0
            else:
                audio_float = audio_data.astype(np.float32)
            
            # Apply noise reduction
            if self.noise_profile is not None:
                # Use captured noise profile (better quality)
                reduced = nr.reduce_noise(
                    y=audio_float.flatten(),
                    sr=SAMPLE_RATE,
                    y_noise=self.noise_profile,
                    prop_decrease=0.8,  # How much to reduce noise (0-1)
                    stationary=True
                )
            else:
                # Use automatic noise detection
                reduced = nr.reduce_noise(
                    y=audio_float.flatten(),
                    sr=SAMPLE_RATE,
                    prop_decrease=0.7,
                    stationary=True
                )
            
            # Convert back to int16
            reduced_int16 = (reduced * 32768.0).astype(np.int16)
            return reduced_int16
        
        except Exception as e:
            print(f"⚠️ Noise reduction error: {e}")
            return audio_data
    
    def _record_with_sounddevice(self, duration: int = 5) -> bytes:
        """Record audio using sounddevice with noise cancellation."""
        print("👂 Listening...")
        
        # Record audio
        recording = sd.rec(
            int(duration * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype=np.int16
        )
        sd.wait()  # Wait until recording is finished
        
        # Apply noise reduction
        if NOISE_REDUCTION_AVAILABLE:
            print("🔇 Applying noise cancellation...")
            recording = self._apply_noise_reduction(recording)
        
        # Convert to WAV format in memory
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # 16-bit audio
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(recording.tobytes())
        
        buffer.seek(0)
        return buffer.read()
    
    def recalibrate_noise(self):
        """Recalibrate the noise profile (call in noisy environment)."""
        print("🔇 Recalibrating noise profile...")
        self._calibrate_noise_profile()
    
    def listen(self, language: str = None, timeout: int = None) -> str:
        """
        Listen for speech and convert to text with noise cancellation.
        
        Args:
            language: Language code (hi-IN, en-IN) or name (hindi, english)
            timeout: Maximum seconds to listen
        
        Returns:
            Recognized text or empty string if failed
        """
        if not self.available:
            print("❌ Voice input not available")
            return ""
        
        # Resolve language code
        lang_code = LANGUAGES.get(language, language) if language else DEFAULT_LANGUAGE
        timeout = timeout or LISTEN_TIMEOUT
        
        try:
            if AUDIO_BACKEND == "sounddevice":
                # Record with sounddevice + noise cancellation
                wav_data = self._record_with_sounddevice(timeout)
                
                # Create AudioData from WAV
                audio = sr.AudioData(wav_data, SAMPLE_RATE, 2)
            else:
                # Use PyAudio microphone
                with self.microphone as source:
                    print("👂 Listening...")
                    audio = self.recognizer.listen(
                        source,
                        timeout=timeout,
                        phrase_time_limit=PHRASE_TIMEOUT
                    )
            
            print("🔄 Processing speech...")
            
            # Try primary language first
            try:
                text = self.recognizer.recognize_google(audio, language=lang_code)
                print(f"📝 Recognized ({lang_code}): {text}")
                return text
            except sr.UnknownValueError:
                pass
            
            # Try alternate language if primary fails (for Hinglish)
            alternate = "hi-IN" if lang_code == "en-IN" else "en-IN"
            try:
                text = self.recognizer.recognize_google(audio, language=alternate)
                print(f"📝 Recognized ({alternate}): {text}")
                return text
            except sr.UnknownValueError:
                print("❌ Could not understand audio")
                return ""
        
        except sr.WaitTimeoutError:
            print("⏰ Listening timed out")
            return ""
        except sr.RequestError as e:
            print(f"❌ Speech recognition error: {e}")
            return ""
        except Exception as e:
            print(f"❌ Error: {e}")
            return ""
    
    def listen_for_wake_word(self, wake_words: list, callback, duration: float = 3.0):
        """
        Listen for wake words using continuous recognition.
        
        Args:
            wake_words: List of wake word phrases to detect
            callback: Function to call when wake word detected
            duration: Duration of each listening chunk
        """
        if not self.available:
            print("❌ Voice detection not available")
            return None
        
        print(f"👂 Listening for wake words: {wake_words}")
        
        while True:
            try:
                text = self.listen(timeout=int(duration))
                if text:
                    text_lower = text.lower()
                    for wake_word in wake_words:
                        if wake_word.lower() in text_lower:
                            print(f"🎯 Wake word detected: '{text}'")
                            callback()
                            break
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Wake word error: {e}")
                continue


# Singleton instance
_recognizer_instance = None

def get_recognizer() -> SpeechRecognizer:
    """Get the singleton recognizer instance."""
    global _recognizer_instance
    if _recognizer_instance is None:
        _recognizer_instance = SpeechRecognizer()
    return _recognizer_instance


def listen(language: str = None) -> str:
    """Convenience function to listen for speech."""
    return get_recognizer().listen(language)


def recalibrate_noise():
    """Recalibrate noise profile for current environment."""
    get_recognizer().recalibrate_noise()


if __name__ == "__main__":
    # Test the speech recognition with noise cancellation
    print("\n🎤 Testing Speech Recognition with Noise Cancellation...")
    print("-" * 50)
    
    recognizer = SpeechRecognizer()
    
    if recognizer.available:
        print("\nSay something (you have 5 seconds)...")
        text = recognizer.listen(timeout=5)
        if text:
            print(f"\n✅ You said: {text}")
        else:
            print("\n❌ No speech detected")
    else:
        print("❌ Speech recognition not available")
