"""
ZEO Voice Assistant - AI Brain Module
=======================================
Processes user queries using Google Gemini AI.
"""

from config import GEMINI_API_KEY, SYSTEM_PROMPT, USER_NAME, ASSISTANT_NAME

# Try to import the new google.genai package first
try:
    from google import genai
    from google.genai import types
    USE_NEW_API = True
except ImportError:
    try:
        import google.generativeai as genai_old
        USE_NEW_API = False
    except ImportError:
        USE_NEW_API = None


class AIBrain:
    """AI conversation engine using Google Gemini."""
    
    def __init__(self):
        """Initialize the AI brain with Gemini."""
        self.api_key = GEMINI_API_KEY
        self.client = None
        self.chat = None
        self.conversation_history = []
        
        self._initialize()
    
    def _initialize(self):
        """Initialize the Gemini model."""
        if self.api_key == "YOUR_API_KEY_HERE":
            print("⚠️  Warning: Gemini API key not set!")
            print("   Get your FREE key from: https://aistudio.google.com/app/apikey")
            print("   Then set it in config.py or as environment variable GEMINI_API_KEY")
            return
        
        if USE_NEW_API is None:
            print("❌ No Gemini library found. Install with: pip install google-genai")
            return
        
        try:
            if USE_NEW_API:
                # Use new google.genai package
                self.client = genai.Client(api_key=self.api_key)
                print(f"✅ {ASSISTANT_NAME} AI Brain initialized (new API)!")
            else:
                # Fallback to old package
                genai_old.configure(api_key=self.api_key)
                self.client = genai_old.GenerativeModel(
                    model_name='gemini-pro',
                    generation_config={
                        'temperature': 0.7,
                        'top_p': 0.9,
                        'max_output_tokens': 256,
                    }
                )
                self.chat = self.client.start_chat(history=[])
                self.chat.send_message(SYSTEM_PROMPT)
                print(f"✅ {ASSISTANT_NAME} AI Brain initialized (legacy API)!")
        
        except Exception as e:
            print(f"❌ Failed to initialize Gemini: {e}")
            self.client = None
    
    def think(self, user_input: str) -> str:
        """
        Process user input and generate a response.
        
        Args:
            user_input: The user's spoken text
        
        Returns:
            AI-generated response string
        """
        if not self.client:
            return self._fallback_response(user_input)
        
        try:
            # Build the prompt with context
            enhanced_input = f"{SYSTEM_PROMPT}\n\n{USER_NAME} says: {user_input}"
            
            if USE_NEW_API:
                # New API - use generate_content
                response = self.client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=enhanced_input,
                    config=types.GenerateContentConfig(
                        temperature=0.7,
                        max_output_tokens=256,
                    )
                )
                answer = response.text.strip()
            else:
                # Legacy API - use chat
                response = self.chat.send_message(enhanced_input)
                answer = response.text.strip()
            
            # Store in history
            self.conversation_history.append({
                "user": user_input,
                "assistant": answer
            })
            
            return answer
        
        except Exception as e:
            print(f"❌ AI Error: {e}")
            return self._fallback_response(user_input)
    
    def _fallback_response(self, user_input: str) -> str:
        """Provide fallback responses when AI is unavailable."""
        user_lower = user_input.lower()
        
        # Basic pattern matching fallbacks
        if any(word in user_lower for word in ['hello', 'hi', 'hey', 'haan', 'halo']):
            return f"Hello {USER_NAME}! Main ZEO hoon. API key setup karo for full features!"
        
        elif any(word in user_lower for word in ['time', 'samay', 'baje']):
            from datetime import datetime
            now = datetime.now()
            return f"Abhi {now.strftime('%I:%M %p')} baj rahe hain."
        
        elif any(word in user_lower for word in ['date', 'tarikh', 'din']):
            from datetime import datetime
            now = datetime.now()
            return f"Aaj {now.strftime('%d %B %Y, %A')} hai."
        
        elif any(word in user_lower for word in ['thank', 'shukriya', 'dhanyawad']):
            return f"Arey {USER_NAME}, koi baat nahi! Hamesha ready hoon help ke liye."
        
        elif any(word in user_lower for word in ['bye', 'goodbye', 'alvida']):
            return f"Goodbye {USER_NAME}! Jab zaroorat ho, bas 'Hey ZEO' bolo!"
        
        else:
            return f"Sorry {USER_NAME}, abhi meri AI capabilities limited hain. Please Gemini API key setup karo config.py mein!"
    
    def reset_conversation(self):
        """Reset the conversation history."""
        self.conversation_history = []
        if self.client and not USE_NEW_API:
            self.chat = self.client.start_chat(history=[])
            self.chat.send_message(SYSTEM_PROMPT)
        print("🔄 Conversation reset!")
    
    def get_history(self) -> list:
        """Get conversation history."""
        return self.conversation_history


# Singleton instance
_brain_instance = None

def get_brain() -> AIBrain:
    """Get the singleton AI brain instance."""
    global _brain_instance
    if _brain_instance is None:
        _brain_instance = AIBrain()
    return _brain_instance


def think(user_input: str) -> str:
    """Convenience function to get AI response."""
    return get_brain().think(user_input)


if __name__ == "__main__":
    # Test the AI brain
    brain = AIBrain()
    
    print("\n🧠 Testing AI Brain...")
    print("-" * 40)
    
    test_inputs = [
        "Hello ZEO!",
        "Aaj mausam kaisa hai?",
        "Tell me a joke in Hinglish"
    ]
    
    for input_text in test_inputs:
        print(f"\n👤 User: {input_text}")
        response = brain.think(input_text)
        print(f"🤖 ZEO: {response}")
