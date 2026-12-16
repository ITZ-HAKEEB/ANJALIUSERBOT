import logging

from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import CHAT_COOLDOWN
from core.identity import addressed_to_bot
from core.rate_limit import allowed

log = logging.getLogger("roshni.chat")


def register_chat(app):

    async def on_message(client, message):
        try:
            if not message.from_user:
                return

            if message.from_user.is_bot:
                return

            if not message.text:
                return

            if message.chat.type not in ("group", "supergroup"):
                return

            log.info(
                "Group message received | Chat: %s | User: %s | Text: %s",
                message.chat.id,
                message.from_user.id,
                message.text[:100]
            )

            if not await app.db.is_enabled(message.chat.id):
                log.info("AI disabled in chat %s", message.chat.id)
                return

            alias = await app.db.get_alias()

            me = await client.get_me()

            replied = bool(
                message.reply_to_message
                and message.reply_to_message.from_user
                and message.reply_to_message.from_user.id == me.id
            )

            called = addressed_to_bot(
                message.text,
                me,
                alias
            )

            if not (replied or called):
                return

            if not allowed(
                (message.chat.id, message.from_user.id),
                CHAT_COOLDOWN
            ):
                log.info("Cooldown active for user %s", message.from_user.id)
                return

            name = message.from_user.first_name or "Friend"

            history = await app.db.get_history(
                message.chat.id,
                message.from_user.id
            )

            log.info("Sending message to Gemini AI")

            answer = await app.ai.reply(
                name,
                message.text,
                history
            )

            if not answer:
                answer = "I could not generate a response. Please try again."

            await app.db.add_message(
                message.chat.id,
                message.from_user.id,
                "user",
                message.text
            )

            await app.db.add_message(
                message.chat.id,
                message.from_user.id,
                "assistant",
                answer
            )

            await message.reply_text(
                answer,
                reply_to_message_id=message.id
            )

            log.info("AI response sent successfully")

        except Exception:
            log.exception("Chat handler failed")

            try:
                await message.reply_text(
                    "Sorry, something went wrong. Please try again later."
                )
            except Exception:
                log.exception("Failed to send error message")

    app.add_handler(
        MessageHandler(
            on_message,
            filters.text
            & filters.group
            & ~filters.regex(r"^/")
        )
    )

    log.info("ROSHNI chat handler registered")
