import logging

from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import OWNER_ID
from core.ai_engine import AIEngine


log = logging.getLogger("roshni")


try:
    OWNER_ID = int(OWNER_ID)
except (TypeError, ValueError):
    OWNER_ID = 0


HELP = (
    "🌸 ROSHNI - HELP MENU\n\n"
    "GENERAL COMMANDS\n"
    "/start - Check bot status\n"
    "/help - Show all commands\n"
    "/ping - Check bot response speed\n"
    "/vc - Check voice chat status\n\n"
    "AI COMMANDS (OWNER ONLY)\n"
    "/ai on - Enable AI in this group\n"
    "/ai off - Disable AI in this group\n"
    "/setname Name - Set an additional bot name\n"
    "/clear - Clear AI conversation history\n"
    "/stats - Show bot statistics\n"
    "/restart - Restart instructions\n\n"
    "TAGGING COMMANDS\n"
    "/tag - Notify opted-in members\n"
    "/tagme - Opt in to friendly tags\n"
    "/untagme - Opt out of friendly tags\n\n"
    "HOW TO TALK TO ROSHNI\n"
    "1. Enable AI using /ai on in your group.\n"
    "2. Mention me, reply to my message, or use my configured name.\n"
    "3. I will respond to your message.\n\n"
    "Enjoy chatting with ROSHNI! 🌸"
)


def register_commands(app):

    app.ai = AIEngine()

    async def owner_check(_, client, message):
        return bool(
            message.from_user
            and message.from_user.id == OWNER_ID
        )

    owner_filter = filters.create(owner_check)

    owner_private = owner_filter & filters.private
    owner_group = owner_filter & filters.group

    public_chats = filters.private | filters.group

    # ---------------- PUBLIC COMMANDS ----------------

    async def help_cmd(client, message):
        await message.reply_text(
            HELP,
            disable_web_page_preview=True
        )

    async def start_cmd(client, message):
        try:
            me = app.me or await client.get_me()

            ai_status = (
                "Configured"
                if getattr(app.ai, "client", None)
                else "Not configured"
            )

            await message.reply_text(
                "🌸 ROSHNI IS ONLINE!\n\n"
                f"Name: {me.first_name}\n"
                f"Username: @{me.username or 'not available'}\n"
                f"ID: {me.id}\n"
                f"AI: {ai_status}\n"
                "Database: Connected\n\n"
                "Send /help to see my commands."
            )

        except Exception:
            log.exception("Start command failed")
            await message.reply_text(
                "ROSHNI is online, but could not load status."
            )

    async def ping_cmd(client, message):
        import time

        try:
            started = time.monotonic()

            sent = await message.reply_text(
                "🏓 Checking response speed..."
            )

            latency = (time.monotonic() - started) * 1000

            await sent.edit_text(
                f"🏓 ROSHNI PONG!\n\n"
                f"Response: {latency:.0f} ms"
            )

        except Exception:
            log.exception("Ping command failed")

    async def vc_cmd(client, message):
        await message.reply_text(
            "🎙 ROSHNI VOICE CHAT STATUS\n\n"
            "Voice chat integration is not available in this build.\n\n"
            "Automatic VC joining and live voice responses "
            "require a separate voice engine."
        )

    # ---------------- OWNER PRIVATE COMMANDS ----------------

    async def setname_cmd(client, message):
        alias = (message.text or "").partition(" ")[2].strip()

        if not alias:
            return await message.reply_text(
                "Usage: /setname Roshni"
            )

        alias = alias[:40]

        try:
            await app.db.set_alias(alias)

            await message.reply_text(
                f"🌸 Successfully updated my additional name to: {alias}"
            )

        except Exception:
            log.exception("Setname command failed")
            await message.reply_text(
                "Could not update the bot name. Check database settings."
            )

    async def clear_cmd(client, message):
        try:
            await app.db.clear_history(
                message.chat.id,
                OWNER_ID
            )

            await message.reply_text(
                "Your AI conversation history has been cleared."
            )

        except Exception:
            log.exception("Clear command failed")
            await message.reply_text(
                "Could not clear conversation history."
            )

    async def stats_cmd(client, message):
        try:
            me = app.me or await client.get_me()

            ai_status = (
                "Ready"
                if getattr(app.ai, "client", None)
                else "Not configured"
            )

            await message.reply_text(
                "🌸 ROSHNI STATUS\n\n"
                f"Name: {me.first_name}\n"
                f"ID: {me.id}\n"
                f"Username: @{me.username or 'not available'}\n"
                f"AI: {ai_status}\n"
                "Database: Connected"
            )

        except Exception:
            log.exception("Stats command failed")
            await message.reply_text(
                "Could not fetch bot statistics."
            )

    async def restart_cmd(client, message):
        await message.reply_text(
            "To restart ROSHNI, restart the worker "
            "from your Heroku dashboard."
        )

    # ---------------- GROUP AI COMMAND ----------------

    async def ai_cmd(client, message):
        parts = (message.text or "").split()

        if len(parts) != 2:
            return await message.reply_text(
                "Usage:\n"
                "/ai on - Enable AI\n"
                "/ai off - Disable AI"
            )

        action = parts[1].lower()

        if action not in ("on", "off"):
            return await message.reply_text(
                "Invalid option. Use /ai on or /ai off."
            )

        try:
            enabled = action == "on"

            await app.db.set_enabled(
                message.chat.id,
                enabled
            )

            # Verify the saved setting.
            saved = await app.db.is_enabled(
                message.chat.id
            )

            if saved != enabled:
                return await message.reply_text(
                    "Could not verify the AI setting in the database."
                )

            await message.reply_text(
                "🌸 ROSHNI AI ENABLED!\n\n"
                "You can now mention me, reply to my message, "
                "or call me by my configured name."
                if enabled
                else "🌸 ROSHNI AI DISABLED in this group."
            )

        except Exception:
            log.exception("AI command failed")
            await message.reply_text(
                "Could not update AI settings. "
                "Please check the database configuration."
            )

    # ---------------- REGISTER PUBLIC COMMANDS ----------------

    public_commands = [
        ("start", start_cmd),
        ("help", help_cmd),
        ("ping", ping_cmd),
        ("vc", vc_cmd),
    ]

    for command, callback in public_commands:
        app.add_handler(
            MessageHandler(
                callback,
                filters.command(command) & public_chats
            )
        )

    # ---------------- REGISTER OWNER PRIVATE COMMANDS ----------------

    private_commands = [
        ("setname", setname_cmd),
        ("clear", clear_cmd),
        ("stats", stats_cmd),
        ("restart", restart_cmd),
    ]

    for command, callback in private_commands:
        app.add_handler(
            MessageHandler(
                callback,
                filters.command(command) & owner_private
            )
        )

    # ---------------- REGISTER OWNER GROUP COMMAND ----------------

    app.add_handler(
        MessageHandler(
            ai_cmd,
            filters.command("ai") & owner_group
        )
    )

    log.info("ROSHNI command handlers registered successfully.")
