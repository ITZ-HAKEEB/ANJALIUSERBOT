import logging

from google import genai
from google.genai import types

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    MAX_MEMORY_MESSAGES,
)


log = logging.getLogger("roshni.ai")


SYSTEM_INSTRUCTION = (
    "You are Roshni, a friendly and respectful AI assistant in a Telegram group. "
    "Be natural, helpful, concise, and conversational. "
    "Reply in the same language as the user, including Hindi, Hinglish, or English. "
    "Do not claim to be human. "
    "Do not repeatedly ask personal questions. "
    "Respect boundaries and avoid spam. "
    "Keep replies suitable for a general audience."
)


class AIEngine:
    def __init__(self):
        self.client = None

        if GEMINI_API_KEY:
            self.client = genai.Client(
                api_key=GEMINI_API_KEY
            )

        self.model = GEMINI_MODEL
        self.memory_limit = max(1, int(MAX_MEMORY_MESSAGES))

    async def reply(self, display_name, user_text, history):
        if not self.client:
            return (
                "My AI is not configured yet. "
                "Please ask the bot owner to set GEMINI_API_KEY."
            )

        try:
            contents = []

            for item in (history or [])[-self.memory_limit:]:
                role = item.get("role")
                content = item.get("content")

                if role not in ("user", "assistant") or not content:
                    continue

                contents.append(
                    types.Content(
                        role="model" if role == "assistant" else "user",
                        parts=[
                            types.Part(text=str(content))
                        ],
                    )
                )

            prompt = (
                f"The Telegram user's display name is {display_name}.\n"
                "Respond naturally to the following message.\n\n"
                f"Message: {user_text}"
            )

            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=prompt)],
                )
            )

            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.8,
                    max_output_tokens=700,
                ),
            )

            answer = (response.text or "").strip()

            if not answer:
                return "I could not generate a reply. Please try again."

            return answer[:3500]

        except Exception:
            log.exception("Gemini response generation failed")

            return (
                "Sorry, I am having trouble generating a response right now. "
                "Please try again in a moment."
            )
