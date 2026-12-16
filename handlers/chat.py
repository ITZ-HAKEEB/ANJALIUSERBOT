from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import CHAT_COOLDOWN, OWNER_ID
from core.identity import addressed_to_bot
from core.rate_limit import allowed


try:
    OWNER_ID = int(OWNER_ID)
except (TypeError, ValueError):
    OWNER_ID = 0


def register_chat(app):

    async def on_message(client, message):
        if not message.from_user:
            return

        if message.from_user.is_bot:
            return

        if message.from_user.id == OWNER_ID:
            return

        if not message.text:
            return

        if message.chat.type not in ("group", "supergroup"):
            return

        # Check whether AI is enabled in this group.
        if not await app.db.is_enabled(message.chat.id):
            return

        alias = await app.db.get_alias()

        me = app.me or await client.get_me()

        # Correctly detect a direct mention of this bot.
        mentioned_user = message.mentioned
        mentioned = bool(
            mentioned_user and mentioned_user.id == me.id
        )

        # Detect replies to this bot.
        replied = bool(
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == me.id
        )

        # Detect messages using the configured bot name.
        called = addressed_to_bot(
            message.text,
            me,
            alias
        )

        if not (mentioned or replied or called):
            return

        # Apply per-user cooldown.
        if not allowed(
            (message.chat.id, message.from_user.id),
            CHAT_COOLDOWN
        ):
            return

        name = message.from_user.first_name or "Friend"

        history = await app.db.get_history(
            message.chat.id,
            message.from_user.id
        )

        answer = await app.ai.reply(
            name,
            message.text,
            history
        )

        if not answer:
            answer = "Sorry, I could not generate a response. Please try again."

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

    app.add_handler(
        MessageHandler(
            on_message,
            filters.text
            & filters.group
            & ~filters.regex(r"^/")
        )
    )
