import asyncio
import logging

from google import genai

from config import GEMINI_API_KEY, GEMINI_MODEL


async def main():
    if not GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY is missing.")
        return

    if not GEMINI_MODEL:
        print("ERROR: GEMINI_MODEL is missing.")
        return

    print("API KEY: Configured")
    print(f"MODEL: {GEMINI_MODEL}")
    print("Testing Gemini connection...")

    client = genai.Client(api_key=GEMINI_API_KEY)

    try:
        response = await client.aio.models.generate_content(
            model=GEMINI_MODEL,
            contents="Reply with exactly: ROSHNI AI WORKING"
        )

        print("SUCCESS!")
        print("Gemini response:", response.text)

    except Exception as error:
        logging.exception("Gemini API test failed")
        print("FAILED:", type(error).__name__, str(error))

    finally:
        await client.aio.aclose()


if __name__ == "__main__":
    asyncio.run(main())
