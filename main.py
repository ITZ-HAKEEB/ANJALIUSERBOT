import asyncio
import logging

from pyrogram import idle

from config import OWNER_ID, LOG_LEVEL
from core.client import build_client
from core.database import Database
from handlers.commands import register_commands
from handlers.chat import register_chat
from handlers.tagging import register_tagging


# Logging configuration
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

log = logging.getLogger("roshni")


async def main():
    if not OWNER_ID:
        raise RuntimeError(
            "OWNER_ID is required in Heroku Config Vars."
        )

    db = None
    app = None
    app_started = False

    try:
        # Connect database
        log.info("Connecting to database...")
        db = Database()
        await db.connect()
        log.info("Database connected successfully.")

        # Build Pyrogram client
        log.info("Building Telegram client...")
        app = build_client()
        app.db = db

        # Register handlers
        register_commands(app)
        register_chat(app)
        register_tagging(app)

        # Start bot
        log.info("Starting ROSHNI...")
        await app.start()
        app_started = True

        # Get bot information
        me = await app.get_me()
        app.me = me

        log.info(
            "ROSHNI started successfully as %s (@%s) | ID: %s",
            me.first_name,
            me.username or "NoUsername",
            me.id,
        )

        # Keep bot running
        await idle()

    except asyncio.CancelledError:
        log.warning("ROSHNI shutdown requested.")
        raise

    except Exception:
        log.exception("ROSHNI encountered a fatal error.")
        raise

    finally:
        # Stop Telegram client
        if app and app_started:
            try:
                log.info("Stopping Telegram client...")
                await app.stop()
                log.info("Telegram client stopped.")
            except Exception:
                log.exception("Error while stopping Telegram client.")

        # Close database
        if db:
            try:
                log.info("Closing database connection...")
                await db.close()
                log.info("Database connection closed.")
            except Exception:
                log.exception("Error while closing database.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("ROSHNI stopped manually.")
