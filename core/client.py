import logging

from pyrogram import Client

from config import API_ID, API_HASH, SESSION_STRING


log = logging.getLogger("roshni.client")


def build_client():
    values = {
        "API_ID": API_ID,
        "API_HASH": API_HASH,
        "SESSION_STRING": SESSION_STRING,
    }

    missing = [
        name
        for name, value in values.items()
        if value is None or not str(value).strip()
    ]

    if missing:
        raise RuntimeError(
            "Missing Heroku Config Vars: " + ", ".join(missing)
        )

    try:
        api_id = int(API_ID)
    except (TypeError, ValueError) as exc:
        raise RuntimeError(
            "API_ID must be a valid integer."
        ) from exc

    if api_id <= 0:
        raise RuntimeError("API_ID must be greater than zero.")

    api_hash = str(API_HASH).strip()
    session_string = str(SESSION_STRING).strip()

    if len(api_hash) != 32:
        raise RuntimeError(
            "API_HASH appears invalid. Check your Telegram API credentials."
        )

    if not session_string:
        raise RuntimeError("SESSION_STRING cannot be empty.")

    log.info("Building ROSHNI Telegram client.")

    return Client(
        name="roshni",
        api_id=api_id,
        api_hash=api_hash,
        session_string=session_string,
        workers=8,
        sleep_threshold=30,
    )
