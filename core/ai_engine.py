from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL, MAX_MEMORY_MESSAGES

class AIEngine:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

    async def reply(self, display_name, user_text, history):
        if not self.client:
            return "अभी मेरा AI Brain configure नहीं हुआ है। Owner से GEMINI_API_KEY सेट करने को कहो।"
        transcript = []
        for item in history[-MAX_MEMORY_MESSAGES:]:
            role = "model" if item["role"] == "assistant" else "user"
            transcript.append({"role": role, "parts": [{"text": item["content"]}]})
        prompt = (
            "You are Roshni, a friendly and respectful AI assistant in a Telegram group. "
            "Be natural, concise, warm, and conversational. Reply in the language used by "
            "the person (Hindi/Hinglish/English). Do not claim to be human. Do not repeatedly "
            "ask personal questions. Respect boundaries and do not spam. "
            f"The Telegram user's display name is {display_name}. "
            f"Respond to this message: {user_text}"
        )
        response = await self.client.aio.models.generate_content(
            model=GEMINI_MODEL,
            contents=transcript + [{"role": "user", "parts": [{"text": prompt}]}],
        )
        return (response.text or "").strip()[:3500] or "अरे, एक बार फिर बोलो 😊"
