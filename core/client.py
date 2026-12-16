from pyrogram import Client
from config import API_ID, API_HASH, SESSION_STRING

def build_client():
    missing = [k for k, v in {
        "API_ID": API_ID, "API_HASH": API_HASH, "SESSION_STRING": SESSION_STRING
    }.items() if not v]
    if missing:
        raise RuntimeError("Missing Config Vars: " + ", ".join(missing))
    return Client(
        name="roshni",
        api_id=API_ID,
        api_hash=API_HASH,
        session_string=SESSION_STRING,
        workers=8,
        sleep_threshold=30,
    )
