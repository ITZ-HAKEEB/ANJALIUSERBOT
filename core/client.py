from pyrogram import Client
from config import API_ID, API_HASH, SESSION_STRING


def build_client():
    missing = [
        name
        for name, value in {
            "API_ID": API_ID,
            "API_HASH": API_HASH,
            "SESSION_STRING": SESSION_STRING,
        }.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Missing Config Vars: " + ", ".join(missing)
        )

    try:
        api_id = int(API_ID)
    except (TypeError, ValueError):
        raise RuntimeError("API_ID must be a valid integer.")

    return Client(
        name="roshni",
        api_id=api_id,
        api_hash=API_HASH,
        session_string=SESSION_STRING,
        workers=8,
        sleep_threshold=30,
    )
