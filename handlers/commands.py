from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import OWNER_ID
from core.ai_engine import AIEngine


HELP = (
    "👑 **ROSHNI OWNER HELP**\n\n"
    "**General**\n"
    "/help - सभी Commands\n"
    "/start - Status\n"
    "/ping - Latency\n"
    "/stats - Basic stats\n"
    "\n**AI**\n"
    "/ai on - इस Group में AI चालू\n"
    "/ai off - इस Group में AI बंद\n"
    "/setname नाम - AI को बुलाने का अतिरिक्त नाम\n"
    "/clear - इस चैट में तुम्हारी AI Memory साफ\n"
    "\n**Tagging**\n"
    "/tag - Opt-in Members को एक-एक करके बुलाओ\n"
    "/tagme - Tag के लिए सहमति\n"
    "/untagme - Tag से बाहर\n"
    "\n**Voice**\n"
    "/vc - Voice Chat status (VC audio features इस build में शामिल नहीं)\n"
    "\nCommands केवल Owner DM में चलेंगे, सिवाय /tagme और /untagme के।"
)


def register_commands(app):

    app.ai = AIEngine()

    # Fixed Pyrogram custom filter callback
    async def owner_dm(_, client, message):
        return bool(
            message.from_user
            and message.from_user.id == OWNER_ID
            and message.chat.type == "private"
        )

    owner_filter = filters.create(owner_dm)

    async def help_cmd(client, message):
        await message.reply_text(
            HELP,
            disable_web_page_preview=True
        )

    async def start_cmd(client, message):
        await message.reply_text(
            f"🌸 **ROSHNI ONLINE**\n"
            f"Account: {client.me.first_name}\n"
            f"AI: {'Configured' if app.ai.client else 'Missing API Key'}\n"
            f"Database: {'Connected' if app.db.db is not None else 'Memory DB unavailable'}"
        )

    async def ping_cmd(client, message):
        import time

        start = time.monotonic()

        sent = await message.reply_text("Pinging...")

        ms = (time.monotonic() - start) * 1000

        await sent.edit_text(
            f"🏓 Pong: `{ms:.0f} ms`"
        )

    async def ai_cmd(client, message):
        parts = (message.text or "").split()

        if len(parts) != 2 or parts[1].lower() not in ("on", "off"):
            return await message.reply_text(
                "Usage: `/ai on` or `/ai off`"
            )

        enabled = parts[1].lower() == "on"

        # Owner DM controls the global AI switch
        await app.db.set_enabled(0, enabled)

        await message.reply_text(
            "AI globally enabled ✅"
            if enabled
            else "AI globally disabled ⛔"
        )

    async def setname_cmd(client, message):
        alias = (message.text or "").partition(" ")[2].strip()

        if not alias:
            return await message.reply_text(
                "Usage: `/setname Roshni`"
            )

        alias = alias[:40]

        await app.db.set_alias(alias)

        await message.reply_text(
            f"ठीक है! अब `{alias}` नाम भी पहचानूँगी।"
        )

    async def clear_cmd(client, message):
        await app.db.clear_history(
            message.chat.id,
            OWNER_ID
        )

        await message.reply_text(
            "तुम्हारी इस चैट की AI Memory साफ कर दी गई।"
        )

    async def stats_cmd(client, message):
        await message.reply_text(
            f"🌸 **ROSHNI STATUS**\n"
            f"Account: `{client.me.id}`\n"
            f"Username: @{client.me.username or 'not-set'}\n"
            f"AI: {'Ready' if app.ai.client else 'Not configured'}"
        )

    async def vc_cmd(client, message):
        await message.reply_text(
            "VC status: इस release में automatic VC join, participant tracking और "
            "live audio transcription अभी enabled नहीं हैं। इन्हें supported call engine "
            "के साथ अलग से integrate करना होगा।"
        )

    async def restart_cmd(client, message):
        await message.reply_text(
            "Restart Heroku dyno from dashboard/CLI; "
            "in-process restart disabled."
        )

    commands = [
        ("help", help_cmd),
        ("start", start_cmd),
        ("ping", ping_cmd),
        ("ai", ai_cmd),
        ("setname", setname_cmd),
        ("clear", clear_cmd),
        ("stats", stats_cmd),
        ("vc", vc_cmd),
        ("restart", restart_cmd),
    ]

    for command, callback in commands:
        app.add_handler(
            MessageHandler(
                callback,
                filters.command(command) & owner_filter
            )
        )
