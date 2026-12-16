
from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import OWNER_ID
from core.ai_engine import AIEngine


try:
    OWNER_ID = int(OWNER_ID)
except (TypeError, ValueError):
    OWNER_ID = 0


HELP = (
    "ROSHNI HELP\n\n"
    "GENERAL\n"
    "/help - Show this help message\n"
    "/start - Check bot status\n"
    "/ping - Check response speed\n"
    "\n"
    "AI (OWNER ONLY, USE IN GROUP)\n"
    "/ai on - Enable AI in this group\n"
    "/ai off - Disable AI in this group\n"
    "/setname Name - Set an additional bot name (owner DM)\n"
    "/clear - Clear your AI history in this chat (owner DM)\n"
    "\n"
    "TAGGING\n"
    "/tag - Notify opted-in members (owner only, in group)\n"
    "/tagme - Opt in to friendly tags\n"
    "/untagme - Opt out of friendly tags\n"
    "\n"
    "VOICE\n"
    "/vc - Show voice chat feature status\n\n"
    "Admin commands are restricted to the bot owner."
)


def register_commands(app):
    app.ai = AIEngine()

    async def owner_filter_func(_, client, message):
        return bool(
            message.from_user
            and message.from_user.id == OWNER_ID
        )

    owner_filter = filters.create(owner_filter_func)
    owner_private = owner_filter & filters.private
    owner_group = owner_filter & filters.group

    async def help_cmd(client, message):
        await message.reply_text(
            HELP,
            disable_web_page_preview=True
        )

    async def start_cmd(client, message):
        ai_status = (
            "Configured"
            if getattr(app.ai, "client", None)
            else "Not configured"
        )

        await message.reply_text(
            "ROSHNI ONLINE\n\n"
            f"Account: {app.me.first_name}\n"
            f"AI: {ai_status}\n"
            "Database: Connected"
        )

    async def ping_cmd(client, message):
        import time

        started = time.monotonic()
        sent = await message.reply_text("Pinging...")

        latency = (time.monotonic() - started) * 1000

        await sent.edit_text(
            f"Pong: {latency:.0f} ms"
        )

    async def ai_cmd(client, message):
        parts = (message.text or "").split()

        if len(parts) != 2 or parts[1].lower() not in ("on", "off"):
            return await message.reply_text(
                "Usage: /ai on or /ai off"
            )

        if message.chat.type not in ("group", "supergroup"):
            return await message.reply_text(
                "Please run /ai on or /ai off inside the target group."
            )

        enabled = parts[1].lower() == "on"

        await app.db.set_enabled(
            message.chat.id,
            enabled
        )

        await message.reply_text(
            "AI enabled in this group."
            if enabled
            else "AI disabled in this group."
        )

    async def setname_cmd(client, message):
        alias = (message.text or "").partition(" ")[2].strip()

        if not alias:
            return await message.reply_text(
                "Usage: /setname Roshni"
            )

        alias = alias[:40]

        await app.db.set_alias(alias)

        await message.reply_text(
            f"Okay! I will also respond to the name: {alias}"
        )

    async def clear_cmd(client, message):
        await app.db.clear_history(
            message.chat.id,
            OWNER_ID
        )

        await message.reply_text(
            "Your AI history in this chat has been cleared."
        )

    async def stats_cmd(client, message):
        ai_status = (
            "Ready"
            if getattr(app.ai, "client", None)
            else "Not configured"
        )

        await message.reply_text(
            "ROSHNI STATUS\n\n"
            f"Account ID: {app.me.id}\n"
            f"Username: @{app.me.username or 'not-set'}\n"
            f"AI: {ai_status}"
        )

    async def vc_cmd(client, message):
        await message.reply_text(
            "Voice Chat Status\n\n"
            "Automatic voice chat joining, live audio processing, "
            "and voice transcription are not implemented in this build."
        )

    async def restart_cmd(client, message):
        await message.reply_text(
            "Please restart the Heroku worker from the Heroku dashboard "
            "or CLI. In-process restart is disabled."
        )

    # Public commands in private chat
    public_commands = [
        ("help", help_cmd),
        ("start", start_cmd),
        ("ping", ping_cmd),
        ("vc", vc_cmd),
    ]

    for command, callback in public_commands:
        app.add_handler(
            MessageHandler(
                callback,
                filters.command(command) & filters.private
            )
        )

    # Owner-only private commands
    private_owner_commands = [
        ("setname", setname_cmd),
        ("clear", clear_cmd),
        ("stats", stats_cmd),
        ("restart", restart_cmd),
    ]

    for command, callback in private_owner_commands:
        app.add_handler(
            MessageHandler(
                callback,
                filters.command(command) & owner_private
            )
        )

    # Owner-only AI control inside groups
    app.add_handler(
        MessageHandler(
            ai_cmd,
            filters.command("ai") & owner_group
        )
    )
