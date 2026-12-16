import asyncio
import logging
from pyrogram import idle
from config import OWNER_ID, LOG_LEVEL
from core.client import build_client
from core.database import Database
from handlers.commands import register_commands
from handlers.chat import register_chat
from handlers.tagging import register_tagging

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("roshni")

async def main():
    if not OWNER_ID:
        raise RuntimeError("OWNER_ID is required in Heroku Config Vars.")
    db = Database()
    await db.connect()
    app = build_client()
    app.db = db
    register_commands(app)
    register_chat(app)
    register_tagging(app)
    await app.start()
    me = await app.get_me()
    app.me = me
    log.info("ROSHNI started as %s (@%s)", me.first_name, me.username)
    try:
        await idle()
    finally:
        await app.stop()
        await db.close()

if __name__ == "__main__":
    asyncio.run(main())
