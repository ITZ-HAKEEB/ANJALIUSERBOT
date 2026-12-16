import asyncio

from pyrogram import filters
from pyrogram.handlers import MessageHandler

from config import OWNER_ID, TAG_COOLDOWN
from core.rate_limit import allowed


try:
    OWNER_ID = int(OWNER_ID)
except (TypeError, ValueError):
    OWNER_ID = 0


def register_tagging(app):

    async def optin(client, message):
        if not message.from_user:
            return

        await app.db.opt_in(
            message.chat.id,
            message.from_user.id,
            message.from_user.first_name or "Member",
            message.from_user.username
        )

        await message.reply_text(
            "You have opted in to occasional friendly group tags."
        )

    async def optout(client, message):
        if not message.from_user:
            return

        await app.db.opt_out(
            message.chat.id,
            message.from_user.id
        )

        await message.reply_text(
            "You have opted out of group tags."
        )

    async def tag(client, message):
        if not message.from_user:
            return

        if message.from_user.id != OWNER_ID:
            return

        if message.chat.type not in ("group", "supergroup"):
            return await message.reply_text(
                "Use /tag inside a group."
            )

        if not allowed(
            ("tag", message.chat.id),
            TAG_COOLDOWN
        ):
            return await message.reply_text(
                "Tag cooldown is active. Please try again later."
            )

        members = await app.db.opted_members(
            message.chat.id,
            OWNER_ID
        )

        if not members:
            return await message.reply_text(
                "No members have opted in yet. Members can use /tagme."
            )

        await message.reply_text(
            f"Friendly roll-call started for {min(len(members), 20)} opted-in members."
        )

        for member in members[:20]:
            user_id = member.get("user_id")

            if not user_id:
                continue

            name = (member.get("name") or "friend").replace("@", "")
            username = member.get("username")

            if username:
                mention = f"@{username}"
            else:
                mention = f"[{name}](tg://user?id={user_id})"

            await message.reply_text(
                f"{mention}, where are you? We haven't seen you in the group. "
                "Drop by whenever you feel like it!"
            )

            await asyncio.sleep(2)

    app.add_handler(
        MessageHandler(
            optin,
            filters.command("tagme") & filters.group
        )
    )

    app.add_handler(
        MessageHandler(
            optout,
            filters.command("untagme") & filters.group
        )
    )

    app.add_handler(
        MessageHandler(
            tag,
            filters.command("tag") & filters.group
        )
    )
