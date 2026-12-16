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
            # Ignore messages without a valid sender.
            if not message.from_user:
                return

            # Ignore messages sent by bots.
            if message.from_user.is_bot:
                return

            # Ignore messages sent by ROSHNI itself.
            me = getattr(app, "me", None)

            if me is None:
                me = await client.get_me()
                app.me = me

            if message.from_user.id == me.id:
                return

            if not message.text:
                return

            if message.chat.type not in ("group", "supergroup"):
                return

            log.info(
                "Group message received: chat=%s user=%s",
                message.chat.id,
                message.from_user.id,
            )

            # Check whether AI is enabled in this group.
            if not await app.db.is_enabled(message.chat.id):
                log.info(
                    "AI is disabled in chat %s",
                    message.chat.id,
                )
                return

            # Load the custom bot alias.
            alias = await app.db.get_alias()

            # Detect replies to ROSHNI.
            replied = bool(
                message.reply_to_message
                and message.reply_to_message.from_user
                and message.reply_to_message.from_user.id == me.id
            )

            # Detect messages containing the bot's name or alias.
            called = addressed_to_bot(
                message.text,
                me,
                alias,
            )

            # Only answer when directly addressed.
            if not (replied or called):
                log.debug(
                    "Message was not addressed to ROSHNI: %s",
                    message.text[:100],
                )
                return

            # Apply per-user cooldown.
            if not allowed(
                (message.chat.id, message.from_user.id),
                CHAT_COOLDOWN,
            ):
                log.info(
                    "Chat cooldown active for user %s",
                    message.from_user.id,
                )
                return

            display_name = (
                message.from_user.first_name or "Friend"
            )

            # Load conversation history.
            history = await app.db.get_history(
                message.chat.id,
                message.from_user.id,
            )

            # Generate AI response.
            answer = await app.ai.reply(
                display_name,
                message.text,
                history,
            )

            if not answer:
                answer = "Sorry, I could not generate a response. Please try again."

            # Send the response.
            await message.reply_text(
                answer,
                reply_to_message_id=message.id,
            )

            # Save conversation after successfully sending the reply.
            await app.db.add_message(
                message.chat.id,
                message.from_user.id,
                "user",
                message.text,
            )

            await app.db.add_message(
                message.chat.id,
                message.from_user.id,
                "assistant",
                answer,
            )

            log.info(
                "AI response sent successfully: chat=%s user=%s",
                message.chat.id,
                message.from_user.id,
            )

        except Exception:
            log.exception(
                "ROSHNI chat handler failed in chat %s",
                getattr(message.chat, "id", "unknown"),
            )

    app.add_handler(
        MessageHandler(
            on_message,
            filters.text
            & filters.group
            & ~filters.regex(r"^/"),
        )
    )

    log.info("ROSHNI chat handler registered successfully.")
