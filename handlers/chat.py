from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import CHAT_COOLDOWN, OWNER_ID
from core.identity import addressed_to_bot
from core.rate_limit import allowed


def register_chat(app):

    async def on_message(client, message):
        if not message.from_user or message.from_user.is_bot:
            return

        if message.from_user.id == OWNER_ID or not message.text:
            return

        if message.chat.type not in ("group", "supergroup"):
            return

        if not await app.db.is_enabled(message.chat.id):
            return

        alias = await app.db.get_alias()

        me = client.me

        mentioned = bool(
            message.mentioned and me.id == message.from_user.id
        )

        replied = bool(
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == me.id
        )

        called = addressed_to_bot(message.text, me, alias)

        if not (mentioned or replied or called):
            return

        if not allowed(
            (message.chat.id, message.from_user.id),
            CHAT_COOLDOWN
        ):
            return

        name = message.from_user.first_name or "दोस्त"

        history = await app.db.get_history(
            message.chat.id,
            message.from_user.id
        )

        answer = await app.ai.reply(
            name,
            message.text,
            history
        )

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
